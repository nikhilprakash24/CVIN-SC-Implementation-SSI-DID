# 3. Further Steps

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-06. Part of the pack in this folder.
Steps are ordered by what they unblock. "Waits on" names a decision id from document 4 or from
`docs/DECISION_SHEET_2026-10-20.md`. A step with no wait can start in the next session.

## 3.1 Steps that follow directly from this work

| # | Step | Produces | Waits on | Size |
|---|---|---|---|---|
| S-1 | Merge the hub's pull request #1, with a scope amendment to the hub's R-1 if the results enter the thesis | the suite inside the hub as source material or as evidence | **done 2026-12-22**: CAV-1 answered yes on 2026-12-20; the hub's PR #1 merged with the ruling recorded and R-1 amended by work order WO-CAV | — |
| S-2 | Write the CAV results section and the discussion paragraph in the hub, from the atlas and register #63 to #68 | thesis text | nothing: it is the hub's WO-CAV, which starts with a fresh import that includes #69 | one hub session |
| S-3 | Repeat the ten latency arms on a dedicated machine | a headroom figure that can be compared across sessions; the platoon's H-2 reading settled | **CAV-2** and a machine | about five hours of serial runs, plus a report |
| S-4 | Give the engine a trace export and draw the six scenarios with the simulation-visuals replay | figures and replays of C1 to C6 | **the trace export is done (2026-12-22, report 54)** as a subclass of the unchanged engine, so no re-run was needed; the drawing is handed to the visual session in `docs/cav-scenarios/HANDOFF_VISUAL.md` | the visual session |
| S-5 | Run the two absence-claim searches in IEEE Xplore, ACM DL and Google Scholar, and read the DIDCMF paper in full | the two remaining markers in chapter 2 closed or the claims narrowed | you; the edit is then a hub import | an afternoon of yours |
| S-6 | Close pull request #29; decide #13 and #22 | a shorter open list | you | minutes |

## 3.2 Steps that extend the suite

None of these is started. Each would be opened with its own plan and pre-registration, as the suite was.

| # | Step | Why it is the next question | Waits on |
|---|---|---|---|
| E-1 | A radio model in place of the ideal radio (packet loss and channel delay from a published model) | every latency here is a lower bound; a radio turns the share of budget into an end-to-end figure | nothing; a scope choice |
| E-2 | A chain-backed status check in the path, with its measured cost | atlas §3 shows that a 10 ms check breaks the platoon budget; the real cost of reading the registry is not yet in the path | decision C1-d4 (the chain-backed suite run) |
| E-3 | X4: accept-either, shadow and cut-over policies with an adoption sweep, built on the suite's engine | the suite measured both stacks at full adoption only | D-13 (Phase 2 builds wait for the defence) |
| E-4 | X5: delegation chain, nullifiers and the two-of-three audit opening on C4 | C4 has the preemption and the intruder but no delegation | D-13 |
| E-5 | Layer 5 in the path: a zero-knowledge VIN proof as a message class | layer 5 has its own results (#55 to #61) but no place in traffic | D-13 |
| E-6 | A permission model for the PKI baseline | the baseline cannot refuse on role today, so C4's role attack is tested on SSI only | nothing; a scope choice |
| E-7 | A re-check policy study: choose k per message class from the exposure and cost curves | **measured 2026-12-11** (register #69, `docs/cav-scenarios/RECHECK_SWEEP.md`): the two curves exist for C1 and C6. No swept k met both design thresholds in the platoon (K-3 FAIL), and #67's C6 point was not reproduced (K-4 FAIL), so the choice of k is still open | a choice between the two thresholds (CAV-4); a dedicated host for the C6 figure (CAV-2) |

## 3.3 Programme steps this work sits beside

These are from the master plan §5 and are unchanged by this work. They are listed so the order is visible.

| Step | State | Waits on |
|---|---|---|
| WM-2 D1: chapters 1, 4, 6, 7 edited to the register | moved to the hub by the thesis freeze | D-1 |
| WM-2 E1: the cross-model check of passes 16 to 22 | the brief is written; the check has not run | you open the session |
| WM-2 F1: presentation draft 2 | waits for E1's findings | E1 |
| WM-2 E2: the close audit | last | all of the above |
| Phase 2 session 4 | waits | P2-D1 |

## 3.4 A suggested order for the next three sessions

1. **You, 30 minutes:** answer CAV-1, D-1 and N-23 (document 4, §4.1). These three unblock the most.
2. **A hub session:** merge the hub's pull request #1 under your ruling; write S-2 if CAV-1 is yes.
3. **A session here:** E-7, the re-check policy study, because it needs no decision and no re-run of record. If a
   dedicated machine exists by then, S-3 instead.

## 3.5 What should not be done without a new decision

- No edit under `docs/thesis/` in this repository (the freeze).
- No change to `cv2x-testbed/cav/engine.py`, `vqueue.py`, the scenarios or the networks without a planned re-run:
  they are in the scope of 15 result files, and a change marks every one "code changed since".
- No comparison of a headroom figure from one session with one from another.
- No merge of pull request #23, #24 or #30's code: decisions B-2, the author's own, and B-4 stand.
