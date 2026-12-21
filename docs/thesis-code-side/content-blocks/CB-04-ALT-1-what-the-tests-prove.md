---
id: CB-04-ALT-1-what-the-tests-prove
kind: alternate
extends: Ch. 4 §4.8, §4.9; Ch. 5 §5.10
sources: [04_implementation.md §4.8–4.9, 05_results.md §5.10, sandbox/grand/report/GRAND_REPORT.md, .github/workflows/*.yml, tools/prepush_check.sh, docs/DEFECT_LOG.md, CB-APP-G-defect-log.md]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Chapter 4, told by what each test suite proves

The implementation chapter is written layer by layer (§4.1 to §4.7), with the tests at the end (§4.8). This
alternate inverts it: it takes each test suite of record and says what claim in the thesis would be unsupported if
that suite were removed. It suits a reader who trusts code only as far as it is exercised, and it makes the
"nothing skipped" rule (§4.8) load-bearing rather than decorative. Counts are those of the grand report of record
regenerated 2026-12-11 on the default branch (§4.8, §5.10).

## 4A.1 The suites, and the claim each one carries

| Suite (count of record) | What it exercises | Thesis claim it carries | If removed |
|---|---|---|---|
| L1 identity mechanisms, Hardhat (99 passing) | each of the nine contracts' create, update, delegate, revoke, transfer paths in isolation | that the nine implementations do what §4.2 says, so that the gas table (#25) compares like with like | the gas table would compare nine contracts whose operations are only asserted equivalent |
| L1 + L2 per-option, regression and security, Hardhat (564 passing) | option-by-option behaviour of every contract, the regression tests for each defect fixed, the 43 security scenarios (#28) | that every high-severity defect in the log is closed by a test, and that "43/43 defended" means reverted with the documented reason | the defect log would be a list of promises; the security result would be a one-off run |
| L3 + L4 Python (380 passed) | the testbed's providers and use cases, the W3C checker, the comparison framework's readers | that the latency campaign (#27) measured the code path described in §4.4.2, and that the 94.3 % score (#4) is computed by code that is itself tested | the V2V and conformance results would rest on scripts with no test of their own |
| Demos (92, 1,758 steps, 597 transactions, 0 failures) | every documented operation of every contract run against a live local chain, with the expected revert reasons | that the contracts walk-through (`CB-04-1`) describes executable behaviour, including the flagged steps that are expected reverts | the walkthrough's typed "Reading" lines would be unverified prose |
| Lifecycle use cases (12 of 12) | the MOBI VID I and II lifecycles end to end across backends | that H4 (§5.3) compares full lifecycles, not single calls | the backend comparison would be a per-operation table only |

## 4A.2 The guards

Three workflows run on every push (§4.8), and the local pre-push script runs the same gates. Each is a guard on a
thesis number, not on code style.

| Guard | Protects | How it fails |
|---|---|---|
| `test-contracts.yml` | the "nothing skipped" totals (§5.10) | a skipped or pending test fails the job |
| `benchmark.yml` | the point benchmark (#25) and the blueprint data lock | any gas value that differs from the committed `gas_benchmark.json` fails |
| `w3c-compliance.yml` | the conformance score (#4) | a score below 94.0 % fails |
| `tools/prepush_check.sh` | every generated document, the register's internal consistency, the stale-figure scan, the content-block generators of this directory | any `--check` that finds its emitted file stale, any register row whose source disagrees, any superseded figure quoted without a history marker |

Rule 1.3.11 of the style guide requires that every guard be shown to fire on a broken version before it counts as
evidence; §4.8 states that this holds for the three workflows. For the content-block generators added in 2026-12
the probe was the same each time: the generator's `--check` run against the committed copy after an upstream
re-run of the testbed, which it reported stale (the 2026-12-21 refresh of `CB-04-1` and `CB-06-1` after a 12 to 36
gas movement is the most recent instance, recorded in `WORK_PATHS.md` §0).

## 4A.3 The defect log as the sixth suite

§4.9 reads the defect log as a result. In this ordering it is the suite that exercised the *writing*: 81 entries
found by the verification passes, the demos, the audits and the pre-registered re-runs. Every high-severity entry
is closed by a regression test in the layer that owns the path, so each is also a row of the second suite above.
The six that remain open at low or medium severity are named where they narrow a claim. Appendix G
(`CB-APP-G-defect-log.md`) lists all 81 with the figure each one changed, marked as history.

## 4A.4 What the ordering costs

The layer ordering of §4.1 to §4.7 explains how the system is built; this ordering explains why its numbers can be
believed. A thesis needs both, and the second is shorter. The recommended placement is as §4.8 expanded into a
section of its own with tables 4A.1 and 4A.2, leaving §4.1 to §4.7 as they are; the alternative, leading Chapter 4
with this block, suits the paper cuts more than the thesis.
