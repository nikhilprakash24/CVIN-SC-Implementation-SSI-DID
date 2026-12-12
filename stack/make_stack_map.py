#!/usr/bin/env python3
"""Draw the stack map and write the walkthrough index from stack/stack.yaml (plan: docs/PLAN_STACK_WALKTHROUGH.md).

    python3 stack/make_stack_map.py            # writes docs/stack/STACK_MAP.svg and docs/stack/README.md
    python3 stack/make_stack_map.py --check    # exit 1 if either output is stale or a model path is missing

The map is the centre of the walkthrough: one box per component, its id on the box, the id leading to the
component's dossier. Everything drawn is read from the model; the generator holds no number and no date. The two
outputs are generated documents and are never edited by hand.
"""
import pathlib
import sys
import textwrap

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODEL = ROOT / "stack/stack.yaml"
OUT_SVG = ROOT / "docs/stack/STACK_MAP.svg"
OUT_MD = ROOT / "docs/stack/README.md"

INK, INK2, MUTED, GRID, SURF, BAND = "#0b0b0b", "#52514e", "#898781", "#d8d7d0", "#fcfcfb", "#f3f3ee"
BLUE, BLUE_TINT = "#2a78d6", "#e6f0fb"

BOX_W, BOX_H, GAP = 196, 92, 14
LEFT_X, LEFT_W = 36, 1300
RIGHT_X, RIGHT_W = 1366, 300
TOP_Y = 92
TITLE_H = 118


SECTIONS = ["## 1. What it is", "## 2. Why it is secure", "## 3. Why it is needed", "## 4. Why this choice",
            "## 5. The standard build and its consequences", "## 6. Our build against the standard", "## 7. Detail",
            "## 8. Runs and reporting", "## 9. Running it yourself, with other settings", "## 10. Open items"]


def check_dossier(c):
    """A dossier that exists must carry the template's ten sections, in order, and open with its id (plan §4)."""
    p = ROOT / c["dossier"]["path"]
    if not p.exists():
        return []
    text = p.read_text()
    bad = []
    if not text.startswith(f"# {c['id']} "):
        bad.append((c["id"], "dossier", "first line must be '# <id> — <name>'"))
    lines = text.splitlines()
    pos = -1
    for h in SECTIONS:
        i = next((n for n, ln in enumerate(lines) if ln.strip() == h), -1)
        if i < 0:
            bad.append((c["id"], "dossier", f"missing section '{h}'"))
        elif i < pos:
            bad.append((c["id"], "dossier", f"section out of order '{h}'"))
        else:
            pos = i
    return bad


def load():
    m = yaml.safe_load(MODEL.read_text())
    missing = []
    for c in m["components"]:
        for k in ("code", "tests", "results", "docs"):
            for p in c.get(k, []):
                if not (ROOT / p).exists():
                    missing.append((c["id"], k, p))
        missing += check_dossier(c)
    return m, missing


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def dossier_written(c):
    return (ROOT / c["dossier"]["path"]).exists()


def box(x, y, c):
    written = dossier_written(c)
    fill = BLUE_TINT if written else SURF
    dash = "" if written else ' stroke-dasharray="4 3"'
    out = [f'<a href="{c["dossier"]["path"].split("/")[-1]}" xlink:href="{c["dossier"]["path"].split("/")[-1]}">' if written else "<g>"]
    out.append(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" rx="4" fill="{fill}" stroke="{INK2}" stroke-width="1"{dash}/>')
    out.append(f'<rect x="{x}" y="{y}" width="44" height="18" rx="3" fill="{BLUE if written else INK2}"/>')
    out.append(f'<text x="{x + 22}" y="{y + 13}" font-size="10.5" font-weight="700" fill="#fff" text-anchor="middle">{c["id"]}</text>')
    lines = textwrap.wrap(c["name"], 27)[:2]
    for i, ln in enumerate(lines):
        out.append(f'<text x="{x + 8}" y="{y + 36 + i * 14}" font-size="11.5" font-weight="600" fill="{INK}">{esc(ln)}</text>')
    std = textwrap.wrap(c["standard"], 38)[:1][0]
    if len(c["standard"]) > 38:
        std = std.rstrip(",;") + " …"
    out.append(f'<text x="{x + 8}" y="{y + 70}" font-size="9" fill="{INK2}">{esc(std)}</text>')
    status = "dossier" if written else f'dossier: phase {c["dossier"]["phase"]}'
    out.append(f'<text x="{x + 8}" y="{y + 84}" font-size="8.5" fill="{BLUE if written else MUTED}">{status}</text>')
    out.append("</a>" if written else "</g>")
    return "\n".join(out)


def band(x, y, w, title, comps, cols):
    rows = -(-len(comps) // cols)
    h = 34 + rows * (BOX_H + GAP) + 6
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{BAND}" stroke="{GRID}"/>',
           f'<text x="{x + 12}" y="{y + 21}" font-size="12.5" font-weight="700" fill="{INK}" letter-spacing="0.3">{esc(title)}</text>']
    for i, c in enumerate(comps):
        r, k = divmod(i, cols)
        out.append(box(x + 12 + k * (BOX_W + GAP), y + 34 + r * (BOX_H + GAP), c))
    return "\n".join(out), h


def svg(m):
    layers = sorted(m["layers"].items(), key=lambda kv: kv[1]["order"])
    by = {k: [c for c in m["components"] if c["layer"] == k] for k, _ in layers}
    parts, y = [], TOP_Y
    left_cols = (LEFT_W - 24 + GAP) // (BOX_W + GAP)
    for k, meta in layers:
        if k == "CROSS":
            continue
        s, h = band(LEFT_X, y, LEFT_W, meta["title"], by[k], left_cols)
        parts.append(s)
        y += h + 16
    left_bottom = y
    s, h = band(RIGHT_X, TOP_Y, RIGHT_W, m["layers"]["CROSS"]["title"], by["CROSS"], 1)
    parts.append(s)
    bottom = max(left_bottom, TOP_Y + h + 16)
    width = RIGHT_X + RIGHT_W + 36
    height = bottom + TITLE_H + 24
    n_written = sum(dossier_written(c) for c in m["components"])
    head = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="DejaVu Sans, Helvetica, Arial, sans-serif">',
            f'<rect width="{width}" height="{height}" fill="{SURF}"/>',
            f'<text x="{LEFT_X}" y="40" font-size="20" font-weight="700" fill="{INK}">The stack as built — every part of the implementation, by layer</text>',
            f'<text x="{LEFT_X}" y="62" font-size="11.5" fill="{INK2}">Each box is one component of this repository. Its id (W-nn) names its dossier in docs/stack/. Shaded boxes have a dossier; dashed boxes name the phase in which theirs is written. Layer numbers follow the full-stack atlas (L1 primitives … L7 application).</text>']
    # title block
    ty = bottom + 8
    tb = [f'<rect x="{LEFT_X}" y="{ty}" width="{width - 2 * LEFT_X}" height="{TITLE_H}" fill="{SURF}" stroke="{INK2}"/>',
          f'<line x1="{LEFT_X}" y1="{ty + 30}" x2="{width - LEFT_X}" y2="{ty + 30}" stroke="{GRID}"/>',
          f'<text x="{LEFT_X + 12}" y="{ty + 20}" font-size="12" font-weight="700" fill="{INK}">STACK MAP — CVIN self-sovereign vehicle identity, the implementation of this repository</text>',
          f'<text x="{width - LEFT_X - 12}" y="{ty + 20}" font-size="10.5" fill="{INK2}" text-anchor="end">Rev {esc(m["revision"])}</text>',
          f'<text x="{LEFT_X + 12}" y="{ty + 50}" font-size="10" fill="{INK2}">Generated by stack/make_stack_map.py from stack/stack.yaml; do not edit. {len(m["components"])} components; {n_written} with a dossier. Plan: docs/PLAN_STACK_WALKTHROUGH.md. Runner: stack/run_stack.py (profiles in stack/profiles/).</text>',
          f'<text x="{LEFT_X + 12}" y="{ty + 68}" font-size="10" fill="{INK2}">Reading order of a dossier: what it is · why it is secure · why it is needed · why this choice · the standard build and its consequences · our build against the standard · detail · runs and reporting · running it yourself · open items.</text>',
          f'<text x="{LEFT_X + 12}" y="{ty + 86}" font-size="10" fill="{INK2}">Cross-references on each dossier: register rows (#n, docs/MEASUREMENT_CONDITIONS.md), drawings (BP-nnn, docs/blueprints/), atlas rows (IMP-, docs/roots/phase2/), defects (Dn, docs/DEFECT_LOG.md).</text>',
          f'<text x="{LEFT_X + 12}" y="{ty + 104}" font-size="10" fill="{MUTED}">What the map does not show: the baselines run in process and touch no ledger; L3 (agreement) and L4 (economics) are the Hardhat development chain here, a consortium chain in the design; nothing has run on a public network yet (register §1, M2).</text>']
    return "\n".join(head + parts + tb + ["</svg>"]) + "\n"


def md(m):
    layers = sorted(m["layers"].items(), key=lambda kv: kv[1]["order"])
    n_written = sum(dossier_written(c) for c in m["components"])
    L = ["# The Stack Walkthrough — index",
         "",
         "**Generated** by `stack/make_stack_map.py` from `stack/stack.yaml`; do not edit. **Author:** Nikhil Prakash (MASc, UBC ECE). "
         "**Plan:** `docs/PLAN_STACK_WALKTHROUGH.md`. **Revision of the model:** " + m["revision"] + ".",
         "",
         "Every part of this implementation is one component with an id. The map places each component in its layer; the id "
         "leads to the component's dossier, which follows one fixed section order (plan §4). The runner "
         "(`stack/run_stack.py`) runs the stack end to end under a settings profile and writes a dated report under "
         "`stack/runs/`; the stages column below says which stages exercise each component.",
         "",
         "![The stack map](STACK_MAP.svg)",
         "",
         f"Components: {len(m['components'])}. Dossiers written: {n_written}. The remaining dossiers are written in the phase named in each row.",
         ""]
    for k, meta in layers:
        comps = [c for c in m["components"] if c["layer"] == k]
        L += [f"## {meta['title']}", "",
              "| Id | Component | Standard it implements or approximates | Dossier | Runner stages | Register rows | Drawings |",
              "|---|---|---|---|---|---|---|"]
        for c in comps:
            dp = c["dossier"]["path"]
            dos = f"[{dp.split('/')[-1]}]({dp.split('/')[-1]})" if dossier_written(c) else f"pending (phase {c['dossier']['phase']})"
            rows = ", ".join(f"#{r}" for r in c.get("register", [])) or "—"
            drw = ", ".join(c.get("drawings", [])) or "—"
            st = ", ".join(f"`{s}`" for s in c.get("stages", [])) or "—"
            L.append(f"| **{c['id']}** | {c['name']} — {c['short']} | {c['standard']} | {dos} | {st} | {rows} | {drw} |")
        L.append("")
    L += ["## How to run the stack",
          "",
          "```bash",
          "python3 stack/run_stack.py --list                    # stages and profiles",
          "python3 stack/run_stack.py --profile quick           # about two minutes here; writes stack/runs/<stamp>/REPORT.md",
          "python3 stack/run_stack.py --profile standard        # adds the chain-backed suites, multi-run statistics, layer 5 contracts",
          "python3 stack/run_stack.py --profile quick --set vehicles=100 --set duration=20   # other settings",
          "```",
          "",
          "Prerequisites and what each profile does: `stack/README.md`. A run report is a reproduction with its own environment "
          "header; it is compared with the results of record and never replaces them (plan, decision ST-1).",
          ""]
    return "\n".join(L)


def main():
    m, missing = load()
    if missing:
        for row in missing:
            print("MISSING", *row)
        sys.exit(1)
    s, d = svg(m), md(m)
    if "--check" in sys.argv:
        stale = [p for p, new in ((OUT_SVG, s), (OUT_MD, d)) if not p.exists() or p.read_text() != new]
        if stale:
            print("STALE:", ", ".join(str(p.relative_to(ROOT)) for p in stale)); sys.exit(1)
        print("stack map and index up to date"); return
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(s); OUT_MD.write_text(d)
    print(f"wrote {OUT_SVG.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
