---
id: CB-03-ALT-1-what-the-rules-caught
kind: alternate
extends: Ch. 3 §3.2, §3.11 (an alternate telling of the methodology through the defects its rules caught)
sources: [docs/DEFECT_LOG.md §F–§G, docs/MEASUREMENT_CONDITIONS.md §5, docs/STYLE_AND_RIGOUR_GUIDE.md, docs/testing/check_docs_numbers.py, docs/testing/check_stamps.py]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

# What the rules caught: the methodology told through its own failures (alternate to Ch. 3 §3.2 and §3.11)

Chapter 3 states the measurement discipline as rules: condition tags, a claim register with a status per row, a run
of record on a clean tree, a stale-figure checker, pre-registration before a run. Stated as rules they read as good
intentions. This block tells the same methodology the other way: as the list of things the rules caught in this
repository, taken from the defect log's sections F and G (the adversarial review of 2026-10-09 and the audit that
closed work milestone WM-1 on 2026-10-10), with the rule each one belongs to. Every item is a defect in the thesis's
own apparatus, not in a contract. A committee reading §3.11's threats to validity may find this the more convincing
form.

## The register kept values the harness had already moved (D43, D44, D50, D58)

**Rule 1 (register status).** Six V rows (#29, #30, #34–#36, #39) still carried pre-merge harness values after the
harness was re-run on 2026-10-09; ERC-735 creation read 1,535,776 where the run of record said 1,757,881 (D43). The
stale-figure checker had been told to stop flagging 1,535,776 (superseded) on the strength of the stale row (D44). Seven more V rows
rested on producing code that had changed after the stamped commit, and said nothing about it (D50). Row #31 quoted
ERC-1056 resolution at h = 50 as "≈65–71 ms" (superseded) where its run of record read 103.177 ms (D58). What came out of it:
status V now means re-executed on the trunk with a stamp, the stamp inventory column names the code that changed, and
§5.D of the register lists every superseded value so that a reader meeting one in old text can place it.

## The "dirty tree" flag could never be true (D33, D49)

**Rule 2 (run of record on a clean tree).** The run stamp in three producers used repository-relative pathspecs from a
subdirectory, so `git status` was asked about paths that did not exist and the flag was always clean (D33). After the
fix, code outside the scoped paths (the security harness, the testbed scripts, post-processing) still did not mark a
run dirty (D49). The stamp now anchors at the repository root and the scope is listed in the header of every result
file; `check_stamps.py` reads it back, and its own inventory had the negation of `tree_clean` inverted (D34). The rule
that every result file carries `code_clean` and `tree_clean` as two separate booleans is the residue of these three.

## The stale-figure checker let live stale figures pass (D35, D48)

**Rule 3 (no superseded figure in live text).** The checker scanned 7 files; a history marker matched as a substring
("old " inside "cold "), number formatting let 1,535,776 through as 1535776, and one value it called stale was current
(D35). In its third round, test-count phrasings ("217 tests", "369-test") were not matched and an ordinary word
excused a whole line (D48). It now scans 310 files, with a pending list for the frozen chapters whose fix is a hub
import (35 pending at `99bb5e7`), and its `stale_numbers.yaml` carries rounded and arrowed forms. The appendices in
this draft are generated and checked for the same reason: a hand-copied table is a stale figure waiting to happen.

## "Deterministic" without "for fixed inputs" (D45, I4 amendment A4)

**Rule 4 (gas is exact for fixed inputs, and inputs include the keys).** Gas was called "deterministic, byte-identical"
without the qualifier; I4's two-run range understated the spread because the keys were random (D45). The
pre-registration's amendment A4 fixed the key seed before the registered re-run and I4 was reported over 30 runs; the
12-gas calldata zero-byte phenomenon (CB-MN-1) is what the rule was missing. The gas charter (`GAS_CHARTER.md`, Appendix
F.5) lists the 33 harness cells that vary and why.

## A hypothesis called "Pareto-optimal" without its scope (D46)

**Rule 5 (a verdict carries its scope).** Chapter 7 called H5 Pareto-optimal without the six-criterion scope that
register #36 requires. The row now names the criteria and the finding is reported as "H5 first half supported, second
half not", which is how §7.3 of this draft states it.

## Tests that could not fail (D55, D47, D56)

**Rule 6 (a count is a result only if a guard would notice its fall).** VC proof options were not pinned, so a mutant
that changed the signing payload passed 358 tests; odometer rollback had no positive test; forged attestations were
untested (D55). No guard noticed a deleted test or demo, and pull requests ran no CI (D47). `npx hardhat test` rewrote
tracked report files as a side effect, so a test run could change a result (D56). The test counts in §5.1 (564 and
380) are guarded by `check_test_counts.py` because of D47; the security matrix is written to an untracked run
directory because of D56; the grand report's 92 demos exist because of D55.

## The register and the chapter disagreed on the same number (D59, D60, D62)

**Rule 7 (one source per number).** Chapter 6 said 90 injected attacks (3 × 30; superseded) where the result file said 150 (D59);
row #33's headline latencies came from a first run whose bytecode was gone, with the committed files holding a second
run (D60); a scope-change entry cited the parity result as #30 where it is #33 (D62). The convention that every number
in this draft carries its row, and that Appendix B lists them all, is the answer to these three, and the hub
reconciliation sheet of 2026-12-12 is the same rule applied across two repositories.

## What this list is for

Section 3.11 names threats to validity in the usual categories. This list is the evidence that the apparatus was
tested against itself and found wanting fourteen times in two days, and fixed. A reader who wants to know whether a
number in this thesis can be trusted should ask which of these rules protects it and look for the row.

⟦AUTHOR: whether this replaces §3.11's prose or becomes §3.12; and whether to name the reviewer passes (after-action
reports 11 and 12) as the methodology's own audit, in your words.⟧
