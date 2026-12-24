#!/usr/bin/env python3
"""Attack board for the six CAV scenarios, grouped by scenario and attack.

Reads the results of record (cv2x-testbed/cav/results/verdicts.json, hypothesis
H-4) and draws one row per kind of forged message: what it was, which layer
refused it, the reason, and how many were sent and refused over every arm and
run. Nothing is re-run.

    python3 docs/visual/figures/cav_attack_board.py
"""
import json
from collections import OrderedDict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
SRC = "cv2x-testbed/cav/results/verdicts.json"
OUT = ROOT / "docs/visual/figures/cav"
PAPER, INK, INK2, MUTED, LINE, SPRAY, SSI = "#fcfcfb", "#0b0b0b", "#3a3a38", "#77756f", "#d0cec7", "#e23600", "#2a78d6"
MONO = "DejaVu Sans Mono"
SCEN = {"C1": "C1 Truck platoon", "C2": "C2 Hard-braking warning", "C3": "C3 Signalised intersection",
        "C4": "C4 Signal priority", "C5": "C5 Ramp merge", "C6": "C6 Urban grid"}
WHAT = {
    "ghost_join_request": "Join request from a vehicle with no valid platoon credential",
    "ghost_member_pcm": "Platoon control message from a vehicle that is not a member",
    "replay_after_2s": "Genuine brake warning replayed two seconds later",
    "replay_in_window": "Genuine brake warning replayed inside the freshness window",
    "tampered_warning": "Brake warning altered after signing",
    "map_only_rsu": "Signal phase from a unit permitted to send maps only",
    "other_rsu": "Signal phase from a genuine unit of another junction",
    "rogue_rsu": "Signal phase from a unit with an untrusted issuer",
    "tampered_spat": "Signal phase altered after signing",
    "unauthorised_preemption": "Priority request with an untrusted emergency credential",
    "replayed_answer": "Old merge answer replayed",
    "tampered_answer": "Merge answer altered after signing",
    "replay_flood": "Flood of replayed safety messages",
}
WHY = {"credential_invalid": "credential does not verify", "rejected": "signature or freshness",
       "not_permitted": "message type not permitted", "binding": "bound to another junction", "wrong_key": "signed by the wrong key"}


def rows():
    h4 = json.loads((ROOT / SRC).read_text())["hypotheses"]["H-4"]
    g = OrderedDict()
    for r in h4["rows"]:
        e = g.setdefault((r["scenario"], r["attack"]), {"sent": 0, "rej": 0, "layers": set(), "reasons": set(), "runs": 0})
        e["sent"] += r["sent"]; e["rej"] += r["rejected"]; e["runs"] += r["runs_with_attack"]
        e["layers"].add(r["layer"]); e["reasons"] |= set(r["reasons"])
    return h4, g


def main():
    h4, g = rows()
    lines, last = [], None
    for (sc, atk), e in g.items():
        if sc != last:
            lines.append(("head", sc)); last = sc
        lines.append(("row", atk, e))
    n = len(lines)
    fig = plt.figure(figsize=(11, 0.42 * n + 1.9), facecolor=PAPER)
    ax = fig.add_axes([0.02, 0.06, 0.96, 0.80]); ax.set_xlim(0, 100); ax.set_ylim(n, -1.2); ax.axis("off")
    fig.text(0.02, 0.965, "ATTACK BOARD, SIX SCENARIOS", fontsize=15, fontweight="bold", fontfamily=MONO, color=INK, va="top")
    fig.text(0.02, 0.915, f"{h4['rejected_total']:,} of {h4['sent_total']:,} forged or replayed messages refused. "
             f"{len(g)} kinds, every arm and run of the suite. Verdict {h4['verdict']}.", fontsize=9.5, color=INK2, va="top")
    cols = [(1, "FORGED MESSAGE", "left"), (56, "REFUSED BY", "left"), (66, "REASON", "left"), (89, "SENT", "right"), (99, "REFUSED", "right")]
    for x, t, ha in cols:
        ax.text(x, -0.6, t, fontsize=7.5, fontfamily=MONO, color=MUTED, ha=ha, va="center")
    for i, l in enumerate(lines):
        if l[0] == "head":
            ax.plot([0, 100], [i - 0.45, i - 0.45], color=INK, lw=1.2)
            ax.text(0, i + 0.05, SCEN[l[1]].upper(), fontsize=9, fontweight="bold", fontfamily=MONO, color=INK, va="center")
            continue
        _, atk, e = l
        ok = e["rej"] == e["sent"]
        ax.plot([0, 100], [i + 0.5, i + 0.5], color=LINE, lw=0.6)
        ax.text(1, i, WHAT.get(atk, atk), fontsize=9.5, color=INK, va="center")
        ax.text(56, i, " + ".join(sorted(e["layers"])), fontsize=8.5, fontfamily=MONO, color=SSI if "ROLE" in e["layers"] else INK2, va="center")
        ax.text(66, i, ", ".join(WHY.get(r, r) for r in sorted(e["reasons"])), fontsize=8.5, color=INK2, va="center")
        ax.text(89, i, f"{e['sent']:,}", fontsize=9.5, fontfamily=MONO, color=INK, ha="right", va="center")
        ax.text(99, i, f"{e['rej']:,}", fontsize=9.5, fontfamily=MONO, fontweight="bold", color=INK if ok else SPRAY, ha="right", va="center")
    fig.text(0.02, 0.025, f"Results of record: {SRC}, hypothesis H-4 ({h4['passed']} of {h4['of']} rows pass). "
             "ROLE is the credential's permission check, on the SSI stack only; PKI + SSI rows were sent under both stacks.",
             fontsize=7, color=MUTED, va="bottom")
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"cav_attack_board.{ext}", dpi=200, facecolor=PAPER, metadata={"CreationDate": None} if ext == "pdf" else None)
    print(f"wrote {OUT.relative_to(ROOT)}/cav_attack_board.png and .pdf: {len(g)} kinds, {h4['rejected_total']:,} of {h4['sent_total']:,}")


if __name__ == "__main__":
    main()
