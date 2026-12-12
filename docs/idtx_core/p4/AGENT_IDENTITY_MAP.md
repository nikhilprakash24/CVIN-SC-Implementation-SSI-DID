# WP 4.1 — Agent Identity Mapped onto the Phase-1 Function Set

**Home:** companion to SP-9 / SP-10 and thesis Chapter 7 (contribution / future work).
**Produced:** 2026-11-29 (Phase 4, WP 4.1).
**Grounds in this repo's own agent code:** `5_zkp-agent-identity/steward/*.py`, `5_zkp-agent-identity/contracts/ZkVinGate.sol`, `docs/zkp/REPORT_C_AGENT_WRAPPED_IDENTITY.md`.
**Builds on:** the function set (`docs/idtx_core/p1/THESIS_DRAFT.md` §3.x.2, `docs/idtx_core/p1/FUNCTION_MAP.md`) and the IDTx definition and three-axis taxonomy (`docs/phase2/focus/F1_onchain_storage_idtx/ANALYSIS.md` §4).
**External standard verified at source:** ERC-8004 *Trustless Agents* (Draft), `https://eips.ethereum.org/EIPS/eip-8004`, fetched 2026-11-29.

**Tags.** `[src]` = read from this repo's code/docs or from the EIP at source; `[sec]` = secondary literature; `[recalled]` = from memory, to be checked. The function set is a **capability surface for comparison, not a proven-minimal set** (`THESIS_DRAFT.md` §3.x.2, examiner obj. 1) `[src]`.

**Maturity caveat, stated once up front.** The Steward is a **research prototype on one host, not a deployed product**; its adaptive responder is a **tabular Q-learner trained in simulation** on seeded synthetic verifiers; its ZK keys come from an **insecure single-party setup**; and **no live language model was exercised** (`REPORT_C` §12, `learner.py:1-12`, `ZkVinGate.sol:23`) `[src]`. Nothing below should be read as a claim of production maturity. Where a property is "met", it is met *by a passing test on the prototype*, named inline.

---

## 1. What is distinct about agent identity

Phases 1–3 identify **vehicles and humans**: a subject that *is* something and holds its own keys. An **agent identity** is a subject that *acts for* something else. Four properties follow, each stated as a property and grounded in the Steward code that implements it (or in the EIP where the repo defers to it).

### P1 — Delegated authority: the agent acts FOR a principal, and a verifier can check the chain owner → agent → act
Unlike a vehicle DID (self-owned: "every addr self-owned", `FUNCTION_MAP.md` F:createDID `[src]`), the agent's authority is *derived*. The Steward holds its own `did:ethr` (`delegation.py:24` `agent_did`) **plus** an `AgentDelegationCredential` — a W3C VC issued by the owner's DID through the Phase-1 VC layer, naming the agent, its scope and the hash of the policy it enforces (`delegation.py:21,28-34`) `[src]`. Verification walks the chain explicitly: the credential is owner-issued, unexpired, unrevoked, names *this* agent, carries the *required scope*, and the presentation is signed *now* by the delegated key (`delegation.py:37-55`) `[src]`. The negative cases — wrong scope, impostor key, revoked credential — are asserted in `test_agent_presents_its_own_delegated_identity` (`tests/test_steward.py:171`) `[src]`. **This is the defining property; it has no analogue in the vehicle/human function set, where authority is self-held.**

### P2 — Bounded scope and TTL: authority is a narrow, expiring envelope, not a role
A vehicle identity persists for the vehicle's life; an agent's authority is deliberately *small and time-boxed*. Two independent bounds exist in the code:
- **Delegation scope + expiry** on the credential itself: `scope` (a list) and `validity_days` default 90 (`delegation.py:28-34`), checked by `required_scope not in subj.get("scope", [])` (`delegation.py:49`) `[src]`.
- **Policy as the authority envelope**: the kernel will authorise *only* what the owner's signed policy permits, and the schema **has no `reveal` operation at all** — "there is no operation that returns a raw attribute value" (`kernel.py:9-10`, `validate_request` rejects unknown predicates `kernel.py:45`) `[src]`. Scope is further bounded *quantitatively* by a leakage budget in bits (`policy.py:43-53` `LIMIT_SCHEMA`; enforced `kernel.py:100-109`) `[src]` — an agent-specific bound with no counterpart in a credential-presentation model.

### P3 — Revocability mid-task: the principal can stop the agent at any time, and loosening is one-directional
A credential can be revoked through the issuer's registry (`delegation.py:40` passes `revocation_registry` to the verifier) `[src]`. More sharply, **by construction any adopted draft must pass a monotone-narrowing check**: a policy drafted by a language model is adopted *only if* `is_narrower_or_equal` holds against the owner-signed policy; widening requires a fresh owner signature (`policy.py:155-182`, `agent.py:56-63` `propose_policy`) `[src]`. "The owner remains the only party who can loosen them" (`REPORT_C` §6) `[src]`. The guarantee is **argued, not exhaustively tested** — it rests on the construction plus the handful of cases in `tests/test_steward.py`, with no property-based/adversarial soundness test and **no live model in the loop** `[src]`. As stated the containment property is specific to a *delegated, semi-autonomous* principal: a vehicle cannot silently expand its own rights because it has no autonomy to contain.

### P4 — Non-human key custody: keys are held by software that must not expose them, because a model reads untrusted text beside them
A human holds keys in a wallet; an agent's keys sit *inside the acting software*, next to a component (optionally an LLM) that reads attacker-controlled text. The repo's answer is the **sealed Vault**: secrets go in, proofs and signatures come out, values never do — `__values`/`__r` are name-mangled, `__repr__` is redacted, and **there is no getter for a value** (`vault.py:1-6,24-27,33-49`) `[src]`, asserted by `test_vault_never_shows_a_value` (`tests/test_steward.py:120`) `[src]`. The architecture keeps the model off the decision path entirely: only the deterministic kernel may authorise, and it reads *structured fields only* (`REPORT_C` §5 component table; `kernel.py:1-10`) `[src]`, following the dual-LLM / CaMeL / shield literature `[sec]` (`REPORT_C` §5). Non-human custody is thus not just "a key in a file" but *custody under adversarial co-tenancy*, which the human/vehicle model never had to solve.

**(Companion property, reputation-as-identity-state — see §2 EXT-3.)** Phases 1–3 treat identity state as keys + attributes + credential status. Agent identity adds a *new kind of state*: accumulated reputation (feedback, validation outcomes). ERC-8004 makes this first-class in a **Reputation Registry** and **Validation Registry** `[src, EIP]`. The repo does **not** implement reputation state (the Steward's "state" is disclosure memory and an audit log, not a score); this is named as a gap in §2 and §4.

---

## 2. The function set applied to agents

The Phase-1 set is **Set A (identity & keys) + Set B (credentials) + optional relayed op** — a capability surface, not a minimal set (`THESIS_DRAFT.md` §3.x.2) `[src]`. For each function: the **agent-identity analogue**, and whether **ERC-8004**, the **Steward**, or the **delegation-credential layer** provides it, with `Native / Composed / Absent / n-a` and a `file:line` or EIP-section cite.

Legend: **Native** = a dedicated primitive; **Composed** = built from a more general primitive or another layer; **Absent** = not provided though it would apply; **n-a** = not applicable to this provider.

### Set A — identity and keys

| # | Function | Agent analogue | ERC-8004 | Steward / delegation | Cite |
|---|---|---|---|---|---|
| A1 | create identity (`createDID`) | mint the agent's own identifier | **Native** — `register()` mints an ERC-721 `agentId` + `agentURI` | **Composed** — agent `did:ethr` derived from its key | EIP §Identity Registry `[src]`; `delegation.py:24` `[src]` |
| A2 | resolve | identifier → agent's current descriptor / policy | **Native** — token → `agentURI` registration file; `getMetadata` | **Composed** — VC subject carries role, scope, `policyHash` | EIP §Identity Registry `[src]`; `delegation.py:32-34` `[src]` |
| A3 | rotate controller (`changeOwner`) | move control of the agent | **Composed** — ERC-721 `transferFrom`; transfer clears `agentWallet` | **n-a** (prototype: owner key fixed per Steward; owner rotation is the Phase-1 ERC-1056 path) | EIP §Identity Registry `[src]`; `FUNCTION_MAP.md` F:changeOwner `[src]` |
| A4 | add / revoke delegate | **the core agent operation**: principal grants/withdraws the agent a bounded sub-authority | **Composed/weak** — only ERC-721 *operator* management; **no scope, no expiry** | **Native (this layer's purpose)** — `issue_delegation(scope, policy_hash, validity_days)`; revoke via issuer registry | EIP "Delegation … no scope or expiry model" `[src]`; `delegation.py:28-34,40` `[src]` |
| A5 | set / revoke attribute | write/clear agent descriptor state (incl. its enforced policy hash) | **Native** — `setMetadata`/`getMetadata`, `setAgentURI` | **Composed** — adopt a new signed policy; memory survives the change | EIP §Identity Registry `[src]`; `agent.py:65-78` `_adopt` `[src]` |
| A6 | execute (agent proxy) | the agent *acts as / for* the identity | **Composed** — operator may act (update URI, request validation); no general `execute` | **Composed** — the Steward's act is a *proof* bound to verifier+nonce, not an arbitrary call; on-chain `admit` is **callable by anyone — admissibility rests on the proof, not on caller identity** (no `msg.sender` check, `ZkVinGate.sol:14`) | EIP §Identity/Validation `[src]`; `agent.py:98-110`, `ZkVinGate.sol:11,14,92` `[src]` |
| A7 | deactivate | end the agent's authority | **Absent** — registration file has `"active": true` but **no function to change/enforce it** | **Composed** — let the delegation credential expire or revoke it | EIP ("no function or procedure") `[src]`; `delegation.py:33,40` `[src]` |

### Set B — credentials

| # | Function | Agent analogue | ERC-8004 | Steward / delegation | Cite |
|---|---|---|---|---|---|
| B1 | issue credential | owner issues the agent its delegation VC | **n-a** (ERC-8004 issues no VCs; delegation is ERC-721 operator) | **Native (this layer)** — `issue_delegation` via Phase-1 `CredentialIssuer` | EIP (none) `[src]`; `delegation.py:18,28-34` `[src]` |
| B2 | verify credential | a verifier checks the agent's delegation | **Composed** — verify `agentWallet` control via EIP-712 / ERC-1271 | **Native** — `verify_delegation` (owner, expiry, revocation, scope, live signature) | EIP §Identity `[src]`; `delegation.py:37-55`; `tests/test_steward.py:171` `[src]` |
| B3 | revoke credential | principal revokes the delegation | **Absent for the agent** (only `revokeFeedback`, which is reputation) | **Composed** — Phase-1 revocation registry | EIP §Reputation `[src]`; `delegation.py:40` `[src]` |
| B4 | create presentation | the agent discloses, replay-protected | **n-a** (not a credential-presentation model) | **Native** — proof bound to `{verifier}\|{nonce}\|{attribute}`; `verify_response` re-binds it | `agent.py:98,106,113-119`; `vault.py:40-46` `[src]` |

### Optional

| # | Function | Agent analogue | ERC-8004 | Steward | Cite |
|---|---|---|---|---|---|
| (opt) | relayed / sponsored op (meta-tx) | a relayer submits the agent's on-chain act, paying gas | **Composed** — `admit` is callable by "the owner, the owner's agent, a relayer" | **Composed** — same `ZkVinGate.admit` path | `ZkVinGate.sol:11` `[src]` |

### Agent-specific EXTENSIONS (not part of the original human/vehicle set — mark as EXTENSION)

These operations have **no member in Set A/B**; they are additions the agent case forces. Flag each as an **EXTENSION**, consistent with the thesis's "Set C agent layer" note (`THESIS_DRAFT.md` §3.x.2 line 63) `[src]`.

| EXT | Operation | Why it is new | ERC-8004 | Steward | Cite |
|---|---|---|---|---|---|
| EXT-1 | **delegate-with-constraints** (scope + TTL + enforced-policy-hash, monotonically narrowable) | Set A's `add delegate` grants a *key*, not a *bounded policy an agent must enforce*; and widening is forbidden | **Absent** ("no scope or expiry model") | **Native** — `issue_delegation` + `is_narrower_or_equal` monotone-narrowing | EIP `[src]`; `delegation.py:28-34`, `policy.py:155-182` `[src]` |
| EXT-2 | **prove-acting-on-behalf-of** (owner → agent → act, verifiable in one check) | no Set-A/B function asserts a *derived* authority chain | **Composed** — operator + token ownership, but chain is implicit, no scope | **Native** — `verify_delegation` walks owner→agent→live-signature | EIP `[src]`; `delegation.py:37-55` `[src]` |
| EXT-3 | **reputation-update / reputation-as-state** | identity state now includes accumulated behaviour (feedback, validation) | **Native** — Reputation Registry (`giveFeedback`/`revokeFeedback`), Validation Registry (`validationRequest`/`validationResponse`) | **Absent** — Steward keeps a tamper-evident *audit log* and *disclosure memory*, not a reputation score | EIP §Reputation, §Validation `[src]`; `audit.py:12-37`, `leakage.py:33-68` `[src]` |
| EXT-4 | **bounded-disclosure budget** (cap total information leaked across all verifiers, incl. collusion) | **not agent-specific:** `LeakageMonitor` is indifferent to whether the answerer is an agent or a human SSI wallet — the mechanism is forced by *repeated automated predicate disclosure*, not by agency. It is a disclosure-control contribution to **automated SSI generally**, whose *necessity* is heightened by autonomy (an agent answers many queries unattended) but whose *mechanism* is not. (So not counted below as an operation "agents force.") | **Absent** | **Native (prototype)** — `LeakageMonitor` worst-case simulatable budget; `test_attacks.py` | `policy.py:43-53`, `leakage.py:55-68`, `kernel.py:100-109` `[src] [sec]` |
| EXT-5 | **tamper-evident act log with anchorable root** | an autonomous actor must be auditable after the fact | **Composed** — events, not a hash chain | **Native (prototype)** — hash-chained log, Merkle root anchorable on chain | `audit.py:18-37`; `tests/test_steward.py:159` `[src]` |

**Headline for §2.** ERC-8004 is **Native** on the *identifier, reputation and validation* axes but **Absent on bounded delegation and agent revocation**; the Steward/delegation layer is the mirror image — **Native on bounded delegation, disclosure control and audit**, **Absent on reputation**. The two are complementary, not redundant (see §4).

---

## 3. Where the Steward sits, and how it maps to the IDTx taxonomy

### 3.1 On-chain executor, off-chain policy kernel, or both? — **Both, with a sharp split of roles.**

- **The Steward's decision engine is an OFF-CHAIN policy kernel.** The kernel is "deterministic, small, and the only component that can authorise a disclosure" (`kernel.py:1-2`) `[src]`; it runs in-process beside the vehicle (`REPORT_C` R1), takes a structured request, and emits a `Decision` (`kernel.py:111-124`). Its output is a **zero-knowledge proof + signature + audit entry** (`agent.py:98-110`), *not* a transaction. By the F1 definition this makes the Steward's output an **identity-dependent *decision*, not an identity-dependent transaction**: "An off-chain decision that depends on identity state … is an identity-dependent decision. It shares the freshness dimension but is not a transaction" (`ANALYSIS.md` §4.1) `[src]`.
- **The on-chain executor is a separate artefact, `ZkVinGate.sol`.** It *is* an IDTx — but a **VEHICLE-identity IDTx, not an agent-IDTx**: `admit(identity,…)` names the **vehicle** ("knowledge-of-opening" of a VIN/year/region commitment, `ZkVinGate.sol:5-8`), checks public signals against anchored state, enforces a scoped nullifier, verifies the Groth16 proof, and then acts (emits `Admitted`) (`ZkVinGate.sol:92-114`) `[src]`. Its admissibility rests on the **proof**, not on any property of the caller: `admit` has **no `msg.sender` check** (`ZkVinGate.sol:14`) `[src]`, so the agent is only an **optional relayer** of a vehicle IDTx (`ZkVinGate.sol:11`). By 4.3 §0's own definition — an agent-IDTx is one whose depended-on state is an *agent-specific* property (delegated authority / bounded scope / revocability / reputation) — this transaction depends on none of them, so **it is not an on-chain agent-IDTx.** The agent's *own identity* (DID, delegation VC, revocation, anchored audit root) reuses the Phase-1 on-chain stack (`REPORT_C` §8) `[src]`, but that is identity *administration/anchoring*, not an agent-IDTx either.

So: **policy, custody and disclosure logic are off-chain (decisions); the agent's identity anchoring and the optional admission gate are on-chain (transactions).** The one on-chain transaction here is a **vehicle** IDTx an agent may relay; **the repo realises no on-chain agent-IDTx end-to-end** (see §4 finding 3). The Steward is "both" only in the sense that an off-chain kernel drives an on-chain gate; the *authorising* component is off-chain.

### 3.2 Mapping the delegation / policy / audit flow onto the three-axis taxonomy

The three axes are **dependency kind × locus(+encoding) × evaluation point** (`ANALYSIS.md` §4.4) `[src]`. The Steward's flows map as follows. Flows that are off-chain are labelled **decision** (no transaction); the one on-chain flow is a true **IDTx**.

| Steward flow | Dependency kind | Locus + encoding | Evaluation point | IDTx or decision |
|---|---|---|---|---|
| **Delegation check** (`verify_delegation`, `delegation.py:37-55`) | delegate/key validity + revocation status | **L4** carried attestation (the VC) with **L0** anchored issuer/revocation status | off chain, at request time | **decision** (off-chain; mirrors F1 class "identity-dependent decision") `[src]` |
| **Policy decision** (`kernel.decide`, `kernel.py:111-124`) | attribute/claim value **under a signed-policy + leakage-budget predicate** | policy is **L4** owner-signed data (hash anchorable); attribute values are **sealed off-chain** in the Vault | off chain, in-process | **decision** `[src]` |
| **Disclosure memory / budget** (`LeakageMonitor`, `leakage.py`) | history property (cumulative leakage across verifiers) | off-chain session state | off chain | **decision** (adds a *second* history axis — information leaked — beyond F1's freshness) `[src]` |
| **Audit append** (`audit.py:18-23`) | — (records, depends on nothing) | **L0-anchorable** hash chain; Merkle root can be anchored one 32-byte value per period | off chain, anchored later | not a dependency (a record) `[src]` |
| **On-chain admission** (`ZkVinGate.admit`, `ZkVinGate.sol:92-114`) | **knowledge of a registered commitment's opening** (predicate: year/region/mfr) — a property of the **VEHICLE**, not of any agent | **L3** registered commitment, with a **carried Groth16 proof** supplying the *knowledge* an L3 equality check cannot (closes F1 gap **AR-5**) | **in the transaction** | **IDTx — but a *vehicle*-identity IDTx** (no agent-specific dependency; `admit` has no caller check, `ZkVinGate.sol:14`) `[src]` |

**Two precise observations for the taxonomy.**
1. The Steward *extends* the F1 taxonomy's history axis. F1's history dependency is **freshness** (staleness of a revocation, bounded by *k* messages, `ANALYSIS.md` §3) `[src]`. The Steward adds a second history-typed dependency: **cumulative information leakage** (`leakage.py:9-16`) `[src]`, which is monotone and budget-bounded rather than freshness-bounded. This is agent-specific and belongs under "history property" as a new sub-kind.
2. `ZkVinGate` is the repo's realisation of F1 idea **I-09** (a knowledge dependency needs a ZK proof, `ANALYSIS.md` §4.4) `[src]`, and it is the repo's **only** on-chain IDTx — but it is a **vehicle**-identity IDTx an agent may *relay*, **not** an agent-IDTx (its dependency is the vehicle's committed opening; `admit` has no `msg.sender` check, `ZkVinGate.sol:14`). The repo therefore realises **no on-chain agent-IDTx end-to-end**; the honest on-chain contribution here is reuse-as-relayer, not an agent-specific gate. It is also **not identity-unlinkable** — `admit` emits the identity address in clear (`ZkVinGate.sol:113`), so admissions are linkable across scopes; a Semaphore-style anonymity set is named future work, not built (`ZkVinGate.sol:20-22`, `FUNCTION_MAP.md` ZkVinGate note) `[src]`.

---

## 4. Summary findings

1. **Four distinct properties of agent identity, grounded in Steward code:** (P1) **delegated authority** verifiable as owner→agent→act (`delegation.py:37-55`); (P2) **bounded scope/TTL** — credential scope+expiry *and* a bits-of-leakage budget, with no `reveal` primitive (`delegation.py:28-34`, `policy.py:43-53`, `kernel.py:9-10`); (P3) **mid-task revocability + one-directional narrowing** — by construction any adopted draft must pass a monotone-narrowing check (`is_narrower_or_equal`), exercised by the test cases; soundness is *argued, not exhaustively tested*, and no live model was in the loop (`policy.py:155-182`, `agent.py:56-63`); (P4) **non-human key custody under adversarial co-tenancy** — the sealed Vault with no value getter and the model kept off the decision path (`vault.py:1-49`). A companion fifth, **reputation-as-identity-state**, is real but *not* implemented in the repo (it is ERC-8004's territory).

2. **Does ERC-8004 provide delegated authority natively? No.** Verified at source: ERC-8004 defines Identity, Reputation and Validation registries, but **delegation is only ERC-721 operator management, with "no scope or expiry model"**, and there is **no agent-revocation function** (`"active": true` has no enforcing procedure). Bounded, revocable, on-behalf-of delegation is exactly what the repo's **delegation-credential layer** supplies (`delegation.py`), and what the thesis's "Set C agent layer" is for. ERC-8004 and the Steward are **complementary**: ERC-8004 is Native on discovery/reputation/validation; the Steward is Native on bounded delegation, disclosure control and audit.

3. **Is the Steward on-chain, off-chain, or both? Both, split by role — but the authorising engine is OFF-CHAIN, and the repo realises NO on-chain agent-IDTx end-to-end.** The policy kernel, vault custody, leakage budget and delegation check are **off-chain identity-dependent *decisions*** (F1 §4.1), producing proofs/signatures, not transactions. The only on-chain IDTx in the stack is `ZkVinGate.admit` — a knowledge-of-opening dependency (L3 commitment + carried Groth16 proof, evaluated in the transaction) — but that is a **VEHICLE**-identity IDTx that an agent may **relay**, not an agent-IDTx: it depends on the vehicle's committed opening, not on any agent-specific property, and `admit` has **no `msg.sender` check** (`ZkVinGate.sol:14`). So the honest on-chain agent contribution is *reuse-as-relayer*, not an agent-specific gate. The agent's *own* identity (DID, delegation VC, revocation, anchored audit root) reuses the Phase-1 on-chain stack as identity administration/anchoring. The genuine agent contribution is instead **off-chain** (the Steward: delegation + bounded disclosure + narrowing, prototype), the **agent-IDTx taxonomy** (AC1–AC4 as a workload class, mostly specified/external), and the **object-I gap** for agents.

4. **Function-set gap specific to agents:** the human/vehicle set lacks **delegate-with-constraints (EXT-1)**, **prove-acting-on-behalf-of (EXT-2)**, **reputation-update / reputation-as-state (EXT-3)**, and **tamper-evident act log (EXT-5)**. **EXT-4 (bounded-disclosure budget) is listed but is *not* an agent-forced member:** `LeakageMonitor` is indifferent to whether the answerer is an agent or a human SSI wallet, so it is a disclosure-control contribution to **automated SSI generally** — its *necessity* is heightened by autonomy, its *mechanism* is not agent-specific (see §2 EXT-4 note). Of the genuinely agent-forced members, the repo implements EXT-1, EXT-2, EXT-5 (as a prototype) and **does not** implement EXT-3 (reputation), which is precisely the axis ERC-8004 makes Native; the repo also implements the (automated-SSI, not agent-specific) EXT-4 budget as a prototype. EXT-3 is therefore the clearest open gap where ERC-8004 would complement this stack.

**Maturity, restated:** every "Native/implemented" claim for the Steward rests on a prototype and its passing tests (`tests/test_steward.py`, `tests/test_attacks.py`), with a simulated learner, insecure ZK setup, and no live LLM (`REPORT_C` §12). The argument of this map is structural; the numbers behind it are prototype-grade.
