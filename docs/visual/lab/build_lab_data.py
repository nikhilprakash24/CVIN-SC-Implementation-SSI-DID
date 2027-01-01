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

CAV_DIR = "cv2x-testbed/cav/traces"
CAV = {  # key -> trace file; one traced run each, not results of record
    "c1_k10": "c1_platoon__k10__seed1__ssi", "c1_main": "c1_platoon__main__seed1__ssi",
    "c2": "c2_eebl__main__seed1__ssi", "c3": "c3_intersection__main__seed1__ssi",
    "c4": "c4_preemption__main__seed1__ssi", "c5": "c5_merge__main__seed1__ssi", "c6": "c6_grid__main__seed1__ssi",
}
WIN = 0.5  # seconds per window of message counts


def cav(key):
    """One CAV trace, cut down for the browser: thinned positions, and message counts and sample links per window."""
    rel = f"{CAV_DIR}/{CAV[key]}.jsonl.gz"
    ids, role, rogue, stations, steps, sig, events, revoke = {}, {}, [], [], [], [], [], []
    wins, cur, last_sig, revoked_at = {}, {}, None, {}
    tot = {"tx": 0, "rx": 0, "ok": 0, "cold": 0, "rej": 0, "why": {}, "kinds": {}, "atk": {}, "rv": [0, 0]}
    raw_steps = []

    def idx(name):
        if name not in ids:
            ids[name] = len(ids)
        return ids[name]

    def win(t):
        k = int(t / WIN + 1e-9)
        if k not in wins:
            wins[k] = {"k": {}, "why": {}, "links": {}, "atk": {}, "rv": [0, 0]}
        return wins[k]

    with gzip.open(ROOT / rel, "rt") as f:
        for line in f:
            e = json.loads(line)
            t = e["type"]
            if t == "header":
                hdr = e
            elif t == "enroll":
                i = idx(e["id"])
                if str(e.get("vtype", "")).startswith("role:"):
                    role[i] = e["role"]
                    if e.get("rogue_issuer"):
                        rogue.append(i)
                    if e.get("x") is not None:
                        stations.append([i, round(e["x"], 1), round(-e["y"], 1)])
            elif t == "step":
                raw_steps.append([e["t"], [[idx(q["id"]), round(q["x"], 1), round(-q["y"], 1), round(q.get("heading", 90))] for q in e["vehicles"]]])
                sg = e.get("signals")
                if sg and sg != last_sig:
                    sig.append([e["t"], sg])
                    last_sig = sg
            elif t == "tx":
                cur[e["msg"]] = (idx(e["from"]), e["kind"])
                w = win(e["t"])
                w["k"].setdefault(e["kind"], [0, 0, 0, 0])[0] += 1
                tot["kinds"].setdefault(e["kind"], [0, 0, 0])[0] += 1
                tot["tx"] += 1
            elif t == "rx":
                frm, kind = cur[e["msg"]]
                to, w = idx(e["to"]), win(e["t"])
                c, tk = w["k"].setdefault(kind, [0, 0, 0, 0]), tot["kinds"].setdefault(kind, [0, 0, 0])
                tot["rx"] += 1
                after = frm in revoked_at and e["t"] >= revoked_at[frm]
                if e["ok"]:
                    cold = e["path"] == "cold"
                    c[1] += 1; tk[1] += 1; tot["ok"] += 1
                    if cold:
                        c[2] += 1; tot["cold"] += 1
                    flag = 1 if cold else (0 if kind == "BSM" else 2)
                    if after:
                        w["rv"][0] += 1; tot["rv"][0] += 1
                else:
                    why = e.get("why") or "rejected"
                    c[3] += 1; tk[2] += 1; tot["rej"] += 1
                    w["why"][why] = w["why"].get(why, 0) + 1
                    tot["why"][why] = tot["why"].get(why, 0) + 1
                    flag = 3
                    if after:
                        w["rv"][1] += 1; tot["rv"][1] += 1
                n = sum(1 for k in w["links"] if k[2] == flag)
                if n < (30 if flag == 0 else 80):
                    w["links"][(frm, to, flag)] = 1
            elif t == "attack":
                w = win(e["t"])
                a = w["atk"].setdefault(e["id"], [e["reason"], 0, 0, []])
                a[1] += 1; a[2] += 1 if e["rejected"] else 0
                to = idx(e["to"])
                if to not in a[3]:
                    a[3].append(to)
                ta = tot["atk"].setdefault(e["id"], [0, 0, e["reason"], e["layer"]])
                ta[0] += 1; ta[1] += 1 if e["rejected"] else 0
            elif t == "scenario":
                events.append([e["t"], e["event"], e.get("who") or e.get("to") or "", e.get("signal") or ""])
            elif t == "revoke":
                revoked_at[idx(e["station"])] = e["t"]
                revoke.append([e["t"], idx(e["station"])])
    n_entries = sum(len(s[1]) for s in raw_steps)
    every = next(n for n in (1, 2, 5, 10, 20) if n_entries / n <= 20000)
    steps = [s for i, s in enumerate(raw_steps) if (i + 1) % every == 0 or i == 0]
    lanes = [[l["width"], [[round(x, 1), round(-y, 1)] for x, y in l["shape"]]] for ed in hdr["edges"] for l in ed["lanes"]]
    names = [n for n, _ in sorted(ids.items(), key=lambda kv: kv[1])]
    sig_pos = {}
    for j in (sig[0][1] if sig else {}):
        m = [r for r in hdr["rsus"] if r["id"].endswith("_" + j)] or (hdr["rsus"] if len(hdr["rsus"]) == 1 else [])
        if m:
            sig_pos[j] = [m[0]["x"], -m[0]["y"]]
    out_w = [[round((k + 1) * WIN, 2), w["k"], w["why"], [list(l) for l in w["links"]], [[i] + a for i, a in w["atk"].items()], w["rv"]]
             for k, w in sorted(wins.items())]
    return {"file": rel, "title": hdr["title"], "scenario": hdr["scenario"], "arm": hdr["arm"], "refresh_k": hdr["refresh_k"],
            "seed": hdr["seed"], "commit": hdr["environment"]["git_commit"], "duration": hdr["duration_s"], "radius": hdr["radius_m"],
            "caveat": hdr["caveat"], "win": WIN, "step_every": every, "lanes": lanes, "ids": names,
            "role": {str(k): v for k, v in role.items()}, "rogue": rogue, "stations": stations, "steps": steps,
            "sig": sig, "sigPos": sig_pos, "wins": out_w, "events": events, "revoke": revoke, "totals": tot}

def routes(rec):
    """Demonstration routes: the page data and the printed guide, with record values filled in."""
    src = json.loads((HERE / "routes.json").read_text())
    for rt in src["routes"]:
        for st in rt["stops"]:
            for k in st["cite"]:
                if k not in rec:
                    raise SystemExit(f"routes.json: unknown record key {k}")
    js = "window.LAB_ROUTES = " + json.dumps(src["routes"], indent=1, ensure_ascii=False) + ";\n"
    md = ["# Demonstration Guide: Showing the Lab to Professors", "",
          "Generated by `docs/visual/lab/build_lab_data.py` from `lab/routes.json` and the results of record. Do not edit by hand.", "",
          "Each route is a walk through `docs/visual/lab/exhibits.html` for one kind of audience. Open the page with the link",
          "under the route name: it shows the same notes beside the exhibit, one stop at a time.", "",
          "How to run a stop: say the line, press **Next step** until the tour ends, point at the record table, then take the question.",
          "", "**Show mode.** Press `s`, or the Show mode button, for a clean screen for the room. The right arrow, space or a slide clicker",
          "advances one tour step and moves to the next stop when the tour is done. Left goes back a stop. `p` shows your notes,",
          "`a` runs the route by itself, `f` is full screen, `Esc` leaves. The clock turns orange when the route runs over its time.",
          "A recording of the committee route on autoplay is in `lab/show/committee.mp4`, as a backup if the live page fails.",
          "Remake it with `node docs/visual/lab/show_record.js committee`.", "",
          "**Handouts.** `lab/show/handout_<route>.pdf` is a printed sheet for the people watching: a still, the question, the",
          "measured values and the expected question for each stop. Remake them with `node docs/visual/lab/make_handout.js`.", "",
          "E exhibits are a browser re-implementation. R exhibits replay one recorded SUMO run. Only the record tables are measured results.", "",
          "| Route | For | Stops | Time |", "|---|---|---|---|"]
    for rt in src["routes"]:
        md.append(f"| [{rt['name']}](#{rt['id']}) | {rt['who']} | {len(rt['stops'])} | {rt['minutes']} min |")
    for rt in src["routes"]:
        md += ["", f'<a id="{rt["id"]}"></a>', f"## {rt['name']} ({rt['minutes']} minutes)", "",
               f"**For:** {rt['who']}", "", f"**Open the page at:** `exhibits.html#route-{rt['id']}`", "", f"**Opening line:** {rt['open']}", ""]
        for i, st in enumerate(rt["stops"], 1):
            md += [f"### Stop {i}: {st['ex'].upper()}, {st['depth']} depth", "", f"**Say:** {st['say']}", ""]
            if st["cite"]:
                md += ["| Cite | Value | Register row | Source |", "|---|---|---|---|"]
                md += [f"| {rec[k]['claim']} | {rec[k]['value']} | {rec[k]['row']} | `{rec[k]['src']}` |" for k in st["cite"]]
                md.append("")
            md += [f"**Expect:** {st['ask']}", "", f"**Answer:** {st['answer']}", ""]
        md += [f"**Closing line:** {rt['close']}"]
    return js, "\n".join(md) + "\n"


def main():
    rec = record()
    rjs, guide = routes(rec)
    files = {
        "record.js": "window.LAB_RECORD = " + json.dumps(rec, indent=1, ensure_ascii=False) + ";\n",
        "routes.js": rjs, "../DEMO_GUIDE.md": guide,
        "trace.js": "window.LAB_TRACE = " + json.dumps(trace(), separators=(",", ":")) + ";\n",
    }
    if (ROOT / CAV_DIR).is_dir():
        for key in CAV:
            files[f"cav_{key}.js"] = f"(window.LAB_CAV = window.LAB_CAV || {{}})[{key!r}] = " + json.dumps(cav(key), separators=(",", ":")) + ";\n"
    bad = 0
    for name, text in files.items():
        p = (HERE / name).resolve()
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
