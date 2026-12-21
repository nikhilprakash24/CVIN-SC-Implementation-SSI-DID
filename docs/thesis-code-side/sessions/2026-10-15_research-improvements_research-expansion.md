# Session document — 2026-10-15 to 2026-12-12 — `claude/cvin-research-improvements-559o01` — research expansion: composed CAV scenarios, primitive upgrades, moonshots

**For:** the author. **Branch:** `claude/cvin-research-improvements-559o01`, merged with the default branch at each phase boundary.

**Commits:** `1133737` (X1 toll corridor) … `ec3f120` (last merge of the default branch). There are about 620 commits, including merges of parallel work-package branches. Phase closures: `c0c9e0a` (Phase 1), `faefcd2` (Phase 2), `ed2c704` (Phase 3), `f03c303` (Phase 4), `74334de` (Phases 5–6).

**PR:** #30 to the default branch (open). Its code stays off the trunk until decision D-13, by B-4.

**After-action report:** none. The progress log is `docs/PLAN_RESEARCH_EXPANSION.md` §8, with one note per work package in `docs/research-expansion/results/`.

## 1. In one paragraph
The brief asked for creative, forward-looking improvements across the whole work. Each one was to be a relatable CAV story exercising many primitives; the brief's example was an endorsed VC admitting a DID-holding vehicle, then a toll paid on a public chain. The brief also asked for sources, a companion document explaining why, a plan, and a phased prompt pack. All of that was written (`docs/research-expansion/`: IDEAS, WHY, SOURCES, PROMPT_PACK; `docs/PLAN_RESEARCH_EXPANSION.md`). All seven phases were then executed: 30 work packages, with 12 composed scenarios (X1–X12) and 15 primitive upgrades (P1–P15) in the catalogue.

Built:
- X1, X2, X3, X4, X5, X6, X7, X8, X10 and X11;
- P1, P2, P3, P4 (feasibility), P5, P7, P8, P9, P10, P11, P12, P13, P14 and P15. P6 was already on the trunk.
- Moonshots M1 (negative result), M4 and M9 as experiments. M2, M3, M5, M6, M7, M8 and M10 as one-page notes.

Every number is a **drafted** register row (#70–#97), not a result of record. Nothing in `docs/thesis/**` or in the hub was edited.

## 2. What was produced
| Output | Path | State |
|---|---|---|
| Ideas catalogue: 12 scenarios, 15 upgrades, 10 moonshots | `docs/research-expansion/IDEAS.md` | drafted |
| Rationale ("why") companion | `docs/research-expansion/WHY.md` | drafted |
| Sources S1–S96 (unverified ones listed) | `docs/research-expansion/SOURCES.md` | drafted |
| Execution plan, phases 0–7, progress log | `docs/PLAN_RESEARCH_EXPANSION.md` | Phases 0–6 closed; Phase 7 (thesis integration) open |
| Phased prompt pack | `docs/research-expansion/PROMPT_PACK.md` | done |
| One results note per work package | `docs/research-expansion/results/*.md` | 30 notes |
| Moonshot notes M2–M10 | `docs/research-expansion/moonshots/` | drafted |
| New contracts | `1_blockchain-identity/contracts/Scenarios/*`, `*Typed.sol`, `ERC4337/*Hardened*`, `*PM*`, `*Sponsor*` | 21 contracts; NatSpec complete; in the bytecode manifest |
| New scenarios and modules | `cv2x-testbed/scenarios/*`, `cv2x-testbed/{oracle,anchoring,ota}/`, `2_w3c-ssi-layer/{mdoc,oid4vc,bbs-feasibility,did-resolution/legacy_bridge}/`, `bitstring_status_list.py`, `sd_jwt.py`, ZK circuits | tested |
| Assurance | `1_blockchain-identity/foundry/` (13 invariants), `foundry-invariants` CI job | done |
| Second-pass plan | `docs/PLAN_SECOND_PASS.md` | drafted |
| Content blocks opened (see §4) | `docs/thesis-code-side/content-blocks/CB-*-re-*.md` | stubs with sources |

## 3. What was found (results, defects, divergences)
Numbers below are drafted rows (#70–#97); none is V status.
- **Split-brain revocation (X1).** An off-chain suspension is caught only by the VP check, and an on-chain revocation only by the chain read. A gate needs both. This is a candidate composition hypothesis (H6) and side paper SP-10.
- **Rotating pseudonyms are not unlinkability (X1, register #38).** The ZK toll (P5) closes the gap at 352k gas, 3.2× a plain toll (H8 PASS on provisional thresholds). Its single-party trusted setup is insecure.
- **Dual stack (X4, H7 PASS).** Shadow mode detects revoked senders but does not block them. Revocation is checked only at first contact, so mid-run revocations are mostly missed (0–3% caught).
- **Atomic used-car sale (X3)** costs about 1.48× the same steps done separately without checks. The sale contract cannot see MOBI decommission events.
- **Cross-chain replay (P1).** The original CVIN-Combined and ERC-735 claim paths have no chainId in the signed digest. The typed siblings are defended.
- **Licence status checks (X2).** Checking more often bounds how long a suspended driver drives, not how fast the car refuses.
- **Cost (P14).** A vehicle's identity is about $0.14 a year on L1; 500 tolls are 97.5% of the bill. The fee snapshot was partly live.
- **Payment channels (X6)** beat per-event settlement from 0.3–0.6 kWh.
- **Black box (X8).** The crash minute itself can still be fabricated within about 70 s.
- **Post-quantum BSMs (M1, negative).** A hybrid ML-DSA-44 BSM fits neither 1,400 B nor 2,481 B; size, not compute, is the limit.
- **Fifteen-year identity (M9).** History survives an ECDSA cut-over only with a snapshot or anchoring before the cut-over T. did:ethr controller semantics break either way.
- **Defects fixed on this branch:**
  - X1 and X11 schemas validated nothing (arguments passed in the wrong order);
  - a calendar-day rule rejected stays across UTC midnight;
  - grand-report drift (563 against 653);
  - 378 NatSpec gaps.
- **Divergence.** Register numbering collided with the trunk three times. The drafts are now #70–#97, so fetch before numbering.

## 4. Where to continue
1. **Thesis integration (Path A).** The content blocks this session opened:
   - `CB-05-2-re-composed-scenarios`
   - `CB-06-2-re-composition-findings`
   - `CB-PAPER-3-re-unlinkable-tolling`
   - `CB-PAPER-4-re-zk-ubi`
   - `CB-PAPER-5-re-split-brain-revocation`
   - `CB-APP-G-re-results-index`
   - `CB-AUTH-4-re-scope-and-hypotheses`

   First command: `python3 tools/thesis_code_side/make_reading_copy.py`.
2. **The second pass.** Follow `docs/PLAN_SECOND_PASS.md` from its Stage 0 (rulings and register promotion).
3. **The trunk.** Merging PR #30 waits on D-13; see §7.

## 5. Where you add your work
| Slot | Where | What is needed | From |
|---|---|---|---|
| Which tracks enter the thesis | `CB-AUTH-4-re-scope-and-hypotheses` | AD-1: thesis track only, plus P5, or more | ruling |
| RQ5–RQ7 and H6–H8 | `CB-AUTH-4-re-scope-and-hypotheses` | adopt, reword or drop; confirm the H8 thresholds | ruling |
| Drafted rows #70–#97 | `docs/MEASUREMENT_CONDITIONS.md` | approve rows as V, or ask for re-runs | ruling |
| Why these scenarios matter in practice | `CB-05-2-re-composed-scenarios` | one paragraph per scenario, in your words, from your industry and MOBI experience | paper / supervision |
| Side papers SP-9 to SP-11 | `CB-PAPER-3/4/5-*` | venue, framing, co-authors | supervision |

## 6. Prompts to come back with
- **Composed scenarios block:** "On branch `claude/cvin-research-improvements-559o01` (or the trunk if PR #30 is merged), draft `docs/thesis-code-side/content-blocks/CB-05-2-re-composed-scenarios.md` from `docs/research-expansion/results/*.md`. Use one (gas, latency, exposure) row per scenario. Mark every number with its drafted row #70–#97 and the words 'drafted, not V'. Leave the ⟦AUTHOR⟧ slots. Follow `docs/STYLE_AND_RIGOUR_GUIDE.md`."
- **Findings block:** "Draft `CB-06-2-re-composition-findings` from `WHY.md` §2 and the results notes. Cover each finding with claim → evidence → interpretation, caveats in the body."
- **The second pass:** "Execute Stage 0 of `docs/PLAN_SECOND_PASS.md`."

## 7. Decisions taken by default (yours to overturn)
- **Commit authorship.** Commits are authored as you with no AI trailers (rule 1.3.1). A stop hook in this environment flagged them as "Unverified"; they were not rewritten.
- **Copies instead of base contracts.** The typed siblings, CVINTollCorridorTR and the hardened account are new contracts. Originals whose gas is recorded were left unchanged.
- **H8 thresholds.** These are the plan's proposed thresholds (≤10× toll gas, ≤2 s proving), not yours.
- **Stamp-gate exemptions.** KNOWN_STALE entries were added in two evidenced groups: unchanged bytecode, and an additive VC-layer change (`results/P0-stamps.md`). Results were not re-run.
- **Bytecode manifest.** It gained 21 new contracts, as additions only.
- **CI.** A new `foundry-invariants` CI job was added, with pinned forge and forge-std versions.
