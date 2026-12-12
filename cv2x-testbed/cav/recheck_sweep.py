#!/usr/bin/env python3
"""The re-check sweep (docs/cav-scenarios/PREREGISTRATION.md, amendment A4; hypotheses K-1 to K-4).

How often must a receiver re-check revocation, and what does each choice cost? The unchanged engine
runs C1 (truck platoon) and C6 (congested grid) with a revocation re-check every k messages, for
k in 1, 3, 10, 30 and never, on the same seeds, inside one session. The configurations of one seed
run back to back, in an order rotated by seed, so that each ratio to "never" is paired closely in time.

    python3 cav/recheck_sweep.py --work DIR            # run what is missing in DIR, one run at a time
    python3 cav/recheck_sweep.py --work DIR --collect  # write cav/results_k/recheck_sweep.json
    python3 -m cav.recheck_sweep --one c1_platoon 10 7 --out FILE   # one run (used by the driver)

The driver may be stopped and started again: a finished run is a file in DIR and is not repeated.
Every run records the commit and the code state it ran from; --collect refuses a mixed or dirty set.
Latency is measured, so runs are never parallel.
"""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTBED = HERE.parent
sys.path.insert(0, str(TESTBED))
sys.path.insert(0, str(TESTBED / "sumo"))

SCENARIOS = ("c1_platoon", "c6_grid")
KS = (1, 3, 10, 30, None)            # None: never re-check (the reference of every ratio)
RUNS = 20
BOOTSTRAP_SEED = 20261211
# the headroom each scenario is judged on: the tightest high-rate class (pre-registration, section 2)
H_KEY = {"c1_platoon": "PCM.{st}.H.extra_0ms", "c6_grid": "BSM.{st}.H.extra_0ms"}
EXPOSURE_LAYERS = ("SSI-role", "SSI-vehicle")
REVOKED = "p3"
POLICY_MIN_RATIO, POLICY_MAX_SECONDS = 0.90, 1.0          # K-3
REPLICATION_INTERVAL = (0.885, 0.958)                     # K-4: register #67's interval for C6, k = 10


def label(k):
    return "never" if k is None else str(k)


def order_for(seed):
    """The configurations of one seed, rotated by seed so no configuration always runs first."""
    cfgs = [(s, k) for s in SCENARIOS for k in KS]
    r = (seed - 1) % len(cfgs)
    return cfgs[r:] + cfgs[:r]


def one(scenario, k, seed):
    from cav.engine import Engine
    from cav.registry import SCENARIOS as CLASSES
    return Engine(CLASSES[scenario](), seed, arm=f"sweep_k{label(k)}", refresh_every=k).run()


def median(vals):
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def analyse(rows, runs, boot):
    """rows: {(scenario, k_label, seed): compact row}. Returns (table, verdicts). `boot(values)` gives
    the 95 % interval of the median."""
    table = {}
    for sc in SCENARIOS:
        table[sc] = {}
        for k in KS:
            kl = label(k)
            entry = {}
            for st in ("SSI", "PKI"):
                key = H_KEY[sc].format(st=st)
                h = [rows[(sc, kl, s)][key] for s in range(1, runs + 1)]
                ref = [rows[(sc, "never", s)][key] for s in range(1, runs + 1)]
                ratio = [a / b for a, b in zip(h, ref)]
                entry[st] = {"headroom": {"median": median(h), "ci95": boot(h)},
                             "ratio_to_never": {"median": median(ratio), "ci95": boot(ratio),
                                                "min": min(ratio), "max": max(ratio)}}
            if sc == "c1_platoon":
                for layer in EXPOSURE_LAYERS:
                    acc = [rows[(sc, kl, s)][f"exposure.{REVOKED}|{layer}.accepted_max"] for s in range(1, runs + 1)]
                    sec = [rows[(sc, kl, s)][f"exposure.{REVOKED}|{layer}.seconds_max"] for s in range(1, runs + 1)]
                    entry[layer] = {"accepted_after_revocation": {"median": median(acc), "max": max(acc)},
                                    "seconds": {"median": median(sec), "max": max(sec)}}
            table[sc][kl] = entry
    finite = [label(k) for k in KS if k is not None]
    v = {}
    worst = {kl: max(table["c1_platoon"][kl][layer]["accepted_after_revocation"]["max"] for layer in EXPOSURE_LAYERS)
             for kl in finite}
    v["K-1"] = {"statement": "C1, both SSI layers, every k: messages accepted after the revocation (worst receiver, "
                             "largest over runs) are fewer than k",
                "observed": worst, "verdict": "PASS" if all(worst[kl] < int(kl) for kl in finite) else "FAIL"}
    mono = {}
    for sc in SCENARIOS:
        seq = [table[sc][kl]["SSI"]["ratio_to_never"]["median"] for kl in finite]
        mono[sc] = {"ratios": dict(zip(finite, seq)), "non_decreasing": all(b >= a for a, b in zip(seq, seq[1:]))}
    v["K-2"] = {"statement": "SSI: the median paired ratio of headroom to 'never' does not fall as k grows",
                "observed": mono, "verdict": "PASS" if all(m["non_decreasing"] for m in mono.values()) else "FAIL"}
    ok_k = []
    for kl in finite:
        e = table["c1_platoon"][kl]
        if (e["SSI"]["ratio_to_never"]["median"] >= POLICY_MIN_RATIO
                and all(e[layer]["seconds"]["max"] <= POLICY_MAX_SECONDS for layer in EXPOSURE_LAYERS)):
            ok_k.append(kl)
    v["K-3"] = {"statement": f"C1, SSI: some swept k keeps at least {POLICY_MIN_RATIO} of platoon-control headroom and "
                             f"bounds exposure on both layers at {POLICY_MAX_SECONDS} s",
                "observed": {"k_meeting_both": ok_k}, "verdict": "PASS" if ok_k else "FAIL"}
    r10 = table["c6_grid"]["10"]["SSI"]["ratio_to_never"]["median"]
    v["K-4"] = {"statement": f"C6, SSI, k = 10: the median ratio lies inside register #67's interval {list(REPLICATION_INTERVAL)}",
                "observed": {"ratio": r10},
                "verdict": "PASS" if REPLICATION_INTERVAL[0] <= r10 <= REPLICATION_INTERVAL[1] else "FAIL"}
    return table, v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--one", nargs=3, metavar=("SCENARIO", "K", "SEED")); ap.add_argument("--out")
    ap.add_argument("--work"); ap.add_argument("--collect", action="store_true")
    ap.add_argument("--runs", type=int, default=RUNS)
    a = ap.parse_args()
    if a.one:
        sc, k, seed = a.one[0], (None if a.one[1] == "never" else int(a.one[1])), int(a.one[2])
        Path(a.out).write_text(json.dumps(one(sc, k, seed), default=float))
        return 0
    from cav.run_cav_stats import compact
    from run_v2v_stats import bootstrap_ci_of_median, environment_header
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    env = environment_header(producer=__file__)
    seeds = list(range(1, a.runs + 1))

    def path(sc, k, seed):
        return work / f"{sc}__k{label(k)}__{seed}.json"

    if not a.collect:
        if not env["code_clean"]:
            raise SystemExit("the producing code is not clean: commit first (runs of record come from clean code)")
        for seed in seeds:
            for sc, k in order_for(seed):
                out = path(sc, k, seed)
                if out.exists():
                    continue
                raw = work / "raw.json"
                p = subprocess.run([sys.executable, "-m", "cav.recheck_sweep", "--one", sc, label(k), str(seed),
                                    "--out", str(raw)], cwd=TESTBED, capture_output=True, text=True)
                if p.returncode != 0:
                    raise RuntimeError(f"{sc} k={label(k)} seed {seed} failed:\n{p.stderr[-4000:]}")
                r = json.loads(raw.read_text())
                row = compact(r)
                row.update({"k": label(k), "scenario": sc, "commit": env["commit"], "code_clean": env["code_clean"],
                            "date_utc": env["date_utc"], "refresh_every": r["config"]["refresh_every"]})
                tmp = out.with_suffix(".tmp")
                tmp.write_text(json.dumps(row, sort_keys=True, default=float))
                tmp.rename(out)
                print(f"seed {seed:2d} {sc:11s} k={label(k):5s} wall={row['wall_s']:.0f}s "
                      f"H_SSI={row.get(H_KEY[sc].format(st='SSI'))}", flush=True)
        print("all runs present", flush=True)
        return 0

    rows = {}
    for seed in seeds:
        for sc, k in order_for(seed):
            rows[(sc, label(k), seed)] = json.loads(path(sc, k, seed).read_text())
    commits = {r["commit"] for r in rows.values()}
    if len(commits) != 1 or not all(r["code_clean"] for r in rows.values()):
        raise SystemExit(f"mixed or dirty runs: commits {sorted(commits)}")
    for (sc, kl, _s), r in rows.items():
        want = None if kl == "never" else int(kl)
        if r["refresh_every"] != want:
            raise SystemExit(f"{sc} k={kl}: the run used refresh_every={r['refresh_every']}")
    rng = random.Random(BOOTSTRAP_SEED)
    table, verdicts = analyse(rows, a.runs, lambda v: bootstrap_ci_of_median(v, n_boot=10000, rng=rng))
    env["commit"], env["code_clean"] = commits.pop(), True
    env["date_utc_first_run"] = min(r["date_utc"] for r in rows.values())
    env["date_utc_last_run"] = max(r["date_utc"] for r in rows.values())
    doc = {"environment": env, "study": "re-check sweep (amendment A4)", "scenarios": list(SCENARIOS),
           "k": [label(k) for k in KS], "runs": a.runs, "seeds": seeds, "jobs": 1,
           "headroom_class": {sc: H_KEY[sc].split(".")[0] for sc in SCENARIOS},
           "order": "per seed, all configurations back to back, rotated by seed",
           "table": table, "verdicts": verdicts,
           "per_run": [dict(rows[key], seed=key[2]) for key in sorted(rows, key=lambda x: (x[0], x[2], x[1]))]}
    out = HERE / "results_k" / "recheck_sweep.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(doc, indent=1, sort_keys=True, default=float) + "\n")
    for kid, vv in verdicts.items():
        print(kid, vv["verdict"], json.dumps(vv["observed"], default=float)[:300])
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
