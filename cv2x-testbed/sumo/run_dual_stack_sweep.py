#!/usr/bin/env python3
"""
X4 dual-stack migration sweep (WP 1.1; pre-registration in
docs/research-expansion/results/P1.1.md).

Adoption 0..100% in steps of 10, N seeds per level, --simulate-style mock
mobility with real crypto. Primary faults are revoked before first contact;
the secondary (exploratory) sweep revokes at mid-run.

Writes results/dual_stack/dual_stack_sweep.{json,csv} and migration_curve.png.

    python3 run_dual_stack_sweep.py                    # 30 vehicles, 5 s, N=30
    python3 run_dual_stack_sweep.py --seeds 2 --levels 0 50 100 --no-secondary
"""

import argparse
import csv
import datetime as _dt
import json
import platform
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

from dual_stack import POLICIES, RunConfig, run_once  # noqa: E402

OUT_DIR = HERE / "results" / "dual_stack"


def _q(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    i = min(len(xs) - 1, max(0, int(round(p / 100 * (len(xs) - 1)))))
    return xs[i]


def _r(x, n=4):
    return None if x is None else round(x, n)


def _ratio(a, b):
    return None if not a or not b else statistics.median(a) / statistics.median(b)


def aggregate(level: int, runs):
    pooled = {}
    for r in runs:
        for k, v in r.samples.items():
            pooled.setdefault(k, []).extend(v)
    clean = sum(r.counts["clean_delivered"] for r in runs)
    row = {
        "adoption_pct": level, "runs": len(runs),
        "dual_vehicles_per_run": runs[0].n_dual,
        "faulted_vehicles_per_run": len(runs[0].faults["F-PKI"]) + len(runs[0].faults["F-SSI"]),
        "delivered": sum(r.counts["delivered"] for r in runs),
        "clean_delivered": clean,
        "bytes_per_bsm_mean": _r(statistics.fmean(pooled["bytes"]), 1),
        "sig_bytes_per_bsm_mean": _r(statistics.fmean(pooled["sig_bytes"]), 2),
        "policies": {},
    }
    for p in POLICIES:
        v = pooled[f"verify_{p.value}"]
        dec = {d: sum(r.counts["clean_decisions"][p.value][d] for r in runs)
               for d in ("act", "advisory", "reject")}
        row["policies"][p.value] = {
            "verify_ms_mean": _r(statistics.fmean(v)), "verify_ms_median": _r(statistics.median(v)),
            "verify_ms_p95": _r(_q(v, 95)),
            "actionable_pct": _r(100 * dec["act"] / clean, 2) if clean else None,
            "advisory_pct": _r(100 * dec["advisory"] / clean, 2) if clean else None,
            "rejected_pct": _r(100 * dec["reject"] / clean, 2) if clean else None,
            "revoked_sender_bsms_acted": {f: sum(r.counts["fault_acted"][f][p.value] for r in runs)
                                          for f in ("F-PKI", "F-SSI")},
        }
    det = {}
    for f in ("F-PKI", "F-SSI"):
        n = sum(r.counts["fault_delivered"][f] for r in runs)
        d = sum(r.counts["fault_disagreements"][f] for r in runs)
        det[f] = {"delivered": n, "flagged": d, "rate": _r(d / n, 6) if n else None}
    row["shadow_detection"] = det
    row["shadow_false_disagreements"] = sum(r.counts["clean_disagreements"] for r in runs)
    row["h7_cost_ratio_all_dual"] = _r(_ratio(pooled["shadow_dual"], pooled["ssi_dual"]))
    row["h7_cost_ratio_clean_dual"] = _r(_ratio(pooled["shadow_dual_clean"], pooled["ssi_dual_clean"]))
    row["ssi_path_ms_median_dual"] = _r(statistics.median(pooled["ssi_dual"])) if pooled["ssi_dual"] else None
    row["shadow_ms_median_dual"] = _r(statistics.median(pooled["shadow_dual"])) if pooled["shadow_dual"] else None
    return row


def sweep(levels, seeds, vehicles, duration, fault_mode, log=print):
    rows = []
    for lv in levels:
        t0 = time.time()
        runs = [run_once(RunConfig(lv / 100, s, vehicles, duration, fault_mode)) for s in seeds]
        rows.append(aggregate(lv, runs))
        log(f"[{fault_mode}] adoption {lv:3d}%: {len(runs)} runs in {time.time() - t0:.1f}s")
    return rows


def h7_verdict(rows):
    flagged = sum(r["shadow_detection"][f]["flagged"] for r in rows for f in ("F-PKI", "F-SSI"))
    total = sum(r["shadow_detection"][f]["delivered"] for r in rows for f in ("F-PKI", "F-SSI"))
    ratios = {r["adoption_pct"]: r["h7_cost_ratio_all_dual"] for r in rows
              if r["h7_cost_ratio_all_dual"] is not None}
    a = total > 0 and flagged == total
    b = bool(ratios) and all(v < 2.0 for v in ratios.values())
    return {"detection_flagged": flagged, "detection_delivered": total,
            "detection_rate": _r(flagged / total, 6) if total else None,
            "clause_a_detection_100pct": a,
            "cost_ratio_by_level": ratios, "clause_b_ratio_lt_2": b,
            "verdict": "PASS" if (a and b) else "FAIL"}


def write_csv(path, rows, mode):
    with open(path, "a", newline="") as fh:
        w = csv.writer(fh)
        for r in rows:
            for p in POLICIES:
                pp = r["policies"][p.value]
                w.writerow([mode, r["adoption_pct"], p.value, r["runs"], r["dual_vehicles_per_run"],
                            pp["verify_ms_mean"], pp["verify_ms_median"], pp["verify_ms_p95"],
                            r["bytes_per_bsm_mean"], r["sig_bytes_per_bsm_mean"],
                            pp["actionable_pct"], pp["advisory_pct"],
                            r["shadow_detection"]["F-PKI"]["rate"], r["shadow_detection"]["F-SSI"]["rate"],
                            r["h7_cost_ratio_all_dual"]])


def plot(path, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x = [r["adoption_pct"] for r in rows]
    colors = {"ACCEPT_EITHER": "#1f77b4", "SHADOW": "#d62728", "CUTOVER": "#2ca02c"}
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    for p in POLICIES:
        ax[0].plot(x, [r["policies"][p.value]["verify_ms_mean"] for r in rows], "o-",
                   color=colors[p.value], label=p.value)
        ax[2].plot(x, [r["policies"][p.value]["actionable_pct"] for r in rows], "o-",
                   color=colors[p.value], label=p.value)
    ax[0].set(title="Verify cost per delivered BSM", xlabel="Dual-stack adoption (%)", ylabel="mean ms")
    ax[1].plot(x, [r["bytes_per_bsm_mean"] for r in rows], "o-", color="#555")
    ax[1].set(title="Bytes per BSM (JSON envelope)", xlabel="Dual-stack adoption (%)", ylabel="bytes")
    ax[2].set(title="Fault-free BSMs actionable", xlabel="Dual-stack adoption (%)", ylabel="%", ylim=(-2, 102))
    ax[0].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3)
    fig.suptitle("X4 dual-stack migration curve (simulate mode, real crypto; proposed register #68)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--levels", type=int, nargs="+", default=list(range(0, 101, 10)))
    ap.add_argument("--seeds", type=int, default=30, help="N seeds per level (1..N)")
    ap.add_argument("--vehicles", type=int, default=30)
    ap.add_argument("--duration", type=float, default=5.0, help="simulated seconds")
    ap.add_argument("--no-secondary", action="store_true", help="skip the mid-run revocation sweep")
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    args = ap.parse_args()

    seeds = list(range(1, args.seeds + 1))
    t0 = time.time()
    primary = sweep(args.levels, seeds, args.vehicles, args.duration, "pre_contact")
    secondary = [] if args.no_secondary else sweep(args.levels, seeds, args.vehicles,
                                                   args.duration, "mid_run")
    sys.path.insert(0, str(ROOT / "tools" / "run_identity"))
    from stamp import stamp  # shared run stamp (WM-2 A2): commit, code_dirty, scope
    out = {
        "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "python_version": platform.python_version(),
        **stamp(__file__),
        "scenario": "X4 dual-stack intersection (WP 1.1)",
        "register": "proposed register #68 (not V status)",
        "preregistration": "docs/research-expansion/results/P1.1.md",
        "condition": ("--simulate: mock mobility and in-process radio; real ECDSA P-256 / secp256k1 / VC "
                      "verification timed with perf_counter on one host; one process, sequential"),
        "design": {"levels_pct": args.levels, "seeds": seeds, "vehicles": args.vehicles,
                   "duration_s": args.duration, "bsm_hz": 10,
                   "fault_vehicles": "1 F-PKI + 1 F-SSI among dual-stack vehicles (2 + 2 when >= 10 dual)",
                   "bytes_note": "compact JSON envelope (PEM certificate and VC attached on every BSM); "
                                 "not an IEEE 1609.2 / J2735 ASN.1 encoding"},
        "h7": h7_verdict(primary),
        "primary_pre_contact": primary,
        "secondary_mid_run": secondary,
        "wall_s": round(time.time() - t0, 1),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "dual_stack_sweep.json").write_text(json.dumps(out, indent=2) + "\n")
    csv_path = args.out / "dual_stack_sweep.csv"
    with open(csv_path, "w", newline="") as fh:
        csv.writer(fh).writerow(["fault_mode", "adoption_pct", "policy", "runs", "dual_vehicles",
                                 "verify_ms_mean", "verify_ms_median", "verify_ms_p95",
                                 "bytes_per_bsm_mean", "sig_bytes_per_bsm_mean", "actionable_pct",
                                 "advisory_pct", "shadow_detect_F_PKI", "shadow_detect_F_SSI",
                                 "h7_cost_ratio"])
    write_csv(csv_path, primary, "pre_contact")
    write_csv(csv_path, secondary, "mid_run")
    plot(args.out / "migration_curve.png", primary)
    print(json.dumps(out["h7"], indent=2))


if __name__ == "__main__":
    main()
