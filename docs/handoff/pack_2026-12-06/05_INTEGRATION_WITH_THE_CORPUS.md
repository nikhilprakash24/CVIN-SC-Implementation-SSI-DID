# 5. Integration with the Corpus: Code, Written Record, Thesis

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-06. Part of the pack in this folder.
This document says where this work is joined to the rest of the programme, where the join is only a pointer, and
where there is no join yet.

## 5.1 The picture

```
  layer 1  contracts ────────────┐
  layer 2  credentials, resolver ┤   imported, not edited
  layer 3  cv2x-testbed/sumo/  ──┤   (identity layers: PKI and SSI)
                                 ▼
                  cv2x-testbed/cav/   engine, six scenarios, 450 runs
                                 │
          ┌──────────────────────┼─────────────────────────┐
          ▼                      ▼                         ▼
   claim register         generated documents         planning records
   #63 to #68             atlas, BP-503, cards        master plan, decision sheet
          │                      │
          └──────────┬───────────┘
                     ▼
        hub import (PR #1, open)  ──►  thesis text, in the hub only
```

## 5.2 Code

| This work touches | How | State |
|---|---|---|
| `cv2x-testbed/sumo/` identity layers (PKI and SSI) | **imported, not edited**, so register #27, #44 and #48 stay valid | joined |
| `cv2x-testbed/sumo/run_verify_scaling.py`, producer of #26 | one import line changed, because the pinned SUMO wheel installs a package named `sumo` that shadowed the folder. The measurement code is unchanged and #26 was not re-run | joined; recorded in report 46 |
| `cv2x-testbed/tests/` | 21 new tests in the existing "All Python suites (no skips)" CI job | joined |
| `ci/requirements-ci.txt` | SUMO 1.28.0 pinned, so CI runs the scenario tests on real SUMO | joined |
| `tools/prepush_check.sh`, `.github/workflows/test-contracts.yml` | the atlas check added to both | joined |
| `tools/run_identity/producers.json`, `scopes.json`; `docs/testing/check_stamps.py` | the suite's producers and result folders registered, so the stamp gate covers them | joined |
| Layer 1 contracts | **not touched**. The suite verifies in process and reads no chain | no join; step E-2 |
| Layer 2 resolver and credentials | not called in the message path | no join; step E-2 |
| Layer 5, zero-knowledge proofs | not in the message path | no join; step E-5 |
| Simulation visuals (pull request #23) | the suite writes a delivery trace in memory but no trace file the replay can read | no join; decision CAV-3 |
| Research expansion X4 and X5 | the suite is recorded as their base case: C3 and C4 are measured; the policies, the adoption sweep, delegation and nullifiers remain | pointer only |

## 5.3 The evidence engine

The repository proves its numbers by machine. The suite is inside every one of those checks.

| Check | What it proves for this work |
|---|---|
| Claim register, `docs/MEASUREMENT_CONDITIONS.md` | rows #63 to #68, each verified, with conditions and host |
| `docs/testing/claims.yaml`, `check_claims.py` | each quoted number equals the value in its result file |
| `check_stamps.py` | each result file was produced from clean code at a named commit |
| `docs/testing/latency_charter.py` | #63 and #67 are marked as within-session figures that may not be compared across sessions |
| `make_atlas.py --check` | the atlas and `verdicts.json` match the runs of record |
| `make_blueprints.py --check` | BP-503's 44 values match their sources (212 values across 24 sheets) |
| `make_result_cards.py` | one card for each of the six rows |
| The results dashboard and presentation generators | regenerated; they read the register |

## 5.4 The written record

| Document | What was added |
|---|---|
| `docs/MASTER_PLAN_2026-10-24.md` | the suite as a line of work (§3.4); the register count (§4) |
| `docs/DECISION_SHEET_2026-10-20.md` | open decisions CAV-1 to CAV-3; answer I-CAV |
| `docs/planning/BRANCH_REVIEW_2026-10-24.md` | §4, every open pull request with a recommendation |
| `docs/PLAN_RESEARCH_EXPANSION.md` | the suite as the base case of X4 and X5 |
| `docs/blueprints/INTEGRATION.md`, `sheets_000.py` | BP-503 placed with the chapter 5 sheets; the index sheet lists 24 |
| `docs/INDEX.md` | rows for the atlas, the plans and this pack |
| `SOURCES.md` §8 | search coverage for chapter 2's two absence claims |
| After-action reports 46, 48, 49 | the passes, with what went wrong |

## 5.5 The thesis

**The rule.** The thesis text in this repository is frozen from 2026-10-30 (`docs/thesis/THESIS_FREEZE.md`). The
text of record is the tag `thesis-of-record/text-2026-10-30`. Prose is edited in the hub
`nikhilprakash24/cvin-sc`. A new result reaches the thesis as a hub import. This work edited nothing under
`docs/thesis/` after the freeze.

**What is in the thesis already.** Chapter 2's four resolved source markers are in the text of record, and the hub
holds that text (`docs/12_spoke_import/text_839aab9/`).

**What is offered and not yet in.** The hub's pull request #1 adds twelve files, byte-identical, under
`docs/12_spoke_import/cav_82ab25a/`, marked as source material outside the hub's frozen scope R-1. It updates the
hub's index, status and checksum manifest. Its four checks are green. It is not merged.

**Where each result would go, if you rule CAV-1 yes.**

| Thesis place | What goes there | Register | Wording that must travel with it |
|---|---|---|---|
| Research question 4, real-time feasibility | the application-level answer: share of budget in six applications | #63 | "identity cost alone; ideal radio" |
| Results, after the V2V latency result (#27) | the scenario table, the headroom figure, the attack count | #63, #64 | "headroom against the test host"; the failed H-2 beside the passes |
| Results, freshness | revocation exposure with and without a re-check; the cost of a re-check | #65, #67, #68 | H-6's FAIL and H-6b's disclosure |
| Results or discussion, the physical effect | the preemption arms | #66 | "at least 34.9 s": the no-preemption trip is a lower bound |
| Discussion | first-contact-only revocation in both baselines; the 10 ms status check | atlas §3; report 46 §5 | these are findings about the baselines, not hypotheses |
| Limitations | ideal radio; one shared host; the baseline's permission model; the thresholds are this work's own | atlas; report 46 §6 | — |
| Threat model | the 27 attack rows as tested instances of the model's threats | #64 | — |
| Figures | Figure 1 and Figure 2 of the atlas; BP-503 | — | generated; do not redraw by hand |

**How it relates to the thesis's existing claims.**

| Existing claim | Relation |
|---|---|
| #27, V2V latency on simulated mobility | the suite is the same identity path under real traffic and per-application budgets. It extends #27 and replaces nothing |
| Decision D-12, the k the thesis defends | #65 and #67 give exposure and cost as functions of k in an application. They support stating the policy and the host condition together |
| Crux C3 and decision D2, RSU-to-RSU out of scope | unchanged. The suite's roadside units talk to vehicles only |
| Hypothesis numbering | the suite's H-1 to H-10 are local to `PREREGISTRATION.md`. They are not the thesis's H1 to H6. The hub section should name them "CAV H-1" and so on, or renumber |
| The hub's scenario profile (its chapter 4, §4.5) | the hub has its own invocation profile from scenarios S2 to S5 of the sandbox lineage. The CAV scenarios C1 to C6 are a different set, on a different code lineage. A crosswalk is owed before both appear in one chapter |

## 5.6 Where the corpus and this work disagree or do not yet meet

1. **Two code lineages.** The hub's evidence of record comes from the sandbox lineage (IMinimalSSI, options O1 to
   O18). This suite runs on the spoke's testbed lineage. The hub has ruled spoke numbers "indicative only" for gas.
   Whether CAV latency and outcome results are admissible as chapter evidence is the substance of CAV-1.
2. **Scope.** The hub's Master Writing Plan R-1 is frozen. The import says so and claims no place in the text.
3. **Names.** The hub has one naming authority for standards and options. The suite uses "PKI" and "SSI" for its
   two stacks. A hub section needs the crosswalk entry.
4. **Chapter numbering.** This repository's thesis has seven chapters; the hub's structure differs. Document 5.5's
   "results" and "discussion" are roles, not chapter numbers.
