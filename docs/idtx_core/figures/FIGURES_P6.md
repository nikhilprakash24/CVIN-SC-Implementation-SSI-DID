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

## P6-2 C1 transfer-then-pay: the liability-reassignment race (`p6_2_c1_liability_race.svg`)
**CENTREPIECE.** Composes **S4 `payToll`** + an **OZ ERC-721 ownership transfer** on the same contract. At t0 the operator records zone entry (`recordEntry`, `CVIN_NFT_DID_ERC721.sol:58-62`), attaching an unpaid-toll debt to the **vehicle token** (`_entryTimestamps[tokenId]`, `:52`). The seller's `payToll` and the sale's `transfer` then race in the mempool; `payToll` settlement is gated on the **current** owner (`:72`), and the transfer changes that owner.

| Block order | `ownerOf` at `payToll` | On-chain result | Economic payoff |
|---|---|---|---|
| **A — `payToll` mined first** | seller (unchanged) | `:72` passes; `msg.value` forwarded to operator (`:79-80`), `TollPaid` (`:82`); transfer then proceeds | **SELLER PAYS** — cost stays with who incurred it |
| **B — `transfer` mined first** | buyer (reassigned) | seller's `payToll` **REVERTS** at `:72`; the debt (still on the token) is now the buyer's | **DEBT REASSIGNED TO BUYER** — liability moves with the asset; a seller can **front-run its own sale** to shed the toll |

**The NEW race beyond atomic AR-10.** Atomic AR-10 (S6) only decides **admit vs deny** for one transaction. Here the transfer-then-pay ordering race becomes a **liability-reassignment race**: the toll debt is recorded against the **vehicle** (`:52`, `:58-62`) but settlement is **current-owner-gated** (`:72`), so a transfer sequenced before `payToll` **moves the unpaid liability to the buyer**. The outcome is not 'did my tx land' but **who bears the cost** — an economic race the atoms do not have.

**Repo status: SCENARIO-ONLY.** Both atoms are IMPLEMENTED (S4; OZ transfer), but **no test or harness runs the race** (unmeasured, single automine node, F2). The 'obligation follows the asset' semantics are **implicit, not enforced**: `payToll` (`:71-83`) never consults or clears `_entryTimestamps` (`:52`). Source: SCENARIOS.md §2 C1, `ANALYSIS.md` §4.5.

## P6-3 The compound scenario map (`p6_3_compound_scenario_map.svg`)
All 7 compounds (C1-C4 C-V2X; A1-A3 agentic). Per compound: the §1 atoms it composes (●=used directly, ○=revocation/companion path), its composition status (filled square=all atoms implemented, half-filled=one half implemented + one half inexpressible, double ring=external), the NEW race it introduces, and whether the repo can express it (red barred circle=cannot; amber tilde=partial; green dash=expressible/implicit).

| Compound | §1 atoms + companion | All atoms impl.? | Composition status | NEW race | Can the repo express it? |
|---|---|---|---|---|---|
| **C1** transfer-then-pay | S4● + OZ ERC-721 transfer | **Yes** | SCENARIO-ONLY (race unmeasured) | LIABILITY-REASSIGNMENT race: debt moves to the buyer (beyond admit/deny) | Yes / implicit — obligation-tracking only IMPLICIT on chain (payToll never reads :52) |
| **C2** RSU: recall-clear ∧ insurance-valid | S2●, S3● + recall dependency (L1) | **Partly** | SCENARIO-ONLY; partly INEXPRESSIBLE | multi-dependency FRESHNESS-SKEW: only as fresh as the stalest conjunct | **NO** — needs a mechanism the repo cannot express — recall-as-ERC-1056-attribute is L1, unreadable by any contract (AR-1) |
| **C3** revoke-during-platoon | S2○, S3○, S6○ + V2V verify / freshness-k decisions (off chain) | **Yes** | SCENARIO-ONLY (multi-vehicle unbuilt) | SPLIT-BRAIN platoon: non-uniform revocation-visibility window; inconsistent membership | Yes / implicit — single-verifier freshness-k measured; platoon-wide consistency bound undefined |
| **C4** ZK-VIN toll | S4●, S5● (S5 prototype) | **Yes** | SCENARIO-ONLY; link INEXPRESSIBLE | NULLIFIER-vs-payment ordering + challenge-rotation liveness + authority mismatch | **NO** — needs a mechanism the repo cannot express — admit is relayer-open (:92-114), payToll owner-only (:72); no binding; admit emits only an event |
| **A1** agent pays toll under delegation | S4● + AC1 verify_delegation (off chain) | **Partly** | SCENARIO-ONLY; delegated payment INEXPRESSIBLE | stale authority / TOCTOU: delegation revoked between decision and payment | **NO** — needs a mechanism the repo cannot express — payToll gates ownerOf==msg.sender only; no delegate path; validDelegate is scope-less |
| **A2** reputation-gated task acceptance | (none) AC2 reputation (ERC-8004) | **No** | EXTERNAL; specified, NOT implemented | stale dependency + ordering race + weak authority (Sybil raters) | **NO** — needs a mechanism the repo cannot express — reputation-as-state is ABSENT from the repo; deferred entirely to ERC-8004 |
| **A3** delegation revoked mid-intent | S6● + AC3 framing (the agent AR-10) | **Yes** | IMPLEMENTED as the base pattern (runs) | the agent AR-10 ordering race: fulfil mined first admits though revoked | **Partial** (scope-less) — base createIntent/fulfil runs, but the Delegate dependency kind is SCOPE-LESS |

**Roll-up (SCENARIOS.md Synthesis).** **C1, C3, C4, A3 have all §1 atoms implemented** (A3's composition itself runs, as the base `createIntent`/`fulfil` executor pattern); **C2 and A1 have one half implemented and one half inexpressible on chain; A2 is external.** **No compound runs end-to-end in the repo.**

**The single most interesting NEW race:** **C1's liability-reassignment race** (P6-2) — atomic AR-10 only decides *admit vs deny*; C1 turns the transfer-then-pay race into a reassignment of *who bears the toll cost*. *(Runner-up: C3's split-brain platoon — composing N independent freshness-caches yields a non-uniform revocation-visibility window and transient inconsistent platoon membership, a multi-party freshness divergence that is not AR-10 at all.)*

**Four mechanisms the repo CANNOT express (flagged, not papered over).** (1) **A1** — on-chain scope-bearing delegated payment: `payToll` is `ownerOf == msg.sender` only (`CVIN_NFT_DID_ERC721.sol:72`), the only on-chain delegation primitive is scope-less `validDelegate` (`IdtxExecutor.sol:123`). (2) **C2** — on-chain conjunction with an L1 recall attribute: ERC-1056 attributes are event-only (AR-1), unreadable by any contract. (3) **C4** — binding ZK admission to an owner-gated payment: `admit` is relayer-open (`ZkVinGate.sol:92-114`), `payToll` owner-only (`:72`), and `admit` emits only an event. (4) **A2** — reputation-as-state entirely: absent from the repo, deferred to ERC-8004. **A3** is partial: the base pattern runs, but the Delegate dependency kind is scope-less.

**Scenario count (SCENARIOS.md Synthesis): 13 total = 6 single (§1) + 7 compound (§2: 4 C-V2X; §3: 3 agentic).** All 13 are candidate Phase-3 v0 **W3**-tier benchmark workloads; the 6 atoms are directly runnable, the 7 compounds are workload definitions whose runnable core is their implemented atoms (a measured compound study is deferred).
