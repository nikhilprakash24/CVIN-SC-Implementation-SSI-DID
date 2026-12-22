#!/usr/bin/env python3
"""Generate docs/thesis-code-side/content-blocks/CB-APP-G-defect-log.md from docs/DEFECT_LOG.md.

Every defect row of the log's sections (A, B, F, G: id, where, defect, severity, status; C: the open items), with a
summary by section, severity and status word, and the review-2 cross-reference table (E). The log is the source;
nothing here is typed except the two framing paragraphs.

Usage: python3 tools/thesis_code_side/make_defects_appendix.py [--check]
"""
import os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG = os.path.join(ROOT, "docs/DEFECT_LOG.md")
OUT = os.path.join(ROOT, "docs/thesis-code-side/content-blocks/CB-APP-G-defect-log.md")


def sections(text):
    parts = re.split(r"^## ", text, flags=re.M)[1:]
    return [(p.split("\n", 1)[0].strip(), p.split("\n", 1)[1]) for p in parts]


def rows(body):
    out = []
    for line in body.splitlines():
        if line.startswith("| D") or line.startswith("| **D"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            out.append(cells)
    return out


def sev_word(s):
    s = s.replace("*", "").strip()
    return {"H": "high", "M": "medium", "L": "low"}.get(s[:1], s.lower() or "unrated")


def status_word(s):
    t = s.lower()
    if "fixed" in t and "partly" in t:
        return "partly fixed"
    if t.startswith("**fixed") or t.startswith("fixed") or "fixed `" in t or "fixed 2026" in t or "**first three fixed" in t or "**second half fixed" in t:
        return "fixed"
    if "disclosed" in t or "document" in t:
        return "disclosed / documented"
    if "open" in t or "author" in t or t in ("—", "-"):
        return "open"
    return "other"


def build():
    text = open(LOG, encoding="utf-8").read()
    secs = sections(text)
    out = ["---", "id: CB-APP-G-defect-log", "kind: appendix", "extends: Ch. 4 §4.5, Ch. 6 §6.3",
           "sources: [docs/DEFECT_LOG.md]", "status: drafted",
           "generated_by: tools/thesis_code_side/make_defects_appendix.py (do not edit; run the script)",
           "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 0", "---", "",
           "# Appendix G — The defect log, tabulated", "",
           "Every row of `docs/DEFECT_LOG.md` as committed, grouped as the log groups them, with a count by severity and",
           "status word. The log is the evidence behind §6.3's statement that implemented surface carries risk the comparison",
           "never priced, and behind CB-03-ALT-1's account of what the measurement rules caught. Cells are truncated at 300",
           "characters; the log holds the rest.", ""]
    total = Counter()
    sev_all = Counter()
    status_all = Counter()
    per_section = []
    detail = []
    for title, body in secs:
        rs = rows(body)
        if not rs or title.startswith("D.") or title.startswith("E."):
            continue
        letter = title.split(".")[0]
        if letter == "C":
            per_section.append((title, len(rs), Counter(sev_word(r[1]) for r in rs), Counter({"open": len(rs)})))
            detail.append(f"### {title}")
            detail.append("")
            detail.append("| Item | Sev | Blocked on | Suggested treatment |")
            detail.append("|---|---|---|---|")
            for r in rs:
                detail.append("| " + " | ".join(c[:300] for c in r[:4]) + " |")
            detail.append("")
            continue
        sev = Counter(sev_word(r[3]) for r in rs if len(r) > 4)
        st = Counter(status_word(r[4]) for r in rs if len(r) > 4)
        per_section.append((title, len(rs), sev, st))
        total[letter] = len(rs)
        sev_all.update(sev)
        status_all.update(st)
        detail.append(f"### {title}")
        detail.append("")
        detail.append("| Id | Where | Defect | Sev | Status | Figures quoted are |")
        detail.append("|---|---|---|---|---|---|")
        for r in rs:
            if len(r) >= 5:
                detail.append("| " + " | ".join(c[:300] for c in r[:5]) + " | history |")
        detail.append("")
    out.append("## G.1 Summary")
    out.append("")
    out.append("| Section | Rows | High | Medium | Low | Other | Fixed | Partly fixed | Disclosed / documented | Open | Other status |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for title, n, sev, st in per_section:
        other = n - sev["high"] - sev["medium"] - sev["low"]
        out.append(f"| {title[:70]} | {n} | {sev['high']} | {sev['medium']} | {sev['low']} | {other} | {st['fixed']} | {st['partly fixed']} | {st['disclosed / documented']} | {st['open']} | {st['other']} |")
    n = sum(total.values())
    out.append(f"| **Found (A, B, F, G)** | **{n}** | **{sev_all['high']}** | **{sev_all['medium']}** | **{sev_all['low']}** | **{n - sev_all['high'] - sev_all['medium'] - sev_all['low']}** | **{status_all['fixed']}** | **{status_all['partly fixed']}** | **{status_all['disclosed / documented']}** | **{status_all['open']}** | **{status_all['other']}** |")
    out.append("")
    out.append("The status word is read from the first words of the log's status cell; a row the heuristic cannot place is counted under *Other* "
               "in the severity columns only when its severity is not H, M or L (for example `design`). Section C lists the items still open "
               "after the fix passes with the author decision each needs; those items also appear in B with their original rows.")
    out.append("")
    out.append("## G.2 The rows")
    out.append("")
    out.extend(detail)
    for title, body in secs:
        if title.startswith("E."):
            out.append(f"## G.3 {title}")
            out.append("")
            out.append(body.strip())
            out.append("")
    return "\n".join(out) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print(f"STALE: {os.path.relpath(OUT, ROOT)}; run tools/thesis_code_side/make_defects_appendix.py")
            sys.exit(1)
        print("defects appendix up to date")
        return
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
