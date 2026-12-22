---
id: CB-APP-D-security-and-v2v
kind: appendix
extends: Ch. 5 §5.4, §5.6
sources: [1_blockchain-identity/test/L2-identity-system/security/securityScenarios.test.js, 4_comparison-framework/security-analysis/results/security_matrix.json, cv2x-testbed/sumo/results/v2v_latency_stats.json, cv2x-testbed/cav/results/, cv2x-testbed/cav/results_h6/h6_retest.json, register #27 #28 #63–#68]
status: drafted
generated_by: tools/thesis_code_side/make_security_v2v_appendix.py (do not edit; run the script)
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Appendix D — Security scenarios, V2V statistics and the CAV suite

Generated from the committed result files; nothing here is typed. Register rows: #28 (security), #27 (V2V), #63–#68 (CAV).
Latencies are host-dependent and comparable only within one run; gas is in gas units.

## D.1 The executed attack scenarios (strict harness)

**63 cases in 10 blocks**: 9 harness self-checks, then 54 scenario cells (9 standards × 6 attacks), of which 11 are N/A and 43 are executed attacks. Register #28 reports 43/43 defended.

Read from `1_blockchain-identity/test/L2-identity-system/security/securityScenarios.test.js`: every `describe` block and the `it` cases inside it. The harness classifies an
attempt as DEFENDED only when the transaction reverted with the named reason from the named contract; a
TypeError, an ABI error, a different reason or a revert bubbled up from another contract is not a defence
(the self-check block proves the classifier does this). Cases marked N/A are listed because the matrix cell
exists; the attack has no surface on that contract and no transaction is sent.

### Security / harness self-check (attempt classifier)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `—` | a TypeError (attack never sent) is FAILED-TO-RUN, not DEFENDED |
| 2 | `—` | an ethers ABI/argument error is FAILED-TO-RUN, not DEFENDED |
| 3 | `—` | a revert for a different reason than the named defense is UNEXPECTED-REVERT |
| 4 | `—` | a custom error with the wrong args is UNEXPECTED-REVERT; exact args are DEFENDED |
| 5 | `—` | decodes Error(string) from raw revert data where Hardhat 'couldn't infer the reason' (solc 0.8.20 viaIR ERC-725) |
| 6 | `—` | refuses an attack that names no expected revert |
| 7 | `—` | an identical revert bubbled up from another contract is UNEXPECTED-REVERT |
| 8 | `—` | the origin is traced through a forwarding contract to the reverting one |
| 9 | `—` | refuses an attack that names no target contract |

### Security / ERC-1056 (EthereumDIDRegistry)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | N/A (implicit permissionless DIDs) |
| 2 | `unauthorizedAttributeWrite` | attacker cannot setAttribute on a victim DID |
| 3 | `unauthorizedDelegateOrClaim` | attacker cannot addDelegate on a victim DID |
| 4 | `unauthorizedRevocation` | attacker cannot revokeAttribute on a victim DID |
| 5 | `identityHijack` | attacker cannot changeOwner of a victim DID |
| 6 | `signatureReplay` | a consumed setAttributeSigned meta-tx cannot be replayed |

### Security / ERC-721 (CVINVehicleNFT)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | attacker without MANUFACTURER_ROLE cannot mint |
| 2 | `unauthorizedAttributeWrite` | attacker without SERVICE_CENTER_ROLE cannot addServiceRecord |
| 3 | `unauthorizedDelegateOrClaim` | attacker cannot approve a token it does not own |
| 4 | `unauthorizedRevocation` | attacker without DEFAULT_ADMIN_ROLE cannot deactivateVehicle |
| 5 | `identityHijack` | attacker cannot transferFrom a victim's token |
| 6 | `signatureReplay` | N/A (no signed/relayed operation) |

### Security / ERC-725 (CVIN_SCBasedAccOrID_DID_ERC725Basic)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | N/A (self-sovereign per-identity deployment) |
| 2 | `unauthorizedAttributeWrite` | attacker cannot addKey to a victim identity |
| 3 | `unauthorizedDelegateOrClaim` | attacker cannot add a CLAIM-signer key |
| 4 | `unauthorizedRevocation` | attacker cannot removeKey from a victim identity |
| 5 | `identityHijack` | attacker cannot transferOwnership of a victim identity |
| 6 | `signatureReplay` | N/A (no signed/relayed operation) |

### Security / ERC-735 (CVINVehicleClaimHolder)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | N/A (self-sovereign per-vehicle deployment) |
| 2 | `unauthorizedAttributeWrite` | non-owner cannot addClaim (update a claim) |
| 3 | `unauthorizedDelegateOrClaim` | owner cannot anchor a claim with a forged issuer signature |
| 4 | `unauthorizedRevocation` | a stranger cannot removeClaim |
| 5 | `identityHijack` | non-owner cannot transferOwnership |
| 6 | `signatureReplay` | a cross-instance issuer signature cannot be replayed onto another vehicle |

### Security / ERC-1155 (CVINVehicleCredential1155)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | attacker without ISSUER_ROLE cannot registerVehicle |
| 2 | `unauthorizedAttributeWrite` | attacker without ISSUER_ROLE cannot setTokenURI |
| 3 | `unauthorizedDelegateOrClaim` | attacker without ISSUER_ROLE cannot issueCredential |
| 4 | `unauthorizedRevocation` | attacker without ISSUER_ROLE cannot revokeCredential |
| 5 | `identityHijack` | soulbound credential cannot be pulled by an attacker |
| 6 | `signatureReplay` | N/A (no signed/relayed operation) |

### Security / ERC-4337 (CVINVehicleAccount + CVINMinimalEntryPoint)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | N/A (self-sovereign account deployment) |
| 2 | `unauthorizedAttributeWrite` | attacker cannot setAttribute directly |
| 3 | `unauthorizedDelegateOrClaim` | attacker cannot setGuardian |
| 4 | `unauthorizedRevocation` | attacker cannot clear the guardian |
| 5 | `identityHijack` | attacker cannot rotate the key nor abuse recovery |
| 6 | `signatureReplay` | a consumed UserOperation cannot be replayed through the EntryPoint |

### Security / LSP8 (CVINVehicleLSP8)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | attacker (not the issuing authority) cannot mintVehicle |
| 2 | `unauthorizedAttributeWrite` | attacker cannot setDataForTokenId |
| 3 | `unauthorizedDelegateOrClaim` | N/A (no operator/claim model) |
| 4 | `unauthorizedRevocation` | attacker (neither authority nor token owner) cannot revokeVehicle |
| 5 | `identityHijack` | attacker cannot transfer a token it does not own |
| 6 | `signatureReplay` | N/A (no signed/relayed operation) |

### Security / MOBI-VID-V2 (MOBIVIDRegistryV2)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | attacker (not an authorized manufacturer) cannot registerVehicleBirth |
| 2 | `unauthorizedAttributeWrite` | unauthorized issuer cannot recordLifecycleEvent |
| 3 | `unauthorizedDelegateOrClaim` | unauthorized party cannot attestEvent |
| 4 | `unauthorizedRevocation` | attacker cannot revokeIdentity of a victim vehicle |
| 5 | `identityHijack` | attacker cannot transferVehicleOwnership of a victim vehicle |
| 6 | `signatureReplay` | N/A (no signed/relayed operation in this implementation) |

### Security / CVIN-Combined (CVINCombinedIdentity)

| Case | Attack | Expectation as named in the test |
|---|---|---|
| 1 | `unauthorizedIssuance` | N/A (implicit permissionless identities) |
| 2 | `unauthorizedAttributeWrite` | attacker cannot setAttribute on a victim identity |
| 3 | `unauthorizedDelegateOrClaim` | a claim with a forged issuer signature is rejected |
| 4 | `unauthorizedRevocation` | a stranger cannot removeClaim |
| 5 | `identityHijack` | attacker cannot changeOwner of a victim identity |
| 6 | `signatureReplay` | a claim signature bound to one identity cannot be replayed onto another |

## D.2 The threat matrix

Read from `4_comparison-framework/security-analysis/results/security_matrix.json` (generated 2026-12-22T12:33:07Z; on-chain layer commit `5e299849`, solc
0.8.24, Hardhat 2.28.6, OpenZeppelin 5.0.2, chainId 31337;
off-chain scope `4_comparison-framework/security-analysis/attack_scenarios.py`, Python 3.13.18; code clean = True,
tree clean = False). Outcome legend: **DEFENDED** = attack blocked by a demonstrated mechanism; **PARTIAL** = partially mitigated / conditional / app-dependent; **VULNERABLE** = attack succeeded or no mitigation exists; **N/A** = category does not apply to this standard's attack surface.
Method legend: *executed* = a real transaction / verification was run and its outcome observed; *reasoned* = structural absence argued from verified contract/library source (not a sent tx).

| Standard | Impersonation / Forgery | Replay | Identity Theft / Transfer | Sybil Resistance | Key Compromise / Recovery | Privacy / PII Leakage |
|---|---|---|---|---|---|---|
| ERC-1056 | DEFENDED | DEFENDED | PARTIAL | VULNERABLE (52,594 gas) | VULNERABLE\* | DEFENDED |
| ERC-721 | DEFENDED | N/A\* | VULNERABLE | DEFENDED (545,101 gas) | VULNERABLE\* | VULNERABLE |
| ERC-725 | DEFENDED | N/A\* | PARTIAL | PARTIAL (519,384 gas) | VULNERABLE\* | DEFENDED |
| ERC-735 | DEFENDED | PARTIAL | PARTIAL | PARTIAL (1,757,893 gas) | VULNERABLE\* | VULNERABLE |
| ERC-1155 | DEFENDED | N/A\* | DEFENDED | DEFENDED (107,729 gas) | PARTIAL | VULNERABLE |
| ERC-4337 | DEFENDED | DEFENDED | PARTIAL | PARTIAL (759,088 gas) | DEFENDED | PARTIAL |
| LSP8 | DEFENDED | N/A\* | VULNERABLE | DEFENDED (152,644 gas) | PARTIAL | VULNERABLE |
| MOBI-VID-V2 | DEFENDED | DEFENDED\* | PARTIAL | DEFENDED (299,165 gas) | VULNERABLE\* | DEFENDED |
| CVIN-Combined | DEFENDED | PARTIAL | PARTIAL | VULNERABLE (52,216 gas) | VULNERABLE\* | PARTIAL |
| W3C-VC/VP | DEFENDED | DEFENDED | DEFENDED | PARTIAL | PARTIAL | DEFENDED |

\* reasoned from verified source, no transaction sent. Totals: DEFENDED 25, N/A 4, PARTIAL 17, VULNERABLE 14; 60 cells.

### D.2.1 The note behind every cell

Mechanism and evidence as recorded by the attack suite, verbatim. Addresses and revert strings are the run's own.

**ERC-1056**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: onlyOwner(identity, msg.sender): every state-changer requires actor == identityOwner(identity) Evidence: attacker setAttribute reverted: "VM Exception while processing transaction: reverted with reason string 'DIDRegistry: unauthorized'"; attacker changeOwner reverted: "VM Exception while processing transaction: reverted with reason string 'DIDRegistry: unauthorized'"
- *Replay* — **DEFENDED** (executed). Mechanism: per-identity incrementing nonce in the signed-hash preimage; second submission recomputes with nonce+1 -> ecrecover != owner Evidence: first setAttributeSigned ok=true; identical replay reverted: "VM Exception while processing transaction: reverted with reason string 'DIDRegistry: invalid signature'". CAVEAT: signed hash binds contract address but NOT block.chainid -> cross-chain replay is possible (documented limitation of ERC-1056).
- *Identity Theft / Transfer* — **PARTIAL** (executed). Mechanism: address-bound identifier; controller transferable only via owner-authorised changeOwner. No token/approval transfer surface. Evidence: changeOwner by owner ok=true; identityOwner now 0x90F79bf6EB2c4f870365E785982E1f101E93b906 (== newOwner 0x90F79bf6EB2c4f870365E785982E1f101E93b906); attacker changeOwner already shown to revert. Identifier (the address) never changes; a stolen owner key can still seize control.
- *Sybil Resistance* — **VULNERABLE** (executed). Mechanism: no issuer gating; every Ethereum address is already a DID (zero-cost implicit creation) Evidence: attacker created 5/5 independent DIDs unchallenged. Identity creation is permissionless and effectively free. createIdentity gas (Sybil-cost proxy) = 52,594.
- *Key Compromise / Recovery* — **VULNERABLE** (reasoned). Mechanism: no recovery primitive; changeOwner requires the CURRENT owner key, so a lost/compromised key cannot be recovered Evidence: contract exposes no guardian/social-recovery function; compromised key = permanent loss of control.
- *Privacy / PII Leakage* — **DEFENDED** (executed). Mechanism: identifier is the Ethereum address; attributes are pubkeys/endpoints emitted as events; no VIN/PII field Evidence: contract has no VIN storage or getter; createIdentity emits only a Secp256k1 verification key. DID form is did:ethr:<chainId>:<address>.

**ERC-721**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: onlyRole(MANUFACTURER_ROLE) on mintVehicle (OpenZeppelin AccessControl) Evidence: attacker mint reverted: "VM Exception while processing transaction: reverted with custom error 'AccessControlUnauthorizedAccount("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC", "0xeefb95e842a3287179d933b4460be539a1d5af11aa8b325bb45c5c8dc92de4ed")'"
- *Replay* — **N/A** (reasoned). Mechanism: no contract-level signed meta-transaction; all ops are direct calls protected by the Ethereum tx nonce Evidence: ERC-721 identity ops (mint/transfer) carry no in-contract signature to replay.
- *Identity Theft / Transfer* — **VULNERABLE** (executed). Mechanism: identity == transferable NFT; transferFrom / approved-operator moves the whole identity (VIN + history follow the token) Evidence: transfer moved ownerOf to 0x90F79bf6EB2c4f870365E785982E1f101E93b906 while VIN stayed "1HGBH41JXMN109186"; approved operator then moved it again ok=true. A stolen key OR an approval grants full identity takeover; no owner-authorised gate beyond token control.
- *Sybil Resistance* — **DEFENDED** (executed). Mechanism: identity minting gated by MANUFACTURER_ROLE; unprivileged attacker cannot create identities Evidence: attacker self-mint reverted: "VM Exception while processing transaction: reverted with custom error 'AccessControlUnauthorizedAccount("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC", "0xeefb95e842a3287179d933b4460be539a1d5af11aa8b325bb45c5c8dc92de4ed")'". Sybil cost = manufacturer authorisation, not just gas. createIdentity gas (Sybil-cost proxy) = 545,101.
- *Key Compromise / Recovery* — **VULNERABLE** (reasoned). Mechanism: no key-recovery primitive; deactivateVehicle (admin) only flags metadata inactive and cannot reassign token ownership Evidence: a lost/stolen owner key cannot be recovered; the token (identity) stays with whoever holds it.
- *Privacy / PII Leakage* — **VULNERABLE** (executed). Mechanism: no VIN hashing; plaintext VIN stored in tokenIdToVIN / vinToTokenId / vehicleMetadata and emitted in VehicleMinted Evidence: tokenIdToVIN(1) read back plaintext VIN "1HGBH41JXMN109186"; vehicleMetadata.vin = "1HGBH41JXMN109186". Full PII (make/model/year/color) also public.

**ERC-725**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: require(msg.sender == _owner) on addKey / removeKey / transferOwnership / execute Evidence: attacker addKey reverted: "Transaction reverted and Hardhat couldn't infer the reason."; attacker transferOwnership reverted: "Transaction reverted and Hardhat couldn't infer the reason."
- *Replay* — **N/A** (reasoned). Mechanism: no signed meta-transaction surface; direct owner calls only (Ethereum tx nonce) Evidence: no in-contract signature to replay.
- *Identity Theft / Transfer* — **PARTIAL** (executed). Mechanism: identity = a per-vehicle proxy-account contract; ownership transferable only via owner-authorised transferOwnership (no approval/operator surface) Evidence: transferOwnership by owner ok=true; owner() now 0x90F79bf6EB2c4f870365E785982E1f101E93b906. A stolen owner key can seize the contract; transferOwnership has no zero-address guard (bricking risk).
- *Sybil Resistance* — **PARTIAL** (executed). Mechanism: permissionless per-identity contract deployment; the only Sybil barrier is deployment gas (exact createIdentity gas: matrix cost_proxy_gas) Evidence: attacker deployed 3/3 independent identity contracts with no authorisation. Cost-gated only, not issuer-gated. createIdentity gas (Sybil-cost proxy) = 519,384.
- *Key Compromise / Recovery* — **VULNERABLE** (reasoned). Mechanism: no recovery primitive (no guardian, no admin reassignment) Evidence: compromised owner key = permanent loss; renounceOwnership can even brick the identity.
- *Privacy / PII Leakage* — **DEFENDED** (executed). Mechanism: no VIN/PII on-chain; only key identifiers (keccak256 hashes) are stored/emitted Evidence: contract stores Key{purpose,keyType,key} entries only; DID form is did:key:<chainId>:<proxyAddress>, no VIN.

**ERC-735**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: addClaim onlyOwner + on-chain ecrecover: recovered signer must equal declared issuer (EIP-191, EIP-2 malleability guard) Evidence: non-owner addClaim reverted: "VM Exception while processing transaction: reverted with reason string 'ERC735: caller is not the owner'"; forged-issuer-signature addClaim reverted: "VM Exception while processing transaction: reverted with reason string 'ERC735: invalid issuer signature'"
- *Replay* — **PARTIAL** (executed). Mechanism: issuer signature binds address(this)+topic+data (blocks cross-identity replay) but has NO nonce/expiry/chainid; same-identity re-anchor is accepted (idempotent overwrite -> ClaimChanged) Evidence: valid anchor ok=true; identical re-submission also ok=true (idempotent, keyed by (issuer,topic)). No replay protection primitive; harmless here only because re-adding overwrites in place. Signature is not chain-bound.
- *Identity Theft / Transfer* — **PARTIAL** (executed). Mechanism: identity = per-vehicle claim-holder contract; transferOwnership is onlyOwner (no approval/operator surface) Evidence: transferOwnership by owner ok=true. Stolen owner key can seize; no passive transfer surface.
- *Sybil Resistance* — **PARTIAL** (executed). Mechanism: permissionless per-identity contract deployment; Sybil barrier is deployment gas only (the most expensive to spam; exact createIdentity gas: matrix cost_proxy_gas) Evidence: attacker deployed 3/3 claim-holder identities unchallenged. Cost-gated only; claims themselves still need a trusted issuer signature. createIdentity gas (Sybil-cost proxy) = 1,757,893.
- *Key Compromise / Recovery* — **VULNERABLE** (reasoned). Mechanism: no recovery primitive (owner is the sole MANAGEMENT key) Evidence: compromised owner key = permanent loss of the identity contract.
- *Privacy / PII Leakage* — **VULNERABLE** (executed). Mechanism: constructor stores VIN as `string public vin` and emits VehicleIdentityCreated(vinHash, vin, owner) with plaintext VIN Evidence: holder.vin() read back plaintext "1HGBH41JXMN109186" (vinHash is also stored, but plaintext is exposed alongside it).

**ERC-1155**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: onlyRole(ISSUER_ROLE) on registerVehicle / issueCredential / revokeCredential Evidence: attacker registerVehicle reverted: "VM Exception while processing transaction: reverted with custom error 'AccessControlUnauthorizedAccount("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC", "0x114e74f6ea3bd819998f78687bfcb11b140da08e9b7d222fa9c1f1ba1f2aa122")'"
- *Replay* — **N/A** (reasoned). Mechanism: no signed meta-transaction surface; issuer-gated direct calls (Ethereum tx nonce) Evidence: no in-contract signature to replay.
- *Identity Theft / Transfer* — **DEFENDED** (executed). Mechanism: soulbound: the standard safeTransferFrom / safeBatchTransferFrom entry points revert for everyone (D7 fix); only the issuer re-binding paths move credentials Evidence: holder safeTransferFrom of BIRTH_CERT reverted: "VM Exception while processing transaction: reverted with reason string 'CVIN1155: credentials are soulbound (issuer-mediated transfer only)'". A stolen vehicle key cannot move the identity token; only an issuer can re-bind it.
- *Sybil Resistance* — **DEFENDED** (executed). Mechanism: identity registration gated by ISSUER_ROLE Evidence: attacker self-register reverted: "VM Exception while processing transaction: reverted with custom error 'AccessControlUnauthorizedAccount("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC", "0x114e74f6ea3bd819998f78687bfcb11b140da08e9b7d222fa9c1f1ba1f2aa122")'". Sybil cost = issuer authorisation. createIdentity gas (Sybil-cost proxy) = 107,729.
- *Key Compromise / Recovery* — **PARTIAL** (executed). Mechanism: issuer-mediated recovery: ISSUER_ROLE can issuerTransferIdentity the BIRTH_CERT and every held credential to a new vehicle address (re-binds VIN) Evidence: issuer re-bound identity to 0x90F79bf6EB2c4f870365E785982E1f101E93b906; balanceOf(new, BIRTH_CERT)=1, INSPECTION=1. Recovery depends on a trusted issuer, not the key holder.
- *Privacy / PII Leakage* — **VULNERABLE** (executed). Mechanism: no VIN hashing for storage; plaintext VIN in `vehicleVIN` mapping and VehicleRegistered(vehicle, vinHash, vin) event Evidence: vehicleVIN() read back plaintext "1HGBH41JXMN109186" (a keccak vinHash index also exists, but plaintext is stored+emitted).

**ERC-4337**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: onlyOwnerOrEntryPoint on direct calls; validateUserOp ecrecover requires recovered == owner (EntryPoint reverts on validationData != 0) Evidence: direct attacker setAttribute reverted: "VM Exception while processing transaction: reverted with reason string 'CVINVehicleAccount: not owner or entryPoint'"; attacker-signed UserOp reverted: "VM Exception while processing transaction: reverted with reason string 'CVINEntryPoint: signature validation failed'"
- *Replay* — **DEFENDED** (executed). Mechanism: EntryPoint enforces require(userOp.nonce == nonces[sender]) and bumps it; userOpHash also binds entryPoint address + block.chainid Evidence: first handleOp ok=true; identical replay reverted: "VM Exception while processing transaction: reverted with reason string 'CVINEntryPoint: invalid nonce'". Best replay posture (nonce + chainid-bound hash).
- *Identity Theft / Transfer* — **PARTIAL** (executed). Mechanism: identity = stable account address; only the owner signing key rotates via owner-authorised transferOwnership (no token/approval surface) Evidence: transferOwnership (key rotation) ok=true; account address (identity) unchanged. A stolen owner key can rotate itself out, but guardian recovery (below) can restore control.
- *Sybil Resistance* — **PARTIAL** (executed). Mechanism: permissionless smart-account deployment; Sybil barrier is deployment gas only (exact createIdentity gas: matrix cost_proxy_gas) Evidence: attacker deployed 3/3 accounts unchallenged. Cost-gated only, not issuer-gated. createIdentity gas (Sybil-cost proxy) = 759,088.
- *Key Compromise / Recovery* — **DEFENDED** (executed). Mechanism: guardian social recovery: recoverOwner(newOwner) callable only by the designated guardian installs a fresh signing key without changing the identity address Evidence: non-guardian recoverOwner reverted: "VM Exception while processing transaction: reverted with reason string 'CVINVehicleAccount: not guardian'"; guardian recoverOwner ok=true; owner() now 0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65 (== recovered 0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65). CAVEAT: single-guardian, instant, no timelock/threshold -> a compromised guardian is itself a takeover vector.
- *Privacy / PII Leakage* — **PARTIAL** (executed). Mechanism: ERC-725Y-style attribute store is public and does NOT hash values; app-dependent (no forced VIN field, but any VIN written is exposed via getAttribute + AttributeChanged event) Evidence: setAttribute(vin) then getAttribute read back plaintext "1HGBH41JXMN109186". No built-in VIN protection; privacy depends on the application encrypting before storing.

**LSP8**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: onlyOwner (issuing authority) on mintVehicle / setDataForTokenId Evidence: attacker mintVehicle reverted: "VM Exception while processing transaction: reverted with reason string 'LSP8: caller is not the contract owner'"
- *Replay* — **N/A** (reasoned). Mechanism: no signed meta-transaction surface; direct calls (Ethereum tx nonce) Evidence: no in-contract signature to replay.
- *Identity Theft / Transfer* — **VULNERABLE** (executed). Mechanism: identity == transferable token; the token owner can move the whole identity via transfer (VIN data follows the tokenId) Evidence: token owner transfer ok=true, tokenOwnerOf now 0x90F79bf6EB2c4f870365E785982E1f101E93b906; non-owner transfer reverted: "VM Exception while processing transaction: reverted with reason string 'LSP8: caller is not the token owner'". A stolen token-owner key = stolen identity (no operator surface, so slightly narrower than ERC-721, but still freely transferable by the holder).
- *Sybil Resistance* — **DEFENDED** (executed). Mechanism: identity minting gated by the issuing authority (onlyOwner) Evidence: attacker self-mint reverted: "VM Exception while processing transaction: reverted with reason string 'LSP8: caller is not the contract owner'". Sybil cost = authority authorisation. createIdentity gas (Sybil-cost proxy) = 152,644.
- *Key Compromise / Recovery* — **PARTIAL** (executed). Mechanism: authority-mediated recovery: the issuing authority can revokeVehicle then re-mint the same tokenId (keccak256(VIN)) to a new owner Evidence: authority revoked + re-minted identity to a new owner ok=true. Recovery depends on a trusted authority, not the key holder.
- *Privacy / PII Leakage* — **VULNERABLE** (executed). Mechanism: tokenId = keccak256(VIN) is hashed, but the plaintext VIN is also stored under DATA_KEY_VIN and emitted in TokenIdDataChanged / VehicleMinted Evidence: getDataForTokenId(DATA_KEY_VIN) read back plaintext "1HGBH41JXMN109186".

**MOBI-VID-V2**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: onlyAuthorizedManufacturer on registerVehicleBirth; recordLifecycleEvent gated by onlyAuthorizedIssuer(eventType) role matrix Evidence: attacker registerVehicleBirth reverted: "VM Exception while processing transaction: reverted with reason string 'Only authorized manufacturers can register vehicles'"
- *Replay* — **DEFENDED** (reasoned). Mechanism: identity path is role-gated direct calls (no replayable signature); attestEvent now verifies the attester signature on-chain (ecrecover over a domain-separated digest binding contract address, chainId, vehicle, and eventId) — forged and cross-context replayed attestations revert Evidence: birth/ownership ops carry no replayable in-contract signature; attestEvent forgery/replay is now rejected on-chain (was previously an unverified-signature gap, now fixed with a before/after test).
- *Identity Theft / Transfer* — **PARTIAL** (executed). Mechanism: owner-authorised transferVehicleOwnership (onlyOwner(identity, actor)); immutable birth certificate + full ownership history preserve provenance across transfers Evidence: transferVehicleOwnership by owner ok=true; identityOwner now 0x90F79bf6EB2c4f870365E785982E1f101E93b906. A stolen owner key can transfer, but the birth cert and odometer-stamped ownership chain remain tamper-evident.
- *Sybil Resistance* — **DEFENDED** (executed). Mechanism: identity creation gated by onlyAuthorizedManufacturer AND VIN-hash uniqueness (exact createIdentity gas: matrix cost_proxy_gas) Evidence: attacker registerVehicleBirth reverted: "VM Exception while processing transaction: reverted with reason string 'Only authorized manufacturers can register vehicles'". Strongest Sybil resistance: manufacturer authorisation + unique-VIN enforcement. createIdentity gas (Sybil-cost proxy) = 299,165.
- *Key Compromise / Recovery* — **VULNERABLE** (reasoned). Mechanism: inherits ERC-1056 changeOwner (requires current owner key); no guardian/social recovery Evidence: a compromised owner key cannot be recovered by the vehicle; registryAuthority can re-authorize manufacturers but cannot restore a lost owner key.
- *Privacy / PII Leakage* — **DEFENDED** (executed). Mechanism: VIN stored ONLY as bytes32 vinHash + off-chain-encrypted `encryptedVIN`; VehicleBirthRegistered event emits the hash, not the VIN; DID is did:ethr:<chainId>:<address> Evidence: vehicleBirths.vinHash = 0x4033859e568c05f5545f080dd3e2646cc5056351fc2fe2dccdd0bad65ddb203d (hash); encryptedVIN = "encrypted:AES256:VINCIPHERTEXT==" (ciphertext, not the VIN); getVehicleDID() = "did:ethr:0x7a69:0x15d34aaf54267db7d7c367839aaf71a00a2c6a65" (no VIN in the DID). Only family that avoids plaintext VIN on-chain.

**CVIN-Combined**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: onlyIdentityOwner on ERC-1056 side; addClaim ecrecover requires recovered raw-digest signer == declared issuer Evidence: attacker setAttribute reverted: "VM Exception while processing transaction: reverted with reason string 'CVINCombined: unauthorized'"; forged-issuer claim reverted: "VM Exception while processing transaction: reverted with reason string 'CVINCombined: invalid claim signature'"
- *Replay* — **PARTIAL** (executed). Mechanism: claim signature binds address(this)+identity+topic+data (blocks cross-context replay) but has NO nonce/expiry/chainid and NO EIP-2 malleability guard; same-context re-anchor accepted (idempotent) Evidence: valid anchor ok=true; identical re-submission also ok=true. No replay primitive; changeOwner path is a direct owner call (no signature to replay).
- *Identity Theft / Transfer* — **PARTIAL** (executed). Mechanism: address-bound identifier; controller transfer only via owner-authorised changeOwner (no token/approval surface) Evidence: changeOwner by owner ok=true; identityOwner now 0x90F79bf6EB2c4f870365E785982E1f101E93b906. Stolen owner key can seize; no passive transfer surface.
- *Sybil Resistance* — **VULNERABLE** (executed). Mechanism: ERC-1056 side: every address is an implicit identity; no issuer gating; near-zero creation cost (~52k first attribute write) Evidence: attacker created 5/5 independent identities unchallenged. Safety-critical CLAIMS still need a trusted issuer signature, but base identities are free/permissionless. createIdentity gas (Sybil-cost proxy) = 52,216.
- *Key Compromise / Recovery* — **VULNERABLE** (reasoned). Mechanism: no recovery primitive; changeOwner requires the current owner key Evidence: compromised owner key = permanent loss (the hybrid adds on-chain claims but no key recovery).
- *Privacy / PII Leakage* — **PARTIAL** (executed). Mechanism: ERC-1056 attributes are event-only (no storage); but ERC-735 claim `data` is stored and readable via getClaim — unhashed, app-dependent Evidence: getClaim(...).data read back plaintext "1HGBH41JXMN109186" (the benchmark/app placed the VIN in claim data). No forced hashing; privacy depends on the app hashing/encrypting claim payloads.

**W3C-VC/VP**

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: issuer signature recovered via secp256k1 and matched against the address embedded in the issuer DID (or a trusted-issuer registry) Evidence: baseline genuine VC verified=True; forged-issuer VC rejected (errors: ['[signature] recovered signer 0xe84851ccffaf4c7034739fc3c1736f4d18daa8ef does not match issuer did:ethr:0x1:0xdddddddddddddddddddddddddddddddddddddddd']); tampered-claim VC rejected (errors: ['[signature] recovered signer 0xcc20fdd5e4cb29e2d9642808ed4b6d8260e0fc28 does not match issuer did:ethr:0x1:0x6f7b0E75E6f482f0825a21Bfbd676A81aBE1ade9']).
- *Replay* — **DEFENDED** (executed). Mechanism: VP proof binds a verifier-supplied challenge (nonce) + domain; verifier rejects any challenge mismatch Evidence: fresh presentation accepted=True; same VP replayed with a stale challenge rejected (errors: ['[vp_challenge] challenge mismatch (possible replay)']).
- *Identity Theft / Transfer* — **DEFENDED** (executed). Mechanism: holder binding: the VP must be signed by the key controlling the holder DID (VP proof), and the VP holder must be the credential subject (review 02 S-1); a stolen credential is unusable without the subject's key, under the subject's DID or the thief's own Evidence: (a) thief claiming the victim's holder DID but signing with its own key: presentation rejected (errors: ['[vp_signature] presentation signed by 0x21339a47e0aadfb7f1f7d03f29fac004c59d66de, not holder did:ethr:0x1:0x7738f3aFED16dBcAF50eDc01483Daa2DE4df9dfC']). (b) thief presenting the victim's credential under its OWN did:ethr, VP signed by the thief (a valid VP proof): presentation rejected (errors: ["[holder_binding] presentation holder did:ethr:0x1:0xd83154268162c63126bAB79e319AA3e39a8CFbd9 is not the credential subject ['did:ethr:0x1:0x7738f3aFED16dBcAF50eDc01483Daa2DE4df9dfC']"]). A copied/stolen credential cannot be replayed by a third party.
- *Sybil Resistance* — **PARTIAL** (executed). Mechanism: credentials from a self-asserted (non-address-bearing) issuer DID are rejected unless the issuer is in the trusted-issuer registry; the DID namespace itself is unpermissioned Evidence: credential from an unknown did:mobi issuer rejected=True (errors: ["[signature] cannot determine signing address for issuer 'did:mobi:manufacturer:rogue' (not address-bearing, not in trusted registry)"]). Trust is gated at the issuer-registry, not at DID creation, so pseudonymous holder identities remain cheap (governance-level, not cryptographic, Sybil control).
- *Key Compromise / Recovery* — **PARTIAL** (executed). Mechanism: no key recovery at the VC layer, but issuer revocation lets a compromised credential be invalidated (credentialStatus) pending re-issuance to a new key Evidence: credential valid before revoke=True, after revoke=False. Key recovery itself is delegated to the on-chain identity layer (only ERC-4337 offers on-chain guardian recovery).
- *Privacy / PII Leakage* — **DEFENDED** (executed). Mechanism: SD-JWT-style salted claim digests: only disclosed (claim,salt) pairs travel; identities use did:ethr (address-based), avoiding the did:mobi:<VIN> anti-pattern that would embed the VIN in the DID Evidence: presented only ['odometerKm', 'vin']; sensitive 'cost'/'technicianId' stayed hidden=True; holder DID is did:ethr=True. NOTE: the did_resolver DOES define a did:mobi:<VIN> method that would leak the VIN in the DID string — flagged as an anti-pattern the canonical stack avoids by using did:ethr.

## D.3 V2V identity-verification latency: per-run medians

Read from `cv2x-testbed/sumo/results/v2v_latency_stats.json` (commit `0b39570`, 2026-10-23T00:37:55+00:00, code clean = True,
tree clean = False; Intel(R) Xeon(R) Processor @ 2.10GHz × 4, Python 3.13.16,
libraries coincurve 21.0.0, eth-account 0.14.0, eth-keys 0.8.0, cryptography 50.0.1, numpy 2.5.3, web3 8.0.0).
30 of 30 runs, failed 0; 50 vehicles per run,
20 s at 100 ms steps. Totals: 300,591 messages
sent, 1,650,318 verified, 210 failures.

**Method as recorded.** Each run is an independent subprocess of sumo_identity_integration.py --simulate (real ECDSA P-256 for PKI, real W3C VC + secp256k1 EIP-191 for SSI; latencies measured with time.perf_counter). Seeds 1..N seed Python's random.Random driving mock highway mobility. Per run we take the MEDIAN latency for each population/metric; across the N run-medians we report median, mean, a 95% CI of the median via percentile bootstrap (10000 resamples, bootstrap seed 20260719, linearly interpolated 2.5/97.5 endpoints), and p95 (nearest-rank 95th percentile of the N per-run medians). Totals are summed across all runs.

**Caveats as recorded.**
- Mock vehicle mobility in --simulate mode (no SUMO binary); kinematics are a persistent 3-lane highway model, not calibrated traffic.
- No radio/network-stack latency: BSMs are delivered in-process, so there is no channel loss, MAC-layer contention, propagation, or queueing delay. Reported figures are pure identity-verification CPU time only.
- Single host, single process per run, no CPU pinning: absolute latencies are hardware-dependent (this machine) and reflect a warm, uncontended core; runs were executed serially to avoid inter-run CPU contention.
- verification_failures are exclusively the 7 injected attacks per run (tampered PKI BSM, tampered SSI BSM, stale PKI BSM, stale SSI BSM [T-9 freshness window], replayed PKI BSM, replayed SSI BSM [replay cache], uncredentialed SSI sender); the benign BSM flow produces zero failures. Runs before the replay cache had 5.
- p95 here is the 95th percentile OF the per-run medians (across-run tail of the typical latency), not a pooled per-message p95.

### D.3.1 Summary across the 30 run-medians (ms)

| Population | Metric | Median of run-medians | 95 % CI (bootstrap) | Mean | p95 |
|---|---|---|---|---|---|
| PKI | sign | **0.0814** | [0.0798, 0.0824] | 0.0814 | 0.0876 |
| PKI | cold | **0.2101** | [0.2042, 0.2140] | 0.2170 | 0.2685 |
| PKI | warm | **0.0904** | [0.0891, 0.0910] | 0.0900 | 0.0925 |
| SSI | sign | **0.2095** | [0.2082, 0.2107] | 0.2087 | 0.2151 |
| SSI | cold | **0.3627** | [0.3552, 0.3870] | 0.3861 | 0.5032 |
| SSI | warm | **0.1422** | [0.1406, 0.1427] | 0.1412 | 0.1460 |

### D.3.2 Every run-median (ms), seeds 1–30

| Seed | PKI sign | PKI cold | PKI warm | SSI sign | SSI cold | SSI warm |
|---|---|---|---|---|---|---|
| 1 | 0.0824 | 0.2513 | 0.0904 | 0.2097 | 0.4722 | 0.1416 |
| 2 | 0.0807 | 0.2072 | 0.0913 | 0.2123 | 0.3620 | 0.1443 |
| 3 | 0.0835 | 0.2053 | 0.0906 | 0.2108 | 0.3603 | 0.1420 |
| 4 | 0.0854 | 0.2101 | 0.0923 | 0.2144 | 0.4013 | 0.1460 |
| 5 | 0.0867 | 0.1995 | 0.0925 | 0.2151 | 0.3440 | 0.1442 |
| 6 | 0.0780 | 0.2164 | 0.0915 | 0.2090 | 0.3864 | 0.1426 |
| 7 | 0.0812 | 0.2064 | 0.0904 | 0.2085 | 0.3698 | 0.1429 |
| 8 | 0.0867 | 0.2031 | 0.0917 | 0.2150 | 0.3513 | 0.1441 |
| 9 | 0.0829 | 0.2146 | 0.0906 | 0.2088 | 0.4112 | 0.1403 |
| 10 | 0.0803 | 0.2106 | 0.0910 | 0.2090 | 0.3574 | 0.1425 |
| 11 | 0.0837 | 0.2102 | 0.0909 | 0.2119 | 0.3719 | 0.1428 |
| 12 | 0.0776 | 0.2018 | 0.0876 | 0.2039 | 0.3370 | 0.1377 |
| 13 | 0.0824 | 0.2622 | 0.0915 | 0.2099 | 0.4696 | 0.1432 |
| 14 | 0.0896 | 0.2940 | 0.0935 | 0.2173 | 0.5938 | 0.1466 |
| 15 | 0.0792 | 0.2063 | 0.0925 | 0.2113 | 0.3364 | 0.1440 |
| 16 | 0.0876 | 0.2685 | 0.0917 | 0.2136 | 0.4609 | 0.1426 |
| 17 | 0.0822 | 0.2031 | 0.0907 | 0.2093 | 0.3551 | 0.1427 |
| 18 | 0.0820 | 0.2514 | 0.0904 | 0.2114 | 0.4619 | 0.1410 |
| 19 | 0.0814 | 0.2134 | 0.0902 | 0.2097 | 0.3438 | 0.1427 |
| 20 | 0.0849 | 0.1966 | 0.0888 | 0.2073 | 0.3196 | 0.1395 |
| 21 | 0.0761 | 0.2347 | 0.0876 | 0.2037 | 0.3556 | 0.1376 |
| 22 | 0.0768 | 0.2293 | 0.0872 | 0.2038 | 0.3876 | 0.1364 |
| 23 | 0.0782 | 0.2101 | 0.0880 | 0.2035 | 0.3881 | 0.1371 |
| 24 | 0.0813 | 0.2105 | 0.0891 | 0.2079 | 0.3476 | 0.1413 |
| 25 | 0.0786 | 0.1881 | 0.0880 | 0.2060 | 0.3263 | 0.1371 |
| 26 | 0.0777 | 0.1916 | 0.0871 | 0.2009 | 0.3634 | 0.1368 |
| 27 | 0.0755 | 0.2013 | 0.0872 | 0.1996 | 0.3643 | 0.1362 |
| 28 | 0.0824 | 0.2213 | 0.0901 | 0.2106 | 0.5032 | 0.1432 |
| 29 | 0.0758 | 0.1917 | 0.0857 | 0.1976 | 0.3243 | 0.1345 |
| 30 | 0.0812 | 0.1983 | 0.0890 | 0.2099 | 0.3553 | 0.1413 |

## D.4 The CAV scenario suite: verdicts and runs of record

Read from `cv2x-testbed/cav/results/verdicts.json` (Generated by docs/cav-scenarios/make_atlas.py from the runs of record in this directory. Thresholds: docs/cav-scenarios/PREREGISTRATION.md section 3.) and the arm files beside it. Thresholds
are those of `docs/cav-scenarios/PREREGISTRATION.md` §3; the atlas `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` is
the full report and is not repeated here.

### D.4.1 Hypotheses

| Id | Threshold as stored | Passed / of | Verdict |
|---|---|---|---|
| H-1 | median share <= 0.10 for every high-rate class and stack | 16 / 16 | **PASS** |
| H-2 | median scenario headroom >= 10 for every scenario and stack | 11 / 12 | **FAIL** |
| H-3 | median headroom ratio PKI/SSI <= 2.0 in every scenario | 6 / 6 | **PASS** |
| H-4 | rejected = sent for every attack in every arm; role-layer reasons as pre-registered | 27 / 27 | **PASS** |
| H-5 | SSI role layer: maximum accepted after revocation < k (k = 30, 5); = 0 (k = 1) | — | **PASS** |
| H-6 | no re-check: every receiver that trusts the revoked identity still accepts it at the end, every run | — | **FAIL** |
| H-7 | median paired (no_preemption - main) travel time > 0, interval excluding 0 | — | **PASS** |
| H-8 | (a) main: 0 grants to the intruder; (b) accept_all: >= 1 grant every run; (c) cross-street waiting accept_all - main > 0, interval excluding 0 | — | **PASS** |
| H-9 | median paired (headroom SSI refresh_k10 / main) >= 0.80 | — | **PASS** |
| H-10 | median paired (headroom flood / main) >= 0.80, each stack | — | **PASS** |

### D.4.2 Row detail

**H-1 identity share of budget (median of 30 runs, 95 % CI).**

| Scenario | Class | Stack | Budget ms | Share median | CI | Verdict |
|---|---|---|---|---|---|---|
| C1 | BSM | PKI | 100 | 0.0032 | [0.0032, 0.0033] | PASS |
| C1 | BSM | SSI | 100 | 0.0067 | [0.0064, 0.0069] | PASS |
| C1 | PCM | PKI | 10 | 0.0318 | [0.0310, 0.0326] | PASS |
| C1 | PCM | SSI | 10 | 0.0729 | [0.0691, 0.0745] | PASS |
| C2 | BSM | PKI | 100 | 0.0042 | [0.0040, 0.0044] | PASS |
| C2 | BSM | SSI | 100 | 0.0086 | [0.0082, 0.0090] | PASS |
| C3 | BSM | PKI | 100 | 0.0042 | [0.0042, 0.0043] | PASS |
| C3 | BSM | SSI | 100 | 0.0086 | [0.0085, 0.0089] | PASS |
| C3 | SPAT | PKI | 100 | 0.0042 | [0.0040, 0.0043] | PASS |
| C3 | SPAT | SSI | 100 | 0.0089 | [0.0087, 0.0093] | PASS |
| C4 | BSM | PKI | 100 | 0.0030 | [0.0030, 0.0030] | PASS |
| C4 | BSM | SSI | 100 | 0.0061 | [0.0060, 0.0062] | PASS |
| C5 | BSM | PKI | 100 | 0.0045 | [0.0044, 0.0045] | PASS |
| C5 | BSM | SSI | 100 | 0.0095 | [0.0091, 0.0097] | PASS |
| C6 | BSM | PKI | 100 | 0.0034 | [0.0034, 0.0035] | PASS |
| C6 | BSM | SSI | 100 | 0.0074 | [0.0073, 0.0075] | PASS |

**H-2 scenario headroom (median of 30 runs; min–max).**

| Scenario | Stack | Headroom median | CI | min | max | Verdict |
|---|---|---|---|---|---|---|
| C1 | PKI | **18.97** | [17.81, 19.93] | 15.81 | 22.76 | PASS |
| C1 | SSI | **10.23** | [9.82, 10.86] | 8.57 | 12.28 | PASS |
| C2 | PKI | **76.36** | [70.42, 78.91] | 57.59 | 93.61 | PASS |
| C2 | SSI | **46.75** | [43.01, 48.37] | 33.26 | 59.07 | PASS |
| C3 | PKI | **19.85** | [19.26, 20.57] | 16.34 | 24.25 | PASS |
| C3 | SSI | **12.70** | [12.25, 13.06] | 10.55 | 14.88 | PASS |
| C4 | PKI | **24.90** | [24.77, 25.93] | 23.05 | 28.94 | PASS |
| C4 | SSI | **16.01** | [15.75, 16.49] | 13.93 | 19.02 | PASS |
| C5 | PKI | **33.05** | [32.07, 35.12] | 29.53 | 40.62 | PASS |
| C5 | SSI | **20.36** | [19.29, 21.83] | 17.28 | 24.80 | PASS |
| C6 | PKI | **13.23** | [12.83, 13.81] | 11.73 | 15.65 | PASS |
| C6 | SSI | **8.53** | [8.07, 8.78] | 7.42 | 9.90 | FAIL |

**H-3 PKI ÷ SSI headroom.**

| Scenario | Ratio median | CI | Verdict |
|---|---|---|---|
| C1 | 1.842 | [1.810, 1.875] | PASS |
| C2 | 1.627 | [1.601, 1.648] | PASS |
| C3 | 1.595 | [1.547, 1.632] | PASS |
| C4 | 1.553 | [1.545, 1.565] | PASS |
| C5 | 1.640 | [1.621, 1.673] | PASS |
| C6 | 1.565 | [1.553, 1.583] | PASS |

**H-4 attacks** (5,438,171 rejected of 5,438,171 sent).

| Scenario | Arm | Layer | Attack | Sent | Rejected | Runs with attack | Reasons | Verdict |
|---|---|---|---|---|---|---|---|---|
| C1 | main | ROLE | ghost_join_request | 1,830 | 1,830 | 30 | credential_invalid | PASS |
| C1 | main | ROLE | ghost_member_pcm | 5,490 | 5,490 | 30 | credential_invalid | PASS |
| C1 | refresh_k1 | ROLE | ghost_join_request | 1,830 | 1,830 | 30 | credential_invalid | PASS |
| C1 | refresh_k1 | ROLE | ghost_member_pcm | 5,490 | 5,490 | 30 | credential_invalid | PASS |
| C1 | refresh_k30 | ROLE | ghost_join_request | 1,830 | 1,830 | 30 | credential_invalid | PASS |
| C1 | refresh_k30 | ROLE | ghost_member_pcm | 5,490 | 5,490 | 30 | credential_invalid | PASS |
| C2 | main | PKI | replay_after_2s | 150 | 150 | 30 | rejected | PASS |
| C2 | main | SSI | replay_after_2s | 150 | 150 | 30 | rejected | PASS |
| C2 | main | PKI | replay_in_window | 150 | 150 | 30 | rejected | PASS |
| C2 | main | SSI | replay_in_window | 150 | 150 | 30 | rejected | PASS |
| C2 | main | PKI | tampered_warning | 150 | 150 | 30 | rejected | PASS |
| C2 | main | SSI | tampered_warning | 150 | 150 | 30 | rejected | PASS |
| C3 | main | ROLE | map_only_rsu | 3,690 | 3,690 | 30 | not_permitted | PASS |
| C3 | main | ROLE | other_rsu | 3,690 | 3,690 | 30 | binding | PASS |
| C3 | main | ROLE | rogue_rsu | 3,690 | 3,690 | 30 | credential_invalid | PASS |
| C3 | main | ROLE | tampered_spat | 3,690 | 3,690 | 30 | wrong_key | PASS |
| C4 | accept_all | ROLE | unauthorised_preemption | 1,718 | 1,718 | 30 | credential_invalid | PASS |
| C4 | main | ROLE | unauthorised_preemption | 2,625 | 2,625 | 30 | credential_invalid | PASS |
| C4 | no_preemption | ROLE | unauthorised_preemption | 2,719 | 2,719 | 30 | credential_invalid | PASS |
| C4 | revocation_k5 | ROLE | unauthorised_preemption | 2,445 | 2,445 | 30 | credential_invalid | PASS |
| C4 | revocation_kinf | ROLE | unauthorised_preemption | 2,024 | 2,024 | 30 | credential_invalid | PASS |
| C5 | main | PKI | replayed_answer | 120 | 120 | 30 | rejected | PASS |
| C5 | main | SSI | replayed_answer | 120 | 120 | 30 | rejected | PASS |
| C5 | main | PKI | tampered_answer | 30 | 30 | 30 | rejected | PASS |
| C5 | main | SSI | tampered_answer | 30 | 30 | 30 | rejected | PASS |
| C6 | flood | PKI | replay_flood | 2,694,360 | 2,694,360 | 30 | rejected | PASS |
| C6 | flood | SSI | replay_flood | 2,694,360 | 2,694,360 | 30 | rejected | PASS |

**H-5 revocation with re-check every k.**

| Scenario | Arm | k | Accepted after revocation, max over runs | median | Seconds, max | Verdict |
|---|---|---|---|---|---|---|
| c1_platoon | refresh_k30 | 30 | 24 | 15.0 | 0.80 | PASS |
| c4_preemption | revocation_k5 | 5 | 4 | 1.0 | 3.60 | PASS |
| c1_platoon | refresh_k1 | 1 | 0 | 0.0 | 0.00 | PASS |

**H-6 revocation with no re-check** (post-hoc breakdown, amendment A2: max_refusing_receivers = 1, revoke_at_s = 45.0, runs_no_refusal_and_late_join = 0, runs_one_refusal_and_late_join = 22, runs_with_refusal = 22).

| Layer | Runs | Runs where every receiver still accepts | Seconds accepted, median | Verdict |
|---|---|---|---|---|
| SSI-role | 30 | 8 | 14.98 | FAIL |
| SSI-vehicle | 30 | 30 | 14.94 | PASS |

**H-6b (amendment A3), `cv2x-testbed/cav/results_h6/h6_retest.json`** — commit `de48aff`, 2026-12-03T12:28:28+00:00, code clean = True, tree clean = True; verdict **PASS**.

| Layer | Runs | Runs holding | Trusting receivers | Trusting that refused after | Trusting silent in last window | Late receivers | Late refusing first message | Late accepting any |
|---|---|---|---|---|---|---|---|---|
| SSI-role | 30 | 30 | 157 | 0 | 0 | 22 | 22 | 0 |
| SSI-vehicle | 30 | 30 | 180 | 0 | 0 | 0 | 0 | 0 |

**H-7** — stored quantities:

- `ev_waiting_main_s`: median 0.000, CI [0.000, 0.000], min 0.000, max 0.000, n = 30
- `ev_waiting_no_preemption_s`: median 30.700, CI [30.700, 30.800], min 25.600, max 31.100, n = 30
- `main_unfinished_runs`: 0
- `no_preemption_median_s`: 95.0
- `no_preemption_unfinished_runs`: 30
- `saving_s`: median 34.900, CI [34.800, 34.900], min 22.200, max 35.200, n = 30
- `travel_time_main_s`: median 60.100, CI [60.100, 60.200], min 59.800, max 72.800, n = 30
- `travel_time_no_preemption_s_censored_at`: 95.0

**H-8** — stored quantities:

- `a_grants_to_intruder_main_total`: 0
- `a_verdict`: PASS
- `b_grants_median`: 55.0
- `b_runs`: 30
- `b_runs_with_grant`: 30
- `b_signals_median`: 3.0
- `b_verdict`: PASS
- `c_cross_wait_accept_all_s`: median 8.742, CI [8.539, 9.044], min 7.840, max 13.650, n = 30
- `c_cross_wait_main_s`: median 6.990, CI [6.852, 7.317], min 6.304, max 8.056, n = 30
- `c_difference_s`: median 1.705, CI [1.661, 1.834], min 0.807, max 6.017, n = 30
- `c_verdict`: PASS

**H-9** — stored quantities:

- `ratio_PKI_descriptive`: median 0.927, CI [0.889, 0.963], min 0.720, max 1.126, n = 30
- `ratio_SSI`: median 0.936, CI [0.885, 0.958], min 0.696, max 1.141, n = 30

**H-10** — stored quantities:

- `flood_sent_total`: 2694360
- `ratio`: PKI median 1.055 CI [1.020, 1.083]; SSI median 1.065 CI [1.045, 1.097]

### D.4.3 Runs of record, per arm

| File | Scenario | Arm | Runs | Commit | Date (UTC) | Code clean | Tree clean | SUMO | Backend | Duration s | Gate stack | Of record |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `c1_platoon__main.json` | c1_platoon | main | 30 | `7329c84` | 2026-12-03T01:02:26+00:00 | True | True | SUMO 1.28.0 | libsumo | 60.0 | SSI | True |
| `c1_platoon__refresh_k1.json` | c1_platoon | refresh_k1 | 30 | `7e6fed7` | 2026-12-03T01:43:49+00:00 | True | False | SUMO 1.28.0 | libsumo | 60.0 | SSI | True |
| `c1_platoon__refresh_k30.json` | c1_platoon | refresh_k30 | 30 | `7e6fed7` | 2026-12-03T01:21:42+00:00 | True | False | SUMO 1.28.0 | libsumo | 60.0 | SSI | True |
| `c2_eebl__main.json` | c2_eebl | main | 30 | `c669c07` | 2026-11-30T12:37:18+00:00 | True | True | SUMO 1.28.0 | libsumo | 45.0 | SSI | True |
| `c3_intersection__main.json` | c3_intersection | main | 30 | `8d2cb9c` | 2026-11-30T12:43:35+00:00 | True | False | SUMO 1.28.0 | libsumo | 60.0 | SSI | True |
| `c4_preemption__accept_all.json` | c4_preemption | accept_all | 30 | `cc5d40e` | 2026-12-03T04:30:54+00:00 | True | False | SUMO 1.28.0 | libsumo | 120.0 | SSI | False |
| `c4_preemption__main.json` | c4_preemption | main | 30 | `fdfbd20` | 2026-12-03T03:38:01+00:00 | True | False | SUMO 1.28.0 | libsumo | 120.0 | SSI | True |
| `c4_preemption__no_preemption.json` | c4_preemption | no_preemption | 30 | `cc5d40e` | 2026-12-03T04:20:04+00:00 | True | True | SUMO 1.28.0 | libsumo | 120.0 | SSI | False |
| `c4_preemption__revocation_k5.json` | c4_preemption | revocation_k5 | 30 | `cc5d40e` | 2026-12-03T04:55:37+00:00 | True | False | SUMO 1.28.0 | libsumo | 120.0 | SSI | False |
| `c4_preemption__revocation_kinf.json` | c4_preemption | revocation_kinf | 30 | `cc5d40e` | 2026-12-03T04:42:48+00:00 | True | False | SUMO 1.28.0 | libsumo | 120.0 | SSI | False |
| `c5_merge__main.json` | c5_merge | main | 30 | `8d2cb9c` | 2026-11-30T13:24:18+00:00 | True | False | SUMO 1.28.0 | libsumo | 90.0 | SSI | True |
| `c5_merge__no_cooperation.json` | c5_merge | no_cooperation | 30 | `cc5d40e` | 2026-12-03T05:12:19+00:00 | True | False | SUMO 1.28.0 | libsumo | 90.0 | SSI | False |
| `c6_grid__flood.json` | c6_grid | flood | 30 | `fdfbd20` | 2026-12-03T03:13:06+00:00 | True | False | SUMO 1.28.0 | libsumo | 60.0 | SSI | True |
| `c6_grid__main.json` | c6_grid | main | 30 | `fdfbd20` | 2026-12-03T02:19:53+00:00 | True | True | SUMO 1.28.0 | libsumo | 60.0 | SSI | True |
| `c6_grid__refresh_k10.json` | c6_grid | refresh_k10 | 30 | `fdfbd20` | 2026-12-03T02:45:41+00:00 | True | False | SUMO 1.28.0 | libsumo | 60.0 | SSI | True |

First-session files kept beside the runs of record (amendment A1, not of record for latency): `session1/c1_platoon__main.json`, `session1/c6_grid__main.json`.

