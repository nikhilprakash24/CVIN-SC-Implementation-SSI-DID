# After-Action Report 50 — The Re-check Sweep (Step E-7): How Often to Re-check Revocation

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-11, before any run. **Brief (the author):** "continue". **Reading of the brief:** the next step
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
