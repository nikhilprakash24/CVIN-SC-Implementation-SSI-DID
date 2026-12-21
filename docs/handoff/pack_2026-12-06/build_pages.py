#!/usr/bin/env python3
"""Turn the pack's Markdown documents into a small set of linked HTML pages.

    python3 docs/handoff/pack_2026-12-06/build_pages.py OUT_DIR

Writes OUT_DIR/index.html (a fragment: the publishing tool wraps it), one full HTML page per
numbered document, and OUT_DIR/fig/ with the figures the documents show. Needs the `markdown`
package (pip install markdown). The Markdown files are the documents of record; the pages are a
reading surface and hold nothing the Markdown does not.
"""
import html
import re
import sys
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
DOCS = [
    ("README.md", "index.html", "Start here"),
    ("01_EXECUTIVE_SUMMARY_AND_TOUR.md", "summary.html", "Summary and tour"),
    ("02_FULL_PRESENTATION.md", "presentation.html", "Full presentation"),
    ("03_FURTHER_STEPS.md", "steps.html", "Further steps"),
    ("04_DECISIONS_AND_INPUT.md", "decisions.html", "Decisions and input"),
    ("05_INTEGRATION_WITH_THE_CORPUS.md", "integration.html", "Corpus integration"),
    ("06_HANDOFF_DOSSIER.md", "handoff.html", "Hand-off dossier"),
]
LINK = {src: dst for src, dst, _ in DOCS}

CSS = """
/* layout: a report set; a sticky strip of seven tabs, one reading column, tables allowed wider */
:root{--bg:#f3f5f7;--panel:#ffffff;--ink:#16202b;--muted:#566473;--rule:#d5dbe2;--accent:#0b6e7f;
--accent-soft:#e1f0f2;--pass:#17663a;--pass-bg:#dff1e5;--fail:#a12222;--fail-bg:#f8dfdc;--code:#eaeef2;
--head:'Space Grotesk',system-ui,sans-serif;--body:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;
--mono:'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#10161c;--panel:#18212a;--ink:#e4eaf0;
--muted:#9aa8b6;--rule:#2c3944;--accent:#5cc3d3;--accent-soft:#17323a;--pass:#7fd6a0;--pass-bg:#173524;
--fail:#f29a92;--fail-bg:#40201e;--code:#212c36;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#10161c;--panel:#18212a;--ink:#e4eaf0;--muted:#9aa8b6;--rule:#2c3944;
--accent:#5cc3d3;--accent-soft:#17323a;--pass:#7fd6a0;--pass-bg:#173524;--fail:#f29a92;--fail-bg:#40201e;
--code:#212c36;color-scheme:dark}
body{background:var(--bg);color:var(--ink);font-family:var(--body);font-size:16px;line-height:1.6;margin:0}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:10;background:var(--panel)}
.bar{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:var(--panel);border-bottom:1px solid var(--rule)}
.bar-in{max-width:1080px;margin:0 auto;padding-block:8px;padding-left:max(16px,env(safe-area-inset-left,0px));
padding-right:max(16px,env(safe-area-inset-right,0px));display:flex;gap:6px;overflow-x:auto;align-items:center}
.brand{font-family:var(--head);font-weight:700;white-space:nowrap;margin-right:10px;color:var(--ink);text-decoration:none}
.bar a.tab{white-space:nowrap;text-decoration:none;color:var(--muted);font-size:14px;padding:5px 10px;border-radius:6px}
.bar a.tab:hover{color:var(--ink);background:var(--code)}
.bar a.tab.on{color:var(--accent);background:var(--accent-soft);font-weight:600}
a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
main{max-width:1080px;margin:0 auto;padding-block:28px 64px;padding-left:max(16px,env(safe-area-inset-left,0px));
padding-right:max(16px,env(safe-area-inset-right,0px));min-width:0}
h1,h2,h3{font-family:var(--head);line-height:1.2;text-wrap:balance}
h1{font-size:clamp(1.7rem,4vw,2.3rem);margin:0 0 .6em}
h2{font-size:1.35rem;margin:2.2em 0 .6em;padding-top:.9em;border-top:1px solid var(--rule)}
h3{font-size:1.08rem;margin:1.6em 0 .4em}
p,li{max-width:72ch}
p:first-of-type{color:var(--muted);font-size:.95rem}
a{color:var(--accent)}
code{font-family:var(--mono);font-size:.86em;background:var(--code);padding:.08em .32em;border-radius:4px;overflow-wrap:anywhere}
pre{background:var(--code);padding:14px 16px;border-radius:8px;overflow-x:auto;line-height:1.45}
pre code{background:none;padding:0;overflow-wrap:normal;font-size:.82rem}
.tw{overflow-x:auto;margin:1em 0;border:1px solid var(--rule);border-radius:8px;background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:.9rem;font-variant-numeric:tabular-nums}
th,td{text-align:left;vertical-align:top;padding:8px 12px;border-bottom:1px solid var(--rule)}
th{font-family:var(--head);font-size:.76rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);white-space:nowrap}
tr:last-child td{border-bottom:0}
td:first-child{white-space:nowrap}
.pill{display:inline-block;font-weight:700;font-size:.74rem;letter-spacing:.06em;padding:2px 9px;border-radius:999px}
.pill.pass{color:var(--pass);background:var(--pass-bg)}
.pill.fail{color:var(--fail);background:var(--fail-bg)}
figure{margin:1.4em 0;background:#ffffff;border:1px solid var(--rule);border-radius:8px;padding:10px;overflow-x:auto}
figure img{display:block;min-width:640px;width:100%;height:auto}
figcaption{color:#566473;font-size:.84rem;padding-top:6px}
"""

FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700'
         '&family=JetBrains+Mono:wght@400;600&family=Space+Grotesk:wght@500;700&display=swap">')


def convert(md_text: str, out: Path) -> str:
    def fix_img(m):
        alt, src = m.group(1), m.group(2)
        p = (HERE / src).resolve()
        (out / "fig").mkdir(exist_ok=True)
        # the publishing tool refuses an SVG that carries a DOCTYPE declaration; matplotlib writes one
        (out / "fig" / p.name).write_text(
            re.sub(r"<!DOCTYPE[^>]*>\s*", "", p.read_text(encoding="utf-8"), count=1), encoding="utf-8")
        return (f'<figure><img src="fig/{p.name}" alt="{html.escape(alt)}">'
                f'<figcaption>{html.escape(alt)}</figcaption></figure>')
    md_text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", fix_img, md_text)
    md_text = re.sub(r"\]\(([A-Za-z0-9_]+\.md)\)", lambda m: f"]({LINK.get(m.group(1), m.group(1))})", md_text)
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists"])
    body = body.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    body = re.sub(r"<td>PASS</td>", '<td><span class="pill pass">PASS</span></td>', body)
    body = re.sub(r"<td><strong>FAIL</strong></td>", '<td><span class="pill fail">FAIL</span></td>', body)
    body = re.sub(r'<a href="(https?://[^"]+)"', r'<a target="_blank" rel="noopener" href="\1"', body)
    return body


def page(body: str, current: str, full: bool) -> str:
    tabs = "".join(f'<a class="tab{" on" if dst == current else ""}" href="{dst}">{html.escape(label)}</a>'
                   for _, dst, label in DOCS)
    head = (f'<title>CVIN Hand-off Pack</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            f'{FONTS}\n<style>{CSS}</style>\n')
    inner = (f'<nav class="bar"><div class="bar-in"><a class="brand" href="index.html">CVIN pack · 2026-12-06</a>'
             f'{tabs}</div></nav>\n<main>\n{body}\n</main>\n')
    if not full:
        return head + inner
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            f'{head}</head><body>\n{inner}</body></html>\n')


def main() -> None:
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for src, dst, _ in DOCS:
        body = convert((HERE / src).read_text(encoding="utf-8"), out)
        (out / dst).write_text(page(body, dst, full=(dst != "index.html")), encoding="utf-8")
    print(f"wrote {len(DOCS)} pages and {len(list((out / 'fig').glob('*')))} figures to {out}")


if __name__ == "__main__":
    main()
