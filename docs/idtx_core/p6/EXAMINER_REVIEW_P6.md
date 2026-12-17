# Phase 6 Examiner Pass — Objections and Dispositions

**Produced:** 2026-12-03. Final-phase blind examiner; verified `CVIN_NFT_DID_ERC721.sol`, `ZkVinGate.sol`,
`IdtxExecutor.sol`, `CVINVehicleClaimHolder.sol`, `ANALYSIS.md` §4.4/§4.5 at source.
**Verdict: not defensible as-is.** One FATAL (the centrepiece rests on a fabricated on-chain mechanism); fix is
contained — most of the phase (atom groundings, all four inexpressibility flags, S2/S3 non-portability, agentic
honesty) verified correct.

## Disposition key: REVISION (coherent rewrite + figure rebuild) · FIX (mechanical)

| # | Severity | Objection | Disposition |
|---|---|---|---|
| **F1** | FATAL | **C1 "liability-reassignment" is a fabricated on-chain mechanism.** At source: `_entryTimestamps[tokenId]` (`:52`) is a **uint256 timestamp**, not a debt/amount/flag; `recordEntry` (`:58-62`) creates no obligation; `payToll` (`:71-83`) requires only `ownerOf==msg.sender` + `msg.value>0` (**arbitrary amount**), and **never reads `_entryTimestamps`, never requires an entry, never clears it**. So there is **no on-chain debt that survives transfer.** "Debt recorded against the vehicle," "buyer must pay," "liability moves with the asset," "seller front-runs its own sale to shed the toll" are all FALSE as on-chain statements. What actually happens if `transfer` mines first: the seller's `payToll` simply **reverts** at `:72`; the buyer owes nothing. | **REVISION.** Rewrite C1 as the **atomic AR-10 ordering race on `payToll`** (owner-gated, never consults `_entryTimestamps`). Delete every debt/unpaid-liability/must-pay/shed-the-toll/economic-payoff/"beyond AR-10"/"most interesting new race" claim in SCENARIOS.md §2 C1 + Synthesis + FIGURES_P6.md P6-2/P6-3. **Rebuild the P6-2 figure.** |
| **M2** | MAJOR | C1's "new race beyond AR-10" collapses to atomic AR-10 (`transfer` changes `ownerOf`, `payToll` depends on it — §4.5's definition verbatim); the reframing existed *only* because of the fictional debt. Meanwhile **C3 (split-brain platoon) IS genuinely distinct** (N freshness-k caches → non-uniform revocation-visibility, no tx racing — "not AR-10 at all"). The non-novel compound was crowned centrepiece; the novel one labelled runner-up. | **REVISION.** State C1's race *is* AR-10 instantiated on `payToll` (not "beyond"). **Promote C3 as the composition-novel centrepiece** (new P6-2) in the figure and synthesis. |
| **M3** | MAJOR | C1 self-contradiction: asserts the debt as on-chain state AND one sentence later confesses "implicit, not enforced on chain / `payToll` never reads `:52`." A debt "not enforced and never read" cannot be "reassigned." Figure P6-3 "Can the repo express it?" even says "Yes / implicit." | **FIX** (subsumed by F1). Keep only the accurate statement: `payToll` is owner-gated and never consults `_entryTimestamps`; no on-chain toll-settlement state exists. |
| m4 | MINOR | C3 figure atom-mapping (P6-3) drops the MOBI `revokeDelegate` path (`MOBIVIDRegistry.sol:344-352`), which has no §1 atom. | **FIX.** Note the MOBI delegate-revocation path has no dedicated §1 atom (extra companion). |
| m5 | MINOR | Cross-phase counts (10 substrates, 2 measured true IDTx, S1/S4 out-of-set) carried from ANALYSIS §4.2, not re-derived — doc and figure agree. | **No change** (flagged as accepted-consistent). |

## Verified correct (so the fix is contained, not sweeping)
- S4 `payToll` gate `:72` ✓; S5 `ZkVinGate.admit` `:92-114` relayer-open, emits only `Admitted` `:113`, insecure setup `:23` ✓; S6 `IdtxExecutor` holds/execute/createIntent/fulfil + scope-less `validDelegate` `:123` ✓.
- **All four inexpressibility flags CORRECT** (C4 ZK→payment, A1 scope-bearing payToll, C2 L1-recall unreadable, A2 reputation) — none wrongly flagged.
- S2/S3 signature non-portability verified (`_recoverSigner:483-516` EIP-191 vs CVIN raw digest) ✓.
- Agentic honesty (§3) holds: "no on-chain agent-IDTx realised" consistent; A1 delegation-off-chain/payment-on-chain consistent; A2 external ✓.
- The **ordering race itself** in C1 (transfer vs payToll block order) is mechanically real; only the debt layer is fabricated.

**Single most important fix:** rewrite C1 + rebuild P6-2 to describe only what the contract does (owner-gated `payToll`
that never reads `_entryTimestamps` = AR-10 on `payToll`); delete all debt/liability language; promote C3 as the
genuinely composition-novel scenario.
