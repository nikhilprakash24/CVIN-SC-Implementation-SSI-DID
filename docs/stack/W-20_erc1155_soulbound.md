# W-20 — ERC-1155 soulbound credential

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** ERC-1155 Multi Token Standard with the Metadata URI extension; ERC-165; OpenZeppelin 5.0.2 `ERC1155` and `AccessControl` · **Code:** `1_blockchain-identity/contracts/ERC1155/CVINVehicleCredential1155.sol`; adapter `sandbox/options/erc-1155/adapter.js` · **Register rows:** #25, #28, #34, #35, #36, #53 · **Drawings:** BP-106, BP-403 · **Atlas:** — · **Defects:** D6, D7, D13 (fixed), D8 (first three parts fixed; the flat issuer role documented), D17 (upstream, note)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

A credential can be a token: a thing a vehicle holds, that an issuer gives and takes away, and that a reader counts.
ERC-1155 lets one contract manage many token kinds at once, so each kind can be a credential type (birth
certificate, registration, inspection, insurance, maintenance) and a vehicle is simply the address whose balances
say which credentials it holds. The repository's `CVINVehicleCredential1155` is that registry, with one deliberate
departure from the standard: the credentials are **soulbound**. The standard transfer functions always revert
(`CVINVehicleCredential1155.sol:451–463`), so a credential cannot be sold, lent or stolen by moving it; only an
issuer can move one, and only along paths that keep the VIN bound to the holder.

Precisely: token ids 1 to 5 are the named credential types and any id up to `MAX_CREDENTIAL_TYPE` = 255 is
accepted. `registerVehicle(vehicle, vin)` mints one BIRTH_CERT and binds `vehicleVIN[vehicle]` and
`vinHashToVehicle[keccak256(normalised vin)]` (`:158–169`); `issueCredential` mints a type to a registered vehicle
(`:190`); `revokeCredential` burns (`:212`); `issuerTransferCredential` moves one type and `issuerTransferIdentity`
moves the BIRTH_CERT with every held type in one `TransferBatch`, re-binding both indexes (`:249`, `:280`,
`:305`). A per-vehicle bitmap `_heldTypes`, maintained in `_update` (`:104`, `:474`), lets the contract enumerate
and move the held set atomically (`credentialTypesOf`, `:366`). Every write needs `ISSUER_ROLE`.

## 2. Why it is secure

**The guarantee.** A credential balance changes only by an issuer's transaction; the identity cannot be moved by
its holder or by anyone holding the holder's key; a credential is only ever held by a registered vehicle; and the
VIN indexes always point at the holder of the BIRTH_CERT.

**What it rests on.**

- *Issuer gate (G1, G4 against A1, A2).* `onlyRole(ISSUER_ROLE)` on every mutator (`:158`, `:190`, `:212`, `:249`,
  `:280`, `:319`). The harness's five applicable cells (unauthorised issuance, attribute write, claim, revocation,
  hijack) all revert (`attack_results.csv`, ERC-1155 row 5/5; #28).
- *Soulbound transfer (G8 against A3).* `safeTransferFrom` and `safeBatchTransferFrom` are `pure` overrides that
  revert for holders, operators and issuers alike (`:451–463`, D7). The matrix grades identity theft DEFENDED: a
  stolen vehicle key cannot move the identity token, the strongest theft posture of the token standards
  (`4_comparison-framework/security-analysis/README.md`).
- *Structural invariants (D8).* A non-BIRTH credential only to a registered vehicle (`:194`, `:266`); the
  BIRTH_CERT burned or moved alone only when nothing else is held (`:220`, `:262`); types bounded to 1..255
  (`:196`), so the held set is a bitmap.
- *VIN normalisation (G5 in part, D13).* `_normalizeVIN` upper-cases and checks 17 characters without I, O, Q
  (`:418–428`); the lower-cased twin of a VIN can no longer register a second identity; VIN-hash uniqueness is
  enforced at registration (`:169`).
- *Ledger properties (T1)* inherited (W-27).

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| One flat `ISSUER_ROLE` | any issuer may revoke or move a credential another issuer issued; the chain cannot tell issuers apart by competence | header `@custom:security`; D8 rest (author decision) |
| A credential is a balance, not a record | no issuer, date, expiry or subject is stored per unit; "revoked" and "never issued" read the same; who issued what is only in the logs | header; option README (veracity) |
| Plaintext VIN | `vehicleVIN` and `VehicleRegistered` carry the VIN in clear; privacy VULNERABLE (G7 not met) | matrix; `:158–169` |
| Recovery is issuer-mediated | an issuer can re-bind the identity to a fresh address (`issuerTransferIdentity`); there is no owner-side recovery; the matrix grades recovery PARTIAL | matrix; README |
| Replay not applicable | no signatures anywhere; authorisation is `msg.sender` and a role | matrix Replay N/A*; L1 `signed-op` not applicable |
| The identity address changes on resale | off-chain callers must key by the VIN hash, not the address | header; adapter |
| Contract vehicles must implement `IERC1155Receiver` | OpenZeppelin's acceptance check runs on mint and issuer transfer | header |
| Self-`setApprovalForAll` accepted | upstream OpenZeppelin behaviour; approvals grant nothing here | D17 |

## 3. Why it is needed

The comparison needs the design in which the identity cannot be stolen by moving it, and in which an authority
rather than the vehicle holds every pen (RQ2). ERC-1155 with the soulbound override is that design: the vehicle
never signs anything; issuers register, issue, revoke and re-bind. It is also the cheapest credential write on the
bench after ERC-1056's event: `issueCredential` 80,131 gas (#25, #34 U3) and a 17-event lifecycle of 1,261,575
gas, 1.20× ERC-1056 (#35), which is what makes it a member of the cost-plus-read-path Pareto frontier (#36). What
breaks without it: the theft-resistance axis of the matrix (G8) would have no substrate that meets it by design.

## 4. Why this choice

One of the nine substrates of the same-bench comparison (`COMPOSITION.md` Part I), chosen as the fungible-credential
pole: credentials as balances, held by an address, moved by issuers only. The soulbound override is the thesis's
decision (header: "an intentional application-level deviation from ERC-1155's free transferability"); the
alternative, free transferability as the standard has it, is what ERC-721 (W-16) and LSP8 (W-22) show, and the
matrix grades both VULNERABLE on identity theft for that reason.

## 5. The standard build and its consequences

The standard build: one contract, many token ids, fungible balances per (address, id), `safeTransferFrom` and
`safeBatchTransferFrom` by the holder or an approved operator, `balanceOf` and `balanceOfBatch`, a `uri(id)`
template, the `TransferSingle`, `TransferBatch`, `ApprovalForAll` and `URI` events, and a receiver hook for
contract recipients (standard text as summarised in `docs/smart-contracts/03-token-standards-erc721-erc1155-lsp8.md`).

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **Credentials are freely transferable.** Whoever holds the key moves the credential; identity theft by transfer is the standard's own semantics. | bad for G8 | matrix: ERC-721 and LSP8 VULNERABLE on identity theft; this build overrides it |
| S2 | **One registry for all vehicles.** Deployment is paid once (2,871,435 gas) and creation is a mint: 107,729. | good for cost | #25; `gas_benchmark.json` |
| S3 | **Balances are fungible.** A credential is a count, not a signed record; a reader learns *that* a type is held, not by whose word or until when. | bad for veracity; good for cost (80,131 per issuance) | header; #25 |
| S4 | **Batch reads and writes.** `balanceOfBatch`; `TransferBatch` for a sale | good | `:280`; demo `controller.js` |
| S5 | **A URI per token id, not per vehicle.** Metadata is per credential type; the standard has no per-holder data. | bad for attributes (the benchmark's attribute analogue is `setTokenURI`, 51,199) | #25 note; L1 `attribute` 96,478 (`L1-asymmetry.md`) |
| S6 | **No key model, no signatures.** Operators approve token moves; nothing is a verification key. | depends | L1 N/A reasons: `key-or-delegate`, `signed-op` |
| S7 | **Receiver hooks.** A contract holder must implement `IERC1155Receiver`. | depends | header |
| S8 | **Nothing vehicle-specific.** VIN binding, roles and invariants are the application's. | depends | §6 |

## 6. Our build against the standard

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the full ERC-1155 interface by inheritance (OpenZeppelin 5.0.2), ERC-165 | `:4–5`, `:500` | a stock indexer reads it | — |
| changed | **soulbound**: the two standard transfer entry points always revert, for everyone | `:451–463` (D7) | G8 met; a stolen key moves nothing | credentials cannot be presented by moving them; every move is an issuer transaction |
| added | `registerVehicle` (BIRTH_CERT = the identity exists), VIN indexes both ways, `vinHashOf`, `vehicleForVIN` | `:158`, `:387`, `:397` | an identity and a VIN lookup | plaintext VIN (G7) |
| added | `issueCredential`, `revokeCredential` with the D8 invariants | `:190`, `:212` | no orphaned credentials; deregistration only when empty | deregistration takes N+1 transactions |
| added | `issuerTransferCredential`, `issuerTransferIdentity`, `_rebindVIN` | `:249`, `:280`, `:305` | resale and issuer-mediated recovery that keep the VIN bound | the identity address changes on resale |
| added | `_heldTypes` bitmap in `_update`, `credentialTypesOf`, `MAX_CREDENTIAL_TYPE` | `:104`, `:366`, `:474` | enumeration and atomic moves | types bounded to 255 |
| added | `setTokenURI` emitting the standard `URI` event beside `CredentialURIUpdated` | `:319–324` (D8) | indexers see both | — |
| kept as is | one flat `ISSUER_ROLE` | header | simplicity | any issuer may revoke any issuer's credential (D8 rest) |
| omitted | ERC-5192 `locked()` | header | — | soulbound behaviour is not discoverable by interface id |

**Security goals, this build**

| Goal | Verdict | Evidence |
|---|---|---|
| G1 authenticity | met (issuer only) | harness 5/5 (#28) |
| G2 non-forgeability of claims | not applicable on chain (no signature; a credential is a balance) | matrix Replay N/A* |
| G3 replay | not applicable | same |
| G4 authorisation | met at the role level; not between issuers | D8 rest |
| G5 Sybil cost | met (issuer-gated; VIN-hash unique) | matrix Sybil DEFENDED |
| G6 recoverability | partial (issuer re-binds) | matrix Recovery PARTIAL |
| G7 PII | not met (VIN in clear) | matrix Privacy VULNERABLE |
| G8 theft resistance | **met** (soulbound) | matrix Identity theft DEFENDED |

**Research questions and hypotheses**

| Question | Contribution | Rows |
|---|---|---|
| RQ1 cost (H1) | second-cheapest lifecycle (1,261,575 gas, 1.20× ERC-1056, no VID-I attributes on chain); create 107,729 | #25, #35 |
| RQ2 security (H5) | the one substrate with theft resistance by design; on the cost-plus-read-path frontier | #28, #36 |
| RQ3 compliance | no DID method (`did:cvin:erc1155:…` formed by the adapter) | option README |
| H4 MOBI VID | Set A 8/11, Set B 4/4; two lifecycle events not applicable (no attributes, no delegates) | #53, #35 |

## 7. Detail

**State.** OpenZeppelin's balances and operator approvals; `vehicleVIN`, `vinHashToVehicle`, `_heldTypes`
(bitmap per address), per-type URI overrides (`:80–110`). The harness lifecycle makes 21 zero→nonzero SSTOREs
(`tables/lifecycle_totals.csv`).

**The paths that move a credential** (all `onlyRole(ISSUER_ROLE)`):

| Path | Precondition | Effect |
|---|---|---|
| `issueCredential(vehicle, type, amount)` `:190` | vehicle registered; type ≠ 1, ≤ 255; amount > 0 | mint |
| `revokeCredential(vehicle, type, amount)` `:212` | balance ≥ amount; for BIRTH_CERT, nothing else held | burn; for BIRTH_CERT, deregistration |
| `issuerTransferCredential(from, to, type, amount)` `:249` | from ≠ to; for BIRTH_CERT: `to` unregistered and `from` holds nothing else; otherwise `to` registered | one `TransferSingle`; VIN re-bound for BIRTH_CERT |
| `issuerTransferIdentity(from, to)` `:280` | from ≠ to; from registered; to unregistered | one `TransferBatch` of every held type; `IdentityRebound` |

**VIN normalisation** (`:418`): length 17, upper-case, the allowed set as a 256-bit mask; the check digit is not
verified (shared with W-16 and W-22, D13).

**Measured operations** (`gas_benchmark.json`, #25): deployRegistry 2,871,435; createIdentity 107,729;
updateAttribute (`setTokenURI`) 51,199; addDelegateOrClaim (`issueCredential`) 80,131; revoke 33,049;
transferOwnership (`issuerTransferCredential` of a bare BIRTH_CERT) 86,298. L1 (`L1-asymmetry.md`): create
107,729; controller change and transfer 89,793; attribute 96,478; claim 80,131; revoke 72,614; key-or-delegate and
signed-op not applicable. Harness (`tables/crud_gas.csv`, #34): C1 107,729; U3 80,131; V3 80,131; V5 33,049; U2,
D1 and P1 not applicable.

**Defects.** D6 (self-transfer deleted the VIN mapping), D7 (operator path bypassed the re-binding), D13 (VIN case)
fixed with regression tests; D8's first three parts fixed; the flat issuer role documented, the author's decision;
D17 upstream.

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | `CVINVehicleCredential1155.test.js` and regressions; L1 mechanisms for `erc-1155`; five security cells, the hijack cell defended by the D7 override's reason string | `L1-asymmetry.json`; `attack_results.csv` 5/5 (#28) | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: 564 passing; L1 report identical in every cell |
| `gas-benchmark` | the ERC-1155 column | #25 | same run: identical in every cell |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npm run test:erc1155
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-1155/demos/controller.js    # the soulbound reverts and the issuer paths
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` (`CVIN_SEED`) | fixture keys | nothing | every gas cell; the verdicts |
| the host | — | nothing | every gas cell |

## 10. Open items

- D8 rest: whether per-issuance issuer records should replace the flat role (changes the credential model); the
  author's decision.
- Carried caveats: plaintext VIN; a credential carries no issuer, date or expiry on chain; deregistration is
  reversible (the same VIN may register again); ERC-5192 not implemented.
