# Hub-import note — the CAV scenario suite

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-03.
**Why this file exists:** `docs/thesis/THESIS_FREEZE.md` freezes the thesis text in this repository. A new result
reaches the thesis only as an import into the hub repository `nikhilprakash24/cvin-sc`. This note is the request; it
edits no thesis text.

**Ruling (2026-12-20, decision CAV-1):** admitted, as one results section and one discussion paragraph. The hub's
PR #1 is merged and the work is the hub's work order WO-CAV, which begins with a fresh import that includes
register #69 and `RECHECK_SWEEP.md`.

## What is offered

| Item | File | Register |
|---|---|---|
| Results, verdicts and limits in one document | `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` | #63 to #68 |
| Thresholds fixed before the runs, with amendments A1 and A2 | `docs/cav-scenarios/PREREGISTRATION.md` | — |
| Budgets and their sources | `docs/cav-scenarios/REQUIREMENTS.md` | — |
| Figures | `docs/cav-scenarios/figures/headroom_by_scenario.svg`, `c4_preemption_arms.svg` | — |
| Machine-readable verdicts | `cv2x-testbed/cav/results/verdicts.json` | — |
| H-6b per-receiver re-test | `cv2x-testbed/cav/results_h6/h6_retest.json` | #68 |

The commit to import is the one that adds this note (see `git log -1 -- docs/cav-scenarios/HUB_IMPORT_NOTE.md`).

## Where it would fit (the author decides)

- **Results chapter:** a section after the V2V latency result (#27), which used simulated mobility. This suite is
  the same identity path in real SUMO traffic, judged against each application's own budget.
- **Discussion chapter:** the two failed hypotheses (headroom below ten in dense traffic; H-6's test design), the
  first-contact-only revocation check in both baselines, and the cost of a status check against a 10 ms budget.
- **Limitations:** ideal radio; headroom is a ratio against one host; the PKI baseline has no permission model.

## What must travel with any quoted number

Its register row, the words "headroom against the test host" for every headroom figure, and the failed verdicts
beside the passed ones.
