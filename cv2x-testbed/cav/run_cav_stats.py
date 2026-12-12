#!/usr/bin/env python3
"""Runs of record for the CAV scenario suite: N seeded runs of one scenario arm, each in its own
process (one SUMO simulation per process), then statistics over the runs.

    python3 cav/run_cav_stats.py c1_platoon main                # 30 runs, seeds 1..30, one at a time
    python3 cav/run_cav_stats.py c4_preemption accept_all --jobs 3
    python3 cav/run_cav_stats.py --all-latency                  # every arm whose latency is of record
    python3 cav/run_cav_stats.py --all-other --jobs 3           # the arms that report counts and outcomes

Output: cav/results/<scenario>__<arm>.json with the environment header (CPU, libraries, commit,
code_clean), one compact row per run, and for every numeric quantity the median over runs with a
95 % bootstrap confidence interval of the median (10,000 resamples, seeded).

Latency arms run with --jobs 1 (refused otherwise): parallel runs share the processor and would
change the measured times. A failed run stops the driver; no run is dropped.
"""
import argparse
import importlib.metadata as md
import json
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTBED = HERE.parent
sys.path.insert(0, str(TESTBED))
sys.path.insert(0, str(TESTBED / "sumo"))

from cav.registry import ARMS, LATENCY_ARMS  # noqa: E402
from run_v2v_stats import bootstrap_ci_of_median, environment_header  # noqa: E402

RUNS = 30
BOOTSTRAP_SEED = 20261130
H_KEYS = ("extra_0ms", "extra_1ms", "extra_10ms", "extra_100ms")
HIGH_RATE_MIN = 1000     # deliveries per run: below this a per-run p99 is the worst sample, not a percentile


def compact(r):
    """The scalars of one run."""
    row = {"seed": r["seed"], "wall_s": r["wall_s"], "vehicles": r["vehicles_seen"],
           "sumo_warnings": r["sumo"]["warnings"], "net_sha256": r["sumo"]["net_sha256"],
           "evicted_live": sum(r["replay_cache_evicted_live"].values())}
    ld = r["load"]["neighbours_in_range"]
    if ld:
        row["load.neighbours.median"], row["load.neighbours.max"] = ld["median"], ld["max"]
    fc = r["first_contact"]
    row["first_contact.pairs"] = fc["pairs"]
    if fc["distance_m"]:
        row["first_contact.distance_m.median"] = fc["distance_m"]["median"]
    for st, s in fc["cold_ms"].items():
        if s:
            row[f"first_contact.cold_ms.{st}.median"], row[f"first_contact.cold_ms.{st}.p95"] = s["median"], s["p95"]
    scenario_h = {}
    for name, c in r["classes"].items():
        for st, s in c["stacks"].items():
            k = f"{name}.{st}"
            row[f"{k}.deliveries"], row[f"{k}.accepted"] = s["deliveries"], s["accepted"]
            row[f"{k}.rejected"] = sum(s["rejected"].values())
            for field, short in (("sign_ms", "sign"), ("verify_warm_ms", "warm"), ("verify_cold_ms", "cold"),
                                 ("sign_plus_verify_ms", "auth")):
                d = s[field]
                if d:
                    for q in ("median", "p95", "p99"):
                        row[f"{k}.{short}.{q}"] = d[q]
                    row[f"{k}.{short}.n"] = d["n"]
            if s.get("share_of_budget"):
                row[f"{k}.share.p99"] = s["share_of_budget"]["p99"]
            q = s.get("queue")
            if q:
                row[f"{k}.sojourn.p99"] = q["sojourn_ms_at_s1"]["p99"]
                row[f"{k}.utilisation"] = q["utilisation_at_s1"]
                for hk in H_KEYS:
                    if q["headroom"][hk] is not None:
                        row[f"{k}.H.{hk}"] = q["headroom"][hk]
                if c["critical"] and q["headroom"]["extra_0ms"] is not None and s["deliveries"] >= HIGH_RATE_MIN:
                    scenario_h[st] = min(scenario_h.get(st, float("inf")), q["headroom"]["extra_0ms"])
    for st, h in scenario_h.items():
        row[f"scenario.H.{st}"] = h
    if len(scenario_h) == 2:
        row["scenario.H.ratio_PKI_over_SSI"] = scenario_h["PKI"] / scenario_h["SSI"]
    for tag, a in r["attacks"].items():
        row[f"attack.{tag}.sent"], row[f"attack.{tag}.rejected"] = a["sent"], a["rejected"]
        row[f"attack.{tag}.reasons"] = "+".join(sorted(a["reasons"]))
    for key, e in r["revocation_exposure"].items():
        row[f"exposure.{key}.accepted_max"] = e["accepted_max"]
        row[f"exposure.{key}.seconds_max"] = e["seconds_max"]
        row[f"exposure.{key}.still_accepted_at_end"] = e["still_accepted_at_end"]
        row[f"exposure.{key}.receivers"] = e["receivers"]
    for key, v in r["scenario_summary"].items():
        if isinstance(v, bool) or v is None:
            row[f"summary.{key}"] = v
        elif isinstance(v, (int, float)):
            row[f"summary.{key}"] = v
        elif isinstance(v, dict):
            for k2, v2 in v.items():
                if isinstance(v2, (int, float)) or v2 is None:
                    row[f"summary.{key}.{k2}"] = v2
    return row


def statistics(rows):
    rng = random.Random(BOOTSTRAP_SEED)
    out = {}
    keys = sorted({k for row in rows for k in row})
    for k in keys:
        vals = [row[k] for row in rows if k in row and isinstance(row[k], (int, float)) and not isinstance(row[k], bool)]
        if k in ("seed",) or not vals:
            continue
        lo, hi = bootstrap_ci_of_median(vals, n_boot=10000, rng=rng)
        s = sorted(vals)
        out[k] = {"n": len(vals), "median": s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2,
                  "ci95": [lo, hi], "min": s[0], "max": s[-1], "sum": sum(vals)}
    return out


def one_run(scenario, arm, seed, tmp):
    out = Path(tmp) / f"{scenario}__{arm}__{seed}.json"
    p = subprocess.run([sys.executable, "-m", "cav.run_one", scenario, arm, str(seed), "--out", str(out)],
                       cwd=TESTBED, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{scenario} {arm} seed {seed} failed:\n{p.stdout[-2000:]}\n{p.stderr[-4000:]}")
    return json.loads(out.read_text())


def run_arm(scenario, arm, runs, jobs, results_dir):
    if (scenario, arm) in LATENCY_ARMS and jobs != 1:
        raise SystemExit(f"{scenario} {arm} is a latency arm: it runs with --jobs 1")
    env = environment_header(producer=__file__)
    seeds = list(range(1, runs + 1))
    with tempfile.TemporaryDirectory() as tmp:
        if jobs == 1:
            results = [one_run(scenario, arm, s, tmp) for s in seeds]
        else:
            with ThreadPoolExecutor(max_workers=jobs) as ex:
                results = list(ex.map(lambda s: one_run(scenario, arm, s, tmp), seeds))
    rows = [compact(r) for r in results]
    first = results[0]
    for p in ("eclipse-sumo", "traci", "libsumo", "sumolib"):
        try:
            env["libraries"][p] = md.version(p)
        except md.PackageNotFoundError:
            env["libraries"][p] = None
    doc = {
        "environment": env,
        "scenario": scenario, "arm": arm, "title": first["title"],
        "latency_of_record": (scenario, arm) in LATENCY_ARMS,
        "runs": runs, "seeds": seeds, "jobs": jobs, "config": first["config"], "sumo_version": first["sumo"]["version"],
        "classes": {n: {k: c[k] for k in ("kind", "period_s", "budget_ms", "budget_source", "critical")}
                    for n, c in first["classes"].items()},
        "statistics": statistics(rows),
        "per_run": rows,
    }
    results_dir.mkdir(parents=True, exist_ok=True)
    out = results_dir / f"{scenario}__{arm}.json"
    out.write_text(json.dumps(doc, indent=1, sort_keys=True, default=float) + "\n")
    st = doc["statistics"]
    print(f"{scenario:16s} {arm:16s} runs={runs} code_clean={env['code_clean']} "
          f"H_SSI={st.get('scenario.H.SSI', {}).get('median')} H_PKI={st.get('scenario.H.PKI', {}).get('median')} -> {out.name}",
          flush=True)
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", nargs="?"); ap.add_argument("arm", nargs="?")
    ap.add_argument("--runs", type=int, default=RUNS); ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--all-latency", action="store_true"); ap.add_argument("--all-other", action="store_true")
    ap.add_argument("--results-dir", default=str(HERE / "results"))
    a = ap.parse_args()
    todo = []
    if a.all_latency:
        todo = [(s, arm) for s in ARMS for arm in ARMS[s] if (s, arm) in LATENCY_ARMS]
    elif a.all_other:
        todo = [(s, arm) for s in ARMS for arm in ARMS[s] if (s, arm) not in LATENCY_ARMS]
    elif a.scenario and a.arm:
        todo = [(a.scenario, a.arm)]
    else:
        ap.error("give a scenario and an arm, or --all-latency, or --all-other")
    for s, arm in todo:
        run_arm(s, arm, a.runs, a.jobs, Path(a.results_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
