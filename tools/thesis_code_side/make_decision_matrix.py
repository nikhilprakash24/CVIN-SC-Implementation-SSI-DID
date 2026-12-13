#!/usr/bin/env python3
"""Generate the one-page decision matrix of Ch. 6 §6.2 as an SVG figure and its content block.

Writes docs/thesis-code-side/figures/decision_matrix.svg and content-blocks/CB-06-ALT-1-decision-matrix.md. The cell
values are typed here from the draft's Tables 5.1, 5.8 and §5.6, §6.2 with their register rows; the script exists so
that the figure and the block stay one source. Usage: ... [--check]
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIG_DIR = os.path.join(ROOT, "docs/thesis-code-side/figures")
SVG = os.path.join(FIG_DIR, "decision_matrix.svg")
OUT = os.path.join(ROOT, "docs/thesis-code-side/content-blocks/CB-06-ALT-1-decision-matrix.md")

COLS = ["Creation class", "Create gas [#25]", "Lifetime gas, 17 events [#35]", "Sybil cost", "Recovery on chain", "Identity movable by holder",
        "Attestation readable in EVM", "Relayed / signed path", "VIN on chain"]
ROWS = [
    ("ERC-1056", ["implicit", "52,594", "1,050,809", "zero", "no", "no (key)", "no", "yes (+27,622)", "no"]),
    ("CVIN-Combined", ["implicit", "52,216", "2,559,537", "zero", "no", "no (key)", "yes (claims)", "no", "claim data readable"]),
    ("ERC-1155", ["minted", "107,729", "1,261,575", "issuer-gated", "issuer re-bind", "no (soulbound)", "yes (credential)", "no", "plaintext"]),
    ("LSP8", ["minted", "152,644", "1,508,413", "authority-gated", "authority re-bind", "yes (token)", "no", "no", "plaintext (+ hashed id)"]),
    ("MOBI-VID-V2", ["minted", "299,165", "— (the lifecycle is this profile's own)", "manufacturer-gated", "no", "no (owner call)", "yes (record)", "no", "salted hash"]),
    ("ERC-721", ["minted", "545,101", "2,706,685", "manufacturer-gated", "no", "yes (token)", "no", "no", "plaintext"]),
    ("ERC-725", ["deployed", "519,384", "3,155,103", "deployment", "no", "no (owner)", "no", "stub (D23)", "no"]),
    ("ERC-4337", ["deployed", "759,088", "2,221,290", "deployment", "guardian", "no (owner)", "no", "yes (+46,830)", "app-dependent"]),
    ("ERC-725xy", ["deployed", "1,680,816", "2,956,507", "deployment", "no", "no (owner)", "no", "yes (execute)", "data key (D24)"]),
    ("ERC-735", ["deployed", "1,757,893", "5,797,561", "deployment", "no", "no (owner)", "yes (claims)", "no", "plaintext"]),
]
GOOD = {"implicit", "zero", "no (key)", "no (soulbound)", "no (owner)", "no (owner call)", "no", "guardian", "issuer re-bind", "authority re-bind", "yes (claims)", "yes (credential)", "yes (record)", "salted hash"}
BAD = {"yes (token)", "plaintext", "plaintext (+ hashed id)", "stub (D23)"}


def svg():
    cw, rh, left, top = 118, 26, 120, 60
    w = left + cw * len(COLS) + 10
    h = top + rh * (len(ROWS) + 1) + 40
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="Helvetica, Arial, sans-serif" font-size="10">',
         f'<rect width="{w}" height="{h}" fill="white"/>',
         f'<text x="{left}" y="22" font-size="14" font-weight="bold">Which standard, when: the nine standards and the hybrid on nine criteria (Ch. 6 §6.2)</text>',
         f'<text x="{left}" y="38" font-size="10" fill="#444">Shaded: a property the thesis reads as favourable for a vehicle identity (green) or as a cost or exposure (red). Gas in gas units; rows and sources in the block.</text>']
    for j, c in enumerate(COLS):
        o.append(f'<text x="{left + j * cw + 4}" y="{top + 16}" font-weight="bold">{c.replace("&", "&amp;")}</text>')
    for i, (name, cells) in enumerate(ROWS):
        y = top + rh * (i + 1)
        o.append(f'<text x="6" y="{y + 17}" font-weight="bold">{name}</text>')
        for j, v in enumerate(cells):
            fill = "#d9f2d9" if v in GOOD else ("#f6d5d5" if v in BAD else "#f3f3f3")
            o.append(f'<rect x="{left + j * cw}" y="{y}" width="{cw - 2}" height="{rh - 2}" fill="{fill}" stroke="#bbb"/>')
            o.append(f'<text x="{left + j * cw + 4}" y="{y + 17}">{v[:24].replace("&", "&amp;")}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def block():
    out = ["---", "id: CB-06-ALT-1-decision-matrix", "kind: alternate", "extends: Ch. 6 §6.2 (the five bullets as one figure)",
           "sources: [Tables 5.1, 5.2, 5.8; §5.6; §6.2; register #25 #28 #35 #36]", "status: drafted",
           "generated_by: tools/thesis_code_side/make_decision_matrix.py (figure and table from one typed source in the script)",
           "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 1", "---", "",
           "# Which standard, when: the matrix (alternate to Ch. 6 §6.2)", "",
           "§6.2 gives the decision procedure as five bullets. This block gives the same procedure as one figure a reader can",
           "take in at a glance, with the row of each cell. Create gas is the point benchmark's (Table 5.1, #25; first key write",
           "for the implicit class). Lifetime gas is the harness's measured 17-event lifecycle (#35), not the modelled fifteen-year",
           "figure of Table 5.8. Security columns read off the 60-cell matrix (#28, Appendix D: the privacy, recovery and identity-theft cells) and §5.6. Shading is the thesis's",
           "reading, stated in §6.2, not a score.", "",
           "![Decision matrix](../figures/decision_matrix.svg)", "",
           "| Standard | " + " | ".join(COLS) + " |", "|---|" + "---|" * len(COLS)]
    for name, cells in ROWS:
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out += ["", "**How to read it.** Rows are ordered by creation class and then create gas. The first two columns are the cost",
            "structure of §5.2 (three classes, 33.7× spread); the third is the reversal of §5.7 (the event-log standard cheapest over a",
            "lifetime by 2.6× to 8×). The middle four are the differentiators §7.2 names for RQ2: Sybil cost, recovery, identity",
            "theft, on-chain attestation. The last two are the relayed-execution and VIN-leakage properties of §6.3 and §5.6.4. No row is",
            "green across; that is H5's first half. The hybrid's row is the only one green on both an implicit creation and an",
            "EVM-readable attestation, and red on nothing, which is the two-axis reading of §6.1; its lifetime column is what the",
            "six-criterion analysis (#36) sees and the two-axis plane does not.", "",
            "⟦AUTHOR: whether the shading is the reading you want to defend, cell by cell; in particular whether a token that the",
            "holder can move should be red (identity theft) or neutral (a sale is a legitimate transfer).⟧", ""]
    return "\n".join(out)


def main():
    s, b = svg(), block()
    if "--check" in sys.argv:
        ok = os.path.exists(SVG) and open(SVG).read() == s and os.path.exists(OUT) and open(OUT).read() == b
        if not ok:
            print("STALE: decision matrix; run tools/thesis_code_side/make_decision_matrix.py"); sys.exit(1)
        print("decision matrix up to date"); return
    os.makedirs(FIG_DIR, exist_ok=True)
    open(SVG, "w").write(s); open(OUT, "w").write(b)
    print(f"wrote {os.path.relpath(SVG, ROOT)} and {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
