# After-Action Report 49 — TDP Runbook Phase 1 and 3 for the CAV Scenario Suite (register #63 to #68)

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-12, on a branch from the default branch (`172a99b`, after PR #24 and #33); report 48 was the last.
Closed at the end of this pass.
**Brief (the author, 2026-12-12):** merged, continue.

## 1. What a fresh look shows
PR #25 merged on 2026-12-04; the trunk and the default branch are one history, and the work since (reports 44 to 48)
is on the default branch. The package's four guards are green there. The register has 68 rows; six V rows are cited by
no requirement (#63 to #68, the CAV scenario suite: six connected-vehicle applications on real SUMO traffic, with
pre-registered H-1 to H-10 and H-6b). That is runbook phase 1's trigger. The suite also changes a fact the package
states in several places: "no SUMO run of record" is no longer true for the message path (though rows #27, #44 to
#48 keep their mock mobility), which is phase 3's trigger for risk R-02 and the TRL row of P0.

## 2. Plan
| Step | Work | Gate |
|---|---|---|
| C1 | Phase 1: a group CAV in `requirements.yaml`, one shall-statement per pre-registered hypothesis family (#63 to #68), verdicts read from `cv2x-testbed/cav/results/verdicts.json`, each row's limit carried (ideal radio, shared host, H-2 and H-6 FAIL as they fell) | `make_vcrm.py --check`; no V row uncited except the eight history and snapshot rows |
| C2 | Phase 3: R-02 re-rated (real SUMO for the CAV suite; the Phase 1 rows keep mock mobility); TDP-001's P0 readiness row; TDP-007's limits; DWG-001's P0 text; every "no SUMO run of record" sentence in the package made exact | stale check; `make_blueprints.py --check`; probe |
| R | Records; push; pull request to the default branch; CI read and recorded | CI green |

**Defaults.** C1-a: the CAV rows enter as a group of their own, not folded into RTV or SEC, because their condition
(real SUMO, ideal radio) differs from every other message-path row. C2-a: the TRL of P0 rises only to the level the
rows support (a laboratory run of real traffic; still no radio).

## 3. Execution log
- 2026-12-12 — report opened on branch `claude/tdp-cav-rows-phase1`.
