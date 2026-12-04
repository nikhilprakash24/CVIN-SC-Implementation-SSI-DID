# PLAN — Integrating the CAV Scenario Suite with the Other Lines of Work

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-04, before any step below.
**Brief (the author, 2026-12-04):** "integrate with other work and continue - look around plan and go".
**Reading of the brief:** the same as decision B-1 ("integrate with the other code sessions", 2026-10-24): do the
recommended integration, and leave every standing decision in force. **Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`
(rule 1.3.6); `docs/thesis/THESIS_FREEZE.md`.

## 1. What was found (2026-12-04)

| Line of work | State against the default branch | Standing decision | Relation to the CAV suite |
|---|---|---|---|
| Default branch | holds the CAV suite (PR #31, `a15c477`) | — | — |
| Workspace branch (PR #25, trunk to default) | 4 ahead (after-action report 47 and the merge of PR #32), 1 behind, no conflict | the author's merges so far | carries the suite already (PR #32) |
| This branch | 1 ahead (`SOURCES.md` §8 search coverage) | — | — |
| Simulation visuals (PR #23) | 24 ahead, 0 behind, no conflict | **B-2: kept apart.** It edits the producers of register #27 | Its real SUMO network, trace format and replay could draw the six scenarios. The CAV engine writes no trace file today |
| Smart contracts phase 3 (PR #24) | 19 ahead, 0 behind, no conflict | the author's to merge: it changes `mintVehicle` and re-measures gas | none: the suite touches no contract |
| Research expansion X1 (PR #30) | 47 ahead, 45 behind, conflict | **B-4: documents only, taken; code waits for D-13** | X4 (dual-stack intersection) and X5 (ambulance green wave) overlap C3 and C4 |
| Blueprint drawings (PR #29) | 3 ahead, 411 behind, conflict | B-1: merged at Rev C through report 40 | the drawing set has no sheet for the suite |
| IDTx phase 1 (PR #13), website artifacts (PR #22) | 50 and 2 ahead; 145 and 79 behind | none recorded | none |
| Hub `cvin-sc` PR #1 | open, green | the author's ruling | the import of this suite |

## 2. Steps

| Step | Work | Gate |
|---|---|---|
| I-1 | A blueprint sheet for the suite (BP-503), every value bound through `docs/blueprints/data.py` to `verdicts.json` | `make_blueprints.py --check` passes; the sheet is looked at |
| I-2 | `docs/PLAN_RESEARCH_EXPANSION.md`: record which parts of X4 and X5 the suite has now measured (C3, C4) and which remain (adoption sweep, delegation, nullifiers, audit opening) | text only; no X-series number changes |
| I-3 | Master plan, decision sheet and branch review brought up to date: the suite as a line of work, the state of each open pull request with a recommendation, and the new open decisions | pre-push guard passes |
| I-4 | PR #25 (trunk to default) merged if CI is green on its head and it still merges cleanly. Its remaining content is the workspace session's report 47 | head unchanged at merge time |
| I-5 | This branch to the default branch by pull request, then to the workspace branch, as with PR #31 and PR #32 | CI green; workspace head unchanged |

## 3. Not done, and why

- **PR #23 is not merged** (B-2 stands). A trace export from the CAV engine would let its replay draw the scenarios,
  but the engine is in the scope of the suite's results of record, and changing it marks them "code changed since".
  Recorded as an open decision with its cost.
- **PR #24 is not merged.** A contract change and a gas re-measurement are the author's to accept.
- **PR #30's code is not merged** (B-4, D-13).
- **PR #29, #13 and #22 are not merged or closed.** A recommendation is recorded for each.
- **Nothing under `docs/thesis/` is edited by hand.**
