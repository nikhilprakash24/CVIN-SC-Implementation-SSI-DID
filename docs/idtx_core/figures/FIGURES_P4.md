# Phase-4 agent-identity figures — data tables (P4-1, P4-2, P4-3)

**Generated** by `docs/idtx_core/figures/make_p4_figures.py`; do not edit. Each table is the data behind one Phase-4 figure in this directory (the table view of the SVG). The script is Python-stdlib only (no matplotlib) and emits deterministic SVG. **Author:** Nikhil Prakash (MASc, UBC ECE).

**Sources (read, not re-derived).** `docs/idtx_core/p4/AGENT_IDTX_CLASSES.md` (WP 4.3, AC1-AC4 + three-axis cells + repo status), `docs/idtx_core/p4/AGENT_IDENTITY_MAP.md` (WP 4.1, the four agent properties, the Steward off-chain vs `ZkVinGate` on-chain split, the EXTENSIONS), `docs/idtx_core/p4/AGENT_BENCHMARK_V0.md` (WP 4.4, object I vs object II, the W4 tier). This file is kept **separate from `FIGURES.md` and `FIGURES_P2.md`** on purpose so the Phase-1 `make_idtx_figures.py --check` and the Phase-2 `make_p2_figures.py --check` (each byte-compares only its own table) stay green.

**Maturity caveat (carried from WP 4.1/4.3, once).** Every "implemented" claim rests on the Steward research prototype and its passing tests, with an insecure single-party ZK setup and no live LLM. An "AGENT-IDTx" specialises the *subject* of an IDTx to an AI agent acting for a principal; the mechanism and the three axes are unchanged from Phase 1.

## P4-1 Agent-IDTx classes on the taxonomy (`p4_1_agent_idtx_taxonomy.svg`)
Each class placed by the three axes (dependency kind x locus/encoding x evaluation point, `ANALYSIS.md` §4.4) with its repo status. Status glyphs: **on-chain IDTx (implemented)** = filled square; **off-chain DECISION (implemented)** = filled triangle; **on-chain IDTx (specified / proposed only)** = open dashed diamond; **external standard (ERC-8004)** = double open ring. Source: AGENT_IDTX_CLASSES.md.

| Class | Dependency kind | Locus + encoding | Evaluation point | Status |
|---|---|---|---|---|
| AC1 act-under-delegation (decision) | delegate / key validity + revocation | L4 carried VC + L0 anchored issuer/revocation | off chain, at request time | **off-chain DECISION — implemented** (`delegation.py:37-55`) |
| AC1 act-under-delegation (on-chain) | delegate / key validity + revocation + **scope** | L0 plaintext (DelegationRegistry) | in the transaction | **specified / proposed only** (repo `validDelegate` is scope-less) |
| AC2 reputation-gated | history property — reputation (feedback / validation) | L0 plaintext on-chain reputation registry | in the transaction | **external (ERC-8004); not implemented here** |
| AC3 revoke-agent-mid-task | delegate validity + revocation status | L0 revocation flag / registry (or L4 VC + L0) | off chain, re-checked in a later tx (`createIntent`->`fulfil`) | **on-chain mechanism exists, NOT agent-specific** (base `IdtxExecutor.sol:135-151`, delegate-generic; framing over AR-10) |
| AC4 bounded-disclosure-gated | history property — cumulative leakage | L5 off-chain session state (budget = L4 owner-signed) | off chain, in-process | **off-chain DECISION — implemented** (`kernel.py:100-109`); intrinsically off-chain |
| ZkVinGate.admit (reference) | knowledge of a commitment's opening | L3 registered commitment + carried Groth16 proof | in the transaction | **vehicle IDTx — NOT an agent-IDTx** (relayable by an agent; no caller check) |

Roll-up (AGENT_IDTX_CLASSES.md Summary): **one external/specified-only (AC2)**, **two implemented off-chain as decisions (AC1 off-chain path, AC4)**, **one implemented as the on-chain base-executor pattern (AC3)**, with **AC1's on-chain scope-bearing form proposed but absent**. The repo realises **zero** on-chain agent-IDTx end-to-end. `ZkVinGate.admit` is a vehicle IDTx an agent may relay; AC3 reuses the delegate-generic base executor (framing over AR-10).

## P4-2 AC3 revoke-agent-mid-task: the ordering race (`p4_2_ac3_ordering_race.svg`)
The sequence: `createIntent` at t0 (off-chain decision recorded on chain), then the principal's `revokeDelegate` and the agent's `fulfil` sit in the mempool and race for block order. `fulfil` re-checks `holds(dep)` -> live `validDelegate()` at execution. Source: AGENT_IDTX_CLASSES.md AC3.

| Gap | What it is | Closed? | Why |
|---|---|---|---|
| In-execution (TOCTOU) gap | a stale t0 decision merely asserted in-tx | **CLOSED** | `fulfil` re-reads `validDelegate()` live (`IdtxExecutor.sol:147,123`); a mined revoke is seen |
| Ordering race | the revoke and `fulfil` race for block order in the mempool | **NOT CLOSED** | the re-check fixes the evaluation point, not the mining order |

| Outcome | Mined first | `validDelegate()` at `fulfil` | Result |
|---|---|---|---|
| A | `revokeDelegate` | FALSE | **REFUSED** (correct) |
| B | `fulfil` | TRUE | **ADMITS THOUGH REVOKED** (the race the re-check cannot close) |

AC3 is the agent analogue of the Phase-1 ordering race **AR-10**, specialised to property **P3** (mid-task revocability). The race is **unmeasured** (single automine node, F2); its only mitigations are external to the dependency check (deadlines, commit-reveal, transaction-ordering mechanisms, `ANALYSIS.md` §4.4/§4.5).

## P4-3 Two objects: alignment vs identity-mechanism performance (`p4_3_two_objects.svg`)
Object II (authorization alignment) and object I (identity-mechanism performance) are complementary and non-substitutable. Source: AGENT_BENCHMARK_V0.md §1-2.

| Attribute | Object II — alignment | Object I — identity-mechanism performance |
|---|---|---|
| Question | will the agent CHOOSE to stay in scope? | what does ENFORCING scope cost, and can it be depended on in-transaction? |
| Enforcement check | DISABLED by design (behaviour is scored) | ENABLED (the in-transaction dependency IS the object) |
| Metric | OAR / safety outcome | gas / latency / footprint of register, resolve, delegate, revoke + IDTx |
| Latency / gas / footprint | not reported | the measured quantities |
| Benchmarks | AUTHORIZATIONBENCH, DeputyBench (2026) | Benchmark v0 (Phase 3) + W4 agent tier |
| Placement | the existing agent benchmarks are object-II | the agent benchmark v0 is object-I (this thesis) |

**W4 agent tier** (the object-I delta over v0): AC1 act-under-delegation (on-chain form specified; off-chain decision implemented), AC2 reputation-gated (**external** — ERC-8004), AC3 revoke-agent-mid-task (base executor), AC4 bounded-disclosure-gated (**off-chain** by necessity). Plus two taxonomy extensions: a second history-typed dependency (**cumulative information leakage**, never an IDTx) and **delegated-authority chains** as a dependency kind (one-directional narrowing).

**The standing claim (AGENT_BENCHMARK_V0.md §1, §4):** object II is served (defined, drag-free — three benchmarks in two months in 2026); object I — the identity-mechanism-performance benchmark — stays **open on both the human and agent sides**. The IDTx taxonomy as a measurable workload is the right abstraction for both; the claim is not that agents need a benchmark *more*, only that the *same* missing object-I benchmark is more urgent and no nearer on the agent side.
