# WP 4.3 — AGENT-IDTx Classes: identity-dependent transactions specific to AI agents

**Home:** companion to WP 4.1 (`AGENT_IDENTITY_MAP.md`) and thesis Chapter 7 (contribution / future work).
**Produced:** 2026-11-29 (Phase 4, WP 4.3).
**Extends:** the Phase-1 IDTx definition and three-axis taxonomy (`docs/phase2/focus/F1_onchain_storage_idtx/ANALYSIS.md` §4) `[src]`.
**Grounds in this repo's own agent code:** `5_zkp-agent-identity/steward/{delegation,policy,agent,kernel,leakage}.py`, `5_zkp-agent-identity/contracts/ZkVinGate.sol`, `phase2/idtx/contracts/IdtxExecutor.sol` `[src]`.
**External standard verified at source (WP 4.1):** ERC-8004 *Trustless Agents* (Draft), `https://eips.ethereum.org/EIPS/eip-8004` `[src]`.

**Tags.** `[src]` = read from this repo's code/docs or the EIP at source; `[sec]` = secondary literature; `[recalled]` = from memory, to be checked.

**Maturity caveat (restated from WP 4.1, once).** The Steward is a research prototype on one host; its ZK keys come from an insecure single-party setup (`ZkVinGate.sol:23`); no live language model was exercised (`REPORT_C` §12) `[src]`. Every "implemented" claim rests on a prototype and its passing tests. The on-chain classes below are grounded in deployable Solidity; some are *present in the repo as a base executor* (`IdtxExecutor.sol`) rather than as an agent-specific contract, and that distinction is stated per class.

---

## 0. The base definition, reused verbatim

The Phase-1 IDTx definition is reproduced **unchanged** from `ANALYSIS.md` §4.1; it is the one definition (AR-2, P2-D8) and is not re-worded here `[src]`:

> An **identity-dependent transaction (IDTx)** is a transaction whose admissibility or effect is a function of the
> state of an identity that the transaction names. That state is evaluated during execution, either from ledger
> state or from an attestation or proof that the transaction carries and verifies. Two cases are excluded:
> authentication of the transaction's own sender, and a check whose only subject is the identity record that the
> transaction itself modifies (identity administration).
>
> An off-chain decision that depends on identity state, such as a verifier accepting a message, is an
> **identity-dependent decision**. It shares the freshness dimension but is not a transaction.

**An AGENT-IDTx** is an IDTx (or, where off-chain, an identity-dependent *decision* — the definition's second paragraph) **whose named identity is an AI agent acting for a principal**, so that the depended-on state is one of the four agent-specific properties of WP 4.1: delegated authority (P1), bounded/expiring scope (P2), mid-task revocability (P3), or reputation-as-state (the EXT-3 companion). This is a *specialisation of the subject* of the IDTx, not a new mechanism. The three axes (`ANALYSIS.md` §4.4) `[src]` are unchanged:

1. **Dependency kind:** ownership; delegate or key validity; attribute or claim value; revocation status; history property.
2. **Locus + encoding:** L0 plaintext state; L3 registered commitment; L4 carried attestation with anchored issuer; L1 carried receipt proof (unmeasured).
3. **Evaluation point:** in the transaction; at admission; off chain then re-checked in a later transaction.

WP 4.1 established two facts this document builds on `[src]`: **(a)** the repo realises **no on-chain agent-IDTx end-to-end** — its one on-chain IDTx, `ZkVinGate.admit`, is a **vehicle**-identity IDTx (knowledge-of-opening of a VIN/year/region commitment) that an agent may **relay**, not a gate on any agent-specific property (`admit` has no `msg.sender` check, `ZkVinGate.sol:14`); **(b)** the Steward's delegation / policy / leakage kernel produces identity-dependent *decisions* (off-chain), not transactions. The classes below are honest about which side each lands on.

---

## AC1 — act-under-delegation

**Definition.** An AGENT-IDTx in class AC1 is a transaction (or decision) whose admissibility depends on **(i)** a valid delegation chain principal → agent AND **(ii)** the agent's delegated scope covering the requested action. It is the transactional form of WP 4.1's defining property P1 (delegated authority) plus P2 (bounded scope) `[src]`.

**Three-axis cell.**
- *Dependency kind:* **delegate / key validity + revocation status** (the composite "is this agent still authorised, in this scope, by this principal").
- *Locus + encoding:* the delegation credential is **L4 carried attestation** (a W3C VC naming agent, scope, `policyHash`, expiry — `delegation.py:28-34`) **with an L0 anchored issuer + revocation status** (the Phase-1 revocation registry — `delegation.py:40`) `[src]`. This is exactly the L4 row of the §2 locus table: "when the content and its issuer signature are carried in the transaction; the anchor then supplies issuer status (AR-8)" `[src]`.
- *Evaluation point:* **in the repo, off chain at request time** (`verify_delegation`). An on-chain variant would evaluate **in the transaction** against a delegation registry — see "honesty" below.

**Repo status: IMPLEMENTED off-chain as a DECISION; an on-chain IDTx version is SPECIFIED/PROPOSED, not built.**
- *What exists.* `verify_delegation` (`delegation.py:37-55`) walks the whole chain in one check: the VC is owner-issued (`issuer == owner.issuer_did`, line 44), unexpired and unrevoked (`CredentialVerifier(...).verify_credential`, line 40), names *this* agent (`subj["id"] == agent_did(agent_address)`, line 47), carries the *required scope* (`required_scope not in subj.get("scope", [])`, line 49), and the presentation is signed *now* by the delegated key (`Account.recover_message`, lines 51-53) `[src]`. By the F1 definition this is an **identity-dependent decision**, off chain (WP 4.1 §3.2 "Delegation check" row) `[src]`. The negatives (wrong scope, impostor key, revoked credential) are asserted in `tests/test_steward.py:171` `[src]`.
- *What does NOT exist on chain.* The repo has **no on-chain delegation registry** with scope + expiry. WP 4.1 verified at source that ERC-8004's delegation is "only ERC-721 *operator* management, with **no scope or expiry model**" (`A4` row, EXT-1) `[src]`, and `IdtxExecutor` has a `Delegate` dependency kind that reuses **ERC-1056 `validDelegate(identity, delegateType, delegate)`** (`IdtxExecutor.sol:40,123`) — which is a *time-bounded delegate key*, **but carries no scope field**. So the closest on-chain primitive the repo can express is "is address X a valid delegate of identity Y of type K", not "does agent X's delegation cover action A". **The scope half of AC1 cannot be evaluated on chain by anything in this repo.**
- *The honest split.* An ERC-3643-style in-transaction evaluation (`isVerified` against a trusted registry, the closest prior art per `ANALYSIS.md` §4.3 `[src]`) would require a *delegation registry* contract storing (principal, agent, scope-set, expiry, revoked). That contract **is proposed, not present**. The Steward's path (L4 carried VC, off-chain decision) **exists**. Flag: see §Summary — the scope-bearing on-chain delegation check is a mechanism the repo's current on-chain surface **cannot express**; the base `validDelegate` is only a scope-less approximation.

**Threat.** *Stale authority / TOCTOU.* An off-chain AC1 decision (the Steward's) is a point-in-time read: the delegation can be revoked between the decision and any downstream use (`ANALYSIS.md` §4.5 "Stale dependency" and "TOCTOU" rows) `[src]`. The mitigation is to re-evaluate at use; on chain that is the `fulfil` re-check (see AC3). Off chain it is bounded-staleness re-checking (k − 1 messages, chain-time, D51) `[src]`.

**Pseudocode (abstracts `delegation.py:37-55`, off-chain decision):**
```
# AC1 off-chain decision — IMPLEMENTED (delegation.py:37-55)
def act_under_delegation(vc, owner, agent_addr, presentation, agent_sig, action_scope):
    ok, reason = verify_delegation(vc, owner, agent_addr, presentation, agent_sig,
                                   required_scope=action_scope)   # chain owner->agent->live-sig + scope
    if not ok: return REFUSE(reason)
    return PROCEED            # a Decision, not a transaction (ANALYSIS.md §4.1 para 2)
```
```
# AC1 on-chain IDTx — SPECIFICATION ONLY (no such contract in the repo)
# would need a DelegationRegistry with scope+expiry, evaluated in-tx like ERC-3643 isVerified:
function actUnderDelegation(address principal, address agent, bytes32 scope, bytes32 action) external {
    require(delegationRegistry.covers(principal, agent, scope),   // L0 in-tx read — NOT in repo
            "delegation does not cover this scope");
    require(scopeOf(action) == scope, "action outside scope");
    emit Acted(agent, action);
}
```

---

## AC2 — reputation-gated action

**Definition.** An AGENT-IDTx in class AC2 is a transaction whose admissibility depends on **the acting agent's accumulated reputation state crossing a threshold** (e.g. a minimum feedback score, or a count of successful validations). It is the transactional form of WP 4.1's companion property EXT-3, *reputation-as-identity-state* `[src]`.

**Three-axis cell.**
- *Dependency kind:* **history property** — specifically the new sub-kind WP 4.1 §3.2 names: accumulated reputation / validation outcomes, distinct from F1's *freshness* history and from the Steward's *cumulative-leakage* history `[src]`.
- *Locus + encoding:* **L0 plaintext state on an on-chain reputation registry** (ERC-8004's Reputation Registry / Validation Registry) — readable directly by a contract.
- *Evaluation point:* **in the transaction** (a contract reads the registry's score and compares to a threshold).

**Repo status: EXTERNAL (ERC-8004); SPECIFIED, NOT IMPLEMENTED in this repo.** This is the critical honesty point from WP 4.1: reputation (EXT-3) is **Absent** in the Steward — "the Steward keeps a tamper-evident *audit log* and *disclosure memory*, not a reputation score" (WP 4.1 §2 EXT-3, §4 finding 4) `[src]`. The Steward's `audit.py` hash chain records *what the agent did*; it is **not** a score and no contract gates on it. Reputation is **ERC-8004's territory**: WP 4.1 verified at source that ERC-8004 is **Native** on reputation via the Reputation Registry (`giveFeedback` / `revokeFeedback`) and Validation Registry (`validationRequest` / `validationResponse`) `[src]`. AC2 is therefore **defined against ERC-8004's reputation registry as the external referent** and marked *specified, not implemented in this repo*. The repo contributes no mechanism here; it defers to ERC-8004, exactly the "clearest open gap where ERC-8004 would complement this stack" (WP 4.1 §4 finding 4) `[src]`.

**Threat.** *Reputation freshness / revoked-feedback race.* Reputation is mutable (ERC-8004 has `revokeFeedback`), so AC2 inherits the F1 "stale dependency" and "ordering race" threats (`ANALYSIS.md` §4.5) `[src]`: feedback can be revoked, or a damaging feedback submitted, in the same block window as the gated action. Additionally **weak authority behind the dependency** (`ANALYSIS.md` §4.5) `[src]` is acute: if anyone can write feedback (Sybil raters), the gated action trusts a manipulable score — the mitigation is to restrict who may rate (ERC-8004's accreditation of feedback authors), which is an ERC-8004 design choice this repo does not evaluate.

**Pseudocode (SPECIFICATION ONLY — no code in this repo; external referent is ERC-8004):**
```
# AC2 on-chain IDTx — SPECIFICATION ONLY against ERC-8004 Reputation Registry
function reputationGatedAction(uint256 agentId, bytes32 action) external {
    uint256 score = reputationRegistry.scoreOf(agentId);   // L0 in-tx read — ERC-8004, NOT this repo
    require(score >= MIN_REPUTATION, "agent reputation below threshold");
    emit Acted(agentId, action);
}
```

---

## AC3 — revoke-agent-mid-task

**Definition.** An AGENT-IDTx concern (not itself a single transaction but a *race between two*): the ordering/freshness problem that arises when a principal **revokes an agent's delegation WHILE the agent has an in-flight transaction** that depends on that delegation. It is the agent analogue of the Phase-1 ordering race **AR-10** (`ANALYSIS.md` §4.4 third constraint, §4.5 "Ordering race" row) `[src]`, specialised to WP 4.1 property P3 (mid-task revocability) `[src]`. **AC3 contributes FRAMING, not mechanism, over AR-10:** the underlying createIntent/fulfil re-check and the residual ordering race are exactly AR-10's; AC3 adds only the agent *reading* of it (principal → in-flight agent transaction), not a new on-chain construct.

**Three-axis cell.** Same axes as AC1 (dependency kind = delegate validity + revocation status; locus = L0 revocation flag / registry, or L4 VC with L0 anchored revocation). The distinguishing axis value is the **evaluation point: off chain then re-checked in a later transaction** — the `createIntent` → `fulfil` pattern (`IdtxExecutor.sol:135-151`) `[src]`.

**The precise statement of the mid-task-revocation ordering race.** There are two gaps, and the repo closes one but not the other:

1. **The in-execution (TOCTOU) gap — CLOSED by a later re-check.** If the agent decides off chain at time t₀ that its delegation is valid, then submits a transaction that merely *asserts* that stale decision, a revocation landing in (t₀, submission] is not seen. The repo closes this by **re-evaluating the predicate at execution**: `fulfil` calls `holds(it.dep)` again at fulfilment time (`IdtxExecutor.sol:147`), and for the `Delegate` kind `holds` reads `registry.validDelegate(...)` live (`IdtxExecutor.sol:123`) `[src]`. So "a change between the two (owner transfer, delegate revocation, commitment revocation) makes it fail (no time-of-check to time-of-use gap on chain)" (`IdtxExecutor.sol:32-35`) `[src]`. The revocation, *if already mined when `fulfil` executes*, is seen and the action is refused.

2. **The ordering race — NOT CLOSED by any re-check.** The re-check fixes the evaluation *point*; it does not fix the *order of mining*. The revocation transaction (`revokeCommitment`, or an ERC-1056 delegate revocation) and the agent's `fulfil` transaction **sit in the mempool simultaneously and race for block order**. If `fulfil` is mined *before* the revocation — whether by nonce/gas ordering, by the agent front-running its own principal, or by a builder reordering — then `holds` re-evaluates against state in which **the delegation is still valid**, and the action is admitted *even though the principal has already broadcast the revocation*. The re-check at execution closes the in-execution gap but **cannot close the ordering race, because at the instant `fulfil` executes the revocation is not yet in state** (`ANALYSIS.md` §4.4: "A transaction that re-evaluates on chain, as `fulfil` does, closes the gap inside execution. It does not close the ordering race between the dependency's change and the dependent transaction (§4.5)") `[src]`. This race is **not measured** (single automine node, F2) (`ANALYSIS.md` §4.5) `[src]`. Mitigations are external to the dependency check: deadlines, commit-reveal, or the transaction-ordering literature (`ANALYSIS.md` §4.5 "Ordering race" row) `[src]`; a principal who must guarantee revocation beats an in-flight action cannot rely on the re-check alone.

**Repo status: IMPLEMENTED as the base IDTx pattern (`IdtxExecutor` createIntent/fulfil), applied to the agent case by analogy; the agent-specific Delegate dependency is scope-less.** `IdtxExecutor` is the *base* IDTx executor, not an agent-specific contract; it expresses the race precisely for the `Delegate` and `Commitment` kinds. The Steward side of mid-task revocability is the off-chain property P3: a credential can be revoked via the issuer registry (`delegation.py:40`), and separately, **by construction any adopted draft must pass a monotone-narrowing check** — `is_narrower_or_equal` (`policy.py:155-182`), `propose_policy` (`agent.py:56-63`), exercised by N test cases — so that "the owner remains the only party who can loosen them" (`REPORT_C` §6) `[src]`. **That soundness is *argued, not exhaustively tested*** (construction + a handful of cases, no property-based/adversarial soundness test, **no live model in the loop**) `[src]`. P3's *narrowing* half is implemented and tested in this bounded sense; P3's *on-chain revocation-race* half is exactly the base-executor pattern with the residual ordering race above.

**Threat.** The ordering race itself (stated above) **is** the threat: a window in which the principal has acted to revoke but the agent's action still admits. Plus the generic F1 TOCTOU (closed by the re-check) and stale-authority (`ANALYSIS.md` §4.5) `[src]`.

**Pseudocode (abstracts `IdtxExecutor.sol:135-151` + `:120-126`):**
```
# AC3 — IMPLEMENTED base pattern (IdtxExecutor.sol), Delegate kind = agent delegation
createIntent(dep = {kind: Delegate, identity: principal, key: AGENT_TYPE, party: agent},
             action, deadline)                      # step 1, off chain decision recorded on chain
# ... time passes; principal broadcasts revokeDelegate(principal, AGENT_TYPE, agent) ...
fulfil(id):
    require not done and now <= deadline
    require holds(dep)        # IdtxExecutor.sol:147 -> validDelegate() live re-read (:123)
    # IN-EXECUTION GAP: closed — a mined revocation is seen here.
    # ORDERING RACE: open — if this fulfil is mined BEFORE the revocation tx,
    #   validDelegate() is still true and the action admits. (ANALYSIS.md §4.4/§4.5)
    emit Executed(action)
```

---

## AC4 — bounded-disclosure-gated action

**Definition.** An identity-dependent *decision* (off chain) in class AC4 is an action admissible **only if answering it keeps the answerer within its information-leakage budget** — a per-verifier and global cap on bits disclosed across *all* verifiers, including colluding/Sybil sets. It is the transactional form of WP 4.1 property P2's quantitative bound and extension EXT-4 (bounded-disclosure budget) `[src]`.

**Scope note (not agent-specific).** AC4's mechanism is a Steward disclosure-control contribution to **automated SSI generally**, *not* an agent-forced class: `LeakageMonitor` is indifferent to whether the answerer is an AI agent or a human's SSI wallet — it is forced by *repeated automated predicate disclosure*, not by agency (WP 4.1 §2 EXT-4 note) `[src]`. Its *necessity* is heightened by autonomy (an agent answers many queries unattended); its *mechanism* is not. It is listed among the agent classes because the agent is the setting that makes the budget necessary, but it would apply unchanged to any automated SSI responder.

**Three-axis cell.**
- *Dependency kind:* **history property**, the Steward-specific sub-kind WP 4.1 §3.2 adds to the taxonomy: **cumulative information leakage**, "monotone and budget-bounded rather than freshness-bounded" — "a second history-typed dependency … beyond F1's freshness" (WP 4.1 §3.2 observation 1) `[src]`.
- *Locus + encoding:* **off-chain session state** (the `LeakageMonitor`'s candidate sets), with the *budget* itself being L4 owner-signed policy data whose hash is anchorable (`policy.py:43-53` `LIMIT_SCHEMA`) `[src]`.
- *Evaluation point:* **off chain, in-process** (the kernel decides before proving).

**Repo status: IMPLEMENTED off-chain as a DECISION (prototype); it is a mechanism the repo CANNOT express on chain.** The `LeakageMonitor` keeps, per ordered attribute, the set of domain values still consistent with every answer given — globally and per verifier — and computes leaked bits as the entropy drop `log2(|domain|) − log2(|candidates|)` (`leakage.py:46-53`) `[src]`. The audit rule is **simulatable**: admissibility is decided from the worst case over *both* possible answers (`worst_case_bits`, `leakage.py:55-59`), never the true one, so a refusal leaks nothing (`leakage.py:13-16`) `[src]`. The kernel enforces the budget: an action is permitted only if its worst-case global and per-verifier leakage stay under `global_budget_bits` / `per_verifier_budget_bits` (`kernel.py:100-109`) `[src]`. This is tested under adaptive-bisection and Sybil-collusion attacks (`test_attacks.py`, WP 4.1 EXT-4) `[src]`. It is a true **identity-dependent decision** (WP 4.1 §3.2 "Disclosure memory / budget" row) `[src]` and is **off-chain by necessity**: the dependency is on the agent's *entire session history across verifiers*, state no contract holds — "off chain, unanchored (L5) … forbids any IDTx" (`ANALYSIS.md` §5) `[src]`. **Flag:** an on-chain AC4 would require the ledger to track cross-verifier cumulative leakage, which the repo (and arguably any public ledger, since publishing the history is itself the leak) **cannot express**; AC4 is intrinsically a decision, not a transaction.

**Threat.** *Leakage through the dependency, adaptive and colluding.* The monitor exists precisely because per-proof zero-knowledge is **not** session privacy: "a verifier that chooses t adaptively recovers the value by bisection, and a verifier with many identities (a Sybil set) can spread the questions" (`leakage.py:5-8`, lineage Denning 1979; Dinur–Nissim 2003; Kenthapadi–Mishra–Nissim 2005) `[sec]`. This is a sharper form of F1's "Leakage through the dependency" threat (`ANALYSIS.md` §4.5 D64) `[src]`.

**Pseudocode (abstracts `kernel.py:100-109`, off-chain decision):**
```
# AC4 off-chain decision — IMPLEMENTED (kernel.py:100-109, leakage.py:55-63)
for action, t in {ANSWER: t, COARSEN: bucket(t)}:
    g_bits, v_bits = monitor.worst_case(verifier, predicate, t)   # simulatable: max over both answers
    if g_bits <= limit.global_budget_bits and v_bits <= limit.per_verifier_budget_bits:
        allow(action)                        # a Decision; the proof is only computed if allowed
# no on-chain form: the dependency is cross-verifier session history (L5) — cannot be an IDTx
```

---

## Summary

**Classes defined: four** — AC1 act-under-delegation, AC2 reputation-gated action, AC3 revoke-agent-mid-task, AC4 bounded-disclosure-gated action.

**Implemented in the repo vs specified-only vs external (ERC-8004):**

| Class | Repo status | Form | Grounding |
|---|---|---|---|
| **AC1** act-under-delegation | **Implemented off-chain as a decision**; on-chain scope-bearing IDTx **specified/proposed only** (the repo's on-chain `validDelegate` is scope-less) | decision (off-chain); IDTx (proposed) | `delegation.py:37-55`; base `IdtxExecutor.sol:123` Delegate kind |
| **AC2** reputation-gated action | **External (ERC-8004); specified, not implemented here** | IDTx (external) | WP 4.1 EXT-3; ERC-8004 Reputation/Validation Registry `[src]` |
| **AC3** revoke-agent-mid-task | **Implemented as the base createIntent/fulfil pattern**; narrowing half (P3) implemented in Steward | IDTx (base executor) | `IdtxExecutor.sol:135-151,120-126`; `policy.py:155-182` |
| **AC4** bounded-disclosure-gated | **Implemented off-chain as a decision (prototype)**; intrinsically not expressible on chain | decision (off-chain only) | `kernel.py:100-109`; `leakage.py:46-63` |

So: **one external/specified-only (AC2)**, **two implemented off-chain as decisions (AC1 off-chain path, AC4)**, **one implemented as the on-chain base-executor pattern (AC3)**, with **AC1's on-chain scope-bearing form proposed but absent**. **The repo realises NO on-chain agent-IDTx (AC1–AC4) end-to-end.** Its one on-chain IDTx, `ZkVinGate.admit` (knowledge-of-opening), is a **VEHICLE**-identity IDTx that an agent may **relay** — it gates on the vehicle's committed opening, not on any agent-specific property, and has no `msg.sender` check (`ZkVinGate.sol:14`) — so by §0's own definition it is not an agent-IDTx. This is consistent with WP 4.1 §4 finding 3: the honest on-chain agent contribution is *reuse-as-relayer*, not an agent-specific gate.

**Precise statement of the AC3 mid-task-revocation ordering race.** When a principal revokes an agent's delegation while the agent has an in-flight next-transaction IDTx, there are two gaps. The **in-execution (TOCTOU) gap is closed** by re-evaluating the predicate at fulfilment (`fulfil` → `holds` → live `validDelegate`, `IdtxExecutor.sol:147,123`): a revocation already in state is seen and the action refused. The **ordering race is NOT closed**: the revocation transaction and the agent's `fulfil` transaction race for block order in the mempool, and if `fulfil` is mined before the revocation, `holds` re-evaluates against state in which the delegation is still valid, so the action is admitted even though the principal has already broadcast the revocation. The re-check fixes the evaluation point, not the mining order, because at the instant `fulfil` executes the revocation is not yet in state (`ANALYSIS.md` §4.4, §4.5) `[src]`. It is unmeasured (single automine node) and its only mitigations are external to the dependency check (deadlines, commit-reveal, ordering-literature mechanisms).

**Mechanisms the repo genuinely cannot express (flagged, not papered over):**
1. **AC1 on-chain, scope-bearing delegation check.** The repo has no on-chain delegation registry carrying scope + expiry; ERC-1056 `validDelegate` gives a time-bounded delegate *key* with **no scope field**, and ERC-8004 delegation is scope-less operator management (WP 4.1, verified at source). The scope half of AC1 can be evaluated **only off chain** (the Steward's L4 VC decision) on the current surface; an ERC-3643-style in-transaction scope check is a *proposed* contract, absent from the repo.
2. **AC4 on-chain.** Bounded cross-verifier cumulative-leakage gating is intrinsically off-chain: the dependency is the agent's whole session history across all verifiers (L5), state no public ledger can hold without the publication itself being the leak. AC4 is a decision, never an IDTx.
3. **AC2 entirely.** Reputation-as-state is not in the repo at all; it is deferred to ERC-8004 as the external referent.

**Maturity, restated.** Every "implemented" claim for the Steward rests on the prototype and its passing tests (`tests/test_steward.py`, `tests/test_attacks.py`), with an insecure ZK setup and no live LLM (`REPORT_C` §12) `[src]`. The argument here is structural; the artefacts behind it are prototype-grade.
