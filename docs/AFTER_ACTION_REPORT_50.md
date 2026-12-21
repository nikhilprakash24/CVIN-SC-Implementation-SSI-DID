# After-Action Report 50 — The Re-check Sweep (Step E-7): How Often to Re-check Revocation

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-11, before any run. **Closed:** 2026-12-11. **Brief (the author):** "continue". **Reading of the brief:** the next step
in the hand-off pack that needs no decision and makes no result of record stale, which is step E-7 of
`docs/handoff/pack_2026-12-06/03_FURTHER_STEPS.md`.
**Thresholds, fixed before the runs:** `docs/cav-scenarios/PREREGISTRATION.md`, amendment A4 (K-1 to K-4).

## 1. Claim, pushed before the work (master plan §3.4)

**Producer named:** `cv2x-testbed/cav/recheck_sweep.py`, a new producer. It writes
`cv2x-testbed/cav/results_k/recheck_sweep.json` and nothing else. 200 runs: C1 and C6, k = 1, 3, 10, 30 and never,
seeds 1 to 20, one at a time. No other producer is run. The engine, the queue replay, the scenarios, the networks
and the registry are not edited, so the suite's 15 result files and `h6_retest.json` stay current.

## 2. Relation to other work (guide rule 1.3.6)

This branch is level with the default branch plus the hand-off pack (report 49), which is not yet merged. The
workspace branch holds the same work up to PR #34 and nothing newer. The sweep adds one script, one test, one
result folder and, after the runs, one register row. It imports `compact` from `run_cav_stats.py` and edits no
existing code. Nothing under `docs/thesis/` is edited.

## 3. Execution log

- 2026-12-11 — opened. Driver written and tried on single runs (disclosed in amendment A4). Guard test added:
  each of K-1 to K-4 is shown to fire on its own violation.
- 2026-12-11 — pre-registration (amendment A4), driver, guard test and this report pushed as `4678a78` before any
  run of record.
- 2026-12-11 — 200 runs of record from `4678a78`, clean code and clean tree, one at a time, nothing else running.
  The background limit of two hours stopped the driver after 110 runs; it was started again from the same commit
  and ran the other 90. The driver skips finished runs, and the collector checks that all 200 carry one commit.
  No run failed and none was dropped.
- 2026-12-11 — collected into `cv2x-testbed/cav/results_k/recheck_sweep.json`. Document generated:
  `docs/cav-scenarios/RECHECK_SWEEP.md`, by `docs/cav-scenarios/make_recheck_sweep.py`, with a `--check` added to the
  pre-push guard and to CI. Register row #69 and its claim entry added.

## 4. Results

| | Threshold | Observed | Verdict |
|---|---|---|---|
| K-1 | C1, both SSI layers: accepted after the revocation, worst receiver and run, fewer than k | 0, 1, 8, 25 for k = 1, 3, 10, 30 | PASS |
| K-2 | SSI median ratio does not fall as k grows | C1 0.604, 0.792, 0.876, 0.904; C6 0.381, 0.650, 0.789, 0.858 | PASS |
| K-3 | C1, SSI: some k with ratio at least 0.90 and exposure at most 1.0 s on both layers | none (k = 10: 0.876 and 0.80 s; k = 30: 0.904 and 2.43 s) | **FAIL** |
| K-4 | C6, SSI, k = 10: median inside #67's [0.885, 0.958] | 0.789 [0.730, 0.911] | **FAIL** |

## 5. What the two failures mean

- **K-3.** The sweep does not hand over a k that meets both design thresholds. The miss is narrow (the interval at
  k = 10 includes 0.90), but the verdict stands as worded. The choice is put to the author as decision CAV-4, with
  k = 10 recommended on the safety side. Step E-7 is therefore measured but not closed.
- **K-4.** Register #67's C6 figure, 0.936, was not reproduced: this session gives 0.789. The intervals overlap,
  the sessions differ, and this sweep has 20 seeds against 30. #67 is not edited; it keeps its value and its pass
  against H-9 (at least 0.80) as history. Note that 0.789 is below 0.80, so H-9 would not have passed on this
  session's median. Row #69 says the C6 cost at k = 10 is to be quoted as the range of the two sessions. A run on
  a dedicated host (CAV-2) is what would settle it.

## 6. Deviations and limits

- 20 seeds, not the suite's 30; stated in A4 before the runs.
- The driver ran in two parts because of a time limit on background commands, from one commit.
- Absolute headroom is lower in this session than in the suite's files (shared host). Only paired ratios are
  reported as results.
- A re-check is an in-process verification here; a chain or status-service read costs more (atlas §3).

## 7. Checks at close

`tools/prepush_check.sh`: PREPUSH OK, after regenerating the dashboard, the result cards (card for #69 added), the
presentation draft, the test register and the TDP matrix and drawings. `pytest tests` in `cv2x-testbed`: 139 passed,
43 skipped. Nothing under `docs/thesis/` changed.
