# 4. Decisions, Needs and Input Wanted

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-06. Part of the pack in this folder.
This document decides nothing. The decision sheet (`docs/DECISION_SHEET_2026-10-20.md`) stays the place where an
answer is recorded. Reply with ids and a word each, for example "CAV-1 yes, CAV-2 later, PR #29 close".

## 4.1 Decisions only you can make

Ordered by what an answer unblocks.

| Id | Question | Default in force | Recommendation | What it unblocks |
|---|---|---|---|---|
| **CAV-1** | **Answered 2026-12-20: yes, as recommended.**  Do the CAV results (register #63 to #68) enter the thesis, and where? | outside the thesis: source material only | **Yes: one results section and one discussion paragraph**, with the two failed hypotheses beside the passed ones. It needs a scope amendment to the hub's R-1 | the hub's pull request #1; any thesis use of the suite |
| **D-1** | **Answered 2026-12-20: adopted as a block.**  Adopt Scope v3 and decisions D-2 to D-15 as a block | as recommended in the scope reconciliation | **Adopt as a block** | the chapter edits (WM-2 D1), now a hub matter |
| **N-23** | The AI-use statement in the README and the thesis front matter | none added | **Decide first**, in the wording the university's policy requires | showing any page or report outside the project, this pack included |
| **CAV-2** | Repeat the headroom runs on a dedicated host | SSI's platoon headroom is quoted as "at the threshold" | **Yes if a machine is available** | whether the platoon passes H-2 clear of the threshold |
| **CAV-3** | **Closed 2026-12-22: the export was built without an edit to the engine, at no re-run (report 54).**  A trace export in the CAV engine so the visuals can draw the scenarios | no export | **Only together with B-2**: it costs a re-run of all 15 arms | figures of the six scenarios |
| **CAV-4** (added 2026-12-11) | **Answered 2026-12-20: k = 10.**  Which re-check interval does the platoon use: k = 10 (exposure at most 0.80 s, 0.876 of headroom kept) or k = 30 (0.904 kept, up to 2.43 s of exposure)? | no re-check, as in the platoon's main arm (corrected 2026-12-20) | **k = 10**: a second of exposure to a revoked member is the safety-side quantity, and its headroom interval [0.828, 0.914] includes 0.90 | the policy line step E-7 was to produce (register #69) |
| **CAV-5** (added 2026-12-22) | Fix the suite's dependence on Python's string-hash seed (a run is not fixed by its seed alone; report 54 §4) | left as it is, with the limit stated | **At the next re-run, together with CAV-2**, so the 450 runs are re-run once | whether a seed names one reproducible run; no verdict changes |
| Hub PR #1 | Merge, as source material, before or without CAV-1 | open | **Merge as source material now**; it claims nothing and changes no thesis text | the suite's files in the hub |

## 4.2 Open pull requests

From `docs/planning/BRANCH_REVIEW_2026-10-24.md` §4, read against the default branch on 2026-12-04.

| PR | What it is | Recommendation | Why |
|---|---|---|---|
| #29 | the blueprint set before Rev C | **close** | its content is on the default branch in a later revision, now 24 sheets |
| #23 | the simulation visuals | **keep apart** (decision B-2 stands) | it edits the producers of register #27; merging means re-running #27 in the same pass |
| #30 | research expansion X1 | **leave open** until D-13 | its code waits for the defence; it also conflicts with the default branch |
| #24 | smart contracts phase 3 | **yours** | it changes `mintVehicle` and re-measures gas; accepting a contract change is the author's |
| #13 | IDTx phase 1 | **your decision** | D-7 keeps IDTx to definition and taxonomy before the defence; the branch was not reviewed against that |
| #22 | four website-planning documents | **merge or close, your choice** | documents only; no result touched |

## 4.3 What the work needs from you

| Need | Why | Size |
|---|---|---|
| The two absence-claim searches in IEEE Xplore, ACM DL and Google Scholar | chapter 2 says no multi-standard Ethereum identity gas benchmark exists, and that no work puts SSI and IEEE 1609.2 verification in one simulated path. My searches were a search engine's index of two sites, not the databases' own search | an afternoon |
| Read the DIDCMF paper in full (doi:10.1109/JIOT.2026.3746893) | its abstract describes DID and credential management for vehicles on a permissioned chain. It is the closest new neighbour found. Only the abstract was read, so it is not cited | an hour |
| A dedicated machine, if CAV-2 is yes | a shared cloud host gave 7.3 and 10.2 for the same quantity in two sessions | access for about six hours |
| Your reading of the two failures | H-2 and H-6 are reported as failures. If you would word either differently in the thesis, say so before the hub session writes the section | 15 minutes with the atlas |

## 4.4 Where your input would help, with no decision attached

1. **Are the two design thresholds the ones you would defend?** H-1's tenth of the budget and H-2's factor of ten
   are this work's own. No standard states them. A committee member may ask where they come from. The
   pre-registration says they are "the thresholds a designer would ask for". If you know a source or a convention in
   automotive practice, it belongs in `REQUIREMENTS.md`.
2. **Is the PKI baseline fair?** It has a pool of 20 certificates, changes every 100 messages, has no permission
   model, and checks its revocation list at first contact only. These are properties of the testbed's baseline, not
   of a deployed credential system. If the comparison should be against something closer to a deployed system, that
   is step E-6 in document 3.
3. **Which finding leads?** I would lead with the 10 ms status check (document 1, point 4), because it is a design
   constraint a reader can act on. You may prefer the traffic effect (point 5), which is the most visible.
4. **Should the suite be a paper?** Six applications, pre-registered thresholds, failures reported, and real traffic
   is the shape of a workshop or short conference paper on its own. `SIDE_PAPERS.md` lists the candidates today; the
   suite is not on it.
5. **The budgets.** Each was read at source. Two working figures have no source (a signal request once a second; a
   six-second hold on a granted green). If you know the practice, tell me and they get a citation.

## 4.5 Decisions already taken that this work relies on

| Id | Answer | Date |
|---|---|---|
| B-1 | the recommended integration with the other code sessions | 2026-10-24 |
| B-2 | the simulation visuals stay apart until chapter 5's figures are decided | 2026-11-22 |
| B-4 | research expansion X1: documents only until the defence | 2026-11-22 |
| D2 | RSU-to-RSU messaging is out of scope | 2026-10-24 |
| D-R9, M-10 | the thesis text is frozen in this repository from 2026-10-30 | 2026-10-30 |
| I-CAV | the recommended integration of the CAV suite, with no standing decision overturned | 2026-12-04 |
