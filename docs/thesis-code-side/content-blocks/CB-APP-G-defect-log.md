---
id: CB-APP-G-defect-log
kind: appendix
extends: Ch. 4 §4.5, Ch. 6 §6.3
sources: [docs/DEFECT_LOG.md]
status: drafted
generated_by: tools/thesis_code_side/make_defects_appendix.py (do not edit; run the script)
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Appendix G — The defect log, tabulated

Every row of `docs/DEFECT_LOG.md` as committed, grouped as the log groups them, with a count by severity and
status word. The log is the evidence behind §6.3's statement that implemented surface carries risk the comparison
never priced, and behind CB-03-ALT-1's account of what the measurement rules caught. Cells are truncated at 300
characters; the log holds the rest.

## G.1 Summary

| Section | Rows | High | Medium | Low | Other | Fixed | Partly fixed | Disclosed / documented | Open | Other status |
|---|---|---|---|---|---|---|---|---|---|---|
| A. Found by the verification passes (2026-09-24), all fixed | 6 | 3 | 2 | 1 | 0 | 6 | 0 | 0 | 0 | 0 |
| B. Found by the S7 feature demos (2026-10-04) — open unless marked | 22 | 9 | 10 | 3 | 0 | 14 | 0 | 4 | 1 | 3 |
| C. What is still open after the fix pass, and what each needs | 14 | 0 | 9 | 3 | 2 | 0 | 0 | 0 | 14 | 0 |
| F. Found by the adversarial review of 2026-10-09 (after-action report  | 9 | 2 | 4 | 3 | 0 | 8 | 1 | 0 | 0 | 0 |
| G. Found by the audit that closed work milestone WM-1 (after-action re | 29 | 3 | 14 | 12 | 0 | 17 | 2 | 5 | 5 | 0 |
| **Found (A, B, F, G)** | **66** | **17** | **30** | **19** | **0** | **45** | **3** | **9** | **6** | **3** |

The status word is read from the first words of the log's status cell; a row the heuristic cannot place is counted under *Other* in the severity columns only when its severity is not H, M or L (for example `design`). Section C lists the items still open after the fix passes with the author decision each needs; those items also appear in B with their original rows.

## G.2 The rows

### A. Found by the verification passes (2026-09-24), all fixed

| Id | Where | Defect | Sev | Status | Figures quoted are |
|---|---|---|---|---|---|
| D1 | `CVINVehicleDIDRegistry` | service-endpoint and delegate functions unreachable (owner check vs wrapper as sender) | H | fixed `708302a` (`vehicleOwnerOf`) | history |
| D2 | `CVIN_NFT_DID_ERC721_Monolithic` | `_balances += tokenId` instead of `+= 1` | M | fixed `708302a` | history |
| D3 | ERC-1056 test | EIP-191 signing against a raw-`ecrecover` contract | L (test) | fixed `708302a` | history |
| D4 | `erc1056_provider.py` | key resolution returned the placeholder `"0x04..."`; blockchain verification could never succeed | H | fixed `1d4ad07` | history |
| D5 | `erc1056_provider.py` | vehicle transactions deployer-signed, rejected by `onlyOwner` | M | fixed `1d4ad07` | history |
| D6 | `CVINVehicleCredential1155` | `issuerTransferCredential(from == to)` deleted the VIN mapping | H | fixed `a798370` (+ regression test) | history |

### B. Found by the S7 feature demos (2026-10-04) — open unless marked

| Id | Where | Defect | Sev | Status | Figures quoted are |
|---|---|---|---|---|---|
| D7 | `CVINVehicleCredential1155` | an issuer that is also an approved operator can move the BIRTH_CERT with standard `safeTransferFrom`, which does **not** re-bind `vehicleVIN`/`vinHashToVehicle`; a later `issuerTransferCredential` propagates an empty VIN (`keccak256("")`) | **H** | **fixed `d941ad5`** (decision D-I): the standard `safeTransferFrom` / `safeBatchTransferFrom` entry points revert for everyone; the only inter-address moves are the issuer paths, and `issuerTransferIdentity(from, to)` moves the BIRTH_CERT with every held credential in one `TransferBatch`, re-binding | history |
| D8 | `CVINVehicleCredential1155` | standard transfers reach unregistered addresses; burning the BIRTH_CERT orphans other credentials; any issuer can revoke any issuer's credentials; `URI` event never emitted | M | **first three fixed `d941ad5`** (decision D-G): a per-vehicle bitmap of held credential types (types bounded to 1..255, `credentialTypesOf`) lets the contract refuse a BIRTH_CERT burn or lone move while other credentials are held, refuse non-BIRTH credentials to unregistered addresses, and move the  | history |
| D9 | `CVIN_NFT_DID_ERC721.payToll` | after `renounceOwnership`, tolls are sent to `address(0)` (burned) | M | **fixed `d941ad5`**: `payToll` reverts "no toll operator (ownership renounced)"; 2 regression tests (`payTollAfterRenounce.regression.test.js`); `erc-721/demos/token-economics.js` asserts the revert | history |
| D10 | `MOBIVIDRegistry.getVehicleDID` | returns `did:ethr:0x7a69:<40 hex>` **without `0x`** on the address — non-conformant `did:ethr`; the adapter's `resolve()` copies it | **H** (conformance claim) | **fixed `65a143f`**: string builder emits `0x`; L2 MOBIVID regression test checks the did:ethr ABNF; `mobi-vid/demos/did-resolution.js` asserts the full shape. Follow-up done 2026-10-04: external DID suite re-run on `did:ethr:0x7a69:0x2244c598f83916430028a1b3c438c640ca0e0375` minted by `getVehicleDI | history |
| D11 | `mobi_vid_provider.verify_message` | verified against the public key **embedded in the message**, so an impostor signing with its own key under the vehicle's DID passed | **H** (security claim) | **fixed 2026-10-04 (registration-record binding)**: the key is resolved from the vehicle's registration record by `vehicle_did`; an embedded key must match it; unknown and revoked vehicles rejected (on-chain `isRevoked` consulted when a contract is attached); 6 regression tests in `sandbox/py-suites | history |
| D11b | `mobi_vid_provider` registration | the vehicle's key is generated *after* the on-chain birth and never anchored on-chain, so a verifier without the registration record has no authoritative key to bind to | **H** (completes D11) | **fixed `d941ad5`** (decision D-H): `MOBIVIDRegistry.anchorVehicleKey` publishes the key as the ERC-1056 attribute `did/pub/secp256k1/veriKey/base64` (100-year validity) — the registering manufacturer once and only before the first sale, the owner at any time; the provider generates the key before t | history |
| D12 | `CVINVehicleLSP8` | `DATA_KEY_VIN` overwritable by the authority (VIN no longer hashes to the tokenId); a revoked VIN can be re-minted and inherits stale data keys; `force=false` to the collection itself succeeds (no LSP1 probing) | M | **second half fixed by the merge (`bd90004`, review-2 K-8)**: token records carry a generation and the data store is keyed `tokenId => generation => key`, so a revoked and re-minted VIN no longer inherits stale data keys (`lsp8/demos/revocation.js` asserts it). **Open**: `DATA_KEY_VIN` overwritable  | history |
| D13 | ERC-721, ERC-1155, LSP8 | VINs are case-sensitive: the lower-cased VIN mints a second identity (no normalisation; ISO 3779 checks only on length, ERC-721 only) | **H** (Sybil-adjacent) | **fixed `241642e`**: identical `_normalizeVIN` helpers in `CVINVehicleNFT`, `CVINVehicleCredential1155` (+ `vinHashOf`/`vehicleForVIN` views) and `CVINVehicleLSP8` — 17 bytes, a–z upper-cased, bitmap check against 0–9/A–Z minus I/O/Q; the ISO 3779 check digit is deliberately **not** enforced (manufa | history |
| D14 | ERC-721 | `INSPECTOR_ROLE` gates nothing; `deactivateVehicle` is advisory and irreversible | L | document or remove | history |
| D15 | ERC-4337 | `recoverOwner` leaves the guardian in place (a permanent super-owner); the minimal EntryPoint rolls back the nonce on inner revert | M | document as a property of the minimal harness; consider clearing the guardian on recovery | history |
| D16 | MOBI VID registries | `revokeIdentity` repeatable (moves `revokedAt`); `changeOwner` ignores the revoked flag and bypasses ownership history; `revokeAttribute` accepts a mismatched value; the OWNER issuer role is registry-wide; `transferRegistryAuthority` emits no event; `nonce` is dead state | M | **fixed `65a143f` (via D21) and the merge `bd90004` (review-2 K-3, K-15)**: `revokeIdentity` single-shot; `changeOwner` reverts for a revoked identity and, for a born vehicle, reverts outright ("MOBIVID: use transferVehicleOwnership") so the ownership history can no longer be bypassed; OWNER-role li | history |
| D17 | OpenZeppelin 5.x ERC-1155 | self-`setApprovalForAll` accepted | L | upstream behaviour; note only | history |
| D18 | `CVINVehicleDIDRegistry.setVehicleAttributes` | passes `type(uint256).max` as validity; `EthereumDIDRegistry.setAttribute` computes `block.timestamp + validity` → arithmetic panic; the eight-attribute birth record is **unreachable** through the wrapper | **H** | **fixed `65a143f`**: `PERMANENT_ATTRIBUTE_VALIDITY = 100 * 365 days`; the eight-attribute birth record is reachable through the wrapper (83,290 gas in the L2 test; `erc-1056-uport/demos/attributes.js` asserts all eight `DIDAttributeChanged` with `validTo = now + validity`). Consequence for the chapt | history |
| D19 | `CVINVehicleDIDRegistry` | after `transferVehicleOwnership` the wrapper stays ERC-1056 `identityOwner` with no release function; the new owner cannot act on the registry directly | M | add a release/hand-back function; document the custody model | history |
| D20 | `CVINVehicleDIDRegistry.createVehicleDID` | an owner that already has a VIN silently overwrites `didToVIN` (reverse map not one-to-one) | M | require no existing mapping or support many VINs explicitly | history |
| D21 | `ERC1056Registry` (vehicle profile) | `DIDRevoked` carries no `previousChange`, so `revokeIdentity` **severs the `changed()` linked list** that `did:ethr` resolution walks; `revokeIdentity` repeatable; `changeOwner` not gated by the revoked flag; `updateVehicleKey` adds a key without revoking the old one | **H** (resolution correctness) | **fixed `65a143f`** (decision D-F, revocation terminal): `DIDRevoked(identity, revokedAt, previousChange)`; a second `revokeIdentity` reverts "Identity already revoked"; every mutator including `revokeDelegate`/`revokeAttribute` carries `notRevoked`; the MOBI copy is byte-identical (CI-checked). L2  | history |
| D22 | `CVINCombinedIdentity` | `addClaim`/`removeClaim` bump `changed` without an ERC-1056 event — the linked list is cut at every claim operation (the adapter range-scans to compensate); `revokeDelegate` stores a timestamp; no EIP-2 low-s guard; no identity-level revocation | **H** (resolution correctness) | **fixed `65a143f`, revised by the merge (`bd90004`, decision M-A)**: the review-2 lineage fixed the same cut the other way (K-6: claim ops no longer advance `changed[]`). Merged semantics: claim ops do **not** advance the chain head and still emit `DIDClaimChanged(…, previousChange)` — the walk is n | history |
| D23 | `CVIN_SCBasedAccOrID_DID_ERC725Basic` | `execute` is a stub (emits `Executed`, performs no call) — the L1 signed-op figure (28,358 gas) is the cost of an event; `approve` is a public no-op; duplicate `addKey` leaves a dangling `getKeys` entry after `removeKey`; `transferOwnership(0)` unguarded | M | manifest reason corrected to "stub" (`2b38536`, reviewed flag kept). **Open**: implement or remove `execute`; fix key bookkeeping; guard `transferOwnership(0)` | history |
| D24 | `CVINVehicleERC725XY` | unrestricted DELEGATECALL can overwrite slot 0 (`_owner`) — spec-conformant but bricks the identity; `setData` payable; VIN freely rewritable and duplicable across accounts | M | document the executor hazard; VIN immutability after creation | history |
| D25 | `CVINVehicleClaimHolder` | no issuer whitelist (an impostor `MANUFACTURER_CERT` is accepted); a `VIN_ATTESTATION` for a different VIN accepted on topic 1; raw-digest signatures rejected while CVIN-Combined rejects EIP-191 — the two claim contracts are signature-incompatible | **H** (veracity) | **D25a/D25b fixed `ad470b6`**: `authorizeIssuer`/`revokeIssuer`/`isAuthorizedIssuer` (owner-only; the owner is exempt as self-issuer); `addClaim` checks signature → issuer authorised → topic-1 VIN binding (`_encodesHolderVin`: the trailing `bytes(vin).length` bytes of the claim data must hash to `vi | history |
| D26 | both ERC-1056 registries and the hybrid | `changeOwner(id, address(0))` restores self-control instead of locking the identity | M | treat zero as "lock" or reject | history |
| D27 | `did_resolver.py` (`did:ethr`) | `verificationMethod[].blockchainAccountId` is emitted as `eip155:0x7a69:<address>` — a hex chain id — whereas CAIP-10 / the did:ethr method specification use the decimal chain reference (`eip155:31337:<address>`). Found by the conformance re-run on a registry-minted DID (`docs/conformance/W3C_DID_TE | L (interop) | **fixed by the merge (`bd90004`, review-2 S-10)**: the merged resolver writes the decimal CAIP-10 chain reference (`eip155:31337:…`); conformance inputs regenerated; external suite 335/336 on the merged resolver (`W3C_DID_TEST_SUITE.md` §12) | history |

### C. What is still open after the fix pass, and what each needs

| Item | Sev | Blocked on | Suggested treatment |
|---|---|---|---|
| D15 (ERC-4337 guardian persists) | M | author: is "guardian as permanent super-owner" the intended recovery model? | document, or clear the guardian on recovery |
| D19 (wrapper custody after transfer) | M | author: custody model | release function |
| D20 (one owner, many VINs) | M | author: policy | require no existing mapping, or support many |
| D23 (`execute` stub) | M | author: implement or drop the L1 signed-op cell for ERC-725 basic | — |
| D24 (unrestricted DELEGATECALL) | M | author: document as the spec's executor hazard | VIN immutability after creation |
| D25c (signature scheme) | design | author decision — recommendation EIP-191 | one scheme across claim contracts |
| D26 (`changeOwner(0)`) | M | author: lock or reject | — |
| D22 rest (`revokeDelegate` stores a timestamp; no low-s guard; no identity-level revocation) | L | — | listed under "fixed" in §B although its own text names these parts open (WM-1 audit U-F9) |
| D33 rest (`benchmarks/run.js` `dirtyMeasured` inert) | M | the next metrics-harness run of record (the fix changes the harness's measured-code hash) | root-anchored pathspecs, as in `run_stamp.js`; N-19 |
| D8 rest (flat issuer role: any issuer may revoke another's credential) | M | author: per-issuance issuer records would change the credential model | documented in the contract and the ERC-1155 README |
| D12 rest (`DATA_KEY_VIN` overwritable; no LSP1 probing) | M | author: should the VIN data key be immutable after mint? | immutable VIN key; document the LSP1 gap |
| D16 rest (`revokeAttribute` value, silent `transferRegistryAuthority`, dead `nonce`) | L | — | document |
| D14, D17 | L | — | document |
| D10 follow-up | — | done 2026-10-04 | external DID suite run on a registry-minted `did:ethr`: 335/336, identical to the fixture run (`docs/conformance/W3C_DID_TEST_SUITE.md` §8) |

### F. Found by the adversarial review of 2026-10-09 (after-action report 11) — work milestone WM-1

| Id | Where | Defect | Sev | Status | Figures quoted are |
|---|---|---|---|---|---|
| D28 | `cv2x-testbed/sumo/infrastructure_layer.py` | message fields not bound to the credential: a valid RSU could sign SPaT naming another intersection (and a controller an update for another intersection), accepted on cold and warm paths [B1] | H | fixed `f1f9e37` (binding to `intersectionId`/`stationId`; I2 check (h); register #45) | history |
| D29 | same | replay inside the 1 s freshness window accepted, to the same and to other receivers, though the design promised a replay check [B2] | H | fixed `f1f9e37` (per-receiver replay cache; I2 check (i)). Residual, by design: a fresh message relayed to a receiver that never heard it is not detectable by a replay cache | history |
| D30 | same | warm path never re-checked credential expiry; the first fix read `expirationDate` while the VC layer writes `validUntil` and was inert until its test failed [B4] | M | fixed `f1f9e37` | history |
| D31 | same | an unhashable `sender_did` raised outside the guarded block (crash instead of rejection) [B6] | L | fixed `f1f9e37` | history |
| D32 | `sumo_identity_integration.py` CLI | `--refresh-k 0` silently meant "never re-check" (k = ∞) [B7] | L | fixed `f1f9e37` (rejected) | history |
| D33 | `1_blockchain-identity/scripts/lib/run_stamp.js`, `sumo_identity_integration.py` `_environment()`, `1_blockchain-identity/benchmarks/run.js` | producing-code "dirty" flags used repository-relative pathspecs from a subdirectory and could never be true [C1; found by the orchestrator in report 11 R0] | M (rigour: runs of record were vouched for by an inert flag) | partly fixed: `b1d3f72` for the run stamp and the harness header, with a CI probe; **open** for `benchmarks/run.js` (N-19, with the next harness run of record). Every affected run was shown clean on other evidence | history |
| D34 | `docs/testing/check_stamps.py` | `tree_clean` shown under "dirty" without negation: the inventory read inverted for every Python header [C2] | L | fixed `b1d3f72` | history |
| D35 | `docs/testing/check_docs_numbers.py`, `stale_numbers.yaml` | scanned 7 files; substring history markers ("old " in "cold ") and number formatting let live superseded figures pass; one listed "stale" value was current (#34) [C3, C4] | M | fixed `36e0309` (87 files, normalisation, whole-word markers) | history |
| D36 | `docs/figures/make_dashboard_data.py` | `--check` did not cover the published page; status parser not anchored; crux evidence counted non-V and missing rows [C5, C7, C8] | M | fixed `36e0309` | history |

### G. Found by the audit that closed work milestone WM-1 (after-action report 12) — 2026-10-10

| Id | Where | Defect | Sev | Status | Figures quoted are |
|---|---|---|---|---|---|
| D37 | `infrastructure_layer.py` `canonical()` | a deeply nested message (depth ~100,000) crashes the Python process (segfault in the JSON encoder) instead of being rejected [B-F2] | M | **fixed 2026-10-14** (WM-2 C0, verifier v3, `7d08dce`): message and credential walked without recursion before canonicalisation; deeper than 32 or more than 5,000 values → `malformed`; tests fail on v2 (the 100,000-deep case by segfault); I2 check (l) | history |
| D38 | `infrastructure_layer.py` `_binding_ok` | field binding fails open: no check when the credential lacks `intersectionId`/`stationId`, and the station check only when the message carries `rsu`; a TMC credential listing SPaT could sign any intersection [B-F3, A-routing, P-F27] | M | **fixed 2026-10-14** (verifier v3): rsu and controller credentials must name stationId and intersectionId; SPaT/MAP carry `rsu` and `intersection`, SignalStateUpdate `intersection`; missing → `binding`; I2 check (k) | history |
| D39 | `InfrastructureLayer.__init__`, harness CLI | `refresh_every` accepts nan, inf, 1.5, True (nan silently disables the re-check); the CLI crashes on `--refresh-k abc` [B-F4] | M | **fixed 2026-10-14** (verifier v3): `refresh_every` an integer ≥ 1 or None (bool, float, NaN, inf rejected); `--refresh-k abc` is a parser error | history |
| D40 | credential validity on both paths | checked against the wall clock, not the injected clock or `now` [B-F5, A-routing] | L | **documented 2026-10-14** (verifier v3): credential validity is calendar time, checked against the wall clock on both paths; the injected clock is simulation seconds and drives freshness only | history |
| D41 | cold path DID check | only the last `:` segment of the DID is compared with the recovered address; method and chain are not validated [B-F8] | L | **fixed 2026-10-14** (verifier v3): the cold path requires `did:ethr:<authority network>:<recovered address>` | history |
| D42 | I2 gate (harness) | the three warm variants are not asserted warm (`cold` ignored by the pass rule); the committed data show cold False in 30/30 runs [B-F6] | L | **fixed 2026-10-14** (WM-2 C0): the I2 gate (`run_infra_stats.i2_failures`) fails a warm variant that ran cold; the v3 run of record has all three warm in 30/30 runs | history |
| D43 | `docs/MEASUREMENT_CONDITIONS.md` #29, #30, #34, #35, #36, #39 | **register V rows kept pre-merge harness values after the harness was re-run on 2026-10-09** (ERC-735 create 1,535,776 vs 1,757,881; ERC-1155 lifetime +9.6 %; margins over ERC-1155 1.10× vs 1.20× and over ERC-735 5.1× vs 5.52×); #39's HTTP run measured the pre-merge contracts; WM-1's report said "no | H | fixed 2026-10-10: rows re-stated from run `7a9a996` with history; #39 to U pending a re-run (WM-2 A6); no conclusion changed (frontier and dominance sets identical) | history |
| D44 | `docs/testing/stale_numbers.yaml` | 1,535,776 removed from the stale list in pass 11 on the strength of the stale #34 [A-F2] | M | fixed 2026-10-10 (restored, with rounded forms) | history |
| D45 | gas-determinism statements and rule | "deterministic, byte-identical" stated without "for fixed inputs"; I4's two-run range understated the spread [A-F3, B-F9, T-F13] | M | fixed 2026-10-10 (rule and statements qualified; I4 re-reported over 30 runs) | history |
| D46 | chapter 7 | H5 called "Pareto-optimal" without the scope register #36 requires [A-F4] | H | fixed 2026-10-10 | history |
| D47 | CI | no guard noticed a deleted test or demo (registers built from recorded runs); PRs into the default branch ran no CI [T-F2, T-F11] | M | partly fixed 2026-10-10: the Hardhat count (`check_test_counts.py`) and the PR triggers; demo count open (WM-2) | history |
| D48 | stale-figure checker, round 3 | test-count phrasings ("217 tests", "369-test") not matched; ordinary words excused whole lines; arrow rule matched substrings [T-F1, T-F17, B-F7] | M | fixed 2026-10-10 | history |
| D49 | `run_stamp.js` and the Python header scope | producing code outside the scoped paths (the security harness, `cv2x-testbed/scripts`, post-processing scripts) does not mark a run dirty [T-F10] | M | **fixed 2026-10-12** (WM-2 A2, after-action report 14): one scope table (`tools/run_identity/scopes.json`, generated from `producers.json` by resolving each producer's import closure) read by both helpers; 14 of 20 producers call it (the metrics harness at A6, N-19; the four unstamped producers at A | history |
| D50 | seven V rows (#21, #26 part, #27, #32, #33, #37, #38) | the producing code changed after the stamped commit (merge, MOBI provider, harness flags); the register did not say so [T-F5] | M | disclosed 2026-10-10 (register note; stamp inventory column); re-runs WM-2 A3b | history |
| D51 | `cv2x-testbed/identity/erc1056_provider.py` `_ValidityClock` | key validity is decided against the verifier's **wall clock** whenever `validTo` is more than 900 s from it; a revocation sets `validTo` to the chain's block time, so a verifier whose clock is >15 min behind the chain (or a test chain advanced with `evm_increaseTime`) accepts a **revoked key**; `tes | H | **fixed 2026-10-14** (WM-2 C0, `7d08dce`): key validity is decided against the latest block timestamp on every full resolution (one more eth_getBlockByNumber); two regression tests fail on the old provider; the testbed suite passes on a fresh node and on one 2,000 s ahead. Residual on the probe path | history |
| D52 | `EthereumDIDRegistry` signed operations | the signed digest binds the registry address and nonce but **not the chain id**: replayable on another chain where the registry has the same address and the signer the same nonce (source-based, not executed; upstream ERC-1056 behaviour) [U-F8] | M | documented (threat model G3 narrowed); a fix departs from the upstream bytecode (review-2 K-12 "keep upstream byte-faithful", N-9) — author decision | history |
| D53 | `EthereumDIDRegistry.changeOwnerSigned` | for identity `0x0`, a stranger's call with v=27, r=s=0 succeeds (ecrecover returns 0 = `identityOwner(0)`), seizing `owners[address(0)]`; impact limited to DID 0x0 [U-F9, executed by the auditor] | L | open: WM-2 C2 (require a non-zero signer); also an upstream-fidelity question (N-9) | history |
| D54 | `MOBIVIDRegistryV2.attestEvent` | the attester's self-signature adds no authority: any role-holder can attest any vehicle's event, and the same attester can attest twice [U-F10] | M | fixed 2026-10-17 (WM-2 C2, report 22): the attester must be the vehicle's owner or its stored `veriKey` delegate, once per event; the MOBI registry now stores delegations (`validDelegate`); 3 regression tests fail on the old code; attestEvent execution gas 169,361 → 198,694 Superseded alternative: t | history |
| D55 | tests that could not fail | VC proof options not pinned (signing payload mutant passed 358 tests); odometer rollback had no positive test; forged attestations untested; D2 caught only by demos (Hardhat ids all 1) [U-F3] | M | fixed 2026-10-10: `test_proof_options_signed.py`, `test_aggregator_checks.py`, `balanceCountsTokens.regression.test.js`; each shown to fail on its mutant | history |
| D56 | `npx hardhat test` | rewrites tracked report files (`L1-asymmetry.*`, `attack_results.json`) as a side effect [U-F11, T-routing] | L | **partly fixed 2026-10-14** (WM-2 A4, after-action report 15): the security matrix now goes to the untracked `runs/security-matrix/<run-id>/` with a manifest and reaches `attack_results.json` only through `npm run security:promote` (`tools/run_identity/promote.py`, 13 refusal tests); a full security | history |
| D57 | `cv2x-testbed/identity/mobi_vid_provider.py` | `_registered_key_for` defined twice in one class; the first copy is dead code with a stale docstring [U-F13] | L | open: WM-2 G | history |
| D58 | `docs/MEASUREMENT_CONDITIONS.md` #31 | the row quotes ERC-1056 resolution at h = 50 as "median ≈65–71 ms in-process", but its run of record (`7a9a996`, `tables/scale_latency.csv`, h=50) reads 103.177 / 134.283 ms median / p95; the RPC count (112) and bytes (87 KB) agree [found by the F3 capture, after-action report 16] | M | fixed 2026-10-14: latency re-stated from the run of record, the old value kept as history; no conclusion rests on the millisecond figure (the row's claim is linear growth in RPC calls) | history |
| D59 | `docs/thesis/chapter6-discussion/README.md` | "the only failures were exactly the 90 injected attacks (3 per run × 30 runs)"; #27 and `v2v_latency_stats.json` say 150 (5 injected attacks × 30 runs) [F2 capture] | L | fixed 2026-10-14 (the sentence now quotes #27) | history |
| D60 | #33 and `cv2x-testbed/results/lifecycle_parity.*` | the row's headline latencies (birth 14.13 ms …) are from the first run, whose bytecode is gone; the committed files hold the disclosed second run (birth 17.689 ms …). The row says so in its notes, but a reader of the headline gets the first run [F2 capture] | L | open: WM-2 A3b re-states #33 from the committed run (or re-runs it), first-run values as history | history |
| D61 | `sandbox/options/*/demos/_lib.js`, `sandbox/grand/run.py` | five options (ERC-1155, ERC-4337, ERC-721, LSP8, MOBI VID) mark only mined transactions `onchain`, so their reads and expected reverts count as "off-chain"; the grand runner's three-way split (mined / on-chain no gas / off-chain) is therefore not comparable across options, and only the mined count i | L | open: Phase 2 F3 classifies steps by function and note instead of the flag (`docs/phase2/focus/F3_interaction_modes/`); the grand report's split is labelled as not comparable until then | history |
| D62 | `docs/SCOPE_CHANGES.md` SC-13 | cites the parity result as "register #30"; it is #33 [scope reconciliation] | L | fixed 2026-10-14 by an appended correction entry (past entries are not edited) | history |
| D63 | `cv2x-testbed/identity/erc1056_provider.py` probe path (residual of D51) | after the D51 fix, a full resolution decides key validity in chain time, but the probe path judges a cached key's time-based expiry against the chain time learned at the last full resolution plus the 900 s margin; a chain clock that jumps forward by more than the margin between resolutions (possible | L | documented 2026-10-14 (WM-2 C0); a probe that also reads the block timestamp would close it at one extra RPC per probe | history |
| D64 | `cv2x-testbed/identity/mobi_vid_provider.py` `_generate_vehicle_identity` (lines 576–584) | the testbed derives a vehicle's on-chain identity address from the VIN as the first 20 bytes of an **unsalted** SHA-256 of the VIN. Anyone holding a candidate VIN computes the address and tests it against the chain, and VINs are structured enough to enumerate per make, plant and year; so the salted  | M (blocks SP-3 as written; narrows chapter 6 §6 "On-chain VIN privacy") | open: Phase 2 F1 and WM-2 D1. Until fixed, the VIN-privacy claim is stated for the contract design only, not for the testbed realisation; SP-3's count of standards that store a plaintext VIN (4) is to be re-counted from the realisations (the F1 capture counts 8 of 10 harness realisations, unverified | history |
| D65 | `cv2x-testbed/sumo/infrastructure_layer.py` verifier v3 | the size and depth walk (D37 fix) runs over the sender's credential on every message, though the warm path does not use the credential; an avoidable cost on the SPaT warm path. Its share of the I1 ratio's move (1.096 → 1.226, #44) is not isolated: SPaT warm moved only 0.182 → 0.184 ms while the BSM  | L | open: a later verifier change walks the credential on the cold path only; it is a code change after a run of record, so any re-run is a disclosed second run under a dated amendment, not a re-roll of I1 | history |

## G.3 E. Cross-reference with the review-2 findings merged on 2026-10-06

The parallel review-2 lineage (`docs/REVIEW_02_CODEBASE.md`, 64 findings K/H/S/T/Q; fixes in
`docs/review02/`) reached several of the same defects by code review. Mapping, after the merge:

| Review-2 finding | This log | Relation |
|---|---|---|
| K-15 `getVehicleDID` 0x prefix | D10 | identical code change, made independently |
| K-1 `setVehicleAttributes` overflow (+ `did` parameter) | D18 | same root cause; K-1 also changed the ABI — merged (M-C) |
| K-3 revocation terminal, `changeOwner` closed for born vehicles | D21, D16 | same semantics; K-3's `changeOwner` closure completes D16 |
| K-13 BIRTH_CERT onto a registered holder | D7 / D8 | strict subset of D7/D8 (K-13 rated the operator bypass Low; D7 closed it as High) |
| K-6 claim ops and `changed[]` | D22 | same defect, mutually exclusive fixes; merged per M-A |
| K-8 generation-keyed LSP8 data store | D12 | fixes D12's second half |
| K-15 OWNER-role scoping (V2) | D16 | closes the "registry-wide OWNER role" part |
| T-4 MOBI verify key from the record | D11 | same defect; D11b (on-chain anchoring) goes further and is kept |
| S-10 decimal CAIP-10 chain id | D27 | fixes D27 |
| K-2 sticky issuer revocation, K-11, K-4, T-1, T-2, T-9, S-1…S-9, Pass-3 replay cache | — | no counterpart here; merged as-is |
| D13 VIN normalisation, D25a/b issuer registry + VIN binding, D9, D11b | — | no counterpart there; kept |

