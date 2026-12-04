#!/usr/bin/env python3
"""Phase 8 visual QA: does every committed figure still follow from its trace?

    python3 docs/visual/qa/check_figures.py [--workdir DIR]

The checks:
  A. Regenerate. Re-run each figure's documented command (docs/visual/FIGURES.md)
     into a scratch directory and compare it pixel for pixel with the committed PNG.
  B. Captions. Recount from the traces every number FIGURES.md, the deck and the
     poster quote.
  C. Provenance. Every figure directory names a committed trace, and the trace
     header is clean (code_dirty false). The renderer's footer carries the
     mobility source and the radio caveat.
  D. Colour. Record, per figure family, that each colour has a word beside it
     (legend, label or tick text). This is a reviewed table, not image analysis.

Exit status 0 only when A, B and C all pass. Writes qa/QA_REPORT.md.
"""
import argparse
import collections
import gzip
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[3]
VIS = ROOT / "docs" / "visual"
FIG = VIS / "figures"
TR = VIS / "traces"
VIZ = ROOT / "cv2x-testbed" / "sumo" / "viz"
PY = sys.executable

# (committed dir, trace, extra args) -- exactly the commands in FIGURES.md
RENDERS = [
    ("sim_50v_20s_seed6", "sim_50v_20s_seed6.jsonl.gz", ["--t", "0", "10", "15", "--focus", "veh_001"]),
    ("sim_50v_20s_seed1", "sim_50v_20s_seed1.jsonl.gz", ["--only", "F3", "F5"]),
    ("sumo_traci_60s", "sumo_traci_60s.jsonl.gz", ["--t", "15", "45", "--focus", "platoon_leader"]),
    ("sim_50v_20s_seed6_rogue_uncredentialed", "sim_50v_20s_seed6_rogue_uncredentialed.jsonl.gz",
     ["--t", "12", "--focus", "rogue_001", "--only", "F1", "F2", "F8", "F9", "--receiver", "veh_035"]),
    ("sim_50v_20s_seed6_rogue_replay", "sim_50v_20s_seed6_rogue_replay.jsonl.gz", ["--only", "F9"]),
    ("sim_50v_20s_seed6_rogue_tamper", "sim_50v_20s_seed6_rogue_tamper.jsonl.gz", ["--only", "F9"]),
]

# D. colour carries a word everywhere (reviewed 2026-11-30 on the committed PNGs)
COLOUR_REVIEW = {
    "F1 road frame": "legend names SSI, PKI, cold, warm, rejected; rogue is labelled ROGUE",
    "F2 contact matrix": "legend names warm, cold, rejected; peer tick labels coloured by layer, and the axis label says blue = SSI, ochre = PKI",
    "F3 latency strip": "legend names each population and path; budget lines labelled in text",
    "F4 attack board": "each row says REJECTED or ACCEPTED in words",
    "F5 cold vs warm": "panel titles name the population; legend names cold and warm",
    "F6 safety events": "legend names FCW and EEBL",
    "F7 packet anatomy": "fields labelled in the bars; legend names each group",
    "F8 cold stages": "legend names every stage; rows name the population",
    "F9 rejections": "rows are reason words; ACCEPTED row in words",
    "cold map": "legend names SSI and PKI receivers",
    "pairs": "header line says what each panel is; right panel carries the F1 legend",
}


def load(trace):
    ev = collections.defaultdict(list)
    for line in gzip.open(TR / trace, "rt"):
        r = json.loads(line)
        ev[r["type"]].append(r)
    return ev


def compare(a, b):
    ia, ib = np.asarray(Image.open(a).convert("RGB")), np.asarray(Image.open(b).convert("RGB"))
    if ia.shape != ib.shape:
        return False, f"size {ia.shape[1]}x{ia.shape[0]} vs {ib.shape[1]}x{ib.shape[0]}"
    diff = np.any(ia != ib, axis=2).mean()
    return diff == 0, ("identical" if diff == 0 else f"{diff:.4%} of pixels differ")


def check_a(work):
    rows = []
    for d, trace, extra in RENDERS:
        out = work / d
        subprocess.run([PY, str(VIZ / "thesis_figures.py"), str(TR / trace), "--out", str(out), *extra],
                       check=True, capture_output=True)
        for png in sorted((FIG / d).glob("*.png")):
            new = out / png.name
            if not new.exists():
                rows.append((f"{d}/{png.name}", False, "not produced by the documented command"))
                continue
            ok, why = compare(png, new)
            rows.append((f"{d}/{png.name}", ok, why))
    # cold map
    out = work / "coldmap" / "coldmap_sumo_traci_60s.png"
    subprocess.run([PY, str(VIZ / "sumo_views.py"), "coldmap", str(TR / "sumo_traci_60s.jsonl.gz"), "--out", str(out)],
                   check=True, capture_output=True)
    ok, why = compare(FIG / "sumo_coldmap" / "coldmap_sumo_traci_60s.png", out)
    rows.append(("sumo_coldmap/coldmap_sumo_traci_60s.png", ok, why))
    # SUMO-GUI frame / trace pairs
    out = work / "pairs"
    subprocess.run([PY, str(VIZ / "sumo_views.py"), "pairs", str(TR / "sumo_gui_45s.jsonl.gz"),
                    str(VIS / "sumo_frames"), "--out", str(out)], check=True, capture_output=True)
    for png in sorted((FIG / "pairs").glob("*.png")):
        ok, why = compare(png, out / png.name)
        rows.append((f"pairs/{png.name}", ok, why))
    return rows


def check_b():
    rows = []

    def eq(label, got, want):
        rows.append((label, got == want, f"trace {got}, quoted {want}"))

    s6 = load("sim_50v_20s_seed6.jsonl.gz")
    rx = s6["rx"]
    eq("seed 6 receiver-side verifications (V-6, replay counter)", len(rx), 50818)
    pop = {e["id"]: e["pop"] for e in s6["enroll"]}
    eq("seed 6 vehicles SSI / PKI (V-1)", (sum(p == "ssi" for p in pop.values()), sum(p == "pki" for p in pop.values())), (35, 15))
    sender = {t["msg"]: t["from"] for t in s6["tx"]}
    lat = collections.defaultdict(list)
    for r in rx:
        if r["ok"]:
            lat[(pop.get(sender[r["msg"]]), r["path"])].append(r["verify_ms"])

    def med_p95(xs):
        xs = sorted(xs)
        return len(xs), round(xs[len(xs) // 2], 3), round(xs[min(len(xs) - 1, int(0.95 * len(xs)))], 3)
    eq("V-7 SSI cold n/median/p95", med_p95(lat[("ssi", "cold")]), (219, 0.436, 0.613))
    eq("V-7 SSI warm n/median/p95", med_p95(lat[("ssi", "warm")]), (37064, 0.183, 0.315))
    eq("V-7 PKI cold n/median/p95", med_p95(lat[("pki", "cold")]), (152, 0.26, 0.344))
    eq("V-7 PKI warm n/median/p95", med_p95(lat[("pki", "warm")]), (13383, 0.11, 0.167))
    apps = collections.Counter(s["app"] for s in s6["safety"])
    eq("V-9 seed 6 FCW / EEBL", (apps["FCW"], apps["EEBL"]), (23, 1))
    v2v = [a for a in s6["attack"] if a["id"].endswith("_rejected")]
    eq("V-8 attacks rejected", (sum(a["rejected"] for a in v2v), len(v2v)), (7, 7))

    tr = load("sumo_traci_60s.jsonl.gz")
    eq("V-4 TraCI cold verifications", sum(1 for r in tr["rx"] if r["ok"] and r["path"] == "cold"), 252)
    eq("V-4 TraCI vehicles", len(tr["enroll"]), 26)
    eq("replay_sumo counter", len(tr["rx"]), 46363)

    for mode, want in (("uncredentialed", (617, 617, 0)), ("replay", (517, 500, 17)), ("tamper", (517, 517, 0))):
        ev = load(f"sim_50v_20s_seed6_rogue_{mode}.jsonl.gz")
        rogue_msgs = {t["msg"] for t in ev["tx"] if t.get("attack")}
        rr = [r for r in ev["rx"] if r["msg"] in rogue_msgs]
        eq(f"Phase 5 {mode}: receptions / rejected / accepted", (len(rr), sum(not r["ok"] for r in rr), sum(r["ok"] for r in rr)), want)
    ev = load("sim_50v_20s_seed6_rogue_tamper.jsonl.gz")
    rogue_msgs = {t["msg"] for t in ev["tx"] if t.get("attack")}
    why = collections.Counter(r.get("why") for r in ev["rx"] if r["msg"] in rogue_msgs and not r["ok"])
    eq("Phase 5 tamper reasons signature / binding", (why["signature"], why["binding"]), (500, 17))

    ev = load("sim_50v_20s_seed6_rogue_uncredentialed.jsonl.gz")
    st = collections.defaultdict(list)
    popu = {e["id"]: e["pop"] for e in ev["enroll"]}
    snd = {t["msg"]: t["from"] for t in ev["tx"]}
    for r in ev["rx"]:
        if r.get("stages"):
            st[popu.get(snd[r["msg"]])].append(r["stages"]["credential_ms"])
    medcred = {p: round(sorted(v)[len(v) // 2], 3) for p, v in st.items()}
    eq("V-15 credential-stage medians SSI / PKI", (medcred.get("ssi"), medcred.get("pki")), (0.259, 0.126))

    pk = json.loads((FIG / "packet_anatomy" / "F7_packet_anatomy.json").read_text())["populations"]
    eq("V-11 packet totals SSI / PKI", (pk["ssi"]["total_bytes"], pk["pki"]["total_bytes"]), (1739, 882))
    eq("V-11 SSI credential bytes", next(f["bytes"] for f in pk["ssi"]["fields"] if f["field"] == "credential"), 1408)
    return rows


def check_c():
    rows = []
    src = (VIZ / "thesis_figures.py").read_text()
    rows.append(("renderer footer carries the radio caveat", "no radio channel, no MAC" in src, "provenance() string"))
    rows.append(("renderer footer carries the mobility source", "mode {meta['mode']}" in src, "provenance() string"))
    for d, trace, _ in RENDERS:
        hdr = json.loads(gzip.open(TR / trace, "rt").readline())
        env = hdr.get("environment", {})
        rows.append((f"{d}: trace committed, schema, clean code",
                     (TR / trace).exists() and hdr.get("schema") == "cvin-v2v-trace/1" and env.get("code_dirty") is False,
                     f"commit {str(env.get('git_commit'))[:7]}, code_dirty {env.get('code_dirty')}"))
    figs = (VIS / "FIGURES.md").read_text()
    for v in [f"V-{i}" for i in range(1, 17)]:
        rows.append((f"FIGURES.md has {v}", f"**{v} " in figs, ""))
    rows.append(("FIGURES.md states the radio caveat", "no radio channel" in figs.lower() or "no radio" in figs.lower(), ""))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", default=None)
    a = ap.parse_args()
    work = pathlib.Path(a.workdir or tempfile.mkdtemp(prefix="visual_qa_"))
    A, B, C = check_a(work), check_b(), check_c()
    ok = all(r[1] for r in A + B + C)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    import matplotlib
    import PIL
    lines = [f"# Visual QA report (Phase 8)\n",
             f"Generated by `docs/visual/qa/check_figures.py` at commit `{head}`, matplotlib {matplotlib.__version__}, "
             f"Pillow {PIL.__version__}. **Overall: {'PASS' if ok else 'FAIL'}.**\n"]
    for title, rows in (("A. Regenerated from the documented command, compared pixel for pixel", A),
                        ("B. Numbers quoted in captions, deck and poster, recounted from the traces", B),
                        ("C. Provenance and caveats", C)):
        lines += [f"\n## {title}\n", "| Item | Result | Detail |", "|---|---|---|"]
        lines += [f"| {n} | {'pass' if k else '**FAIL**'} | {w} |" for n, k, w in rows]
    lines += ["\n## D. Colour never carries meaning alone (reviewed)\n", "| Figure | How each colour is named |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in COLOUR_REVIEW.items()]
    lines += ["\n**Not checked pixel for pixel:**\n",
              "- **F7 (packet anatomy).** Its footer stamps the commit it was rendered at, so the "
              "image changes with every commit. Its byte counts are checked in B from the committed JSON.",
              "- **Deck and poster.** They embed the committed PNGs unchanged, so A covers their figures. "
              "Their quoted numbers are checked in B.",
              "- **Illustrations (P1–P4).** They carry no data; see `illustrations/README.md`."]
    (VIS / "qa" / "QA_REPORT.md").write_text("\n".join(lines) + "\n")
    fails = [r for r in A + B + C if not r[1]]
    print(f"A {sum(r[1] for r in A)}/{len(A)}  B {sum(r[1] for r in B)}/{len(B)}  C {sum(r[1] for r in C)}/{len(C)}")
    for r in fails:
        print("FAIL", r)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
