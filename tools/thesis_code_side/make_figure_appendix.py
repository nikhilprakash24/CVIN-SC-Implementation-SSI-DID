#!/usr/bin/env python3
"""Appendix I: one index of every committed visual in docs/, by family, with its generator, caption source,
chapter home and whether a chapter may cite it. Emits docs/thesis-code-side/content-blocks/CB-APP-I-figure-atlas.md.
--check fails if the committed block differs from what the tree now holds (a figure added, removed or renamed)."""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/thesis-code-side/content-blocks/CB-APP-I-figure-atlas.md")
EXT = (".svg", ".png", ".jpg", ".pdf", ".gif", ".mp4", ".html")

# (key, title, dirs, manifests, generator, chapter home, citability, note)
FAMILIES = [
    ("BP", "Blueprint set (author-directed)", ["docs/blueprints/sheets"], ["docs/blueprints/PLAN_1_BLUEPRINT_PROGRAMME.md"],
     "docs/blueprints/make_blueprints.py (SVG), render_png.js (PNG)",
     "Ch. 1 (BP-001); Ch. 3 (BP-401, 104, 106, 102); Ch. 4 (BP-101, 103, 105, 201–205, 601); Ch. 5 (BP-501–503, 403); Ch. 6 (BP-402, 302, 304); appendix: full set",
     "citable: every value read from the results of record; `make_blueprints.py --check` in CI",
     "Per `docs/blueprints/INTEGRATION.md`. Sheets carry a programme-style title block that is the thesis's own."),
    ("DWG", "Technical data package drawings", ["docs/tdp/drawings"], ["docs/tdp/README.md"],
     "docs/tdp/make_blueprints.py", "Ch. 4 (general arrangement, substrate assembly, verification engine, freshness governor, evidence line); Ch. 3 (threat envelope); Ch. 4 §4.7 (ZK-VIN gate and Steward)",
     "citable: generated from code; `make_blueprints.py --check` in prepush", ""),
    ("FOCUS", "Phase 2 focus figures", ["docs/phase2/focus/figures"], ["docs/phase2/focus/FIGURES.md"],
     "docs/phase2/focus/make_focus_figures.py", "Ch. 5 §5.2.3 (state vs lifetime gas), §5.7 (read cost vs history), §5.3 (lifecycle parity)",
     "citable: register rows named in the manifest; `--check` in prepush", ""),
    ("CAV", "CAV scenario suite figures", ["docs/cav-scenarios/figures"], ["docs/cav-scenarios/CAV_SCENARIO_ATLAS.md"],
     "docs/cav-scenarios/make_atlas.py", "Ch. 5 §5.4.4 (headroom by scenario; C4 preemption arms)",
     "citable: drawn from `cv2x-testbed/cav/results`; atlas `--check` in prepush", ""),
    ("PRES", "Presentation figures", ["docs/presentation/figures"], ["docs/presentation/make_presentation.py"],
     "docs/presentation/make_presentation.py", "Ch. 5 (create gas, lifetime, V2V latency, freshness-k, I1 per run, I3 bound); Ch. 3 (register); defence",
     "citable: from the results of record; `--check` in prepush", ""),
    ("DASH", "Dashboards and review figures", ["docs/figures"], [],
     "docs/figures/make_dashboard_data.py, make_verification_figure.py, make_review_figures.py, make_result_cards.py",
     "Appendix A (verification dashboard); internal review record", "dashboards citable (register-driven); review figures descriptive", ""),
    ("IDTX", "IDTx / identity-function-set figures", ["docs/idtx_core/figures"], ["docs/idtx_core/FIGURES.md", "docs/idtx_core/figures/FIGURES_P2.md", "docs/idtx_core/figures/FIGURES_P4.md", "docs/idtx_core/figures/FIGURES_P5.md", "docs/idtx_core/figures/FIGURES_P6.md"],
     "docs/idtx_core/figures/make_idtx_figures.py, make_p2…p6_figures.py", "Ch. 2 §2.7 (taxonomy, primitive stack); Ch. 6 §6.5 (gates, cost vs coverage, compound scenarios)",
     "citable where the manifest names a register row; taxonomy figures are conceptual", ""),
    ("ROOTS2", "Roots thread, phase 2", ["docs/roots/phase2/figures"], ["docs/roots/phase2/figures/FIGURES_INDEX_v0-2.md", "docs/roots/phase2/figures/FIGURES_INDEX.md"],
     "docs/roots/phase2/figures/make_phase2_figures_v0-2.py", "Ch. 2 (full-stack atlas, secured-by chains); Ch. 6 §6.9 (measured vs designed, coverage matrix, V2X bottleneck, revocation tail)",
     "v0-2 files current; un-suffixed files are the v0-1 history", "Figures FIG-R15 and FIG-R16 take every number from `r7_calc_v0-2.py`."),
    ("ROOTS1", "Roots thread, phase 1 (R3 breaking points)", ["docs/roots/phase1/30_R3_stack_breaking_points/figures"], [],
     "see `docs/roots/phase1/README.md`", "Ch. 2 §2.4 (stack requirements, breaking-point heatmap, trilemma, HAA-1 trust boundary, three flows)",
     "conceptual; cite the R3 document, not a number", ""),
    ("VIS", "Visual traces: road frames, contact matrices, attack board, replay", ["docs/visual/figures", "docs/visual/sumo_frames"], ["docs/visual/FIGURES.md"],
     "cv2x-testbed/sumo/viz/thesis_figures.py, sumo_views.py", "Ch. 4 §4.4.2 (message path, V-1 to V-4); Ch. 5 §5.4 (V-5 to V-16)",
     "illustrative: one seed from a named trace; the evidence is the 30-run statistics (#27, #44–#48). Captions say so.", ""),
    ("ILL", "Illustrations and poster", ["docs/visual/illustrations", "docs/visual/poster"], ["docs/visual/illustrations/README.md", "docs/visual/poster/README.md"],
     "docs/visual/illustrations/make_diagrams.py; docs/visual/poster/build_poster.py", "Ch. 4 (message path, rotation vs DID, verification paths); defence poster",
     "conceptual diagrams; the poster quotes register rows", "One rejected title illustration is kept as a prompt file only."),
    ("DECK", "Defence deck renders", ["docs/visual/deck/png"], ["docs/visual/deck/README.md"],
     "docs/visual/deck/build_deck.js", "defence (`CB-TALK-1`)", "renders of slides; not cited in chapters", ""),
    ("X", "X-series (exploratory, Claude-initiated)", ["docs/figures/x_series"], ["docs/figures/x_series/README.md"],
     "docs/figures/x_series/make_x_series.py", "none until promoted",
     "**not citable** in a chapter until the author promotes an item into an author-directed series", "Each carries a red stamp saying so."),
    ("TCS", "Implementation-side draft figures", ["docs/thesis-code-side/figures"], ["docs/thesis-code-side/content-blocks/CB-06-ALT-1-decision-matrix.md"],
     "tools/thesis_code_side/make_decision_matrix.py", "Ch. 6 §6.2 (`CB-06-ALT-1`)", "citable: cells read from the security matrix and register", ""),
]

HEAD = re.compile(r"^(#{1,6}\s+.*|\*\*[^*]+\*\*.*|\|.*)$")


def _clean(s):
    s = re.split(r"\s·\s`|\s\(`|`", s)[0]
    s = re.sub(r"^(BP|X|XT|FIG-R|DWG|V)-?\d*\s*[—·:-]\s*|^P\d-\d\s+", "", s.strip())  # drop a leading "BP-100 — " or "P5-1 "
    return s.strip(" *·—:")[:90]


def title_from_manifest(stem, texts):
    """A short title from the manifest line that names the stem: a table row keyed by the id first, else the first
    heading, bold label or table cell that mentions it."""
    for t in texts:
        for line in t.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
            if len(cells) > 1 and cells[0].strip("* `") == stem and not cells[1].startswith("`"):
                return _clean(cells[1])
    for t in texts:  # a markdown image whose path names the stem: use its alt text
        m = re.search(r"!\[([^\]]+)\]\([^)]*" + re.escape(stem) + r"\.\w+\)", t)
        if m:
            return _clean(m.group(1))
    for t in texts:
        for line in t.splitlines():
            if stem not in line or not HEAD.match(line.strip()):
                continue
            s = line.strip()
            m = re.match(r"^#{1,6}\s+(.*)$", s) or re.match(r"^\*\*([^*]+)\*\*", s)
            if m:
                return _clean(m.group(1))
            if s.startswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|") if c.strip()]
                named = [c for c in cells if stem in c and not c.startswith("`") and c.strip("* ") != stem]
                c = named[0] if named else next((c for c in cells if not c.startswith("`") and stem not in c and not re.match(r"^[A-Z]+(-\d+)?$", c)), "")
                return _clean(c)
    return ""


def title_from_svg(path):
    if not path.endswith(".svg"):
        return ""
    t = open(path, encoding="utf-8", errors="ignore").read(20000)
    m = re.search(r"<title>([^<]{4,})</title>", t)
    if m:
        return _clean(m.group(1))
    for m in re.finditer(r"<text[^>]*>([^<]{15,})</text>", t):
        txt = m.group(1).strip()
        if not txt.upper().startswith("UNCLASSIFIED"):
            return _clean(txt)
    return ""


def title_from_presentation(stem, texts):
    for t in texts:
        m = re.search(r'Figure\("figures/' + re.escape(stem) + r'\.png",\s*f?"Figure \d+\.\s*([^."]*)', t)
        if m:
            return _clean(m.group(1))
    return ""


SVG_FIRST = {"DWG", "ROOTS2", "ROOTS1", "CAV", "TCS", "IDTX"}


def title_for(stem, paths, texts, fam=""):
    ids = [stem, stem.replace("_v0-2", "")]
    if fam in SVG_FIRST:
        for pth in paths:
            t = title_from_svg(pth)
            if t and t not in ids:
                return t
    tok = stem.split("_")[0]
    if re.match(r"^(BP|X|XT|FIG-R|DWG|P\d|slide)-?\w*$", tok) and tok != stem:
        ids.append(tok)
    for i in ids:
        t = title_from_manifest(i, texts) or title_from_presentation(i, texts)
        if t and t not in ids:
            return t
    for pth in paths:
        t = title_from_svg(pth)
        if t and t not in ids:
            return t
    return stem.replace("_", " ").replace("-", " ") + " (from the file name)"


def files_for(dirs):
    out = {}
    for d in dirs:
        for p in sorted(glob.glob(os.path.join(ROOT, d, "**", "*"), recursive=True)):
            if not p.lower().endswith(EXT) or "/png/" in p.replace(os.path.join(ROOT, d), "") and d.endswith("sheets"):
                continue
            rel = os.path.relpath(p, ROOT)
            stem = os.path.splitext(os.path.basename(p))[0]
            key = os.path.join(os.path.dirname(rel), stem)
            if stem.endswith("_template"):
                continue
            out.setdefault(key, {})[os.path.splitext(p)[1].lstrip(".").lower()] = p
    return out


def build():
    total = 0
    body = []
    summary = ["| Family | Items | Generator | Chapter home | May a chapter cite it? |", "|---|---:|---|---|---|"]
    for key, title, dirs, manifests, gen, home, cite, note in FAMILIES:
        files = files_for(dirs)
        texts = [open(os.path.join(ROOT, m), encoding="utf-8").read() for m in manifests if os.path.exists(os.path.join(ROOT, m))]
        n = len(files); total += n
        summary.append(f"| {key} {title} | {n} | `{gen}` | {home} | {cite} |")
        body += [f"## I.{key} {title}", "", f"Generator: `{gen}`. Chapter home: {home}. {cite[0].upper() + cite[1:]}." + (f" {note}" if note else ""), ""]
        if manifests:
            body += ["Caption source: " + ", ".join(f"`{m}`" for m in manifests) + ".", ""]
        body += ["| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |", "|---|---|---|"]
        for k in sorted(files):
            stem = os.path.basename(k)
            t = title_for(stem, sorted(files[k].values()), texts, key)
            body.append(f"| `{k}` | {', '.join(sorted(files[k]))} | {t.replace('|', '/')} |")
        body.append("")
    head = ["---", "id: CB-APP-I-figure-atlas", "kind: appendix", "extends: App. A; every chapter's figure list",
            "sources: [docs/blueprints/INTEGRATION.md, docs/visual/FIGURES.md, docs/phase2/focus/FIGURES.md, docs/idtx_core/FIGURES*.md, docs/roots/phase2/figures/FIGURES_INDEX_v0-2.md, docs/figures/x_series/README.md, docs/tdp/README.md]",
            "status: drafted", "generated_by: tools/thesis_code_side/make_figure_appendix.py", "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 1", "---", "",
            "# Appendix I — Figure atlas: every committed visual, where it comes from and where it goes", "",
            "Generated from the tree; do not edit. One row per visual committed under `docs/`, grouped by the family that produces it,",
            "with the generator that draws it, the manifest that captions it, the chapter the family's own integration notes send it to,",
            "and whether a chapter may cite it. Titles are taken from the family's manifest where one names the file; numbers in",
            "captions stay in the manifests, which carry their own register rows. The rule of §3.2 applies to figures as to tables:",
            "a chapter cites a figure only if every value drawn in it is a register row of status V or a result file of record.", "",
            f"**{total} visuals in {len(FAMILIES)} families.** Visual-trace figures illustrate one seed and are not evidence; X-series items are",
            "exploratory and not citable until promoted; everything else is generated from results of record and guarded by a `--check`.", "",
            "## I.0 Families", ""] + summary + ["",
            "⟦AUTHOR: which families enter the thesis volume at full size (default: blueprints BP-000 first, as `INTEGRATION.md` says),",
            "which are cited by reference only, and whether any X-series item is promoted.⟧", ""]
    return "\n".join(head + body) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print("STALE: CB-APP-I-figure-atlas.md; run tools/thesis_code_side/make_figure_appendix.py"); sys.exit(1)
        print("figure atlas up to date"); return
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
