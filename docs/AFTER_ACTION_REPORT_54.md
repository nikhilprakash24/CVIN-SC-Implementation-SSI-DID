# After-Action Report 54 — Scenario Traces from the CAV Suite and the Hand-off to the Visual Session

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-20, before the work. **Closed:** 2026-12-22. **Brief (the author):** "1,2,3 then a scenario focused work and hand off to
the visualization and simulation code session". **Plan:** `docs/PLAN_CAV_TRACES.md`, pushed with this opening.

## 1. Claim, pushed before the work (master plan §3.4)

No producer of record is run and no result of record is written. One new script, `cv2x-testbed/cav/trace_export.py`,
writes illustrative traces under `cv2x-testbed/cav/traces/`. `cav/engine.py` and the scenarios are not edited.

## 2. Relation to other work (guide rule 1.3.6)

This branch starts at the workspace head `378e838`, which holds the default branch plus report 53. The work reads
the visual session's trace format and readers and edits none of them. Nothing under `docs/thesis/` is edited.

## 3. Execution log

- 2026-12-20 — opened; plan written.
- 2026-12-20 — plan and this opening pushed as `9394c30`, before any code.
- 2026-12-22 — `cv2x-testbed/cav/trace_export.py` written as a subclass of the unchanged engine. Six tests in
  `cv2x-testbed/tests/test_cav_trace.py`. Pushed as `09e7bed`; a correction to the send events as `2c5e7cc`; the header's clean flag narrowed to code files as `704a4b1`.
- 2026-12-22 — traces written from `704a4b1`, clean code: the main arm of each scenario, seed 1, and the platoon
  with a re-check every 10 messages. The seven SSI-stack files are committed (11 MB).
- 2026-12-22 — the visual session's readers tried on the traces; results in the hand-off, §4. No reader edited.
- 2026-12-22 — scenario cards generated; hand-off written; a message sent to the visual session pointing at it.
- 2026-12-22 — decisions CAV-4, CAV-1 and D-1 recorded as answered (decision sheet §F). In the hub, the CAV-1
  ruling was recorded in `STATUS.md`, `docs/INDEX.md` and `BUILD_PLAN.md` (work order WO-CAV), the checksum manifest
  regenerated, and PR #1 merged with its four checks green (`4da96b0`).

## 4. Findings

- **A run of the suite is not fixed by its seed alone.** `Engine._read_states` iterates a Python set of vehicle
  ids. The order decides the order in which senders draw their send phases from the seeded generator, so the
  phases, and with them the message counts, change with Python's string-hash seed. Two untraced runs of
  `c4_preemption main 1` at 40 s gave 20,181 and 19,268 safety-message deliveries and 126 and 117 first contacts;
  two runs with `PYTHONHASHSEED=0` gave 18,954 and 117 both times. **What this does and does not change:** the 450
  runs of record are still 30 independent samples per arm, and every verdict is a statistic over them, so no
  register row is wrong. What is lost is the claim that seed n names one reproducible run. The engine is not
  edited here, because that would make every result of the suite stale. Recorded for the author as decision CAV-5.
- **The trace costs no re-run.** CAV-3 priced the export at a re-run of all 15 arms. A subclass that records and
  calls the inherited method changes no producer's scope. Gate G-1 (identical counts, traced against untraced, same
  seed and hash seed) holds on C1 in the test and held on C4 by hand. G-2 holds: `git diff` of `cav/engine.py`,
  `cav/scenarios/`, `cav/vqueue.py` and `cav/registry.py` against the workspace head is empty.
- **A wrong cell of mine, corrected.** The CAV-4 row said that k = 10 was "the suite's main arm" for the platoon.
  The platoon's main arm has no re-check and its arms of record are k = 1 and k = 30. The cell is corrected in the
  decision sheet and in the pack, with the date. The answer k = 10 therefore overturns a default, and its figures
  come from the sweep (#69), not from an arm of record.
- **The existing readers take the traces, with limits.** Five of six ran unedited. Their limits (a road drawn
  along one axis; messages matched to an exact step; one attack row per injection; role messages not drawn) are
  the work handed over.

## 5. Deviations from the plan

- T-2 planned both stacks committed. Only the SSI-stack files are (11 MB against 19 MB); the PKI file of the same
  run is written by the same command. Stated in the traces' README.
- T-2 gained one trace the plan did not list: the platoon at k = 10, because CAV-4 was answered k = 10.
- The first traces wrote a send event for a package that a scenario signs only to forge. Corrected before any
  trace was committed.

## 6. Not done

- No figure of a scenario and no edit to a reader: handed over.
- The hub's WO-CAV (the results section) and the D-1 chapter edits: hub work, not started.
- N-23 is not answered. The published pack pages stay private.

## 7. Checks at close

`tools/prepush_check.sh`: PREPUSH OK on the final tree (TDP drawings regenerated). `tests/test_cav_trace.py`: 6 passed.
Full `cv2x-testbed` suite on `863e94c`, after installing `ci/requirements-ci.txt`: 267 passed, 152 skipped.

