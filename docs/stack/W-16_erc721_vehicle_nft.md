# W-16 — ERC-721 vehicle NFT

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** ERC-721 (final), with OpenZeppelin Contracts 5.0.2 `ERC721`, `ERC721URIStorage`, `ERC721Enumerable`, `AccessControl`; ERC-2981 on the two DID variants · **Code:** `1_blockchain-identity/contracts/ERC721/CVINVehicleNFT.sol` (566 lines, the measured contract), `CVIN_NFT_DID_ERC721.sol`, `CVIN_NFT_DID_ERC721_Monolithic.sol`; adapter `sandbox/options/erc-721/adapter.js`, `1_blockchain-identity/benchmarks/adapters/erc721.adapter.js` · **Register rows:** #3, #6, #25, #28, #30, #34, #35, #36, #53 · **Drawings:** BP-106, BP-403, BP-501 · **Atlas:** IMP-L7.3-05 (toll) · **Defects:** D9 (fixed), D13 (fixed), D14 (open)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

The most familiar way to put a vehicle on a chain: mint it as a non-fungible token. Whoever holds the token controls the identity; the manufacturer mints it; the VIN, make, model, year and colour live in the token's metadata; service records and every change of hands are written beside it. A sale is a token transfer.

Precisely: `CVINVehicleNFT` (`CVINVehicleNFT.sol:52`) is one shared collection. State: `vinToTokenId` and `tokenIdToVIN` (`:71`, `:75`), `vehicleMetadata` (`:92`, a struct with `active`), `transferHistory` (`:105`, an array of records per token), `serviceRecords` (`:109`). Roles: `MANUFACTURER_ROLE`, `INSPECTOR_ROLE`, `SERVICE_CENTER_ROLE` over OpenZeppelin `AccessControl`. Functions: `mintVehicle` (`:184`), the `_update` hook that appends a transfer record (`:248`), `addServiceRecord` (`:279`), `deactivateVehicle` (`:347`), `getVehicleDID` (`:376`, a `did:nft:erc721:<address>:<id>` string), the VIN lookups (`:394`, `:408`), and the inherited ERC-721 surface. The two DID variants are plain Ownable collections with caller-chosen token ids, ERC-2981 royalties and, on `CVIN_NFT_DID_ERC721`, a toll scenario (`recordEntry`, `payToll`); they carry no VIN (group document `docs/smart-contracts/03-…md` §2–3).

## 2. Why it is secure

**The guarantee.** Only a manufacturer mints; only the token's holder or an approved party moves it; only a service centre writes a record; only the admin deactivates; the VIN is unique and normalised; and every transfer is recorded twice, in storage and in the log.

**What it rests on.** OpenZeppelin's `_update` authorisation (`ownerOf`, approvals, operators) and `AccessControl` role checks on `mintVehicle`, `addServiceRecord`, `deactivateVehicle` (`:184`, `:279`, `:347`); the VIN normaliser `_normalizeVIN` (`:482`; D13: 17 characters, upper-cased, no I, O or Q, check digit not enforced) with a uniqueness check before mint; the mint ordering fix (`:181–208`: VIN maps written before `_safeMint` so a re-entering manufacturer-role receiver cannot mint the same VIN twice; `mintReentrancy.regression.test.js`). Harness: five applicable cells defended (unauthorised issuance, attribute write, delegate or claim, revocation, hijack; `attack_results.csv` 5/5; #28).

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| Ownership is control (G8 not met) | a stolen holder key moves the whole identity with a standard `transferFrom`; nothing distinguishes a sale from a theft | matrix Identity theft VULNERABLE (`security_matrix.csv`) |
| No signed data (G2 not applicable) | service records and URIs are free-form strings written by role holders; nothing is signed; `INSPECTOR_ROLE` gates nothing | `:46`; D14; L1 N/A reason for `claim` |
| Deactivation is advisory | `active=false` blocks neither transfers nor records, and cannot be undone; there is no burn | `:42`; D14 |
| VIN in clear (G7 not met) | the VIN is a `string` mapping key and a struct field | matrix Privacy VULNERABLE |
| No recovery (G6) | — | matrix Recovery VULNERABLE* |
| Unbounded arrays | whole-array getters of history and records can exceed view gas | `:44` |
| `did:nft` is a string | lower-case, unchecksummed; no DID document, no resolver on chain | `:48`; group document |

## 3. Why it is needed

As the comparator the field most often proposes (an NFT per vehicle), and as the design that makes ownership transfer first-class: `transferHistory` and `getOwnershipChain` are on-chain data, which no event-only substrate offers (option README, "Veracity"). It is the standard against which H1's ratio is stated (RQ1): `mintVehicle` 545,101 gas against ERC-1056's 52,594 bare create, 10.4×, and 6.9× with the VIN bound on both sides (#6, #25).

## 4. Why this choice

The thesis compares, so ERC-721 is built because it is the common proposal, not because it was chosen. Three contracts exist because the question "what does OpenZeppelin cost?" was asked: the measured `CVINVehicleNFT` (OZ, VIN-bound), a thin OZ collection, and a hand-written monolithic one with the same surface (group document §3). Only the first is in the nine-standard table.

## 5. The standard build and its consequences

The standard build is OpenZeppelin 5.0.2's `ERC721` with the `URIStorage` and `Enumerable` extensions and `AccessControl`, as inherited here. Consequences of building the vehicle identity as that token:

| # | Consequence | Direction | Evidence or source |
|---|---|---|---|
| S1 | Creation is a mint: a transaction by a role holder, never implicit. | bad for cost; good for Sybil cost (issuer-gated) | `gas_benchmark.json` createIdentity 545,101; matrix Sybil DEFENDED; L1 N/A "off-chain creation" |
| S2 | The identifier is the token id; the controller is whoever holds it; control moves with the token. | good for sales; bad for theft (S1 of §2) | `:248`; matrix |
| S3 | Metadata, history and records are storage: readable by contracts, paid for in slots. | good for the read path; bad for lifetime cost | `lifecycle_totals.csv`: 92 zero→nonzero SSTOREs over 17 events against 8 on ERC-1056; #30: 2,706,685 gas, 2.58× ERC-1056 |
| S4 | Enumerable adds per-owner and global indexes on every transfer. | bad for transfer gas | `gas_benchmark.json` transferOwnership 174,670 (with the history record); L1 transfer 179,562 |
| S5 | Approvals delegate transfer rights, not verification keys; there is no key or delegate model. | depends: not an identity primitive | L1 N/A `key-or-delegate`; `gas_benchmark.json` addDelegateOrClaim 48,302 is `approve` |
| S6 | No claims: records are unsigned. | bad for veracity | L1 N/A `claim` |
| S7 | Deployment is heavy (OZ inheritance). | bad once per collection | `gas_benchmark.json` deployRegistry 2,787,288 |
| S8 | Safe-transfer receiver hooks run arbitrary code during mint and transfer. | depends: a re-entrancy surface, closed for mint by the ordering fix | `:181`; regression test |
| S9 | A standard wallet and indexer already understand the token. | good for interoperability | group document, ERC-721 row |

## 6. Our build against the standard

### 6.1 Kept, changed, added, omitted

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the full ERC-721, Metadata, Enumerable and AccessControl surface through OZ 5.0.2 | `:52`, inherited | compliance by inheritance | gas (S4, S7) |
| added | VIN maps both ways, ISO 3779 normalisation and uniqueness | `:71–75`, `:482`, `:184` | one vehicle per VIN; a lookup from the VIN (W-04 starts there) | plaintext VIN |
| added | `VehicleMetadata` struct with `active`; `deactivateVehicle` | `:92`, `:347` | a status flag | advisory only (D14) |
| added | transfer history in `_update`; `getOwnershipChain` | `:248`, `:324` | first-class ownership chain | 174,670 gas per transfer; unbounded array |
| added | service records and three roles | `:109`, `:279`, `:447–463` | lifecycle annotations | unsigned; `INSPECTOR_ROLE` dead (D14) |
| added | `getVehicleDID` string | `:376` | a name | not a DID method with a document |
| changed | mint ordering: VIN maps before `_safeMint` | `:181–208` | closes the re-entrant double mint | metadata still empty during the callback |
| fixed | D13 VIN normalisation (lower-cased VIN minted a second identity) | `:482` | — | — |
| fixed (DID variant) | D9: `payToll` reverts after `renounceOwnership` instead of burning ether | `CVIN_NFT_DID_ERC721.sol` `payToll` | — | — |

### 6.2 Security goals

| Goal | This build | Evidence |
|---|---|---|
| G1 authenticity | met (roles, `ownerOf`, approvals) | harness 5/5 |
| G2 claims | not applicable (no signed claim) | L1 N/A |
| G3 replay | not applicable (no signed operation) | `attack_results.csv` Signature replay — |
| G4 authorisation | met (roles) | harness |
| G5 Sybil cost | met (manufacturer-gated, 545,101 gas) | matrix Sybil DEFENDED |
| G6 recoverability | not met | matrix |
| G7 PII | not met (VIN in clear) | matrix Privacy VULNERABLE |
| G8 theft resistance | not met (token transfer moves the identity) | matrix Identity theft VULNERABLE |

### 6.3 Research questions and hypotheses

| Question | Contribution | Rows |
|---|---|---|
| RQ1 (H1) | the denominator of H1's ratio: 545,101 create; 2,706,685 over 17 events (2.58× ERC-1056) | #6, #25, #30, #35 |
| RQ2 (H5) | strong on Sybil cost and roles, weakest on theft and privacy: the opposite corner from ERC-1056 | #28; matrix |
| RQ3 (H2) | `did:nft` is a string only; not in the external conformance run | — |
| H4 | Set A 10/11 (no attribute revocation, D2); on the six-criterion frontier for all six criteria | #53, #36 |

## 7. Detail

### 7.1 State and its cost

The VIN appears three times (two maps and the struct). A mint writes the two maps, the struct (seven fields), the URI, the Enumerable indexes and one history record: 545,101 gas (`gas_benchmark.json`), of which the bare OZ `mint` of the thin variant is 102,804 (#3), so the vehicle profile is the larger part. A transfer writes the Enumerable indexes and a history record (`:248–275`): 174,670 gas. A service record appends one string: 119,737 (`gas_benchmark.json` updateAttribute). Harness C1 create 402,567 and the 17-event lifecycle 2,706,685 are the same contract through the harness adapter (#34, #35; `crud_gas.csv`, `lifecycle_gas.csv`).

### 7.2 The three contracts

| Contract | Inherits | VIN | Roles | Royalty | In the table |
|---|---|---|---|---|---|
| `CVINVehicleNFT` | OZ ERC721 + URIStorage + Enumerable + AccessControl | yes | 3 | no | yes |
| `CVIN_NFT_DID_ERC721` | OZ ERC721 + URIStorage + Ownable + ERC2981 | no | owner | yes; toll scenario | no (#3 bare mint) |
| `CVIN_NFT_DID_ERC721_Monolithic` | hand-written core + Metadata + ERC2981 | no | owner | yes | no |

The monolithic contract answers `supportsInterface(IERC721)` without inheriting it in Solidity, and emits an `Approval` event while clearing approvals in `_transfer`, which OZ 5 does not (group document, ERC-721 row).

### 7.3 Defects

| Defect | What | Status |
|---|---|---|
| D9 | tolls burned after `renounceOwnership` | fixed; regression test; demo asserts |
| D13 | case-sensitive VIN minted twice | fixed (`_normalizeVIN`) |
| D14 | `INSPECTOR_ROLE` dead; deactivation advisory and irreversible | open (document or remove) |
| mint re-entrancy | double mint of one VIN by a re-entering receiver | fixed (ordering); deployment +12 gas, re-run of record (group document §1) |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | `test/L2-identity-system/per-option/ERC721` (combined, identity-based, extended, regressions); L1 for `erc-721`; five security cells | `L1-asymmetry.json` (create 545,197; controller-change and transfer 179,562; attribute 120,137; revoke 27,677); `attack_results.csv` 5/5 | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: identical in every cell |
| `gas-benchmark` | the ERC-721 column | #25: deploy 2,787,288; create 545,101; update 119,737; approve 48,302; revoke 27,677; transfer 174,670 | same: identical in every cell |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npm run test:erc721
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-721/demos/token-economics.js   # approvals, royalties, the toll with real ether
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-721/demos/vin-linkage.js       # the D13 normalisation
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` | fixture keys | nothing in gas (token ids are counters; VINs fixed) | every cell |
| the metadata strings' length | mint and record gas (storage grows with string length) | the create and update cells if you edit the demo inputs | the transfer cell |

## 10. Open items

- D14 (author: document or remove the dead role; make deactivation reversible or blocking).
- The two DID variants carry royalties and a toll scenario from the NFT template; they are measured only as the bare mint (#3) and are not vehicle identities.
