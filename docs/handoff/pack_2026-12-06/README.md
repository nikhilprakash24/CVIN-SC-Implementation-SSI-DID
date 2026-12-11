# Presentation and Hand-off Pack, 2026-12-06

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-06 (after-action report 49).
**Plan, pushed first:** `PLAN.md` in this folder. **Covers:** the work of the layer-5 branch session from 2026-10-24
to 2026-12-06: the CAV scenario suite, chapter 2's sources, the hub import, and the integration passes.
**Rule:** this pack is a map. It adds no result. Every number is copied from the claim register
(`docs/MEASUREMENT_CONDITIONS.md`, rows #63 to #68) or from a dated file that is named beside it.

## The six documents

| # | Document | Read it when you want | Time |
|---|---|---|---|
| 1 | [Executive summary and guided tour](01_EXECUTIVE_SUMMARY_AND_TOUR.md) | the work in one page, the five points that matter most, and a 40-minute walk through the evidence | 10 min |
| 2 | [Full presentation](02_FULL_PRESENTATION.md) | every output, every part of the repository worth opening, and the command that reproduces each | 25 min |
| 3 | [Further steps](03_FURTHER_STEPS.md) | what comes next, in order, and what each step waits on | 8 min |
| 4 | [Decisions and input](04_DECISIONS_AND_INPUT.md) | what only you can decide, what the work needs from you, and where your view would help | 10 min |
| 5 | [Integration with the corpus](05_INTEGRATION_WITH_THE_CORPUS.md) | how this work joins the code, the written record and the thesis | 12 min |
| 6 | [Hand-off dossier](06_HANDOFF_DOSSIER.md) | what each other work thrust needs to connect to this one | 12 min |

## If you have five minutes

1. The identity path was placed inside six connected-vehicle applications on real SUMO traffic, with a certificate
   stack (PKI) and a self-sovereign stack (SSI) signing and verifying the same messages. 450 runs of record.
2. Ten thresholds were fixed before the runs. Eight passed and two failed. Both failures are reported as failures.
3. The work is on the default branch and the cv2x workspace branch, with CI green. Six register rows (#63 to #68)
   carry it.
4. One decision of yours gates its use in the thesis: decision CAV-1, the hub's pull request #1.
5. Nothing in `docs/thesis/` was edited. The thesis text is frozen in this repository.

## State on 2026-12-06

| Item | State |
|---|---|
| Default branch | holds everything in this pack (merge `a9f1f8e`, PR #33) |
| cv2x workspace branch | the same work (merge `86b1577`, PR #34) |
| Hub `nikhilprakash24/cvin-sc` | PR #1 open, checks green, **not merged**: it waits for your ruling |
| Claim register | 69 rows, 52 verified (68 and 51 when this pack was written; #69 added 2026-12-11) |
| Open pull requests here | #13, #22, #23, #24, #29, #30: each has a recommendation in document 4 |

## Sharing

The published pages of this pack are private. Decision N-23 (the AI-use statement) is still open, and the decision
sheet says nothing is shown outside the project until it is answered.
