# Decision Sheet, 2026-10-20: Every Open Decision on One Page

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-10-20 (after-action report 24).
**What this is:** every decision that is the author's and still open, gathered from the five files that hold them,
with what each blocks, the default in force, and the orchestrator's recommendation. **Nothing here is decided by this
sheet.** An answer is recorded in the file named in the "Lives in" column, with the date; the defaults stand until then.
Ordered by what an answer unblocks.

## A. Decisions that block the thesis text
| Id | Question | Lives in | Blocks | Default in force | Recommendation |
|---|---|---|---|---|---|
| N-23 | AI-use statement: in the README and the thesis front matter, and whether reports keep the first person | `docs/MILESTONE_NEXT.md` | the contribution record and any hand-over document (the progress report, report 24); the front matter | none added | **Decide first.** Add a short statement in both places, in the wording the university's policy requires; say what the assistant did (code, measurement runs, reports under direction) and what the author did (direction, decisions, review). Keep the reports' first person, with the statement saying whose voice it is. Nothing else on this sheet can be shown outside the project until this exists |
| D-1, P2-D10 | Adopt Scope v3 and its decisions D-2 to D-15 | `docs/phase2/SCOPE_RECONCILIATION.md` §6; `docs/phase2/DECISIONS.md` | WM-2 D1 (chapters 1, 4, 6, 7); the title; chapter 2 | as recommended there | **Adopt as a block**, with the exceptions below taken one by one. The reconciliation was written by the academic adviser against the register; every placement cites a row |
| D-15 | Write chapter 2 next, with IDTx positioned inside it | same | Phase 2 design beyond documents | yes | **Yes, and the I-24 brief changes what it says:** ERC-3643 and guarded transactions (Luu et al. 2016) are prior work the chapter must cite; the IDTx is then a taxonomy and a measurement of storage locus and staleness, not a new mechanism (`docs/phase2/briefs/I-24_IDTX.md` §3, §6) |
| D-7 | IDTx and F1–F3 in the thesis: definition and taxonomy only, no pre-defence experiment | same | WM-2 §6 freeze | (a) only | **Keep (a).** The brief's finding strengthens it: without E-F1-2 and E-F1-3 the experiment cannot pass its own kill criterion, and those are post-defence work |
| D-12 | The k the thesis defends | same | chapter 5's freshness section; N-9, N-17 | the one-call probe at k = 1, host dependence stated | **Keep, with #52 cited:** on a host with t_local near 0.33 ms the probe reaches P*(0.5) ≥ 100 at k = 25, so the thesis can state the policy and the host condition together. The I-05 brief gives the formula (k_min = ceil(t_chain / (B − t_local))) to put beside it |
| D-14 | Title | same | front matter | add "measured" or use the §2.1 title | **The §2.1 title.** The current one promises a comparison of systems; the work compares substrates on one lifecycle |
| D-2 to D-6, D-8, D-11 | Wording and placement items | same | chapter edits in D1 | as recommended | **Adopt with D-1** |

## B. Decisions that block a run or a build
| Id | Question | Lives in | Blocks | Default in force | Recommendation |
|---|---|---|---|---|---|
| D-10 | Sepolia witness before the defence (N-11) | `SCOPE_RECONCILIATION.md` | the most visible open item | run if the author supplies a funded key and an endpoint | **Supply them if you can within a day; otherwise state the limitation.** One run of an existing harness |
| P2-D9 | Install a permissioned EVM client for F2 | `docs/phase2/DECISIONS.md` | E-F2-1 | no, until after the defence | **No until after the defence** (D-13) |
| P2-D4 | SUMO install (N-4) and Sepolia for Phase 2 | same | I-01, I-03 | no | **No; D-10 covers the one Sepolia run** |
| CAV-1 | Do the CAV scenario results (register #63 to #68) enter the thesis, and where | hub `cvin-sc` PR #1; `docs/cav-scenarios/HUB_IMPORT_NOTE.md` | any thesis use of the suite; the hub's R-1 scope | outside the thesis: source material only | **Take them as one results section and one discussion paragraph**, with the two failed hypotheses beside the passed ones. It needs an R-1 scope amendment in the hub |
| CAV-2 | Repeat the headroom runs on a dedicated host | after-action report 46 §4 | whether SSI's platoon headroom is quoted as above or below 10 (7.3 in one session, 10.2 in the session of record) | quoted as "at the threshold" | **Yes if a dedicated machine is available**; until then no headroom figure is compared across sessions |
| CAV-3 | Give the CAV engine a trace export so the simulation visuals (PR #23) can draw the six scenarios | `docs/PLAN_CAV_INTEGRATION.md` §3 | figures of the scenarios | no export | **Only together with B-2.** The engine is inside the scope of the suite's results of record, so the change marks 15 result files "code changed since" and needs their re-run (about five hours of serial runs) |
| CAV-4 | Which re-check interval the platoon uses (added 2026-12-11) | `docs/cav-scenarios/RECHECK_SWEEP.md`, register #69, after-action report 50 | the re-check policy of step E-7: k = 10 bounds exposure at 0.80 s and keeps 0.876 [0.828, 0.914] of SSI platoon headroom; k = 30 keeps 0.904 and leaves up to 2.43 s. No swept k met both pre-registered thresholds (K-3 FAIL) | no re-check (the platoon's main arm; corrected 2026-12-20: this cell first said k = 10 was the main arm, which is true of no C1 arm) | **k = 10**, on the safety side; the C6 cost at k = 10 is quoted as a range of two sessions (0.789 here, 0.936 in #67) until CAV-2 is run |
| CAV-5 | A run of the CAV suite depends on Python's string-hash seed as well as on its seed (found 2026-12-22) | after-action report 54 §4; `cv2x-testbed/cav/trace_export.py` | whether "seed n" names one reproducible run. No verdict or register row is affected: each arm is still 30 independent samples | left as it is; the limit is stated in report 54 and in the traces' README | **Fix it at the next re-run of the suite, not before**: sort the ids in `Engine._read_states` (one line) in the same pass as CAV-2's dedicated-host run, so the 450 runs are re-run once. Until then run anything that must repeat with `PYTHONHASHSEED=0` |


## C. Decisions on the Phase 1 defaults taken in passes 21 and 22
These stand unless overturned; each is reversible, and the cost of reversal is stated.
| Id | Default taken | Lives in | If reversed |
|---|---|---|---|
| C1-d1 | Without a provider the resolver returns the default document, stated as not read from a chain | report 21 | every current caller and #4, #24 move; a chain-backed suite run (N-24) first |
| C1-d2 | `notFound` for a chain with no configured registry | report 21 | one error code; trivial |
| C1-d3 | Verification method type unchanged | report 21 | the suite inputs change; re-run #24 |
| C1-d4 | Chain-backed suite run deferred (N-24) | report 21 | a session of work |
| C2-d1 | Owner-or-delegate (the plan's fix), not the OWNER-role-only check | report 22 | D54 reopens for every other role |
| C2-d2 | Delegations stored in the MOBI registry (`MOBIVIDRegistry`), overriding the base's delegate functions; the base stays event-only | report 22 | the vehicle-profile column changes, as the first design showed |
| C2-d3 | `veriKey` as the consent delegation type | report 22 | tests, demos and the Python client change the type string; gas unchanged |
| C2-d4 | A role is still required to attest | report 22 | authority model changes; threat model G4 rewritten |
| C2-d5 | Moved MOBI cells re-run and stated as they fell | report 22 | none |
**Recommendation:** accept all nine as taken. C2-d1 and C2-d2 are the two with substance; both follow the plan's words
and the canonical registry.

## D. Phase 2 programme decisions
| Id | Question | Lives in | Blocks | Default in force | Recommendation |
|---|---|---|---|---|---|
| P2-D1 | Which programme and which ideas | `docs/phase2/DECISIONS.md` | gate G1; everything after P2.1 | none chosen | **PG-focus (the author's three focuses) with I-05 added**, because the I-05 brief gives F3's freshness work a formal frame and two pre-stated predictions, and I-24's value now depends on its experiments rather than its definition. Defer the rest |
| P2-D2, D-13 | Time box: documents only until the defence | both files | build waves | documents only | **Yes** |
| P2-D7, D-9 | The three modes of F3 | both files | chapter 6's F3 section | the adviser's six cells for the thesis; the single axis for Phase 2 | **Adopt both as stated**: the six-cell frame in the thesis (all six measured), the single axis as Phase 2's analytic frame |
| P2-D8, D-6 | The name and definition of the IDTx | both files | any writing that names it | IDTx; the review's §3.3 definition | **Keep the name; keep the definition; add the brief's finding that it is not new as a mechanism** |
| P2-D3, P2-D5, P2-D6 | Session-1 scores as the starting register; C8 framing; where Phase 2 code lives (plug-in layer) | `DECISIONS.md` | little | as stated | **Accept the defaults** |
| I-24 finding | Keep the IDTx paper, or keep IDTx as a taxonomy in chapter 6 | `docs/phase2/briefs/I-24_IDTX.md` §6 | the F1 plan's kill criterion | the brief proposes tying the criterion to E-F1-2 and E-F1-3 before the plan is locked | **Tie the criterion to E-F1-2 and E-F1-3**, and decide the paper after they run, post-defence |

## E. How to answer
Reply with the ids and a word each ("D-1 yes", "D-14 §2.1 title", "N-23 add, first person stays"). The next pass
records each answer in its file with the date, and the defaults it overturns are listed in the report with their cost.

## F. Answers recorded
| Id | Answer | Date | Recorded in | Default overturned? |
|---|---|---|---|---|
| D2 | D2-a: RSU-to-RSU messaging is out of scope, and the thesis says so | 2026-10-24 | SC-24; chapter 6 §6.6.3; crux C3 gap; `docs/PLAN_WM-2.md` D2; N-16 closed; report 38 | no (the recommendation) |
| B-1 | the recommended integration (read from "integrate with the other code sessions"): exploration merged (report 38), blueprints merged at Rev C (report 40) | 2026-10-24 / 10-31 | `docs/planning/BRANCH_REVIEW_2026-10-24.md` | no |
| B-2 | keep the simulation visuals apart until WM-2 D1 decides chapter 5's figures ("go with your recommendations") | 2026-11-22 | branch review; report 44 | no (the recommendation) |
| B-3 | review the TSR series after WM-2 closes. Most of it has since reached the trunk through PR #19 (the author's merge) and report 43; two commits remained (CI and pre-push wiring for the completeness and charter guards); the author merged them into the default branch as PR #26, and they reached the trunk on 2026-11-29 (`842cb56`, report 45), so the series is fully on the trunk | 2026-11-22 | branch review; reports 44, 45 | the wait for WM-2's close is overtaken by the author's merge |
| B-4 | X1 documents only: `docs/PLAN_RESEARCH_EXPANSION.md` and `docs/research-expansion/` taken onto the trunk; the X1 contracts, tests, scenario and result stay on their branch until D-13 | 2026-11-22 | branch review; report 44 | no |
| I-CAV | the recommended integration (read from "integrate with other work and continue - look around plan and go"): PR #25 merged; the suite given a blueprint sheet (BP-503) and tied to X4 and X5 in the research-expansion plan; every open pull request reviewed with a recommendation; no standing decision overturned | 2026-12-04 | `docs/PLAN_CAV_INTEGRATION.md`; branch review §4; report 48 | no |
| B-2, B-4 (overturned) | "approve prs": every open pull request merged into the default branch, including #23 (simulation visuals) and #30 (the X1 code and the research expansion's builds), which B-2 and B-4 had kept apart | 2026-12-12 | report 53; `docs/planning/BRANCH_REVIEW_2026-10-24.md` | **yes**: B-2 and B-4 of 2026-11-22. Cost: the visual branch's harness change left #27's and the CAV results under stamp exceptions (not re-run; the other session's no-change gates); the X1 and expansion builds are on the trunk before D-13's date |
| CAV-4 | k = 10 for the platoon ("1,2,3": the first three of the four decisions listed on 2026-12-12, each as recommended) | 2026-12-20 | `docs/cav-scenarios/RECHECK_SWEEP.md`; register #69; report 54. A trace of the platoon at k = 10 is in `cv2x-testbed/cav/traces/` | **yes**: the default was no re-check. Cost: 0.876 [0.828, 0.914] of SSI platoon headroom kept, for an exposure of at most 0.80 s (#69). The suite has no C1 arm of record at k = 10; the figure is the sweep's |
| CAV-1 | the CAV results enter the thesis as one results section and one discussion paragraph, the failed hypotheses beside the passed ones | 2026-12-20 | hub `cvin-sc`: `STATUS.md`, `BUILD_PLAN.md` WO-CAV (R-1 amended by that section and that paragraph only); hub PR #1; report 54 | **yes**: the default was source material only. The section is not yet written; it is hub work order WO-CAV and starts with a fresh import that includes #69 |
| D-1 | Scope v3 and decisions D-2 to D-15 adopted as a block | 2026-12-20 | report 54; the chapter edits (WM-2 D1) are hub work under the thesis freeze and are not started by this record | no (the recommendation) |
