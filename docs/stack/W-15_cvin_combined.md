# W-15 — CVIN-Combined hybrid

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** thesis-defined composition of ERC-1056 (event identity) and ERC-735 (on-chain claims) · **Code:** `1_blockchain-identity/contracts/CVINCombined/CVINCombinedIdentity.sol` (577 lines); adapters `sandbox/options/cvin-combined/adapter.js`, `1_blockchain-identity/benchmarks/adapters/cvin.adapter.js` · **Register rows:** #25, #28, #34, #35, #36, #53, #54 · **Drawings:** BP-105 (section through the hybrid), BP-106 · **Atlas:** — (the atlas registers it under the SCF rows of the hybrid) · **Defects:** D22 (fixed in part; rest open), D26 (open)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

The thesis's own substrate. It answers one question the eight standards leave open: can a vehicle have the cheap, implicit, event-logged identity of ERC-1056 (W-14) for its everyday life, and still carry a small set of safety-critical facts (its VIN, its type approval, its last inspection) that another contract can check in one read, without replaying an event log? The hybrid puts both in one shared registry: every address is an identity, its controller, delegates and attributes are ERC-1056 events, and its claims are ERC-735-style records stored in contract state after the issuer's signature has been verified at the moment the claim is added.

Precisely: `CVINCombinedIdentity` (`CVINCombinedIdentity.sol:70`) holds the ERC-1056 half as `_owners` (`:86`), `delegates` (`:90`) and `changed` (`:98`), with the three ERC-1056 event shapes (`:132–158`) and the mutators `changeOwner` (`:245`), `addDelegate` (`:262`), `revokeDelegate` (`:279`), `setAttribute` (`:315`), `revokeAttribute` (`:330`) and the views `identityOwner` (`:233`), `validDelegate` (`:295`). The claim half is `_claims` (`:113`), `_claimIdsByTopic` (`:116`) and `revokedClaims` (`:123`), with `addClaim` (`:359`), `removeClaim` (`:411`), `revokeClaimContent` (`:448`), `getClaim` (`:490`), `getClaimIdsByTopic` (`:514`) and `hasValidClaim` (`:529`). One modifier, `onlyIdentityOwner` (`:222`), gates both halves. There are no `…Signed` meta-transactions and no `nonce` (group document `docs/smart-contracts/04-…md`, standards table, ERC-1056 row).

## 2. Why it is secure

**The guarantee.** Only the identity's controller changes its keys, attributes or anchored claims; a claim is stored only if the named issuer's signature over (registry, identity, topic, data) verifies on chain; once an issuer has revoked signed content, no controller can anchor it again; and every stored claim is readable by any contract in one call.

**What it rests on.**

- *Authorisation (G1, G4).* `onlyIdentityOwner(identity)` (`:222`) requires `msg.sender == identityOwner(identity)` on every mutator of both halves; `removeClaim` additionally admits the claim's issuer (`:411`). The security harness's five applicable cells for CVIN-Combined (unauthorised attribute write, unauthorised delegate or claim, unauthorised revocation, identity hijack, signature replay) all revert with the documented reason (`attack_results.csv`, CVIN-Combined 5/5; #28).
- *Claim binding (G2).* The digest is `keccak256(abi.encodePacked(address(this), identity, topic, data))` (`:554`), so a signature is good for one registry, one identity, one topic and one payload; the signer is recovered with raw `ecrecover` (`:575`) and must equal the named issuer before storage (`:359–380`). The demo `claims.js` shows an EIP-191 signature, a wrong identity, tampered data, a 64-byte signature, a scheme other than 1 and a zero issuer all rejected (option README).
- *Sticky issuer revocation (G2, review 02 K-2).* `revokeClaimContent` marks `keccak256(issuer ‖ digest)` (`:449`) and `addClaim` refuses any content so marked (`:376`); an owner-side `removeClaim` is a removal, not a revocation, and the controller may re-anchor the issuer's old signature (option README, controller demo).
- *O(1) on-chain check.* `hasValidClaim(identity, topic, issuer)` reads one slot keyed by `keccak256(issuer ‖ topic)` (`:537`) and returns false for a zero issuer (K-11).
- *Ledger properties (T1).* As W-14 §2; the hybrid adds nothing to and loses nothing of the chain's ordering and finality.

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| No issuer registry and no VIN binding | any key may issue a manufacturer or VIN claim about any identity; a verifier must name the issuer it trusts (`hasValidClaim` takes one) | `:61`; option README (impostor accepted in `authorisation-roles.js`); contrast W-19's D25a/b fixes |
| Raw-digest signatures are not portable | a signature made for the ERC-735 holder (EIP-191) is rejected here and the reverse | `:66`; group document EIP-191 row |
| No EIP-2 low-s check | a malleated signature is stored verbatim; revocation keys on the digest, so a malleated copy of revoked content is still blocked | `:63`; D22 rest |
| No meta-transactions | a vehicle without ether cannot act through a relayer | group document, ERC-1056 row |
| `changeOwner(id, 0)` restores self-control | as W-14 | `:64`; D26 |
| No identity-level revocation | per delegate, per attribute, per claim only | option README |
| Claims do not advance `changed` | a did:ethr-style walk sees DID events only; claim history is its own `DIDClaimChanged` filter | K-6 / decision M-A; D22 fixed part |

## 3. Why it is needed

The eight standards split along one line (BP-106, `asymmetry.md`): the ones with on-chain claims (ERC-735, ERC-1155, MOBI VID) create an identity at 107,729 to 1,757,893 gas, and the ones that create cheaply (ERC-1056 at 52,594) keep no claim a contract can read (`gas_benchmark.json`; #25). A vehicle's safety-critical peers (a toll gate, a charging post, a signal controller, W-25's identity-dependent transactions) need a one-read answer to "is this vehicle type-approved and inspected?"; its everyday life (key rotation, service endpoints, hundreds of attribute writes) needs the event price. The hybrid exists to pay the claim price only when a claim is needed, which is H5's frontier claim (RQ2 with RQ1). Without it the thesis has a frontier with no point on its favourable corner to test.

## 4. Why this choice

The composition was the author's design decision (`docs/ORIGINAL_PROMPT_AND_DIRECTION.md` line 118: "ERC-1056 + ERC-735 hybrid lies on the Pareto frontier", stated as H5 before measurement). The alternatives were built: a pure claim holder per vehicle (W-19) and a pure event registry (W-14). The choice of one shared registry rather than a per-vehicle contract follows W-14's: no deployment per identity, implicit creation, one address space. The choice of raw-digest signing mirrors ERC-1056's meta-transaction convention (an HSM or `signingKey`, not `personal_sign`); the choice not to carry an issuer registry keeps the claim half at the standard's shape and leaves accreditation to the verifier (option README, "Veracity"). What the measurement then showed (§6.4) is that the corner is favourable on fidelity per gas and on the read path, and not on lifetime cost (#35, #36).

## 5. The standard build and its consequences

There is no published standard for the composition; the two halves are standards. The standard build here is "ERC-1056 as upstream, plus ERC-735's claim interface as drafted, in one contract". Consequences of that composition, each observed on this code:

| # | Consequence | Direction | Evidence or source |
|---|---|---|---|
| S1 | Creation is implicit and free, as in ERC-1056; the first write is the first key or, after an OEM pre-signs the VIN claim, a trusted claim anchoring. | good | `gas_benchmark.json`: createIdentity 52,216 (first `setAttribute`); L1 `create` 0; demo `offchain-creation.js` |
| S2 | Everyday operations cost ERC-1056 money: update 35,116, transfer (`changeOwner`) 51,747. | good | `gas_benchmark.json` (#25); L1 controller-change 68,835, attribute 51,622 |
| S3 | A claim costs ERC-735 money: `addClaim` 291,977, L1 claim 316,465; removal 73,248 with a storage refund. | bad on the claim path, by design | `gas_benchmark.json`; `L1-asymmetry.md` |
| S4 | Claims are O(1) readable on chain and signature-checked once, at anchoring. | good | `:529–540`; option README |
| S5 | Issuer accreditation is not the registry's business: any signer can issue. | bad unless the verifier names its issuer | `:61` |
| S6 | Two halves share one controller, so a controller change moves keys and claims together. | good | demo `controller.js` |
| S7 | The ERC-1056 half carries no meta-transactions and no nonce. | bad for relayed use | group document |
| S8 | Lifetime cost sits in the middle: 2,559,537 gas over 17 MOBI VID events, 2.44× ERC-1056, because every anchored credential is a claim (event 3: 294,157 gas against 33,918 on ERC-1056). | bad | #35; `lifecycle_gas.csv`, `lifecycle_totals.csv` (81 zero→nonzero SSTOREs against 8) |
| S9 | Full MOBI VID fidelity at the lowest birth and lifecycle gas of any 5/5 backend: birth 51,766, lifecycle event 34,690, third-party attestation 336,896. | good | `mobi_vid_backends.csv` (fidelity 5/5; ERC-735 295,242 / 295,277 / 295,289; MOBI-VID-V2 column as the sweep recorded it, 299,143 → 299,165 and 307,210 → 307,254 after WM-2 C2 (#25, #26), third-party 215,428) |
| S10 | Under the six-criterion dominance analysis the hybrid is dominated by ERC-4337 on all six and by five substrates on cost alone. | bad for the strong form of H5 | #36 |

## 6. Our build against the standard

### 6.1 The two halves, against their standards

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept (ERC-1056) | `identityOwner`, `changeOwner`, `addDelegate`, `revokeDelegate`, `validDelegate`, `setAttribute`, `revokeAttribute`, the three event shapes with `previousChange`, the `changed` pointer | `:233–337` | a did:ethr-style walk works on the DID events | — |
| omitted (ERC-1056) | the five `…Signed` functions and `nonce` | — | a smaller contract (deploy 1,531,487 against 958,726 for the registry alone, `gas_benchmark.json`) | no relayed path (#34: only ERC-1056 pure and ERC-4337 have one) |
| changed (ERC-1056) | `revokeDelegate` sets `validTo = block.timestamp` rather than 0 | `:279`, `:65` | — | the slot keeps a value (no refund); `validDelegate` is false in the same block |
| kept (ERC-735 style) | `claimId = keccak256(issuer ‖ topic)`, `getClaim`, `getClaimIdsByTopic`, `addClaim`/`removeClaim`, the four claim fields | `:357`, `:380`, `:490–527` | the draft's shape | the events `ClaimAdded`/`ClaimRemoved` differ from the draft's signatures (they add `identity`; group document) |
| added | on-chain `ecrecover` of the issuer's raw digest at `addClaim`; `hasValidClaim`; `DIDClaimChanged` | `:359–380`, `:529`, `:178` | O(1) trust decisions on chain | 291,977 gas per claim |
| added (K-2) | `revokeClaimContent` and `revokedClaims` keyed on `keccak256(issuer ‖ digest)` | `:448–462`, `:123` | an issuer can withdraw signed content for good | one slot per revocation |
| fixed (D22, K-6) | claim operations no longer advance `changed`; `DIDClaimChanged.previousChange` is a correlation value | `:397–402`, `:458–459`; NatSpec `:160–177` | the did:ethr walk is never cut by a claim block | claim history needs its own filter |
| fixed (K-11) | `hasValidClaim` false for `issuer == 0` | `:529` | an empty slot is not a claim | — |

### 6.2 Security goals

| Goal | This build | Evidence |
|---|---|---|
| G1 authenticity | met | harness 5/5 (#28) |
| G2 non-forgeability of claims | met for binding and sticky revocation; **not met for issuer accreditation** (any key may issue) | `:61`; matrix Replay PARTIAL, Privacy PARTIAL (`security_matrix.csv`) |
| G3 replay | met for claims (digest binds registry, identity, topic, data); no signed operations to replay | harness Signature replay DEFENDED |
| G4 authorisation integrity | met (one controller; issuer may remove its own claim) | `:222`, `:411` |
| G5 Sybil cost | not met (0 gas per identity) | matrix Sybil VULNERABLE, cost proxy 52,216 |
| G6 recoverability | not met | matrix Recovery VULNERABLE* |
| G7 PII confidentiality | partial: nothing stored unless a VIN claim is anchored, and then the VIN is in the claim's `data` | matrix Privacy PARTIAL; demo `vin-linkage.js` |
| G8 theft resistance | partial: a stolen controller key moves keys and claims together; no token | matrix Identity theft PARTIAL |

### 6.3 Research questions and hypotheses

| Question | What this component contributes | Rows |
|---|---|---|
| RQ1 cost (H1) | the cheapest create of the table (52,216) and ERC-1056 cost on the common path; the claim price only on the claim path | #25; `gas_benchmark.json` |
| RQ2 security (H5) | the frontier's favourable corner on fidelity per gas (5/5 at the lowest birth and lifecycle gas of any full-fidelity backend); dominated on the six-criterion analysis | `mobi_vid_backends.csv`; #36 |
| RQ3 compliance (H2) | the DID half resolves with a did:ethr-style walk (demo `did-resolution.js`); no separate conformance run on this contract | — |
| RQ4 real-time (H3) | not in the message path; `hasValidClaim` is the O(1) on-chain gate W-25 and the atlas's IDTx use | #36 criterion 6 |
| H4 MOBI VID generalises | Set A 11/11 (12/12 less X1 in #54); Set B 5/5 | #53, #54 |
| H5 hybrid on the frontier | supported on fidelity per gas; **not** on the six-criterion dominance (stated with the scope #36 requires, D46) | #35, #36 |

## 7. Detail

### 7.1 State

| Variable | Line | Half | Note |
|---|---|---|---|
| `_owners[identity]` | `:86` | ERC-1056 | zero = self |
| `delegates[identity][type][delegate]` | `:90` | ERC-1056 | `validTo`; revocation writes `block.timestamp` |
| `changed[identity]` | `:98` | ERC-1056 | head of the DID event chain; claims do not touch it |
| `_claims[identity][claimId]` | `:113` | claims | `Claim{topic, scheme, issuer, signature, data, uri}` |
| `_claimIdsByTopic[identity][topic]` | `:116` | claims | swap-and-pop on delete (`:464`) |
| `revokedClaims[keccak256(issuer ‖ digest)]` | `:123` | claims | sticky |

Lifetime writes: 81 zero→nonzero SSTOREs over 17 events, against 8 for ERC-1056 and 149 for ERC-735 (`lifecycle_totals.csv`).

### 7.2 The claim digest and its check

```
digest  = keccak256(abi.encodePacked(address(this), identity, topic, data))     // :554
signer  = ecrecover(digest, v, r, s)                                             // :575, raw, no EIP-191 prefix
require(signer == issuer && issuer != 0 && scheme == 1)
require(!revokedClaims[keccak256(abi.encodePacked(issuer, digest))])            // :376
claimId = keccak256(abi.encodePacked(issuer, topic))                             // :380
```

A second `addClaim` for the same (issuer, topic) overwrites in place and emits `ClaimAdded` again (no `ClaimChanged`; option README). `_recoverRawDigest` returns zero on a bad length or `v` (`:557–576`).

### 7.3 Resolution

The adapter's `resolve` walks `changed` → `previousChange` over the DID events, then reads the identity's `DIDClaimChanged` filter and merges by block; since K-6 the range-scan fallback the adapter kept for cut chains stays idle (option README, lifecycle demo). BP-105 draws the two halves; BP-201 the walk.

### 7.4 Defects

| Defect | What | Status |
|---|---|---|
| D22 | claims cut the `changed` chain; `revokeDelegate` stores a timestamp; no low-s guard; no identity-level revocation | first part fixed (K-6); the rest open |
| D26 | zero owner restores self-control | open, author decision |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | `CVINCombinedIdentity.test.js` and `.regression.test.js` (raw-digest claims, the `changed` chain, K-6, K-11); the nine L1 mechanisms for `cvin-combined`; five security cells | `L1-asymmetry.json` (create 0; controller 68,835; delegate 72,284; attribute 51,622; claim 316,465; revoke 70,883); `attack_results.csv` 5/5 | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: 564 passing; L1 report identical in every cell |
| `gas-benchmark` | the CVIN-Combined column | #25: deploy 1,531,487; create 52,216; update 35,116; claim 291,977; revoke 73,248; transfer 51,747 | same report: identical in every cell |

The MOBI backend sweep (`mobi_vid_backend_sweep.js`) and the metrics harness (`npm run metrics`) also exercise it; the `full` profile runs the harness.

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/cvin-combined/demos/claims.js        # the signature negatives
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/cvin-combined/demos/offchain-creation.js
cd 1_blockchain-identity && npx hardhat run scripts/mobi_vid_backend_sweep.js                         # rewrites 4_comparison-framework/results/mobi_vid_backends.*
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` | fixture keys of the L1 tests and demos | nothing in gas (incidental inputs are seeded) | every cell |
| the claim's `data` length | `addClaim` gas (calldata and storage grow with the payload) | the claim cells, if you change the demo's payload | the identity-half cells |

## 10. Open items

- D22's remaining parts and D26 (author decisions); whether an issuer registry belongs in the hybrid (the thesis keeps accreditation with the verifier).
- The H5 wording: "favourable corner on fidelity per gas", with #36's six-criterion result stated beside it (D46).
