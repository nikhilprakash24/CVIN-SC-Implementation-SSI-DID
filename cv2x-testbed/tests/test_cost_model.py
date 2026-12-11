"""WP 4.1 (P14) fiat cost model: arithmetic, units, blob data fee, monotonicity, provenance.

No network: the model reads recorded JSON only. Hand-computed cases use a synthetic snapshot.
"""
import copy
import json
import math
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
CM_DIR = ROOT / "4_comparison-framework" / "cost-model"
sys.path.insert(0, str(CM_DIR))
import cost_model as cm  # noqa: E402

ROWS, SNAP = cm.load()


def _synthetic():
    """1 gwei L1 (no tip), 0.01 gwei L2, ETH $2,000, blob fee at the reserve, 50% blob fill."""
    m = copy.deepcopy(SNAP["l1_data_model"])
    m["blob_fill"] = {"value": 0.5}
    m["blob_fee_multiple_of_reserve"] = {"p10": 1.0, "p50": 1.0, "p90": 1.0}
    m["compression_ratio"] = {"value": 1.0}
    m["tx_envelope_bytes"] = {"value": 110}
    return {
        "chains": {
            "ethereum": {"layer": "L1", "gas_price_wei": {"samples": [10 ** 9]}},
            "l2": {"layer": "L2", "gas_price_wei": {"samples": [10 ** 7]}},
        },
        "eth_usd": {"p10": {"value": 2000.0}, "p50": {"value": 2000.0}, "p90": {"value": 2000.0}},
        "l1_data_model": m,
    }


ROW = {"gas": 100_000, "n_tx": 1, "calldata_bytes_per_tx": 90}


# ---------- unit conversions ----------
def test_unit_conversions_gwei_wei_eth_usd():
    assert cm.gwei_to_wei(1) == 10 ** 9
    assert cm.wei_to_gwei(2.5e9) == 2.5
    assert cm.wei_to_eth(10 ** 18) == 1
    assert cm.wei_to_usd(5 * 10 ** 17, 3000) == pytest.approx(1500)
    assert cm.wei_to_usd(cm.gwei_to_wei(1) * 21_000, 2000) == pytest.approx(0.042)


def test_percentile_matches_linear_interpolation():
    xs = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    assert cm.percentile(xs, 50) == pytest.approx(5.5)
    assert cm.percentile(xs, 10) == pytest.approx(1.9)
    assert cm.percentile(xs, 90) == pytest.approx(9.1)
    assert cm.percentile([7], 90) == 7
    with pytest.raises(ValueError):
        cm.percentile([], 50)


# ---------- hand-computed cases ----------
def test_l1_cost_hand_computed():
    s = _synthetic()
    # 100,000 gas x 1 gwei = 1e14 wei = 1e-4 ETH = $0.20
    c = cm.item_cost_wei(ROW, s, "ethereum", "p50")
    assert c["execution_wei"] == pytest.approx(1e14)
    assert c["data_wei"] == 0
    assert cm.item_cost_usd(ROW, s, "ethereum") == pytest.approx(0.20)


def test_fjord_size_and_floor():
    m = _synthetic()["l1_data_model"]
    assert cm.fjord_size(200, m) == pytest.approx(-42.5856 + 0.8365 * 200)  # 124.7144
    assert cm.fjord_size(50, m) == 100  # minTransactionSize floor


def test_blob_price_per_byte_is_eip7918_reserve_over_fill():
    m = _synthetic()["l1_data_model"]
    # reserve = 1e9 x 8192 / 131072 = 6.25e7 wei per blob gas; 1 blob gas per byte; fill 0.5 -> 1.25e8
    assert cm.blob_price_per_byte_wei(1e9, m, 1.0) == pytest.approx(1.25e8)
    assert cm.blob_price_per_byte_wei(1e9, m, 10.0) == pytest.approx(1.25e9)
    assert cm.calldata_price_per_byte_wei(1e9, m) == pytest.approx(1.6e10)


def test_l2_cost_hand_computed_blob_and_calldata():
    s = _synthetic()
    size = -42.5856 + 0.8365 * 200
    c = cm.item_cost_wei(ROW, s, "l2", "p50")
    assert c["execution_wei"] == pytest.approx(1e12)
    assert c["data_wei"] == pytest.approx(size * 1.25e8)
    assert cm.item_cost_usd(ROW, s, "l2") == pytest.approx((1e12 + size * 1.25e8) / 1e18 * 2000)
    cd = cm.item_cost_wei(ROW, s, "l2", "p50", mode="calldata")
    assert cd["data_wei"] == pytest.approx(size * 1.6e10)
    with pytest.raises(ValueError):
        cm.item_cost_wei(ROW, s, "l2", "p50", mode="bogus")


def test_batch_row_data_fee_is_shared_by_the_batch():
    s = _synthetic()
    batch = {"gas": 56_164, "n_tx": 1 / 25, "calldata_bytes_per_tx": 25 * 450 + 68}
    single = {"gas": 56_164, "n_tx": 1, "calldata_bytes_per_tx": 25 * 450 + 68}
    assert cm.data_fee_wei(batch, s, "p50") == pytest.approx(cm.data_fee_wei(single, s, "p50") / 25)
    assert cm.data_fee_wei({"gas": 1, "n_tx": 0, "calldata_bytes_per_tx": 0}, s, "p50") == 0


# ---------- monotonicity ----------
@pytest.mark.parametrize("chain", cm.CHAINS)
def test_cost_monotone_in_gas_price_eth_price_and_stress(chain):
    row = ROWS["drafted_rows"]["toll_single"]
    g = [cm.item_cost_usd(row, SNAP, chain, lv, "p50") for lv in cm.LEVELS]
    e = [cm.item_cost_usd(row, SNAP, chain, "p50", lv) for lv in cm.LEVELS]
    assert g[0] <= g[1] <= g[2]
    assert e[0] < e[1] < e[2]
    assert cm.item_cost_usd(row, SNAP, chain, stress=10) == pytest.approx(10 * cm.item_cost_usd(row, SNAP, chain))
    more = dict(row, gas=row["gas"] + 1000)
    assert cm.item_cost_usd(more, SNAP, chain) > cm.item_cost_usd(row, SNAP, chain)


@pytest.mark.parametrize("chain", cm.CHAINS)
def test_vehicle_year_ordering_batch_lt_single_lt_zk(chain):
    t = {tv: cm.vehicle_year_usd(ROWS, SNAP, chain, tv)["total"] for tv in cm.SCENARIO["toll_variants"]}
    assert t["batch25"] < t["single"] < t["unlinkable_zk"]


def test_l2s_cheaper_than_l1_for_every_row():
    for table in ("v_rows", "drafted_rows"):
        for rid, row in ROWS[table].items():
            l1 = cm.item_cost_usd(row, SNAP, "ethereum")
            for c in cm.CHAINS[1:]:
                assert cm.item_cost_usd(row, SNAP, c) < l1, (table, rid, c)


def test_vehicle_year_sums_its_parts_by_hand():
    c = "ethereum"
    allr = {**ROWS["v_rows"], **ROWS["drafted_rows"]}
    gp = cm.gas_price_wei(SNAP, c, "p50")
    gas = (allr["create_erc1056_vin"]["gas"] + 2 * allr["transfer_erc1056"]["gas"]
           + 4 * allr["service_mobi_event"]["gas"] + 500 * allr["toll_single"]["gas"])
    expect = gas * gp / 1e18 * cm.eth_usd(SNAP, "p50")
    assert cm.vehicle_year_usd(ROWS, SNAP, c, "single")["total"] == pytest.approx(expect)


# ---------- provenance ----------
def _leaves(node, path=""):
    if isinstance(node, dict):
        if "value" in node or "samples" in node:
            yield path, node
            return
        for k, v in node.items():
            if k.startswith("_"):
                continue
            yield from _leaves(v, f"{path}/{k}")


def test_every_snapshot_value_carries_source_time_and_status():
    leaves = list(_leaves({k: SNAP[k] for k in ("chains", "eth_usd", "l1_data_model")}))
    assert len(leaves) >= 18
    for path, leaf in leaves:
        for key in ("source", "retrieved_at", "status"):
            assert leaf.get(key), (path, key)
        assert leaf["status"] in {"live-fragment", "documented", "historical", "assumption"}, path
        if leaf["status"] != "assumption":
            assert "http" in leaf["source"], path
    blob = SNAP["l1_data_model"]["blob_fee_multiple_of_reserve"]
    assert blob["source"] and blob["status"] == "assumption"


def test_gas_rows_v_and_drafted_are_disjoint_and_match_their_documents():
    v, d = ROWS["v_rows"], ROWS["drafted_rows"]
    assert not set(v) & set(d)
    assert all(not r["register"].startswith("proposed") for r in v.values())
    assert all(r["register"].startswith("proposed #") for r in d.values())
    csv_text = (ROOT / "4_comparison-framework/results/gas_comparison.csv").read_text()
    assert "52594" in csv_text and "51754" in csv_text and "307254" in csv_text
    x1 = (ROOT / "docs/research-expansion/results/X1.md").read_text()
    assert "110,560" in x1 and "56,164" in x1
    assert "352,334" in (ROOT / "docs/research-expansion/results/P2.1.md").read_text()
    assert "162,382" in (ROOT / "docs/research-expansion/results/P1.4.md").read_text()
    assert d["rental_x2"]["gas"] == sum(ROWS["rental_x2_parts"].values())


def test_committed_results_reproduce_from_inputs():
    path = CM_DIR / "results" / "cost_model.json"
    doc = json.loads(path.read_text())
    res = cm.build(ROWS, SNAP)
    for c in cm.CHAINS:
        for tv in cm.SCENARIO["toll_variants"]:
            for lv in cm.LEVELS:
                assert math.isclose(doc["vehicle_year_usd"][c][tv][lv], res["vehicle_year_usd"][c][tv][lv],
                                    rel_tol=1e-12)
    for key in ("generated_at", "python_version", "commit"):
        assert key in doc
