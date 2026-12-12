# PLAN — The CVIN Consortium Network: a Private EVM Chain Run by Institutions, Open to Public Networks by Standard

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Written:** 2026-12-12, before any build. **Status:** PLAN. Nothing in it is built. One wiring trial was run and is disclosed in §5.
**Instruction it answers:** the author's of 2026-12-12, quoted in §2.
**Supersedes:** nothing. **Overturns:** the default of decision P2-D9 ("no permissioned client until after the defence"), for this line of work only (§13, C-0).
**Builds on:** `docs/phase2/focus/F2_chains_and_databases/` (analysis and plan), `docs/roots/phase1/20_R2_integration_scan/` (SOL-02, SOL-03, SOL-05, SOL-09), `docs/PLAN_RESEARCH_EXPANSION.md` (P1, P2, P7, P13, P15, X9), `docs/phase2/ARCHITECTURE.md` (`LedgerTarget`, ADR-0001).
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`. The thesis text stays frozen in this repository (D-R9, M-10).

**Terms.** QBFT is the Byzantine-fault-tolerant proof-of-authority consensus of the Besu client. A validator is a node that signs blocks. DID is a decentralized identifier, VC a verifiable credential. A register row (#n) is a row of `docs/MEASUREMENT_CONDITIONS.md`. M1 is the local Hardhat chain every result so far was measured on.

---

## 1. The plan in one page

**What gets built.** A private, EVM-compatible chain on Besu with QBFT consensus, whose validators are run by named institutions. The repository's identity contracts run on it unchanged. A governance contract and a trust registry replace the single administrator key the contracts have today, so that the right to issue comes from an accreditation chain that starts at real institutions. Every identity on the chain is a standard `did:ethr` identifier that names the chain, so any conformant resolver can read it. A checkpoint of the chain is written to a public network at intervals, so that anyone can detect a rewrite and can verify a consortium identity fact with a proof instead of trusting the consortium.

**Why this is the middle ground.** The research already says where each kind of data belongs (`F2 ANALYSIS.md` §5) and already names this design: a consortium chain for settlement (SOL-02), a public anchor for history (SOL-03), credentials and status off chain (SOL-09), composed as the hybrid anchored architecture HAA-1 (SOL-05). None of it was ever run. The repository says so itself: "Besu/QBFT, public anchoring and the HAA-1 hybrid exist only as design" (`docs/roots/phase2/README.md:24`). This plan builds it.

**The two identity architectures it uses, from the nine the research compared.**

| Role | Architecture | Why this one |
|---|---|---|
| Root identity of every party (vehicle, institution, roadside unit, agent) | ERC-1056, the `did:ethr` registry, upstream bytecode | cheapest on the common path (H1); the only one of the nine with resolvers and wallets outside this project (`docs/DID_METHOD_RUBRIC.md` 3.2.2); its method specification names consortium chains as a target (§4.2) |
| Vehicle lifecycle profile | MOBI VID V2 (`MOBIVIDRegistryV2`), unchanged bytecode | the industry profile; the only family that both hashes and encrypts the VIN; role-gated issuers that map onto institutions (chapter 6 §6.2: "maximal-fidelity reference") |
| Slot for a future model | the existing adapter interfaces | CVIN-Combined is deployed in this slot first, as the comparison point; a later model replaces it without touching the network |

**The two ways it reaches public networks.**

| Bridge | What it gives | Trust it needs |
|---|---|---|
| B1, by standard | a public verifier resolves a consortium DID and verifies a credential with ordinary tools | the consortium's read gateway, or the verifier's own member node |
| B2, by checkpoint | a public chain holds signed checkpoints of the consortium chain; a state proof against a checkpoint shows an identity fact to anyone, on or off chain | two thirds of the validators, and the public chain |

**What it is not.** It is a test network with simulated institutions. No real institution is onboarded by this plan, no charter is legally binding, and no number from it enters the thesis text in this repository.

**Size.** Ten stages (§9). The first four give a working network with institutional trust. Stages five to eight give the standards closure and the two public bridges. Stage nine is the measurement of record.

---

## 2. The instruction, and how it is read

> "we need to build THE VIABLE SOLUTUON FOR CVIN SO FAR , a evm compatible hyperledger (forgot name) run privately on a trusted consortium as the middle ground compromise to enable it reality plus integrate trust via institutions in the real world and so on, then have the standards followed so it can interact with public networks via one or two of the architectures for identity identified by this research work or a future model. this needs to planned and built. first deeply plan"

| Phrase | Reading | Where |
|---|---|---|
| "evm compatible hyperledger (forgot name)" | Hyperledger Besu. The project is now named Besu, a graduated project of LF Decentralized Trust, the foundation that succeeded Hyperledger (§4.1) | §6.1 |
| "run privately on a trusted consortium" | QBFT validators operated by different institutions; membership governed, not open | §6.1, §6.2, §8 |
| "the middle ground compromise to enable it reality" | between a single operator's database and a public chain: SOL-02 with SOL-03 | §1, §6 |
| "integrate trust via institutions in the real world" | the right to issue flows from an accreditation chain rooted in institutions, and each institution's chain identity is bound to an identity it already has in the world (a domain, a certificate) | §6.2, §6.3 |
| "have the standards followed so it can interact with public networks" | `did:ethr` with a chain-id network, CAIP identifiers, W3C credentials with a registered proof suite and the W3C status list; plus the checkpoint bridge | §6.5, §7 |
| "one or two of the architectures for identity identified by this research work or a future model" | ERC-1056 and the MOBI VID V2 profile, with a slot behind the existing adapters for a later model | §1, §6.4 |
| "this needs to planned and built. first deeply plan" | this document first. The build follows it, stage by stage | §9 |

If any reading is wrong, the cheapest ones to change are listed as decisions in §13.

---

## 3. What exists, and the gaps this plan closes

Read on 2026-12-12 from the default branch at `c07c489`.

### 3.1 What carries over unchanged
| Piece | State | Evidence |
|---|---|---|
| Identity contracts | none is upgradeable; none reads base fee, blobs or randomness; time and block number are used for validity and change pointers only | contract sources under `1_blockchain-identity/contracts/` |
| Bytecode | compiled with solc 0.8.24, optimizer 200, viaIR, target `cancun`; the chain must enable Cancun | `hardhat.config.js` |
| Resolver | accepts `did:ethr:<chain>:<address>` with the chain in hex or decimal; reads ERC-1056 and the MOBI registry on chain; emits CAIP-10 account ids; fails closed in on-chain mode | `2_w3c-ssi-layer/did-resolution/did_resolver.py` |
| Credentials | issuer, holder, verifier; ten schemas; offline verification by key recovery | `2_w3c-ssi-layer/verifiable-credentials/` |
| MOBI layer | Python client that signs locally and sends raw transactions, which a Besu node accepts | `2_w3c-ssi-layer/mobi-vid/mobi_vid_registry.py` |
| Layer 5 | the Groth16 verifier needs the BN254 precompiles at 0x06, 0x07 and 0x08 | `5_zkp-agent-identity/contracts/` |
| Reference resolver | `ethr-did-resolver` 10.1.10 is already a locked dependency | `1_blockchain-identity/package-lock.json` |

### 3.2 The gaps
| # | Gap | Evidence | Closed in |
|---|---|---|---|
| G1 | No chain other than one automining Hardhat node has ever been run. Finality, fault tolerance and block interval have no measured cell | `docs/roots/phase2/README.md:24`, `:27`; F2 `ANALYSIS.md` §6 | S1, S9 |
| G2 | Authority is one key. `registryAuthority` in the MOBI registry authorises every manufacturer and issuer; its transfer is one step and emits no event. `owner` in the VIN wrapper and `governor` in the ZK gate cannot be transferred at all | `MOBIVIDRegistry.sol:238-278`; `CVINVehicleDIDRegistry.sol:59`; `ZkVinGate.sol:60` | S3 |
| G3 | Issuer trust is a flat list the verifier types in. The code comment says "In production this is populated from the on-chain issuer registry". No such code exists. There is no accreditation chain | `vc_verifier.py:137-152` | S3, S4 |
| G4 | No institution is identified. An issuer is a bare address with a role. The MOBI checklist marks "issued by the legal identity of an OEM" as partial for this reason | `docs/MOBI_VID_CHECKLIST.md:69-70` | S4 |
| G5 | Signed ERC-1056 operations do not bind the chain id, so they replay on a second chain where the registry has the same address (defect D52). The defect log says this "becomes live as soon as the same registry is deployed on two chains" | `docs/DEFECT_LOG.md:154`; F2 `CAPTURE.md:204` | S2 |
| G6 | Credentials are not byte-compatible with outside verifiers: canonical JSON instead of the standard canonicalisation, and a thesis-defined proof suite | chapter 6 §6.4; `vc_issuer.py:41-45` | S5 |
| G7 | Revocation is a custom in-memory or file registry, not the W3C Bitstring Status List | `vc_issuer.py:105-174` | S5 |
| G8 | One resolver instance serves one chain. A custom network name is rejected | `did_resolver.py:773-802`, `:277-297` | S5 |
| G9 | Everything on chain is public to whoever can read the chain. On a consortium chain that is every member | `docs/MOBI_VID_CHECKLIST.md:117` | S3 (design rule), §11 |
| G10 | The tests and the benchmark harness lean on Hardhat-only calls: reset, set balance, snapshot, time travel, automine control | inventory in §3.3 | S2 |
| G11 | No public-network run exists. The Sepolia harness has never run (N-11) | F2 `ANALYSIS.md` §6 | S7, with a local stand-in until secrets exist |

### 3.3 Hardhat-only calls that will not work on Besu
| Where | Call | Consequence for the port |
|---|---|---|
| `benchmarks/scenarios/common.js:46`, `:85` | `hardhat_reset`, `hardhat_setBalance` | the metrics harness needs a fresh-deployment mode and genesis-funded actors |
| `benchmarks/scenarios/throughput.js:25-38` | `evm_setAutomine`, `evm_mine` | throughput on QBFT is a different experiment, written new |
| about 60 test call sites | `loadFixture` (snapshot and revert) | a portable subset deploys fresh per file |
| 10 test call sites, 2 scripts | `time.increase` (time travel) | expiry tests stay on M1; the consortium suite tests expiry with short real validities or not at all, and says which |
| `generate_implementations_onchain.py:60-73` | unlocked node accounts | local signing |

---

## 4. Grounding in outside sources

Read on 2026-12-12. Each entry says what the source states and how it is used. An entry marked *excerpt only* was not read in full and is not yet citable in a chapter.

### 4.1 The Besu client as it is in 2026
The project is now called Besu. Its code is at `github.com/besu-eth/besu` and its documentation at `docs.besu-eth.org`. The newest release tag on 2026-12-12 was 26.11.3, which requires Java 25. The documentation calls QBFT "the recommended enterprise-grade consensus protocol for private networks" and warns that the network stalls if more than one third of validators stop. QBFT supports two ways to manage validators: votes in block headers, or a validator contract named in the genesis file. Three features older plans relied on are gone. Smart-contract permissioning and Tessera private transactions were removed in release 25.6.0, and Clique consensus in 26.4.0; permissioning is now a per-node allowlist file only. Sources: the QBFT page of the Besu documentation; the Besu changelog; the LF Decentralized Trust post "Sunsetting Tessera and Simplifying Besu"; a dated secondary summary at permissionedblockchain.ca, used for orientation and to be replaced by the primary sources in any citation.

*How it is used.* It changes the design in three places. The documents in this repository that assume an on-chain permissioning contract (`R6 atlas` IMP-L4.2-01) or private transactions (SOL-05's "Paladin-style private groups") describe a client that no longer exists. So membership is governed by a contract this project writes, and each node's allowlist file is generated from it (§6.2). Confidentiality is by design rule, not by platform: nothing personal goes on chain (§6.6). And the consensus choice is QBFT with no alternative to weigh.

### 4.2 The `did:ethr` method specification
The specification lists its target systems as mainnet, test networks, and "other EVM-compliant blockchains such as private chains, side-chains, or consortium chains". The network part of the identifier is a name or a chain id in hex. Verification methods carry a CAIP-10 account id of the form `eip155:<chainId>:<address>`. Source: `doc/did-method-spec.md` in `decentralized-identity/ethr-did-resolver`.

*How it is used.* It is the reason bridge B1 needs no new method and no registration. A consortium identity is `did:ethr:0x<chainId>:0x<address>`, and a resolver configured with the consortium's registry address and a read endpoint resolves it. The repository's resolver already emits the CAIP-10 form.

### 4.3 The European Blockchain Services Infrastructure (EBSI) — *excerpt only*
The repository's own review calls it "the largest public-sector deployment of W3C DIDs/VCs: a permissioned ledger" (`docs/REVIEW_CV2X_TESTBED_LINEAGE.md:265`). Its documentation describes a trust model in levels: a root trusted accreditation organisation "onboarded directly by EBSI", accreditation organisations below it, and trusted issuers below those, with an issuers registry that "stores all information within a smart contract as Verifiable Accreditations". Spain's national infrastructure states that it adopts the same three levels. Sources: hub.ebsi.eu trust-chain pages; docs.redisbe.com.

*How it is used.* It is the precedent for §6.3: institutions at the root, accreditation as credentials, the registry on a permissioned chain. The full pages are read at stage S3 before the registry's interface is fixed.

### 4.4 MOBI's own network — *excerpt only*
MOBI describes Citopia and the Integrated Trust Network as "federated networks of nodes" that grew out of the first vehicle identity pilot. The repository has no description of either (`docs/planning/EXPLORATION_PLAN.md:63` lists it as to be checked).

*How it is used.* Only as evidence that the standard's own home is a federation of institutions, not a public chain. Nothing is claimed about compatibility with it. Reading its public documents is a task in S4.

---

## 5. The wiring trial (disclosed; not a result)

Rule 1.2.9 applies: a trial checks wiring and is never reported as a result. This one was run so that the plan does not rest on an untested assumption. It used a scratch directory outside the repository and left nothing in the tree.

| Question | What was done | What was seen |
|---|---|---|
| Can the client be obtained and run here? | Besu 26.11.3 from the release page, checksum matched; a Java 25 runtime from Adoptium, checksum matched | it starts; the host's Java 21 is refused |
| Does a four-validator QBFT network form? | `besu operator generate-blockchain-config`; four nodes on one host, peered by hand, block period 2 s, zero base fee | all four listed as validators; blocks produced |
| Does the repository's bytecode run unchanged? | the compiled artifacts of `EthereumDIDRegistry`, `CVINCombinedIdentity`, `MOBIVIDRegistryV2` and `CVINVehicleDIDRegistry` deployed with a zero gas price; one `changeOwner` sent | all four deployed with Cancun at genesis; the call emitted its event |
| Are layer 5's precompiles present? | calls to 0x06 and 0x08 | both answered |

**Values seen, so that later thresholds can be judged against them.** `changeOwner` used 68,854 gas. A receipt arrived about 4.1 to 4.2 s after sending, with the client library's default polling. These are not results, carry no register row, and must not be quoted.

**What the trial did not test.** Separate hosts, a validator contract, allowlists, a fault, a restart, load, or any fork later than Cancun.

---

## 6. Architecture

The four planes are HAA-1's (SOL-05). Each row says what runs there and what is new.

| Plane | Runs | New in this plan |
|---|---|---|
| A, settlement | the consortium chain: governance, trust registry, ERC-1056, the MOBI profile, anchors of status lists | the chain itself; governance; trust registry |
| V, verification and status | resolvers, the read gateway, status lists, the trust-registry query endpoint | the gateway; the multi-chain resolver; status lists |
| D, data | credentials and personal data, held by holders and issuers | nothing; the rule that keeps it off chain |
| Holder | the wallet (`vc_holder.py`), the Steward agent | nothing |
| P, public (added) | a checkpoint contract on a public chain; any public verifier | all of it |

### 6.1 Plane A: the chain
| Parameter | Proposal | Fixed when |
|---|---|---|
| Client | Besu, one pinned release, fetched by a script that checks the published checksum; Java 25 | S0 |
| Consensus | QBFT | fixed |
| Validators | four for the reference network, one per institution class (§8). Experiments use 4 and 7 | S1; S9 pre-registration |
| Validator management | the validator contract mode, so that the set is changed by governance and is readable on chain | decision C-3 |
| Block period | 2 s in the reference network; swept in S9 | S9 pre-registration |
| Fees | none: zero base fee and a zero minimum gas price. Capacity is then a governance question (SOL-02), so a per-account allowlist and a block gas limit carry the load a fee would | S1 |
| Fork at genesis | Cancun at least, since the bytecode needs it. Whether QBFT accepts a later fork, and whether it matches M1's execution fork, is tested in S1 and recorded | S1 |
| Chain id | one that no public list uses, checked against the `ethereum-lists/chains` registry on the day; written in hex in every DID | S0 |
| Node roles | validator nodes with no public endpoint; one member node per institution for its own traffic; one read-only gateway node for the public | S1, S6 |
| Permissioning | per-node allowlists of nodes and of sending accounts, generated from the governance contract by a tool, with a check that every node's file matches the chain | S3 |

**The stated residual.** Since the client enforces allowlists per node and not in consensus, a member that does not update its file diverges in what it accepts. The plan measures this instead of hiding it: a test in S3 runs one node with a stale file and records what happens.

### 6.2 Governance: who decides
One contract, `ConsortiumGovernance`, holds every power that is a single key today.

| Power | Today | Under governance |
|---|---|---|
| Admit or remove a member institution | does not exist | a proposal passed by a stated quorum of members |
| Change the validator set | does not exist | the same, executed on the validator contract |
| Name a root accreditation body | does not exist | the same, executed on the trust registry |
| Authorise a manufacturer or issuer in the MOBI registry | `registryAuthority`, one key | an adapter contract holds `registryAuthority` and acts only on what the trust registry says |
| Emergency removal | does not exist | a lower quorum can suspend, a full quorum removes; both are events |

The MOBI registry needs no change for this: `transferRegistryAuthority` hands the role to the adapter once, after deployment. The registry's bytecode, and so its gas, stays what Phase 1 measured.

Quorum rules, a time lock, and what a minority can block are fixed in S3 and written into a charter template (§8).

### 6.3 Institutional trust: from the world to the chain
Three links, each checkable by a verifier.

| Link | Mechanism | Standard |
|---|---|---|
| Institution to chain identity | the institution publishes a `did:web` document on a domain it controls, naming its consortium `did:ethr`; the trust registry stores the `did:web`. A verifier checks both directions. An X.509 certificate chain is a second, optional binding | did:web; did:x509 (item P13 of the research-expansion plan) |
| Accreditation | a root body accredits a sector or jurisdiction body, which accredits issuers. Each step is a credential and an entry in `TrustRegistry`, scoped by credential type, MOBI role and jurisdiction | the EBSI model (§4.3) |
| Query | `isAuthorized(entity, action, resource, framework)` on chain, and the same question over HTTP | the Trust over IP registry query protocol shape (item P7) |

The verifier's trusted-issuer list is then filled from the registry at a named block, which closes the gap the code comment admits (G3). Recognition between two registries, for the cross-border case X9, is designed here and built only if the author asks.

### 6.4 The identity architectures on the chain
| Contract | Bytecode | Role | Note |
|---|---|---|---|
| `EthereumDIDRegistry` | Phase 1, unchanged | root identity | deployed at an address no public deployment has (see D52 below) |
| `MOBIVIDRegistryV2` | Phase 1, unchanged | vehicle profile | authority handed to the adapter |
| `CVINCombinedIdentity` | Phase 1, unchanged | the future-model slot, and the comparison point | its claim digest also omits the chain id; the same address rule applies |
| `ZkVinGate` and verifier | layer 5, unchanged | optional | its keys come from an insecure single-party setup; it is deployed for demonstration only |
| Governance, trust registry, adapter, checkpoint | new | §6.2, §6.3, §7 | written under the repository's contract rules: NatSpec, attack cells, mutation probes |

**D52 without changing upstream bytecode.** The signed digest binds the registry's address. If the consortium registry sits at an address that exists on no other chain, a signature made for it is useless elsewhere. The deployment rule is therefore: deploy from an account and nonce used on no public chain, record the address, and refuse to treat any other-chain registry at the same address as valid. S2 adds two attack cells: replay across two chains succeeds when the addresses are equal, and fails under the rule. The first cell would be the first executed evidence for D52, which the log marks "source-based, not executed".

**The adapter rule (ADR-0001, option B).** New code lives in a new top-level directory. No Phase 1 contract, script or result is edited. Where a Phase 1 file must learn about a second network (a Hardhat network entry, a resolver table), the change is a small step with its own regression gate.

### 6.5 Standards the chain's identities follow
| Layer | Standard | State now | Target |
|---|---|---|---|
| Identifier | W3C DID Core; `did:ethr` with the chain id in hex | built | unchanged; resolver gains a per-chain router and a registered network name |
| Account ids | CAIP-2 and CAIP-10 | built | unchanged |
| Resolution | DID Resolution, with an HTTP binding | library only | an HTTP endpoint on the gateway |
| Credential model | W3C VC Data Model 2.0 | built, self-scored | unchanged |
| Proof | a registered suite | thesis-defined suite, canonical JSON | one registered suite that supports secp256k1, chosen in S5 after reading the registry of suites at source; the old suite stays for the Phase 1 rows |
| Status | W3C Bitstring Status List | custom registry | built beside the old one (item P2); list off chain, its hash anchored on plane A each epoch (SOL-09, profile SL) |
| Trust | registry query protocol shape; accreditation credentials | none | §6.3 |
| Institutions | did:web, did:x509 | enum value only | §6.3 |
| Signatures on chain | EIP-712 for every new contract | raw digests in Phase 1 | new contracts only (item P1 stays a separate decision for the old ones) |
| Exchange protocols | OpenID for credential issuance and presentation | none | out of this plan's core; listed as stage S10 |

### 6.6 What never goes on chain
Every member reads every byte of the chain, and the client has no private transactions. So: no VIN, no owner identity, no credential content. Only salted commitments, hashes of status lists, registry entries about institutions, and the MOBI profile's existing salted hash and ciphertext. The lesson of defect D64, that an unsalted VIN hash reverses in seconds, is a deployment check in S2: the tool refuses a birth record whose salt is absent.

---

## 7. Reaching public networks

### 7.1 Bridge B1: by standard
| Step | Work |
|---|---|
| Read gateway | one node with read-only RPC methods exposed, rate-limited, behind TLS |
| Published network descriptor | chain id, registry addresses, gateway URL, genesis hash, in one signed JSON file |
| Independent witness | the reference JavaScript resolver, `ethr-did-resolver`, configured from the descriptor, resolves the same identities as the repository's Python resolver; the two documents are compared field by field |
| External suite | the W3C DID test suite re-run on documents resolved from the consortium chain (`docs/conformance/W3C_DID_TEST_SUITE.md` §13, with local signing) |

B1 gives interoperability with every verifier that works off chain, which is where the research puts verification anyway (H3). It trusts the gateway to tell the truth. B2 removes that.

### 7.2 Bridge B2: by checkpoint
| Piece | Design |
|---|---|
| `CheckpointAnchor`, on the public chain | stores (block number, block hash, state root) of the consortium chain at intervals. It accepts a checkpoint only with signatures from at least two thirds of the validator set it mirrors; a change of the set is itself a checkpointed, signed event |
| Relayer | any party; it holds no trust, since the contract checks the signatures |
| Proof of an identity fact | `eth_getProof` on a consortium node gives a Merkle proof of a storage slot (an owner, a registry entry, a status-list hash) against a checkpointed state root. A verifier checks it off chain, or a public contract checks it on chain |
| What it buys | a rewrite of consortium history before a checkpoint is detectable by anyone (SOL-03: "detectability, not prevention"). The entries after the last checkpoint stay open, the write-side twin of the verifier's k − 1 (F2 plan, E-F2-2) |
| Public target | a local Hardhat chain stands in for the public network until a funded Sepolia key exists (N-11, D-10). The stand-in is named as such in every result |

Whether QBFT's own commit seals can be checked directly by the public contract, instead of a separate signature over the checkpoint, is investigated in S7. The simpler signed-checkpoint form is the default because it does not depend on the header encoding.

### 7.3 What is deliberately not built
| Option | Why not now |
|---|---|
| A token or message bridge (CCIP, Cacti) | identity needs facts to be verifiable across chains, not assets to move. X9 mocks one; that stays a mock |
| Mirroring every identity onto a public chain | it puts the cost and the exposure of a public chain back |
| A rollup that settles the consortium chain publicly | a different system (SOL-04); the comparison is future work |

---

## 8. The consortium

### 8.1 Member classes for the reference network
| Class | Examples of the kind of body | Runs a validator | Role in the trust chain |
|---|---|---|---|
| Vehicle manufacturers | an OEM | yes | issuers of birth records; accredited by a regulator |
| Road and transport authorities | a licensing authority, a road operator | yes | issuers of registration and of roadside-unit credentials; accrediting body for their jurisdiction |
| Regulators and type-approval bodies | a transport regulator | yes | root accreditation body |
| Insurers and inspection | an insurer, an inspection network | yes | issuers in their roles |
| Standards and research | a standards consortium, a university | observer node | none; audit |

**Rule for the validator set.** No class holds a third or more of the validators. The repository's residual "correlated validator–issuer" row (SOL-02) is why: four validators run by one kind of party tolerate a fault on paper only.

### 8.2 What is simulated
Every institution in the build is fictional, with a `.example` domain and a generated key. The repository delivers the network, the contracts, the onboarding tool and a charter template. Onboarding a real body, and any agreement with one, is the author's work outside the repository.

### 8.3 The charter template
A document, not code: membership and exit, quorum for each power in §6.2, how fast each member must apply an allowlist change, key custody expectations, the checkpoint interval, what data may be written (§6.6), and how a dispute over a record is handled. It is written in S3 beside the contract that enforces the parts that can be enforced.

---

## 9. Stages

Each stage opens with a plan line in its after-action report and closes with its gate run by the orchestrator, not reported by a delegate (rule 1.3.7). New directory: `6_consortium-network/` (decision C-8).

| Stage | Work | Deliverables | Gate |
|---|---|---|---|
| **S0** Records and scaffold | record decision C-0; add the condition tag for a consortium chain to the register; pin the client and runtime with checksums; pick the chain id; directory skeleton; pre-registration skeleton | fetch script; `docs/consortium/` with this plan's children; decision rows | the fetch script fails on a wrong checksum (a probe shows it) |
| **S1** The network | genesis; four validators, one member node, one gateway; up, down, reset and status scripts; a `LedgerTarget` implementation | `network/`; health tests; CI job that brings the network up | blocks advance; all four validators sign; one validator stopped and blocks continue; two stopped and blocks stop; restart and blocks resume |
| **S2** The port | deploy the three identity contracts unchanged; Hardhat network entry; the portable test subset; the D52 cells; the salt check; lifecycle through the existing Python client | deploy scripts with stamped records; `consortium` suite | the portable suite passes on Besu and on M1 from the same files; gas per operation compared with M1 and reported, whatever it shows |
| **S3** Governance and trust | `ConsortiumGovernance`, `TrustRegistry`, the MOBI authority adapter, validator-set control; allowlist generator and drift check; charter template | contracts with NatSpec, attack cells and mutants | no single key can authorise an issuer, change a validator or move authority (each shown by a failing attack) |
| **S4** Institutions | did:web resolution; two-way binding; accreditation credentials; verifier filled from the registry; onboarding tool | resolver branch; `institutions/` fixtures | a credential from an unaccredited issuer is refused; one from an issuer whose accreditation was withdrawn is refused after the stated bound; a `did:web` that does not name the chain identity back is refused |
| **S5** Standards closure | status list; registered proof suite; resolver router and network name; DID suite re-run on consortium documents | VC-layer additions beside the old paths | the old suite's results are unmoved; the compliance checker's delta is recorded; the external suite result is recorded as it falls |
| **S6** Bridge B1 | gateway; network descriptor; reference-resolver witness | `gateway/`; witness test | two independent resolvers agree on every fixture identity, or each difference is listed |
| **S7** Bridge B2 | `CheckpointAnchor`; relayer; proof verifier off chain and on chain; rewrite and truncation tests | contracts, tool, tests | a checkpoint with fewer than two thirds of signatures is refused; a rewrite before a checkpoint is detected; a rewrite after it is not, and the test says so |
| **S8** End to end | one scenario through every plane: accreditation, birth, registration, transfer, a roadside-unit credential, off-chain verification with cached status, a revocation, and a public verifier using B1 then B2. The twelve lifecycle use cases through a `FEDERATED` provider | demo; provider | every step's verdict is computed; the negative path of each step fails as designed |
| **S9** Measurement of record | lock the pre-registration; clean-tree runs; register rows from #70; tables and figures from committed data | results; report | every pre-registered verdict reported as it fell |
| **S10** Later, by decision | multi-host deployment kit; key custody with a signer service or HSM; monitoring; OpenID exchange; registry federation (X9); a real Sepolia anchor | — | separate plans |

**Dependencies.** S1 before everything. S2 before S3. S3 before S4. S5 needs S2 only. S6 needs S5. S7 needs S1 only and can run beside S3 to S5. S8 needs all of S1 to S7.

**Order of sessions proposed.** One: S0 and S1. Two: S2. Three and four: S3 and S4. Five: S5 and S6. Six: S7. Seven: S8. Eight: S9.

---

## 10. Experiments to pre-register (draft; nothing is locked)

The thresholds are fixed in `docs/consortium/PREREGISTRATION.md` at the start of S9, before any run of record, with §5's trial values disclosed in it. Each inherits F2's wording where F2 already drafted it.

| ID | Question | Prediction to fix at lock | From |
|---|---|---|---|
| CN-1 | Is execution gas on the consortium chain the M1 gas? | every operation within the 100-gas tolerance; every non-zero difference a multiple of 12 | F2 E-F2-3, moved to this chain |
| CN-2 | What does a write cost in time? | median inclusion latency in a band around half the block period above the M1 figure | F2 E-F2-1(b) |
| CN-3 | When is a write final? | at inclusion, with no reorganisation observed across the run; stated as observed, not as proved | new |
| CN-4 | How many validators can stop? | with 4, one; with 7, two; the network stalls at one more and recovers on restart | §4.1 |
| CN-5 | What is the capacity without fees? | identity operations per second at a fixed block period and gas limit; reported, with the saturation point | SOL-02 "capacity constraint" |
| CN-6 | Does the lifecycle on this chain match the database comparison of #33? | the same sequence, four substrates in one run | F2 E-F2-1 |
| CN-7 | What does a checkpoint cost, and what window does it leave? | gas per checkpoint against validator count; exactly N − 1 entries open before the next | F2 E-F2-2 |
| CN-8 | How long does a withdrawn accreditation stay usable? | a bound in messages for a verifier that re-reads every k, as #46 | #46 |
| CN-9 | Do two independent resolvers agree? | field-by-field equality on the fixture set | S6 |
| CN-10 | Does D52 replay across two chains, and does the address rule stop it? | yes, and yes | G5 |

Latency is compared within a run only, with host and versions recorded (rule 1.1.7). Four nodes on one host share its clock and its disk; every latency figure carries that condition.

---

## 11. What changes in the threat model

`docs/THREAT_MODEL.md` trusts the chain outright (T1) and puts consensus out of scope. On a consortium chain that assumption has a number and an owner.

| Item | Phase 1 | Here |
|---|---|---|
| Chain integrity | assumed | holds while fewer than one third of validators are faulty; beyond that, a rewrite is detectable through B2, not prevented |
| Who can read | "all state public" | every member, and the public through the gateway for what the gateway serves |
| Who can write | anyone with gas | accounts on the allowlists; enforced per node, with the drift residual of §6.1 |
| Administrator compromise | one key ends the system (G2) | a quorum of institutions must be compromised |
| Ordering and censorship | not testable on one automining node | a proposer can order and can omit; rotation bounds omission to its turn. Stated; one test |
| Cross-chain replay | D52, source-based | live once B2 exists; closed by the address rule and tested |
| The gateway | none | a new party that can lie to B1 users and cannot lie to B2 users |
| Institutions | "issuer honesty at issuance" (T2) | unchanged: accreditation says who may speak, not that they speak truly. Chapter 6 already says zero knowledge "narrows what is disclosed, not whom one must trust" |

The edits to the threat model are made in S3, as additions, when the governance contract exists to refer to.

---

## 12. Rules this line of work keeps

- Commits are the author's, with no assistant trailer. Commit and push at each stage boundary, on one branch.
- No Phase 1 contract, result or thesis file is edited. A moved result is a defect of this work.
- Every producer is registered in `tools/run_identity/producers.json` from its first commit (ADR-0002). A run of record comes from a clean tree.
- No test is skipped. A test that cannot run on Besu lives in the M1 suite only, and the consortium suite's README lists it with the reason.
- Every new guard has a probe that fails on the broken version.
- A defect of the system under test goes in `docs/DEFECT_LOG.md` from D66.
- New canonical documents get a row in `docs/INDEX.md`. The scope change is SC-25, proposed in §13.
- The client binary is never committed. The fetch script, the version and both checksums are.

---

## 13. Decisions that are the author's

Each has a default the build proceeds on. Reply with ids and a word each.

| Id | Question | Default | If changed |
|---|---|---|---|
| **C-0** | Does the instruction of 2026-12-12 overturn P2-D9 and, for this line only, D-13's "documents only until the defence"? | **yes**, read from "this needs to planned and built". Recorded in the decision sheet with this plan | if no, the plan stays a document and S0 does not start |
| **C-1** | Where does this sit against the thesis? | outside the thesis text; future work and the substrate paper P7. The freeze stands | a scope amendment in the hub, as CAV-1 needs |
| **C-2** | The identity architectures | ERC-1056 as root, MOBI VID V2 as vehicle profile, CVIN-Combined in the future-model slot | swapping the profile to CVIN-Combined changes S2 and S3's adapter, about a session |
| **C-3** | Validator management | the validator contract, under governance | header voting is simpler and keeps the set out of contract reach; S3 shrinks |
| **C-4** | The public bridges | B1 and B2 | B1 alone drops S7 and CN-7 |
| **C-5** | The public target for B2 | a local stand-in until a funded Sepolia key exists; then Sepolia | a layer-2 test network instead; same contract |
| **C-6** | Name | "CVIN Consortium Network" in documents; no name is baked into contracts | a rename is a search and replace before S2 |
| **C-7** | Member classes and the "no class holds a third" rule | §8.1 | fixtures change; nothing else |
| **C-8** | Directory | `6_consortium-network/` at the top level, with `docs/consortium/` | `phase2/consortium/` under the existing plug-in layer |
| **C-9** | May new contracts use EIP-712 while Phase 1 contracts keep raw digests? | yes | the new contracts match Phase 1's style and inherit its replay surface |
| **C-10** | The client version | the newest release at S0, pinned; Java 25 fetched beside it | an older line that runs on Java 21 is one release family behind and still has the removals of §4.1 |

**Needs from the author, none of which blocks S0 to S6.** A funded Sepolia key and endpoint for C-5 (the standing N-11). The names of any real institutions to model the fixtures on, if fictional ones are not wanted. A dedicated host, or several, if latency figures are to mean more than "four nodes on one machine".

---

## 14. Risks

| Risk | Mitigation |
|---|---|
| The client removes or changes a feature again | one pinned release; the features used are consensus, allowlist files and standard RPC, the smallest surface available |
| Four nodes on one host flatter latency and hide network faults | every figure carries the condition; S10 holds the multi-host kit; CN-4 is a count, not a time |
| Per-node allowlists drift | generated from the chain, checked by a tool, and the drift case is a test |
| The governance contract becomes the new single point | quorum, time lock, and attack cells for each power; its own upgrade path is "deploy a new one by quorum", stated |
| Scope grows into a product | S10 is a list, not a commitment; each of its items needs its own plan |
| A registered proof suite for secp256k1 does not exist in the form assumed | S5 starts by reading the suite registry at source; if none fits, the deviation stays, is restated, and a second key type is proposed as a decision |
| QBFT refuses a fork M1 executes under | CN-1 reports the forks of both sides; the gas claim is made only for the fork both ran |
| Personal data reaches the chain through a fixture | the salt check; a scan of every transaction payload in the S8 demo for the fixture VINs |
| Parallel sessions collide on register rows | fetch before numbering; rows proposed as "P-#n" until merged |
| The work is read as onboarding real institutions | §8.2 is repeated in the README of the new directory and in every report |

---

## 15. Sources read for this plan

| Source | Used for | Read |
|---|---|---|
| Besu documentation, "Configure QBFT consensus", docs.besu-eth.org | consensus, validator contract mode, the one-third rule | in full |
| Besu documentation, "Add and remove validators without voting" | transitions as the recovery path | in part |
| Besu changelog, github.com/besu-eth/besu | removals by release | excerpt |
| LF Decentralized Trust, "Sunsetting Tessera and Simplifying Besu" | the reason for the removals | excerpt |
| permissionedblockchain.ca, "Besu (formerly Hyperledger Besu)", checked 2026-11-04 by its authors | orientation only; secondary | in full |
| `did:ethr` method specification, decentralized-identity/ethr-did-resolver | target systems, network syntax, CAIP-10 | relevant sections |
| EBSI hub, trust chains and trusted issuers | the accreditation model | excerpt |
| ISBE documentation, trust chain | adoption of the same model | excerpt |
| MOBI and Citopia pages | the federation claim | excerpt |
| Besu 26.11.3 release and its checksum; Adoptium Temurin 25 runtime and its checksum | the trial | — |

Sources marked excerpt are read in full at the stage that depends on them, and enter `SOURCES.md` only then.
