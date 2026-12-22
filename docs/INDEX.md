# Documentation Index — which document is canonical for what

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Date:** 2026-09-24 (the day the analysis lineage was merged onto the trunk)

Two lineages of documentation now live in one repository: the analysis
lineage (recovered from the git bundle, tip `7118b83`) and the
verification/audit lineage written on the trunk. They overlap in purpose.
This index says which file is **canonical** for each question so nothing is
cited twice with different numbers. Files marked *historical* are kept for
provenance and must not be cited in chapters.

## Canonical, by question

| Question | Canonical file | Notes |
|---|---|---|
| What is the argument of the thesis, and how should it be written? | `COMPOSITION.md` | master through-line + writing discipline; unchanged by the merge |
| What is measured, under what conditions, and is each number verified? | `docs/MEASUREMENT_CONDITIONS.md` | condition tags M0/M1/M2 and the claim register (#1–#48; #44–#48 infrastructure messaging; #29–#31 and §5 are the metrics harness, tag M1-H); **the only place a chapter should look up a number's status** |
| What are the results of record? | `4_comparison-framework/results/` (nine-standard gas, scaling, MOBI backends, V2V latency), `1_blockchain-identity/results/metrics/latest/` (operation-catalogue / lifecycle / scale / read-path harness, run-stamped `meta.json`), `cv2x-testbed/results/` (PKI vs ERC-1056), `docs/figures/results_snapshot.json` (trunk verification snapshot), `docs/conformance/` (external W3C DID test suite) | files, not prose |
| Where do the measured results appear as thesis text? | `docs/thesis/chapter5-results/` | the measured anchor for chapter 5 |
| What exists in the repository and does it run? | `docs/MASTER_PLAN_2026-10-24.md` §1 and §4, with `sandbox/grand/report/GRAND_REPORT.md` for the test totals | since 2026-10-31 (report 42); `docs/PROJECT_SUMMARY.md` is the dated snapshot of 2026-09-24 and moves to Historical |
| What did the work drift from, and what does an examiner ask? | `docs/AUDIT_01_ORIGINAL_GOALS.md` | goal register, findings F1–F10 with closure notes; `docs/RESEARCH_AUDIT.md` remains the **validity-threat** audit (§4 items) and is complementary, not superseded |
| What changed in scope, and why? | `docs/SCOPE_CHANGES.md` | SC-01 onward; append-only |
| What is the V2V timing budget and where does each design sit? | `docs/LATENCY_BUDGET.md` | derived from SAE J2945/1; P*(f) from measured data |
| How do the standards compare qualitatively? | `docs/DID_METHOD_RUBRIC.md` | W3C DID Method Rubric v2.0 mapping |
| What is the adversary model? | `docs/THREAT_MODEL.md` | Dolev–Yao adversary, A1–A4, goals G1–G8 |
| What are the scaling experiments and their pre-registration? | `docs/SCALING_EXPERIMENTS.md` | design; results in `4_comparison-framework/results/scaling_*` |
| Where did each idea, decision and source come from? | `PROVENANCE.md`, `SOURCES.md`, `docs/DEVELOPMENT_HISTORY.md`, `docs/artifacts/` (provenance dossiers, `docs/ARTIFACTS_MANIFEST.md`) | attribution: hypotheses, thrusts and design decisions are the author's |
| What is pending for the author, and what is deferred? | `docs/MILESTONE_NEXT.md` (deferred items N-1…N-22, split into author decisions and executable work) + the handback | `docs/AFTER_ACTION_REPORT.md` and `META_COMMENTARY.md` held the pre-merge version of these lists (historical) |
| What was this research originally asked to be, and how is it to be done? | `docs/ORIGINAL_PROMPT_AND_DIRECTION.md` | verbatim original direction (A), the author's working directives (B), and where each stands (C) |
| How do I resume, and what is pending for whom? | `docs/HANDBACK_2026-10-14.md` | the resume procedure (since 2026-10-24 the overall entry point is the master plan above) (WM-2 after A1, A2, A4; Phase 2 opened; a section for a session on a different assistant model); supersedes `HANDBACK_2026-10-10.md` and its predecessors (history) |
| What is Phase 2, and where does the next Phase 2 session start? | `docs/phase2/README.md`, then `docs/phase2/sessions/SESSION_LOG.md` | charter, session protocol, idea register (generated, anchor-checked) |
| What can each identity option actually do, from code? | `docs/FEATURE_ASYMMETRY_MATRIX.md` | generated from the compiled ABIs by `4_comparison-framework/feature-matrix/make_feature_matrix.py`; interpretation in Review 02 §4 |
| What is the state of all the work as one picture (three contract generations, the ERC-1056 fork, coverage by layer)? | `docs/REVIEW_02_STATE_AND_PARALLEL_WORK.md` | the clean review of 2026-10-03 |
| How do the grand sandbox, per-option sandboxes and the L1–L4 suites get built? | `docs/PLAN_SANDBOX_AND_SUITES.md` | steps S0–S10 with acceptance checks |
| What is the relation between this branch and the parallel review-2 trunk (`clone-cvin-id-scs`, now the default branch), and what did each do? | `docs/REVIEW_03_PARALLEL_LINEAGES.md` | the clean review of the two lineages (agreements, same quantities measured twice, 21 contradictions); appendices `docs/reconciliation/RECON_{DOCS,CODE,TSR}.md` |
| How are the two lineages merged, and which decisions does that need? | `docs/PLAN_MERGE_LINEAGES.md` | decisions M-A…M-L with defaults; steps S0–S10 with gates; what is re-executed |
| Thinking out loud, October 2026 | `docs/META_COMMENTARY_2026-10.md` | the asymmetry as the thesis; brainstorm; what to do first |
| How is a substrate measured operation by operation (CRUD and beyond), and what did it show? | `docs/CVIN-DATA-COLLECTION-FRAMEWORK.md` (method: 18-op catalogue, scenarios, falsifiers) + `HANDOFF-DATA-COLLECTION-FRAMEWORK.md` (results and hypothesis verdicts) | harness in `1_blockchain-identity/benchmarks/`; numbers via register #29–#31 only |
| What did the code-level review find, and what was fixed? | `docs/REVIEW_02_CODEBASE.md` (findings K/H/S/T/Q), `docs/PLAN_REVIEW_02.md`, `docs/review02/PASS*_*.md` (per-stream changes), `docs/review02/AAR_REVIEW2_03.md` | review 2, 2026-10-03; complements `AUDIT_01` (claims) and `RESEARCH_AUDIT` (validity) |
| How are the tests and results organised as one suite (subject × identity function × property × evidence), and what is the plan to get there? | `docs/planning/TESTING_SUITE_RESULTS_PLAN.md` (TSR Plan v1.0) + `docs/planning/TESTING_SUITE_SECOND_PASS_SHEET.md` (author's second pass) | as-found survey in `docs/planning/testing_suite/INVENTORY_AS_FOUND_2026-10-04.md`; `docs/testing/` is created by the plan's Phase 1 |
| What does the TSR plan map onto in the sandbox already built here, and what is adopted from it? | `docs/reconciliation/RECON_TSR.md` (40-row mapping, 13 naming conflicts, what to adopt) | reconciliation of 2026-10-06; the merge plan's step S10 |
| Where is any test, and how do the TSR plan and the grand sandbox fit together? | `docs/testing/README.md` | the entry point for the organised suite after the merge: three clicks to any test, the TSR→sandbox mapping, what the plan still asks for |
| What is the current plan? | `docs/PLAN_WM-2.md` | the plan for work milestone WM-2 (results pipeline of record, determinism, carried review-2 fixes, thesis readiness); `docs/PLAN_2026-10-09.md` is WM-1's executed plan with its status table (§5) |
| What rules bind every session (rigour and style)? | `docs/STYLE_AND_RIGOUR_GUIDE.md` | consolidated 2026-10-09, amended 2026-10-10 at WM-1's close (guards probed, amendments, counts vs times, review on close) |
| How is the work organised as an agentic team, and what did that structure learn? | `docs/TEAM_STRUCTURE.md` | roles, ownership, acceptance gates, the review protocol (§4a), lessons of 2026-10-03 to 2026-10-10 |
| What are all the results, the work and the implementation, in one presentable document? | `docs/presentation/REPORT_DRAFT_1.md` (+ `EXPANSION_PLAN_DRAFT2.md`) | generated by `make_presentation.py` from committed data; published page |
| How is the work cut into milestones, and what did each one do? | `docs/milestones/README.md`, `docs/milestones/WM-1_REPORT.md` | work milestones (WM-n, commit ranges, audited) inside overall milestones (version tags) |
| What defects were found, and what is their status? | `docs/DEFECT_LOG.md` | D1–D36; §C open items with the decision each needs; §F the WM-1 review's findings |
| What was designed and pre-registered for infrastructure messaging, and what was built? | `docs/design/INFRASTRUCTURE_MESSAGING.md` (§7 as built), `docs/design/INFRASTRUCTURE_PREREG.md` (amendments A1–A4) | register #44–#48 |
| What is the testbed as an engineering technical data package (specification, verification matrix, blueprints, failure-mode worksheet, interface control, test plan, baseline, risk register), in the register of a programme office rather than a thesis? | `docs/tdp/README.md` (TDP-000) and the documents it indexes; generated ones are CI-checked | after-action report 20; a second reading of the same evidence, adding no number; `docs/tdp/TDP-RUNBOOK.md` carries the phases a later session runs one at a time |
| How is the simulation shown (figures, replay, SUMO frames), and what may a picture claim? | `docs/visual/VISUAL_PLAN.md` (plan, shot list, style, illustration prompts) + `docs/visual/VISUAL_PHASES_PROMPTS.md` (phases to run) + `docs/visual/TRACE_SCHEMA.md` + `docs/visual/qa/QA_REPORT.md` (every figure re-rendered and its quoted numbers recounted) | extends `docs/PLAN_SUMO_VISUALISATION.md` (the approved trace schema and renderers) with real SUMO, the replay viewer and the thesis shot list; every figure is regenerated from a trace in `docs/visual/traces/` by `cv2x-testbed/sumo/viz/render_trace.py` |
| Where is everything, and what happens next? (one entry point) | `docs/MASTER_PLAN_2026-10-24.md` | phases, milestones, integration, plan forward, Phase B open questions, blockers, reading order, artifact catalogue; visual version `docs/figures/master_atlas.html` (added 2026-10-24, report 37) |
| What does the author need to decide? | `docs/DECISION_SHEET_2026-10-20.md` | every open decision with a recommendation; new since: D2 (`docs/design/RSU_TO_RSU_NOTE.md`) |
| What has the author's work produced since July, for a reader outside the project? | `docs/PROGRESS_REPORT_2026-07_TO_2026-10.md` (draft 2) + `docs/PROGRESS_APPENDIX_2026-07_TO_2026-10.md` | reader and AI-use statement still to be set by the author (N-23) |
| How were the two lineages of October joined into one trunk? | `docs/LINEAGE_RELATION_2026-10-22.md` | Plan 5; the C2 design question; the renumbering |
| Which figures in the chapters and the TDP lack a verified row? | `docs/thesis/CHAPTER_AUDIT_2026-10.md`, `docs/tdp/REVIEW_2026-10.md` | read-only audits of 2026-10-24; the chapter fixes are WM-2 D1 |
| Which latency and gas figures may be compared? | `docs/testing/LATENCY_CHARTER.md`, `docs/testing/GAS_CHARTER.md` | generated, CI-checked |
| What can run with no answer from the author? | `docs/planning/UNBLOCKED_WORK_2026-10-23.md` | U1 to U12, each marked done or open |
| What does the system look like as engineering drawings, with every value from a result of record? | `docs/blueprints/README.md`, `docs/blueprints/sheets/` (24 sheets) | generated by `docs/blueprints/make_blueprints.py` from `data.py`, checked against `data.lock.json` in CI (merged 2026-10-31, report 40) |
| What does the identity path cost inside real connected-vehicle applications (platoon, hard-braking warning, signalised intersection, signal preemption, merge, congested grid)? | `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` (generated), `docs/PLAN_CAV_SCENARIOS.md`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/REQUIREMENTS.md` | register #63–#68; real SUMO 1.28.0; 10 pre-registered hypotheses, 8 pass, H-2 and H-6 fail as reported; H-6b (re-test as worded) passes; after-action report 46 |
| How often should revocation be re-checked, and what does each interval cost and expose? | `docs/cav-scenarios/RECHECK_SWEEP.md` (generated), `docs/cav-scenarios/PREREGISTRATION.md` amendment A4 | register #69; 200 runs, 20 seeds; K-1 and K-2 pass, K-3 and K-4 fail as reported; after-action report 50 |
| How can the six CAV scenarios be drawn and replayed? | `docs/cav-scenarios/SCENARIO_CARDS.md` (generated), `docs/cav-scenarios/HANDOFF_VISUAL.md`, `cv2x-testbed/cav/traces/README.md`, `docs/PLAN_CAV_TRACES.md` | plan of 2026-12-20; traces in `cvin-v2v-trace/1`, no edit to the engine; after-action report 54 |
| How does the CAV scenario suite relate to the other branches and open pull requests? | `docs/PLAN_CAV_INTEGRATION.md`, `docs/planning/BRANCH_REVIEW_2026-10-24.md` §4 | 2026-12-04; decisions CAV-1 to CAV-3 on the decision sheet; report 48 |
| Where is the presentation of the CAV-suite line of work: summary, full catalogue, further steps, decisions wanted, corpus integration, hand-off to the other thrusts? | `docs/handoff/pack_2026-12-06/README.md` | 2026-12-06 (report 49); a map, no new result; its published pages are private until N-23 is answered |
| What research expansion was proposed, what was built, and what did it show? | `docs/PLAN_RESEARCH_EXPANSION.md` (phases, work packages, progress log §8), `docs/research-expansion/` (`IDEAS.md`, `WHY.md`, `SOURCES.md`, `PROMPT_PACK.md`, `results/` per work package) | documents on the trunk since author decision B-4 (2026-11-22); the build (X1 and Phases 0–2) is on `claude/cvin-research-improvements-559o01`, PR #30, awaiting the author (D-13). Its numbers are drafted register rows #70–#82, not results of record |
| What comes after the research expansion (second pass)? | `docs/PLAN_SECOND_PASS.md` (stages 0–6, decisions, prompts), with the session document `docs/thesis-code-side/sessions/2026-10-15_research-improvements_research-expansion.md` | a plan; nothing in it is executed. Stage 0 waits on the author's decisions (D-13, AD-1..AD-7) |
| Candidate side papers | `SIDE_PAPERS.md` | — |
| Thesis outline and chapter drafts | `docs/thesis/SCAFFOLD.md`, `docs/thesis/chapter*/` | ch. 2 is a stub pending the citation set |

## Historical (keep, do not cite)

- `docs/PROJECT_SUMMARY.md` — the restoration-day snapshot of 2026-09-24 (29 commits, 47 tests); superseded by the master plan and the grand report (report 42).

- `docs/artifacts/*.html` — July 2026 provenance dossiers; their key numbers are superseded (see `docs/ARTIFACTS_MANIFEST.md`).
- `HANDOFF-DATA-COLLECTION-FRAMEWORK.md` — the 2026-10-04 harness handoff; its tables are the pre-merge run (current: register #29–#36).
- `docs/HANDBACK_2026-10-10.md`, `docs/HANDBACK_2026-10-09.md` and earlier handbacks — superseded by `docs/HANDBACK_2026-10-14.md`.

- `MASTER_UPDATE.md` — the single-source status as of the bundle (v0.9.0-dev,
  before push was possible). Its numbers predate the merge and the trunk
  verification; superseded by `PROJECT_SUMMARY.md` + `MEASUREMENT_CONDITIONS.md`.
- `INVENTORY.md`, `CAPABILITIES.md`, `QUICKSTART.md` — descriptive; carry a
  banner pointing to the results of record.
- `SESSION_3_SUMMARY.md`, `SESSION_THESIS_INTEGRATION.md`,
  `docs/RESEARCH_THRUSTS_REPORT.md` — session-time snapshots. The four
  `AUTONOMOUS_*.md` logs were consolidated into `docs/DEVELOPMENT_HISTORY.md`
  and removed in the analysis lineage.
- `CV2X_REALISTIC_ROADMAP.md`, `cv2x-testbed/V2_*.md`, `SECOND_PASS_PLAN.md`
  — planning documents; their success criteria are tracked in
  `AUDIT_01_ORIGINAL_GOALS.md` §1.4–1.5 and `SCOPE_CHANGES.md`.

## Rule

A number appears in a chapter only if it has a row in the claim register
with status **V** and a source path. Everything else is labelled as an
estimate, a target, or prior-lineage work pending re-execution.
