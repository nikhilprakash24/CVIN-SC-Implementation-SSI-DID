#!/usr/bin/env python3
"""Write docs/cav-scenarios/SCENARIO_CARDS.md from the committed traces in cv2x-testbed/cav/traces/.

One card per scenario: who is on the road, which messages they exchange, and what happens when.
Every count is read from a trace of one run and describes that run only; the suite's results of
record are in CAV_SCENARIO_ATLAS.md. Usage:
    python3 docs/cav-scenarios/make_scenario_cards.py          # write
    python3 docs/cav-scenarios/make_scenario_cards.py --check  # fail if the document is stale
"""
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRACES = ROOT / "cv2x-testbed/cav/traces"
OUT = ROOT / "docs/cav-scenarios/SCENARIO_CARDS.md"
DRAW = {
    "c1_platoon": "the platoon as a chain with its control messages; the joining truck; the ghost's refused join; the revoked member before and after the revocation",
    "c2_eebl": "the lead vehicle's hard braking, the warning spreading to the followers, the replayed warning refused",
    "c3_intersection": "the signal heads with their phases, the SPaT and MAP broadcasts from the controller, each forged signal message and the reason it is refused",
    "c4_preemption": "the emergency vehicle's corridor, each request and grant at the three signals, the intruder's requests refused, the signal phases changing ahead of the vehicle",
    "c5_merge": "the ramp vehicle's request, the answers on the main road, the gap opening, the forged answers refused",
    "c6_grid": "the grid at its densest instant, the number of neighbours in range per vehicle, first contacts as vehicles meet",
}


def card(path):
    h, enroll, tx, rx_ok, rx_bad, why = None, [], Counter(), Counter(), Counter(), defaultdict(Counter)
    timeline, attacks, kind_of, n_step, peak, signals = [], defaultdict(Counter), {}, 0, 0, set()
    xs, ys = [], []
    with gzip.open(path, "rt") as fh:
        for line in fh:
            e = json.loads(line)
            t = e["type"]
            if t == "header":
                h = e
            elif t == "enroll":
                enroll.append(e)
            elif t == "step":
                n_step += 1
                peak = max(peak, len(e["vehicles"]))
                signals.update(e.get("signals", {}))
            elif t == "tx":
                tx[e["kind"]] += 1
                kind_of[e["msg"]] = e["kind"]
            elif t == "rx":
                k = kind_of[e["msg"]]
                (rx_ok if e["ok"] else rx_bad)[k] += 1
                if not e["ok"]:
                    why[k][e["why"]] += 1
            elif t == "scenario":
                extra = ", ".join(f"{k} {v}" for k, v in e.items() if k not in ("type", "t", "event") and not isinstance(v, float))
                timeline.append((e["t"], e["event"].replace("_", " ") + (f" ({extra})" if extra else "")))
            elif t == "revoke":
                timeline.append((e["t"], f"credential of {e['station']} revoked"))
            elif t == "attack":
                a = attacks[(e["id"], e["layer"])]
                a["sent"] += 1
                a["rejected"] += e["rejected"]
                a[f"why:{e['reason'] or 'accepted'}"] += 1
                a.setdefault("first", e["t"])
    for edge in h["edges"]:
        for lane in edge["lanes"]:
            xs += [p[0] for p in lane["shape"]]
            ys += [p[1] for p in lane["shape"]]
    roles = [e for e in enroll if e["vtype"].startswith("role:")]
    L = [f"## {h['scenario'].split('_')[0].upper()}. {h['title']}" + ("" if h["arm"] == "main" else f", arm {h['arm']}"), ""]
    a = L.append
    recheck = f"every {h['refresh_k']} messages" if h["refresh_k"] else "never"
    commit = h["environment"]["git_commit"]
    n_edges, n_sig = len(h["edges"]), len(signals)
    a(f"**Trace:** `cv2x-testbed/cav/traces/{path.name}` (arm `{h['arm']}`, seed {h['seed']}, "
      f"re-check {recheck}, code `{commit}`).")
    a("")
    a(f"- **Road:** {n_edges} edge{'s' if n_edges != 1 else ''} inside {max(xs) - min(xs):.0f} m by {max(ys) - min(ys):.0f} m; "
      f"{n_sig} signalised junction{'s' if n_sig != 1 else ''}. Lane shapes are in the trace header.")
    n_veh = sum(1 for e in enroll if e["vtype"] == "vehicle")
    a(f"- **Run:** {h['duration_s']:.0f} s in steps of {h['step_ms']} ms ({n_step} position frames); "
      f"{n_veh} vehicles enrolled, at most {peak} on the road at once; radio range {h['radius_m']:.0f} m.")
    if roles:
        def role(e):
            fixed = ", fixed station" if e["x"] is not None else ""
            rogue = ", issued by a rogue authority" if e["rogue_issuer"] else ""
            return f"`{e['id']}` ({e['role']}{fixed}{rogue}: may sign {', '.join(e['permitted']) or 'nothing'})"
        a("- **Roles:** " + "; ".join(role(e) for e in roles) + ".")
    a("")
    a("| Message | Layer | Period | Budget | Sent | Accepted | Refused (reason) |")
    a("|---|---|---|---|---|---|---|")
    for name, c in h["classes"].items():
        bad = ", ".join(f"{n} {r}" for r, n in sorted(why[name].items())) or "0"
        period = "event" if c["period_s"] is None else f"{c['period_s'] * 1000:.0f} ms"
        budget = "none" if c["budget_ms"] is None else f"{c['budget_ms']:.0f} ms"
        a(f"| {name} | {c['kind']} | {period} | {budget} | {tx[name]} | {rx_ok[name]} | {bad} |")
    a("")
    if attacks:
        a("**Injected messages** (forged or replayed, presented to a receiver):")
        a("")
        for (tag, layer), c in sorted(attacks.items()):
            reasons = ", ".join(f"{n} {k[4:]}" for k, n in sorted(c.items()) if k.startswith("why:"))
            a(f"- `{tag}` on the {layer} layer: {c['sent']} sent from t = {c['first']:.1f} s, {c['rejected']} refused ({reasons}).")
        a("")
    if timeline:
        a("**Timeline:** " + "; ".join(f"t = {t:.1f} s, {what}" for t, what in sorted(timeline)) + ".")
        a("")
    a(f"**To draw:** {DRAW[h['scenario']]}.")
    a("")
    return "\n".join(L)


def build():
    files = sorted(TRACES.glob("*.jsonl.gz"))
    head = ["# Scenario Cards: the Six CAV Scenarios as One Run Each", "",
            "**Generated by** `docs/cav-scenarios/make_scenario_cards.py` **from the traces in** "
            "`cv2x-testbed/cav/traces/`. Do not edit by hand.", "",
            "Each card describes **one traced run**. Its counts are those of that run and are not results of record; "
            "the measured results of the suite (450 runs) are in `CAV_SCENARIO_ATLAS.md` and register #63 to #69. "
            "The cards exist so that a figure or a replay of a scenario can be planned from what is in its trace. "
            "The SSI-stack trace is shown; the PKI-stack trace of the same run is written by the same command "
            "(`cv2x-testbed/cav/traces/README.md`).", ""]
    return "\n".join(head) + "\n" + "\n".join(card(p) for p in files)


if __name__ == "__main__":
    text = build()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text() != text:
            sys.exit("SCENARIO_CARDS.md is stale: run docs/cav-scenarios/make_scenario_cards.py")
        print("SCENARIO_CARDS.md current")
    else:
        OUT.write_text(text)
        print("->", OUT)
