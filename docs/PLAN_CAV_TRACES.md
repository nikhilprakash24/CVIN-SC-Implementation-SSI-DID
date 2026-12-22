# PLAN — Scenario Traces from the CAV Suite, and the Hand-off to the Visual Session

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-20, before any step below.
**Brief (the author, 2026-12-20):** "1,2,3 then a scenario focused work and hand off to the visualization and
simulation code session".
**Reading of the brief.** "1, 2, 3" answers the first three of the four decisions listed on 2026-12-12, each as
recommended: CAV-4 (k = 10 for the platoon), CAV-1 (the CAV results enter the thesis) and D-1 (Scope v3 and D-2 to
D-15 adopted as a block). The fourth, N-23, is not answered and stays open. The scenario work is the trace export
that decision CAV-3 asked about, done so that it costs no re-run. The hand-off is a document for the session that
owns `docs/visual/` and `cv2x-testbed/sumo/viz/`.
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`; `docs/thesis/THESIS_FREEZE.md`.

## 1. What was found (2026-12-20)

- Every pull request open on 2026-12-12 is merged (report 53). The default branch is `9d34e59`; the workspace
  branch is five commits ahead of it (`378e838`, report 53) and holds everything. This branch starts from there.
- The simulation visuals (PR #23) are on both branches. Their trace format is `cvin-v2v-trace/1`
  (`docs/visual/TRACE_SCHEMA.md`); their readers are `cv2x-testbed/sumo/render_trace.py`,
  `cv2x-testbed/sumo/viz/thesis_figures.py`, `cv2x-testbed/sumo/viz/sumo_views.py` and `docs/visual/replay/replay.html`.
- PR #23 changed the harness that the CAV engine imports. The suite's 16 result files are therefore listed as
  known stale in `docs/testing/check_stamps.py` (the author's decision; the other session's no-change gate). They
  were not re-run.
- The CAV engine writes no trace. CAV-3 priced a trace export at a re-run of all 15 arms, because an edit to
  `cav/engine.py` changes the code scope of every result of the suite.

## 2. Design: a trace without an edit to the engine

A new file, `cv2x-testbed/cav/trace_export.py`, holds a subclass of the engine that calls the unchanged methods and
records what passes through them. `cav/engine.py`, the scenarios, the queue replay and the identity layers are not
edited, so no producer's code scope changes and no result of record becomes stale.

- **Format.** `cvin-v2v-trace/1`, with additive fields only. The suite verifies every message under both stacks,
  and the format has one verdict per delivery, so a run writes **two files, one per stack**. Each is a valid trace
  for the existing readers.
- **Additive fields.** Header: `scenario`, `arm`, `stack`, `classes` (name, kind, budget), `stations`. `tx`: `cls`
  (`vehicle` or `role`). `rx`: `why` (the layer's reason), `slow` (a first contact or a revocation re-check). New
  event `scenario` for the engine's own log (join, brake, grant, revoke and so on). Attacks use the existing
  `attack` event. No key material, signatures or credentials are written.
- **Traces are illustrations, not results of record.** They carry timings of one run on a shared host. No number
  is quoted from them and no register row is added. Counts in them are checked against an untraced run (gate G-1).

## 3. Steps and gates

| Step | Work | Gate |
|---|---|---|
| T-0 | Record the three answers in the decision sheet §F and in the pack's decision document | text only |
| T-1 | `cav/trace_export.py` and its tests | **G-1, no-change gate:** for one seed of every scenario, a traced run and an untraced run give identical counts (deliveries, accepted and rejected per class and stack, attack outcomes, exposure counts, traffic summary). **G-2:** `cav/engine.py` and the scenario files are byte-identical to the workspace head; the stamp guard reports no new stale file |
| T-2 | Traces for the main arm of each scenario, seed 1, both stacks, gzipped, under `cv2x-testbed/cav/traces/` with a README | each file parses; the header carries commit and clean flags |
| T-3 | Run the existing readers on a CAV trace and record, per reader, what works and what does not | recorded as found; no reader is edited here |
| T-4 | Scenario cards: one generated page per scenario with actors, message classes, a timeline of events and counts, from the traces | generator with `--check`, in the guard and CI |
| T-5 | `docs/cav-scenarios/HANDOFF_VISUAL.md`: what exists, the field mapping, the reader results, what is the visual session's to build, the rules that bind it; a message to that session pointing at it | the document names every file it relies on |
| T-6 | Hub: PR #1 under the CAV-1 ruling | merged only if green and clean, with the R-1 amendment the hub's rules need; otherwise reported |
| T-7 | Index, master plan, pack steps, report 54 closed; pull request to the default branch, then the workspace branch | guard and tests pass; CI green; heads unchanged at merge |

## 4. Not in this pass

- No edit to any reader or to `docs/visual/`: those are the visual session's.
- No figure of a scenario: the hand-off asks for them.
- No thesis text. S-2 (the CAV results section) and the D-1 chapter edits are hub work and stay with a hub session.
- No re-run of the suite. The known-stale listing of its results is unchanged by this pass.
