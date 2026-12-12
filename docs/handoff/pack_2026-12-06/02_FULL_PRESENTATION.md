# 2. Full Presentation: Everything Produced and What to Check Out

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-06. Part of the pack in this folder.
This document lists every output of this line of work from 2026-10-24 to 2026-12-06, where it lives, how to
reproduce it, and which parts of the wider repository are worth opening. Paths are relative to the repository root.

## 2.1 The work in order

| Dates | Pass | What was done | Record |
|---|---|---|---|
| 2026-10-24 | Sync pull requests #16 and #17 | CI repaired; the default branch and the workspace branch brought level | merge commits |
| 2026-10-31 to 11-30 | Chapter 2's six source markers | four replaced by citations read at source; two absence claims reworded to name the search coverage | `docs/PLAN_CH2_SOURCES.md`; `SOURCES.md` §8; PR #28 |
| 2026-11-30 to 12-03 | The CAV scenario suite | engine, six scenarios, 450 runs, atlas, six register rows | `docs/PLAN_CAV_SCENARIOS.md`; report 46; PR #31, #32 |
| 2026-12-03 | H-6b | the per-receiver re-test of H-6, pre-registered as amendment A3 | report 46 §4b; register #68 |
| 2026-12-03 | Hub import | twelve files offered to the thesis hub as source material | hub PR #1; `docs/cav-scenarios/HUB_IMPORT_NOTE.md` |
| 2026-12-04 | Literature search coverage | eight site-restricted queries for the two absence claims; no counterexample | `SOURCES.md` §8 |
| 2026-12-04 | Integration | blueprint sheet BP-503; planning records; every open pull request reviewed | `docs/PLAN_CAV_INTEGRATION.md`; report 48; PR #25, #33, #34 |
| 2026-12-06 | This pack | seven documents and a private page set | `docs/handoff/pack_2026-12-06/`; report 49 |

## 2.2 The CAV scenario suite: code

| Part | Path | What it does |
|---|---|---|
| Engine | `cv2x-testbed/cav/engine.py` | drives real SUMO 1.28.0 through `libsumo`; signs and verifies every message under both stacks; role layer with a re-check every k messages; delivery trace |
| Queue replay | `cv2x-testbed/cav/vqueue.py` | single-server first-in first-out replay of the measured trace; the headroom search |
| Scenarios | `cv2x-testbed/cav/scenarios/c1_platoon.py` to `c6_grid.py` | application logic and attacks for each of the six scenarios |
| Networks | `cv2x-testbed/cav/networks/` | the SUMO network sources, built by `netconvert` |
| Arms | `cv2x-testbed/cav/registry.py` | the 15 arms and which of them report latency |
| Budgets in code | `cv2x-testbed/cav/requirements.py` | the budgets of `REQUIREMENTS.md` as constants |
| Runner | `cv2x-testbed/cav/run_cav_stats.py` | 30 seeded runs per arm, one process each, stamped, with bootstrap intervals |
| One run | `cv2x-testbed/cav/run_one.py` | one scenario, arm and seed |
| H-6b | `cv2x-testbed/cav/h6_retest.py` | reads the unchanged engine's trace per receiver |
| Tests | `cv2x-testbed/tests/test_cav_queue.py`, `test_cav_scenarios.py` | 21 tests; the scenario tests run real SUMO |

## 2.3 The CAV scenario suite: results and documents

| Output | Path | Note |
|---|---|---|
| Runs of record, 15 arms | `cv2x-testbed/cav/results/<scenario>__<arm>.json` | 30 runs each; header gives host, libraries, commit and `code_clean` |
| First-session runs, kept as history | `cv2x-testbed/cav/results/session1/` | superseded by amendment A1; never deleted |
| Verdicts, machine-readable | `cv2x-testbed/cav/results/verdicts.json` | derived by the atlas generator |
| H-6b result | `cv2x-testbed/cav/results_h6/h6_retest.json` | register #68 |
| **The atlas** | `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` | generated; the one document that holds every result |
| Pre-registration | `docs/cav-scenarios/PREREGISTRATION.md` | thresholds, design, disclosure, amendments A1 to A3 |
| Requirements | `docs/cav-scenarios/REQUIREMENTS.md` | each budget with its source, clause and quote |
| Figures | `docs/cav-scenarios/figures/headroom_by_scenario.svg`, `c4_preemption_arms.svg` | generated with the atlas |
| Atlas generator | `docs/cav-scenarios/make_atlas.py` | `--check` runs in CI and in the pre-push guard |
| Hub-import note | `docs/cav-scenarios/HUB_IMPORT_NOTE.md` | the request to the thesis hub |
| Blueprint sheet | `docs/blueprints/sheets/BP-503.svg` | 44 values bound to `verdicts.json` and `h6_retest.json` |

## 2.4 Register rows added

| Row | Claim in one line | Hypotheses |
|---|---|---|
| #63 | identity share of budget at most 7.3 %; headroom by scenario and stack | H-1, H-2, H-3 |
| #64 | 5,438,171 of 5,438,171 attack messages refused across 27 attack rows | H-4 |
| #65 | revocation exposure with and without a re-check | H-5, H-6 |
| #66 | the traffic effect of the preemption check | H-7, H-8 |
| #67 | the cost of a re-check and of a replay flood in the densest scenario | H-9, H-10 |
| #68 | H-6b, the per-receiver re-test | H-6b |

Each row has an entry in `docs/testing/claims.yaml` (c63 to c68), so CI checks the quoted number against its result
file. Rows #63 and #67 are in the latency charter as within-session figures. Each row has a result card.

## 2.5 Commands

Set-up, once per machine:

```
pip install eclipse-sumo==1.28.0 traci==1.28.0 sumolib==1.28.0 libsumo==1.28.0 \
    coincurve==21.0.0 eth-account==0.14.0 web3==8.0.0 numpy matplotlib PyYAML
```

| To do this | Run this | Takes |
|---|---|---|
| Run the suite's tests | `cd cv2x-testbed && python3 -m pytest tests/test_cav_queue.py tests/test_cav_scenarios.py` | a few minutes |
| Run one scenario once | `cd cv2x-testbed && python3 -m cav.run_one c4_preemption main 1 --out /tmp/one.json` | under a minute |
| Check the atlas against the results | `python3 docs/cav-scenarios/make_atlas.py --check` | seconds |
| Regenerate the atlas and figures | `python3 docs/cav-scenarios/make_atlas.py` | seconds |
| Check the blueprint values | `python3 docs/blueprints/make_blueprints.py --check` | seconds |
| Run every guard CI runs on documents | `tools/prepush_check.sh` | about a minute |
| Re-run the latency arms of record | `cd cv2x-testbed && python3 cav/run_cav_stats.py --all-latency` | about five hours, one at a time, nothing else running |
| Re-run the count arms | `cd cv2x-testbed && python3 cav/run_cav_stats.py --all-other --jobs 3` | under an hour |
| Re-run H-6b | `cd cv2x-testbed && python3 cav/h6_retest.py --jobs 3` | minutes |

A re-run of record is governed by the rule in the master plan §3.4: push the opened after-action report naming the
producers first, run from a clean commit, and keep the old values as history.

## 2.6 Chapter 2's sources

| Output | Path | Note |
|---|---|---|
| The plan for the six markers | `docs/PLAN_CH2_SOURCES.md` | a source is cited only after its page or abstract was read |
| Chapter 2 with four markers resolved | `docs/thesis/chapter2-literature-review/README.md` | the text of record (tag `thesis-of-record/text-2026-10-30`); now frozen |
| Two absence claims, reworded | the same file, §2.2 and §2.4.4 | each names its search coverage; your own search is still owed |
| Search coverage | `SOURCES.md` §8 | databases, queries and dates; the 2026-12-04 addendum |
| A paper to read | Meng et al. (2026), "DIDCMF", IEEE Internet of Things Journal, doi:10.1109/JIOT.2026.3746893 | abstract read only; not cited |

## 2.7 Integration records

| Output | Path |
|---|---|
| Integration plan and the state of every line of work | `docs/PLAN_CAV_INTEGRATION.md` |
| Every open pull request with a recommendation | `docs/planning/BRANCH_REVIEW_2026-10-24.md` §4 |
| Decisions CAV-1 to CAV-3 and answer I-CAV | `docs/DECISION_SHEET_2026-10-20.md` §B and §F |
| The suite as a line of work | `docs/MASTER_PLAN_2026-10-24.md` §3.4 and §4 |
| The suite as the base case of X4 and X5 | `docs/PLAN_RESEARCH_EXPANSION.md`, the row dated 2026-12-04 |
| Where BP-503 goes in the thesis | `docs/blueprints/INTEGRATION.md` |
| After-action reports | `docs/AFTER_ACTION_REPORT_46.md`, `_48.md`, `_49.md` (report 47 is the workspace session's) |

## 2.8 Pull requests

| PR | Into | State | What |
|---|---|---|---|
| #16, #17 | default; workspace | merged 2026-10-24 | the two sync pull requests |
| #28 | default | merged 2026-11-30 (your merge) | chapter 2's sources and the thesis freeze notice |
| #31 | default | merged 2026-12-03 | the CAV scenario suite |
| #32 | workspace | merged 2026-12-03 | the same content |
| #25 | default | merged 2026-12-04 | the workspace branch's later reports (38 onward) and its merge of PR #32 |
| #33 | default | merged 2026-12-04 | the integration work, report 48 |
| #34 | workspace | merged 2026-12-06 | the same content |
| hub #1 | hub `main` | **open, green, not merged** | the CAV import as source material |

## 2.9 Parts of the wider repository worth opening

These were not produced by this line of work. They are the context it joins.

| If you want | Open |
|---|---|
| the whole programme on one page | `docs/MASTER_PLAN_2026-10-24.md` |
| every number the thesis may quote | `docs/MEASUREMENT_CONDITIONS.md` |
| every decision you owe | `docs/DECISION_SHEET_2026-10-20.md` |
| the rules every pass follows | `docs/STYLE_AND_RIGOUR_GUIDE.md` |
| the earlier latency result this suite extends | register #27; `cv2x-testbed/sumo/run_v2v_stats.py` |
| which latency figures may be compared | `docs/testing/LATENCY_CHARTER.md` |
| the system as drawings, 24 sheets | `docs/blueprints/sheets/`, starting at `BP-000.svg` |
| one card per verified result | `docs/figures/result_cards.html` |
| the results dashboard | `docs/figures/results_dashboard.html` |
| layer 5: zero-knowledge VIN proofs and the agent-wrapped identity | `5_zkp-agent-identity/`; `docs/zkp/` |
| the research-expansion ideas (X-series) | `docs/PLAN_RESEARCH_EXPANSION.md`; `docs/research-expansion/` |
| Phase 2 ideas and briefs | `docs/phase2/` |
| the thesis text of record and the freeze | `docs/thesis/`; `docs/thesis/THESIS_FREEZE.md` |
| the visual master atlas of 2026-10-24 | https://claude.ai/artifact/99tvf1uGNF8r8ekpWXJffM (private; predates this work) |

## 2.10 What went wrong, for the record

Report 46 §4 gives each in full. In short: a three-day session break, handled by amendment A1; H-6's test did not
match its wording, handled by amendment A2 and the H-6b re-test; one batch stopped at a two-hour limit with nothing
lost; the first push failed CI because a pinned SUMO wheel shadowed a testbed folder, which was my fault for not
running the whole Python suite locally; one run in 30 has no platoon join and is reported, not excluded.
