# Phase-6 scenario figures — data tables (P6-1, P6-2, P6-3)

**Generated** by `docs/idtx_core/figures/make_p6_figures.py`; do not edit. Each table is the data behind one Phase-6 figure in this directory (the table view of the SVG). The script is Python-stdlib only (no matplotlib) and emits deterministic SVG. **Author:** Nikhil Prakash (MASc, UBC ECE).

**Source (read, NOT re-derived — every atom, call, `file:line` grounding and honesty marker is copied from the Phase-6 scenario spec; no scenario, call or outcome is invented).** `docs/idtx_core/p6/SCENARIOS.md` (WP 6.1-6.3): 6 single-IDTx atoms (S1-S6), 4 compound C-V2X scenarios (C1-C4), 3 compound agentic scenarios (A1-A3). This file is kept **separate from `FIGURES.md`, `FIGURES_P2.md`, `FIGURES_P4.md` and `FIGURES_P5.md`** on purpose so the Phase-1 `make_idtx_figures.py --check`, Phase-2 `make_p2_figures.py --check`, Phase-4 `make_p4_figures.py --check` and Phase-5 `make_p5_figures.py --check` (each byte-compares only its own table) stay green.

**Honesty rule (carried from SCENARIOS.md §0, once).** No scenario is called *implemented* unless the repo runs it end-to-end. The §1 atoms are IMPLEMENTED (S5 prototype-grade, insecure single-party ZK setup); the §2/§3 compounds are overwhelmingly **scenario-level workload definitions over implemented atoms** — the repo wires NO compound end-to-end — and the mechanisms the repo **cannot express** are flagged, not papered over.

## P6-1 The six single-IDTx atoms (`p6_1_single_idtx_atoms.svg`)
Each §1 atom placed by the three axes (dependency kind x locus/encoding x evaluation point, `ANALYSIS.md` §4.4) with its repo status. Status glyphs: **IMPLEMENTED + tested** = filled blue square; **IMPLEMENTED but PROTOTYPE (insecure ZK setup)** = amber dashed square with `!`.

| Atom | Dependency kind | Locus + encoding | Evaluation point | Status | Grounding |
|---|---|---|---|---|---|
| S1 MOBI vehicle birth | attribute (VIN uniqueness across identities) | L3 salted hash (`vinHash`) | in the transaction | **IMPLEMENTED + tested** (out-of-set exemplar) | `MOBIVIDRegistry.sol:227-311`, dep `:242` |
| S2 ERC-735 `addClaim` | claim value + issuer status | L4 carried attestation + L0 issuer authorisation | in the transaction | **IMPLEMENTED + tested** (measured true IDTx) | `CVINVehicleClaimHolder.sol:225-281` |
| S3 CVIN-Combined `addClaim` | claim value + issuer status | L4 carried attestation + L0 sticky revocation | in the transaction | **IMPLEMENTED + tested** (measured true IDTx) | `CVINCombinedIdentity.sol:254-298` |
| S4 `payToll` | ownership | L0 plaintext (ERC-721 `ownerOf`) | in the transaction | **IMPLEMENTED + tested** (out-of-set exemplar) | `CVIN_NFT_DID_ERC721.sol:71-83`, dep `:72` |
| S5 `ZkVinGate.admit` | knowledge of a committed opening | L3 registered commitment + carried Groth16 proof | in the transaction | **IMPLEMENTED but PROTOTYPE** (insecure ZK setup) | `ZkVinGate.sol:92-114`, setup `:23` |
| S6 `execute` / `createIntent`+`fulfil` | ownership / delegate / registered commitment | L0 or L3 | in the transaction (`execute`) **or** off chain then re-checked in a later tx (`fulfil`) | **IMPLEMENTED + tested** (base executor) | `IdtxExecutor.sol:129-132`, `:143-151` |

**Notes (SCENARIOS.md §1).** S2 and S3 share the (attribute/claim, L4, in-transaction) cell but use **non-portable** signature schemes — ERC-735 EIP-191 (`CVINVehicleClaimHolder.sol:483-516`) vs CVIN raw digest (`CVINCombinedIdentity.sol:265-269`) — so one issuer signature is not reusable across the two paths. S5 is a **vehicle** IDTx an agent may **relay** (no `msg.sender` check), **not** an agent-IDTx. **S6's `createIntent`/`fulfil` is the one atom that carries the AR-10 ordering race itself** (the re-check closes the in-execution gap but not the mempool ordering race). No §1 atom evaluates *at admission*. **§1 count: 6 atoms, all IMPLEMENTED (S5 prototype).**

## P6-2 C3 split-brain platoon: non-uniform revocation-visibility (`p6_2_c3_split_brain_platoon.svg`)
**CENTREPIECE — the one genuinely composition-emergent exposure.** Composes the credential-revocation atoms (`removeClaim`, `CVINVehicleClaimHolder.sol:290-311`; `revokeCommitment`, `IdtxExecutor.sol:73-78`; and the MOBI `revokeDelegate` path, `MOBIVIDRegistry.sol:344-352`, which has **no dedicated §1 atom**) against the off-chain V2V freshness-k safety decisions that depend on them. A platoon of **N** members each caches peer credentials and re-checks every **k**-th message, but each sits at a **different k-phase**. When a peer's credential is revoked, each member keeps accepting that peer's messages until its **own** next k-boundary (illustrative `k=6`, five members, revocation at message #8).

| Member | k-phase | Drops revoked peer at | Messages accepted after revocation |
|---|---|---|---|
| V3 | +3 | #9 (earliest) | 1 |
| V4 | +4 | #10 | 2 |
| V5 | +5 | #11 | 3 |
| V1 | +0 | #12 | 4 |
| V2 | +1 | #13 (latest) | 5 |

**The composition-emergent exposure (NOT AR-10).** A single freshness-k cache accepts up to **k − 1** messages after a revocation (`#32`, `#37`, bounded in chain time by D51). Composing **N independent** caches at different k-phases yields a **non-uniform revocation-visibility window**: the revoked peer is dropped by different members at different times (here across messages #9..#13), so for a bounded **split-brain interval** the platoon holds **inconsistent membership** — some members still trust the revoked vehicle's gap-keeping while others have dropped it. There is **no transaction on the dependent side** (pure off-chain decisions), so AR-10's tx-ordering race does not even apply; this divergence exists in no single atom.

**Repo status: SCENARIO-ONLY.** The revoke atoms and the **single-verifier** freshness-k decision are IMPLEMENTED / measured (`#32`, `#37`, `#46`); the **multi-vehicle platoon composition is not built or measured**, and the platoon-wide consistency bound is undefined. Source: SCENARIOS.md §2 C3, `ANALYSIS.md` §4.5.

## P6-3 The compound scenario map (`p6_3_compound_scenario_map.svg`)
All 7 compounds (C1-C4 C-V2X; A1-A3 agentic). Per compound: the §1 atoms it composes (●=used directly, ○=revocation/companion path), its composition status (filled square=all atoms implemented, half-filled=one half implemented + one half inexpressible, double ring=external), the NEW race it introduces, and whether the repo can express it (red barred circle=cannot; amber tilde=partial; green dash=expressible/implicit).

| Compound | §1 atoms + companion | All atoms impl.? | Composition status | NEW race | Can the repo express it? |
|---|---|---|---|---|---|
| **C1** owner-gated payToll race | S4● + OZ ERC-721 transfer | **Yes** | SCENARIO-ONLY (race unmeasured) | AR-10 on payToll: transfer changes ownerOf, seller's payToll reverts at :72 (admit vs deny; NOT novel) | Yes / implicit — payToll never reads _entryTimestamps (:52); no on-chain debt, nothing economic reassigned |
| **C2** RSU: recall-clear ∧ insurance-valid | S2●, S3● + recall dependency (L1) | **Partly** | SCENARIO-ONLY; partly INEXPRESSIBLE | multi-dependency FRESHNESS-SKEW: only as fresh as the stalest conjunct | **NO** — needs a mechanism the repo cannot express — recall-as-ERC-1056-attribute is L1, unreadable by any contract (AR-1) |
| **C3** revoke-during-platoon (CENTREPIECE) | S2○, S3○, S6○ + V2V freshness-k decisions (off chain); + MOBI revokeDelegate (MOBIVIDRegistry.sol:344-352, no §1 atom) | **Yes** | SCENARIO-ONLY (multi-vehicle unbuilt) | SPLIT-BRAIN platoon: N caches at different k-phases -> non-uniform revocation-visibility; inconsistent membership (composition-emergent, not AR-10) | Yes / implicit — single-verifier freshness-k measured; platoon-wide consistency bound undefined |
| **C4** ZK-VIN toll | S4●, S5● (S5 prototype) | **Yes** | SCENARIO-ONLY; link INEXPRESSIBLE | NULLIFIER-vs-payment ordering + challenge-rotation liveness + authority mismatch | **NO** — needs a mechanism the repo cannot express — admit is relayer-open (:92-114), payToll owner-only (:72); no binding; admit emits only an event |
| **A1** agent pays toll under delegation | S4● + AC1 verify_delegation (off chain) | **Partly** | SCENARIO-ONLY; delegated payment INEXPRESSIBLE | stale authority / TOCTOU: delegation revoked between decision and payment | **NO** — needs a mechanism the repo cannot express — payToll gates ownerOf==msg.sender only; no delegate path; validDelegate is scope-less |
| **A2** reputation-gated task acceptance | (none) AC2 reputation (ERC-8004) | **No** | EXTERNAL; specified, NOT implemented | stale dependency + ordering race + weak authority (Sybil raters) | **NO** — needs a mechanism the repo cannot express — reputation-as-state is ABSENT from the repo; deferred entirely to ERC-8004 |
| **A3** delegation revoked mid-intent | S6● + AC3 framing (the agent AR-10) | **Yes** | IMPLEMENTED as the base pattern (runs) | the agent AR-10 ordering race: fulfil mined first admits though revoked | **Partial** (scope-less) — base createIntent/fulfil runs, but the Delegate dependency kind is SCOPE-LESS |

**Roll-up (SCENARIOS.md Synthesis).** **C1, C3, C4, A3 have all §1 atoms implemented** (A3's composition itself runs, as the base `createIntent`/`fulfil` executor pattern); **C2 and A1 have one half implemented and one half inexpressible on chain; A2 is external.** **No compound runs end-to-end in the repo.**

**The one genuinely composition-emergent exposure:** **C3's split-brain platoon** (P6-2) — composing N independent freshness-k caches at different k-phases yields a non-uniform revocation-visibility window and transient inconsistent platoon membership, a multi-party freshness divergence that is **not AR-10 at all** (no dependent transaction races). *(By contrast, **C1 is atomic AR-10 instantiated on the owner-gated `payToll`**, not a novel race: the `transfer` changes `ownerOf` (`CVIN_NFT_DID_ERC721.sol:72`) and the seller's `payToll` reverts, deciding only admit vs deny. `payToll` never reads `_entryTimestamps` (`:52`), so no on-chain debt exists and nothing economic is reassigned.)*

**Four mechanisms the repo CANNOT express (flagged, not papered over).** (1) **A1** — on-chain scope-bearing delegated payment: `payToll` is `ownerOf == msg.sender` only (`CVIN_NFT_DID_ERC721.sol:72`), the only on-chain delegation primitive is scope-less `validDelegate` (`IdtxExecutor.sol:123`). (2) **C2** — on-chain conjunction with an L1 recall attribute: ERC-1056 attributes are event-only (AR-1), unreadable by any contract. (3) **C4** — binding ZK admission to an owner-gated payment: `admit` is relayer-open (`ZkVinGate.sol:92-114`), `payToll` owner-only (`:72`), and `admit` emits only an event. (4) **A2** — reputation-as-state entirely: absent from the repo, deferred to ERC-8004. **A3** is partial: the base pattern runs, but the Delegate dependency kind is scope-less.

**Scenario count (SCENARIOS.md Synthesis): 13 total = 6 single (§1) + 7 compound (§2: 4 C-V2X; §3: 3 agentic).** All 13 are candidate Phase-3 v0 **W3**-tier benchmark workloads; the 6 atoms are directly runnable, the 7 compounds are workload definitions whose runnable core is their implemented atoms (a measured compound study is deferred).
