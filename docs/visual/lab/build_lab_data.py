#!/usr/bin/env python3
"""Build the lab's data files from the results of record.

    python3 docs/visual/lab/build_lab_data.py           # write record.js, trace.js
    python3 docs/visual/lab/build_lab_data.py --check   # fail if either is stale

record.js  window.LAB_RECORD: every thesis number the lab shows, with the
           file it was read from. Nothing in the page is typed by hand.
trace.js   window.LAB_TRACE: one committed cvin-v2v-trace/1 trace, packed for
           the "play the record" exhibit. Counts are exact; positions are
           thinned to every second step.
"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
TRACE = "docs/visual/traces/sim_50v_20s_seed6_rogue_replay.jsonl.gz"


def load(rel):
    return json.loads((ROOT / rel).read_text())


def r(x, n=3):
    return None if x is None else round(float(x), n)


def record():
    snap = "docs/figures/dashboard_snapshot.json"
    s = load(snap)
    verd = "cv2x-testbed/cav/results/verdicts.json"
    h = load(verd)["hypotheses"]
    sweep = "cv2x-testbed/cav/results_k/recheck_sweep.json"
    k = load(sweep)
    dual = "cv2x-testbed/sumo/results/dual_stack/dual_stack_sweep.json"
    d = load(dual)["h7"]
    toll = "cv2x-testbed/results/x1_toll_corridor.json"
    x = load(toll)
    v, inf = s["v2v"]["per_population"], s["infrastructure"]
    out = {}

    def put(key, row, claim, value, src):
        out[key] = {"row": row, "claim": claim, "value": value, "src": src}

    v2v = s["v2v"]["source"]["path"]
    for pop in ("ssi", "pki"):
        P = pop.upper()
        put(f"{pop}_cold", "#27", f"{P} first-contact verification, median", f"{r(v[pop]['cold']['median'])} ms", v2v)
        put(f"{pop}_warm", "#27", f"{P} cached verification, median", f"{r(v[pop]['warm']['median'])} ms", v2v)
        put(f"{pop}_sign", "#27", f"{P} signing, median", f"{r(v[pop]['sign']['median'])} ms", v2v)
    istats = inf["source_stats"]["path"]
    put("i1", "#44", "Signal message against vehicle message, cached verify cost ratio", f"{r(inf['I1']['ratio_median'])}", istats)
    put("i2", "#45", "Infrastructure attack checks behaving as expected", f"{inf['I2']['checks']} checks, {inf['I2']['runs_all_as_expected']} of {inf['I2']['runs']} runs", istats)
    put("i5", "#48", "Controller to roadside unit to vehicle, cryptography cost", f"{r(inf['I5']['controller_to_vehicle_ms'])} ms", istats)
    for kk, row in inf["I3"]["per_k"].items():
        if row["bound"] is not None:
            put(f"i3_k{kk}", "#46", f"Signal messages accepted from a revoked roadside unit, re-check every {kk}", f"max {row['max']}, bound {row['bound']}", inf["source_revocation"]["path"])
    put("h4", "#64", "Attack messages refused, all scenarios", f"{h['H-4']['rejected_total']:,} of {h['H-4']['sent_total']:,}", verd)
    for sc in ("C1", "C2", "C3", "C4", "C5", "C6"):
        rows = [q for q in h["H-4"]["rows"] if q["scenario"] == sc]
        put(f"h4_{sc}", "#64", f"{sc} attack messages refused ({', '.join(sorted({q['attack'] for q in rows}))})",
            f"{sum(q['rejected'] for q in rows):,} of {sum(q['sent'] for q in rows):,}", verd)
        for q in h["H-1"]["rows"]:
            if q["scenario"] == sc:
                put(f"h1_{sc}_{q['class']}_{q['stack']}", "#63",
                    f"{sc} {q['class']} {q['stack']}: identity share of the {q['budget_ms']:.0f} ms budget, median",
                    f"{100 * q['share_median']:.2f} %", verd)
        for q in h["H-2"]["rows"]:
            if q["scenario"] == sc:
                put(f"h2_{sc}_{q['stack']}", "#63", f"{sc} {q['stack']}: headroom, median (threshold 10, {q['verdict']})",
                    f"{q['headroom_median']:.1f}", verd)
    for q in h["H-5"]["rows"]:
        put(f"h5_{q['arm']}", "#65", f"{q['scenario']}: accepted after revocation, re-check every {q['k']}",
            f"max {q['accepted_max_over_runs']}, median {q['accepted_median']:.0f}", verd)
    put("h6", "#65", "No re-check: every trusting receiver still accepts the revoked identity at the end", h["H-6"]["verdict"], verd)
    h7 = h["H-7"]
    put("h7_main", "#66", "Emergency vehicle travel time with verified priority, median", f"{h7['travel_time_main_s']['median']} s", verd)
    put("h7_none", "#66", f"Without priority (runs cut off at {h7['travel_time_no_preemption_s_censored_at']:.0f} s, {h7['no_preemption_unfinished_runs']} of 30 unfinished)", f"≥ {h7['no_preemption_median_s']:.0f} s", verd)
    put("h7_save", "#66", "Time saved by verified priority, median", f"≥ {h7['saving_s']['median']} s", verd)
    put("h8a", "#66", "Priority grants to an unauthorised sender", f"{h['H-8']['a_grants_to_intruder_main_total']}", verd)
    put("h8c", "#66", "Extra cross-street wait if every request were accepted, median", f"{r(h['H-8']['c_difference_s']['median'], 2)} s", verd)
    put("h9", "#67", "C6 SSI headroom kept with re-check every 10, median ratio", f"{r(h['H-9']['ratio_SSI']['median'])}", verd)
    put("h10", "#67", f"C6 headroom under replay flood against normal, median ratio ({h['H-10']['flood_sent_total']:,} flood messages)",
        f"SSI {r(h['H-10']['ratio']['SSI']['median'])}, PKI {r(h['H-10']['ratio']['PKI']['median'])}", verd)
    for kk in ("1", "3", "10", "30"):
        c = k["table"]["c1_platoon"][kk]
        put(f"k{kk}", "#69", f"C1 accepted after revocation, re-check every {kk} (vehicle layer, worst receiver)",
            f"max {c['SSI-vehicle']['accepted_after_revocation']['max']}", sweep)
        put(f"k{kk}_head", "#69", f"C1 SSI headroom against never re-checking, re-check every {kk}, median ratio",
            f"{r(c['SSI']['ratio_to_never']['median'])}", sweep)
    for name, q in k["verdicts"].items():
        put(f"kv_{name}", "#69", q["statement"], q["verdict"], sweep)
    ratios = list(d["cost_ratio_by_level"].values())
    put("x4_detect", "X4, not in the register", "Dual stack: messages with one bad signature that were flagged", f"{d['detection_flagged']:,} of {d['detection_delivered']:,}", dual)
    put("x4_ratio", "X4, not in the register", "Dual stack: verify cost against the SSI path alone, by adoption level (bound 2)", f"{min(ratios):.2f} to {max(ratios):.2f}", dual)
    put("x1_ssi", "X1, not in the register", f"Toll corridor {x['corridor']}: credential lane admitted", f"{x['ssi_lane']['admitted']} of {x['ssi_lane']['vehicles']}", toll)
    put("x1_denied", "X1, not in the register", "Credential lane denied", ", ".join(x["ssi_lane"]["denied"]), toll)
    put("x1_read", "X1, not in the register", "Gantry read, median (presentation check and one ledger read)", f"{r(x['ssi_lane']['read_ms_median'], 1)} ms", toll)
    put("x1_rev", "X1, not in the register", "Revenue reconciled across both lanes", f"{x['reconciled_revenue_cusd']} cUSD", toll)
    m = s["mobi_sweep"]
    for b in ("MOBI-VID-V2", "CVIN-Combined", "ERC-1056"):
        q = m["backends"][b]
        put(f"mobi_{b}", "MOBI backends", f"{b}: gas for birth, lifecycle event, third-party attestation",
            f"{q['birthAttestation']['gas']:,} / {q['lifecycleEvent']['gas']:,} / {q['thirdPartyAttestation']['gas']:,}", m["source"]["path"])
    p = s["pseudonyms"]
    put("pseudo", "#38", "Pseudonym pool: linkability verdict, gas verdict", f"{p['linkability_verdict']}, {p['gas_verdict']}", p["source"]["path"])
    return out


def trace():
    hdr, ids, steps, tx, cur = None, {}, [], [], {}
    counts = {"tx": 0, "rx": 0, "cold": 0, "warm": 0, "rejected": 0, "why": {}}
    nstep = 0
    with gzip.open(ROOT / TRACE, "rt") as f:
        for line in f:
            e = json.loads(line)
            t = e["type"]
            if t == "header":
                hdr = {k: e[k] for k in ("schema", "mobility", "seed", "vehicles", "radius_m", "net")}
                hdr["commit"] = e["environment"]["git_commit"]
            elif t == "enroll":
                ids[e["id"]] = [len(ids), e["pop"]]
            elif t == "step":
                if nstep % 2 == 0:
                    steps.append([e["t"], [[ids[q["id"]][0], round(q["x"]), round(q["y"] - 500, 1)] for q in e["vehicles"] if q["id"] in ids]])
                nstep += 1
            elif t == "tx":
                cur[e["msg"]] = row = [e["t"], ids[e["from"]][0], 1 if e.get("attack") else 0, []]
                tx.append(row)
                counts["tx"] += 1
            elif t == "rx" and e["msg"] in cur and e["to"] in ids:
                why = e.get("why") or ""
                cur[e["msg"]][3].append([ids[e["to"]][0], 0 if e["path"] == "cold" else 1, 1 if e["ok"] else 0, why])
                counts["rx"] += 1
                if not e["ok"]:
                    counts["rejected"] += 1
                    counts["why"][why] = counts["why"].get(why, 0) + 1
                else:
                    counts["cold" if e["path"] == "cold" else "warm"] += 1
    pops = [p for _i, p in sorted(ids.values())]
    return {"file": TRACE, "header": hdr, "pops": pops, "steps": steps, "tx": tx, "counts": counts}


def main():
    files = {
        "record.js": "window.LAB_RECORD = " + json.dumps(record(), indent=1, ensure_ascii=False) + ";\n",
        "trace.js": "window.LAB_TRACE = " + json.dumps(trace(), separators=(",", ":")) + ";\n",
    }
    bad = 0
    for name, text in files.items():
        p = HERE / name
        if "--check" in sys.argv:
            ok = p.exists() and p.read_text() == text
            print(("current  " if ok else "STALE    ") + name)
            bad += not ok
        else:
            p.write_text(text)
            print(f"wrote {name}: {len(text) / 1024:.0f} KB")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
