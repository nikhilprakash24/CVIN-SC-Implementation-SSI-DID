# W-19 — ERC-735 claim holder

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** ERC-735 Claim Holder (EIP issue #735, draft, never an EIP); ERC-734 key manager (the MANAGEMENT role played by one owner); EIP-191, EIP-2 · **Code:** `1_blockchain-identity/contracts/ERC735/CVINVehicleClaimHolder.sol`; adapter `sandbox/options/erc-735/adapter.js` · **Register rows:** #25, #28, #34, #35, #36, #53 · **Drawings:** BP-106 · **Atlas:** — · **Defects:** D25 (a, b fixed; c an author decision)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

A claim is a statement somebody signs about a vehicle: this VIN belongs to this identity, this inspection passed,
this policy is in force. ERC-735 puts the claims *inside* the identity: one contract per vehicle holds its claims,
and anyone can ask the contract, in one read, whether an issuer has made a claim of a given kind. The repository's
`CVINVehicleClaimHolder` is that contract. Deploying it with the VIN is the act of creation
(`CVINVehicleClaimHolder.sol:293`); the contract address is the identifier; `vin` and `vinHash` never change
(`:229–232`); one `owner` address plays the ERC-734 MANAGEMENT key (`:235`, `:284`).

Precisely: the state is `claims[claimId]` with `claimId = keccak256(issuer, topic)` (`:248`, `:354`), an index
`claimIdsByTopic` (`:251`), an `(issuer, topic)` whitelist `authorizedIssuers` (`:254`, defect D25a) and a sticky
revocation set `revokedClaims` keyed by `keccak256(issuer, digest)` (`:261`, review-2 K-2). The owner anchors a claim
with `addClaim(topic, scheme, issuer, signature, data, uri)` (`:327`); the contract recovers the issuer from an
EIP-191 signature over `keccak256(this, topic, data)` on chain, at add time (`:627–660`). Verifiers read `getClaim`,
`getClaimIdsByTopic` and `claimExists` (`:477`, `:503`, `:516`). The owner or the issuer removes with
`removeClaim` (`:394`); the issuer revokes content, anchored or not, with `revokeClaimContent` (`:432`).

## 2. Why it is secure

**The guarantee.** A claim stored in a holder was signed by the issuer it names, over this holder's address, this
topic and this data; the holder's owner consented to anchoring it; a `VIN_ATTESTATION` names this holder's VIN; and
once the issuer has revoked the content it cannot be anchored again with the old signature.

**What it rests on.**

- *Issuer signature on chain (G2 against A2).* `_recoverSigner` (`:627`) requires a 65-byte signature, normalises
  `v`, rejects a high `s` (EIP-2, `:652–655`), prefixes the digest with `"\x19Ethereum Signed Message:\n32"` and
  `ecrecover`s; `addClaim` requires the result to equal `issuer`. A forged issuer signature reverts
  (`attack_results.csv`, ERC-735 row: 5 of 5 applicable cells defended; #28).
- *Holder consent (G1, G4).* `addClaim` and `removeClaim` are `onlyOwner` or issuer-gated (`:284`, `:394`): no
  issuer can push a claim into a vehicle's holder.
- *Issuer admission (G4).* Since D25a, `addClaim` requires `authorizedIssuers[issuer][topic]` unless
  `issuer == owner` (self-asserted claim). An impostor manufacturer certificate reverts with
  `issuer not authorized for topic` (option README, demo `authorisation-roles.js`).
- *VIN binding (G1).* Topic 1 requires the trailing `len(vin)` bytes of `data` to equal this holder's VIN
  (`_encodesHolderVin`, `:594`; D25b).
- *Sticky revocation (G3, in part).* An issuer-side removal or `revokeClaimContent` records
  `keccak256(issuer, digest)`; `addClaim` rejects that content afterwards, whatever the signature bytes (K-2).
- *Ledger properties (T1):* ordering, finality and faithful execution are inherited (W-27).

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| No nonce, expiry or chain id in the signed payload | an older, never-revoked claim for the same (issuer, topic) can be re-anchored after the issuer replaced it; the matrix grades replay PARTIAL (same-identity re-anchor is accepted, cross-identity is blocked by `address(this)` in the digest) | `:194–197`; `security_matrix.csv` ERC-735 row; `4_comparison-framework/security-analysis/README.md` |
| The whitelist says who the *owner* admits, not who is accredited | there is no global registry of manufacturers or inspectors; trust in an issuer is the owner's decision | option README (veracity) |
| Plaintext VIN | `string public vin` and `VehicleIdentityCreated` carry the VIN in clear; privacy VULNERABLE in the matrix (G7 not met) | `:229`; matrix |
| No identity-level revocation, no recovery, no renounce | a holder can never be marked revoked or made ownerless; a lost owner key is a lost identity (G6 not met) | `:34`; matrix Recovery VULNERABLE* |
| ERC-1271 issuers unsupported | a contract cannot be an issuer | `:167–168` |
| Signature scheme differs from the hybrid | EIP-191 here, raw digest in `CVINCombinedIdentity`; signatures are not portable between the two claim contracts | D25c (author decision); `:608–620` |

## 3. Why it is needed

The comparison needs the design in which the chain itself answers "does an authorised party vouch for this vehicle?"
in O(1), without an off-chain verifier (RQ2, RQ4). ERC-735 is that design in its purest form: the claim and its
signature live in the identity, and `getClaim` is the whole verification. What breaks without it: there is no
substrate in the comparison with on-chain claim storage and on-chain issuer-signature checking as a standard's own
model (the hybrid W-15 borrows exactly this half), so the cost of putting verification on chain, 298,358 gas per
claim against 0.142 ms off chain (#25, #27), could not be measured.

## 4. Why this choice

ERC-735 was one of the nine substrates chosen for the same-bench comparison (`COMPOSITION.md` Part I), as the
claim-centred pole of the design space: everything on chain, one contract per vehicle. It was not chosen as the
thesis's substrate; its measured position (the heaviest create of the nine, 1,757,893 gas, #25; dominated on every
criterion set, #36) is the evidence for why the hybrid keeps ERC-1056 for identity and takes only the claim model
from here. The alternative claim designs on the bench are ERC-1155's fungible credential balances (W-20) and
off-chain W3C credentials (W-10).

## 5. The standard build and its consequences

The standard build, as the draft describes it (standard text; not verified in this repository beyond what the
contract header quotes): an identity contract holding claims with `addClaim`, `removeClaim`, `changeClaim`,
`getClaim`, `getClaimIdsByTopic`; an asynchronous request-and-approve flow (`ClaimRequested`, then the key manager's
`approve`); authorisation delegated to ERC-734 keys with purposes; signature verification left to off-chain
verifiers; `claimId = keccak256(issuer, topic)`.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **One contract per vehicle.** Creation is a deployment, paid once per identity, and the heaviest of the nine: 1,757,893 gas (benchmark) or 1,757,893 (harness C1). | bad for cost; good for isolation (no shared registry to attack) | #25, #34; `gas_benchmark.json` ERC-735 `createIdentity` |
| S2 | **Claims are stored, not logged.** A verifier reads them in one call, from any contract. | good for composability and O(1) checks | `:477`; #36 criterion "O(1) on-chain credential check" |
| S3 | **Every claim write is heavy.** A new claim stores the data, signature and URI: 298,358 gas; an in-place update 83,341; removal 72,195 with refund. | bad for cost | #25; `gas_benchmark.json` notes |
| S4 | **Verification is off chain in the draft.** The draft stores the signature and leaves checking to readers, so an unchecked claim can sit in a holder. | bad for veracity unless the build adds the check (this one does) | header `:157–197` |
| S5 | **No key model of its own.** Keys are ERC-734's; a build without ERC-734 must substitute something (here: one owner). | depends | L1 report: `key-or-delegate` not applicable for `erc-735` |
| S6 | **No attribute store.** The closest analogue of an attribute is a claim. | bad for cheap data | L1 report N/A reason; benchmark `updateAttribute` note |
| S7 | **The lifecycle is the most expensive of all.** The 17-event MOBI VID lifecycle costs 5,797,561 gas (three events not applicable), 5.52× ERC-1056, with 149 zero→nonzero SSTOREs. | bad | #35; `tables/lifecycle_totals.csv` |
| S8 | **No cross-identity VIN uniqueness.** Each holder knows only its own VIN; nothing prevents two holders with one VIN. | bad for Sybil (matrix PARTIAL: deployment is cost-gated only) | option README; matrix |
| S9 | **Claims are per issuer per topic.** One claim per (issuer, topic); a second one updates the first. | depends | `:354` |
| S10 | **Nothing is a token.** Ownership moves with `transferOwnership`; nothing can be transferred away by a thief without the owner key. | good for theft (matrix PARTIAL: a stolen owner key still moves control) | L1 N/A reason for `transfer`; matrix |

## 6. Our build against the standard

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the draft interface `IERC735`, the four events, the claimId rule | `:18–140`, `:354` | like-for-like comparison | — |
| changed | one `owner` plays the ERC-734 MANAGEMENT key | `:8–13`, `:235`, `:284` | no ERC-734 contract needed | no key purposes, no multi-key control |
| changed | request/approve collapsed into synchronous `addClaim`; `ClaimRequested` still emitted | `:370–378` | one transaction per claim | the draft's approval step is gone |
| added | on-chain EIP-191 signature verification at add time, with EIP-2 low-s | `:627–660` | G2 on chain | 298,358 gas per claim (#25); ERC-1271 issuers excluded |
| added | `(issuer, topic)` whitelist (D25a) | `:254`, `:532–559` | G4: impostor issuers refused | one extra `authorizeIssuer` per (issuer, topic) first (demo: 48,317 gas, a demo observation, not a register row) |
| added | VIN binding on topic 1 (D25b) | `:594` | an attestation for another VIN refused | encoding rule to follow (trailing bytes) |
| added | sticky issuer revocation and `revokeClaimContent` (K-2) | `:261`, `:432` | the owner cannot re-anchor revoked content | no nonce or expiry still (`:194–197`) |
| omitted | `changeClaim`; a second `addClaim` updates in place and emits `ClaimChanged` | `:327` | smaller surface | — |
| omitted | `renounceOwnership`, identity-level revocation | header `:34` | — | G6 not met |

**Security goals, this build**

| Goal | Verdict | Evidence |
|---|---|---|
| G1 authenticity | met | harness 5/5 (#28) |
| G2 non-forgeability of claims | met on chain | `invalid issuer signature` revert; harness |
| G3 replay | partial: cross-identity blocked, same-identity re-anchor accepted | matrix Replay PARTIAL |
| G4 authorisation | met (owner; issuer per topic) | D25a; demos |
| G5 Sybil cost | partial: cost-gated by the 1,757,893-gas deployment, no VIN uniqueness across holders | matrix Sybil PARTIAL |
| G6 recoverability | not met | matrix Recovery VULNERABLE* |
| G7 PII | not met (VIN in clear) | matrix Privacy VULNERABLE; `:229` |
| G8 theft resistance | partial: no token to move; a stolen owner key moves control | matrix Identity theft PARTIAL |

**Research questions and hypotheses**

| Question | Contribution | Rows |
|---|---|---|
| RQ1 cost (H1) | the top of the create-identity spread (52,216 → 1,757,893, 33.7×) and of the lifecycle (5.52× ERC-1056) | #25, #35 |
| RQ2 security (H5) | the only pure claim design: strongest on claim non-forgeability, weakest on cost; dominated on every criterion set | #28, #36 |
| RQ3 compliance (H2) | no DID method of its own (`did:erc735` project-specific); the rubric scores interoperability low | `docs/DID_METHOD_RUBRIC.md` |
| H4 MOBI VID | Set A 8/11 (no U2/R4/D1), Set B 3/4 (no V1 issuer-key anchor) | #53 |

## 7. Detail

**State and cost.** `claims` (struct per claimId), `claimIdsByTopic` (array per topic, swap-and-pop on removal,
`:446`), `authorizedIssuers`, `revokedClaims`, `vin`, `vinHash`, `owner` (`:215–261`). The harness lifecycle shows
why the cost is what it is: 149 zero→nonzero SSTOREs for 17 events, against 8 for ERC-1056
(`tables/lifecycle_totals.csv`).

**The digest and the check** (`addClaim`, `:327`):

```
digest = keccak256(abi.encodePacked(address(this), topic, data))
signer = ecrecover("\x19Ethereum Signed Message:\n32" ‖ digest, v, r, s)     // EIP-191; low-s required (EIP-2)
require(signer == issuer); require(!revokedClaims[keccak256(issuer, digest)])
require(issuer == owner || authorizedIssuers[issuer][topic])
if topic == 1: require(_encodesHolderVin(data))
claimId = keccak256(issuer, topic); upsert; emit ClaimRequested + ClaimAdded, or ClaimChanged
```

**Removal and revocation.** `removeClaim(claimId)` by the owner deletes and records nothing (the owner merely stops
presenting); by the issuer it also records the content as revoked (`:394`). `revokeClaimContent(topic, data)` by the
issuer records the content whether or not it is anchored, and removes a matching anchored claim (`:432`).

**Measured operations** (`gas_benchmark.json`, ERC-735; #25): deployRegistry none (no shared registry);
createIdentity 1,757,893; addDelegateOrClaim (new claim) 298,358; updateAttribute (in-place claim update) 83,341;
revoke (`removeClaim`) 72,195; transferOwnership 28,812. L1 mechanisms (`L1-asymmetry.md`): create 1,757,893,
controller change 28,800, claim 322,950, revoke 78,143; key-or-delegate, attribute, transfer and signed-op not
applicable (reasons in the report). Harness (`tables/crud_gas.csv`, #34): C1 1,757,893, U3 318,054, V3 345,920,
V5 92,273, P1 294,868.

**Defects.** D25a and D25b fixed (whitelist, VIN binding; regression tests in
`test/L2-identity-system/per-option/ERC735/`); D25c (signature-scheme asymmetry with the hybrid) is the author's
decision, recorded in `_recoverSigner` and after-action report 05 F7.

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | `CVINVehicleClaimHolder.test.js` and the regression test; the L1 mechanisms for `erc-735`; five security cells | `L1-asymmetry.json` (create 1,757,893; controller change 28,800; claim 322,950; revoke 78,143); `attack_results.csv` 5/5 | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: 564 passing; L1 report identical in every cell |
| `gas-benchmark` | the ERC-735 column | #25 | same run: `gas_benchmark.json` identical in every cell |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npm run test:erc735
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-735/demos/claims.js          # issuer registry, forged and raw-digest signatures refused
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` (`CVIN_SEED`) | fixture keys of the L1 tests and demos | nothing: incidental inputs are seeded | every gas cell; the five security verdicts |
| the host | — | nothing (no latency is measured here) | every gas cell |

## 10. Open items

- D25c: one signature scheme for both claim contracts (EIP-191 recommended in after-action report 05 F7); the
  author's decision.
- Carried caveats: no nonce or expiry in the signed payload; the whitelist is the owner's, not an accreditation;
  plaintext VIN; no recovery.
