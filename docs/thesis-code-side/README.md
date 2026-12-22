# The CVIN thesis, written from the code side

**Author of record:** Nikhil Prakash (MASc, Electrical and Computer Engineering, University of British Columbia).
**Drafted:** 2026-12-11, from the committed artifacts of this repository at `a9f1f8e`, re-based 2026-12-12 on the default branch `172a99b`, and the hub repository
`nikhilprakash24/cvin-sc` at `28ca8cb`, for the author's review. The prose is a draft for the author to rewrite
in their own words before any submission; every number is taken from a committed file and cites its claim-register
row or result file.
**What binds it:** `docs/STYLE_AND_RIGOUR_GUIDE.md`, `docs/MEASUREMENT_CONDITIONS.md` (the claim register),
`docs/thesis/THESIS_FREEZE.md`.

## Why this directory exists

The thesis text under `docs/thesis/**` is frozen (decision D-R9, 2026-10-30): it was imported byte-identically into
the hub and must not change here. This directory is a **separate, complete draft** written from the implementation
side: it starts from the contracts, the harnesses, the testbed, the result files and the claim register, and
reports what they show. It is not an edit of the frozen chapters, and it is not the hub's unified thesis either.
It is the account a reader gets by opening the code first.

Three things distinguish it from the frozen chapters:

1. It quotes only the **current** register values. The frozen chapters carry figures the chapter audit
   (`docs/thesis/CHAPTER_AUDIT_2026-10.md`) marks as superseded: V2V 0.153 ms, P* ≈ 609, "ERC-4337 second-highest",
   "all five hypotheses supported". This draft uses 0.142 ms, P* ≈ 641, third-highest, and reports H1's update half
   as not supported.
2. It includes the work that landed after the freeze: the CAV scenario suite on real SUMO traffic
   (register rows #63–#68, December 2026), the hardened infrastructure experiments (I1–I5 on verifier v3), the
   freshness and relayed-write rows, and the basic digital-identity set (#53–#55).
3. It is organised around what the code does. Chapter 4 is the longest chapter.

## Files

| File | Contents |
|---|---|
| `00_front_matter.md` | Title, abstract, lay summary, conventions, attribution |
| `01_introduction.md` | Motivation, problem, research questions, hypotheses, contributions, scope |
| `02_background.md` | SSI and W3C standards, the nine substrates, MOBI VID, V2X security, ZKPs, agents, the gap |
| `03_methodology.md` | Conditions, operation set, gas, latency, security, conformance, pre-registrations, threats |
| `04_implementation.md` | The five layers as built: contracts, W3C layer, testbed, harness, ZK tier, Steward, tests, CI |
| `05_results.md` | Every measured result, by research question, with register rows |
| `06_discussion.md` | What the results mean: frontier, which standard when, asymmetry, freshness, the IDTx, agents |
| `07_conclusion.md` | Answers, verdicts, contributions, limitations, future work |
| `A_artifact_map_and_reproduction.md` | Every number's file and command; test counts; CI |
| `B_number_register.md` | Every number in this draft and the register row or file it comes from |

## Relation to the other two theses

| Text | Where | Status |
|---|---|---|
| Spoke thesis (7 chapters, frozen 2026-10-30) | `docs/thesis/` | Frozen; imported into the hub as `docs/12_spoke_import/text_839aab9` |
| Hub unified thesis (U1–U7 v2.0, 2026-11-21) | `cvin-sc/docs/10_drafts/` | The thesis of record for submission; specification-first; this repository is its "Lineage B" |
| This draft | `docs/thesis-code-side/` | Implementation-first account of the same evidence, current values, post-freeze work included |

Where this draft and the hub disagree on a number, the register row named here is the current value in this
repository, and the hub's `numbers_of_record_v1-0.csv` should be re-checked against it (section B lists the cases).

## Generated files

Five scripts under `tools/thesis_code_side/` generate the gas, security/V2V and pre-registration appendices, the
sessions index and the reading copy `READING_COPY_<date>.md`; each has a `--check` that runs in `tools/prepush_check.sh`.
Edit the parts and the sources, never the generated files. `CITATION_AUDIT.md` (generated) lists every register row the
draft cites with its status; `hub_patch/` holds the proposed hub register rows from the reconciliation sheet.
