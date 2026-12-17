#!/usr/bin/env python3
"""
cost_model.py -- WP 4.1 (P14): gas -> USD on Ethereum L1 and three L2s, per operation and per
vehicle per year. Pure functions; no network at run time. Inputs are two recorded files:

  gas_rows.json       V-status register rows and drafted research-expansion rows (kept apart)
  fee_snapshots.json  gas prices, ETH/USD and the L1 data-fee parameters, each with source + time

Cost of one item (operation, ticket, rental) on chain c at gas level g and ETH level e:

  L1:  wei = gas x (base_fee_g + tip)
  L2:  wei = gas x l2_gas_price_g  +  n_tx x size(envelope + calldata) x data_price_per_byte_g
       size(raw) = max(100, -42.5856 + 0.8365 x raw x compression)       (OP Fjord linear estimator)
       data_price_per_byte_g (blob, post EIP-4844/7918)
            = l1_base_fee_g x BLOB_BASE_COST / GAS_PER_BLOB              (EIP-7918 reserve, per blob gas)
              x blob_fee_multiple_g x (GAS_PER_BLOB / BYTES_PER_BLOB) / blob_fill
       an upper bound, if the L2 posted calldata instead: 16 x l1_base_fee_g per byte
  USD = wei / 1e18 x ETH/USD_e

Levels g, e are p10 / p50 / p90 (gas: percentiles of the recorded samples; ETH: the bracketing values in
the snapshot). Stress multipliers (x10, x100 on every fee) are what-if rows, not observations.

    python3 4_comparison-framework/cost-model/cost_model.py          # writes cost-model/results/
"""
from __future__ import annotations

import csv
import datetime as _dt
import json
import pathlib
import platform
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULTS = HERE / "results"

WEI_PER_GWEI = 10 ** 9
WEI_PER_ETH = 10 ** 18
LEVELS = ("p10", "p50", "p90")
CHAINS = ("ethereum", "arbitrum-one", "op-mainnet", "base")
STRESS = (10, 100)

# Per-vehicle-per-year scenario (WP 4.1 prompt): counts of each item per year.
SCENARIO = {
    "name": "one vehicle, one year",
    "birth": ("create_erc1056_vin", 1),
    "transfers": ("transfer_erc1056", 2),
    "services": ("service_mobi_event", 4),
    "tolls": 500,
    "toll_variants": {"single": "toll_single", "batch25": "toll_batch25", "unlinkable_zk": "toll_zk"},
    "one_offs": {"rental_x2": "rental_x2", "sale_x3": "sale_atomic"},
}


# ---------- unit conversions ----------
def gwei_to_wei(gwei: float) -> float:
    return gwei * WEI_PER_GWEI


def wei_to_gwei(wei: float) -> float:
    return wei / WEI_PER_GWEI


def wei_to_eth(wei: float) -> float:
    return wei / WEI_PER_ETH


def wei_to_usd(wei: float, eth_usd: float) -> float:
    return wei_to_eth(wei) * eth_usd


# ---------- statistics ----------
def percentile(xs, p: float) -> float:
    """Linear-interpolation percentile (numpy's default), p in [0, 100]."""
    xs = sorted(xs)
    if not xs:
        raise ValueError("empty sample")
    k = (len(xs) - 1) * p / 100.0
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


LEVEL_P = {"p10": 10, "p50": 50, "p90": 90}


# ---------- snapshot accessors ----------
def _v(node):
    return node["value"] if isinstance(node, dict) else node


def gas_price_wei(snap: dict, chain: str, level: str) -> float:
    """Execution gas price (wei/gas) at a level; L1 adds the tip."""
    c = snap["chains"][chain]
    base = percentile(c["gas_price_wei"]["samples"], LEVEL_P[level])
    tip = _v(c["priority_tip_wei"]) if "priority_tip_wei" in c else 0
    return base + tip


def l1_base_fee_wei(snap: dict, level: str) -> float:
    return percentile(snap["chains"]["ethereum"]["gas_price_wei"]["samples"], LEVEL_P[level])


def eth_usd(snap: dict, level: str) -> float:
    return float(_v(snap["eth_usd"][level]))


# ---------- L2 data fee ----------
def fjord_size(raw_bytes: float, m: dict) -> float:
    """OP Fjord estimated size (bytes) of a signed tx of raw_bytes; FastLZ size = raw x compression."""
    fastlz = raw_bytes * _v(m["compression_ratio"])
    return max(_v(m["fjord_min_tx_size"]), _v(m["fjord_intercept"]) + _v(m["fjord_fastlz_coef"]) * fastlz)


def blob_price_per_byte_wei(l1_base_fee: float, m: dict, multiple: float) -> float:
    """Wei per byte of L2 data posted in blobs, at the EIP-7918 reserve x multiple, over the blob fill."""
    reserve_per_blob_gas = l1_base_fee * _v(m["blob_base_cost"]) / _v(m["gas_per_blob"])
    blob_gas_per_byte = _v(m["gas_per_blob"]) / _v(m["bytes_per_blob"])
    return reserve_per_blob_gas * multiple * blob_gas_per_byte / _v(m["blob_fill"])


def calldata_price_per_byte_wei(l1_base_fee: float, m: dict) -> float:
    return _v(m["calldata_gas_per_byte"]) * l1_base_fee


def data_fee_wei(row: dict, snap: dict, level: str, mode: str = "blob", stress: float = 1.0) -> float:
    m = snap["l1_data_model"]
    if row["n_tx"] == 0:
        return 0.0
    l1 = l1_base_fee_wei(snap, level) * stress
    if mode == "blob":
        per_byte = blob_price_per_byte_wei(l1, m, m["blob_fee_multiple_of_reserve"][level])
    elif mode == "calldata":
        per_byte = calldata_price_per_byte_wei(l1, m)
    else:
        raise ValueError(mode)
    size = fjord_size(_v(m["tx_envelope_bytes"]) + row["calldata_bytes_per_tx"], m)
    return row["n_tx"] * size * per_byte


# ---------- cost of one item ----------
def item_cost_wei(row: dict, snap: dict, chain: str, level: str, mode: str = "blob",
                  stress: float = 1.0) -> dict:
    execution = row["gas"] * gas_price_wei(snap, chain, level) * stress
    data = 0.0 if snap["chains"][chain]["layer"] == "L1" else data_fee_wei(row, snap, level, mode, stress)
    return {"execution_wei": execution, "data_wei": data, "total_wei": execution + data}


def item_cost_usd(row: dict, snap: dict, chain: str, gas_level: str = "p50", eth_level: str = "p50",
                  mode: str = "blob", stress: float = 1.0) -> float:
    return wei_to_usd(item_cost_wei(row, snap, chain, gas_level, mode, stress)["total_wei"], eth_usd(snap, eth_level))


# ---------- scenario ----------
def scenario_items(rows: dict, scenario: dict, toll_variant: str):
    """[(row, count)] for one vehicle-year with the given toll variant (one-offs excluded)."""
    allr = {**rows["v_rows"], **rows["drafted_rows"]}
    out = []
    for key in ("birth", "transfers", "services"):
        rid, n = scenario[key]
        out.append((rid, allr[rid], n))
    tid = scenario["toll_variants"][toll_variant]
    out.append((tid, allr[tid], scenario["tolls"]))
    return out


def vehicle_year_usd(rows: dict, snap: dict, chain: str, toll_variant: str, gas_level="p50",
                     eth_level="p50", scenario=SCENARIO, mode="blob", stress=1.0) -> dict:
    parts = {}
    for rid, row, n in scenario_items(rows, scenario, toll_variant):
        parts[rid] = n * item_cost_usd(row, snap, chain, gas_level, eth_level, mode, stress)
    return {"parts": parts, "total": sum(parts.values())}


def build(rows: dict, snap: dict) -> dict:
    """Every table the generator writes. Deterministic in its inputs."""
    allr = {**rows["v_rows"], **rows["drafted_rows"]}
    ops = {}
    for table in ("v_rows", "drafted_rows"):
        ops[table] = {}
        for rid, row in rows[table].items():
            ops[table][rid] = {c: {lv: item_cost_usd(row, snap, c, lv, lv) for lv in LEVELS} for c in CHAINS}
    year = {}
    for c in CHAINS:
        year[c] = {}
        for tv in SCENARIO["toll_variants"]:
            cell = {lv: vehicle_year_usd(rows, snap, c, tv, lv, lv)["total"] for lv in LEVELS}
            cell["grid"] = {f"gas_{g}/eth_{e}": vehicle_year_usd(rows, snap, c, tv, g, e)["total"]
                            for g in LEVELS for e in LEVELS}
            cell["parts_p50"] = vehicle_year_usd(rows, snap, c, tv)["parts"]
            for s in STRESS:
                cell[f"stress_x{s}"] = vehicle_year_usd(rows, snap, c, tv, stress=s)["total"]
            if c != "ethereum":
                cell["p50_calldata_bound"] = vehicle_year_usd(rows, snap, c, tv, mode="calldata")["total"]
            year[c][tv] = cell
    one_offs = {k: {c: {lv: item_cost_usd(allr[rid], snap, c, lv, lv) for lv in LEVELS} for c in CHAINS}
                for k, rid in SCENARIO["one_offs"].items()}
    prices = {c: {lv: wei_to_gwei(gas_price_wei(snap, c, lv)) for lv in LEVELS} for c in CHAINS}
    return {"operations_usd": ops, "vehicle_year_usd": year, "one_offs_usd": one_offs,
            "gas_price_gwei": prices, "eth_usd": {lv: eth_usd(snap, lv) for lv in LEVELS}}


# ---------- writers ----------
def _fmt(x: float) -> str:
    if x == 0:
        return "0"
    if x >= 100:
        return f"{x:,.0f}"
    if x >= 1:
        return f"{x:,.2f}"
    if x >= 0.01:
        return f"{x:.3f}"
    return f"{x:.2e}"


NAMES = {"ethereum": "Ethereum L1", "arbitrum-one": "Arbitrum One", "op-mainnet": "OP Mainnet", "base": "Base"}
TV_NAMES = {"single": "tolls single", "batch25": "tolls batch 25", "unlinkable_zk": "tolls unlinkable ZK"}


def write_outputs(res: dict, rows: dict, snap: dict, out_dir: pathlib.Path = RESULTS) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT / "tools" / "run_identity"))
    from stamp import stamp  # shared run stamp (WM-2 A2)
    doc = {
        "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "python_version": platform.python_version(),
        **stamp(__file__),
        "work_package": "4.1 (P14) fiat cost model; proposed register #86 (reserved), not V status",
        "condition": "model output from recorded inputs (gas_rows.json, fee_snapshots.json); no network at run time",
        "snapshot_id": snap["snapshot_id"],
        "scenario": {k: v for k, v in SCENARIO.items()},
        **res,
    }
    (out_dir / "cost_model.json").write_text(json.dumps(doc, indent=2) + "\n")

    with open(out_dir / "per_vehicle_year.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["chain", "toll_variant", "usd_p10", "usd_p50", "usd_p90", "usd_stress_x10", "usd_stress_x100"])
        for c in CHAINS:
            for tv, cell in res["vehicle_year_usd"][c].items():
                w.writerow([c, tv] + [round(cell[k], 6) for k in ("p10", "p50", "p90", "stress_x10", "stress_x100")])
    for table, fname in (("v_rows", "operations_v.csv"), ("drafted_rows", "operations_drafted.csv")):
        with open(out_dir / fname, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["row", "register", "gas"] + [f"{c}_usd_{lv}" for c in CHAINS for lv in LEVELS])
            for rid, cell in res["operations_usd"][table].items():
                w.writerow([rid, rows[table][rid]["register"], rows[table][rid]["gas"]]
                           + [f"{cell[c][lv]:.8f}" for c in CHAINS for lv in LEVELS])

    lines = [r"% Generated by 4_comparison-framework/cost-model/cost_model.py -- do not edit.",
             r"\begin{tabular}{llrrr}", r"\toprule",
             r"Chain & Scenario & p10 (USD) & p50 (USD) & p90 (USD) \\", r"\midrule"]
    for c in CHAINS:
        for tv, cell in res["vehicle_year_usd"][c].items():
            lines.append(f"{NAMES[c]} & {TV_NAMES[tv]} & {_fmt(cell['p10'])} & {_fmt(cell['p50'])} & {_fmt(cell['p90'])} \\\\")
        lines.append(r"\midrule" if c != CHAINS[-1] else r"\bottomrule")
    lines.append(r"\end{tabular}")
    (out_dir / "per_vehicle_year.tex").write_text("\n".join(lines) + "\n")


def load(here: pathlib.Path = HERE):
    return (json.loads((here / "gas_rows.json").read_text()), json.loads((here / "fee_snapshots.json").read_text()))


def main() -> None:
    rows, snap = load()
    res = build(rows, snap)
    write_outputs(res, rows, snap)
    for c in CHAINS:
        print(NAMES[c], {tv: _fmt(cell["p50"]) for tv, cell in res["vehicle_year_usd"][c].items()})


if __name__ == "__main__":
    main()
