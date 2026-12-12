#!/usr/bin/env python3
"""Illustrations P1-P3 (docs/visual/VISUAL_PLAN.md §6) drawn as SVG by hand.

    python3 docs/visual/illustrations/make_diagrams.py

The plan's prompts P1-P3 carry many labels, and image generators draw text
badly, so these three are drawn directly (P4 and P5 come from an image model;
see README.md). They are ILLUSTRATIONS: no numbers, no axes, no data. Each is
captioned "(illustration)" wherever it appears and never stands in for a
figure in chapter 5.

Writes P1_message_path.svg, P2_rotation_vs_did.svg, P3_verification_paths.svg
beside this script; PNG copies are rendered from the SVGs (see README.md).
"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
PAPER, INK, INK2, MUTED, GRID, LANE = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#f1f0eb"
SSI, PKI, SPRAY = "#2a78d6", "#c99228", "#ff3d00"
MONO = "DejaVu Sans Mono, Courier New, monospace"
SANS = "DejaVu Sans, Arial, sans-serif"


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{title}">\n<title>{title}</title>\n'
            f'<rect width="{w}" height="{h}" fill="{PAPER}"/>\n{body}\n</svg>\n')


def text(x, y, s, size=18, color=INK, family=SANS, weight="normal", anchor="start"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')


def stencil(x, y, s, size=30):
    return text(x, y, s, size, INK, MONO, "bold")


# ----------------------------------------------------------------------------- P1
def p1():
    W, H = 2400, 1100
    b = [stencil(80, 110, "VERIFY ONCE, CHECK EVERY MESSAGE", 56),
         text(80, 160, "Illustration: the message path of chapter 4. Schematic, not to scale; no data.", 24, INK2)]
    lanes = [380, 560, 740]
    for y in lanes:
        b.append(f'<rect x="80" y="{y - 60}" width="{W - 160}" height="120" fill="{LANE}"/>')
    cars = {"A": (700, 560, SSI), "B": (1150, 380, SSI), "C": (1250, 740, PKI), "D": (1500, 560, SSI),
            "E": (300, 380, PKI), "F": (2050, 740, SSI)}
    # links from A: one cold (thick ink), two warm (thin grey)
    ax, ay, _ = cars["A"]
    links = [("B", "cold"), ("C", "warm"), ("D", "warm")]
    for k, kind in links:
        x, y, _ = cars[k]
        if kind == "cold":
            b.append(f'<line x1="{ax}" y1="{ay}" x2="{x}" y2="{y}" stroke="{INK}" stroke-width="7"/>')
        else:
            b.append(f'<line x1="{ax}" y1="{ay}" x2="{x}" y2="{y}" stroke="#9a9890" stroke-width="2.5"/>')
    for k, (x, y, c) in cars.items():
        b.append(f'<rect x="{x - 55}" y="{y - 24}" width="110" height="48" rx="6" fill="{c}" stroke="{INK}" stroke-width="2"/>')
    b.append(text(ax, ay + 70, "sender", 22, INK2, anchor="middle"))
    # labels
    b.append(f'<line x1="925" y1="470" x2="980" y2="300" stroke="{INK}" stroke-width="1.5"/>')
    b.append(text(990, 290, "first contact: full credential verification", 26, INK, weight="bold"))
    b.append(f'<line x1="1100" y1="560" x2="1280" y2="900" stroke="#9a9890" stroke-width="1.5"/>')
    b.append(text(1290, 920, "cached peer: one signature check per message", 26, INK2))
    # legend
    b.append(f'<rect x="80" y="980" width="44" height="24" rx="4" fill="{SSI}" stroke="{INK}"/>')
    b.append(text(140, 1000, "SSI / MOBI VID vehicle", 22, INK2))
    b.append(f'<rect x="460" y="980" width="44" height="24" rx="4" fill="{PKI}" stroke="{INK}"/>')
    b.append(text(520, 1000, "PKI vehicle", 22, INK2))
    b.append(text(W - 80, 1000, "(illustration)", 22, MUTED, anchor="end"))
    return svg(W, H, "\n".join(b), "Verify once, check every message (illustration)")


# ----------------------------------------------------------------------------- P2
def p2():
    W, H = 2400, 1000
    b = [stencil(80, 110, "WHO PAYS FOR TRUST, AND HOW OFTEN", 56),
         text(80, 160, "Illustration for chapter 6: one receiver hearing one peer over time. Schematic; no data.", 24, INK2)]
    x0, x1 = 200, W - 120
    rows = [(380, PKI, "PKI pseudonym certificate"), (720, SSI, "SSI did:ethr credential")]
    for y, c, label in rows:
        b.append(text(x0 - 25, y - 95, label, 26, c, weight="bold"))
        b.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{GRID}" stroke-width="4"/>')
        n = 60
        for i in range(n):
            x = x0 + (x1 - x0) * i / n
            b.append(f'<line x1="{x:.1f}" y1="{y - 14}" x2="{x:.1f}" y2="{y + 14}" stroke="#9a9890" stroke-width="2"/>')
    # PKI: heavy dots at each rotation, certificate swaps
    for k in range(4):
        x = x0 + (x1 - x0) * k / 4 + 4
        b.append(f'<circle cx="{x:.1f}" cy="380" r="20" fill="{INK}"/>')
        b.append(f'<rect x="{x - 26:.1f}" y="315" width="52" height="30" rx="4" fill="{PKI}" stroke="{INK}" stroke-width="2"/>')
    b.append(text(x0, 470, "full chain check again at every certificate rotation", 24, INK))
    # SSI: one heavy dot
    b.append(f'<circle cx="{x0 + 4}" cy="720" r="20" fill="{INK}"/>')
    b.append(f'<rect x="{x0 - 22}" y="655" width="52" height="30" rx="4" fill="{SSI}" stroke="{INK}" stroke-width="2"/>')
    b.append(text(x0, 810, "verified once per encounter; afterwards, signature checks only", 24, INK))
    b.append(text(x1, 900, "time", 22, MUTED, anchor="end"))
    b.append(f'<circle cx="100" cy="930" r="12" fill="{INK}"/>')
    b.append(text(125, 938, "full verification", 22, INK2))
    b.append(f'<line x1="360" y1="916" x2="360" y2="944" stroke="#9a9890" stroke-width="2"/>')
    b.append(text(380, 938, "signature check", 22, INK2))
    b.append(text(W - 80, 960, "(illustration)", 22, MUTED, anchor="end"))
    return svg(W, H, "\n".join(b), "Who pays for trust, and how often (illustration)")


# ----------------------------------------------------------------------------- P3
def p3():
    W, H = 2400, 1300
    b = [stencil(80, 110, "TWO VERIFICATION PATHS", 56),
         text(80, 160, "Illustration for chapter 3: the receiver-side steps the harness runs. Order as in the code; no timings.", 24, INK2)]
    colx = {"cold": 420, "warm": 1820}
    b.append(text(colx["cold"], 230, "COLD: first contact", 30, INK, MONO, "bold"))
    b.append(text(colx["warm"], 230, "WARM: every later message", 30, INK, MONO, "bold"))
    b.append(f'<line x1="1760" y1="200" x2="1760" y2="1180" stroke="{GRID}" stroke-width="3" stroke-dasharray="10 8"/>')
    lanes = [
        ("PKI", PKI, 300,
         ["check freshness and replay", "verify certificate against the CA",
          "validity window and revocation list", "verify ECDSA P-256 message signature", "cache the certificate key"],
         ["check freshness and replay", "verify ECDSA signature with cached key"]),
        ("SSI", SSI, 760,
         ["check freshness and replay", "recover the message signer (secp256k1)",
          "verify the W3C credential: issuer, trust, validity, revocation",
          "bind credential subject and signer to the sender DID", "cache the signer address"],
         ["check freshness and replay", "recover signer, compare with cached address"]),
    ]
    for name, c, y, cold, warm in lanes:
        b.append(f'<rect x="80" y="{y - 30}" width="{W - 160}" height="400" rx="10" fill="{LANE}" stroke="{GRID}"/>')
        b.append(f'<rect x="100" y="{y - 10}" width="260" height="70" rx="8" fill="{c}" stroke="{INK}" stroke-width="2"/>')
        b.append(text(230, y + 37, name, 34, PAPER, MONO, "bold", anchor="middle"))
        for i, step in enumerate(cold):
            bx = colx["cold"] + (i % 3) * 445
            by = y + (i // 3) * 170
            b.append(f'<rect x="{bx}" y="{by}" width="410" height="130" rx="8" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
            words, lines, cur = step.split(), [], ""
            for wd in words:
                if len(cur) + len(wd) + 1 > 26:
                    lines.append(cur); cur = wd
                else:
                    cur = (cur + " " + wd).strip()
            lines.append(cur)
            b.append(text(bx + 18, by + 34, f"{i + 1}", 22, MUTED, MONO, "bold"))
            for j, ln in enumerate(lines):
                b.append(text(bx + 55, by + 36 + j * 30, ln, 23, INK))
        for i, step in enumerate(warm):
            bx, by = colx["warm"], y + i * 170
            b.append(f'<rect x="{bx}" y="{by}" width="480" height="130" rx="8" fill="{PAPER}" stroke="#9a9890" stroke-width="2"/>')
            words, lines, cur = step.split(), [], ""
            for wd in words:
                if len(cur) + len(wd) + 1 > 30:
                    lines.append(cur); cur = wd
                else:
                    cur = (cur + " " + wd).strip()
            lines.append(cur)
            b.append(text(bx + 18, by + 34, f"{i + 1}", 22, MUTED, MONO, "bold"))
            for j, ln in enumerate(lines):
                b.append(text(bx + 55, by + 36 + j * 30, ln, 23, INK))
    b.append(text(W - 80, 1260, "(illustration)", 22, MUTED, anchor="end"))
    return svg(W, H, "\n".join(b), "Two verification paths (illustration)")


def main():
    for name, fn in (("P1_message_path", p1), ("P2_rotation_vs_did", p2), ("P3_verification_paths", p3)):
        (HERE / f"{name}.svg").write_text(fn())
        print("wrote", HERE / f"{name}.svg")


if __name__ == "__main__":
    main()
