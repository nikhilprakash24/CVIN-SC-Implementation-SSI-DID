# After-Action Report 46 — The Identity Path Inside Six CAV Scenarios (the CAV Scenario Suite)

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-11-30. **Closed:** 2026-12-03. **Brief (the author):** "go well above and beyond here and place it
within CAV scenarios".
**Plan, written first:** `docs/PLAN_CAV_SCENARIOS.md` (`3e2c982`). **Thresholds, fixed before the runs:**
`docs/cav-scenarios/PREREGISTRATION.md`. **Result:** `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` (generated); register
#63 to #68.

## 1. Relation to other work (guide rule 1.3.6)

Written in the plan, section 2, before any code. In short: the identity layers of `cv2x-testbed/sumo/` are imported
and not edited, so #27, #44 and #48 stay valid; the research-expansion X-series is complementary and not built here;
new code lives in `cv2x-testbed/cav/` and `docs/cav-scenarios/`; shared registers were edited last, after a fetch that
found this branch 0 commits behind both the default branch and the workspace branch. Nothing under `docs/thesis/` is
edited (`docs/thesis/THESIS_FREEZE.md`).

## 2. What was built

| Part | Where |
|---|---|
| Engine on real SUMO 1.28.0 (libsumo): dual-stack signing and verifying of every message, role layer with re-check, delivery trace | `cv2x-testbed/cav/engine.py` |
| Verification-queue replay and the headroom search | `cv2x-testbed/cav/vqueue.py` |
| Six scenarios with their networks, application logic and attacks; 15 arms | `cv2x-testbed/cav/scenarios/`, `networks/`, `registry.py` |
| Runner (30 seeded runs per arm, stamped) | `cv2x-testbed/cav/run_cav_stats.py` |
| Budgets, each read in its source | `docs/cav-scenarios/REQUIREMENTS.md` |
| Atlas generator: verdicts computed from thresholds, two figures, `--check` | `docs/cav-scenarios/make_atlas.py` |
| Tests: 9 on the queue, 11 on the scenarios (real SUMO, one process each) | `cv2x-testbed/tests/test_cav_queue.py`, `test_cav_scenarios.py` |

## 3. Results, as observed

450 runs of record (15 arms, seeds 1 to 30), every result file `code_clean` true.

| Id | Verdict | Observed |
|---|---|---|
| H-1 identity share of budget ≤ 10 % | PASS | largest 7.3 % (C1 platoon control, SSI) |
| H-2 headroom ≥ 10, every scenario and stack | **FAIL** | 11 of 12; SSI 8.5 in the congested grid (C6); SSI 10.2 in the platoon |
| H-3 PKI ÷ SSI headroom ≤ 2 | PASS | 1.55 to 1.84 |
| H-4 every attack refused, reasons as listed | PASS | 5,438,171 of 5,438,171 |
| H-5 exposure under re-check < k | PASS | at most 24 (k = 30), 4 (k = 5), 0 (k = 1) |
| H-6 no re-check: all receivers still accept at the end | **FAIL** | role layer 8 of 30 runs; vehicle layer 30 of 30 |
| H-7 preemption shortens the trip | PASS | saving at least 34.9 s |
| H-8 the check is what stops the intruder | PASS | 0 grants with it; median 55 per run without |
| H-9 re-check every 10 messages keeps ≥ 0.80 of headroom | PASS | 0.936 |
| H-10 replay flood keeps ≥ 0.80 of headroom | PASS | 1.065 (SSI), 1.055 (PKI) |

## 4. Deviations and what went wrong

- **Session break (amendment A1, written before the re-runs).** The runs stopped for three days after the first batch
  and the container changed. The C1 and C6 main arms were run again beside their comparison arms; the first-session
  files are kept in `cv2x-testbed/cav/results/session1/`. The two sessions differ by a large factor (C1 SSI 7.3 then
  10.2). **Consequence for H-2:** the platoon's SSI verdict depends on the session (7.3 would fail, 10.2 passes).
  The results of record are the second runs, as A1 fixed before they ran, but the honest reading is that SSI's
  platoon headroom is at the threshold, not clear of it.
- **H-6's test did not match its wording (amendment A2, after the runs; verdict unchanged).** The test counted every
  receiver that heard the revoked member after the revocation, including a truck that joined later and correctly
  refused the credential at first contact. That is a fault in the test's design. The verdict stays FAIL; the atlas
  gives the breakdown and labels it as read after the runs.
- **A batch was stopped by the two-hour background limit** just after its last timing arm finished. No completed
  result was lost; the five count-and-outcome arms were started again on their own.
- **Development errors caught before the pre-registration:** an unsorted route file meant cars never spawned and the
  warning was suppressed (SUMO warnings are now recorded in every result); `netconvert` moved the network's origin so
  a roadside unit found no receivers; attack counters were keyed by tag alone; role re-checks were not charged in the
  extra-cost sweep. Each is fixed and covered by a test.
- **The first push failed CI, and the fault was mine.** Pinning the `eclipse-sumo` wheel installs a top-level Python
  package named `sumo`, which shadowed the testbed folder `cv2x-testbed/sumo/` in `run_verify_scaling.py`
  (`from sumo.sumo_identity_integration import ...`), so `test_verify_scaling_driver.py` failed. I had run the CAV
  tests and the pre-push guard locally but not the whole Python suite with the wheel installed. Fix: the driver now
  imports the layer by file name from its own folder. This edits the producer of register #26 by an import line
  only; its measurement code is unchanged and #26 was not re-run.
- **One run has no platoon join** (seed 8): the joining truck never came within the request distance. Reported in
  the atlas, not excluded.

## 4b. H-6b, added 2026-12-03 at the author's request

The author asked for H-6 to be re-tested as worded. Amendment A3 pre-registered H-6b before the run and discloses
that the pattern had already been seen. A new script (`cv2x-testbed/cav/h6_retest.py`) reads the unchanged engine's
delivery trace per receiver, so no existing result is made stale. Result (register #68): **PASS**, 30 of 30 runs on
both layers; 157 role-layer and 180 vehicle-layer trusting receivers, none refusing after the revocation; 22 late
receivers, all refusing. H-6 keeps its FAIL.

## 5. Findings about the baselines (not hypotheses)

- Both vehicle layers check revocation **only at first contact**. Without a re-check, a revoked platoon member is
  accepted to the end of the run (15 s here; unbounded in principle).
- The PKI baseline draws certificates from a **pool of 20** and changes every **100 messages** (a deployed system:
  about every five minutes). Once a receiver has cached all 20, a revocation is never seen. Its first-contact count
  is therefore high and its extra-cost figures pessimistic.
- A status check that costs 10 ms on each first contact or re-check takes platoon-control headroom from 10.2 to 0.7
  (SSI): the 10 ms budget cannot absorb one such check. At 100 ms no scenario meets its budget at any hardware speed.

## 6. Limits

Ideal radio; headroom is a ratio against one shared cloud host and a Python implementation; the PKI baseline has no
permission model; budgets are whole end-to-end budgets; mobility is SUMO's; H-1's tenth and H-2's factor of ten are
this work's own design thresholds, not from a standard.

## 7. Checks

`tools/prepush_check.sh` passes with `docs/cav-scenarios/make_atlas.py --check` added to it and to CI. The CAV tests
run in the existing "All Python suites (no skips)" job; `ci/requirements-ci.txt` now pins SUMO 1.28.0.

## 8. Open for the author

- Whether these results should reach the thesis: `docs/cav-scenarios/HUB_IMPORT_NOTE.md`.
- Whether to repeat the headroom runs on a dedicated host, which would settle the platoon's H-2 reading.
