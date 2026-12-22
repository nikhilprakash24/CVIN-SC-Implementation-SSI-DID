---
id: CB-04-1-contracts-walkthrough
kind: continued
extends: Ch. 4 §4.2
sources: [1_blockchain-identity/contracts/**, docs/smart-contracts/api/*.md, docs/FEATURE_ASYMMETRY_MATRIX.md, sandbox/grand/report/demos.md, docs/DEFECT_LOG.md]
status: drafted
generated_by: tools/thesis_code_side/make_contracts_walkthrough.py (tables and lists generated; the paragraph marked *Reading* is typed in the script)
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

# Contract-by-contract walkthrough (continued from Ch. 4 §4.2)

For every contract of Table 4.1, in the order of §4.2: what its header says it is; its surface as the compiled ABI
counts it (`docs/FEATURE_ASYMMETRY_MATRIX.md` §1: functions, writes, reads, events); every public function and
event with the first line of its NatSpec (from the generated API reference `docs/smart-contracts/api/`); the demos
that exercised the option in the grand report (steps, gas sum of the on-chain steps, steps flagged as a potential
defect or observation); and the defect-log rows whose *Where* names the contract. No gas figure here is a result;
the results are Ch. 5 Tables 5.1–5.2 and Appendix C. The *Reading* paragraph under each group is the only typed text.
Across the 17 source files: 186 documented functions and 65 events.


## 4.2.1 ERC-1056: identity as an event log

### `EthereumDIDRegistry` — `1_blockchain-identity/contracts/ERC1056/EthereumDIDRegistry.sol`

**Header.** *EthereumDIDRegistry.* Single shared contract for all DIDs (did:ethr method)

**Surface (compiled ABI).** 16 functions (10 writes, 6 reads), 3 events.

| Function | Kind | NatSpec |
|---|---|---|
| `identityOwner` | view | Get the owner of a DID |
| `validDelegate` | view | Check if a delegate is currently valid |
| `changeOwner` | write | Change the owner of a DID |
| `changeOwnerSigned` | write | Change owner via signed message (meta-transaction) |
| `addDelegate` | write | Add a delegate with specific validity period |
| `addDelegateSigned` | write | Add delegate via signed message (meta-transaction) |
| `revokeDelegate` | write | Revoke a delegate |
| `revokeDelegateSigned` | write | Revoke delegate via signed message |
| `setAttribute` | write | Set an attribute for a DID |
| `setAttributeSigned` | write | Set attribute via signed message |
| `revokeAttribute` | write | Revoke an attribute |
| `revokeAttributeSigned` | write | Revoke attribute via signed message |

| Event | NatSpec |
|---|---|
| `DIDOwnerChanged` | Emitted when DID owner changes. |
| `DIDDelegateChanged` | Emitted when a delegate is added or revoked. |
| `DIDAttributeChanged` | Emitted when an attribute is set or revoked. |

**Demos (option `erc-1056-uport`, 11 families, 204 steps, 6 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 35 | 3,306,145 | 0 |
| authorisation-roles | ✓ | 13 | 2,863,943 | 1 |
| controller | ✓ | 30 | 3,221,209 | 1 |
| creation | ✓ | 15 | 2,919,927 | 0 |
| did-resolution | ✓ | 14 | 2,931,754 | 0 |
| keys-delegates | ✓ | 22 | 3,179,729 | 0 |
| lifecycle-history | ✓ | 13 | 3,016,684 | 0 |
| offchain-creation | ✓ | 13 | 2,897,090 | 0 |
| revocation | ✓ | 21 | 3,418,058 | 2 |
| signed-execution | ✓ | 13 | 1,253,937 | 0 |
| vin-linkage | ✓ | 15 | 2,902,321 | 2 |

**Defect log (2 rows naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D52 | the signed digest binds the registry address and nonce but **not the chain id**: replayable on another chain where the registry has the same address and the signer the same nonce (source-based, not executed; upstream ERC-1056 behaviour) [U-F8] | M | documented (threat model G3 narrowed); a fix departs from the upstream bytecode (review-2 K-12 "keep upstream byte-faithful", N-9) — author decision |
| D53 | for identity `0x0`, a stranger's call with v=27, r=s=0 succeeds (ecrecover returns 0 = `identityOwner(0)`), seizing `owners[address(0)]`; impact limited to DID 0x0 [U-F9, executed by the auditor] | L | open: WM-2 C2 (require a non-zero signer); also an upstream-fidelity question (N-9) |

### `CVINVehicleDIDRegistry` — `1_blockchain-identity/contracts/ERC1056/CVINVehicleDIDRegistry.sol`

**Header.** *CVINVehicleDIDRegistry.* Provides convenience functions for vehicle identity lifecycle

**Surface (compiled ABI).** 34 functions (8 writes, 26 reads), 3 events.

| Function | Kind | NatSpec |
|---|---|---|
| `setAuthorizedManufacturer` | write | Grant or revoke the manufacturer role. |
| `createVehicleDID` | write | Create a new vehicle DID with comprehensive attributes |
| `setVehicleAttributes` | write | Publish the vehicle attribute set (VID-I data) for a DID in one transaction, as eight ERC-1056 DIDAttributeChanged events. |
| `transferVehicleOwnership` | write | Transfer vehicle ownership in a single step via this registry |
| `updateOwnershipMapping` | write | Transfer vehicle ownership |
| `setServiceEndpoint` | write | Set service endpoint for vehicle |
| `addVerificationDelegate` | write | Add verification key delegate for credential issuance |
| `revokeVerificationDelegate` | write | Revoke verification delegate |
| `getDIDFromVIN` | view | Get DID address from VIN |
| `getVINFromDID` | view | Get VIN from DID address |
| `vehicleOwnerOf` | view | Resolve the vehicle owner of a DID |
| `getVehicleOwner` | view | Get vehicle owner |
| `isValidDelegate` | view | Check if a delegate is valid |

| Event | NatSpec |
|---|---|
| `VehicleDIDCreated` | Emitted when a manufacturer registers a VIN for a DID. |
| `VehicleOwnershipTransferred` | Emitted when vehicle ownership changes. |
| `ManufacturerAuthorized` | Emitted when the manufacturer role is granted or revoked. |

**Demos (option `erc-1056-vehicle`, 9 families, 115 steps, 4 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 10 | 949,706 | 0 |
| claims | ✓ | 10 | 764,425 | 0 |
| controller | ✓ | 13 | 850,065 | 1 |
| creation | ✓ | 13 | 985,891 | 1 |
| did-resolution | ✓ | 11 | 836,433 | 0 |
| keys-delegates | ✓ | 11 | 909,286 | 1 |
| lifecycle-history | ✓ | 13 | 965,015 | 0 |
| offchain-messaging | ✓ | 10 | 839,795 | 1 |
| revocation | ✓ | 24 | 981,757 | 0 |

**Defect log (4 rows naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D1 | service-endpoint and delegate functions unreachable (owner check vs wrapper as sender) | H | fixed `708302a` (`vehicleOwnerOf`) |
| D18 | passes `type(uint256).max` as validity; `EthereumDIDRegistry.setAttribute` computes `block.timestamp + validity` → arithmetic panic; the eight-attribute birth record is **unreachable** through the wrapper | **H** | **fixed `65a143f`**: `PERMANENT_ATTRIBUTE_VALIDITY = 100 * 365 days`; the eight-attribute birth record is reachable through the wrapper (83,290 gas in the L2 test; `erc-1056-uport/demos/attributes.js` |
| D19 | after `transferVehicleOwnership` the wrapper stays ERC-1056 `identityOwner` with no release function; the new owner cannot act on the registry directly | M | add a release/hand-back function; document the custody model |
| D20 | an owner that already has a VIN silently overwrites `didToVIN` (reverse map not one-to-one) | M | require no existing mapping or support many VINs explicitly |

### `ERC1056Registry` — `1_blockchain-identity/contracts/MOBI/ERC1056Registry.sol`

**Header.** *ERC1056 DID Registry for Connected Vehicles.* Shared ERC-1056 ("vehicle profile") DID registry: any address is a did:ethr identity, with owner, delegate and attribute changes published as events, plus a terminal identity revocation.

**Surface (compiled ABI).** 17 functions (8 writes, 9 reads), 4 events.

| Function | Kind | NatSpec |
|---|---|---|
| `identityOwner` | view | Get the owner of an identity |
| `isRevoked` | view | Check if identity is revoked |
| `changeOwner` | write | Transfer ownership of `identity` to `newOwner` (caller must be the owner). |
| `addDelegate` | write | Add a delegate of `delegateType` to `identity` for `validity` seconds (caller must be the owner). |
| `revokeDelegate` | write | Revoke a delegate of `identity` (caller must be the owner). |
| `setAttribute` | write | Set an attribute of `identity` for `validity` seconds (caller must be the owner). |
| `revokeAttribute` | write | Revoke an attribute of `identity` (caller must be the owner). |
| `revokeIdentity` | write | Permanently revoke `identity`; afterwards every mutator reverts. |
| `lastChanged` | view | Get the block number when identity was last changed |
| `registerVehicle` | write | Publish the vehicle's public key for a self-owned, unrevoked identity. |
| `updateVehicleKey` | write | Publish a new public key for `vehicleIdentity` (caller must be the owner). |
| `getIdentityInfo` | view | Get identity metadata |

| Event | NatSpec |
|---|---|
| `DIDOwnerChanged` | Emitted when the owner (controller) of `identity` changes. |
| `DIDDelegateChanged` | Emitted when a delegate is added to or revoked from `identity`. |
| `DIDAttributeChanged` | Emitted when an attribute of `identity` is set or revoked. |
| `DIDRevoked` | Emitted once when `identity` is permanently revoked. |

*Not a demo option of the grand report (kept as lineage or as a helper).*

**Reading** *(typed).* The reference registry is the smallest surface in the suite that still carries a full identity model: three events and one block pointer per identity do the work that other options do with storage. The wrapper around it is where most of the found defects sit (D18–D20), because it turns an address-is-an-identity model into a VIN-keyed one, and that mapping is where the two models disagree. The MOBI-side `ERC1056Registry` is the same idea re-implemented for the application profile, and D21 shows what happens when one event (`DIDRevoked`) forgets the `previousChange` pointer every other event carries.

## 4.2.2 ERC-721 and LSP8: identity as a token

### `CVINVehicleNFT` — `1_blockchain-identity/contracts/ERC721/CVINVehicleNFT.sol`

**Header.** *CVINVehicleNFT.* Each NFT represents a unique vehicle identity

**Surface (compiled ABI).** 45 functions (14 writes, 31 reads), 12 events.

| Function | Kind | NatSpec |
|---|---|---|
| `mintVehicle` | write | Mint a new vehicle NFT (manufacturer only) |
| `addServiceRecord` | write | Add service record reference |
| `getServiceRecords` | view | Get all service records for a vehicle |
| `getTransferHistory` | view | Get complete transfer history for a vehicle |
| `getOwnershipChain` | view | Get ownership chain (all previous owners) |
| `deactivateVehicle` | write | Deactivate vehicle (end-of-life, total loss, etc.) |
| `isVehicleActive` | view | Check if vehicle is active |
| `getVehicleDID` | view | Get DID for a vehicle |
| `getTokenIdFromVIN` | view | Get token ID from VIN |
| `getVINFromTokenId` | view | Get VIN from token ID |
| `getVehiclesByOwner` | view | Get all vehicles owned by an address |
| `getTotalVehicles` | view | Get total number of vehicles minted |
| `grantManufacturerRole` | write | Grant MANUFACTURER_ROLE to `account`. |
| `grantInspectorRole` | write | Grant INSPECTOR_ROLE to `account`. |
| `grantServiceCenterRole` | write | Grant SERVICE_CENTER_ROLE to `account`. |
| `tokenURI` | view | Metadata URI of `tokenId`. |
| `supportsInterface` | view | ERC-165 interface detection. |

| Event | NatSpec |
|---|---|
| `VehicleMinted` | Emitted when a vehicle NFT is minted. |
| `VehicleTransferred` | Emitted on every holder-to-holder transfer (not on mint or burn). |
| `ServiceRecordAdded` | Emitted when a service record URI is appended. |
| `VehicleDeactivated` | Emitted when a vehicle is soft-revoked. |

**Demos (option `erc-721`, 9 families, 222 steps, 4 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 24 | 451,954 | 0 |
| authorisation-roles | ✓ | 22 | 859,358 | 2 |
| controller | ✓ | 37 | 1,103,280 | 0 |
| creation | ✓ | 38 | 1,284,083 | 0 |
| did-resolution | ✓ | 8 | 0 | 0 |
| lifecycle-history | ✓ | 18 | 568,094 | 0 |
| revocation | ✓ | 16 | 338,694 | 2 |
| token-economics | ✓ | 44 | 943,147 | 0 |
| vin-linkage | ✓ | 15 | 500,311 | 0 |

### `CVIN_NFT_DID_ERC721` — `1_blockchain-identity/contracts/ERC721/CVIN_NFT_DID_ERC721.sol`

**Header.** *CVIN_NFT_DID_ERC721.* OpenZeppelin-based ERC-721 vehicle NFT with ERC-2981 royalties and a toll scenario (the toll operator records zone entries; the token holder pays the toll).

**Surface (compiled ABI).** 21 functions (10 writes, 11 reads), 8 events.

| Function | Kind | NatSpec |
|---|---|---|
| `tokenURI` | view | Metadata URI of `tokenId`: base URI + stored URI. |
| `supportsInterface` | view | ERC-165 interface detection. |
| `mint` | write | Mint `tokenId` to `to` and set its URI. |
| `recordEntry` | write | Record the time a vehicle entered a tolled zone (operator only) |
| `getEntryTimestamp` | view | Latest recorded entry timestamp for a vehicle (0 if none) |
| `payToll` | write | Pay a toll for a vehicle. The caller must hold the vehicle's identity token; the amount is forwarded to the toll operator. |

| Event | NatSpec |
|---|---|
| `EntryRecorded` | Emitted when the operator records a toll-zone entry. |
| `TollPaid` | Emitted when a holder pays a toll. |

*Not a demo option of the grand report (kept as lineage or as a helper).*

**Defect log (2 rows naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D2 | `_balances += tokenId` instead of `+= 1` | M | fixed `708302a` |
| D9 | after `renounceOwnership`, tolls are sent to `address(0)` (burned) | M | **fixed `d941ad5`**: `payToll` reverts "no toll operator (ownership renounced)"; 2 regression tests (`payTollAfterRenounce.regression.test.js`); `erc-721/demos/token-economics.js` asserts the revert |

### `CVIN_NFT_DID_ERC721_Monolithic` — `1_blockchain-identity/contracts/ERC721/CVIN_NFT_DID_ERC721_Monolithic.sol`

**Header.** *CVIN_NFT_DID_ERC721_Monolithic.* Hand-written ERC-721 (core + Metadata) with ERC-2981 royalties in a single file, the same surface as CVIN_NFT_DID_ERC721 without the toll functions.

**Surface (compiled ABI).** 18 functions (8 writes, 10 reads), 4 events.

| Function | Kind | NatSpec |
|---|---|---|
| `name` | view | ERC-721 Metadata collection name. |
| `symbol` | view | ERC-721 Metadata collection symbol. |
| `balanceOf` | view | ERC-721: number of tokens held by `owner`. |
| `ownerOf` | view | ERC-721: owner of `tokenId`. |
| `tokenURI` | view | ERC-721 Metadata URI of `tokenId`. |
| `approve` | write | ERC-721: approve `to` to transfer `tokenId`. |
| `getApproved` | view | ERC-721: approved address for `tokenId`. |
| `setApprovalForAll` | write | ERC-721: (un)approve `operator` for all of the caller's tokens. |
| `isApprovedForAll` | view | ERC-721: whether `operator` is approved for all tokens of `owner`. |
| `transferFrom` | write | ERC-721: transfer `tokenId` from `from` to `to` (no receiver check). |
| `safeTransferFrom` | write | ERC-721: safe transfer with empty data. |
| `safeTransferFrom` | write | ERC-721: transfer, then require onERC721Received acceptance if `to` is a contract. |
| `royaltyInfo` | view | ERC-2981 royalty for a sale of `_tokenId` at `_salePrice`. |
| `supportsInterface` | view | ERC-165 interface detection. |
| `mint` | write | Mint `tokenId` to `to` and set its URI. |

| Event | NatSpec |
|---|---|
| `Transfer` | ERC-721 Transfer event (declared locally). |
| `Approval` | ERC-721 Approval event (declared locally). Also emitted when approvals are cleared on transfer. |
| `ApprovalForAll` | ERC-721 ApprovalForAll event (declared locally). |

*Not a demo option of the grand report (kept as lineage or as a helper).*

**Defect log (1 row naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D2 | `_balances += tokenId` instead of `+= 1` | M | fixed `708302a` |

### `CVINVehicleLSP8` — `1_blockchain-identity/contracts/LSP8/CVINVehicleLSP8.sol`

**Header.** *CVINVehicleLSP8.* LSP8-style vehicle identity: one bytes32 token per vehicle (keccak256 of the normalised VIN) with a per-token key/value store; the contract owner is the issuing authority.

**Surface (compiled ABI).** 21 functions (6 writes, 15 reads), 6 events.

| Function | Kind | NatSpec |
|---|---|---|
| `totalSupply` | view | LSP8: number of existing tokens. |
| `balanceOf` | view | LSP8: number of tokens owned by `tokenOwner`. |
| `tokenOwnerOf` | view | LSP8: owner of `tokenId`. |
| `tokenIdsOf` | view | LSP8: tokenIds owned by `tokenOwner` (order changes on removal, swap-and-pop). |
| `tokenIdForVIN` | pure | Compute the tokenId for a VIN: keccak256 of the NORMALISED VIN string (upper-cased, ISO 3779 shape checked — see _normalizeVIN), so a lower-cased VIN resolves to the same tokenId as its upper-cased form. |
| `exists` | view | Whether `tokenId` currently exists. |
| `mintVehicle` | write | Mint a vehicle identity token to `vehicleOwner`. tokenId = keccak256(bytes(vin)). The VIN is stored in the token's data store under DATA_KEY_VIN. |
| `transfer` | write | Transfer a vehicle identity token. LSP8 function signature. |
| `revokeVehicle` | write | Revoke (burn) a vehicle identity token. Callable by the issuing authority (contract owner) or the current token owner. The token's data store is retired by bumping its generation (REVIEW_02 K-8): getDataForTokenId returns empty for the burned token and for any later re-mint of the same VIN. The old values stay in storage (unreachable) and in past events. |
| `setDataForTokenId` | write | Set a data key-value pair for a specific tokenId (LSP8 signature). Only the issuing authority may write vehicle metadata. |
| `getDataForTokenId` | view | LSP8: read a per-token data value. |
| `setDataBatchForTokenIds` | write | Batch variant (LSP8 signature) |
| `getDataBatchForTokenIds` | view | Batch read variant (LSP8 signature) |
| `transferOwnership` | write | Transfer the issuing authority to `newOwner`. |

| Event | NatSpec |
|---|---|
| `Transfer` | Emitted on mint (from = 0), transfer and revoke (to = 0). |
| `TokenIdDataChanged` | Emitted when a per-token data value is written. |
| `DataChanged` | Generic data-change event without tokenId. |
| `OwnershipTransferred` | Emitted when the issuing authority changes. |
| `VehicleMinted` | Emitted when a vehicle token is minted. |
| `VehicleRevoked` | Emitted when a vehicle token is burned. |

**Demos (option `lsp8`, 8 families, 143 steps, 5 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 18 | 324,566 | 0 |
| claims | ✓ | 14 | 384,731 | 1 |
| controller | ✓ | 21 | 422,847 | 1 |
| creation | ✓ | 26 | 426,508 | 0 |
| lifecycle-history | ✓ | 17 | 472,409 | 0 |
| revocation | ✓ | 21 | 313,019 | 2 |
| token-economics | ✓ | 14 | 425,288 | 0 |
| vin-linkage | ✓ | 12 | 190,557 | 1 |

**Defect log (1 row naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D12 | `DATA_KEY_VIN` overwritable by the authority (VIN no longer hashes to the tokenId); a revoked VIN can be re-minted and inherits stale data keys; `force=false` to the collection itself succeeds (no LSP1 probing) | M | **second half fixed by the merge (`bd90004`, review-2 K-8)**: token records carry a generation and the data store is keyed `tokenId => generation => key`, so a revoked and re-minted VIN no longer inhe |

**Reading** *(typed).* The token contracts have the widest surfaces because they inherit a marketplace (approvals, royalties, enumeration, a toll hook) that a vehicle identity does not need; Chapter 6 §6.3 counts that as declared but unmeasured capability. The two older ERC-721 variants are kept as the lineage of the 2020 design and are not in the comparison. LSP8's VIN-as-tokenId makes the VIN the primary key, which is why D12 (VIN data key overwritable, revoked VIN re-mintable) matters more here than the same slip would elsewhere.

## 4.2.3 ERC-1155: a soulbound birth credential

### `CVINVehicleCredential1155` — `1_blockchain-identity/contracts/ERC1155/CVINVehicleCredential1155.sol`

**Header.** *CVINVehicleCredential1155.* Soulbound ERC-1155 credential registry: token IDs are credential types and a vehicle is the address holding a BIRTH_CERT. Only issuers mint, burn and move credentials.

**Surface (compiled ABI).** 34 functions (10 writes, 24 reads), 12 events.

| Function | Kind | NatSpec |
|---|---|---|
| `registerVehicle` | write | Register a new vehicle identity: mints one BIRTH_CERT credential to the vehicle address and binds its VIN. |
| `issueCredential` | write | Issue a credential of a given type to a registered vehicle. |
| `revokeCredential` | write | Revoke (burn) credentials held by a vehicle. |
| `issuerTransferCredential` | write | Move all units of ONE credential type from one vehicle address to another. Issuer only — holders cannot transfer their own credentials. A non-BIRTH type may only go to a registered vehicle (invariant i); the BIRTH_CERT may only move on its own when the vehicle holds nothing else (invariant ii) — use issuerTransferIdentity to move an identity together with its credentials. |
| `issuerTransferIdentity` | write | Move a whole vehicle identity — the BIRTH_CERT and every credential type the vehicle holds — to a new address in one transaction, re-binding the VIN indexes (defect D7). Issuer only. The recipient must not be a registered vehicle already. |
| `setTokenURI` | write | Set the metadata URI of a credential type (attribute update). |
| `uri` | view | ERC-1155 Metadata URI for a credential type. |
| `isRegistered` | view | Whether `vehicle` holds a BIRTH_CERT. |
| `hasCredential` | view | Whether `vehicle` holds at least one unit of `credentialType`. |
| `credentialTypesOf` | view | Every non-BIRTH credential type the vehicle currently holds (ascending). Enumerable because types are bounded to 1..255 (bitmap per vehicle). |
| `vinHashOf` | pure | The key of the vinHashToVehicle index for a VIN, computed with the same normalisation as registerVehicle (upper-cased, ISO 3779 shape checked). |
| `vehicleForVIN` | view | VIN -> registered vehicle address, case-insensitive (zero address if none). |
| `safeTransferFrom` | pure | Disabled ERC-1155 transfer: always reverts (credentials are soulbound). |
| `safeBatchTransferFrom` | pure | Disabled ERC-1155 batch transfer: always reverts (credentials are soulbound). |
| `supportsInterface` | view | ERC-165 interface detection. |

| Event | NatSpec |
|---|---|
| `VehicleRegistered` | Emitted when a vehicle identity is registered. |
| `CredentialIssued` | Emitted when credentials are minted (including the BIRTH_CERT on registration). |
| `CredentialRevoked` | Emitted when credentials are burned. |
| `CredentialURIUpdated` | Emitted when a credential type's URI is set. |
| `IdentityRebound` | Emitted by issuerTransferIdentity. |

**Demos (option `erc-1155`, 9 families, 185 steps, 11 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 13 | 221,810 | 1 |
| authorisation-roles | ✓ | 19 | 637,364 | 2 |
| claims | ✓ | 28 | 627,064 | 3 |
| controller | ✓ | 46 | 819,716 | 1 |
| creation | ✓ | 20 | 215,458 | 0 |
| lifecycle-history | ✓ | 14 | 596,226 | 0 |
| revocation | ✓ | 18 | 378,104 | 2 |
| token-economics | ✓ | 13 | 117,555 | 2 |
| vin-linkage | ✓ | 14 | 233,583 | 0 |

**Defect log (3 rows naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D6 | `issuerTransferCredential(from == to)` deleted the VIN mapping | H | fixed `a798370` (+ regression test) |
| D7 | an issuer that is also an approved operator can move the BIRTH_CERT with standard `safeTransferFrom`, which does **not** re-bind `vehicleVIN`/`vinHashToVehicle`; a later `issuerTransferCredential` propagates an empty VIN (`keccak256("")`) | **H** | **fixed `d941ad5`** (decision D-I): the standard `safeTransferFrom` / `safeBatchTransferFrom` entry points revert for everyone; the only inter-address moves are the issuer paths, and `issuerTransferId |
| D8 | standard transfers reach unregistered addresses; burning the BIRTH_CERT orphans other credentials; any issuer can revoke any issuer's credentials; `URI` event never emitted | M | **first three fixed `d941ad5`** (decision D-G): a per-vehicle bitmap of held credential types (types bounded to 1..255, `credentialTypesOf`) lets the contract refuse a BIRTH_CERT burn or lone move whi |

**Reading** *(typed).* One contract, many credential types, and the only option whose recovery is issuer-mediated rather than key-mediated. D7 and D8 are the price of building that on a standard whose transfer surface was designed for fungible tokens: every path a standard transfer could take had to be closed one by one.

## 4.2.4 ERC-725, ERC-725xy and ERC-735: identity as an account

### `CVIN_SCBasedAccOrID_DID_ERC725Basic` — `1_blockchain-identity/contracts/ERC725/CVIN_DID_ERC725.sol`

**Header.** *CVIN_SCBasedAccOrID_DID_ERC725Basic.* Basic ERC-725 (v1-era, 2017 "Identity") per-vehicle proxy account. Deploying the contract creates the identity; the deployer becomes the owner.

**Surface (compiled ABI).** 9 functions (6 writes, 3 reads), 4 events.

| Function | Kind | NatSpec |
|---|---|---|
| `owner` | view | Returns the current owner. |
| `transferOwnership` | write | Transfers control of the identity. |
| `renounceOwnership` | write | Permanently gives up ownership (owner becomes zero). |
| `getKey` | view | Returns a key record. |
| `getKeys` | view | Returns all key identifiers. |
| `addKey` | write | Adds (or overwrites) a key. |
| `removeKey` | write | Removes a key. |
| `execute` | write | ERC-725 v1 `execute` STUB: emits `Executed` but performs no call. |
| `approve` | write | ERC-725 v1 `approve` STUB: empty body, no access check, no effect. |

| Event | NatSpec |
|---|---|
| `OwnershipTransferred` | Emitted when ownership changes (including at construction and on renounce). |
| `KeyAdded` | Emitted when a key is added (or overwritten). |
| `KeyRemoved` | Emitted by `removeKey` (also for keys that did not exist). |
| `Executed` | Emitted by the `execute` stub. No call is actually performed. |

**Demos (option `erc-725`, 5 families, 74 steps, 7 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| controller | ✓ | 14 | 1,250,683 | 2 |
| creation | ✓ | 9 | 1,586,542 | 0 |
| keys-delegates | ✓ | 19 | 1,335,239 | 3 |
| revocation | ✓ | 19 | 1,506,219 | 1 |
| signed-execution | ✓ | 13 | 814,929 | 1 |

**Defect log (1 row naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D23 | `execute` is a stub (emits `Executed`, performs no call) — the L1 signed-op figure (28,358 gas) is the cost of an event; `approve` is a public no-op; duplicate `addKey` leaves a dangling `getKeys` entry after `removeKey`; `transferOwnership(0)` unguarded | M | manifest reason corrected to "stub" (`2b38536`, reviewed flag kept). **Open**: implement or remove `execute`; fix key bookkeeping; guard `transferOwnership(0)` |

### `CVINVehicleERC725XY` — `1_blockchain-identity/contracts/ERC725xy/CVINVehicleERC725XY.sol`

**Header.** *CVINVehicleERC725XY.* Owner-controlled ERC-725X (executor) + ERC-725Y (key/value store) smart account acting as a vehicle identity; the account address is the stable identifier.

**Surface (compiled ABI).** 21 functions (7 writes, 14 reads), 4 events.

| Function | Kind | NatSpec |
|---|---|---|
| `owner` | view | Returns the controlling key. |
| `transferOwnership` | write | Rotate the controlling key of this vehicle identity to `newOwner`. |
| `renounceOwnership` | write | Permanently removes the controlling key (owner becomes zero). |
| `getData` | view | Reads one ERC-725Y value. |
| `getDataBatch` | view | Reads several ERC-725Y values. |
| `setData` | write | Writes one ERC-725Y value. |
| `setDataBatch` | write | Writes several ERC-725Y values. |
| `setVehicleBirthAttributes` | write | Owner-gated convenience setter writing the vehicle's birth attributes (VIN, make, model, year) into the ERC-725Y store in a single transaction. Strings are stored as their UTF-8 bytes; the year is stored abi-encoded as a uint256. |
| `getVehicleVIN` | view | Convenience view returning the stored VIN decoded as a string. |
| `execute` | write | Execute a generic operation from this account (owner-gated). |
| `executeBatch` | write | Batch version of {execute}. All arrays must have equal, non-zero length. |
| `supportsInterface` | pure | ERC-165 check: true for ERC-165, ERC-725X (0x7545acac) and ERC-725Y (0x629aa694). |

| Event | NatSpec |
|---|---|
| `OwnershipTransferred` | Emitted when the controlling key changes (including construction and renounce). |
| `Executed` | Emitted for CALL / STATICCALL / DELEGATECALL, before the call is made (ERC-725X). |
| `ContractCreated` | Emitted after a successful CREATE / CREATE2 (ERC-725X). |
| `DataChanged` | Emitted on every ERC-725Y write. |

**Demos (option `erc-725xy`, 7 families, 125 steps, 2 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 22 | 2,108,814 | 0 |
| controller | ✓ | 13 | 1,782,757 | 0 |
| creation | ✓ | 17 | 3,841,206 | 0 |
| lifecycle-history | ✓ | 14 | 2,118,489 | 0 |
| revocation | ✓ | 13 | 1,958,402 | 0 |
| signed-execution | ✓ | 34 | 3,833,449 | 1 |
| vin-linkage | ✓ | 12 | 1,879,105 | 1 |

**Defect log (1 row naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D24 | unrestricted DELEGATECALL can overwrite slot 0 (`_owner`) — spec-conformant but bricks the identity; `setData` payable; VIN freely rewritable and duplicable across accounts | M | document the executor hazard; VIN immutability after creation |

### `CVINExecuteTarget` — `1_blockchain-identity/contracts/ERC725xy/CVINExecuteTarget.sol`

**Header.** *CVINExecuteTarget.* Test/demo call target for ERC-725X `execute` (records value and caller).

**Surface (compiled ABI).** 4 functions (1 writes, 3 reads), 1 events.

| Function | Kind | NatSpec |
|---|---|---|
| `setValue` | write | Stores `newValue` and the caller. Open to anyone. Emits {ValueSet}. |
| `willRevert` | pure | Always reverts with "CVINExecuteTarget: forced revert" (tests revert bubbling). |

| Event | NatSpec |
|---|---|
| `ValueSet` | Emitted by {setValue}. |

*Not a demo option of the grand report (kept as lineage or as a helper).*

### `CVINVehicleClaimHolder` — `1_blockchain-identity/contracts/ERC735/CVINVehicleClaimHolder.sol`

**Header.** *IERC735 - Claim Holder interface (self-contained, no external deps).* Draft ERC-735 claim-holder interface (no `changeClaim`/`approve`).

**Surface (compiled ABI).** 19 functions (6 writes, 13 reads), 8 events.

| Function | Kind | NatSpec |
|---|---|---|
| `addClaim` | write | Add (or update) a claim about this vehicle identity. |
| `removeClaim` | write | Remove (revoke) a claim. Callable by the identity owner or the claim's issuer (issuer-side revocation). |
| `revokeClaimContent` | write | Issuer-side revocation of signed claim CONTENT, whether or not it is currently anchored (REVIEW_02 K-2, Pass 2). |
| `getClaim` | view | ERC-735: returns a claim by id (all-zero values if absent). |
| `getClaimIdsByTopic` | view | ERC-735: claim ids currently anchored for a topic. |
| `claimExists` | view | Convenience: check whether a live claim exists for (issuer, topic) |
| `authorizeIssuer` | write | Authorize `issuer` to issue claims on `topic` for this vehicle. |
| `revokeIssuer` | write | Withdraw `issuer`'s right to issue claims on `topic`. |
| `isAuthorizedIssuer` | view | Whether `issuer` is currently authorized to issue claims on `topic`. The self-issuance exemption (issuer == owner) is NOT reflected here. |
| `transferOwnership` | write | Transfer the vehicle identity to a new owner (e.g. vehicle sale). |

| Event | NatSpec |
|---|---|
| `OwnershipTransferred` | Emitted on construction and {transferOwnership}. |
| `VehicleIdentityCreated` | CVIN extension: emitted once at deployment (identity creation). |
| `IssuerAuthorized` | CVIN extension (D25a): issuer whitelisted for a topic. |
| `IssuerRevoked` | CVIN extension (D25a): issuer removed from a topic whitelist. |

**Demos (option `erc-735`, 7 families, 147 steps, 0 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| authorisation-roles | ✓ | 27 | 2,727,017 | 0 |
| claims | ✓ | 41 | 4,016,538 | 0 |
| controller | ✓ | 16 | 2,228,834 | 0 |
| creation | ✓ | 12 | 5,302,491 | 0 |
| lifecycle-history | ✓ | 11 | 2,345,767 | 0 |
| revocation | ✓ | 23 | 2,951,418 | 0 |
| vin-linkage | ✓ | 17 | 2,392,509 | 0 |

**Reading** *(typed).* Account-style identities pay a deployment per vehicle, which is what Table 5.1's creation column shows. The basic 725's `execute` stub (D23) is the reason the signed-op cell for that option is the cost of an event; the 725xy executor is complete and carries the DELEGATECALL hazard the standard itself carries (D24). The claim holder is the one place a signature is verified at write time and read in O(1) afterwards, which is the design the hybrid borrows; D25 is the issuer whitelist it lacked.

## 4.2.5 ERC-4337: identity as a smart account

### `CVINVehicleAccount` — `1_blockchain-identity/contracts/ERC4337/CVINVehicleAccount.sol`

**Header.** *CVINVehicleAccount (ERC-4337 Account Abstraction — research implementation).* A smart-contract account representing a connected-vehicle identity. Deploying this account IS the act of creating the vehicle identity: the contract address is the vehicle's stable on-chain identifier, while the signing key (owner) can be rotated or recovered without the identity/address ever changing — the headline identity property of ERC-4337 evaluated in this thesis.

**Surface (compiled ABI).** 10 functions (6 writes, 4 reads), 6 events.

| Function | Kind | NatSpec |
|---|---|---|
| `validateUserOp` | write | Validate a user operation's signature (called by the entry point). |
| `execute` | write | Execute an arbitrary call from this vehicle identity. |
| `transferOwnership` | write | Rotate the signing key. The vehicle identity (this address) is unchanged — only the controlling key moves. |
| `setGuardian` | write | Designate (or clear, with address(0)) the recovery guardian. |
| `recoverOwner` | write | Guardian-driven recovery: installs a new signing key when the vehicle's key is lost or compromised. |
| `setAttribute` | write | Set a vehicle metadata attribute (VIN, make, firmware hash, ...). |
| `getAttribute` | view | Read a vehicle metadata attribute. |

| Event | NatSpec |
|---|---|
| `VehicleAccountCreated` | Emitted once at construction (identity creation). |
| `OwnershipTransferred` | Emitted on signing-key rotation via {transferOwnership}. |
| `GuardianChanged` | Emitted when the guardian is set or cleared. |
| `OwnerRecovered` | Emitted when the guardian installs a new owner via {recoverOwner}. |
| `AttributeChanged` | Emitted on every attribute write. |
| `Executed` | Emitted after a successful {execute} call. |

**Demos (option `erc-4337`, 6 families, 109 steps, 1 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 15 | 302,272 | 0 |
| controller | ✓ | 21 | 257,662 | 0 |
| creation | ✓ | 14 | 21,062 | 0 |
| keys-delegates | ✓ | 19 | 205,742 | 1 |
| lifecycle-history | ✓ | 15 | 295,592 | 0 |
| signed-execution | ✓ | 25 | 258,512 | 0 |

### `CVINMinimalEntryPoint` — `1_blockchain-identity/contracts/ERC4337/CVINMinimalEntryPoint.sol`

**Header.** *CVINMinimalEntryPoint.* SIMPLIFIED RESEARCH HARNESS — NOT the canonical ERC-4337 EntryPoint.

**Surface (compiled ABI).** 3 functions (1 writes, 2 reads), 1 events.

| Function | Kind | NatSpec |
|---|---|---|
| `getUserOpHash` | view | Compute the hash the account owner must sign (v0.7-style). |
| `handleOp` | write | Validate and execute a single user operation. |

| Event | NatSpec |
|---|---|
| `UserOperationHandled` | Emitted after a user operation executed successfully. |

*Not a demo option of the grand report (kept as lineage or as a helper).*

**Reading** *(typed).* The account is small; the indirection is the point. The minimal EntryPoint exists to measure what a UserOperation costs over a direct call (+46,830 gas, #25) with nothing else in the way: no bundler, paymaster, aggregation or `initCode`, as the header says. Guardian recovery is demonstrated and its open property, D15, is that the guardian stays.

## 4.2.6 CVIN-Combined: the hybrid

### `CVINCombinedIdentity` — `1_blockchain-identity/contracts/CVINCombined/CVINCombinedIdentity.sol`

**Header.** *CVINCombinedIdentity — the thesis's proposed hybrid (ERC-1056 + ERC-735).* Single-contract composition of an event-based lightweight identity registry with on-chain claim storage for the safety-critical subset of vehicle credentials.

**Surface (compiled ABI).** 20 functions (8 writes, 12 reads), 6 events.

| Function | Kind | NatSpec |
|---|---|---|
| `identityOwner` | view | Every address is an identity; it owns itself until changed. |
| `changeOwner` | write | Transfer control of an identity (key rotation / vehicle sale). |
| `addDelegate` | write | Add a delegate key (e.g. vehicle session/telematics key) with a TTL. |
| `revokeDelegate` | write | Revoke a delegate immediately. |
| `validDelegate` | view | Check whether a delegate is currently valid. |
| `setAttribute` | write | Publish an identity attribute purely as an event — no storage write except the `changed` pointer. Off-chain resolvers rebuild the DID document by walking the event history. |
| `revokeAttribute` | write | Revoke a previously published attribute (validTo = 0). |
| `addClaim` | write | Add a safety-critical claim about `identity`, issued (signed) by `issuer`. The issuer signature over the raw digest keccak256(abi.encodePacked(address(this), identity, topic, data)) is verified with ecrecover before the claim is stored, so later reads are O(1) and need no re-verification. |
| `removeClaim` | write | Remove a claim (identity owner or the claim's issuer). |
| `revokeClaimContent` | write | Issuer-side revocation of signed claim CONTENT about `identity`, whether or not it is currently anchored (REVIEW_02 K-2, Pass 2). |
| `getClaim` | view | O(1) claim lookup for on-chain verifiers. |
| `getClaimIdsByTopic` | view | All claim ids of a given topic for an identity. |
| `hasValidClaim` | view | Convenience predicate: does `identity` hold a claim on `topic` from `issuer`? |

| Event | NatSpec |
|---|---|
| `DIDOwnerChanged` | ERC-1056: identity owner changed. |
| `DIDDelegateChanged` | ERC-1056: delegate added or revoked. |
| `DIDAttributeChanged` | ERC-1056: attribute published or revoked (event-only storage). |
| `DIDClaimChanged` | CVIN extension: ERC-1056-style change marker for the ERC-735 side. |
| `ClaimAdded` | ERC-735-style: claim added or updated (also emitted on update). |
| `ClaimRemoved` | ERC-735-style: claim removed. |

**Demos (option `cvin-combined`, 10 families, 152 steps, 5 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 13 | 2,057,519 | 1 |
| authorisation-roles | ✓ | 13 | 2,249,681 | 2 |
| claims | ✓ | 29 | 2,855,606 | 1 |
| controller | ✓ | 21 | 2,382,309 | 0 |
| did-resolution | ✓ | 12 | 2,301,232 | 0 |
| keys-delegates | ✓ | 13 | 1,789,965 | 1 |
| lifecycle-history | ✓ | 15 | 2,032,026 | 0 |
| offchain-creation | ✓ | 11 | 1,854,269 | 0 |
| revocation | ✓ | 15 | 2,483,413 | 0 |
| vin-linkage | ✓ | 10 | 2,165,917 | 0 |

**Reading** *(typed).* The header's design rationale is the thesis's own hypothesis in the contract's words: events for the common path, claims for the subset a contract must read inside the EVM. D22 is the hybrid's one correctness defect, a severed resolver walk, fixed by one event. The raw-digest signature scheme it inherits from the ERC-1056 reference is why it and the claim holder do not accept each other's claims (D25b, decision D25c open).

## 4.2.7 MOBI VID: the application profile

### `MOBIVIDRegistry` — `1_blockchain-identity/contracts/MOBI/MOBIVIDRegistry.sol`

**Header.** *MOBI VID Registry.* MOBI VID I vehicle birth certificates on a shared ERC-1056 registry: manufacturer-issued births, salted VIN-hash lookup, recorded ownership transfers, on-chain key anchoring and stored delegations.

**Surface (compiled ABI).** 40 functions (14 writes, 26 reads), 9 events.

| Function | Kind | NatSpec |
|---|---|---|
| `authorizeManufacturer` | write | Authorize a manufacturer to register vehicle births |
| `revokeManufacturerAuthorization` | write | Revoke manufacturer authorization |
| `transferRegistryAuthority` | write | Transfer registry authority (e.g., to a DAO or government) |
| `registerVehicleBirth` | write | Register the birth certificate of a new vehicle (authorized manufacturer only). |
| `validDelegate` | view | Check whether `delegate` is a currently valid delegate of `identity`. |
| `anchorVehicleKey` | write | Publish the vehicle's secp256k1 verification key with vehicle-lifetime validity. |
| `changeOwner` | write | Plain ERC-1056 owner change, disabled for vehicles with a birth certificate. |
| `transferVehicleOwnership` | write | Transfer a registered vehicle to `newOwner` and record the transfer (owner only). |
| `getVehicleBirth` | view | Get vehicle birth certificate |
| `lookupByVINHash` | view | Lookup vehicle identity by VIN hash |
| `getOwnershipHistory` | view | Get ownership history for a vehicle |
| `getOwnershipHistoryCount` | view | Get ownership history count |
| `vehicleExists` | view | Check if vehicle exists |
| `getVehicleInfo` | view | Get complete vehicle information (combines birth + ERC-1056 data) |
| `getVehicleDID` | view | Get DID string for vehicle |

| Event | NatSpec |
|---|---|
| `VehicleBirthRegistered` | Emitted when a vehicle birth certificate is registered |
| `VehicleOwnershipTransferred` | Emitted when vehicle ownership is transferred |
| `ManufacturerAuthorized` | Emitted when a manufacturer is authorized |
| `ManufacturerAuthorizationRevoked` | Emitted when manufacturer authorization is revoked |
| `VehicleKeyAnchored` | Emitted when a vehicle verification key is anchored. |

*Not a demo option of the grand report (kept as lineage or as a helper).*

**Defect log (1 row naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D54 | the attester's self-signature adds no authority: any role-holder can attest any vehicle's event, and the same attester can attest twice [U-F10] | M | fixed 2026-10-17 (WM-2 C2, report 22): the attester must be the vehicle's owner or its stored `veriKey` delegate, once per event; the MOBI registry now stores delegations (`validDelegate`); 3 regressi |

### `MOBIVIDRegistryV2` — `1_blockchain-identity/contracts/MOBI/MOBIVIDRegistryV2.sol`

**Header.** *MOBI VID Registry V2.* MOBI VID II lifecycle events: role-gated event issuance with VC hashes and multi-party, owner-consented, EIP-191-signed attestations.

**Surface (compiled ABI).** 60 functions (18 writes, 42 reads), 13 events.

| Function | Kind | NatSpec |
|---|---|---|
| `authorizeIssuer` | write | Authorize an issuer with a specific role |
| `revokeIssuerAuthorization` | write | Revoke issuer authorization |
| `isAuthorizedIssuer` | view | Check if address is authorized to issue event type. Role check only: recordLifecycleEvent also requires an OWNER-role issuer to be the vehicle's current owner (K-15). |
| `recordLifecycleEvent` | write | Record a lifecycle event for a registered vehicle (authorized issuer only). |
| `attestEvent` | write | Attest to an event |
| `getVehicleEvents` | view | Get all event IDs for a vehicle |
| `getEvent` | view | Get event details |
| `getEventAttestations` | view | Get event attestations |
| `getEventTypeCount` | view | Get event count by type |
| `getCompleteHistory` | view | Get complete vehicle history (VID I + VID II) |
| `getEventsByType` | view | Get events by type |
| `getOdometerHistory` | view | Get odometer history (for fraud detection) |

| Event | NatSpec |
|---|---|
| `LifecycleEventRecorded` | Emitted when a lifecycle event is recorded |
| `EventAttested` | Emitted when an event is attested |
| `IssuerAuthorized` | Emitted when an issuer is authorized |
| `IssuerAuthorizationRevoked` | Emitted when an issuer authorization is revoked |

**Demos (option `mobi-vid`, 11 families, 282 steps, 15 flagged).**

| Family | ok | Steps | Gas (sum) | Flagged |
|---|---|---|---|---|
| attributes | ✓ | 17 | 331,685 | 1 |
| authorisation-roles | ✓ | 29 | 533,283 | 3 |
| claims | ✓ | 54 | 4,493,801 | 2 |
| controller | ✓ | 28 | 752,354 | 2 |
| creation | ✓ | 30 | 1,067,561 | 2 |
| did-resolution | ✓ | 10 | 0 | 1 |
| keys-delegates | ✓ | 29 | 497,067 | 2 |
| lifecycle-history | ✓ | 29 | 2,194,383 | 0 |
| offchain-messaging | ✓ | 13 | 57,643 | 0 |
| revocation | ✓ | 33 | 584,577 | 1 |
| vin-linkage | ✓ | 10 | 643,581 | 1 |

**Defect log (1 row naming this contract).**

| Id | Defect | Sev | Status |
|---|---|---|---|
| D54 | the attester's self-signature adds no authority: any role-holder can attest any vehicle's event, and the same attester can attest twice [U-F10] | M | fixed 2026-10-17 (WM-2 C2, report 22): the attester must be the vehicle's owner or its stored `veriKey` delegate, once per event; the MOBI registry now stores delegations (`validDelegate`); 3 regressi |

**Reading** *(typed).* The profile is the largest surface in the suite and the only one whose attestation path was found broken and fixed (D54; #28's 121,110 → 192,718 → 198,694 gas). D10 (a `did:ethr` without `0x`) and D16 (repeatable revocation, ownership history bypass) were conformance and state-machine slips rather than cryptographic ones; D11/D11b, found in the Python provider rather than the contract, are the ones that bore on a security claim.

⟦AUTHOR: for CVIN-Combined, the design rationale paragraph in your words: why events for the identity path and claims
for the safety-critical subset, and which subset. The header's own rationale is reproduced above as a starting point.⟧

