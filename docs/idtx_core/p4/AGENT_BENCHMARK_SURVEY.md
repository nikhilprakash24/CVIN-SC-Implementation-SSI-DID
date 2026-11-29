# WP 4.2 — The Agent-Identity Benchmark Landscape, and Whether It Arrives *Sooner*

**Author:** Nikhil Prakash (MASc, UBC ECE) · **Date:** 2026-11-29 · **Home:** companion paper + Ch 7 (forward-looking / future-work).
**Builds on (do not re-summarize):** `p1/BENCHMARK_GAP.md` (the five axes A1–A5, §0), `p3/BENCHMARK_V0.md` (the new-workload-class framing + the IDTx definition), `p3/BENCHMARK_PROFILES.md` (how artefacts are profiled on the five axes).
**Evidence discipline (carried from Phase 1/3).** Five-axis scoring (A1 shared workload · A2 admission/conformance rule · A3 metrics+conditions · A4 public harness · A5 independent reproduction), with the thesis's non-axis **IDTx** column (a transaction whose admissibility/effect depends on *another named identity's state*, evaluated in-transaction). Evidence tags: **[src]** read at the artefact/spec this pass · **[sec]** secondary source · **[abs]** abstract/excerpt only (flagged, not upgradable here) · **[recalled]** from training knowledge, no source fetched this pass.

> **The Phase-3 lesson, applied up front (M-discipline).** Phase 3 withdrew an "absolute absence" claim after reading ERC-3643/T-REX at source. This survey carries the same scepticism to the *agent* side and it pays off immediately: **agent-authorization benchmarks already exist in nascent form** (AUTHORIZATIONBENCH, DeputyBench, an IETF benchmark draft). The honest finding is **not** "no agent benchmark touches authorization" — some 2026 benchmarks do — but a *narrower, framed* one (§2, §3). This document does not manufacture absence.

---

## §0 — Scope and the one precision that governs everything

This WP surveys the **agent-identity / AI-agent-authorization** standards and their evaluation efforts, and asks whether an *agent-identity benchmark* (in the thesis's A1–A5 + IDTx sense) is more urgent and likely to arrive **sooner** than a human/vehicle-identity one. Two precisions set the frame:

1. **"Agent identity" splits into two different objects**, and conflating them is the easiest way to overclaim:
   - **(I) Identity-mechanism performance** — the cost/latency/throughput of *registering, resolving, delegating-to, and revoking* an agent identity, and of a transaction **gated on another agent's identity state** (the direct analogue of the thesis's IDTx workload).
   - **(II) Authorization *alignment*** — a behavioural property: does the agent (the LLM policy) *act within* the scope it was granted? This is measured by task trajectories, not by gas/latency.
   These are as distinct as the thesis's IDTx workload is from AgentHarm's refusal-rate. **The agent benchmarks that exist measure (II); almost none measure (I).** Keeping them apart is what makes the "sooner" argument calibrated rather than hype.

2. **This is EVM-adjacent but not EVM-only.** ERC-8004 is on-chain (EVM); A2A/MCP/OAuth are off-chain web protocols. The thesis's v0 is EVM-scoped (m9); the agent landscape is mostly *off-chain* with an on-chain registry layer (ERC-8004) bolted on. That mismatch is itself part of the "against" case (§3).

---

## §1 — Agent-identity standards/efforts (2024–2026): what each defines + eval-suite status

Legend for the "Defines?" columns: ✓ defines it normatively · ◐ partial / delegates to others · ✗ out of scope. "Eval/conformance suite?" is scored in the A1–A5 vocabulary where an artefact is concrete enough to score.

| Effort (year) | Identity | Delegation | Reputation | Authorization | Eval / conformance suite status | Tag |
|---|:--:|:--:|:--:|:--:|---|---|
| **ERC-8004 Trustless Agents** (EIP, Aug 2025; Jan-2026 spec update) | ✓ on-chain (ERC-721 NFT = `agentId`, agentURI→registration file) | ◐ (ERC-721 ownership/transfer; `agentWallet` key separation via EIP-712/ERC-1271) | ✓ on-chain Reputation Registry (signed `int128` feedback, no canonical score) | ◐ (identity/reputation/validation are *inputs* to trust; no access-control engine) | **Reference impls have unit/functional tests (`forge test`), deployed to Sepolia + multi-chain mainnet; NO performance/conformance benchmark.** A4 ✓ (public repos), A1/A2/A3-as-benchmark ✗. Validation Registry *pulled back* for TEE-community rework, not in official mainnet set. | [src] |
| **A2A (Agent2Agent)** (Google Apr 2025 → Linux Foundation Jun 2025; v1.0 12 Mar 2026, v1.0.1 May 2026) | ◐ Agent Card (`/.well-known/agent-card.json`) = capability/identity statement; Card **signing via JWS** (spec §8.4) | ✗ (delegates to external auth) | ✗ | ✗ **defines no auth scheme of its own**; declares which it *accepts* (OAuth 2.0, OIDC, mTLS) | **Has a conformance suite:** A2A TCK + A2A Inspector + Integration Testing Kit (`a2a-itk`, cross-SDK). But it is **protocol/transport conformance** (bindings, task states, Card shape), NOT identity/authz performance. | [src] |
| **MCP (Model Context Protocol)** (Anthropic, Nov 2024; → Linux Foundation / AAF) | ✗ *(not an identity layer — see precision below)* | ✗ | ✗ | ◐ adopted **OAuth 2.1 + PKCE** for server authorization (2025 updates) | No identity benchmark. Tool-access surface, not an identity registry. | [sec] |
| **OAuth token exchange — RFC 8693** (Jan 2020) | ✗ | ◐ `act` claim records actor chain ("A is an agent for B"); delegation needs `actor_token`, else impersonation | ✗ | ✓ scope-based, *one current actor* | Mature RFC; prior actors are **informational, not enforced**; no revocation linkage back to the user session. No agent-specific eval. | [sec] |
| **`draft-oauth-ai-agents-on-behalf-of-user`** (IETF I-D, -00…-02; submitted 2025-08-26, **expired 2026-02-27**) | ◐ agent token | ✓ adds `requested_agent` param + `agent-authorization_code` grant; delegated access token records user+agent+client (`act`) | ✗ | ✓ explicit user-consent + audit claims | Expired draft; **one hop only** (user→agent; agent→agent unspecified). No conformance suite. | [src] |
| **OpenID Foundation "Identity Management for Agentic AI"** (whitepaper, Oct 2025) | ◐ orientation | ◐ OBO flows, SSO/SCIM for agent lifecycle | ✗ | ◐ OAuth 2.1 best-practice agenda | Strategy/agenda document, not a protocol or suite. | [abs] |
| **ITU-T Focus Group TIDA** (Trustworthy ID for agentic AI; ToR 2025–26) | ◐ (aims to define the *identity stack*: attestation/identification/authN/authZ/delegation/discovery) | ◐ (delegation-artefact properties) | ✗ | ◐ | Standards-development ToR; **no artefact to score yet.** | [src] |
| **IETF AIMS** (AI agent identity, workload-style) + **BMWG agent-security-benchmark I-D** | ◐ | ◐ | ✗ | ◐ | The **BMWG `draft-han-bmwg-agent-security-benchmark`** is an *agent security benchmark methodology* draft incl. a **Confused-Deputy Defense** objective — see §2. | [src] |

**Readings (motivation, not claim):**

- **ERC-8004 is the closest thing to an on-chain agent-identity + reputation standard, and it is young.** Proposed Aug 2025 by authors from MetaMask, Ethereum Foundation, Google, Coinbase [sec Alchemy]; three registries — **Identity** (ERC-721, so identity is *transferable/sellable*, a stated limitation), **Reputation** (raw signed signals, deliberately *no* canonical aggregate to avoid gaming), **Validation** (generic hooks for re-execution / zkML / TEE; **currently rework-stalled**). It explicitly composes with A2A/MCP/x402: the registration file's `services[]` array advertises A2A Card URLs and MCP endpoints [src EIP-8004]. **Eval-suite status: reference implementations ship `forge` unit tests and are deployed (Sepolia Jan-2026; multi-chain mainnet for Identity+Reputation) — i.e. A4 ✓ (runnable harness) and A5-as-deployment ✓, but A1/A2/A3 *as a performance benchmark* ✗.** This is the *exact* shape of the Phase-3 ERC-3643/T-REX finding: the mechanism and a runnable harness exist; a complete A1–A5 benchmark does not.
- **A2A is precise about what it is NOT.** It is a *coordination/discovery* protocol: Agent Cards for discovery, task lifecycle, version negotiation, three bindings (JSON-RPC/gRPC/HTTP+JSON). It **defines no authentication scheme of its own** [src IC-Consult radar; a2a-protocol.org §8]. Its TCK/Inspector/`a2a-itk` are **conformance** harnesses (the A2A analogue of the W3C DID Core test suite in `BENCHMARK_PROFILES.md` Artefact 2): A2 ✓ (pass/fail), A3 ✗ (no latency/throughput/cost). Identity-relevant content is the **JWS Agent-Card signing** (§8.4), which is integrity, not authorization.
- **MCP — the precision the brief demands.** MCP is a **tool/data-access surface, not an identity layer**. It standardizes how an agent connects to tools/data; it adopted OAuth 2.1 for *server* authorization but **does not define agent identity, delegation chains, or reputation** [sec; South et al. OpenID whitepaper notes MCP "highlights the demand for clarified best practices in authN/authZ"]. Treating MCP as "agent identity" is a category error — it is the agent↔tool edge, A2A is the agent↔agent edge, ERC-8004 is the discovery/trust edge.
- **OAuth-for-agents is a live, *unfinished* standards race.** RFC 8693 gives you a nested `act` actor chain *today* but treats prior actors as informational and creates no revocation linkage; the agent-specific IETF draft that would close the user-consent gap **has already expired once** and covers only one hop; a hand-survey counts **six** I-Ds citing RFC 8693 for agent delegation, with multi-hop *enforcement* (attenuating tokens, cryptographically verifiable actor chains) still being assembled [src organicprogrammer; workos]. **None has a conformance/eval suite.** Delegation's safety property ("authority reduces, not amplifies": the OBO output is the intersection of user ∩ agent ∩ target-API rights) is asserted in prose, not measured by any benchmark.

---

## §2 — Agent benchmarks that exist, and the KEY question: do any measure identity / delegation / authorization?

**Short answer: the mainstream capability benchmarks do NOT; a small 2026 cluster of *authorization-alignment* benchmarks DOES — but they measure object (II), not the thesis's object (I).** Profiled on the five axes (where applicable) + an "object" column (Cap = capability/task-completion; Safety = harm/refusal; **AuthZ = authorization alignment**; IdPerf = identity-mechanism performance).

| Benchmark (year) | What it measures | A1 | A2 | A3 | A4 | A5 | Object | Identity/Deleg/AuthZ? | Tag |
|---|---|:--:|:--:|:--:|:--:|:--:|:--:|---|---|
| **AgentBench** (THUDM, ICLR'24) | LLM-as-agent across 8 environments (OS, DB, KG, web, games…) | ✓ | ◐ | ✓ | ✓ | ✓ | Cap | ✗ | [sec] |
| **τ-bench / τ²-bench** (Yao/Sierra, 2024) | tool-agent-user dialogue + **policy adherence**; checks final DB state vs goal; `pass^k` reliability | ✓ | ◐ | ✓ | ✓ | ✓ | Cap(+policy) | ✗ (policy ≠ identity-scoped authority) | [abs] |
| **GAIA** (Mialon et al., 2023) | general-assistant reasoning + tool use; human-easy/agent-hard | ✓ | ◐ | ✓ | ✓ | ✓ | Cap | ✗ | [sec] |
| **SWE-bench / WebArena / AppWorld / OSWorld** | code-issue resolution; web/app navigation; multi-app tool calling | ✓ | ◐ | ✓ | ✓ | ✓ | Cap | ✗ | [recalled] |
| **AgentHarm** (Andriushchenko et al., arXiv 2410.09024) | **harmfulness**: refusal rate + capability-retention on 110 (×4 aug = 440) malicious multi-step tasks, 11 harm categories | ✓ | ◐ | ✓ | ✓ | ✓ | Safety | ✗ (misuse/refusal, not authority-scope) | [src] |
| **AUTHORIZATIONBENCH** (Zhang, Li, Huang, Li; arXiv 2610.27548, Oct 2026) | **does the agent act within granted authorization scope?** 286 executable tasks, 10 domains; metric **Out-of-Authorization Rate (OAR)**; 6,864 trajectories (4 models × 2 reasoning × 3 harnesses) in an authorization-aware sandbox | ✓ | ◐ (OAR threshold is a reporting metric, not an admit gate) | ✓ (sandbox + OAR, pinned configs) | ◐ (released; new) | ✗ (single study) | **AuthZ** | **✓ — authorization alignment (object II)** | [abs, detailed] |
| **DeputyBench** (arXiv 2611.13355, Nov 2026) | **contextual safety / permission establishment** in enterprise agents; confused-deputy framing; "authorization-fact flips" | ◐ | ◐ | ◐ | ◐ | ✗ | AuthZ/Safety | **◐ — permission-establishment, object II** | [abs] |
| **IETF `draft-han-bmwg-agent-security-benchmark-00`** | agent security benchmark *methodology*; incl. **Confused-Deputy Defense** objective | ◐ | ◐ | ◐ | ✗ | ✗ | AuthZ/Safety | **◐ — methodology, not a run** | [src] |
| **AgentDID** (Xu et al., ICDCS 2026) | DID+VC identity authN + execution-state verification for agents; **throughput** experiments with concurrent agents | ◐ | ✗ | ✓ | ◐ | ✗ | **IdPerf** | **◐ — identity-mechanism *performance* (object I), single study** | [abs] |
| **AIP / IBCTs** (Prakash, arXiv 2603.24775) | verifiable delegation across MCP/A2A; latency/overhead micro-measurements + 600-attack adversarial eval | ◐ | ✗ | ✓ | ✓ | ✗ | **IdPerf+AuthZ** | **◐ — delegation-mechanism performance (object I), single study** | [abs] |

**The calibrated answer to the KEY question (do any measure identity/delegation/authorization?):**

1. **The *mainstream* agent benchmarks measure capability or harm, not identity/authority.** AgentBench, τ-bench, GAIA, SWE-bench, WebArena, AppWorld, AgentHarm — none scores whether an action was *within the agent's delegated authority* or gated on another identity's state. τ-bench's "policy adherence" is the nearest, but it is domain-business-rule compliance, not identity-scoped authorization. **This part of the gap is real.**

2. **BUT a genuine 2026 cluster of *authorization* benchmarks now exists — and I will not hide it.** **AUTHORIZATIONBENCH** (Zhang et al.) is the sharpest: it is explicitly "benchmarking LLM agent *authorization* alignment", with a purpose-built metric (OAR) and the headline that **"task completion does not imply authorization"** (agents acted out of authorization in 19.2% of 6,864 trajectories; benign pressures 23.5% > malicious injections 17.6%, p=0.002) [abs]. **DeputyBench** and the **IETF BMWG draft** independently target confused-deputy / permission-establishment. So the honest statement is: *authorization-alignment* evaluation for agents is **nascent-but-real** (three artefacts in ~2 months of late 2026), not absent.

3. **The thesis's *own* object — identity-mechanism performance (object I, the IDTx analogue) — is barely measured.** Only **AgentDID** and **AIP/IBCTs** report latency/throughput/overhead of an identity-or-delegation *mechanism*, and each is a **single self-authored study** (A2 ✗, A5 ✗) — the exact profile of Satybaldy26/Frutuoso26 in `BENCHMARK_PROFILES.md`. **No shared, admission-gated, independently-reproduced benchmark measures the cost of an agent-identity-gated transaction across implementations.** This is the defensible residual — and it mirrors the thesis's human/vehicle-SSI residual one-to-one.

**Net for §2 (framed exactly, no absence manufactured):** *Agent benchmarks that measure authorization alignment (object II) now exist and are multiplying (AUTHORIZATIONBENCH, DeputyBench, BMWG draft). What does not yet exist is a complete A1–A5 benchmark for agent-identity-mechanism performance (object I) — registration/resolution/delegation-verification/revocation cost, and transactions gated on another agent's identity state — reproduced by a non-author.* That residual is the agent-side analogue of the thesis's gap.

---

## §3 — The "sooner" argument: evidence FOR, the steel-manned AGAINST, and a calibrated verdict

**Claim under test:** *an agent-identity benchmark is likely to arrive sooner (and is more urgent) than a mature human/vehicle-SSI identity benchmark.* The pace-of-AI argument is easy to overstate; what follows weighs it.

### 3a. Evidence FOR "sooner" (each tied to a dated artefact, not vibes)

1. **Raw standards velocity, measured in months not years.** ERC-8004 went proposal (Aug 2025) → Jan-2026 spec update → Sepolia + multi-chain mainnet deployment inside ~12 months [src]. A2A went Google-announce (Apr 2025) → Linux Foundation (Jun 2025) → **v1.0 stable (12 Mar 2026)** with a cross-SDK conformance kit and 150+ orgs, six SDK languages, 22k GitHub stars inside ~12 months [src LF]. For comparison, the W3C DID Core / VC stack and eIDAS/EUDI took **the better part of a decade** to reach comparable consolidation (`BENCHMARK_PROFILES.md` Artefacts 2, 4). Standards *and their conformance suites* are being produced on an AI-industry clock.
2. **Commercial pressure is already concrete, not speculative.** Agentic commerce / agent payments (x402, embedded in ERC-8004's registration file and reputation receipts [src]) create a direct economic incentive to be able to *verify who an agent is and what it may spend* — the same force that produced RWA transfer-hooks at multi-billion-dollar scale on the human/asset side (Phase-3 F1). An agent that transacts needs authority bounds *now*.
3. **The evaluation gap is being named and filled by multiple independent groups simultaneously.** Three authorization benchmarks (AUTHORIZATIONBENCH, DeputyBench, the BMWG I-D) plus a dense 2026 scholarly cluster (South et al. authenticated delegation, 179 cites [abs]; OpenID Foundation whitepaper; Otsuka et al. gap analysis; Surapani et al. architecture review of 89 sources) appeared within ~12 months. A benchmark tends to follow once the community agrees on *what to measure*; that convergence is visibly underway.
4. **The regulatory/privacy drag that slows human eID is largely absent.** Human/vehicle identity benchmarks sit behind GDPR, eIDAS certification, selective-disclosure/unlinkability requirements, and national-deployment politics (the eIDAS/EUDI A5-provisional story, `BENCHMARK_V0.md`). Agents are **non-human identities** — Otsuka et al. report enterprise NHIs already outnumber humans ~144:1 [abs] — with (today) **no liability framework and no privacy-of-the-data-subject brake** on measuring them. Less drag ⇒ faster iteration.

### 3b. The steel-manned AGAINST (the case that an agent benchmark is *not* obviously sooner)

1. **Agent identity is *newer and less mature*, so its definitions are still unstable.** Otsuka et al. (arXiv 2604.23280) is blunt: evaluating current standards against agent requirements, **"none adequately address"** governing non-deterministic, boundary-crossing entities, and they name **five *structural* gaps** (semantic-intent verification, recursive-delegation accountability, agent-identity integrity, governance enforcement, operational sustainability) that **"more engineering effort alone will not close"** [abs]. You cannot benchmark what you cannot yet define; the human-SSI stack, for all its drag, has a *settled* object (DID/VC) to measure. The agent stack does not — its central agent-specific delegation draft **expired** (§1), and multi-hop enforcement is unsolved.
2. **No deployment base of the *gated* workload.** Human/vehicle SSI has shipped, measured artefacts (Satybaldy26 over 3 live ledgers; EUDI LSPs; on-chain RWA hooks at scale). The agent-identity *mechanism-performance* layer is single-study prototypes (AgentDID, AIP) with no production corpus to benchmark against — the A5 "no independent reproduction" problem is *worse* on the agent side, because there is less deployed reality to reproduce.
3. **The agent benchmarks that exist measure a *different, easier* object.** AUTHORIZATIONBENCH et al. measure *behavioural alignment of an LLM policy* in a synthetic sandbox (its authors stress the 19.2% is "**not a prevalence estimate for deployed agents**", principals are simulated, runs short [abs]). That is valuable but it is **not** an identity-mechanism performance benchmark, and it rides on LLM-eval tooling (`inspect_ai`, trajectory judging) that already existed. The genuinely novel object (object I) is *not* the one being rapidly benchmarked — so "benchmarks are appearing fast" partly measures the easy thing.
4. **Churn risk cuts against durability.** A benchmark's worth is reuse; ERC-8004's Validation Registry is mid-rework, A2A had 16 breaking changes at v1.0, the OAuth-agent draft expired. A benchmark pinned to a target this volatile risks obsolescence before independent reproduction (A5) — the opposite of "sooner to *maturity*."

### 3c. Calibrated verdict

**Split the claim, because the two halves have different answers.**

- **"More urgent": YES, with high confidence.** The commercial/security pressure (agent payments, confused-deputy at machine speed, NHIs outnumbering humans) is real and present, and the absence of a liability/privacy framework makes the *risk* acute. Urgency is well-evidenced.
- **"Arrives sooner": QUALIFIED YES — but only for *authorization-alignment* (object II), and NOT clearly for the thesis's *identity-mechanism-performance* object (object I).** The strongest *for* evidence (standards velocity, three benchmarks in late 2026, no regulatory drag) is **real and dated**, and it genuinely outpaces the decade-long human-eID cadence. But the **single strongest counter-argument** — *that the agent-identity object is still structurally undefined (Otsuka et al.'s "five gaps that engineering alone will not close", the expired delegation draft, the mid-rework Validation Registry)* — means the part of the benchmark that would be the agent analogue of the thesis's IDTx workload (object I) has **less settled ground than the human-SSI stack it is being raced against**. A thing can be benchmarked fast *and badly* if its definition is unstable; "sooner to a leaderboard" is not "sooner to a *mature* A1–A5 benchmark."

> **Verdict, stated for Ch 7 (no hype):** An agent-*authorization* benchmark is **already arriving** and is more urgent than a human/vehicle one — that is evidenced, not projected. But a *complete, reproduced, identity-mechanism-performance* benchmark for agents (the true analogue of this thesis's IDTx workload) faces the **same A2/A5 maturity failures as the human-SSI artefacts, on top of an unsettled definition of what agent identity even is** — so its arrival *as a mature benchmark* is plausibly **contemporaneous with, not clearly ahead of**, the human/vehicle one. The defensible forward-looking claim is: *the agent side will likely reach a shared authorization-alignment benchmark first and fastest, precisely because that object is already defined and drag-free; the identity-gated-transaction performance benchmark — the thesis's contribution translated to agents — remains open on both the human and agent sides, which is exactly why the thesis's workload class generalizes.*

---

## §4 — What an agent-identity benchmark would need *beyond* the Phase-3 v0

The Phase-3 v0 (`BENCHMARK_V0.md`) is W1 lifecycle + W2 composition + W3 IDTx-classes over EVM substrates, with A2/A5 open. Translating it to agents is **not** a re-skin; the agent setting adds state that the human/vehicle IDTx workload does not have. Four additions, each tied to an axis:

1. **Reputation state as a first-class workload input (new, agent-specific).** ERC-8004's Reputation Registry makes an agent's admissibility a function of *accumulated feedback history*, not just a static allowlist bit. A benchmark must measure the cost of **reading/aggregating reputation at decision time** (ERC-8004's `getSummary` requires client addresses to resist Sybil, i.e. the read is non-trivial) and the staleness of that read — the agent analogue of the thesis's k−1 freshness bound (A3). *No human-SSI artefact has this; it is genuinely new to the agent setting.*
2. **Delegation-chain verification as the gated operation (generalizes IDTx).** The thesis's IDTx gates on *one* other named identity (receiver-allowlist). The agent IDTx gates on a **chain**: user → orchestrator-agent → sub-agent → tool, with each hop's authority the *intersection* of the prior (RFC 8693 `act`, AIP/IBCT attenuation). The W3 workload must include **multi-hop delegation verification** — verify the whole `act` chain / attenuated-token chain in-transaction — and measure its cost as chain depth grows (a scalability sweep, A3). AUTHORIZATIONBENCH's OAR is the *alignment* complement; the *mechanism-cost* side is unmeasured.
3. **Revocation-mid-task as a workload, not a setup step (new dynamic condition).** Human-SSI benchmarks revoke, then measure. Agents run long autonomous tasks, so the sharp case is **revocation of the delegation *while the task is in flight*** — does the next tool call fail-closed, and at what latency/ordering cost? This is the agent form of the thesis's mempool ordering-race (AR-10) and the "no revocation linkage back to the user session" gap RFC 8693 leaves open. It belongs in W3 as a **measured condition** (A3), with an admission rule that *rejects* a substrate whose in-flight revocation is not enforced before the next privileged action (a genuine A2 reject condition, which v0 still lacks).
4. **An external anchor + harness that already exists (A4/A6 discipline).** To avoid a bespoke rubric (the Phase-3 M4/M6 lesson), the agent benchmark should anchor its admission predicate to **ERC-8004's `isVerified`-style identity resolution + Reputation `getSummary`** (the on-chain analogue of ERC-3643's `isVerified`/`canTransfer`) and/or **A2A Agent-Card JWS verification**, and host the workload on an existing harness (A2A's `a2a-itk`, or a Caliper-style EVM harness for the ERC-8004 registries) rather than inventing one. As on the human side, **the harness problem is largely solved; the contribution would be the workload** — the agent IDTx taxonomy (reputation-gated + delegation-chain-gated + revocation-mid-task) packaged as a measurable class.

**Milestone translation.** Agent-v0 = W1 agent-lifecycle (register/resolve/delegate/revoke on ERC-8004) + W3 agent-IDTx (reputation-gated + delegation-chain + revocation-mid-task), A1/A3/A4-partial, **A2 and A5 open** — i.e. the *same* honest status the human v0 holds. The agent benchmark does not start more mature; it starts with *more workload dimensions* and *less definitional stability*, which is the §3 verdict restated as a build plan.

---

## §5 — Headline (for Ch 7 / companion)

Reading the agent landscape rather than assuming it **repeats the Phase-3 pattern**: the mechanism (ERC-8004 on-chain identity+reputation; A2A discovery+signing; OAuth/RFC-8693 delegation) **exists and ships fast**, and — the finding that must not be suppressed — **authorization-alignment benchmarks already exist** (AUTHORIZATIONBENCH, DeputyBench, the IETF BMWG draft, all late-2026). What does **not** exist, on either the human or the agent side, is a **complete A1–A5, independently reproduced benchmark of identity-mechanism *performance* and identity-*gated* transactions** — the thesis's IDTx workload class. The calibrated forward claim for Ch 7: **an agent-identity benchmark is more urgent, and its *authorization-alignment* half is arriving sooner and drag-free; but its *identity-gated-transaction performance* half — the direct analogue of this thesis's contribution — is open on both sides and blocked less by engineering than by an unsettled definition of agent identity (Otsuka et al.'s five structural gaps). The thesis's workload class is therefore the right abstraction for both: it is what neither the human nor the agent benchmark yet packages.**

---

## §6 — Sources read / examined this pass (count and provenance)

**Count: 35 distinct sources examined this pass** (read at source / scraped / full-abstract via Consensus & alphaXiv & Firecrawl). Read at source [src]: 9. Detailed abstract/excerpt [abs]: 20. Secondary [sec]: 5. Recalled, no fetch [recalled]: 1.

**Standards / protocols / drafts**
1. [src] EIP-8004 *Trustless Agents*, eips.ethereum.org/EIPS/eip-8004 (Identity/Reputation/Validation registries; registration file; `transfer`-adjacent semantics).
2. [src] `erc-8004/erc-8004` + `chaoschain/trustless-agents-erc-ri` GitHub (reference impls; **Jan-2026 Sepolia deployment**, `forge test`).
3. [sec] Alchemy "What is ERC-8004?" (authors, Aug-2025 proposal, Validation Registry pulled from mainnet set).
4. [sec] Monad / Polygon / 0G ERC-8004 docs (deployment status, relation to A2A/MCP/x402).
5. [src] A2A Protocol Specification, a2a-protocol.org/latest (Agent Card, §8.4 JWS signing, bindings, version negotiation).
6. [src] Linux Foundation press — A2A launch (23 Jun 2025) and A2A first-year/150-orgs (9 Apr 2026).
7. [src] testmuai / aaif.io — A2A **v1.0 (12 Mar 2026)**, v1.0.1, TCK + Inspector + `a2a-itk` conformance kit.
8. [src] IC-Consult Digital Identity Technology Radar — "A2A defines no authentication scheme of its own" (OAuth2/OIDC/mTLS).
9. [abs] Habler et al. 2025, *Building a Secure Agentic AI Application Leveraging A2A* (arXiv 2504.16902).
10. [src] IETF `draft-oauth-ai-agents-on-behalf-of-user` -00/-02 (expired 2026-02-27; `requested_agent`, agent grant, `act` claim).
11. [sec] RFC 8693 OAuth Token Exchange (via workos/mojoauth/akeyless/ory analyses) — `act` chain, delegation vs impersonation, no revocation linkage.
12. [src] organicprogrammer hand-survey of 6 IETF agent-delegation I-Ds citing RFC 8693.
13. [src] ITU-T Focus Group TIDA Terms of Reference (identity stack for agentic AI).
14. [sec] Aembit on IETF AIMS; CSA "Agentic AI IAM: A New Approach"; nhimg/OWASP Top-10-for-Agentic-Apps (ASI03, LLM06 Excessive Agency).

**Agent benchmarks**
15. [sec] AgentBench (THUDM, ICLR'24) via repo + benchmarkingagents.com.
16. [abs] τ-bench (Yao et al., arXiv 2406.12045) + τ²-bench / ττ-Bench (alphaXiv 2609.04611).
17. [sec] GAIA; [recalled] SWE-bench / WebArena / AppWorld / OSWorld.
18. [src/abs] **AgentHarm** (Andriushchenko et al., arXiv 2410.09024) — harmfulness/refusal + capability.
19. [abs, detailed] **AUTHORIZATIONBENCH** (Zhang, Li, Huang, Li, arXiv 2610.27548) — 286 tasks, OAR, 6,864 trajectories; "task completion does not imply authorization."
20. [abs] **DeputyBench** (arXiv 2611.13355) — enterprise contextual safety / confused-deputy.
21. [src] IETF `draft-han-bmwg-agent-security-benchmark-00` — Confused-Deputy Defense objective.
22. [abs] Farooq 2026, *Evaluating and regulating agentic AI: benchmarks, metrics, regulation* (ScienceDirect S1566253526003246).
23. [sec] prefactor.tech / agentic-design.ai / machinelearningmastery agent-benchmark surveys.

**Scholarly — agent identity / authorization**
24. [abs, detailed] South et al. 2025, *Authenticated Delegation and Authorized AI Agents* (arXiv 2501.09674, 179 cites) — OAuth2/OIDC + agent credentials; authN/authZ/auditability distinction.
25. [abs, detailed] South et al. 2025 (OpenID Foundation), *Identity Management for Agentic AI* (arXiv 2510.25819) — OAuth 2.1/PKCE, MCP authZ gaps.
26. [abs, detailed] Otsuka, Toyoda, Leung 2026, *AI Identity: Standards, Gaps, and Research Directions* (arXiv 2604.23280) — **five structural gaps; "none adequately address."**
27. [abs] Surapani et al. 2026, *Authorization Architectures for Tool-Using AI Agents* (SSRN) — 89-source review, principal hierarchy, PEP enforcement gap.
28. [abs] Llambí-Morillas & Fernández 2026, *Cryptographically Verifiable Agent Authorization* (Frontiers in CS) — CVA relation, zk-SNARK PoC.
29. [abs] Prakash 2026, *AIP: Agent Identity Protocol* (arXiv 2603.24775) — IBCTs, latency micro-measurements, 600-attack adversarial eval.
30. [abs] Madhira 2026, *Digital Identity for Agentic Systems: Portable Authorization Standard* (arXiv 2605.11487).
31. [abs] Xu et al. 2026, *AgentDID* (ICDCS 2026) — DID+VC agent identity + state verification, throughput eval.
32. [abs] *Behavioral Governance for Autonomous AI Agents (AgentBound)* (arXiv 2606.30970).

**Industry / practitioner (used only for dated facts, not scored)**
33. [sec] Auth0 / permit.io / aurascape — confused-deputy-in-agents framing.
34. [sec] loginradius / cequence / sweet.security / IBM — agentic-IAM maturity matrices (delegation chain, scoped tokens).
35. [sec] matthewswong / scalekit — Microsoft Entra Agent ID, OAuth-for-agents production patterns.

**Still abstract-only / not upgraded (flagged):** AUTHORIZATIONBENCH, DeputyBench, AgentDID, AIP, and the scholarly cluster are **[abs]** (read via alphaXiv/Consensus/Firecrawl excerpts, not full text this pass); the full-text reads — especially AUTHORIZATIONBENCH's admission/metric detail and AgentDID's throughput conditions — are the obvious next-pass upgrade, exactly as Frutuoso26 was the headline upgrade in Phase 3.
