---
id: CB-06-1-asymmetry-tables
kind: continued
extends: Ch. 6 §6.3
sources: [sandbox/grand/report/asymmetry.md, sandbox/grand/report/L1-asymmetry.md, docs/FEATURE_ASYMMETRY_MATRIX.md, sandbox/grand/report/demos.md]
status: drafted
generated_by: tools/thesis_code_side/make_asymmetry_block.py (tables verbatim from the generated reports; the paragraphs under 'Reading by family' are typed in the script)
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Feature asymmetry: the tables (continued from Ch. 6 §6.3)

Three tables say what the nine standards, the two baselines and the application profile declare, what the L1
mechanism tests observed with its gas, and what the compiled ABIs count. They are reproduced from the generated
reports without change (headings demoted one level). Gas here is the L1 fixture's (a fresh deploy and create per
record) and is not the point benchmark's; compare within the table only. The exercised surface is the demos report's
total line: *Totals: 92 demos · 1758 steps · 60 flagged · failures: 0*

## 1. Declared: the union table from the per-option manifests

From `sandbox/grand/report/asymmetry.md`.

M = measured in the comparison or an experiment · I = implemented but not used by the comparison · — = not applicable (reason in the manifest)

| Capability family | Baseline: centralized registry | Baseline: IEEE 1609.2-style PKI | CVIN-Combined | ERC-1056 / uPort-style | ERC-1056 / vehicle profile | ERC-1155 | ERC-4337 | ERC-721 | ERC-725 | ERC-725xy | ERC-735 | LSP8 | MOBI VID I + II |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Identity creation (explicit) | M | — | — | I | M | M | I | M | I | I | I | M | M |
| Ownership / controller change | M | — | M | I | I | I | M | I | I | I | I | I | M |
| Key / delegate management | — | — | M | M | I | — | M | — | M | — | — | — | M |
| Attributes / data store | — | — | I | I | I | I | I | I | — | M | — | I | I |
| Claims / credentials | I | I | M | — | — | M | — | — | — | — | M | I | M |
| Revocation / status | I | I | M | I | M | M | — | I | I | I | I | M | M |
| Delegated / signed (off-chain-authorised) execution | — | — | — | I | — | — | I | — | I | I | — | — | — |
| Lifecycle events / history | M | I | I | I | M | I | I | I | — | I | I | I | M |
| Authorisation / roles | I | — | I | I | — | M | — | I | — | — | I | — | I |
| Token economics (approvals, royalties, payments) | — | — | — | — | — | I | — | M | — | — | — | I | — |
| VIN linkage | I | — | I | I | — | I | — | I | — | I | I | I | I |
| DID / resolution helpers | — | — | I | I | M | — | — | I | — | — | — | — | M |
| Off-chain creation (identity exists before any transaction) | I | I | I | I | — | — | — | — | — | — | — | — | — |
| Message signing / verification (off-chain hot path) | — | M | — | — | I | — | — | — | — | — | — | — | I |

Options: 13 · families: 14 · cells: 182 · empty: 0 · unreviewed: 172/182

Per option — M / I / — counts:

- Baseline: centralized registry (in-process): M 3 · I 5 · — 6  (surface: {'functions': 0, 'events': 0, 'provider_methods': 15})
- Baseline: IEEE 1609.2-style PKI (in-process): M 1 · I 4 · — 9  (surface: {'functions': 0, 'events': 0, 'provider_methods': 13})
- CVIN-Combined (ERC-1056 + ERC-735 hybrid): M 4 · I 6 · — 4  (surface: {'functions': 20, 'events': 6, 'provider_methods': 0})
- ERC-1056 / uPort-style: M 1 · I 10 · — 3  (surface: {'functions': 50, 'events': 6, 'provider_methods': 0})
- ERC-1056 / vehicle profile: M 4 · I 4 · — 6  (surface: {'functions': 17, 'events': 4, 'provider_methods': 15})
- ERC-1155: M 4 · I 5 · — 5  (surface: {'functions': 34, 'events': 12, 'provider_methods': 0})
- ERC-4337: M 2 · I 4 · — 8  (surface: {'functions': 13, 'events': 7, 'provider_methods': 0})
- ERC-721: M 2 · I 7 · — 5  (surface: {'functions': 52, 'events': 15, 'provider_methods': 0})
- ERC-725: M 1 · I 4 · — 9  (surface: {'functions': 9, 'events': 4, 'provider_methods': 0})
- ERC-725xy: M 1 · I 6 · — 7  (surface: {'functions': 25, 'events': 5, 'provider_methods': 0})
- ERC-735: M 1 · I 6 · — 7  (surface: {'functions': 19, 'events': 8, 'provider_methods': 0})
- LSP8: M 2 · I 6 · — 6  (surface: {'functions': 21, 'events': 6, 'provider_methods': 0})
- MOBI VID I + II (application profile): M 7 · I 4 · — 3  (surface: {'functions': 57, 'events': 13, 'provider_methods': 11})

## 2. Observed: the L1 mechanism table, with the N/A reasons

From `sandbox/grand/report/L1-asymmetry.md` (generated 2026-12-03T12:30:13.210Z).

Generated 2026-12-03T12:30:13.210Z by `cd 1_blockchain-identity && npx hardhat test test/L1-identity-mechanisms/*.test.js` (11 options × 9 mechanisms, 99 records; each record is a fresh deploy + create).

✓ gas = the adapter ran the mechanism (exact gasUsed of the measured transaction; 0 = no transaction, e.g. implicit creation or a view) · — = NotApplicable (reason below) · ✗ = adapter error or failed assertion · · = not run

| Mechanism | cvin-combined | erc-1056-uport | erc-1056-vehicle | erc-1155 | erc-4337 | erc-721 | erc-725 | erc-725xy | erc-735 | lsp8 | mobi-vid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| create | ✓ 0 | ✓ 77836 | ✓ 54655 | ✓ 107729 | ✓ 759088 | ✓ 545197 | ✓ 519384 | ✓ 1730753 | ✓ 1757893 | ✓ 152644 | ✓ 276895 |
| controller-change | ✓ 68835 | ✓ 68842 | ✓ 53882 | ✓ 89793 | ✓ 28527 | ✓ 179562 | ✓ 28378 | ✓ 28822 | ✓ 28800 | ✓ 80568 | ✓ 180171 |
| key-or-delegate | ✓ 72284 | ✓ 72219 | ✓ 35044 | — | ✓ 47569 | — | ✓ 137096 | — | — | — | ✓ 57655 |
| attribute | ✓ 51622 | ✓ 52016 | ✓ 37180 | ✓ 96478 | ✓ 94471 | ✓ 120137 | — | ✓ 95166 | — | ✓ 100346 | ✓ 37529 |
| claim | ✓ 316465 | — | — | ✓ 80131 | — | — | — | — | ✓ 322950 | ✓ 148879 | ✓ 287354 |
| revoke | ✓ 70883 | ✓ 32868 | ✓ 75370 | ✓ 72614 | — | ✓ 27677 | ✓ 41399 | ✓ 33870 | ✓ 78143 | ✓ 42116 | ✓ 75404 |
| transfer | — | — | — | ✓ 89793 | ✓ 28527 | ✓ 179562 | — | — | — | ✓ 80568 | ✓ 180171 |
| signed-op | — | ✓ 96065 | — | — | ✓ 69393 | — | ✓ 28358 | ✓ 76352 | — | — | — |
| resolve | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 | ✓ 0 |

Per mechanism: create ok 11 / na 0 / fail 0 · controller-change ok 11 / na 0 / fail 0 · key-or-delegate ok 6 / na 5 / fail 0 · attribute ok 9 / na 2 / fail 0 · claim ok 5 / na 6 / fail 0 · revoke ok 10 / na 1 / fail 0 · transfer ok 5 / na 6 / fail 0 · signed-op ok 4 / na 7 / fail 0 · resolve ok 11 / na 0 / fail 0

### N/A reasons

#### key-or-delegate

- **erc-1155**: no key/delegate model on ERC-1155: setApprovalForAll() is an operator approval for token moves, not a verification key (manifest: Key / delegate management not-applicable)
- **erc-721**: no key/delegate model on ERC-721: approve()/setApprovalForAll() delegate transfer rights only, not a verification key (manifest: Key / delegate management not-applicable)
- **erc-725xy**: ERC-725 X/Y has a single owner and no key/delegate model; OPERATION_DELEGATECALL is an executor opcode, not identity delegation
- **erc-735**: no key/delegate model in ERC-735 (keys are deferred to ERC-734; a single owner plays the MANAGEMENT key)
- **lsp8**: no key/delegate model: operator authorization (authorizeOperator/revokeOperator) is not implemented in this representative LSP8, and operators would delegate token moves, not verification keys (manifest: Key / delegate management not-applicable)

#### attribute

- **erc-725**: no attribute/data store in the ERC-725 basic proxy (ERC-725Y setData is the erc-725xy option)
- **erc-735**: no attribute store in ERC-735; the closest analogue is a claim (addClaim)

#### claim

- **erc-1056-uport**: ERC-1056 stores no claims on-chain; the Claims family is only the SVC_CREDENTIAL_SERVICE endpoint attribute (use setAttribute); credentials live off-chain
- **erc-1056-vehicle**: no on-chain claim function; credentials are off-chain W3C VCs handled by erc1056_provider.py (update/get/revoke_credential)
- **erc-4337**: no on-chain claim/credential model in ERC-4337: the account validates UserOperations and stores attributes, it does not hold claims (manifest: Claims / credentials not-applicable)
- **erc-721**: no claim/credential model on ERC-721: inspector/service-center roles write unsigned records, there is no signed claim (manifest: Claims / credentials not-applicable)
- **erc-725**: no claim storage; claims live in the companion ERC-735 claim holder (erc-735 option)
- **erc-725xy**: no claim model in ERC-725 X/Y; claims live in the ERC-735 claim holder

#### revoke

- **erc-4337**: no identity-level revocation in ERC-4337: the account contract persists; only the recovery guardian can be cleared via setGuardian(0) (manifest: Revocation / status not-applicable) _(prep: addKeyOrDelegate; sub-identity revoke(addKeyOrDelegate handle) ok gas=25429 setGuardian(0): guardian (recovery delegate) revoked)_

#### transfer

- **cvin-combined**: no token in the hybrid; control moves with changeOwner (changeController)
- **erc-1056-uport**: ERC-1056 has no token to transfer; the DID is the address and control moves with changeOwner (changeController)
- **erc-1056-vehicle**: ERC-1056 has no token to transfer; control moves with changeOwner (changeController)
- **erc-725**: identity is a contract account, not a token; ownership moves with transferOwnership (changeController); approve() is an unimplemented stub
- **erc-725xy**: identity is a contract account, not a token; ownership moves with transferOwnership (changeController)
- **erc-735**: identity is a contract, not a token; ownership moves with transferOwnership (changeController)

#### signed-op

- **cvin-combined**: no *Signed meta-transaction entry points in CVINCombinedIdentity; issuer signatures are verified in addClaim (authorisation of a claim, not delegated execution)
- **erc-1056-vehicle**: ERC1056Registry declares a nonce mapping but exposes no *Signed meta-transaction entry point (no changeOwnerSigned / addDelegateSigned / setAttributeSigned)
- **erc-1155**: no off-chain-authorised execution on ERC-1155: no permit, meta-transaction or signed entry point (manifest: Delegated / signed execution not-applicable)
- **erc-721**: no off-chain-authorised execution on ERC-721: no permit, meta-transaction or signed entry point (manifest: Delegated / signed execution not-applicable)
- **erc-735**: no meta-transaction or execute surface in ERC-735; all mutations are owner msg.sender-gated
- **lsp8**: no off-chain-authorised execution on LSP8: no permit, meta-transaction or signed entry point (manifest: Delegated / signed execution not-applicable)
- **mobi-vid**: no signed (meta-transaction) execution: the ERC1056Registry base declares nonce but implements no changeOwnerSigned/addDelegateSigned/setAttributeSigned; attestEvent verifies an EIP-191 signature but is a role-gated direct call by the attester (manifest lists this family as implemented via `nonce` only)

### Manifest stance vs observed outcome

Family per mechanism: create → "Identity creation (explicit)" / "Off-chain creation (identity exists before any transaction)"; controller-change → "Ownership / controller change"; key-or-delegate → "Key / delegate management"; attribute → "Attributes / data store"; claim → "Claims / credentials"; revoke → "Revocation / status"; transfer → "Token economics (approvals, royalties, payments)" / "Ownership / controller change"; signed-op → "Delegated / signed (off-chain-authorised) execution". `resolve` is adapter-synthesised for every option and is not compared.

Agreements: 88 of 88. Disagreements (0; manifests were not edited):

- none

## 3. Counted: the compiled-ABI surface and family matches

From `docs/FEATURE_ASYMMETRY_MATRIX.md` §1–§2 (the name heuristics are listed in that file's §2 and the matching names in its §3).

### 1. Surface size per option

| Option | Contract | Functions | Writes | Reads | Events |
|---|---|---:|---:|---:|---:|
| ERC-1056 | `EthereumDIDRegistry` | 16 | 10 | 6 | 3 |
| ERC-1056 | `CVINVehicleDIDRegistry` | 34 | 8 | 26 | 3 |
| ERC-721 | `CVINVehicleNFT` | 45 | 14 | 31 | 12 |
| ERC-721 | `CVIN_NFT_DID_ERC721` | 21 | 10 | 11 | 8 |
| ERC-721 | `CVIN_NFT_DID_ERC721_Monolithic` | 18 | 8 | 10 | 4 |
| ERC-725 | `CVIN_SCBasedAccOrID_DID_ERC725Basic` | 9 | 6 | 3 | 4 |
| ERC-725xy | `CVINVehicleERC725XY` | 21 | 7 | 14 | 4 |
| ERC-725xy | `CVINExecuteTarget` | 4 | 1 | 3 | 1 |
| ERC-735 | `CVINVehicleClaimHolder` | 19 | 6 | 13 | 8 |
| ERC-1155 | `CVINVehicleCredential1155` | 34 | 10 | 24 | 12 |
| ERC-4337 | `CVINVehicleAccount` | 10 | 6 | 4 | 6 |
| ERC-4337 | `CVINMinimalEntryPoint` | 3 | 1 | 2 | 1 |
| LSP8 | `CVINVehicleLSP8` | 21 | 6 | 15 | 6 |
| CVIN-Combined | `CVINCombinedIdentity` | 20 | 8 | 12 | 6 |
| MOBI-VID (I+II) | `ERC1056Registry` | 17 | 8 | 9 | 4 |
| MOBI-VID (I+II) | `MOBIVIDRegistry` | 40 | 14 | 26 | 9 |
| MOBI-VID (I+II) | `MOBIVIDRegistryV2` | 60 | 18 | 42 | 13 |

### 2. Capability families × option (count of matching functions/events; the names are listed in §3)

| Capability family | ERC-1056 | ERC-721 | ERC-725 | ERC-725xy | ERC-735 | ERC-1155 | ERC-4337 | LSP8 | CVIN-Combined | MOBI-VID (I+II) |
|---|---|---|---|---|---|---|---|---|---|---|
| Identity creation (explicit) | **2** | **3** | — | **4** | **1** | **4** | **1** | **2** | — | **5** |
| Ownership / controller change | **12** | **10** | **4** | **4** | **3** | **2** | **5** | **4** | **3** | **9** |
| Key / delegate management | **12** | — | **4** | — | — | — | **5** | — | **5** | **5** |
| Attributes / data store | **9** | **11** | — | **8** | — | **4** | **4** | **4** | **3** | **5** |
| Claims / credentials | **1** | — | — | — | **18** | **12** | — | **1** | **13** | **12** |
| Revocation / status | **5** | **3** | — | — | **4** | **4** | — | **2** | **4** | **11** |
| Delegated / signed (off-chain-authorised) execution | **5** | — | **2** | **3** | — | — | **6** | — | — | — |
| Lifecycle events / history | **4** | **9** | — | **1** | **1** | **1** | **2** | **2** | **5** | **25** |
| Authorisation / roles | **3** | **15** | — | — | **6** | **12** | — | — | **1** | **14** |
| Token economics (approvals, royalties, payments) | — | **10** | **1** | — | — | **5** | — | **2** | — | — |
| VIN linkage | **5** | **4** | — | **2** | **3** | **4** | — | **2** | **1** | **2** |
| DID / resolution helpers | **19** | **1** | — | — | — | — | — | — | **5** | **7** |

Heuristics (name regex, case-insensitive) — auditable:

- Identity creation (explicit): `(create|register|mint|registervehicle|birth)`
- Ownership / controller change: `(changeowner|transferownership|transfervehicle|transferfrom|safetransfer|owner)`
- Key / delegate management: `(delegate(?!call)|addkey|removekey|getkey|guardian|recover|rotat)`
- Attributes / data store: `(attribute|setdata|getdata|uri|metadata|servicerecord|entry|value)`
- Claims / credentials: `(claim|credential|attest|issue|inspection|certif)`
- Revocation / status: `(revoke|revoc|isrevoked|active|decommission|burn)`
- Delegated / signed (off-chain-authorised) execution: `(signed|signature|permit|userop|handleop|validateuserop|execute)`
- Lifecycle events / history: `(event|history|lifecycle|odometer|record|lookup|changed|lastchanged|previouschange)`
- Authorisation / roles: `(authori|role|grant|issuer|manufacturer|onlyowner)`
- Token economics (approvals, royalties, payments): `(approve|approval|royalty|paytoll|price|fee|balanceof|totalsupply)`
- VIN linkage: `(vin)`
- DID / resolution helpers: `(did|resolve|identityowner|identityinfo)`

## 4. Reading by family *(typed)*

**Identity creation.** Explicit creation is measured on the token and registry options and is implicit (free, so not a transaction) on ERC-1056 and the hybrid; that difference, not cryptography, is the 33.7× creation spread of #25 (Table 5.1). The L1 table's `create` row prices it: 0 for the hybrid, 54,655–77,836 for the ERC-1056 registries, a deployment of 519,384–1,757,893 for the per-identity contracts.

**Ownership and controller change.** Every option has it; it is the one family with eleven of eleven observed. The token options price it as a transfer (179,562 / 80,568), the account options as an owner swap (about 28,400), the registries as a `changeOwner` event (53,882–68,842). Identity theft in §5.6 is this family read as an attack surface.

**Keys and delegates.** Five options declare it, six were observed (ERC-4337's guardian counts as a delegate). The token standards' `approve` is an operator approval for token moves, not a verification key, and the manifests say so; the N/A reasons are listed verbatim below because the thesis's claim that this family is where the stacks differ most rests on them.

**Attributes and data store.** Declared on ten options, measured only on ERC-725xy in the comparison, observed on nine in L1. The spread (37,180 on the vehicle registry to 120,137 on ERC-721) is the cost of storage against the cost of an event, which is §6.3's main asymmetry.

**Claims and credentials.** Measured on the four options that hold claims on chain (hybrid, ERC-1155, ERC-735, MOBI). The six N/A reasons all say the same thing in different words: credentials live off chain as W3C VCs. That is where Layer 2 of the stack begins, and why the claim family cannot be compared across all nine standards on gas alone.

**Revocation and status.** Ten of eleven observed; ERC-4337 has no identity-level revocation and its row explains what was done instead (the guardian cleared, 25,429 gas). Prices range from 27,677 (ERC-721 deactivate) to 78,143 (ERC-735), and the revocation that matters for the vehicle, a revoked key no longer resolving, is a resolver property tested in §5.4, not a contract one.

**Delegated and signed execution.** Four observed: the uPort registry's signed meta-transactions, ERC-4337's UserOperation, the two 725 executors (one of them a stub, D23). The seven N/A reasons are the clearest statement in the repository of which standards have no off-chain-authorised path at all; §6.3 reads them as the difference between an identity that can be operated by a relayer and one that cannot.

**Lifecycle events and history.** Declared by twelve of thirteen options and measured on three (the centralized baseline, the vehicle registry, MOBI). MOBI's 25 matching names in the ABI count are the typed event model; ERC-1056's four are the `changed` pointer and the three events a resolver walks.

**Authorisation and roles, token economics, VIN linkage, resolution helpers.** The remaining families are where the manifests disagree most with the thesis's purpose: ERC-721 declares fifteen role-related and ten token-economics names that a vehicle identity does not use, and that unused surface is what the exercised-surface count (92 demos, 1,758 steps) was built to make visible. VIN linkage is declared on nine of the thirteen options; the four without it (the PKI baseline, the vehicle-profile registry, ERC-725 basic and ERC-4337) identify a vehicle by its key or address alone.

