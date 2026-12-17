# Chapter 4 — The system as built

This chapter is the code side proper. It walks the repository top to bottom: the five layers, each contract and what it
does for a vehicle, the W3C layer, the testbed and its simulations, the harness that measures everything, the
zero-knowledge tier and the Steward, and the test and continuous-integration apparatus that keeps the results honest.
Line counts are of the committed Solidity at `172a99b`; 7,517 lines in all.

## 4.1 Five layers

```
1_blockchain-identity/     Layer 1  contracts, point benchmark, metrics harness, Sepolia harness
2_w3c-ssi-layer/           Layer 2  DID resolver (4 methods), VC stack, MOBI VID I/II application layer
cv2x-testbed/              Layer 3  identity providers, 12 lifecycle use cases, V2V/V2I simulation, CAV suite
4_comparison-framework/    Layer 4  result tables and figures generated from layers 1–3
5_zkp-agent-identity/      Layer 5  sigma protocols, ZK-VIN circuit and gate, the Steward, attacks, benches
sandbox/                   grand runner: adapters, feature manifests, L1 mechanism matrix, 92 demos
docs/                      claim register, defect log, pre-registrations, after-action reports, thesis texts
```

A higher layer consumes the artifacts of the one beneath it and does not reach into its internals. Two boundaries hold
the layers together. On the chain boundary the Python MOBI VID layer binds to the deployed registry through `web3`, and
the credential layer's cryptosuite uses the same secp256k1 primitive that stands behind the EVM's `ecrecover`, so a
credential signed off-chain verifies on-chain and the reverse. On the credential boundary, credentials are signed by
the keys that control the Layer 1 identities, so verifying one needs no chain round trip; that is what makes the V2V
figures of §5.4 possible and it is also their limit, because the resolver of record synthesises the DID document from
the identifier and does not read chain state for rotation or deactivation (audit finding U-F5).

Two runtimes are pinned. Solidity: solc 0.8.24, optimizer 200 runs, viaIR, EVM cancun, OpenZeppelin 5.0.2, ethers v6,
Hardhat 2.28.6 under Node 22 from the lockfile. Python: 3.11 in the testbed (3.13 on the CAV host), `web3` 6.11,
`eth-account`, `cryptography`, `coincurve`.

## 4.2 Layer 1: the identity contracts

Every contract is a clean, self-contained representative implementation of its standard, written to reproduce the
public interface, interface identifiers and event shapes rather than inherit a vendor package; the reason, recorded in
each header, is that several reference packages would have forced a mixed OpenZeppelin 4/5 compilation graph. Each
contract header lists what it omits.

| Contract | Standard | Lines | Role |
|---|---|---|---|
| `ERC1056/EthereumDIDRegistry.sol` | ERC-1056 | 492 | uPort-style registry: owners, delegates, attributes, signed variants, `changed` pointer |
| `ERC1056/ERC1056Registry.sol` | ERC-1056 (vehicle profile) | 495 | Explicit `registerVehicle`, service endpoints, revocation flag; used by the testbed and the MOBI registries |
| `ERC1056/CVINVehicleDIDRegistry.sol` | wrapper | 532 | Vehicle wrapper over the registry: VIN binding, owner-of lookup (`vehicleOwnerOf`, D1 fix) |
| `ERC721/CVINVehicleNFT.sol` | ERC-721 | 562 | Manufacturer-role mint, VIN map, history, royalties, toll payment; three contracts, 52 public functions |
| `ERC721/CVIN_NFT_DID_ERC721.sol`, `_Monolithic.sol` | ERC-721 | 149, 410 | Minimal and monolithic variants used by the L1 suite and the resolver |
| `ERC1155/CVINVehicleCredential1155.sol` | ERC-1155 | 508 | Credential tokens; soulbound birth credential by `_update` override; held-type bitmap; `issuerTransferIdentity` (D7/D8) |
| `LSP8/CVINVehicleLSP8.sol` | LSP8 | 504 | Identifiable digital asset keyed by `keccak256(VIN)`, per-token data store; feature-minimal |
| `ERC725/CVIN_DID_ERC725.sol` | ERC-725 (734 shape) | 161 | Key holder with purposes; `execute` is a stub that emits an event (D23) |
| `ERC725xy/CVINVehicleERC725XY.sol` | ERC-725xy | 501 | Full 725X executor plus 725Y store, deployed per identity, VIN as a data key |
| `ERC735/CVINVehicleClaimHolder.sol` | ERC-735 | 661 | Per-vehicle claim holder; issuer registry; issuer signature recovered at `addClaim`; VIN-bound attestations; sticky issuer revocation (D25) |
| `ERC4337/CVINVehicleAccount.sol` | ERC-4337 | 339 | Smart account with owner key, guardian recovery, attribute store |
| `ERC4337/CVINMinimalEntryPoint.sol`, `CVINExecuteTarget.sol` | ERC-4337 | 112, 40 | Minimal EntryPoint: one UserOperation, v0.7 `userOpHash`, no bundler, paymaster, aggregation or `initCode` |
| `CVINCombined/CVINCombinedIdentity.sol` | CVIN-Combined | 576 | ERC-1056-style events plus ERC-735-style claims under one owner gate; `DIDClaimChanged` keeps the change list intact (D22) |
| `MOBI/MOBIVIDRegistry.sol`, `MOBIVIDRegistryV2.sol` | MOBI VID I/II | 792, 683 | Birth records, 11 typed lifecycle events, 8 issuer roles, salted VIN hash, signature-checked attestations; V2 exposes 54 public functions |

### 4.2.1 ERC-1056: identity as an event log

The registry stores one mapping, `owners`, one of delegates with validity timestamps, and a `changed` block pointer per
identity. Everything else is events: `DIDOwnerChanged`, `DIDDelegateChanged`, `DIDAttributeChanged`, each carrying the
previous change block so a resolver can walk the chain backwards. An address owns itself until it says otherwise, so
creation is free and the first write is a key publication. Signed variants (`changeOwnerSigned`, `setAttributeSigned`)
let a relayer submit an owner-signed change; the signature is over the registry's own raw digest, not EIP-191, which is
the first of several signature-scheme differences §6.3 records (D3). The vehicle-profile registry adds an explicit
`registerVehicle`, service endpoints, and a `revoked` flag with `previousChange` so the resolver stops returning revoked
keys (D21).

### 4.2.2 ERC-721 and LSP8: identity as a token

The NFT contract mints one token per vehicle under a manufacturer role, keeps a VIN-to-token map and a per-token
history, and carries the features an NFT marketplace expects: royalties, approvals, a toll-payment hook. Transferring
the token transfers the identity and the VIN with it, which is the identity-theft property of §5.6. The NatSpec pass of 2026-10-24 moved its deployment from 2,787,288 to 2,787,276 through the metadata hash alone (a value since superseded: PR #24 brought it back to 2,787,288); the
`mintVehicle` re-entrancy fix (PR #24, re-run of record `e3a8014`, 2026-10-31) moved it to 2,787,288 and nothing else. LSP8 keys the token by
`keccak256(VIN)` and attaches a data store per token; it omits the LUKSO package's universal receiver and the extra
interfaces its header lists.

### 4.2.3 ERC-1155: a soulbound birth credential

One contract issues many credential types. The birth credential's type is soulbound by an `_update` override that
reverts on a holder-initiated transfer; standard transfers of identity credentials are closed, and an
`issuerTransferIdentity` lets the issuer re-bind the identity to a new address, which is the issuer-mediated recovery
of §5.6. A held-type bitmap gives constant-time "does this vehicle hold a credential of type t" (D8). An earlier
`issuerTransferCredential(from == to)` deleted the VIN mapping (D6) and is fixed with a regression test.

### 4.2.4 ERC-725, ERC-725xy and ERC-735: identity as an account

The 734-shaped key holder deploys a contract per identity with keys and purposes; its `execute` is a stub that emits
an event and performs no call, found by the demos (D23) and left as the standard's minimal surface. The 725xy contract
is the full executor and generic data store, deployed per identity with the VIN set as a data key at creation, which is
why its creation is a deployment plus a store write. The claim holder deploys a contract per vehicle, recovers the
issuer's signature at `addClaim` and refuses a claim whose issuer is not in its registry or has been revoked (sticky
revocation, D25); it checks an EIP-191 message where CVIN-Combined checks the raw digest, so the two claim contracts do
not accept each other's signatures (D25b).

### 4.2.5 ERC-4337: identity as a smart account

The account holds an owner key, an attribute store and a guardian. The EntryPoint validates one UserOperation against
the account's `validateUserOp` and executes it; it exists to isolate the indirection cost against a direct call. The
guardian can replace a compromised owner key while the account's address, and so the identity, stays the same; after
recovery the guardian keeps permanent control, defect D15, open and reported.

### 4.2.6 CVIN-Combined: the hybrid

Events are cheap for the common identity path, and a contract interacting with infrastructure cannot walk an event log
inside the EVM. The hybrid therefore records ownership, delegates and attributes as ERC-1056-style events and stores a
safety-critical subset (VIN, type approval, periodic inspection) as ERC-735-style claims whose issuer signature is
recovered at add time and can be read in constant time afterwards. Both halves share one owner gate. Its creation is
implicit; its claim operations emit `DIDClaimChanged` with the previous-change pointer so that a resolver's walk is
not severed (D22, a one-event fix).

### 4.2.7 MOBI VID V2: the application profile

The registry extends the vehicle-profile ERC-1056 registry. A birth record holds a salted SHA-256 of the VIN, the
manufacturer, model year and a credential hash; lifecycle events are typed (11 kinds) with odometer, jurisdiction and
issuer role (8 roles, an 11 × 9 role matrix enforced on write); third-party attestations are signatures over a
domain-separated digest (contract address, chain id, vehicle and event id; EIP-191; low-s) that the contract recovers
and compares with the attester, who must be the vehicle's owner or its `veriKey` delegate, once per event (WM-2 C2).
That recovery is the found-and-fixed result of §5.6: the first version stored the signature and never checked it.

## 4.3 Layer 2: the W3C layer

### 4.3.1 Resolver

The resolver implements DID Core resolution over four methods: `did:ethr` on the ERC-1056 registry, `did:nft` on
ERC-721, `did:key` on the 725 key holder, and `did:mobi` on the MOBI registry. It returns a DID document with
verification methods, services and metadata, `methodNotSupported` for an unknown method (the fix that moved the
checker 93.2 % → 94.3 %), and `notFound` and `deactivated` where the method can express them. The external W3C DID
test suite scores its output at 335 of 336 generated tests, also on a `did:ethr` minted by the MOBI registry on Hardhat
(#24). The resolver of record synthesises the document from the identifier for the V2V path and does not read chain
state; the limitation is stated wherever its results are.

### 4.3.2 Credential stack

The issuer produces VC Data Model 2.0 credentials with Data Integrity proofs under a thesis-defined cryptosuite,
`eip191-secp256k1-recovery-2024`, over deterministic sorted-key JSON. The holder wallet builds presentations bound to
a challenge and an audience, and discloses selected claims in the SD-JWT style: salted claim digests in the signed
credential, claim–salt pairs revealed at presentation. The verifier runs six stages offline in order: structure,
schema, validity window, revocation (an in-memory status list), proof and signature, disclosure. Ten automotive
credential schemas match the twelve use cases. Three deviations from the recommendations are deliberate and counted:
canonical JSON in place of RDF canonicalisation, an unregistered cryptosuite, and a thesis-defined `credentialStatus`.

### 4.3.3 MOBI VID I and II

The application layer realises the birth certificate and the lifecycle record over the credential stack and the
registry. Each credential is anchored on-chain by content hash. Two mechanisms keep the VIN off the chain: only its
salted hash is written, with the salt disclosed off-chain to parties that must link a VIN to a vehicle; and the VIN
itself is encrypted with AES-256-GCM under an HKDF-derived per-vehicle key, with the ciphertext bound to the on-chain
hash as associated data. The vehicle's identifier is a `did:ethr` address, so the identifier does not leak the VIN
either, and the layer avoids the VIN-embedding `did:mobi` method its own resolver defines. Key custody for the cipher
is out of scope. One defect here is open and narrows a chapter 6 claim: D64, a path on which a plaintext VIN can
still reach the chain.

## 4.4 Layer 3: the connected-vehicle testbed

### 4.4.1 Providers and use cases

The testbed puts PKI, centralised and blockchain backends behind one provider interface (`identity/`), so applications
are indifferent to the identity system beneath them and every backend is measured with the same instrumentation. The
PKI provider issues IEEE 1609.2-style pseudonym certificates with real ECDSA P-256 and checks the CA signature, issuer,
validity and revocation list (the first version skipped the CA check and accepted forged certificates, T-1, fixed
before the run of record). The SSI providers are the vehicle-profile registry over HTTP JSON-RPC, the MOBI registry,
and a shim onto the Layer 2 credential stack. `scripts/test_use_cases.py` runs twelve end-to-end lifecycle use cases,
from birth registration through sale, inspection, recall, theft and end-of-life, with computed pass or fail and forged
and replayed credentials shown to fail inside them; 12 of 12 pass.

### 4.4.2 The V2V harness

`sumo/sumo_identity_integration.py` broadcasts Basic Safety Messages at 10 Hz and puts identity verification in the
receive path for two populations. PKI vehicles sign with P-256; on first contact the receiver validates the certificate
chain and caches the key, and later messages are a signature check. SSI vehicles hold a secp256k1 key, a `did:ethr`
and a `V2VSafetyCredential`; on first contact the receiver verifies the credential in full and caches the peer, and
later messages are a signature recovery and an address comparison. Seven attack types are injected every run:
forged signature, wrong key, tampered payload, replay, expired credential, revoked credential, uncredentialed sender.
`run_v2v_stats.py` runs thirty seeds as independent subprocesses and computes the bootstrap intervals. Mobility in the
campaign of record is the harness's mock model; messages are delivered in-process.

### 4.4.3 Infrastructure messaging

`sumo/infrastructure_layer.py` adds four roadside units, a signal controller per unit updating every second and a
traffic-management centre issuing a timing plan every five seconds. Every station is a `did:ethr` identity holding a
credential from a road authority that lists the message types it may sign and the intersection it serves. The verifier
went through three versions: an adversarial review of the first run found that it accepted a SPaT signed by a valid
unit for another intersection and replays inside the freshness window (D28, D29); verifier v3 binds message fields to
the credential, keeps a per-receiver replay cache, re-checks expiry on the warm path and bounds message size and depth.

### 4.4.4 The CAV scenario suite

`cav/engine.py` drives SUMO through `libsumo` and delivers every message to every receiver in radio range under both
stacks, alternating message by message. Six scenarios (`cav/scenarios/c1_platoon.py` to `c6_grid.py`) define the
traffic, the message classes with their budgets, the role credentials (platoon member, roadside unit, emergency
vehicle, merge coordinator) and the attacks. `cav/vqueue.py` computes headroom by simulating a single-server queue of
verifications at each receiver. `cav/run_cav_stats.py` runs the arms; `cav/h6_retest.py` re-reads the delivery trace
per receiver for H-6b. `docs/cav-scenarios/make_atlas.py` generates the atlas from the result files.

## 4.5 Layer 4: the comparison framework

`4_comparison-framework/` holds the generated tables and figures: `gas_comparison.csv`, `gas_benchmark.json` and its
LaTeX, the scaling results, the MOBI backend sweep, infrastructure gas, the pseudonym pool, and their figures. Nothing
here is typed by hand; every file names the script and commit that produced it. `docs/blueprints/` renders 24 sheets
from 212 locked values bound through `data.py` to the result files, and `make_blueprints.py --check` fails if a sheet's
value no longer matches its source.

## 4.6 The sandbox and the grand runner

`sandbox/grand/run.py all` runs the whole stack in one pass: a smoke test of 11 adapters, the L1 identity-mechanism
matrix (11 adapters × 9 mechanisms = 99 records, 88 of 88 agreements with the compiled feature manifests), the L2
per-option regression suites, the Python testbed suites and 92 demos. The demos are the instrument that found most of
the defect log: each exercises every public function of a contract (1,758 steps, 597 transactions mined, 60 flagged as
expected reverts, 0 failures at the grand report of 2026-10-24). The feature manifests derived from each compiled
interface give the declared union of §6.3: 13 options × 14 capability families.

## 4.7 Layer 5: the zero-knowledge tier and the Steward

### 4.7.1 zkid

`5_zkp-agent-identity/zkid/` is a readable pure-Python library of sigma protocols on secp256k1: Schnorr proofs of
knowledge, Pedersen commitments, Chaum–Pedersen equality, CDS OR-proofs, range and threshold proofs built from them,
Merkle inclusion and scoped nullifiers. Transcripts are domain-separated and bind the verifier and its nonce, so a
proof replayed to another verifier fails. Completeness, special soundness (by a rewinding extractor) and
honest-verifier zero knowledge (by a simulator) are tested, not assumed. `SchnorrEcrecoverVerifier.sol` verifies a
Schnorr proof on-chain through the `ecrecover` trick for 28,775 gas.

### 4.7.2 ZK-VIN

`circuits/zkvin.circom` states: given an anchored commitment, an authorised-manufacturer Merkle root, a model-year
threshold, a region, a service scope and a challenge, the prover knows a VIN and salt opening the commitment, the
manufacturer is in the tree, the model year meets the threshold and the region matches. Its one public output is a
nullifier stable for a vehicle within a scope and unlinkable across scopes. The circuit has 3,498 constraints and 3,505
wires (#56); proofs are Groth16 through snarkjs. `contracts/ZkVinGate.sol` is the identity-dependent transaction whose
dependency is knowledge: the ERC-1056 owner anchors a commitment (51,558 gas), and anyone, typically the owner's agent,
calls `admit` with a proof, which the gate checks against chain state, the nullifier record and the generated verifier.
The trusted setup runs with fixed entropy so every artifact is reproducible and hash-checkable, and is therefore
insecure; the figures are a performance characterisation with no soundness claim.

### 4.7.3 The Steward

The Steward (`steward/`) is the custodian agent that holds the vehicle's secrets and answers verifiers' predicate
requests with proofs. Its modules: a kernel that routes requests; a vault that holds the VIN, salt and keys and
releases only proof inputs; a compiler that turns a requested predicate into a circuit input or a sigma statement; a
learned responder that decides, per verifier and scope, whether to answer, using a leakage budget in bits; an audit log;
and a delegation credential from the vehicle's owner (a `did:ethr` delegate) so the Steward's own authority rests on
the same identity stack it serves. `attacks/` holds the predicate-narrowing attacker and the defences (static per-
verifier cap, adaptive budget) run over seeds 1 to 30.

## 4.8 Tests and continuous integration

| Suite | Where | Count at the grand report of record (`291a801`, regenerated 2026-12-11 on the default branch) |
|---|---|---|
| L1 identity mechanisms (Hardhat) | `test/L1-identity-mechanisms/01–09` | 99 passing |
| L1 + L2 per-option, regression and security (Hardhat) | `test/L2-identity-system/**` | 564 passing |
| L3 + L4 Python (testbed, checker, use cases) | `cv2x-testbed/tests`, `2_w3c-ssi-layer/tests` | 380 passed |
| Demos | `sandbox/` | 92 demos, 1,758 steps, 597 tx, 0 failures |
| Lifecycle use cases | `scripts/test_use_cases.py` | 12 of 12 |

Three workflows run on every push: `test-contracts.yml` (the Hardhat suites; no test may be skipped, a skip fails the
job), `benchmark.yml` (re-runs the point benchmark and fails if any value differs from the committed
`gas_benchmark.json`, and checks the blueprint data lock), and `w3c-compliance.yml` (fails below 94.0 %).
`tools/prepush_check.sh` runs the same gates locally. Every guard has a probe shown to fire on the broken version
(rule 1.3.11), because a guard never seen to trip is not evidence.

## 4.9 The defect log as a result

`docs/DEFECT_LOG.md` records 81 entries found from 2026-09-24 onward by the verification passes, the demos, the
audits and the pre-registered re-runs, each with severity and status. Every high-severity item is fixed with a
regression test in the layer that owns the path; six remain open at low or medium severity, each named where it
narrows a claim (D15 guardian permanence, D53, D57, D60, D61, D64, D65). The log is read in §6.3 as the quantified
cost of implemented surface: of the first 26 latent defects, 20 lived in features outside the measured intersection.
