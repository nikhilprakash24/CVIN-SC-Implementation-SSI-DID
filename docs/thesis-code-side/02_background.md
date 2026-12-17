# Chapter 2 — Background and related work

*Citation keys in square brackets are those of `SOURCES.md` §7–§8 and the hub bibliography
`docs/thesis_bib/cvin_sc.bib`. A key is given once per paragraph. The frozen chapter 2 (`docs/thesis/chapter2-literature-review/`)
holds the full survey; this chapter keeps what Chapters 4 to 6 use.*

## 2.1 Self-sovereign identity and the W3C standards

### 2.1.1 Principles

Allen's 2016 essay [@allen2016path] named ten principles for an identity the subject controls: existence, control,
access, transparency, persistence, portability, interoperability, consent, minimisation and protection. Two of them,
consent and minimisation, are discharged only at presentation time, when the holder decides what to show; the hub's
derivation of a minimal interface makes that observation precise, and this thesis meets it in the implementation as
selective disclosure (§4.3) and, at the limit, as a zero-knowledge proof (§4.8). Persistence is discharged by the
anchor: an identifier that outlives any key beneath it.

### 2.1.2 DID Core and the VC Data Model

DID Core v1.0 [@sporny2022decentralized] defines an identifier, a resolution operation that returns a DID document
listing verification methods and services, and a method-specific set of create, read, update and deactivate
operations. The VC Data Model, v1.1 in 2022 and v2.0 in 2025 [@sporny2022verifiable; @sporny2025verifiable], defines
credentials and presentations, with a securing mechanism (Data Integrity proofs or JOSE/COSE), a `credentialStatus`
hook for revocation, and a `proof` whose canonicalisation is normally RDF dataset canonicalisation. Where this thesis
departs from those recommendations it says so and counts the departure as a failure (§5.5).

### 2.1.3 Selective disclosure

Three mechanisms let a holder reveal part of a credential. SD-JWT [@fett2025selective] salts each claim, puts the
digests in the signed credential and reveals claim–salt pairs at presentation; it is simple, unlinkable only across
different credentials, and verifiable with ordinary signature code. BBS+ signatures [@boneh2004short] and AnonCreds
CL signatures [@camenisch2004signature] give unlinkable multi-show presentations at the price of pairing-based or
RSA-group cryptography. Zero-knowledge proofs of arbitrary predicates, Groth16 [@groth2016size] among them, give the
most general statements at the price of a circuit and a trusted setup. This thesis implements the SD-JWT style in
its credential stack and Groth16 in its ZK tier, and measures both.

## 2.2 Nine blockchain identity substrates

The nine contracts of Chapter 4 realise six families of design, and the design determines the cost class before any
measurement is taken.

| Standard | Design | What "create an identity" means | Reference |
|---|---|---|---|
| ERC-1056 | Lightweight identity registry: owner, delegates and attributes as **events**; a `did:ethr` resolver rebuilds the document from the log | Nothing on-chain; an address is an identity. The first write is a key or attribute publication | [@braendgaard2018erc1056] |
| ERC-721 | Non-fungible token; one token per vehicle, metadata and history in storage | Mint by an authorised party | [@entriken2018erc721] |
| ERC-1155 | Multi-token; one contract issues many credential types; the birth credential can be made soulbound | Mint of a credential token | [@radomski2018erc1155] |
| LSP8 | LUKSO identifiable digital asset keyed by a `bytes32`, with a per-token data store | Mint keyed by `keccak256(VIN)` | [@lukso2020lsp8] |
| ERC-725 | Proxy account with a key manager (ERC-734 shape) and an `execute` | Deploy a per-identity contract | [@vogelsteller2017erc725] |
| ERC-725xy | Full 725X executor plus 725Y generic data store | Deploy a per-identity contract and set the VIN key | [@vogelsteller2017erc725] |
| ERC-735 | Claim holder: claims with issuer signatures, topics and schemes, stored on-chain | Deploy a per-vehicle claim holder | [@vogelsteller2017erc735] |
| ERC-4337 | Account abstraction: a smart account validated through an EntryPoint by UserOperations; guardians for recovery | Deploy an account (counterfactual in principle) | [@buterin2021erc4337] |
| CVIN-Combined | This thesis's hybrid: an ERC-1056-style event identity plus ERC-735-style on-chain claims under one owner gate | As ERC-1056: implicit; first write is a key publication | §4.2.9 |

Three cost classes are visible in the third column before a single transaction is sent: implicit creation (an event
write), minted creation (a token write), and deployed creation (a contract per identity). Chapter 5 confirms the
ordering and measures its size.

Prior measured comparisons are thin. Studies of `did:ethr` and uPort report per-operation gas in the tens of
thousands for a single standard; token-based identity work reports mint costs for ERC-721 alone; account-abstraction
work reports EntryPoint overheads in isolation. A search of the literature (recorded in `SOURCES.md` §8, coverage
note of 2026-12-04) found no work running one operation set across more than three of these standards, and none on a
vehicular workload. The claim is bounded by that search.

## 2.3 Vehicle identity and MOBI VID

MOBI's Vehicle Identity standard [@mobi2021vid; @mobi2024vid] specifies, in VID I, a ledger-anchored birth certificate
issued by the manufacturer and, in VID II, a lifecycle record of typed events (registration, inspection, maintenance,
recall, ownership transfer) with issuer roles and third-party attestations. It names the W3C DID and VC models as its
data layer and leaves the ledger and the identity contract to the implementer. That silence is the opening this thesis
works in: VID I and VID II are implemented once (§4.3.3) and mapped onto five backends (§5.3).

## 2.4 V2X security, SCMS and latency

### 2.4.1 The incumbent

IEEE 1609.2 [@ieee2022wave] defines the signed message format and the certificate profile for vehicular communication;
the SCMS [@brecht2018security] issues the pseudonym certificates, in batches, with linkage values that let cooperating
authorities revoke a misbehaving vehicle without any single party being able to track it. Messages are signed with
ECDSA on P-256; a receiver verifies the certificate chain on first contact and the message signature on every message.
SAE J2735 [@sae2024v2x] defines the message set: Basic Safety Messages at 10 Hz, Signal Phase and Timing from roadside
units, Signal Request and Status messages, and the platooning and manoeuvre-coordination messages the CAV suite uses.

### 2.4.2 Latency tiers

The literature places safety-message authentication below 100 ms end to end, with 10 to 20 ms as the acceptable share
of that for security processing [@krishnan2010v2v]. Cooperative operations (platoon joins, merge negotiation) sit in a
100 to 500 ms class, and administrative operations (registration, credential issuance, revocation) above it. Nothing a
ledger provides addresses the first class: the binding constraint there is per-message verification at the receiver,
and a consensus round trip on that path would add a cost it cannot repay. The identity layer this thesis measures is
therefore placed at the second and third tiers, and its appearance in the first tier (§5.4) is a stress test of the
verification step, not a proposal to put a ledger there.

### 2.4.3 Revocation freshness

A verifier that caches a sender's identity and credential to meet the message budget accepts a revoked sender until
it re-checks. The interval between the revocation decision and the first refusal is a sum of terms: issuer decision,
registry write, chain inclusion, cache lifetime, poll interval, message interval. Only two of them are the verifier's
to choose, and both are deployment parameters. The thesis measures the cache lifetime's price in milliseconds
(§5.4.2), its exposure in messages (§5.4.1, I3) and its physical effect in a platoon and at a signal (§5.4.3).

## 2.5 Zero-knowledge proofs and anonymous credentials

A zero-knowledge proof lets a prover convince a verifier that a statement about a secret holds without revealing the
secret. Sigma protocols (Schnorr, Pedersen commitments, Chaum–Pedersen equality, CDS disjunctions) give interactive
proofs of knowledge over a group and become non-interactive with the Fiat–Shamir transform; they are small, fast and
need no setup, and they prove algebraic statements only. SNARKs such as Groth16 [@groth2016size] prove arbitrary
arithmetic circuits with a constant-size proof and a verifier cheap enough to run on-chain, at the cost of a per-circuit
trusted setup. circom [@bellesmunoz2023circom] and snarkjs [@iden3snarkjs] are the toolchain used here. Anonymous
credential schemes (AnonCreds, BBS+) are the credential-shaped application of the same ideas. The predicate-narrowing
or "twenty questions" attack, in which a verifier learns a secret by asking many predicates about it, is the privacy
risk a custodian of such proofs must bound (§4.8.4).

## 2.6 Agent identity and delegation

Autonomous software agents that transact for a principal present the same interface requirements as a vehicle: be
identifiable, hold and present attestations of what they may do, be delegated to and revoked, and leave a record.
Interaction protocols [@google2025a2a; @anthropic2025model] and the Draft ERC-8004 agent registries [@derossi2025erc8004]
make the requirement concrete. Delegation hierarchies for agents holding DIDs [@rodriguezgarzon2026agents] have the
shape of the owner–delegate–attester chain this thesis uses for vehicles. The Steward (§4.8.4) is an agent in exactly
that position: it holds a delegation credential from the vehicle's owner and acts for it under a bounded policy.

## 2.7 Identity-dependent transactions

A transaction is identity-dependent when its effect depends on a check of who the sender is, what it is authorised to
do, whether that authorisation stands, or whether it knows a secret. The frozen chapter 6 §6.8 develops a taxonomy of
26 such gates; this repository exercises four of them on-chain: authentication (owner and delegate checks),
authorisation (issuer roles), status (revocation and freshness) and knowledge (the ZK gate). The taxonomy is the frame
for §6.5.

## 2.8 The gap

Measured, same-task comparisons of blockchain identity standards stop at two or three standards and never carry a
vehicular workload. The V2X literature measures PKI in the message path and does not place a DID-based credential
there. MOBI VID has not been realised on more than one backend with the fidelity of each mapping recorded. The cost of
revocation freshness is argued, not measured. Zero-knowledge vehicle identity has been proposed and not costed at
registration, session and message time on one stack, and the agent that would operate it has not been built and
attacked. Chapters 4 and 5 fill each of these in turn, and Chapter 6 says what the filling shows.
