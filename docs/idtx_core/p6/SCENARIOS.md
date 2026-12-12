# WP 6.1–6.3 — IDTx Scenarios: single atoms and compound C-V2X / agentic workloads

**Home:** Appendix G-I (home) + thesis Chapter 6. **Produced:** 2026-12-03 (Phase 6, WP 6.1–6.3, final phase).
**Purpose.** Define the single and compound IDTx scenarios as precise, grounded sequences. Each scenario is a
**candidate benchmark workload** (the Phase-3 v0 **W3** tier; see `docs/idtx_core/PROGRESS.md` Phase 6). §1 are the
atomic workloads; §2 and §3 compose them.
**Grounds in this repo's contracts (every scenario cites `file:line`):** `phase2/idtx/contracts/IdtxExecutor.sol`;
`1_blockchain-identity/contracts/ERC721/CVIN_NFT_DID_ERC721.sol`; `1_blockchain-identity/contracts/CVINCombined/CVINCombinedIdentity.sol`;
`1_blockchain-identity/contracts/ERC735/CVINVehicleClaimHolder.sol`; `1_blockchain-identity/contracts/MOBI/MOBIVIDRegistry.sol`;
`5_zkp-agent-identity/contracts/ZkVinGate.sol`; Steward `5_zkp-agent-identity/steward/{delegation,policy,kernel,leakage}.py`.
**Reuses verbatim:** the Phase-1 IDTx definition (`docs/phase2/focus/F1_onchain_storage_idtx/ANALYSIS.md` §4.1), the
three-axis taxonomy (§4.4), the threat table (§4.5), and the agent classes AC1–AC4 (`docs/idtx_core/p4/AGENT_IDTX_CLASSES.md`).

**Tags.** `[src]` = read from this repo's code/docs at `file:line`; `[spec]` = scenario/specification only, not run in the
repo; `[ext]` = external standard (ERC-8004), not in this repo.

**Honesty rule (carried from Phase 2 principle 4 and WP 4.3).** No scenario is called *implemented* unless the repo runs it
end-to-end. The atoms (§1) are mostly implemented and tested; **the compounds (§2, §3) are overwhelmingly scenario-level
workload definitions over implemented atoms** — the repo does not wire any compound together end-to-end. Each entry states
its status explicitly, and flags any mechanism the repo's surface **cannot express**.

---

## 0. The definition, reused verbatim

The Phase-1 IDTx definition is reproduced **unchanged** from `ANALYSIS.md` §4.1 (the one definition; AR-2, P2-D8) `[src]`:

> An **identity-dependent transaction (IDTx)** is a transaction whose admissibility or effect is a function of the
> state of an identity that the transaction names. That state is evaluated during execution, either from ledger
> state or from an attestation or proof that the transaction carries and verifies. Two cases are excluded:
> authentication of the transaction's own sender, and a check whose only subject is the identity record that the
> transaction itself modifies (identity administration).
>
> An off-chain decision that depends on identity state, such as a verifier accepting a message, is an
> **identity-dependent decision**. It shares the freshness dimension but is not a transaction.

The three axes (`ANALYSIS.md` §4.4) `[src]`, used in every cell below:
1. **Dependency kind:** ownership; delegate/key validity; attribute or claim value; revocation status; history property.
2. **Locus + encoding:** L0 plaintext state; L3 registered commitment; L4 carried attestation with anchored issuer; L1 carried receipt proof (unmeasured).
3. **Evaluation point:** in the transaction; at admission; off chain then re-checked in a later transaction.

---

## §1 — SINGLE-IDTx scenarios (WP 6.1): the atomic workloads

Six atoms: the four true IDTx of `ANALYSIS.md` §4.2 (S1–S4), the on-chain knowledge-of-opening IDTx (S5), and the
next-transaction intent/fulfil pattern (S6). These are the building blocks §2 and §3 compose.

### S1 — MOBI vehicle birth (VIN uniqueness)  ← T5

- **Sequence.** Actor: an **authorised manufacturer**. Call: `registerVehicleBirth(vehicleIdentity, vinHash, encryptedVIN, birthCertHash, firstOwner, birthAttributes)` (`MOBIVIDRegistry.sol:227-311`) `[src]`. **Dependency check:** `require(vinHashToIdentity[vinHash] == address(0), "VIN hash already registered")` (`:242`) — the VIN must not already name another vehicle identity — plus `require(changed[vehicleIdentity] == 0, …)` (`:250`, K-4: a pristine identity only). **Effect:** writes the immutable `VehicleBirth`, maps `vinHashToIdentity[vinHash] → vehicleIdentity` (`:265`), sets `owners[vehicleIdentity] = firstOwner` (`:268`).
- **3-axis cell** (`ANALYSIS.md` §4.4 row T5) `[src]`: dependency kind = **attribute (VIN uniqueness across other identities)**; locus = **L3 salted hash** (`vinHash`); evaluation point = **in the transaction**.
- **Freshness.** None — a one-time birth; the uniqueness state is permanent (immutable certificate).
- **Ordering risk.** Two births racing for the **same** `vinHash` in the mempool: whichever is sequenced first wins the mapping; the second reverts at `:242`. A genuine (if narrow) ordering race, unmeasured (single automine node, F2).
- **Repo status: IMPLEMENTED + tested** (MOBI test suite). Out-of-set exemplar for the thesis headcount (examiner correction, `ANALYSIS.md` §4.2 note) — it lies outside the ten measured substrates.
- **Threat row** (`ANALYSIS.md` §4.5): **Leakage through the dependency** (D64 — a VIN-derived identity makes a `vinHash` dependency a VIN oracle); **Weak authority behind the dependency** (D54/D53 — `onlyAuthorizedManufacturer`, `:236`, is the only gate on who can mint uniqueness).

### S2 — ERC-735 `addClaim` (claim value + issuer status)  ← T10

- **Sequence.** Actor: the **vehicle identity owner** anchors an issuer-signed attestation. Call: `addClaim(topic, scheme, issuer, signature, data, uri)` (`CVINVehicleClaimHolder.sol:225-281`) `[src]`. **Dependency check:** issuer ECDSA (EIP-191) signature recovers to `issuer` (`:236-239`); the content is not issuer-revoked (`!revokedClaims[…]`, `:240-243`); the issuer is **authorised for the topic** or self-issued (`issuer == owner || authorizedIssuers[issuer][topic]`, `:244-247`); for `VIN_ATTESTATION` the data encodes this holder's VIN (`:248-250`). **Effect:** stores the claim, indexes it (`:255-267`), emits `ClaimAdded`.
- **3-axis cell** (§4.4 row T10): dependency kind = **claim value and issuer status**; locus = **L4 carried attestation** (the signature in calldata) **+ L0 issuer authorisation** (`authorizedIssuers`); evaluation point = **in the transaction**.
- **Freshness.** Signature verified **once** at add time (`:236-239`); the signed payload carries **no nonce/expiry** (contract docstring `:136-139`), so an older never-revoked claim can be re-anchored. On-chain existence reads (`claimExists`, `:392-394`) never re-verify the signature.
- **Ordering risk.** Issuer revocation (`removeClaim` by issuer → sticky `revokedClaims`, `:298-307`; or `revokeClaimContent`, `:325-334`) racing an `addClaim` of the same content: if `addClaim` lands first the claim anchors, then the later revocation deletes it — an AR-10-style race on the same content.
- **Repo status: IMPLEMENTED + tested.** One of the **two measured true IDTx** (examiner-robust count, `ANALYSIS.md` §4.2 note).
- **Threat row:** **Stale dependency** (claim validity read later with no re-verification); **Weak authority** (mitigated by the D25a issuer registry); **Cross-chain replay** (D52 — the digest binds `address(this)`, `topic`, `data` but see scheme note `:466-516`).

### S3 — CVIN-Combined `addClaim` (claim value + sticky revocation)  ← T11

- **Sequence.** Actor: the **identity owner**. Call: `addClaim(identity, topic, scheme, issuer, signature, data, uri)` (`CVINCombinedIdentity.sol:254-298`) `[src]`. **Dependency check:** `scheme == SCHEME_ECDSA` (`:263`); **raw** (non-EIP-191) digest `keccak256(address(this), identity, topic, data)` recovers to `issuer` (`:265-269`); content not issuer-revoked (`:270-273`). **Effect:** `claimId = keccak256(issuer, topic)` (`:275`), stored (`:282-290`); `changed[identity]` is **deliberately not advanced** (K-6, `:292-296`) so the DID-document walk never lands on a claim block.
- **3-axis cell** (§4.4 row T11): dependency kind = **claim value and issuer status**; locus = **L4 carried attestation + L0 sticky revocation**; evaluation point = **in the transaction**.
- **Freshness.** As S2: single verification at add time, no nonce/expiry; sticky issuer revocation is permanent once set.
- **Ordering risk.** Same content-revocation vs re-anchor race as S2. **Note:** the signature scheme differs from S2 — CVIN-Combined uses the **raw** digest (`_recoverRawDigest`, `:265-269`), ERC-735 uses **EIP-191** (`_recoverSigner`, `CVINVehicleClaimHolder.sol:483-516`) — so an issuer signature is **not portable** between the two claim paths (documented, `CVINVehicleClaimHolder.sol:466-481`). Composition across both substrates cannot reuse one signature.
- **Repo status: IMPLEMENTED + tested.** The **second** measured true IDTx.
- **Threat row:** as S2.

### S4 — `payToll` (ownership-gated payment)  ← the payToll IDTx

- **Sequence.** Actors: a **toll operator** (contract owner) first records entry via `recordEntry(tokenId, timestamp)` (`CVIN_NFT_DID_ERC721.sol:58-62`, `onlyOwner`); then the **vehicle-token holder** settles. Call: `payToll(tokenId)` payable (`:71-83`) `[src]`. **Dependency check:** `require(ownerOf(tokenId) == msg.sender, "caller is not vehicle owner")` (`:72`); `msg.value > 0` (`:73`); operator not renounced (`:76-77`, D9 fix). **Effect:** forwards `msg.value` to the operator (`:79-80`), emits `TollPaid` (`:82`).
- **3-axis cell** (§4.4 row `payToll`): dependency kind = **ownership**; locus = **L0 plaintext** (ERC-721 `ownerOf`); evaluation point = **in the transaction**.
- **Freshness.** None internally — ownership is read live in the same transaction (atomic); no gap.
- **Ordering risk.** This is the atom of the **C1** compound (§2): because the gate at `:72` is on **`msg.sender` = current owner**, a transfer sequenced before a `payToll` **reassigns who is able to call `payToll`** — the seller's in-flight `payToll` then reverts at `:72`. See C1 for the concrete race (AR-10 instantiated on `payToll`).
- **Repo status: IMPLEMENTED + tested.** Out-of-set exemplar (outside the ten measured substrates; `ANALYSIS.md` §4.2 note).
- **Threat row:** **Ordering race** (the C1 transfer-then-pay race, not measured, single automine node). *Boundary note:* the gate reads `msg.sender`, so this sits at the edge of the "sender authentication" exclusion; `ANALYSIS.md` §4.2 admits it as an IDTx because the **payment effect** (who bears the cost for the **named vehicle**) depends on the vehicle's ownership state, not merely on authenticating the sender.

### S5 — `ZkVinGate.admit` (knowledge-of-opening)  ← the one on-chain ZK IDTx

- **Sequence.** Setup: the identity's ERC-1056 owner anchors a Poseidon commitment (`anchorCommitment`, `ZkVinGate.sol:80-84`, gated `identityOwner == msg.sender`); a governor registers a service with scope/minYear/region/challenge (`setService`, `:86-90`). Actor: **anyone — owner, the owner's agent, or a relayer** (no `msg.sender` check). Call: `admit(identity, serviceId, a, b, c, pub, action)` (`:92-114`) `[src]`. **Dependency check:** every public signal pinned to its on-chain value (`COMMITMENT`, `MFR_ROOT`, `MIN_YEAR`, `REGION`, `SCOPE`, `CHALLENGE`, `:104-109`); nullifier fresh in scope (`:110`); Groth16 proof verifies (`:111`). **Effect:** marks the nullifier used (`:112`, once per scope), emits `Admitted` (`:113`).
- **3-axis cell:** dependency kind = **knowledge of a committed opening** (VIN/year/mfr stay hidden); locus = **L3 registered commitment, evaluated by a carried ZK proof** (closes AR-5 — knowledge, not equality); evaluation point = **in the transaction**.
- **Freshness.** Bounded by the **per-scope nullifier** (one admission per service scope, `:112`) and by the service **challenge** (`:109`) the governor may rotate.
- **Ordering risk.** A governor `setService` (challenge rotation) racing a submitted `admit`: a rotation landing first makes the in-flight proof fail `SignalMismatch(CHALLENGE)` (`:109`) — a **liveness** race, distinct from AR-10's admit/deny race.
- **Repo status: IMPLEMENTED as a prototype** — but the verifier keys come from an **insecure single-party setup** (`ZkVinGate.sol:23`, `circuits/build_circuit.sh`). It is a **vehicle**-identity IDTx an agent may **relay**, **not** an agent-IDTx (no `msg.sender` check; WP 4.3 §0 finding (a)) `[src]`.
- **Threat row:** **Leakage through the dependency** (the identity admitted is public — `Admitted` names it, `:113`; hiding *which* identity needs an anonymity-set proof, not built, `:20-22`); **Weak authority** (governor controls every service parameter).

### S6 — intent/fulfil (next-transaction IDTx, with `execute` as its same-tx sibling)  ← prototype

- **Sequence.** Same-transaction form, `execute(d, action)` (`IdtxExecutor.sol:129-132`): `require(holds(d))` then emit — predicate and effect atomic, **no TOCTOU**. Next-transaction form: (1) a creator records `createIntent(d, action, deadline)` (`:135-140`); (2) later, **any agent** calls `fulfil(id)` (`:143-151`), which re-checks `require(holds(it.dep))` (`:147`) against **current** state. `holds` (`:121-126`) reads `Owner` → `identityOwner`, `Delegate` → `validDelegate`, `Commitment` → `commitments.valueOf` (which returns 0 once the setter loses ownership, AR-6, `:81-85`).
- **3-axis cell** (§4.4 rows `execute`/`createIntent`+`fulfil`): dependency kind = **ownership / delegate / registered commitment**; locus = **L0 or L3**; evaluation point = **in the transaction** (`execute`) or **off chain then re-checked in a later transaction** (`createIntent`/`fulfil`).
- **Freshness.** `fulfil` re-evaluates at use (`:147`), so a change between the two steps (owner transfer, delegate revocation, commitment revocation, expiry) makes it revert (tested `idtx.test.js:113,120,126,129`). Single-use (`it.done`) and deadline-bounded (`:145-146`).
- **Ordering risk. This atom carries AR-10 itself.** The re-check closes the **in-execution** gap but **not** the mempool **ordering race**: if `fulfil` is mined **before** the dependency-flipping transaction, `holds` re-evaluates against still-valid state and admits (`ANALYSIS.md` §4.4 third constraint, §4.5 "Ordering race"; `IdtxExecutor.sol:32-35`, PSEUDOCODE §3.4 note) `[src]`. Unmeasured.
- **Repo status: IMPLEMENTED + tested** as the base IDTx executor (not vehicle- or agent-specific).
- **Threat row:** **TOCTOU** (closed on chain by the re-check — tests 9/10); **Ordering race** (AR-10, open); **Stale authority** (AR-6 commitment, closed by `valueOf`).

**§1 count: 6 single-IDTx atoms (S1–S6), all IMPLEMENTED (S5 prototype-grade, insecure ZK setup).**

---

## §2 — COMPOUND C-V2X scenarios (WP 6.2)

Each compound is a realistic multi-IDTx vehicle flow **built from §1 atoms**. All four are **scenario-level workload
definitions**: the repo implements the atoms but **does not wire any compound end-to-end**.

### C1 — the owner-gated `payToll` ordering race (AR-10 instantiated on `payToll`)

- **Composes:** S4 (`payToll`) + an **ERC-721 ownership transfer** (OZ `safeTransferFrom` → `_update`, `CVIN_NFT_DID_ERC721.sol:23-30`) `[src]`. Both on the same ERC-721 contract.
- **What the contract actually does (verified at source).** `payToll` (`:71-83`) requires only `ownerOf(tokenId) == msg.sender` (`:72`) and `msg.value > 0` (`:73`) — **an arbitrary non-zero amount**. It **never reads `_entryTimestamps` (`:52`), never requires that an entry was recorded, and never clears it.** `recordEntry` (`:58-62`) only writes a `uint256` **timestamp** (`:60`) and emits an event; it creates **no obligation, debt or amount**. So **there is no on-chain toll-settlement state and no debt that survives a transfer.**
- **Precise sequence.** (1) The seller currently holds the vehicle token and is therefore the only address whose `payToll` would pass `:72`. (2) The seller and buyer agree a sale; the seller (or an approved party) broadcasts `transferFrom(seller, buyer, tokenId)`. (3) The seller **also** broadcasts `payToll(tokenId)` (`:71-83`). Steps 2 and 3 sit in the mempool simultaneously. (An operator `recordEntry(tokenId, t)` may precede all of this, but it only stamps a timestamp and is **immaterial** to the race — `payToll` never consults it.)
- **Which dependency gates which effect.** `payToll`'s effect (accepting and forwarding payment) is gated on the dependency `ownerOf(tokenId)` at `:72`. The transfer is the **dependency-changing transaction** — OZ `_update` reassigns `ownerOf`. So block order decides the outcome:
  - `payToll` mined **first**: the seller is still `ownerOf` → `:72` passes → the seller's `payToll` succeeds; the transfer then proceeds.
  - `transfer` mined **first**: the seller is no longer `ownerOf` → the seller's in-flight `payToll` **reverts** at `:72`. The **buyer** becomes the only address whose `payToll` can pass `:72` — and, because `payToll` never reads `_entryTimestamps`, the buyer **owes nothing**; any `payToll` the buyer later chooses to send carries an arbitrary `msg.value > 0` of the buyer's own choosing.
- **Compound 3-axis profile.** Dependency kind = **ownership** (both atoms); locus = **L0 plaintext** (ERC-721 `ownerOf` for both); evaluation point = **in the transaction** for each atom, but the **two transactions race** for block order. This is exactly `ANALYSIS.md` §4.5 "Ordering race".
- **This IS atomic AR-10, instantiated on `payToll` — not a new race beyond it.** `ANALYSIS.md` §4.5 defines the ordering race as "a dependent transaction and the dependency's change race for block order," deciding **admit vs deny** for the one dependent transaction. That is precisely what happens here: the dependency is `ownerOf`, its change is the `transfer`, the dependent transaction is the seller's `payToll`, and the race decides whether that `payToll` is admitted or reverts at `:72`. The composition **adds no economic or liability dimension** — there is no on-chain debt to move, so nothing is "reassigned" but the *ability to call `payToll`*. C1 is the atomic AR-10 ordering race (`ANALYSIS.md` §4.5) made concrete on an owner-gated payment; it is **not** composition-novel (see C3 for the one genuinely composition-emergent exposure).
- **Repo status: SCENARIO-ONLY.** Both atoms IMPLEMENTED (S4; OZ transfer), but **no test or harness runs the race**; it is unmeasured (single automine node, F2, `ANALYSIS.md` §4.5). `_entryTimestamps` is a per-token `uint256` timestamp that `payToll` (`:71-83`) never reads, requires or clears (`:72-73` gate only on `ownerOf` and `msg.value`), so the contract tracks **no toll settlement** at all.

### C2 — RSU access gated on recall-clear AND insurance-valid (a conjunction)

- **Composes:** two attribute/claim IDTx — an **insurance claim** (S2/S3 family, ERC-735 topic `INSURANCE = 4`, `CVINVehicleClaimHolder.sol:146`) **AND** a **recall-status** dependency.
- **Precise sequence.** An RSU admits a vehicle only if **(recall-status clear) AND (insurance claim valid)**. Decision form (the repo's realistic path): the RSU verifier, off chain, checks `claimExists(insurer, INSURANCE)` (`:392-394`) **and** that no active recall is asserted, then admits for this session.
- **Which dependency gates which effect.** The conjunction gates the admit **decision**. Both must hold; the admit is refused if **either** fails.
- **Compound 3-axis profile.** Dependency kind = **claim value (insurance) ∧ attribute/revocation (recall)**; locus = **split** — insurance is **L0** (on-chain existence via `claimExists`) **or** L4 (carried VC); **recall-as-attribute is L1** (event-only, `ANALYSIS.md` §2 row L1), which **no contract can read on chain** (AR-1). Evaluation point = **off chain, re-checked** (an identity-dependent **decision**, T22, freshness-bounded) — see flag.
- **Freshness.** Each conjunct carries its own staleness bound: the RSU re-checks every k-th message, accepting at most **k − 1** messages after a revocation (`#32`, `#37`, `#46`), now in chain time (D51). The two conjuncts can have **different last-check ages**.
- **NEW race the composition introduces.** A conjunction is **only as fresh as its stalest conjunct**: an adversary needs to flip only the **one** dependency whose k-boundary is further away. If insurance was checked at message *m* and recall at message *m′*, the admit trusts a window `[min(m,m′), now]` in which **either** could have been revoked unseen. Beyond AR-10 (which is one dependency, one tx), this is a **multi-dependency freshness-skew** exposure.
- **Repo status: SCENARIO-ONLY, and partly INEXPRESSIBLE on chain.** The insurance half is IMPLEMENTED as an atom (S2/S3). The RSU verify path exists as an off-chain decision (T22). **But an on-chain conjunction cannot be fully expressed:** a recall modelled as an **ERC-1056 attribute is L1** — attributes are event-only and **unreadable by any contract** (AR-1; `ANALYSIS.md` §2, PSEUDOCODE §2.5 note). **Flag:** an on-chain C2 would require recall to be re-encoded as an **L0 claim** (then `claimExists`-checkable) or carried as an **L4 proof** in the transaction; as a plain attribute the recall conjunct forces the whole decision off chain.

### C3 — revoke-during-platoon

- **Composes:** a credential-revocation atom — `removeClaim` (`CVINVehicleClaimHolder.sol:290-311`) / `revokeCommitment` (`IdtxExecutor.sol:73-78`) — **against** the off-chain V2V safety **decisions** that depend on it (T19 V2V verify, T20 freshness-k cache; `ANALYSIS.md` §4.2) `[src]`. It also composes the **MOBI `revokeDelegate` path** (`MOBIVIDRegistry.sol:344-352`), which stamps `delegates[identity][type][delegate] = block.timestamp` so `validDelegate` goes false — **a companion revocation path with no dedicated §1 atom** (the §1 atoms S1–S6 do not include a delegate-revocation atom; m4).
- **Precise sequence.** A platoon of N vehicles each caches peer credentials and re-checks every k-th message (freshness-k, `#32`/`#37`). Mid-platoon, a peer's credential is revoked (one of the revoke calls above). Each member continues to accept that peer's V2X messages until its **own** next k-boundary.
- **Which dependency gates which effect.** The peer's live credential gates each member's accept/trust decision for the safety-critical messages (gap-keeping, braking coordination).
- **Compound 3-axis profile.** Dependency kind = **revocation status**; locus = **L0** (delegate/commitment) or **L4+L0** (claim + sticky revocation); evaluation point = **off chain, bounded-staleness** — there is **no transaction on the dependent side** (pure decisions), so AR-10's tx-ordering race does not even apply; the exposure is **purely the freshness bound**.
- **Freshness / ordering.** Up to **k − 1** safety-critical messages accepted after revocation (`#32`, `#37`), in chain time (D51). In a platoon this is a **safety window**, not just a stale read.
- **NEW race the composition introduces.** Composing **N independent** freshness-caches produces a **split-brain / non-uniform revocation-visibility window**: each member sits at a different point in its k-cycle, so the revoked peer is dropped by different members at **different times**. For a bounded interval the platoon holds **inconsistent membership** — some members still trust the revoked vehicle's gap-keeping while others have dropped it. This emergent divergence exists in **no single atom** and is **not** AR-10 (no transaction races; it is a multi-party freshness divergence).
- **Repo status: SCENARIO-ONLY.** The revoke atoms and the single-verifier freshness-k decision are IMPLEMENTED/measured (`#32`,`#37`,`#46`); the **multi-vehicle platoon composition is not built or measured**. Mitigation (bound staleness in **time**, D51 fix) is in code for the single verifier but the platoon-wide consistency bound is undefined.

### C4 — ZK-VIN toll (knowledge-of-opening instead of a plaintext owner check)

- **Composes:** S5 (`ZkVinGate.admit`) + a payment (S4 `payToll`, or the abstract `action` label `admit` already carries, `ZkVinGate.sol:99,113`) `[src]`.
- **Precise sequence.** Instead of `payToll`'s plaintext `ownerOf == msg.sender` check (S4), the vehicle proves **knowledge of its committed opening** (VIN/year/region) to a toll `service`: `admit(identity, serviceId, …, action="pay")` (`:92-114`). Admission reveals nothing but the predicate (VIN, year, manufacturer stay hidden). A payment then follows.
- **Which dependency gates which effect.** The ZK proof + signal-pinning + fresh nullifier (`:104-112`) gate admission; the payment is the downstream effect.
- **Compound 3-axis profile.** Dependency kind = **knowledge of committed opening** (admit) + **ownership** (if payment keeps S4's gate); locus = **L3 + carried ZK proof** (admit) + **L0** (payment); evaluation point = **in the transaction** for admit, with the payment a second transaction.
- **NEW race / threat the composition introduces.** (1) **Nullifier-vs-payment ordering:** if admission and payment are two transactions, `admit` consumes the per-scope nullifier (`:112`) before payment confirms — a failed/re-ordered payment leaves the nullifier **spent** (`NullifierUsed`, `:110`), blocking a retry in that scope. (2) **Challenge-rotation liveness:** a governor `setService` (`:86-90`) between proof generation and submission voids the proof (`SignalMismatch(CHALLENGE)`, `:109`). (3) **Authority mismatch — INEXPRESSIBLE:** `admit` is **relayer-open** (no `msg.sender` check, `:92-114`) but `payToll` is **owner-only** (`:72`). The composition decouples *who may prove admission* from *who may pay*, and the repo has **no mechanism to bind the two**.
- **Repo status: SCENARIO-ONLY.** `admit` is IMPLEMENTED (prototype, insecure ZK setup, `:23`); `payToll` is IMPLEMENTED. **The composition is not wired:** `admit` only emits an `Admitted` event with a `bytes32 action` label (`:113`) — it **does not call any payment function**. **Flag:** linking ZK admission to an owner-gated payment needs a mechanism (a relayer→owner binding, or a payment that accepts the ZK admission in lieu of `ownerOf`) the repo **cannot express** today.

**§2 count: 4 compound C-V2X scenarios (C1–C4), all SCENARIO-ONLY over implemented atoms.**

---

## §3 — COMPOUND AGENTIC scenarios (WP 6.3)

Reusing AC1–AC4 (`docs/idtx_core/p4/AGENT_IDTX_CLASSES.md`) honestly. **The repo realises NO on-chain agent-IDTx
end-to-end** (WP 4.3 §0, Summary) `[src]`. The Steward's checks are off-chain **decisions**; `ZkVinGate.admit` is a
**vehicle** IDTx an agent may relay, not an agent gate.

### A1 — agent pays a toll for its owner under a delegation

- **Composes:** **AC1** (act-under-delegation, off-chain decision, `delegation.py:37-55`) + S4 (`payToll`) `[src]`.
- **Precise sequence.** (1) **Off chain (Steward):** `verify_delegation(vc, owner, agent_addr, presentation, agent_sig, required_scope="pay_toll")` (`delegation.py:37-55`) — one check that the VC is owner-issued (`:44`), unexpired/unrevoked (`:40`), names this agent (`:47`), carries the scope (`:49`), and is signed now by the delegated key (`:51-53`). This is an **identity-dependent decision** (`ANALYSIS.md` §4.1 para 2). (2) **On chain:** the agent would call `payToll(tokenId)` (S4).
- **Compound 3-axis profile.** Dependency kind = **delegate/key validity + revocation status + bounded scope** (off chain) composed with **ownership** (on chain); locus = **L4 carried VC + L0 anchored revocation** (delegation) + **L0** (ownership); evaluation point = **off chain at request time** (delegation) then **in the transaction** (payment).
- **The race.** Stale authority / TOCTOU: the delegation can be revoked between the off-chain decision and the on-chain payment (`AGENT_IDTX_CLASSES.md` AC1 threat) `[src]`; the only on-chain mitigation would be re-evaluation at use (the AC3/`fulfil` pattern), which `payToll` does not have.
- **Repo status: delegation check IMPLEMENTED off chain (decision); the payment atom CANNOT accept a delegated caller — INEXPRESSIBLE.** `payToll` gates strictly on `ownerOf(tokenId) == msg.sender` (`:72`); it has **no operator/delegate path** — even an ERC-721 `approve`/`setApprovalForAll` operator fails `:72` (the check is `ownerOf`, not `isApprovedForAll`). The only on-chain delegation primitive in the repo is **scope-less** `validDelegate` via `IdtxExecutor` (`IdtxExecutor.sol:123`), which gates a generic emitted `action`, **not** a payment. **Flag (the central honesty point):** an agent genuinely paying the owner's toll under a **scope-bearing** delegation is a mechanism the repo **cannot express** on chain — the scope half of AC1 can be evaluated **only off chain** (`AGENT_IDTX_CLASSES.md` §Summary flag 1) `[src]`, and `payToll` admits no delegate at all.

### A2 — reputation-gated task acceptance

- **Composes:** **AC2** (reputation-gated action) `[ext]` + a task-acceptance action.
- **Precise sequence.** An agent may accept a task only if its accumulated reputation (feedback score / validation count) crosses a threshold: `require(reputationRegistry.scoreOf(agentId) >= MIN_REPUTATION)` then act (`AGENT_IDTX_CLASSES.md` AC2 pseudocode) `[src]`.
- **Compound 3-axis profile.** Dependency kind = **history property (accumulated reputation)** — the new sub-kind of WP 4.1; locus = **L0 plaintext on an on-chain reputation registry**; evaluation point = **in the transaction**.
- **The race.** Reputation is mutable (`revokeFeedback`), so AC2 inherits **stale dependency** + **ordering race** (feedback revoked/added in the same block window as the gated action) and, acutely, **weak authority** (Sybil raters) — mitigated only by ERC-8004's accreditation of feedback authors (`AGENT_IDTX_CLASSES.md` AC2 threat) `[src]`.
- **Repo status: EXTERNAL (ERC-8004); SPECIFIED, NOT IMPLEMENTED.** Reputation is **Absent** in the Steward — `audit.py` keeps a tamper-evident log, **not** a score, and no contract gates on it (WP 4.1 §4 finding 4; `AGENT_IDTX_CLASSES.md` AC2) `[src]`. The repo contributes **no mechanism**; it defers entirely to ERC-8004's Reputation/Validation Registry as the external referent.

### A3 — delegation revoked mid-intent (the agent AR-10)

- **Composes:** **AC3** (revoke-agent-mid-task) over S6 (`createIntent`/`fulfil`), Delegate kind `[src]`.
- **Precise sequence.** (1) `createIntent(dep={kind:Delegate, identity:principal, key:AGENT_TYPE, party:agent}, action, deadline)` (`IdtxExecutor.sol:135-140`). (2) The principal broadcasts a delegate revocation (`revokeDelegate`, `MOBIVIDRegistry.sol:344-352`, or ERC-1056 equivalent). (3) An agent calls `fulfil(id)` (`:143-151`), which re-checks `holds(it.dep)` → live `validDelegate` (`:147,123`).
- **Compound 3-axis profile.** Dependency kind = **delegate validity + revocation status**; locus = **L0 revocation flag/registry** (or L4 VC + L0 anchored revocation); evaluation point = **off chain then re-checked in a later transaction**.
- **The race.** Two gaps (`AGENT_IDTX_CLASSES.md` AC3) `[src]`: the **in-execution (TOCTOU) gap is CLOSED** by the `fulfil` re-check (a mined revocation is seen, action refused); the **ordering race is NOT closed** — revocation and `fulfil` race for block order, and if `fulfil` lands first, `validDelegate` is still true and the action admits **even though the principal has already broadcast the revocation**. The re-check fixes the evaluation **point**, not the **mining order**. Unmeasured (single automine node). AC3 contributes **framing, not mechanism**, over AR-10 — it is AR-10 read as principal → in-flight agent transaction.
- **Repo status: IMPLEMENTED as the base `createIntent`/`fulfil` pattern** (tested `idtx.test.js:113,120,126,129`), applied to the agent case **by analogy**. **Caveat:** the on-chain Delegate dependency is **scope-less** (`validDelegate` carries no scope field; `AGENT_IDTX_CLASSES.md` §Summary flag 1) — so A3 captures *"is agent X a valid delegate of type K of principal Y"*, **not** *"does agent X's delegation cover action A"*. The scope-bearing half is the A1 inexpressibility again.

**§3 count: 3 compound agentic scenarios (A1–A3): A1 half-expressible (delegation off chain, payment cannot take a delegate), A2 external/specified, A3 implemented as the scope-less base pattern.**

---

## Synthesis (feeds WP 6.4/6.5 — benchmark workload candidates, Phase-3 v0 W3 tier)

**Scenario count: 13 total = 6 single (§1) + 7 compound (§2: 4 C-V2X; §3: 3 agentic).**

**Atoms-implemented status of the compounds** (which have ALL atoms implemented vs scenario-only):

| Compound | Atoms | All atoms implemented? | Composition status |
|---|---|---|---|
| C1 owner-gated payToll race | S4 payToll + ERC-721 transfer | **Yes** (both IMPLEMENTED) | SCENARIO-ONLY (race unmeasured); **AR-10 instantiated on payToll, not composition-novel** |
| C2 RSU recall ∧ insurance | S2/S3 claim + recall dep | **Partly** — insurance yes; recall-as-attribute is L1, unreadable on chain | SCENARIO-ONLY; on-chain conjunction partly INEXPRESSIBLE |
| C3 revoke-during-platoon | revoke atoms + V2V decisions | **Yes** (atoms + single-verifier freshness measured) | SCENARIO-ONLY (multi-vehicle composition unbuilt) |
| C4 ZK-VIN toll | S5 admit + S4 payToll | **Yes** (both IMPLEMENTED; S5 prototype) | SCENARIO-ONLY; admit→payment link INEXPRESSIBLE |
| A1 agent pays toll under delegation | AC1 decision + S4 payToll | **Partly** — delegation off chain yes; payToll cannot take a delegate | SCENARIO-ONLY; delegated payment INEXPRESSIBLE |
| A2 reputation-gated task | AC2 reputation | **No** — reputation absent from repo | EXTERNAL (ERC-8004), specified-only |
| A3 delegation revoked mid-intent | AC3 over S6 createIntent/fulfil | **Yes** (base pattern IMPLEMENTED + tested) | IMPLEMENTED as base pattern, but Delegate kind is scope-less |

So: **C1, C3, C4, A3 have all atoms implemented** (A3's composition itself runs, as the base executor pattern); **C2 and A1
have one half implemented and one half inexpressible on chain; A2 is external**. **No compound runs end-to-end in the repo.**

**The one genuinely composition-emergent exposure: C3's split-brain platoon.** Composing **N independent** freshness-k
caches, each sitting at a different point in its k-cycle (a different k-phase), yields a **non-uniform revocation-visibility
window**: when a peer's credential is revoked, different platoon members drop it at different times, so for a bounded interval
the platoon holds **inconsistent membership** — some members still trust the revoked vehicle's gap-keeping while others have
dropped it. This divergence exists in **no single atom** and is **not AR-10 at all** — there is no transaction on the dependent
side to race; the exposure is purely the multi-party freshness skew. C3 is the centrepiece (figure P6-2). *(By contrast, **C1 is
atomic AR-10 instantiated on `payToll`, not a novel race.** The owner-gated `payToll` (`CVIN_NFT_DID_ERC721.sol:72`) and the
`transfer` that changes `ownerOf` race for block order exactly as `ANALYSIS.md` §4.5 defines; the race decides only whether the
seller's `payToll` is admitted or reverts at `:72`. `payToll` never reads `_entryTimestamps` (`:52`), so no on-chain debt exists
and nothing economic is reassigned — only the ability to call `payToll`.)*

> **Maturity of C3 (stated so it is not mistaken for a measured result).** C3 is **scenario-only**: the repo measures the
> single-verifier freshness-k bound (register #32/#37, flagged pre-D51) but the **multi-vehicle, multi-cache composition that
> produces the split-brain window is unbuilt and unmeasured** — it is a thought-experiment over the implemented single-verifier
> atom, not a demonstrated exposure. So the one "genuinely composition-novel" contribution of this phase is a *predicted* emergent
> exposure, not an observed one. Demonstrating it (an N-member platoon simulation at mixed k-phases, measuring the divergence
> window) is the natural companion experiment for the measured IDTx study (paper P5) and is named as future work — it must not be
> presented as a measured finding in Ch 6.

**Scenarios needing a mechanism the repo cannot express (flagged, not papered over):**
1. **A1 — on-chain scope-bearing delegated payment.** `payToll` is `ownerOf == msg.sender` only (`CVIN_NFT_DID_ERC721.sol:72`) — no operator/delegate path; the only on-chain delegation primitive is scope-less `validDelegate` (`IdtxExecutor.sol:123`). An agent paying the owner's toll under a scoped delegation cannot be expressed on chain.
2. **C2 — on-chain conjunction with an L1 recall attribute.** ERC-1056 attributes are event-only (AR-1; `ANALYSIS.md` §2) — no contract can read a recall attribute on chain; the conjunction forces an off-chain decision unless recall is re-encoded as an L0 claim or carried as an L4 proof.
3. **C4 — binding ZK admission to an owner-gated payment.** `admit` is relayer-open (`ZkVinGate.sol:92-114`), `payToll` is owner-only (`:72`); the repo has no construct to bind proof-of-admission to payment authority, and `admit` emits only an event, not a payment.
4. **A2 — reputation-as-state entirely.** Absent from the repo; deferred to ERC-8004.
5. **(Decision-intrinsic, carried from AC4)** cross-verifier cumulative-leakage gating is intrinsically off-chain (L5) and never an IDTx — relevant if a bounded-disclosure gate were added to any C-V2X/agentic flow.

**Benchmark-workload note (W3 tier).** All 13 are candidate W3 workloads. The 6 atoms (§1) are directly runnable workloads;
the 4 C-V2X and 3 agentic compounds are workload **definitions** whose runnable core is their implemented atoms — a measured
compound study (the races especially) is explicitly deferred (paper P5, `ANALYSIS.md` §6).
