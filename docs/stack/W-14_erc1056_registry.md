# W-14 — ERC-1056 registry and the vehicle profile

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** ERC-1056 Ethereum Lightweight Identity (EIP issue #1056, 2018); the DIF `ethr-did-registry` reference implementation; the `did:ethr` DID method · **Code:** `1_blockchain-identity/contracts/ERC1056/EthereumDIDRegistry.sol` (492 lines), `1_blockchain-identity/contracts/ERC1056/CVINVehicleDIDRegistry.sol` (534 lines); adapters `sandbox/options/erc-1056-uport/adapter.js`, `sandbox/options/erc-1056-vehicle/adapter.js`, `1_blockchain-identity/benchmarks/adapters/erc1056.adapter.js`, `erc1056w.adapter.js` · **Register rows:** #1, #2, #6, #25, #30, #31, #32, #35, #36, #37, #38, #47, #53 · **Drawings:** BP-103 (section through the registry), BP-106 (comparative sections), BP-201 (resolution), BP-501 (gas ladder) · **Atlas:** IMP-L2.1-02, IMP-L2.1-04, SCF-EDR rows · **Defects:** D18 (fixed), D19, D20, D26 (open, author decisions), D52 (documented)
**Runner stages:** `hardhat-tree`, `gas-benchmark`, `freshness-k`, `idtx-tests` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 51; the exemplar dossier of plan phase 1)

This is the first dossier and the one the others are measured against. It is about the part of the stack the
thesis chose first, before any measurement (`PROVENANCE.md`, `docs/ORIGINAL_PROMPT_AND_DIRECTION.md` §B): the
event-log identity registry on which the hybrid (W-15), the MOBI VID profile (W-23), the IDTx prototype (W-25), the
resolver (W-09), the testbed's main provider (W-05) and the RSU identities (W-02) all stand.

## 1. What it is

A vehicle needs an identifier that it controls, that a stranger can check, and that can change hands and keys over
fifteen years without changing. ERC-1056 gives every Ethereum address exactly that, for nothing: the address *is*
the identifier (`did:ethr:<chain>:<address>`), the key that controls the address controls the identity, and a single
shared contract records only the *changes*: a new controller, a delegate key with an expiry, an attribute such as a
service endpoint. Nothing is written for an identity that has never changed, so creating one costs no transaction.
A verifier rebuilds the identity's current document by reading those change events back from the chain.

Precisely: `EthereumDIDRegistry` is one contract for all identities. Its state is four mappings
(`EthereumDIDRegistry.sol:88–98`): `owners[identity]` (the explicit controller, zero meaning "the identity itself"),
`changed[identity]` (the block number of the identity's latest change, the head of its event chain),
`nonce[signer]` (the meta-transaction counter), and `delegates[identity][type][delegate]` (a `validTo` timestamp).
Twelve public functions change that state in six pairs: `changeOwner`, `addDelegate`, `revokeDelegate`,
`setAttribute`, `revokeAttribute`, each with a `…Signed` twin that any relayer may submit with the owner's
signature (`:153`, `:174`, `:209`, `:239`, `:283`, `:310`, `:347`, `:370`, `:408`, `:428`). Two views answer
the questions a verifier asks on chain: `identityOwner(identity)` (`:122`) and `validDelegate(identity, type,
delegate)` (`:137`). Every change emits one of three events (`:47`, `:61`, `:78`), each carrying `previousChange`,
the block of the change before it, so the events of one identity form a linked list that a resolver walks backwards
from `changed[identity]` (W-09, BP-201). Attributes exist *only* as events; no contract can read one (`:30`).

`CVINVehicleDIDRegistry` is the vehicle profile the thesis adds beside the registry (composition, not inheritance;
`CVINVehicleDIDRegistry.sol:5`). It holds the VIN-to-DID index (`vinToDID`, `didToVIN`, `:47–51`), a manufacturer
role that may create vehicle DIDs (`authorizedManufacturers`, `:55`; `createVehicleDID`, `:247`), the eleven
vehicle attribute and service names as `keccak256` constants, and a second custody mode in which the vehicle
owner hands ERC-1056 control of the DID to the wrapper and the wrapper tracks the vehicle owner itself
(`vehicleOwners`, `:66`; `transferVehicleOwnership`, `:354`; `vehicleOwnerOf`, `:500`).

## 2. Why it is secure

**The guarantee.** Only the key that controls an identity can change its controller, its delegates or its attributes,
and every such change is ordered, final and public in the measure the ledger orders, finalises and publishes value
transfers (`docs/blueprints/SECURITY_GUARANTEE_INHERITANCE.md`; W-27). A verifier that replays the event log
therefore learns the identity's true current controller and keys, as of the block it read.

**What it rests on.**

- *Authorisation (G1, G4 against A1, A2).* Every state change passes `onlyOwner(identity, actor)`
  (`EthereumDIDRegistry.sol:108`), which requires `actor == identityOwner(identity)`. In the direct functions the
  actor is `msg.sender`, authenticated by the transaction's own secp256k1 signature (W-26); in the `…Signed`
  functions the actor is recovered by `ecrecover` from a digest over `0x19 ‖ 0x00 ‖ address(this) ‖
  nonce[identityOwner(identity)] ‖ identity ‖ "<function name>" ‖ arguments` (`:181–193`), and the signer must
  equal the current owner (`:193`). The 54-cell security harness exercises an unauthorised attribute write, an
  unauthorised delegate, an unauthorised revocation, an identity hijack and a signature replay against this
  contract; all five applicable cells revert with the documented reason
  (`4_comparison-framework/security-analysis/results/attack_results.csv`, ERC-1056 row 5/5; #28).
- *Replay of a signed operation (G3 against A1).* The digest binds the registry address and the owner's nonce, and
  `nonce[signer]++` follows every accepted signature (`:194`, `:263`, `:332`, `:394`, `:450`), so a captured
  signature is good once, on this registry.
- *Key expiry without a transaction.* `validDelegate` compares `delegates[…]` with `block.timestamp` (`:137`), so
  a delegate's authority ends on chain time, with no revocation transaction and no clock of the verifier's.
- *Ledger properties (T1).* Ordering, finality, immutability of the event log and deterministic execution of the
  checks above are the chain's; the registry adds nothing to them and loses nothing of them (W-27, W-28).

**Where the guarantee stops.**

| Boundary | What it means | Where it is recorded |
|---|---|---|
| No chain id in the signed digest | a `…Signed` operation is replayable on another chain where the registry has the same address and the signer the same nonce (upstream behaviour, kept byte-faithful) | D52; threat model G3 narrowed; `EthereumDIDRegistry.sol:29` |
| One nonce per owner, not per identity | an owner of several identities shares one counter across them; correct, but the relayer must order its submissions | `:29`; `docs/smart-contracts/01-erc1056-did-registry.md` |
| No identity-level revocation and no recovery (G6) | a compromised controller key means a lost identity unless it was rotated first; the matrix grades recovery VULNERABLE | `security_matrix.csv`, ERC-1056 row; BP-403 |
| Permissionless creation (G5) | every address is an identity, so N identities cost N addresses; Sybil resistance is the application's to add, as the wrapper's manufacturer gate does | matrix: Sybil VULNERABLE, cost proxy 52,594 gas (#25) |
| Deactivation is not a lock | `changeOwner(identity, 0)` is "deactivated" to a did:ethr resolver, but `identityOwner` then returns the identity again, so the original key regains on-chain control (upstream behaviour) | D26 (open, author decision) |
| Attributes are unverified data | the chain records *that* the controller published a value, not that the value is true; credentials are verified off chain (W-10) | `:30`; option README |
| The verifier's freshness is its own | an off-chain verifier that caches keys sees a revocation only when it re-reads the chain; the bound is k − 1 messages for a re-check every k (W-08) | #32, #46, #65 |
| Verifier key binding, offline mode | the thesis's offline verifier (W-10) binds a `did:ethr` to the address *in* the DID and does not read this registry, so a rotated key is invisible to it unless the resolver hook is used | `vc_verifier.py` header (review 02, S-3) |

Trusted: the chain (T1), the key custody of the owner (T3; its failure is A3, which this contract does not
survive), and the first attestation of an authorised issuer (T2). Not defended: consensus attacks, broken
primitives, a compromised verifier (`docs/THREAT_MODEL.md` §2–3).

## 3. Why it is needed

Three requirements of the vehicle setting meet in this component.

1. **An identifier that outlives its keys (RQ2, RQ3).** A vehicle's keys rotate (service, resale, compromise) and
   its controller changes (owners, fleets, lessors). ERC-1056 separates the stable identifier (the address) from
   the key that currently controls it (`owners`, `changeOwner`), and from the keys that may act for it
   (`delegates`). Without this separation an identity is a key, and a key change is a new vehicle.
2. **A cost that fits a fleet (RQ1, H1).** The common path of a vehicle's life is: exist, publish a key, rotate it,
   hand it over. On this registry those cost 0 / 52,594 / 35,494 / 51,754 gas (#25: create as the first
   `setAttribute`, update, transfer as `changeOwner`), and a 17-event MOBI VID lifecycle costs 1,050,809 gas, 2.58×
   less than on ERC-721 and 3.00× less than on ERC-725 (#30). Every heavier substrate pays for state the common
   path does not need (BP-106).
3. **A document a stranger can rebuild (RQ3, H2).** The event log is enough to reconstruct a W3C DID document with
   the controller, the delegate keys and the services, which is what the `did:ethr` method specifies and what the
   external W3C DID test suite accepted at 335/336 (#24, W-09).

What breaks without it: the hybrid (W-15) loses its identity half; MOBI VID (W-23) loses the registry its
`getVehicleDID` mints into; the V2V and infrastructure paths (W-01, W-02) lose the on-chain anchor their cached keys
are checked against; the IDTx prototype (W-25) loses the owner and delegate dependencies it executes against.

## 4. Why this choice

The decision to build on an ERC-1056-class minimal identity was the author's, taken before the measurements
(`PROVENANCE.md` §"base-substrate decision"; `docs/ORIGINAL_PROMPT_AND_DIRECTION.md` §B, lines 76 and 129). The
reasons, as recorded there and in `COMPOSITION.md` Part I:

- the identity must exist before any transaction, so that a vehicle can be born off chain and anchored later (the
  "off-chain creation" family in `sandbox/grand/report/asymmetry.md`, native to ERC-1056 and the hybrid only);
- the on-chain record must be the *change log*, not the document, so that resolution stays a read and the common
  path stays an event write (BP-103);
- the method must be a published W3C DID method with an independent resolver and test suite (`did:ethr`), so that
  conformance is checked against the field's instrument and not the thesis's own (#24).

The alternatives were not rejected on paper; they were built and measured on the same bench. The eight other
substrates (W-16 to W-23) and the two non-ledger baselines (W-06) are the comparison. What the comparison then
showed is in §6: the choice holds on cost and on the read path, and it is the weakest on Sybil cost and recovery,
which is why the thesis's own substrate (W-15) and the profile's manufacturer gate exist.

## 5. The standard build and its consequences

The standard build is the DIF `ethr-did-registry`: one contract, no owner of its own, no roles, no token, no
storage for attributes, events as the record. This repository's `EthereumDIDRegistry` is a near-verbatim Solidity
0.8 port of it (four cosmetic deviations, §6), so the consequences below are the standard's own and are observed on
this code.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **Creation is free and implicit.** Every address is an identity; no transaction, no registration, no issuer. | good for cost and for off-chain birth; bad for Sybil cost | #25 (create 0 implicit; 52,594 for the first key); #47 (RSU creation 0); matrix Sybil VULNERABLE |
| S2 | **The identifier is stable under key rotation and controller change.** `changeOwner` moves control; the address stays. | good | `:153`; L1 `controller-change` 68,842 gas (`sandbox/grand/report/L1-asymmetry.md`) |
| S3 | **Delegates expire on chain time.** No revocation transaction is needed for a time-boxed key. | good | `:137`; demo `keys-delegates.js` (expiry under `evm_increaseTime`) |
| S4 | **Attributes are events, not storage.** An attribute write is a log entry; reading it needs an off-chain indexer or an event walk. | good for gas (35,494 per update, #25); bad for composability (no contract can read an attribute, `:30`) | W-25 works around it with a commitment store (`phase2/idtx/contracts/IdtxExecutor.sol`) |
| S5 | **Resolution cost grows with history.** The resolver walks the `changed` list event by event, so a long-lived identity costs more to read: 112 RPC calls and 87 KB at 50 changes, median 113.287 ms in process. | bad for the read path; mitigated by caching (S8) | #31; `tables/scale_latency.csv` |
| S6 | **Marginal write cost is flat in history.** An event write does not grow with the number of earlier events. | good | #26 (marginal cost O(1)); `docs/SCALING_EXPERIMENTS.md` |
| S7 | **Meta-transactions are native.** A relayer can pay for the owner; the owner signs a raw digest with the owner's nonce. | good for vehicles without ether; the digest is not EIP-712 and carries no chain id | `:165–166`; D52 |
| S8 | **Verification can be fully off chain.** With keys pre-resolved, a message verifies in 0.142 ms warm (#27); the chain is read only to refresh, every k messages. | good; the price is staleness of at most k − 1 messages | #27, #32, #37 |
| S9 | **No recovery.** There is no guardian, no social recovery, no time lock; a lost controller key is a lost identity unless a delegate or a second owner was set in time. | bad | matrix Recovery VULNERABLE*; only ERC-4337 (W-21) has native recovery |
| S10 | **No identity-level revocation.** One revokes a delegate or an attribute; the identity itself cannot be marked revoked except by the deactivation convention. | bad for a stolen vehicle's identity; the profile and the application supply revocation semantics | `:283`, `:408`; #47 (A2) |
| S11 | **Nothing vehicle-specific.** No VIN, no roles, no lifecycle; everything of the vehicle is an application profile on top. | depends: the standard stays small; the profile carries the burden and the risk | W-14 wrapper; W-23 |
| S12 | **Privacy of the bare registry.** The registry holds no personal data; what is published is what the controller chose to publish. | good; undone the moment a profile writes the VIN as an attribute or a mapping | matrix Privacy DEFENDED (bare registry); `CVINVehicleDIDRegistry.sol:51` stores the VIN in clear |
| S13 | **Pseudonyms are linkable.** Twenty delegate keys per epoch are all written to one identity, so an observer of the chain links them; the pool costs 1,113,456 gas in its first epoch. | bad for unlinkability (R5) | #38 (linkability verdict: fully linkable) |
| S14 | **Interoperability is real.** A stock `did:ethr` resolver reads this registry, provided names are the spec's right-padded ASCII strings. | good | #24 (335/336); W-09 |

The standard build is therefore cheap on the write path, slow on the uncached read path, strong on authorisation
and replay within one chain, and silent on Sybil cost, recovery, revocation of the identity and everything about
vehicles. Those silences are the design space the other eight substrates fill at a price (BP-106, BP-403).

## 6. Our build against the standard

### 6.1 The registry: kept byte-faithful in behaviour

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the full ERC-1056 surface: twelve mutators, two views, four mappings, three events with `previousChange` | `EthereumDIDRegistry.sol:37–492` | a stock `did:ethr` resolver and the external test suite apply unchanged (#24) | the standard's silences (§5 S9–S11) |
| kept | the raw `0x19 0x00` digest without chain id | `:165–166`, `:181–193` | upstream signatures verify here; upstream behaviour is what is measured | cross-chain replay (D52); a fix would depart from upstream bytecode (review-2 K-12), which is the author's decision N-9 |
| changed (cosmetic) | revert strings `DIDRegistry: unauthorized` / `invalid signature` instead of upstream's `bad_actor` / `bad_signature`; each `…Signed` function inlines its digest and state change; the two attribute `…Signed` functions update `changed` before emitting | `:109`, `:193`, `:429–431`, `:488–490` | readable reverts the strict harness can assert exactly (#28) | none observable; the event order and state are the same |
| omitted | the `ecrecover` zero-address check | `…Signed` functions | nothing (a zero signer never equals an owner that was not explicitly zeroed) | interacts with D26: after `changeOwner(id, 0)` the owner reads as the identity again |
| not changed | checked arithmetic of `block.timestamp + validity` (Solidity 0.8) | `:209`, `:347` | overflow reverts | a `type(uint256).max` validity panics, which is how D18 surfaced |

### 6.2 The vehicle profile: what the thesis added

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| added | a manufacturer gate and `createVehicleDID` (17-character VIN, unique, 2 SSTOREs) | `CVINVehicleDIDRegistry.sol:218`, `:247`, `:259–262` | a Sybil cost and an issuer for *vehicle* identities (G5 partly met); the VIN-bound create of #6 (b) | 78,090 gas in the test-suite context (#1) against 0 implicit; the VIN in clear on chain (S12 undone; `:51`) |
| added | the VIN index both ways | `:47–51`, `:473`, `:484` | the lookup every lifecycle use case starts from (W-04) | plaintext VIN (G7 not met by this profile; MOBI VID's salted hash and cipher, W-11/W-23, are the answer) |
| added | eleven vehicle attribute and service names, the eight-attribute birth record `setVehicleAttributes` | `:71–110`, `:311` | VID I fields as ERC-1056 attributes (one write each, 100-year validity) | names are `keccak256` hashes, not did:ethr's padded ASCII, so a stock resolver drops them; the thesis's resolver maps them back only with `decode_cvin_hashed_names=True` (W-09) |
| added | a second custody mode: the wrapper as ERC-1056 owner, the vehicle owner tracked in `vehicleOwners` | `:66`, `:354`, `:500` | ownership transfer without touching the registry; roles over the owner | no way back (D19: the wrapper never calls `changeOwner` to release); `…Signed` operations unavailable in that mode |
| added | `updateOwnershipMapping` for the direct mode | `:384` | the VIN follows a `changeOwner` | the DID is conflated with the owner address, so a direct-mode transfer moves the VIN to a *different* DID (`:29`, security note); D20 (a second VIN overwrites `didToVIN`) |
| omitted | a `revokeAttribute` passthrough | — | — | a service endpoint set in wrapper mode cannot be revoked (`:34`) |
| fixed | D18: `setVehicleAttributes` took `msg.sender` as the DID and a `uint256.max` validity, so the birth record was unreachable | review 02 K-1; regression test `CVINVehicleDIDRegistry.regression.test.js` | the eight-event birth record is reachable (demo `attributes.js` asserts 8 events) | the duplicate constant `PERMANENT_ATTRIBUTE_VALIDITY` left over |

### 6.3 Security goals, this build

| Goal | Bare registry | With the vehicle profile | Evidence |
|---|---|---|---|
| G1 authenticity | met | met | harness 5/5 (#28) |
| G2 non-forgeability of claims | not applicable (no claims on chain) | not applicable | asymmetry table: Claims not applicable |
| G3 replay | met within one chain; **not across chains** | same | D52 |
| G4 authorisation integrity | met (owner only) | met (owner, manufacturer, wrapper admin) | harness; demo `authorisation-roles.js` |
| G5 Sybil cost | not met (0 gas per identity) | partly met (manufacturer gate; 78,090 gas) | matrix; #1 |
| G6 recoverability | not met | not met | matrix Recovery VULNERABLE* |
| G7 PII confidentiality | met (nothing personal stored) | **not met** (VIN in clear) | matrix Privacy; `:51` |
| G8 theft resistance | partial: a stolen controller key moves the identity; no token to transfer | partial | matrix Identity theft PARTIAL |

### 6.4 Research questions and hypotheses this component's measurements bear on

| Question | What this component contributes | Rows |
|---|---|---|
| RQ1 cost (H1) | the cheapest create and update of the nine; 10.4× cheaper than ERC-721 on the bare create, 6.9× with the VIN bound on both sides; the create-identity spread of the table runs from the hybrid's 52,216 to ERC-735's 1,757,893 (33.7×); over a 17-event lifecycle 2.58× / 3.00× cheaper than ERC-721 / ERC-725, so the "10×" of H1 holds for the create operation, not for a lifetime | #6, #25, #30, #35 |
| RQ2 security (H5) | strong on authorisation and replay, weakest on Sybil and recovery: the frontier's cheap corner, which is why the hybrid and the issuer-gated substrates exist | #28; matrix; #36 (Pareto, cost only = {ERC-1056, wrapper}) |
| RQ3 compliance (H2) | the `did:ethr` method on this registry passes 335/336 of the external W3C DID test suite; the thesis's checker scores the stack 94.3 % | #24, #4 |
| RQ4 real-time V2V (H3) | verification is off chain and warm at 0.142 ms; the chain is read to refresh every k messages, at 14.284 ms (full, k = 1) or 3.035 ms (one-call probe); the knee where the amortised cost meets the 100-neighbour saturation is at k ≈ 90 (full) or ≈ 49 (probe); a revoked key is accepted for at most k − 1 further messages | #27, #32, #37 |
| H4 MOBI VID generalises | ERC-1056 realises birth and lifecycle natively; the wrapper covers 10 of 11 Set A operations (no D2) and the pure registry 11 of 11 | #53, #35 |

## 7. Detail

### 7.1 State and its cost

| Variable | Type | Line | Written by | Gas-relevant note |
|---|---|---|---|---|
| `owners[identity]` | `address` | `:88` | `changeOwner(Signed)` | one SSTORE; zero means self, so an identity that never changed owner costs no slot |
| `changed[identity]` | `uint` | `:91` | every mutator | the head of the event chain; the only slot an attribute write touches (zero→nonzero once, then nonzero→nonzero) |
| `nonce[signer]` | `uint` | `:95` | every `…Signed` | per signer; read as `nonce[identityOwner(identity)]` in the digest |
| `delegates[identity][type][delegate]` | `uint validTo` | `:98` | `addDelegate(Signed)`, `revokeDelegate(Signed)` | the one piece of identity data that *is* storage, because `validDelegate` must answer on chain |

Writes per operation, on the ten-column harness (#34, #35): the registry's 17-event lifecycle makes 8 zero→nonzero
SSTOREs, against 92 on ERC-721 and 83 on ERC-725 (#30): the whole cost difference of §3 item 2 is this table.

### 7.2 The signed digest

For `changeOwnerSigned(identity, v, r, s, newOwner)` (`:174–195`):

```
hash   = keccak256( 0x19 ‖ 0x00 ‖ address(this) ‖ nonce[identityOwner(identity)] ‖ identity ‖ "changeOwner" ‖ newOwner )
signer = ecrecover(hash, v, r, s)
require(signer == identityOwner(identity))
nonce[signer] += 1
```

The `0x19 0x00` prefix is EIP-191 version 0 ("data with intended validator"), the validator being the registry
itself. It is not the `personal_sign` prefix (`0x19 "Ethereum Signed Message:\n"`), so a wallet that only offers
`personal_sign` cannot produce it, and it is not EIP-712, so it carries no domain separator and no chain id (D52).
The same layout serves the other four `…Signed` functions with their own function-name strings (`:228`, `:300`,
`:359`, `:418`). Demo `signed-execution.js` shows a replayed and a forged signature both rejected.

### 7.3 Resolution: from events to a document

A resolver (W-09, `did_resolver.py`, `ERC1056Reader`) reads `changed[identity]`, fetches the identity's events in
that block, follows each event's `previousChange` to the earlier block while it points strictly backwards, then
replays the events forward: the owner becomes `#controller`, each live `veriKey` or `sigAuth` delegate a
`#delegate-N`, each `did/pub/…` attribute a verification method and each `did/svc/…` attribute a service, applying
`validTo` itself, because the chain checks expiry only for delegates (`validDelegate`) and never for attributes. An
owner of zero marks the document deactivated. The cost of this walk is #31 (112 calls at 50 changes) and is what
freshness-k amortises (W-08). BP-201 draws it; BP-103 draws the registry it reads.

### 7.4 The vehicle profile's two custody modes

| | Direct mode | Wrapper-controlled mode |
|---|---|---|
| ERC-1056 owner of the DID | the vehicle owner's key | the wrapper contract |
| who records the vehicle owner | nobody (the DID *is* the owner address) | `vehicleOwners[did]` (`:66`) |
| key rotation and `…Signed` operations | available (registry calls) | unavailable (D19: no release) |
| attributes and endpoints | the owner writes them to the registry | `setVehicleAttributes`, `setServiceEndpoint` through the wrapper (`:311`, `:420`) |
| ownership transfer | `changeOwner` then `updateOwnershipMapping` (`:384`): the VIN moves to a new DID | `transferVehicleOwnership` (`:354`): the DID stays, the recorded owner changes |
| the DID's stability | **not stable** (identifier = owner) | stable |

The second mode is the one the MOBI VID lifecycle backend uses (W-04), and it is the reason the harness measures
the registry twice (`erc1056` and `erc1056w`, #34, #35: 1,050,809 against 1,025,469 gas for the 17 events).

### 7.5 Defects found in this component

| Defect | What | Status |
|---|---|---|
| D18 | the birth record unreachable through the wrapper (`msg.sender` as DID; `uint256.max` validity) | fixed (review 02 K-1); regression test; demo asserts the 8 events |
| D19 | no release from wrapper custody | open; author decision (custody model) |
| D20 | a second VIN for one owner overwrites `didToVIN` | open; author decision (policy) |
| D26 | `changeOwner(id, 0)` restores self-control | open; author decision (lock or reject); upstream behaviour |
| D52 | signed digest without chain id | documented; a fix departs from upstream (N-9) |
| D51 / D63 | the testbed provider's clock for key validity (chain time after D51; the probe path's residual) | D51 fixed; D63 open (test-chain condition only) |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | the per-option tests (`EthereumDIDRegistry.test.js`, `CVINVehicleDIDRegistry.test.js`, regressions, the pseudonym pool), the nine L1 mechanisms for `erc-1056-uport` and `erc-1056-vehicle`, and the five applicable security cells | `sandbox/grand/report/L1-asymmetry.json` (create 77,836 / 54,655; controller change 68,842 / 53,882; delegate 72,219 / 35,044; attribute 52,016 / 37,180; revoke 32,868 / 75,370; signed op 96,065 / n.a.); `attack_results.csv` 5/5 | the committed run under `stack/runs/` reports *identical in every cell* for the L1 report, or names the moved cells |
| `gas-benchmark` | the ERC-1056 column of the nine-standard table | #25: deploy 958,726; create 52,594; update 35,494; delegate 54,831; revoke 35,046; transfer 51,754 | same: *identical in every cell* against `gas_benchmark.json`, or the moved cells named |
| `freshness-k` (`standard`, `full`) | verify cost against a live registry at k = 1, 5, 25, ∞, and the messages accepted after a revocation | #32 (n = 250); #37 (probe refresh) | the run's own `freshness_k.json` under the stage folder; latencies compared within the run only |
| `idtx-tests` (`standard`, `full`) | identity-dependent transactions against the unmodified registry (W-25) | CI step "Phase 2 F1" | passing count in the run report |

The committed reproduction and its verdicts: `stack/runs/` (newest folder), `REPORT.md`, stages `hardhat-tree` and
`gas-benchmark`. A reproduction whose gas cells differ from #25 is a finding for `docs/DEFECT_LOG.md`, not a new
value for this dossier (plan ST-1).

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark          # this component's gas and tests, about 25 s
python3 stack/run_stack.py --profile standard --only freshness-k --set fk_n=100 --set fk_ks=1,3,10,30,inf
python3 stack/run_stack.py --profile quick --only hardhat-tree --set seed=7                     # another incidental seed
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-1056-uport/demos/signed-execution.js   # one demo, one JSON line per step
```

| Setting | Effect on this component | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` (`CVIN_SEED`) | the fixture keys of the L1 tests and demos | nothing in gas: incidental inputs are seeded so the cells are exact (guide rule 1.1.10) | all L1 cells; the security verdicts |
| `fk_n`, `fk_ks` | samples per k and the k list of the freshness experiment | the millisecond figures (host and n); the staleness counts stay at k − 1 by construction | the shape: median flat in k, mean falling as 1/k (#32) |
| the host | — | every latency; no gas | every gas cell (#25 is reproduced byte for byte on a different host by the committed run) |

If the gas cells move on your machine, the cause is the toolchain, not the host: compare `solcVersion`,
`solcSettings`, `hardhat` and `ozVersion` in the run's `gas-benchmark` log with the committed file's `metadata`
(solc 0.8.24, optimizer 200 runs, viaIR, Hardhat 2.28.6, OpenZeppelin 5.0.2; `docs/MEASUREMENT_CONDITIONS.md` §1).

## 10. Open items

- Author decisions: D19 (custody release), D20 (one owner, many VINs), D26 (zero owner as lock or reject), N-9 (chain
  id in the digest against upstream byte-faithfulness).
- Carried caveats: the thesis's offline verifier does not read this registry (review 02 S-3; the hook exists);
  pseudonyms on this registry are linkable (#38); the VIN is in clear in this profile and private only in MOBI VID's
  (W-11, W-23; and there D64 narrows the claim).
- Not yet run: this registry on a public network (M2; `scripts/validate_sepolia.js`, pending access).
