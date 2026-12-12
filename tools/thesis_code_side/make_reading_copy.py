#!/usr/bin/env python3
"""Assemble a single reading copy of the implementation-side thesis draft.

Order: front matter, chapters 1–7, Appendix A, Appendix B, then every content block whose status is drafted (the
stubs and open author blocks are listed, not inlined). Writes docs/thesis-code-side/READING_COPY_<date>.md with a
word count per part. The date is taken from the newest git commit touching docs/thesis-code-side, so the copy is
reproducible from the tree. --check compares the committed copy of that date against a fresh build.

Usage: python3 tools/thesis_code_side/make_reading_copy.py [--check]
"""
import glob, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "docs/thesis-code-side")
PARTS = ["00_front_matter.md", "01_introduction.md", "02_background.md", "03_methodology.md", "04_implementation.md",
         "05_results.md", "06_discussion.md", "07_conclusion.md", "A_artifact_map_and_reproduction.md", "B_number_register.md"]


def words(t):
    return len(re.findall(r"\S+", t))


def header(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", t, flags=re.S)
    h = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                h[k.strip()] = v.strip()
        t = t[m.end():]
    return h, t


def date_of_tree():
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "docs/thesis-code-side", "tools/thesis_code_side"],
                         cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return out or "undated"


def build():
    date = date_of_tree()
    toc, body, counts = [], [], []
    for p in PARTS:
        t = open(os.path.join(DIR, p), encoding="utf-8").read().rstrip("\n")
        counts.append((p, words(t)))
        body.append(f"\n\n<!-- ===== {p} ===== -->\n\n" + t)
    inlined, listed = [], []
    for p in sorted(glob.glob(os.path.join(DIR, "content-blocks", "CB-*.md"))):
        h, t = header(p)
        name = os.path.basename(p)
        if h.get("status") == "drafted":
            counts.append((f"content-blocks/{name}", words(t)))
            body.append(f"\n\n<!-- ===== content-blocks/{name} ({h.get('kind')}, extends {h.get('extends')}) ===== -->\n\n" + t.rstrip("\n"))
            inlined.append(name)
        else:
            listed.append((name, h.get("kind", ""), h.get("status", ""), h.get("author_slots", ""), h.get("extends", "")))
    total = sum(c for _, c in counts)
    front = [f"# Reading copy — implementation-side thesis draft — {date}", "",
             f"Assembled by `tools/thesis_code_side/make_reading_copy.py` from `docs/thesis-code-side/` as committed; not a source file.",
             "Edit the parts, not this copy. Content blocks with status *drafted* are inlined after Appendix B; the rest are listed.", "",
             "## Contents and word counts", "", "| Part | Words |", "|---|---|"]
    for p, c in counts:
        front.append(f"| `{p}` | {c:,} |")
    front.append(f"| **Total** | **{total:,}** |")
    front.append("")
    if listed:
        front += ["## Content blocks not inlined", "", "| Block | Kind | Status | Author slots | Extends |", "|---|---|---|---|---|"]
        for name, kind, status, slots, ext in listed:
            front.append(f"| `{name}` | {kind} | {status} | {slots} | {ext} |")
        front.append("")
    return date, "\n".join(front) + "".join(body) + "\n"


def main():
    date, text = build()
    out = os.path.join(DIR, f"READING_COPY_{date}.md")
    if "--check" in sys.argv:
        copies = sorted(glob.glob(os.path.join(DIR, "READING_COPY_*.md")))
        if not copies:
            print("no reading copy committed; skipping")
            return
        cur = open(copies[-1], encoding="utf-8").read()
        # compare bodies only: the date line and file name may differ from the tree date legitimately
        strip = lambda s: s.split("\n", 1)[1]
        if strip(cur) != strip(text):
            print(f"STALE: {os.path.relpath(copies[-1], ROOT)} differs from the parts; run tools/thesis_code_side/make_reading_copy.py")
            sys.exit(1)
        print("reading copy up to date")
        return
    for old in glob.glob(os.path.join(DIR, "READING_COPY_*.md")):
        if old != out:
            os.remove(old)
    open(out, "w", encoding="utf-8").write(text)
    print(f"wrote {os.path.relpath(out, ROOT)} ({text.count(chr(10))} lines, {words(text):,} words)")


if __name__ == "__main__":
    main()
