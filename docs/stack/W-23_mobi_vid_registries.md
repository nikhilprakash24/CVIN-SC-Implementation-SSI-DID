# W-23 — MOBI VID registries (on chain)

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** MOBI Vehicle Identity I (birth certificate) and II (lifecycle) as an application profile on ERC-1056; checked against the public MOBI VID I v2.0 and VID II use-case texts (SC-14, SC-14a) · **Code:** `1_blockchain-identity/contracts/MOBI/ERC1056Registry.sol`, `MOBIVIDRegistry.sol`, `MOBIVIDRegistryV2.sol`; byte-identical copies under `cv2x-testbed/contracts/` (guarded by `tools/prepush_check.sh` and CI); adapter `sandbox/options/mobi-vid/adapter.js` · **Register rows:** #25, #28, #30, #33, #34, #35 · **Drawings:** BP-204 (VID I data flow), BP-205 (VID II attestation, found and fixed) · **Atlas:** IMP-L6.3-04, IMP-L1.2-11, IMP-L6.2-05 · **Defects:** D10, D11b, D16, D21, D54 (fixed); D64 (open, provider side)
**Runner stages:** `hardhat-tree`, `gas-benchmark`, `mobi-vid-suite` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

A vehicle's identity does not start when its first owner buys it. It starts at the factory, where the manufacturer
knows the VIN, the build and the first keys. MOBI's Vehicle Identity standards say what a vehicle's birth record
and its lifecycle record should contain so that every later party (dealer, insurer, inspector, police, the next
owner) can add to one history and read it. This component is that history on a ledger: a manufacturer registers a
birth, roles record lifecycle events, parties with the owner's consent co-sign them, and ownership moves with an
odometer reading, all on top of the same ERC-1056 identity model as W-14.

Precisely: three contracts in one inheritance chain, `MOBIVIDRegistryV2 is MOBIVIDRegistry is ERC1056Registry`
(`docs/smart-contracts/02-mobi-vid.md` §0). `ERC1056Registry` is a trimmed vehicle-profile ERC-1056: the three
canonical events and `owners`, `changed`, `nonce` (`ERC1056Registry.sol:59–61`), no `…Signed` variants, plus a
terminal `revokeIdentity` with a `DIDRevoked` event that keeps `previousChange` (`:392`, `:107`) and a `notRevoked`
modifier on every mutator (`:152`). `MOBIVIDRegistry` (VID I) adds the manufacturer set, `registerVehicleBirth`
(`:305`: salted VIN hash, encrypted VIN, birth-certificate hash, first owner), `vinHashToIdentity` lookup, the
odometer-stamped `transferVehicleOwnership` (`:570`) with an `OwnershipTransfer` history, `anchorVehicleKey`
(`:503`, D11b) and stored delegations with `validDelegate` (`:423–459`, WM-2 C2). `MOBIVIDRegistryV2` (VID II)
adds eleven `EventType`s, nine `IssuerRole`s, a fixed 11×8 permission matrix (`:619–662`),
`recordLifecycleEvent` (`:311`) and `attestEvent` (`:411`), the one function among the compared substrates that
verifies a signature on chain. The vehicle identity is an address rendered as `did:ethr:0x<chainId>:0x<addr>`
by `getVehicleDID` (`MOBIVIDRegistry.sol:725`, D10 fixed).

## 2. Why it is secure

**The guarantee.** A birth is written once by an authorised manufacturer to an identity with no prior history; every
later write is by the ERC-1056 owner or by a role the registry authority granted; a lifecycle event can be endorsed
only by a party the owner consented to, with a signature the chain itself checks and binds to this registry, this
chain, this vehicle and this event; and revocation, once done, freezes every mutator for ever.

**What it rests on.**

- *Birth integrity (G1, G4 against A2).* `registerVehicleBirth` requires `onlyAuthorizedManufacturer`, an unused
  VIN hash, and an identity with `changed == 0` (`MOBIVIDRegistry.sol:328`, review-2 K-4), so a manufacturer cannot
  re-birth or take over an identity that already has DID history. The birth struct has no update path.
- *Controller changes through the history only (G4).* The public `changeOwner` reverts for a born vehicle
  ("use transferVehicleOwnership", `:546`, K-3), so the VID II ownership history cannot be bypassed.
- *Role-gated events (G4).* `recordLifecycleEvent` checks the fixed matrix (`onlyAuthorizedIssuer`,
  `MOBIVIDRegistryV2.sol:220`), and an OWNER-role caller must be the vehicle's current owner (`:333`, K-15).
- *Attestation with consent and a verified signature (G2, G3 against A1, A2).* `attestEvent` (`:411–449`) requires
  the event to exist, the caller to hold a role, the caller to be the owner or a stored `veriKey` delegate
  (`validDelegate(vehicleIdentity, "veriKey", msg.sender)`, `:431`), one attestation per (event, attester)
  (`hasAttested`, `:434`), and then recovers an EIP-191 signature over
  `keccak256(abi.encodePacked(address(this), block.chainid, vehicleIdentity, eventId))` with OpenZeppelin
  `ECDSA.recover` (low-s and zero-address rejected, W-26) and requires the signer to equal `msg.sender`. The
  five applicable security cells for this contract revert with the documented reason (5/5,
  `4_comparison-framework/security-analysis/results/attack_results.csv`; #28), and eight mutants of the consent
  and delegation rule are each caught by `attestEventRegression.test.js` (`mutate_d54.sh`).
- *Terminal revocation (G4).* `revokeIdentity` is single-shot, carries `previousChange` so the resolver's walk
  survives it, and `notRevoked` blocks every later write including `transferVehicleOwnership` (D16, D21 fixed).
- *Ledger properties (T1).* As W-14 and W-27: ordering, finality and faithful execution are the chain's.

**The found-and-fixed story, in three generations (register #28; BP-205).** The first build of `attestEvent` stored
the attester's 65-byte signature and verified nothing: any role holder could attest any event with any bytes, a
G2/G3 violation the thesis found in its own code and reports as evidence (`docs/THREAT_MODEL.md` §5). The second
generation recovered the signature on chain and required the signer to equal the caller; that closed forgery and
replay across contracts and chains but left D54: a role holder could attest a vehicle it had no relation to, and
twice. The third, WM-2 C2 (2026-10-17), requires owner-or-`veriKey`-delegate consent and one attestation per
attester, which made the MOBI registry store delegations as the canonical ERC-1056 does. The fixed path costs
198,694 execution gas ± 0, `receipt.gasUsed` 222,058–222,082 depending on calldata zero bytes (#28, M1); the July
build's 121,110 → 192,718 and the merged-tree 192,040 are that row's history.

**Where the guarantee stops.**

| Boundary | What it means | Where it is recorded |
|---|---|---|
| The VIN hash is whatever the caller supplies | the contract cannot tell a salted SHA-256 from an unsalted keccak; uniqueness holds only per convention; the benchmark and adapter use unsalted `keccak256(vin)` | `02-mobi-vid.md` §1.2 table; demo `creation.js` |
| `encryptedVIN` is public ciphertext | confidentiality is the off-chain AEAD's (W-11); and in the testbed's realisation the identity address is derived from an unsalted hash of the VIN, which undoes the hiding | D64 (open) |
| Writes with the owner as actor, without the owner's signature | `registerVehicleBirth` and the manufacturer's `anchorVehicleKey` pass `firstOwner`/owner as the ERC-1056 actor, so the attribute event looks owner-authored | `MOBIVIDRegistry.sol:351–375` |
| Roles are registry-wide | an organisational role can record events against any vehicle; only OWNER is scoped at use time | `MOBIVIDRegistryV2.sol:331–333` |
| Events are append-only and unverified in content | de-authorising an issuer does not void its past events; odometer monotonicity is checked off chain only; `DECOMMISSION` and `THEFT_REPORT` do not revoke | `02-mobi-vid.md` §3.3 notes |
| No meta-transactions | `nonce` is declared and dead; a vehicle without ether cannot act through a relayer | L1 `signed-op` n.a.; D16 rest |
| Revocation is owner-only | no authority can decommission a stolen vehicle's identity | `ERC1056Registry.sol:392` |
| Single-EOA registry authority | one key grants every manufacturer and role; its transfer emits no event | D16 rest |
| Recovery | none (inherited from ERC-1056) | matrix Recovery VULNERABLE* |

## 3. Why it is needed

1. **A birth before an owner (RQ3, H4).** VID I's point is that the manufacturer, not the first buyer, anchors the
   identity. W-14's profile gates creation by a manufacturer but holds the VIN in clear and has no birth record;
   this registry holds a hash, a ciphertext and a certificate hash, and binds the first owner at birth.
2. **A lifecycle that many parties write and one history records (RQ2, RQ3).** Service, inspection, insurance,
   police and government each write their own event types under their own roles; co-signing is verified on chain.
   Without it, the lifecycle lives in the off-chain VC layer alone (W-11), and a verifier must trust every issuer's
   off-chain record.
3. **A measured application profile across substrates (H4).** The same three operations (birth, lifecycle event,
   third-party attestation) are realised on every backend; this registry is the purpose-built reference at
   fidelity 5/5 (`4_comparison-framework/results/mobi_vid_backends.csv`, row MOBI-VID-V2).

## 4. Why this choice

MOBI VID was chosen because it is the automotive industry's own vehicle-identity profile and the thesis's third
research question asks whether an SSI stack can meet "automotive industry requirements (MOBI VID)"
(`README.md` §Research Questions). The profile is built on ERC-1056 rather than on a token because the birth must
not be a transferable asset and the common path must stay cheap (W-14 §4). The conformance claim is deliberately
narrow: MOBI VID I v2.0 TS/2024 is public and was checked clause by clause (2 of 8 MUSTs met, 7 of 15 mandatory
birth fields, `docs/MOBI_VID_CHECKLIST.md`); v1.0 and the VID II reference implementation are member-only, so the
claim is "a MOBI-VID-inspired profile, checked against the public texts" (SC-14, SC-14a). The alternative, a
separate lifecycle contract per substrate, is what the backend sweep measures (W-29, #34 of the sweep's row).

## 5. The standard build and its consequences

MOBI VID I and II are consortium documents, not EIPs; they define fields, roles and events, not a Solidity ABI.
A "standard build" is therefore a profile that implements the published concepts on a ledger: an immutable birth
record with a privacy-preserving VIN, a lifecycle of typed events by role, and ownership history.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **The manufacturer is the root of the vehicle's identity.** The birth is written by an authorised OEM; the owner's rights follow from it. | good for provenance; bad if the OEM set is a single authority's | `registerVehicleBirth`; `registryAuthority` single EOA |
| S2 | **The VIN is hashed on chain and encrypted beside it.** Lookup by hash works for parties who know the VIN; nobody else learns it from the chain. | good (G7), conditional on the salt and on how the identity address is derived | `vinHash`, `encryptedVIN`; D64 |
| S3 | **Birth costs state, not an event.** A struct, two mappings and the owner write make birth the second-costliest create of the table. | bad for cost | #25 create 299,165 vs 52,594 (ERC-1056); L1 `create` 276,895 (`sandbox/grand/report/L1-asymmetry.md`) |
| S4 | **Lifecycle events are stored, so history is queryable without logs.** `getCompleteHistory`, `getEventsByType`, `getOdometerHistory` answer from state. | good for readers; bad for cost: a lifecycle event costs 307,254 gas (#25 update) | `MOBIVIDRegistryV2.sol:540–595`; the ERC-1056 event-only alternative costs 34,928 in the sweep |
| S5 | **Roles are a fixed matrix.** Who may write which event type is decided at deploy and cannot be changed. | good for predictability; bad for governance (no setter) | `_initializeAllowedIssuers`, `:619–662` |
| S6 | **Multi-party attestation is a first-class record.** A co-signature is stored with its role and time. | good; the cost of doing it on chain is the attestEvent figure (#28) | `eventAttestations` |
| S7 | **Ownership transfer carries an odometer and an authority string.** The history is the vehicle's provenance chain. | good; the odometer is not checked for monotonicity on chain | `transferVehicleOwnership`, `:570` |
| S8 | **The lifecycle is portable.** The same three operations map onto any identity substrate with a fidelity gradient. | good (H4) | `mobi_vid_backends.csv`: fidelity 5/5 on ERC-735, CVIN-Combined and MOBI-VID-V2; 3/5 on ERC-1056 and ERC-1155 |
| S9 | **Writes are ten to thousands of times slower than a database, reads equal once cached.** | depends: the pre-registered parity test passed on writes and failed on cached reads | #33 (writes ≥10× PASS ×3; "equal once cached" FAIL, ratio set by the baseline's serialisation) |

## 6. Our build against the standard

### 6.1 Kept, changed, added, omitted

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept (from ERC-1056) | the three events with `previousChange`, `owners`, `changed`, `identityOwner`; the internal/public mutator split | `ERC1056Registry.sol:59–375` | the same event walk as W-14 (W-09 resolves `did:mobi` through it) | — |
| omitted | every `…Signed` meta-transaction; `nonce` is dead state | `ERC1056Registry.sol:61`; L1 `signed-op` n.a. | a smaller surface | no relayed path for an unfunded vehicle |
| added | terminal `revokeIdentity`, `DIDRevoked(previousChange)`, `notRevoked` on every mutator | `:392`, `:107`, `:152` | identity-level revocation ERC-1056 lacks (W-14 §5 S10) | owner-only; irreversible |
| added | `registerVehicle` / `updateVehicleKey` (self-publication of a key) | `:426`, `:453` | the ERC-1056 vehicle-profile option (W-14's `erc-1056-vehicle` column) | `updateVehicleKey` does not revoke the old key |
| added (VID I) | manufacturer set, birth struct, VIN-hash lookup, ownership history, `getVehicleDID` | `MOBIVIDRegistry.sol:238–725` | S1, S2, S7 | S3 |
| added (D11b) | `anchorVehicleKey`: the OEM once before the first sale, the owner any time | `:503` | a verifier without the registration record resolves the key from the chain | second transaction at birth |
| added (WM-2 C2) | stored delegations and `validDelegate` restored in the MOBI chain | `:423–459` | consent for attestation (D54) | one SSTORE per delegation |
| changed (K-3) | public `changeOwner` reverts for born vehicles | `:546` | a complete ownership history | no bare controller change after birth |
| changed (K-4) | birth needs `changed == 0` | `:328` | no takeover of a used identity | a self-registered identity can never be born |
| added (VID II) | event types, roles, matrix, `recordLifecycleEvent`, `attestEvent` with EIP-191 and ECDSA | `MOBIVIDRegistryV2.sol:65–449` | S4, S5, S6; the only on-chain signature check among the nine | S4's cost; #28 |
| changed (K-15) | OWNER-role events only on the caller's own vehicle | `:333` | scope for the one self-serve role | — |
| kept as a copy | `cv2x-testbed/contracts/*.sol` byte-identical, CI-checked | `tools/prepush_check.sh:21–24` | one bytecode in both trees | the testbed's parity run compiled it with solc 0.8.20 (#33 caveat) |

### 6.2 Security goals, this build

| Goal | Met? | Evidence |
|---|---|---|
| G1 authenticity | met | harness 5/5 (#28) |
| G2 non-forgeability of claims | met since the fix: signature recovered on chain, bound to registry, chain id, vehicle, event | `MOBIVIDRegistryV2.sol:442–449`; `attestEventRegression.test.js` |
| G3 replay | met: cross-contract and cross-chain binding in the digest; one attestation per attester | `:434`, `:442`; matrix Replay DEFENDED* |
| G4 authorisation integrity | met for manufacturer, owner, role matrix, consent | K-3, K-4, K-15, D54 |
| G5 Sybil cost | met: birth is manufacturer-gated at 299,165 gas | matrix Sybil DEFENDED; #25 |
| G6 recoverability | not met | matrix Recovery VULNERABLE* |
| G7 PII confidentiality | met on chain (hash and ciphertext); **not met in the testbed realisation** (VIN-derived identity address) | matrix Privacy DEFENDED; D64 |
| G8 theft resistance | partial: no token to move; a stolen owner key transfers through the history | matrix Identity theft PARTIAL |

### 6.3 Research questions and hypotheses

| Question | What this component contributes | Rows |
|---|---|---|
| RQ1 cost (H1) | the application profile's cost: deploy 4,370,866, birth 299,165, event 307,254, delegate 57,667, transfer 200,155, revoke 75,404; the 17-event lifecycle on this registry's own backend versus the nine substrates | #25; #30, #35 (`mobi_vid_backends.csv` for the three-operation sweep) |
| RQ2 security (H5) | the one on-chain signature check; the found-and-fixed attestation gap as evidence that the harness measures something; Sybil DEFENDED by the manufacturer gate | #28; matrix |
| RQ3 compliance (H2, MOBI) | a `did:ethr` minted by `getVehicleDID` passes the external W3C DID test suite at 335/336 (D10 follow-up); MOBI VID I v2.0 checked clause by clause | #24 (D10 note); `docs/MOBI_VID_CHECKLIST.md` |
| RQ4 real time (H3) | not on the message path: the provider verifies off chain against the anchored key (W-05, W-11) | #27 (SSI layer) |
| H4 MOBI VID generalises | the reference realisation at fidelity 5/5; parity against a database measured | `mobi_vid_backends.csv`; #33 |

## 7. Detail

### 7.1 State that birth writes

`registerVehicleBirth` (`MOBIVIDRegistry.sol:305–380`): `VehicleBirth{vinHash, encryptedVIN, birthCertHash,
timestamp, manufacturer, firstOwner, blockNumber, exists}` into `vehicleBirths[id]`; `vinHashToIdentity[vinHash]
= id`; `owners[id] = firstOwner` written directly (not through `changeOwner`, so no K-3 revert); an optional
`mobi/vid/birth/attributes` attribute with `firstOwner` as actor; events `VehicleBirthRegistered`,
`DIDOwnerChanged`, optionally `DIDAttributeChanged`. The identity address is chosen by the caller: the testbed
derives it from the VIN (D64), the adapter from `keccak256("cvin-mobi-vid:" + vin)`, so nobody holds its private
key and control is only through `owners[]`.

### 7.2 The attestation digest

```
inner  = keccak256( abi.encodePacked(address(this), block.chainid, vehicleIdentity, eventId) )
digest = toEthSignedMessageHash(inner)          // "\x19Ethereum Signed Message:\n32" ‖ inner  (EIP-191)
signer = ECDSA.recover(digest, signature)       // OpenZeppelin: low-s (EIP-2) and zero address rejected
require(signer == msg.sender)
```

`MOBIVIDRegistryV2.sol:442–449`. The Python layer builds the same digest with `solidity_keccak`
(`2_w3c-ssi-layer/mobi-vid/lifecycle_events.py`, `attestation_digest`). Unlike W-14's `…Signed` digests this one
binds the chain id, so it does not share D52. It is an ad-hoc domain separation, not EIP-712.

### 7.3 Event ids and the matrix

`eventId = keccak256(vehicle, type, sender, timestamp, count)` (`:311–360`); `allowedIssuers[type][role]` is filled
once in the constructor; verified roles (MANUFACTURER, GOVERNMENT_DMV, POLICE, DEALER, INSPECTION_STATION) set
`verified = true` on the event, the others store `verified = false` (`_isVerifiedIssuer`, `:671`). The full matrix is
in `02-mobi-vid.md` §3.3.

### 7.4 Gas layout

Per #35 the 17-event lifecycle on the MOBI backend is realised natively on every operation; the L1 report gives this
option's nine mechanisms: create 276,895; controller change and transfer 180,171; delegate 57,655; attribute 37,529;
claim (`recordLifecycleEvent`) 287,354; revoke 75,404; signed op not applicable; resolve 0
(`sandbox/grand/report/L1-asymmetry.md`). The table of record (#25) differs from L1 in the operation definitions
(birth with and without attributes, SERVICE_CENTER event versus the L1 claim); the register's rule is that a
cross-standard ratio travels with its operation definition.

### 7.5 Defects in this component

| Defect | What | Status |
|---|---|---|
| D10 | `getVehicleDID` without `0x` on the address | fixed; external DID suite re-run on a minted DID, 335/336 |
| D11b | the vehicle key generated after birth and never anchored | fixed: `anchorVehicleKey` |
| D16 | repeatable revocation, `changeOwner` bypass, registry-wide OWNER, silent authority transfer, dead `nonce` | first four fixed (D21, K-3, K-15); mismatched `revokeAttribute` value, silent `transferRegistryAuthority`, dead `nonce` open as documented (L) |
| D21 | `DIDRevoked` severed the `changed` list | fixed: `previousChange` carried; revocation terminal |
| D54 | attestation without consent, repeatable | fixed (WM-2 C2); 8 mutants caught |
| D64 | identity address derived from an unsalted VIN hash in the testbed provider | open (provider side, W-05/W-11); narrows the G7 claim |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction (`stack/runs/2026-12-12T09-09-10Z_quick/`) |
|---|---|---|---|
| `hardhat-tree` | `MOBIVIDRegistry.test.js` (70 cases), the regression files (D10/D16, D11b, M3 and D54), the security cells for MOBI-VID-V2, the L1 mechanisms of `mobi-vid` | `attack_results.csv` 5/5; L1 report; #28's pinned execution gas (the M3 test pins 198,694 ± 0) | 564 passing; L1 report identical in every cell |
| `gas-benchmark` | the MOBI-VID-V2 column; the attestEvent figure inside the column's note | #25 | identical in every gas cell; the note's attestEvent `gasUsed` read 222,082 against the committed 222,070, inside #28's declared 222,058–222,082 range |
| `mobi-vid-suite` | the Python layer against a live registry on its own Hardhat node: birth, lifecycle, attestation digest parity, VIN cipher, aggregator checks (W-11) | CI `python-full-suite` | 43 passed |
| mutation probes (CI, not a runner stage) | `mutate_d54.sh`: 8 consent and delegation mutants | each must be caught | not part of the committed run; run by `.github/workflows/test-contracts.yml` |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark,mobi-vid-suite
cd 1_blockchain-identity && npm run test:mobivid                                   # the per-option suite alone
cd 1_blockchain-identity && npx hardhat test --grep "D54|vulnerable path" test/L2-identity-system/per-option/MOBIVID/attestEventRegression.test.js
bash 1_blockchain-identity/test/L2-identity-system/per-option/MOBIVID/mutate_d54.sh   # 8 mutants, each must be killed
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/mobi-vid/demos/claims.js   # all 11 types, 8 roles, every attestEvent refusal
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` (`CVIN_SEED`) | fixture keys in the Hardhat tree | nothing in the L1 cells (seeded) | all cells; the 5/5 verdict |
| the host | — | the Python suite's wall time | every gas cell; the `attestEvent` execution gas (198,694 ± 0); `gasUsed` within 222,058–222,082 by calldata zero bytes (#28) |
| `MOBI_VID_CONTRACT=MOBIVIDRegistryV2` with `cv2x-testbed/scripts/deploy_mobi_vid.js` | deploys the testbed copy on a node | the deploy gas (the testbed compiles with solc 0.8.20, #33) | the ABI |

## 10. Open items

- D64: the testbed's VIN-derived identity address (author decision on the derivation); until then G7 holds for the
  contract, not for the realisation.
- D16 rest (documented): mismatched `revokeAttribute` value accepted, `transferRegistryAuthority` emits no event,
  `nonce` dead.
- Conformance stays "inspired by, checked against the public texts" (SC-14a); the VID II reference implementation is
  not assessable.
- Not on the message path: the lifecycle backend and the V2V provider (W-04, W-05) use this registry; the CAV suite
  (W-03) does not read it at message time.
