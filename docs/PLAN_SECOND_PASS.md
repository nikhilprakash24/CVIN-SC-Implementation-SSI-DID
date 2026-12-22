# PLAN — Second pass over the CVIN work (after the research expansion)

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Date:** 2026-12-12
**Status:** OPEN (proposed; no stage started)

**Binds:**
- `docs/STYLE_AND_RIGOUR_GUIDE.md`
- `docs/thesis/THESIS_FREEZE.md` (nothing under `docs/thesis/**` is edited here)
- the hub's import rules (`nikhilprakash24/cvin-sc`)

**Joins:**
- `docs/thesis-code-side/WORK_PATHS.md`: Path A, content blocks; Path B, session documents
- `docs/PLAN_RESEARCH_EXPANSION.md`: Phases 0–6 closed; Phase 7 folds into this plan
- `docs/PLAN_CAV_INTEGRATION.md`: items I-1 to I-n

---

## 1. Why a second pass

The first pass was planned on 2026-10-15 against a repository with 369 Hardhat and 358 Python tests and a register ending at #39. Since then the repository has changed shape:

| Then (2026-10-15) | Now (2026-12-12) |
|---|---|
| One spoke, chapters being written here | Thesis text frozen here (D-R9). The hub `cvin-sc` holds the unified thesis U1–U7. This spoke now has a code-side draft (`docs/thesis-code-side/`) and two work paths |
| Register #1–#39 | Register #1–#69 V/S/E rows on the trunk, plus drafted #70–#97 on PR #30 |
| 369 Hardhat / 358 Python tests | 727 Hardhat / 826 Python / 49 layer-5 tests, plus Foundry invariants. Every test is registered (`docs/testing/test_register.yaml`) |
| No stamp, NatSpec or bytecode gates | Stamp gate, NatSpec lint, bytecode manifest, grand-report count gate and pre-push guard |
| Research expansion: an ideas list | 30 work packages built and tested, now on PR #30 (code awaits D-13) |
| No CAV suite, no ZK tier, no Steward | CAV suite on real SUMO (#63–#69), ZK tier and Steward (layer 5), IDTx, phase 2 backends |

Several lines of work now overlap without being reconciled:
- X4/X5 against the CAV suite's C3/C4;
- X10 against the Steward and the vid-build ERC-8004 port;
- three theses: frozen, hub and code-side;
- two DID-ownership registries (MOBI and EthereumDIDRegistry);
- copy contracts made to avoid moving recorded gas.

The second pass is one coordinated sweep that turns the drafted expansion into evidence of record, reconciles the overlaps, hardens what the first pass flagged, and feeds the thesis through the hub's import route.

## 2. Principles

1. **Rulings first.** Nothing is promoted, merged or imported without the author's rulings on the open decisions in §5. Stage 0 exists for this.
2. **One numbering authority.** Register numbers are taken on the trunk, in one commit, after a fetch. Collisions happened three times in the first pass.
3. **Re-run, don't exempt, where the cost is small.** The first pass added 34 `KNOWN_STALE` entries with evidence. The second pass narrows the producers' inputs and re-runs instead.
4. **Base contracts over copies.** Where a copy exists only to avoid moving recorded gas, refactor once, re-measure, and restate the affected rows in one pass.
5. **The hub's route for text.** Results reach the thesis as content blocks here and as byte-identical, provenance-carrying imports into the hub. Hub text is never edited from this spoke.
6. **Quiet host for runs of record.** Grand runs and latency rows are produced with no parallel nodes; the first pass hit port contention on 8547.

## 3. Stages

Each stage lists its work items, inputs, definition of done (DoD) and the session documents it must leave (Path B). Prompts are in §6.

### Stage 0 — Rulings and promotion (author + 1 session)

| # | Item | DoD |
|---|---|---|
| 0.1 | The author rules on §5 (decisions D-13, AD-1 to AD-7, H8 thresholds, the registry of record, and the other open decisions in §5) | Rulings recorded on the decision sheet with dates |
| 0.2 | Merge PR #30 (or split it, per D-13) | Trunk carries the expansion, or the rulings say which parts |
| 0.3 | Promote drafted rows #70–#97 to the trunk register in one commit, renumbering after a fetch | Each row carries tag, source path and commit; status V, or E where the author keeps it as an estimate |
| 0.4 | Restore `docs/SCOPE_CHANGES.md` SC-01…SC-13 by appending (AD-4) | Append-only restoration commit with `d53126e` cited |

### Stage 1 — Evidence of record (2–3 sessions)

| # | Item | DoD |
|---|---|---|
| 1.1 | Narrow the `@hardhat` producer input to the contracts each producer deploys (`tools/run_identity/producers.json`) | Adding an unrelated contract no longer stales results of record; the first pass's contract-group exemptions are removed |
| 1.2 | Re-run the producers exempted for the WP 0.5 VC-layer change on a quiet host: W3C compliance, the SUMO stats, the CAV C1–C6 results and the re-check sweep | VC-group exemptions removed; any moved number restated with a register row |
| 1.3 | N=30 runs, with CIs, for every drafted latency row still measured on one run: X1 gate (done), X2 unlock, X4 sweep (done), X5 decision, X7 verify, X10 lane, M1 sign/verify (done) | Each row has a median and 95% CI under one host condition |
| 1.4 | Full fee snapshot for P14 from a session where the fetch is allowed (weeks of `eth_feeHistory`, L2 oracles, a 365-day ETH series) | `fee_snapshots.json` fully live-sourced; p10/p50/p90 recomputed |
| 1.5 | Sepolia (M2) runs for X1 and P5 (one transaction each, public explorer links) | M2 tag rows next to the M1 rows |

### Stage 2 — Consolidation of code (2 sessions)

| # | Item | DoD |
|---|---|---|
| 2.1 | Replace copy contracts with shared bases: CVINTollCorridor and CorridorTR; the typed siblings, if the author moves the originals to EIP-712 (AD from P0.4) | One source per behaviour; rows #25/#33/#34 restated if originals move |
| 2.2 | Choose the ERC-1056 registry of record for vehicle ownership (MOBI's or EthereumDIDRegistry), and extend X3's sale to move it | Sale moves the canonical owner; test covers it |
| 2.3 | Schema hygiene: add a check that every scenario `CredentialSchema` has non-empty `properties` (the X1 and X11 defect class) | Guard in pre-push, with a probe |
| 2.4 | Close smaller findings:<br>• P2.1: bind `ticketHash` to the contract address, against cross-deployment replay<br>• P5.3: a recovery path for stranded corridor tokens<br>• P3.1: guardian-gated owner veto (per ruling)<br>• P4.2: an optional maximum anchoring delay | Each with a regression test |
| 2.5 | Name clashes: the X1 basic-set label on the trunk (#53) against X1 here; the `5_*` layer numbering clash with vid-build | Renamed per ruling; INDEX updated |

### Stage 3 — Integration of overlapping lines (2 sessions)

| # | Item | DoD |
|---|---|---|
| 3.1 | X4 and X5 onto the CAV suite's engine (PLAN_CAV_INTEGRATION I-2): dual-stack policies inside C3, the X5 delegation chain inside C4 (C4 caches an accepted grant per approach) | Same verdicts reproduced inside the suite; one engine |
| 3.2 | X10 onto layer 5's Steward and the vid-build ERC-8004 port (if merged) | One agent-identity path; Z-E6 status carried honestly |
| 3.3 | X2 licence format: move to SD-JWT with a status-list extension, or keep Data Integrity (P2.2/P3.2 ruling) | One format in X2, with exposure re-measured |
| 3.4 | Add a fourth X4 policy, "act only if both verify", with cache invalidation on revocation | H7 re-run; shadow-mode recommendation stated or withdrawn |

### Stage 4 — Security posture (1–2 sessions)

| # | Item | DoD |
|---|---|---|
| 4.1 | Multi-party Groth16 setup (or a public ptau + phase-2 ceremony transcript) for the toll-passage and UBI circuits | Setup status changed from insecure to multi-party, with a transcript |
| 4.2 | Write up the P0.4 cross-chain replay finding for the original claim paths, with a fix recommendation | Finding in the defect log; recommendation ruled |
| 4.3 | Echidna or Halmos on the corridor, hardened account and payment channel (P5.3 used Foundry only) | At least one symbolic check proven |
| 4.4 | Review all 21 new contracts against the trunk's security harness: add `crossContractReplay`/`crossChainReplay` cells to `attackHarness.js` for all standards | Matrix regenerated; no hidden VULNERABLE cells |

### Stage 5 — The thesis through both paths (continuous; 3+ sessions)

| # | Item | DoD |
|---|---|---|
| 5.1 | Path A: draft the seven blocks this pass opened: `CB-05-2`, `CB-06-2`, `CB-APP-G`, `CB-PAPER-3/4/5`, `CB-AUTH-4` | Status drafted; numbers cite V rows only, after Stage 0.3 |
| 5.2 | Path A: add a code-side chapter section on composed services to `docs/thesis-code-side/05_results.md` and `06_discussion.md`, referencing the blocks | Reading copy regenerated; B_number_register updated |
| 5.3 | Hub import: a byte-identical import of the research-expansion results and blocks into `cvin-sc/docs/12_spoke_import/research_expansion_<sha>/` with `PROVENANCE.md` | A hub-side session performs it (this spoke never writes the hub); numbers reconciled against the hub's numbers-of-record register |
| 5.4 | Path B: backfill session documents for every CVIN Code session since 2026-10-15 that has none (WORK_PATHS B-1) | `sessions/INDEX.md` complete for the post-freeze period |
| 5.5 | Author slots: work through `content-blocks/README.md` §3 | Slots filled or deferred by the author |

### Stage 6 — Next research (optional; timeboxed)

| # | Item | DoD |
|---|---|---|
| 6.1 | M10 revocation cascades, a third refresh mode in the freshness-k harness (`moonshots/M10.md`) | Pre-registered; PASS/FAIL reported |
| 6.2 | M1 extension to Falcon-512 (S76: the only standardised PQ scheme that fits) | Size and time table; fit verdict |
| 6.3 | M2 verifiable autonomy, simulated DICE chain at an X1-style gate (`moonshots/M2.md`) | Gate verify median against the threshold |
| 6.4 | Side papers SP-9 to SP-11 from CB-PAPER-3/4/5 | Drafts per the author's venue choices |

## 4. Order and dependencies

```
Stage 0 (rulings) ──> 0.3 promote rows ──> Stage 5.1/5.2 (blocks cite V rows)
        │                                  └─> 5.3 hub import
        ├──> Stage 1 (evidence)   ──┐
        ├──> Stage 2 (code)        ─┼──> Stage 4 (security) ──> Stage 6 (optional)
        └──> Stage 3 (integration) ─┘
```

Stages 1–3 can run in parallel sessions after Stage 0, on separate branches, merged in the order 2 → 1 → 3. Code changes first, so re-runs measure the final code once.

## 5. Decisions needed from the author (consolidated)

| Id | Decision | Default if silent | Source |
|---|---|---|---|
| D-13 | Merge PR #30's build onto the trunk, all at once or in parts | Merge in full after Stage 0 rulings | report 44, B-4 |
| AD-1 | Which expansion tracks enter the thesis | Thesis track + P5; the rest as appendix/blocks | PLAN_RESEARCH_EXPANSION §6 |
| AD-2 | RQ5–RQ7 and H6–H8 | Adopt RQ5/H6; RQ6/H7 (passed); RQ7/H8 with confirmed thresholds | WHY.md §7 |
| AD-3 | Promote drafted rows #70–#97 | Promote as V; keep P4.1 as E until 1.4 | results notes |
| AD-4 | Restore SC-01…SC-13 | Restore by appending | PLAN_RESEARCH_EXPANSION |
| AD-5 | ZK toolchain in CI | Committed verifiers and proofs only (as now) | P2.1, P6.2 |
| AD-6 | Live API calls | Never in CI | P1.3, P4.1 |
| AD-7 | Narrow `@hardhat` stamp inputs | Yes (Stage 1.1) | P0-stamps |
| R-1 | ERC-1056 registry of record for ownership | EthereumDIDRegistry, with MOBI mirroring | P1.4 |
| R-2 | Move original claim paths to EIP-712 | No; keep the typed siblings and document the cross-chain finding | P0.4 |
| R-3 | ES256 (P-256) issuer keys for SD-JWT/HAIP | Add as a second key per issuer | P2.2, P3.4 |
| R-4 | Owner-veto design in the hardened account | Guardian-gated veto | P3.1 |
| R-5 | X2 licence format | SD-JWT after a status-list extension | P3.2 |
| R-6 | X8 anchoring party and crash-triggered early anchor | Vehicle anchors; add the early anchor | P4.4 |
| R-7 | Reputation in X10: receipt-gated or open | Receipt-gated | P6.4 |
| R-8 | Foundry CI job: keep or opt-in | Keep | P5.3 |
| R-9 | The commit-authorship hook (environment) against rule 1.3.1 | Keep rule 1.3.1 | session document §7 |

## 6. Prompts (one per stage; paste into a fresh session on the trunk after D-13)

Each prompt assumes the preamble in `docs/research-expansion/PROMPT_PACK.md` §0, plus these rules learned in the first pass:
- Fetch before numbering register rows.
- Never run a grand regeneration while other nodes are up; check ports 8547/8560 first.
- Scenario schemas use keyword arguments.
- New contracts need NatSpec and a bytecode-manifest entry.
- Write a session document at the end (`docs/thesis-code-side/sessions/TEMPLATE.md`).

- **Stage 0:** "Read `docs/PLAN_SECOND_PASS.md` §5 and the author's rulings on the decision sheet. Promote the approved drafted rows #70–#97 into `docs/MEASUREMENT_CONDITIONS.md` in one commit after fetching. Renumber if the trunk moved. Each row needs its condition tag, source path and commit. Restore SC-01…SC-13 by appending from `d53126e`. Regenerate everything the guards ask for."
- **Stage 1:** "Execute Stage 1 of `docs/PLAN_SECOND_PASS.md`: narrow producer inputs (1.1), re-run the VC-exempted producers on a quiet host (1.2) and remove the matching `KNOWN_STALE` entries, then the N=30 latency rows (1.3). Report every number that moved, with old and new values."
- **Stage 2:** "Execute Stage 2: shared base contracts for the copies, the ownership registry of record per R-1, the schema guard with a probe, and the four small fixes, each with a regression test. Re-measure and restate affected rows."
- **Stage 3:** "Execute Stage 3: move X4/X5 onto the CAV suite engine (PLAN_CAV_INTEGRATION I-2), X10 onto the Steward, and X2 onto the chosen licence format. Add the fourth X4 policy and re-run H7."
- **Stage 4:** "Execute Stage 4: a multi-party setup for both circuits, the cross-chain replay write-up, a symbolic check, and replay cells in the security harness for every standard."
- **Stage 5:** "Draft the content blocks listed in Stage 5.1 from the V rows and results notes. Update the code-side chapters, regenerate the reading copy, and write the session document. Prepare the hub import list with SHAs; a hub session performs the import."
- **Stage 6:** "Pre-register and run M10 per `docs/research-expansion/moonshots/M10.md`; then the Falcon-512 extension of M1."

## 7. Definition of done for the second pass

- PR #30's code is on the trunk (or ruled out).
- Every research-expansion number is a V row on the trunk register.
- No `KNOWN_STALE` entry remains from the first pass.
- One copy per contract behaviour.
- X4/X5/X10 run on the shared engines.
- ZK setups are multi-party.
- The seven content blocks are drafted.
- The hub has imported the results with provenance.
- `sessions/INDEX.md` covers every CVIN Code session since 2026-10-15.

## 8. Progress log

| Date | Item | Status | Where |
|---|---|---|---|
| 2026-12-17 | D-13 / 0.2 | Done by the author: PR #30 merged in full (`13f43f12`) | default branch |
| 2026-12-17 | 1.1 narrow stamp inputs | Done. 12 contract-group exemptions removed; `security_matrix.json` moved to the VC-layer group | `docs/research-expansion/results/SP2-2.4.md` |
| 2026-12-17 | 2.4 small findings | Three closed (stranded tokens, guardian-gated veto per the default R-4, maximum anchoring delay). The ZK ticket binding is an opt-in switch, off by default: making it the default needs new proofs | same note |
| 2026-12-22 | 2.3 schema guard | Done, in pre-push and CI | same note |
| 2026-12-22 | 1.2 re-runs | Part: W3C compliance (94.3%, unchanged) and the security matrix (unchanged) re-run, exemptions removed. The SUMO, CAV and re-check timing campaigns wait for a quiet host and the author's go-ahead | same note |
| — | 0.1, 0.3, 0.4 | Waiting on the author's rulings in §5 | |
| — | 1.3–1.5, 2.1, 2.2, 2.5, Stages 3–6 | Not started | |
