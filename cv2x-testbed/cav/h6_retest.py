#!/usr/bin/env python3
"""H-6b: the re-test of H-6 as worded (docs/cav-scenarios/PREREGISTRATION.md, amendment A3).

    python3 cav/h6_retest.py [--runs 30] [--jobs 3]
    python3 -m cav.h6_retest --one SEED --out FILE     # one run (used by the driver)

Runs C1 main with the unchanged engine and reads its delivery trace per receiver. For the revoked
platoon member and each SSI layer, a receiver is *trusting* if it accepted a message of that layer
from the member before the revocation, *late* if its first such message arrives at or after it.
Writes cav/results_h6/h6_retest.json. Counts only: no latency is reported, so runs may be parallel.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTBED = HERE.parent
sys.path.insert(0, str(TESTBED))
sys.path.insert(0, str(TESTBED / "sumo"))

SCENARIO, ARM, WHO = "c1_platoon", "main", "p3"
LAST_WINDOW_S = 1.0


def analyse(deliveries, t_rev, t_end):
    """deliveries: (tau, receiver, layer, ok) of the revoked member's messages under SSI, any order."""
    out = {}
    for layer in ("SSI-role", "SSI-vehicle"):
        per = {}
        for tau, rx, lay, ok in sorted(d for d in deliveries if d[2] == layer):
            per.setdefault(rx, []).append((tau, ok))
        trusting = {rx for rx, m in per.items() if any(ok and tau < t_rev for tau, ok in m)}
        late = {rx for rx, m in per.items() if m[0][0] >= t_rev}
        other = set(per) - trusting - late            # heard it before the revocation but never accepted it
        refusing = sorted(rx for rx in trusting if any((not ok) and tau >= t_rev for tau, ok in per[rx]))
        silent = sorted(rx for rx in trusting
                        if not any(ok and tau >= t_end - LAST_WINDOW_S for tau, ok in per[rx]))
        out[layer] = {
            "trusting": len(trusting), "trusting_refusing_after": len(refusing),
            "trusting_not_accepting_in_last_window": len(silent),
            "late": len(late), "late_refusing_first": sum(1 for rx in late if not per[rx][0][1]),
            "late_accepting_any": sum(1 for rx in late if any(ok for _t, ok in per[rx])),
            "other": len(other),
            "holds": bool(trusting) and not refusing and not silent,
        }
    return out


def one(seed):
    from cav.engine import STACKS
    from cav.registry import make
    eng = make(SCENARIO, ARM, seed)
    eng.run()
    t_rev = eng.revoked_at[WHO]
    kinds = {i: eng.scenario.classes[name].kind for name, i in eng._cls_index.items()}
    who = eng._index[WHO]
    ssi = STACKS.index("SSI")
    dl = [(tau, eng._names[rx], "SSI-role" if kinds[ci] == "role" else "SSI-vehicle", bool(ok))
          for tau, rx, tx, ci, si, _ms, _cold, ok, in_stats, _slow in eng.deliv
          if tx == who and si == ssi and in_stats]
    return {"seed": seed, "revoked_at_s": t_rev, "duration_s": eng.duration_s,
            "member_messages_under_ssi": len(dl), "layers": analyse(dl, t_rev, eng.duration_s)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=30); ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--one", type=int); ap.add_argument("--out")
    a = ap.parse_args()
    if a.one is not None:
        Path(a.out).write_text(json.dumps(one(a.one)))
        return 0
    from run_v2v_stats import environment_header
    env = environment_header(producer=__file__)

    def run(seed, tmp):
        out = Path(tmp) / f"h6_{seed}.json"
        p = subprocess.run([sys.executable, "-m", "cav.h6_retest", "--one", str(seed), "--out", str(out)],
                           cwd=TESTBED, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"seed {seed} failed:\n{p.stderr[-3000:]}")
        return json.loads(out.read_text())

    seeds = list(range(1, a.runs + 1))
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=a.jobs) as ex:
        rows = list(ex.map(lambda s: run(s, tmp), seeds))
    summary = {}
    for layer in ("SSI-role", "SSI-vehicle"):
        L = [r["layers"][layer] for r in rows]
        summary[layer] = {
            "runs": len(L), "runs_holding": sum(1 for x in L if x["holds"]),
            "trusting_receivers_total": sum(x["trusting"] for x in L),
            "trusting_refusing_after_total": sum(x["trusting_refusing_after"] for x in L),
            "trusting_not_accepting_in_last_window_total": sum(x["trusting_not_accepting_in_last_window"] for x in L),
            "runs_with_a_late_receiver": sum(1 for x in L if x["late"]),
            "late_receivers_total": sum(x["late"] for x in L),
            "late_refusing_first_total": sum(x["late_refusing_first"] for x in L),
            "late_accepting_any_total": sum(x["late_accepting_any"] for x in L),
            "other_receivers_total": sum(x["other"] for x in L),
        }
    ok = all(s["runs_holding"] == s["runs"] for s in summary.values())
    doc = {"environment": env, "hypothesis": "H-6b", "scenario": SCENARIO, "arm": ARM, "revoked": WHO,
           "runs": len(rows), "seeds": seeds, "jobs": a.jobs, "last_window_s": LAST_WINDOW_S,
           "threshold": "every run, both layers: a trusting receiver exists, none refuses after the revocation, "
                        "each accepts in the last second",
           "summary": summary, "verdict": "PASS" if ok else "FAIL", "per_run": rows}
    out = HERE / "results_h6" / "h6_retest.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(f"H-6b {doc['verdict']} code_clean={env['code_clean']}: " + json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
