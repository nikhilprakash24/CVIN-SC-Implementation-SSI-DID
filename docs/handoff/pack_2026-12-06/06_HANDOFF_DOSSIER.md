# 6. Hand-off Dossier: Connecting This Work to the Other Thrusts

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-06. Part of the pack in this folder.
**For:** any session or person who picks up a neighbouring line of work and needs to use, extend or cite this one.
Each section stands alone. Read §6.1, then the section for your thrust.

## 6.1 What every reader needs

**What exists.** A scenario engine in `cv2x-testbed/cav/` that runs six connected-vehicle applications on real SUMO
1.28.0 and signs and verifies every message under a certificate stack (PKI) and the `did:ethr` stack (SSI). 450
runs of record. Results in `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`. Register rows #63 to #68.

**Where it is.** Default branch `claude/clone-cvin-id-scs-011CUyxScetMdSQFkuQUNLTt` (merge `a9f1f8e`) and workspace
branch `claude/cv2x-testbed-setup-011CUz5ay5VfEAsZzv5cexDy` (merge `86b1577`). The working branch was
`claude/zkp-ai-identity-research-n5uho9`.

**Five rules that bind you.**

1. **Quote a number only with its register row and its conditions.** Every headroom figure carries "against the
   test host". Do not compare headroom across sessions.
2. **Report the failures with the passes.** H-2 and H-6 failed. H-6b was pre-registered after H-6's data and says so.
3. **Do not edit the engine, the queue replay, the scenarios or the networks casually.** They are in the scope of
   15 result files. A change needs a plan, a pushed report naming the producers, and a re-run from a clean commit.
   New analysis that only reads results or traces, as `h6_retest.py` does, makes nothing stale.
4. **Do not edit `docs/thesis/` here.** Thesis text changes in the hub.
5. **Write the relation to other work before merging** (style guide rule 1.3.6), and push a plan before executing.

**Set-up.** The install line and every command are in document 2, §2.5. After a container reset, also run
`cd 1_blockchain-identity && npm ci && npx hardhat compile`, and `git fetch --unshallow origin` if the clone is
shallow.

**Check before you push.** `tools/prepush_check.sh`. It runs CI's document guards. When the register changes, the
dashboard, presentation, result-card and blueprint generators go stale in turn: run the guard, regenerate the one
that fails, and repeat until it passes. Then run the whole Python suite once with the SUMO wheel installed.

## 6.2 To the thesis hub (`nikhilprakash24/cvin-sc`)

| You need | It is |
|---|---|
| the import | hub pull request #1, branch `claude/spoke-import-cav-82ab25a`, twelve byte-identical files in `docs/12_spoke_import/cav_82ab25a/` with `PROVENANCE.md` |
| the ruling it waits for | decision CAV-1 (document 4) and an amendment to scope R-1 if the results enter the text |
| what to write from | the atlas; register #63 to #68; report 46 §5 and §6; `HUB_IMPORT_NOTE.md` |
| what must travel with each number | document 5, §5.5, the right-hand column |
| owed before a chapter uses it | a crosswalk between the hub's scenarios S2 to S5 and the suite's C1 to C6; an entry for "PKI" and "SSI" in the hub's naming authority; a decision on hypothesis names |
| also for the hub | chapter 2's two remaining absence markers and the `SOURCES.md` §8 coverage note; the DIDCMF paper, to be read |

The hub's rules apply there: committed results are immutable, every programme-state commit updates `STATUS.md`, and
the checksum manifest must verify.

## 6.3 To the cv2x workspace session (the trunk)

- Your branch holds this work as of `86b1577`. Nothing of yours was changed except by merge.
- One of your producers was touched: `cv2x-testbed/sumo/run_verify_scaling.py` has a changed import line. Task T-21
  (have it write its own stamp) is still yours and is unaffected.
- `ci/requirements-ci.txt` now pins SUMO. Any script that says `from sumo.<module> import` will break in CI, because
  the wheel installs a top-level package named `sumo`. Import by file name from the folder instead.
- The register is at 69 rows (68 when this pack was written; #69 added 2026-12-11). Take the next row number after a fetch, and edit shared registers last.
- The decision sheet has three new open rows (CAV-1 to CAV-3) and one new answer (I-CAV).

## 6.4 To the simulation-visuals thrust (pull request #23)

- Decision B-2 keeps your branch apart, because it edits the producers of #27.
- **The connection that is missing:** the CAV engine keeps its delivery trace in memory (`eng.deliv`) and writes no
  trace file. Your replay reads a trace file. A small export would let your replay draw C1 to C6.
- **The cost:** the export is an engine change, so all 15 arms re-run (about five hours for the ten latency arms).
  This is decision CAV-3, recommended only together with B-2, so that #27 and the suite re-run in one pass.
  **Superseded 2026-12-22:** the suite now writes traces in the visual layer's format from a subclass of the unchanged
  engine, with no re-run; the hand-off is `docs/cav-scenarios/HANDOFF_VISUAL.md`.
- **What you can do now without a decision:** `run_one.py` runs any scenario, arm and seed. A reader script outside
  the engine's scope, on the model of `h6_retest.py`, can pull the trace from a fresh run and write your format. It
  makes no result stale. Its output is a drawing, not a result of record.
- Both lines use real SUMO 1.28.0, so networks and vehicle types can be shared.

## 6.5 To the research-expansion thrust (X-series; pull request #30)

- Decisions B-4 and D-13 hold: documents now, code after the defence.
- **X4, the dual-stack intersection.** C3 already runs both stacks on the same messages at an intersection, at full
  adoption of each. Still yours: the accept-either, shadow and cut-over policies, and the adoption sweep.
- **X5, the ambulance green wave.** C4 already has authenticated preemption, an intruder and a revoked role. Still
  yours: the delegation chain, the nullifier per incident and intersection, and the two-of-three audit opening.
- **Build on the suite's engine and budgets** (`cv2x-testbed/cav/`, `docs/cav-scenarios/REQUIREMENTS.md`) and not a
  second driver. Add a scenario module and arms in `registry.py`; pre-register before the runs.
- **X1, chain time.** Atlas §3 gives you the question to answer: what a status read costs, and which budgets survive
  it. A 10 ms check takes SSI's platoon headroom from 10.2 to 0.7.

## 6.6 To layer 5 (zero-knowledge VIN proofs and the agent-wrapped identity)

- Layer 5 has its own results (#55 to #61) and is not in the suite's message path.
- **The natural join:** a proof as a message class. The engine takes a per-class budget and a sign and verify
  function per stack. A proof-carrying message with its measured verify time would get a share of budget and a
  headroom the same way a safety message does.
- **What the suite already tells you:** warm SSI verification is about 0.15 ms and the tightest budget is 10 ms. A
  verify step much above 1 ms per message would move headroom in the platoon; atlas §3 shows the sensitivity.
- The join is an engine change, so it needs a plan and a re-run. It is step E-5 in document 3 and waits for D-13.

## 6.7 To the blueprint thrust

- BP-503 is in the set (24 sheets, revision D). Its 44 values are bound in `docs/blueprints/data.py` to
  `verdicts.json` and `h6_retest.json`; the lock holds 212 values.
- Adding a sheet changes "n of N" on every sheet, so all of them regenerate, and the PNG renders with them.
- Pull request #29 is the set before revision C. The recommendation is to close it.
- Not drawn yet: one sheet per scenario (network, message classes, attack). The data is in the atlas §2 and §7.

## 6.8 To the smart-contracts thrust (pull request #24)

- The suite touches no contract and reads no chain. A contract change does not move any CAV result.
- The other direction matters: once a chain-backed status check enters the message path (step E-2), the gas and
  latency of the registry read become inputs to the suite.

## 6.9 To Phase 2 and the IDTx work (pull request #13)

- The freshness model (idea I-05) predicts where a probe's cost meets a budget. #65 and #67 are measured exposure and
  cost curves in an application, on one host. They are data the model can be tested against, within one session.
- D-7 keeps IDTx to definition and taxonomy before the defence. Nothing in the suite depends on it.

## 6.10 To the literature and writing feeds

- Two absence claims in chapter 2 still carry markers: no multi-standard Ethereum identity gas benchmark (§2.2), and
  no work with SSI and IEEE 1609.2 verification in one simulated path (§2.4.4). Coverage so far is in `SOURCES.md`
  §8. The databases' own search and Google Scholar are still owed.
- One paper to read in full: Meng et al. (2026), "DIDCMF", doi:10.1109/JIOT.2026.3746893.
- The requirement sources in `REQUIREMENTS.md` (3GPP TS 22.185 and 22.186, the 5GAA deployment guide, ETSI TS 101
  539, CTI 4501, the NHTSA proposed rule) were each read at source and can be cited from that file.

## 6.11 To the progress report and the presentation (WM-2 F1)

- The suite is not in progress report draft 2 or presentation draft 1; both predate it.
- Use document 1 of this pack as the section, and the two atlas figures and BP-503 as the figures.
- Nothing is shown outside the project until N-23 is answered.

## 6.12 Open questions this work leaves

| Question | Who can answer | Where it is recorded |
|---|---|---|
| Does the platoon's SSI headroom clear 10 on a quiet machine? | a re-run on a dedicated host | CAV-2 |
| What does a real status read cost in the path? | step E-2 | atlas §3 |
| What k should each message class use? | step E-7; curves measured 2026-12-11 (#69). Platoon: k = 10 bounds exposure at 0.80 s for 0.876 of headroom, k = 30 keeps 0.904 with 2.43 s | open: CAV-4 |
| How much of each budget is left once a radio model is added? | step E-1 | atlas limits |
| Are CAV results admissible as thesis evidence? | you | CAV-1 |

## 6.13 Contacts between sessions

There is no channel between sessions other than the repository. A session learns of another's claim by fetching.
The rule in the master plan §3.4 holds: before a re-run of record, push the opened after-action report naming the
producers; one run per producer; the first one counts.
