# W-21 — ERC-4337 vehicle account and minimal EntryPoint

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract (representative implementation)
**Standard:** ERC-4337 Account Abstraction, v0.7 shapes (`PackedUserOperation`, `IAccount.validateUserOp`, `getUserOpHash`); EIP-191 · **Code:** `1_blockchain-identity/contracts/ERC4337/CVINVehicleAccount.sol`, `1_blockchain-identity/contracts/ERC4337/CVINMinimalEntryPoint.sol`; adapter `sandbox/options/erc-4337/adapter.js` · **Register rows:** #25, #28, #34, #35, #36, #53 · **Drawings:** BP-106, BP-403 · **Atlas:** — · **Defects:** D15 (author decision)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

An account that is a contract, not a key. The vehicle's identifier is the contract's address, which never changes;
the key that signs for it can be rotated, and if it is lost a designated guardian can install a new one. Operations
reach the account either directly from the owner key or as *user operations*: signed packets that anyone may submit
to an EntryPoint contract, which asks the account to validate the signature and then executes the packet's call.
That is ERC-4337's identity property, and the one capability on the bench that no other substrate has: on-chain key
recovery without changing the identity.

Precisely, and as the contracts say of themselves: `CVINVehicleAccount` holds `owner`, an immutable `entryPoint`, a
`guardian` and an attribute store (`CVINVehicleAccount.sol:111–120`). It implements the canonical
`validateUserOp(userOp, userOpHash, missingAccountFunds)` (`:198`): callable by the EntryPoint only, it recovers
the signer from the EIP-191 envelope of `userOpHash` and returns 0 or `SIG_VALIDATION_FAILED` = 1 without
reverting, as the standard requires (`:220–237`). `execute`, `transferOwnership`, `setGuardian` and `setAttribute`
are gated to owner, EntryPoint or self (`:160`); `recoverOwner` to the guardian (`:313`).
`CVINMinimalEntryPoint` is, in its own words, a "SIMPLIFIED RESEARCH HARNESS — NOT the canonical ERC-4337
EntryPoint" (`CVINMinimalEntryPoint.sol:9`): one `handleOp` that rejects `initCode`, checks and bumps a plain
sequential nonce, requires validation to return 0, and calls the account with the packet's `callData`
(`:88–100`); and `getUserOpHash` in the v0.7 layout `keccak256(abi.encode(packedHash, address(this),
block.chainid))` (`:60`). **This is a representative implementation; its gas is a lower bound** (#25 note).

## 2. Why it is secure

**The guarantee.** Only a packet signed by the current owner key, for this account, this EntryPoint, this chain and
this nonce, is executed; the owner key can be replaced by the owner or, after loss, by the guardian, and the identity
address is unchanged by either.

**What it rests on.**

- *Signature over a bound hash (G1, G3 against A1, A2).* `userOpHash` binds the packed fields, the EntryPoint
  address and `block.chainid` (`CVINMinimalEntryPoint.sol:60–76`); the account requires `ecrecover` of the EIP-191
  envelope to equal `owner` (`CVINVehicleAccount.sol:220–237`); the EntryPoint requires `userOp.nonce ==
  nonces[sender]` and bumps it (`:90`). The matrix grades replay DEFENDED, the best replay posture on the bench
  (`4_comparison-framework/security-analysis/README.md`); the harness's five applicable cells revert
  (`attack_results.csv`, ERC-4337 row 5/5; #28).
- *Direct-call gate (G4).* `onlyOwnerOrEntryPoint` admits the owner, the EntryPoint or the account itself (`:160`);
  `validateUserOp` admits the EntryPoint only (`:203`).
- *Recovery (G6 against A3).* `recoverOwner(newOwner)` by the guardian installs a new key (`:313`); the matrix grades
  recovery DEFENDED, the only substrate with native on-chain key recovery.
- *Ledger properties (T1)* inherited (W-27).

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| A single guardian with instant, unbounded power | no timelock, threshold or owner veto; a compromised guardian is a takeover vector; `recoverOwner` leaves the guardian in place, so it is a permanent super-owner | D15 (author decision); README; matrix Identity theft PARTIAL |
| Attributes are self-asserted | only the owner (or the EntryPoint acting for the owner) writes attributes; third parties cannot; an odometer rollback is accepted and visible only in `AttributeChanged` logs | option README (veracity) |
| Privacy is application-dependent | the attribute store is public and unhashed; a VIN written there leaks (matrix Privacy PARTIAL) | matrix |
| Sybil is cost-gated only | deployment is permissionless at 759,088 gas (matrix Sybil PARTIAL) | #25; matrix |
| No low-s check, no `v` normalisation in the account | harmless here because the EntryPoint consumes a nonce per operation | `docs/smart-contracts/04-…md` (EIP-2 row) |
| What the harness omits | no bundler mempool or batching, no paymaster, no aggregation, no gas accounting, deposits, stakes or refunds, no `initCode` (so no counterfactual address), plain nonces, whole-transaction revert on inner failure | `CVINMinimalEntryPoint.sol:9–30`; `CVINVehicleAccount.sol` header items 1–5 |

## 3. Why it is needed

Key compromise is adversary A3 of the threat model, and goal G6 asks whether a compromised key must mean a lost
identity. Every other substrate on the bench answers yes (matrix Recovery VULNERABLE* or PARTIAL via an issuer);
ERC-4337 is the one that answers no, from the vehicle's own side. The comparison needs it to measure what that
answer costs: 759,088 gas to create, and 46,830 gas of indirection per operation routed through the EntryPoint
(#25), with a 17-event lifecycle of 2,221,290 gas, 2.11× ERC-1056 (#35). What breaks without it: RQ2's recovery axis
would be empty, and H5's frontier would lack the member that dominates the hybrid on all six criteria (#36).

## 4. Why this choice

One of the nine substrates (`COMPOSITION.md` Part I), the account-abstraction pole. The decision to build a minimal
EntryPoint rather than vendor the canonical one is recorded in both headers: the harness exists "solely to measure
the gas overhead of the 4337 indirection" (`CVINMinimalEntryPoint.sol:11–14`), so the measured overhead is a lower
bound and is stated as such everywhere it is cited (#25). The alternative, the canonical v0.7 stack with bundler
and paymaster, would have measured infrastructure the vehicle setting does not yet have.

## 5. The standard build and its consequences

The standard build (standard text as the contract headers summarise it): accounts validate `UserOperation`s;
bundlers collect them into `handleOps` on a canonical EntryPoint with nonces keyed by key and sequence, deposits,
paymasters, signature aggregation, and counterfactual deployment through `initCode` and a factory; gas limits are
enforced and refunded; a failed inner call emits `UserOperationRevertReason` and still consumes the nonce.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **The identifier is the account address and survives key change.** | good (G6) | `CVINVehicleAccount.sol` header; matrix Recovery DEFENDED |
| S2 | **The identity exists before its first transaction** (counterfactual CREATE2 address through `initCode`). | good in the standard; **not available in this harness** (`initCode` rejected) | `CVINMinimalEntryPoint.sol:89`; option README |
| S3 | **Creation is a contract deployment.** 759,088 gas here, without the factory. | bad for cost | #25 |
| S4 | **Every operation through the EntryPoint pays the indirection.** +46,830 gas per op here; the canonical EntryPoint adds gas accounting on top, so this is a lower bound. | bad for cost | #25 (`updateAttributeVia4337` 96,173 vs 49,343); #34 U5 141,767 = U3 + 47,116 |
| S5 | **The owner key needs no ether.** A bundler pays; a paymaster can sponsor (standard; the harness has no paymaster). | good for vehicles | option README |
| S6 | **Replay is bound to EntryPoint, chain and nonce.** | good (G3) | `:60–76`; matrix |
| S7 | **Recovery is a design choice of the account**, not of the standard; the standard gives programmable validation. | depends: this build chose a single guardian | `:313`; D15 |
| S8 | **No claims, no identity-level revocation.** The account persists; only the guardian can be cleared. | bad for revocation | L1 N/A reasons: `claim`, `revoke` |
| S9 | **The account is a general executor.** `execute` makes arbitrary calls with the account's funds. | depends | `:264` |

## 6. Our build against the standard

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | v0.7 `PackedUserOperation` shape, `IAccount.validateUserOp` signature, 0/1 return without revert, EIP-191 envelope (SimpleAccount pattern), v0.7 `getUserOpHash` | `CVINVehicleAccount.sol:51–78`, `:198–237`; `CVINMinimalEntryPoint.sol:60` | hash and validation compatibility with the standard | — |
| changed (harness) | `handleOp` for one operation; plain sequential nonce; whole-transaction revert on inner failure | `CVINMinimalEntryPoint.sol:88–100` | simple assertions; the indirection cost isolated | lower-bound gas; a failed op consumes no nonce, unlike the canonical EntryPoint |
| omitted (harness) | bundling, paymaster, aggregation, gas accounting, deposits, stakes, refunds, `initCode`, key-and-sequence nonces | header `:9–30` | — | no counterfactual address; no sponsorship measured |
| omitted (account) | `validAfter`/`validUntil` packing, factory deployment, paymaster, aggregation, EIP-1271 | header items 1–5 | — | — |
| added | `setAttribute` / `getAttribute` (ERC-725Y-flavoured store) | `:327`, `:336` | vehicle metadata on chain | self-asserted; public |
| added | `transferOwnership` (key rotation), `setGuardian`, `recoverOwner` | `:288`, `:300`, `:313` | G6 | single guardian, instant (D15) |

**Security goals, this build**

| Goal | Verdict | Evidence |
|---|---|---|
| G1 authenticity | met | harness 5/5 (#28) |
| G2 non-forgeability of claims | not applicable (no claim model) | L1 N/A |
| G3 replay | met (EntryPoint, chain id, nonce) | matrix Replay DEFENDED |
| G4 authorisation | met (owner, EntryPoint, self; guardian for recovery) | `:160`, `:314` |
| G5 Sybil cost | partial (cost-gated, 759,088 gas) | matrix Sybil PARTIAL |
| G6 recoverability | **met** (the only one) | matrix Recovery DEFENDED |
| G7 PII | partial (application-dependent) | matrix Privacy PARTIAL |
| G8 theft resistance | partial: no token; a stolen owner key or a compromised guardian takes control | matrix Identity theft PARTIAL |

**Research questions and hypotheses**

| Question | Contribution | Rows |
|---|---|---|
| RQ1 cost (H1) | create 759,088; indirection +46,830 per op (lower bound); lifecycle 2,221,290, 2.11× ERC-1056 | #25, #34, #35 |
| RQ2 security (H5) | best all-round posture in the matrix; the only native recovery; dominates the hybrid on all six criteria | #28, #36 |
| RQ3 compliance | no DID method of its own; bundler and wallet tooling exist for the canonical stack, not this harness | `docs/DID_METHOD_RUBRIC.md` |
| H4 MOBI VID | Set A 11/11, Set B 4/4; admitted in the strict sense | #53 |

## 7. Detail

**The user-operation flow** (as in `docs/smart-contracts/04-account-claim-identity-erc725-735-4337-combined.md`,
sequence diagram, and demo `signed-execution.js`):

```
hash   = keccak256(abi.encode(keccak256(packed fields of userOp), address(entryPoint), block.chainid))
sig    = owner.signMessage(hash)                                   // EIP-191 envelope
handleOp(userOp): require initCode empty; require nonce == nonces[sender]; nonces[sender]++
                  validateUserOp(userOp, hash, 0) must return 0    // ecrecover(EIP-191(hash)) == owner
                  sender.call(userOp.callData)                     // revert bubbles; whole tx reverts
emit UserOperationHandled(hash, sender, nonce, true)
```

**Recovery** (`:300–320`): `setGuardian(g)` by the owner; `recoverOwner(newOwner)` by `g` sets `owner` and emits
`OwnerRecovered`; the guardian stays set (D15).

**Measured operations** (`gas_benchmark.json`, #25): deployRegistry (EntryPoint) 456,294; createIdentity 759,088;
updateAttribute (direct) 49,343; updateAttributeVia4337 96,173 (indirection 46,830); addDelegateOrClaim
(`setGuardian`) 47,557; revoke (`setGuardian(0)`) 25,429; transferOwnership (key rotation) 28,539. L1
(`L1-asymmetry.md`): create 759,088; controller change and transfer 28,527; key-or-delegate 47,569; attribute 94,471;
signed-op 69,393; claim and revoke not applicable (reasons in the report). Harness (`tables/crud_gas.csv`, #34): C1
808,431; U3 94,651; U5 141,767; D1 25,429; X1 39,242.

**Defects.** D15: the guardian persists after recovery and the harness rolls back the nonce on inner revert; the
author decides whether to clear the guardian on recovery or document the model.

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | `CVINVehicleAccount.test.js` (handleOp, nonce, rotation, guardian recovery); L1 mechanisms for `erc-4337`; five security cells, including non-guardian `recoverOwner` reverting | `L1-asymmetry.json`; `attack_results.csv` 5/5 (#28) | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: 564 passing; L1 report identical in every cell |
| `gas-benchmark` | the ERC-4337 column, including the indirection pair | #25 | same run: identical in every cell |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npm run test:erc4337
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-4337/demos/signed-execution.js   # replay, foreign signer, raw digest, future nonce, inner revert
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` (`CVIN_SEED`) | fixture keys | nothing | every gas cell; the verdicts |
| the host | — | nothing | every gas cell |

## 10. Open items

- D15: guardian as permanent super-owner, or cleared on recovery; the author's decision.
- Carried caveats: representative EntryPoint, gas a lower bound; no counterfactual deployment in this harness;
  attributes self-asserted; no EIP-1271.
