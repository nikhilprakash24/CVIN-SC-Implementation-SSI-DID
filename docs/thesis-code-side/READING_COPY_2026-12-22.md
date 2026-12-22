# Reading copy — implementation-side thesis draft — 2026-12-22

Assembled by `tools/thesis_code_side/make_reading_copy.py` from `docs/thesis-code-side/` as committed; not a source file.
Edit the parts, not this copy. Content blocks with status *drafted* are inlined after Appendix B; the rest are listed.

## Contents and word counts

| Part | Words |
|---|---|
| `00_front_matter.md` | 1,160 |
| `01_introduction.md` | 1,814 |
| `02_background.md` | 1,631 |
| `03_methodology.md` | 2,166 |
| `04_implementation.md` | 3,186 |
| `05_results.md` | 4,650 |
| `06_discussion.md` | 2,294 |
| `07_conclusion.md` | 1,311 |
| `A_artifact_map_and_reproduction.md` | 611 |
| `B_number_register.md` | 1,196 |
| `content-blocks/CB-01-ALT-1-the-thesis-as-one-table.md` | 625 |
| `content-blocks/CB-02-ALT-1-where-the-state-lives.md` | 780 |
| `content-blocks/CB-03-ALT-1-what-the-rules-caught.md` | 1,028 |
| `content-blocks/CB-03-ALT-2-threats-as-a-matrix.md` | 991 |
| `content-blocks/CB-04-1-contracts-walkthrough.md` | 7,431 |
| `content-blocks/CB-04-ALT-1-what-the-tests-prove.md` | 824 |
| `content-blocks/CB-05-1-cav-per-scenario.md` | 2,742 |
| `content-blocks/CB-05-2-recheck-sweep.md` | 1,152 |
| `content-blocks/CB-05-ALT-1-verdict-ledger.md` | 1,025 |
| `content-blocks/CB-06-1-asymmetry-tables.md` | 3,289 |
| `content-blocks/CB-06-ALT-1-decision-matrix.md` | 561 |
| `content-blocks/CB-06-ALT-2-from-the-road-inward.md` | 936 |
| `content-blocks/CB-07-ALT-1-decision-guide.md` | 1,246 |
| `content-blocks/CB-07-ALT-2-position-statement.md` | 761 |
| `content-blocks/CB-APP-C-gas-tables.md` | 1,755 |
| `content-blocks/CB-APP-D-security-and-v2v.md` | 7,533 |
| `content-blocks/CB-APP-F-preregistrations.md` | 12,427 |
| `content-blocks/CB-APP-G-defect-log.md` | 4,809 |
| `content-blocks/CB-APP-H-glossary.md` | 1,264 |
| `content-blocks/CB-APP-I-figure-atlas.md` | 4,116 |
| `content-blocks/CB-DEF-1-examiner-questions.md` | 1,525 |
| `content-blocks/CB-MN-1-twelve-gas.md` | 251 |
| `content-blocks/CB-PAPER-1-nine-standards.md` | 1,625 |
| `content-blocks/CB-PAPER-2-cav-headroom.md` | 1,424 |
| `content-blocks/CB-TALK-1-ten-minutes.md` | 985 |
| **Total** | **81,124** |

## Content blocks not inlined

| Block | Kind | Status | Author slots | Extends |
|---|---|---|---|---|
| `CB-05-2-re-composed-scenarios.md` | continued | stub | 2 | Ch. 5 (new section after §5.4) |
| `CB-06-2-re-composition-findings.md` | continued | stub | 1 | Ch. 6 (new section: what composition reveals) |
| `CB-APP-G-re-results-index.md` | appendix | stub | 0 | App. A |
| `CB-AUTH-1-contributions-in-own-words.md` | author-input | open | 3 | Ch. 1 §1.3–1.4 |
| `CB-AUTH-2-cvin-2020-lineage.md` | author-input | open | 2 | Ch. 1 §1.1, Ch. 2 §2.3 |
| `CB-AUTH-3-attribution-statement.md` | author-input | open | 1 | 00_front_matter.md |
| `CB-AUTH-4-re-scope-and-hypotheses.md` | author-input | open | 3 | Ch. 1 §1.3 (research questions), Ch. 3 (pre-registrations) |
| `CB-PAPER-3-re-unlinkable-tolling.md` | paper-cut | stub | 1 | Ch. 5, Ch. 6 |
| `CB-PAPER-4-re-zk-ubi.md` | paper-cut | stub | 1 | Ch. 7 future work |
| `CB-PAPER-5-re-split-brain-revocation.md` | paper-cut | stub | 1 | Ch. 6 |


<!-- ===== 00_front_matter.md ===== -->

# Comparative Analysis of Self-Sovereign Identity Systems for Connected and Autonomous Vehicles

## An implementation-side account

**Nikhil Prakash**
Master of Applied Science, Electrical and Computer Engineering
The University of British Columbia, Vancouver
Blockchain Interdisciplinary Research Cluster

*Draft of 2026-12-11, written from the repository `nikhilprakash24/CVIN-SC-Implementation-SSI-DID` at commit
`172a99b` (the default branch of 2026-12-11). Every number in this document is taken from a committed result file and carries the row of the claim
register (`docs/MEASUREMENT_CONDITIONS.md`, cited as `#n`) or the file that holds it. Appendix B lists them all.*

---

## Abstract

Connected and autonomous vehicles exchange safety messages that a receiver acts on without knowing the sender, and
they live for one to two decades across owners, jurisdictions and service providers. The incumbent vehicular security
architecture, IEEE 1609.2 certificates issued by a Security Credential Management System, authenticates the messages
and protects the driver's privacy with short-lived pseudonyms. By design it does not keep a persistent, holder-controlled
record of who a vehicle is, what it has been authorised to do, and whether that authorisation has been withdrawn.
Self-sovereign identity, anchored on a blockchain and expressed in the W3C Decentralized Identifier and Verifiable
Credential models, is the candidate for that record. Several Ethereum identity standards could carry it, and nobody had
compared them on one task.

This thesis builds nine blockchain identity contracts (ERC-1056, ERC-721, ERC-725, ERC-725xy, ERC-735, ERC-1155,
ERC-4337, LSP8 and a hybrid of ERC-1056 and ERC-735 designed here) plus a purpose-built registry for the Mobility Open
Blockchain Initiative's Vehicle Identity standard, and runs an identical set of vehicle-identity operations on each. On
top of them it builds a W3C layer (a resolver for four DID methods, a credential issuer, holder and six-stage offline
verifier), a connected-vehicle testbed with twelve lifecycle use cases and a V2V message path with identity verification
in it, an executable security suite, a scaling and lifetime cost model, a zero-knowledge VIN privacy tier operated by a
bounded custodian agent, and, after the main work closed, a six-scenario suite on real SUMO traffic.

Gas is exact and deterministic: byte-identical across thirty fresh-network runs. Creating an identity spans 33.7×,
from 52,216 gas (the hybrid, a first key write on an implicit identity) to 1,757,893 gas (ERC-735, a per-vehicle
contract deployment), and account-abstraction indirection costs a fixed 46,830 gas per operation. Over a modelled
fifteen-year life the ordering reverses in favour of the event-log standard, at 1,450,146 gas against 11,692,104 for the
claim holder. Verifying a pre-issued credential in the V2V receive path costs 0.142 ms per warm message
[0.141, 0.143] over thirty seeded runs, against 0.090 ms for the PKI baseline; 1,650,318 verifications ran and all 210
injected attacks were rejected. On real SUMO traffic the identity path takes at most 7.3 % of any application's latency
budget and 5,438,171 forged, replayed or unauthorised messages were refused. The W3C layer scores 94.3 % on the
thesis's own executable checker and 335 of 336 tests on the external DID test suite, a structural score that shows
expressibility, not certified conformance. Of 43 applicable attack scenarios, 43 are defended, and one defect the
analysis found, an unverified attestation signature in the MOBI registry, was fixed at a measured cost. The
zero-knowledge VIN proof verifies in 18.42 ms and admits on-chain for 301,660 gas; six of seven pre-registered
expectations for it pass and the custodian's service level fails as pre-registered.

The thesis's six pre-stated hypotheses fall as follows: H1 supported for creation and not supported for update;
H2 supported in the structural sense only; H3 supported at the verification-step scope; H4 supported with a fidelity
gradient; H5 supported in its first half and not supported in its second under a six-criterion dominance analysis;
H6 partly supported. The recommendation that follows is stated in terms of three design axes rather than a ranking:
the creation class a deployment can afford, the veracity model its verifiers can run, and one signature scheme across
every contract a vehicle will meet.

---

## Lay summary

A car that drives itself has to trust messages from cars it has never met, and it has to carry a record of who owns
it, who inspected it and who recalled it for twenty years. Today's road-safety certificates do the first job well and
deliberately do not do the second. This thesis asks whether a blockchain identity can do the second job without
getting in the way of the first, and which of nine ways of building one works best. It builds all nine, measures what
each costs and resists, puts them into simulated traffic, and finds that the cheapest to create is not the cheapest to
live with, that checking a credential takes a seventh of a millisecond, that every attack it tried was refused, and that
hiding the vehicle's serial number with a zero-knowledge proof works at registration but not for every message.

---

## Conventions

- **Condition tags.** Every measurement carries the condition it was taken under: **M0** in-process Python, no chain;
  **M1** Hardhat local network, exact `receipt.gasUsed`; **M1-H** the metrics harness (seed 42, fixed dataset);
  **M1-H/HTTP** the same over HTTP JSON-RPC; **M2** public testnet (Sepolia; prepared, never run); **Sim** seeded
  simulation; **E** estimate. Status letters: **V** verified, **E** estimate, **S** superseded, **U** unverified.
  Only rows of status V enter this text as results.
- **Gas** is reported in gas units, never in currency. Its N is a determinism check, not a confidence interval.
- **Latency** is reported as the median of per-run medians with a 95 % bootstrap interval, compared only within a run
  and a host, with the host recorded.
- **Verbs are claims.** "Defended" means the attack reverted with the documented reason. "Compliant" is not used;
  "scores on the checker" is.
- **Standards names.** The nine contracts are called by their ERC or LSP number and "CVIN-Combined". MOBI VID V2 is an
  application profile, not a tenth standard. The hub's canonical option numbers (O1, O3, O18 and so on) are given once
  in Appendix B for cross-reference and not used in the text.
- **Lineage.** Everything measured here is what the hub calls Lineage B: the applied vehicular system. Nothing here is
  compared cell by cell with the hub's sandbox (Lineage A), which uses different contracts and a different compiler
  pipeline.

---

## Attribution

The research direction, the research questions and hypotheses, the choice of standards, the design of the hybrid and
of the experiments, and every ruling recorded in the repository are the author's. AI development tooling was used,
under the author's direction, to implement the author's designs, run the experiments, collect the data and draft
documentation and prose for the author's review; it originated none of the research contributions and held no
authority over any gate. This draft is such a drafting pass. Per the repository's integrity rule, no tool identifier
appears in any repository artifact, and every paragraph here is to be rewritten or confirmed by the author before
submission. The UBC disclosure of AI use is the author's to write.

<!-- ===== 01_introduction.md ===== -->

# Chapter 1 — Introduction

## 1.1 Motivation

### 1.1.1 Two jobs, one object

A connected vehicle broadcasts a Basic Safety Message about ten times a second: position, heading, speed, brake
state. A receiver may brake on it. The value of the exchange rests on the receiver trusting that the sender is a
vehicle entitled to send it, and the incumbent answer is the Security Credential Management System (SCMS): a public-key
infrastructure that issues IEEE 1609.2 pseudonym certificates, short-lived and changed often so that an observer of the
channel cannot stitch a vehicle's messages into a track. It does that job inside the latency budget the messages
require, and it does it without giving any roadside operator the means to follow a driver.

The property that protects the driver forecloses a second job. A vehicle is also a thing that is manufactured,
sold, registered, inspected, recalled, resold, repaired and scrapped, over one to two decades and across owners,
jurisdictions and service providers. Each of those events is an assertion by some party about the vehicle, and each
may later have to be checked: did the inspector who signed this certificate hold a licence at the time; was the recall
acted on before the resale; who authorised this charging session; has that authorisation been withdrawn. A pseudonym
scheme that permitted such attribution would not provide the unlinkability it exists for. The two jobs are discharged
by different mechanisms at different timescales, and the second has no standard mechanism today. The Mobility Open
Blockchain Initiative (MOBI) has written down what the record should contain, as a Vehicle Identity (VID) birth
certificate and lifecycle record, and has been deliberately silent on which identity substrate should carry it.

### 1.1.2 Self-sovereign identity as the candidate

Self-sovereign identity (SSI), in the model Allen set out and the W3C has standardised as Decentralized Identifiers
(DIDs) and Verifiable Credentials (VCs), anchors an identifier in a registry no single party administers, keeps the
credentials about a subject with the subject, and lets the subject decide what to disclose at the moment of disclosure.
Persistence becomes a property of the anchor; consent becomes a property of the presentation. Those are the two
properties the second job needs. A blockchain is one kind of registry that can supply the anchor, and the Ethereum
ecosystem has produced a register of identity standards that could carry a vehicle's DID: an event-log registry
(ERC-1056), tokens (ERC-721, ERC-1155, LSP8), key and claim holders (ERC-725, ERC-735), and smart accounts (ERC-4337).
Each was written for its own purpose. None was written for a vehicle, and none had been compared with the others on
a vehicle's operations.

### 1.1.3 Four constraints

Four constraints act on a vehicular identity layer at once and make it a distinct problem rather than an application
of general identity technology.

- **Cost.** Every on-chain write consumes gas. A design that anchors identity or lifecycle events on a ledger is viable
  at fleet scale only if its per-operation cost is modest, and a vehicle generates such events for twenty years.
- **Latency.** Any check performed at message time must fit inside the safety-message budget. That excludes a ledger
  read on the hot path and favours credentials that verify offline against cached state, which in turn makes revocation
  freshness a design parameter.
- **Privacy.** The Vehicle Identification Number (VIN) is the vehicle's most sensitive datum. A layer that writes it to a
  ledger in plaintext, or ties one persistent identifier to every broadcast, builds a surveillance surface.
- **Security.** The V2X adversary injects traffic: Sybil identities, impersonation, replay, credential forgery. A vehicle
  identity must also survive key compromise and recovery over its life.

### 1.1.4 Why build everything

A specification can say what an identity layer must do. Only an implementation says what it costs, where it leaks,
which attacks it refuses and how long its checks take. This thesis therefore builds the whole stack: nine contracts
and an application profile, a W3C resolution and credential layer over them, a testbed that puts them under a
connected-vehicle workload, the measurement harness that prices them, a zero-knowledge privacy tier, and a custodian
agent that operates it. The code is the primary artifact; the chapters that follow report what it does.

## 1.2 The problem and the gap

The building blocks exist and are fragmented. Each candidate standard is assessed on its own terms in its own
ecosystem. The industry specification fixes the content of a vehicle identity, not its substrate, and quantifies
nothing. A practitioner asking which standard should root a vehicle's identity, how much a lifetime of events will
cost, whether a credential check fits beside a safety message, and what happens when a key is stolen, finds
specifications and demonstrations and no controlled comparison. Chapter 2 positions this against the literature; the
short form is that measured, same-task comparisons of blockchain identity standards exist for two or three standards
and no vehicular workload, and that the V2X literature measures PKI, not SSI, in the message path.

## 1.3 Research questions and hypotheses

The thesis asks five questions. The labels are this repository's; the hub's unified thesis re-labels them as
sub-questions of its own RQ2 and RQ3 (Appendix B gives the mapping).

- **RQ1 — Performance.** How do the nine standards compare on gas cost, and on the storage and read-path cost that
  follows from it, when executing an identical set of vehicle-identity operations?
- **RQ2 — Security.** Which architecture best resists the V2X threat model (Sybil, impersonation, replay, credential
  forgery, privacy leakage), and how do the standards differ on key compromise and recovery?
- **RQ3 — W3C conformance.** Can blockchain-rooted identities be lifted to DID Core v1.0 and VC Data Model v2.0 through
  a resolution and issuance layer, and where do structural mismatches remain?
- **RQ4 — Real-time feasibility.** Can credential verification fit inside the latency envelope of safety-critical V2V
  applications, and what does the freshness of revocation cost there?
- **RQ5 — Zero-knowledge privacy and its operation** (extension, adopted 2026-10-22). Can zero-knowledge proofs
  provide the VIN privacy tier within the budgets of RQ1 and RQ4, and what does operating them safely require?

Three scaling sub-questions extend RQ1: whether cost degrades with history (RQ-S1), what a vehicle lifetime costs
(RQ-S2), and whether verification scales with credential richness and traffic density (RQ-S3). Six hypotheses were
written before the measurements:

| | Hypothesis | Tested in |
|---|---|---|
| H1 | Minimal-state standards (ERC-1056) are at least 10× cheaper than rich-state standards (ERC-725, ERC-735) for identity creation and update | §5.2 |
| H2 | At least 90 % aggregate W3C compliance is reachable through a resolution and issuance layer | §5.5 |
| H3 | Off-chain verification of pre-issued credentials meets the V2V budget; designs needing an on-chain read at message time do not | §5.4 |
| H4 | MOBI VID is realisable across backends: most economically on event-log standards, most faithfully on claim-based ones, with the hybrid best on fidelity per gas | §5.3 |
| H5 | No single standard dominates; standards sit on a security–performance frontier and a hybrid sits on it | §5.6, §6.1 |
| H6 | ZK vehicle identity is feasible at registration and session time but not per message, and safe operation needs a bounded custodian (Z-E1 to Z-E7) | §5.10 |

They are reported in Chapter 7 as they fell, with the verbs supported, partly supported and not supported. H1 falls in
two halves and the halves fall differently.

## 1.4 Contributions

1. **A nine-standard, same-task implementation and measurement.** Nine identity contracts and a MOBI VID V2 registry,
   each a clean representative implementation of its standard, run on one operation set with exact, byte-identical gas
   (§4.2, §5.2). The thesis's own hybrid, CVIN-Combined, joins an event-log identity to on-chain claims under one owner
   gate.
2. **A W3C layer over on-chain identity.** A four-method DID resolver and a VC 2.0 stack with issuer, holder wallet,
   selective disclosure, revocation and a six-stage offline verifier, scored by an executable checker (§4.3, §5.5).
3. **Identity verification in the V2V message path.** A simulated receive path with real cryptography, an IEEE
   1609.2-style PKI baseline, attack injection and thirty seeded runs (§4.4, §5.4); infrastructure messaging with
   pre-registered checks (§5.4.1); and, after the main work, six connected-vehicle applications on real SUMO traffic
   with pre-registered thresholds (§5.4.3).
4. **A found-and-fixed attestation defect** in the MOBI registry, with its gas cost before and after (§5.6), and a
   defect log of 81 entries found by the verification passes, the demos and the audits.
5. **MOBI VID on five backends** with recorded fidelity, and the hybrid as the cheapest full-fidelity backend on the
   fidelity-per-gas plane and dominated on a six-criterion plane (§5.3, §6.1).
6. **A scaling and lifetime cost model** that reverses the creation ranking (§5.9).
7. **A zero-knowledge VIN tier** (circuit, on-chain gate, sigma-protocol library) and **the Steward**, a bounded
   custodian agent, evaluated against seven pre-registered expectations (§4.8, §5.10).
8. **A re-runnable testbed** in which every reported number is tied to a committed artifact, a command and a claim
   register row with a status (Appendix A).

## 1.5 Scope and the boundaries of the evidence

- **Simulation boundary.** The cryptography in every latency figure is real. Mobility is simulated: a mock model in
  the V2V campaign of record and real SUMO traffic in the CAV suite. The radio, medium access and network stack are
  excluded everywhere, so every latency is the identity cost alone and a lower bound on end-to-end latency.
- **Chain boundary.** Gas is measured on an in-process Hardhat network. Gas is EVM-defined and would be the same on
  any EVM chain with the same rules; the public-testnet witness run (M2, Sepolia) is prepared and was not executed.
- **Minimal implementations.** The ERC-4337 EntryPoint and the LSP8 contract are feature-minimal research
  implementations; their gas is a lower bound on a full one.
- **Structural conformance.** The W3C score is produced by a checker that inspects documents the code itself emits.
  It measures expressibility, not third-party certification.
- **Key custody and setup.** The VIN cipher's key distribution is out of scope, and the zero-knowledge trusted setup
  uses fixed entropy, so the ZK figures are performance characterisation with no soundness claim.
- **Freeze.** The thesis text of record was frozen on 2026-10-30. This draft reports work that landed after it
  (the CAV suite, register rows #63–#68) and says so where it does.

## 1.6 Organisation

Chapter 2 gives the background and the gap. Chapter 3 fixes the method: conditions, operation set, how gas, latency,
security and conformance are measured, and the pre-registrations. Chapter 4 describes the system as built, layer by
layer. Chapter 5 reports every result by research question. Chapter 6 reads them. Chapter 7 answers the questions,
reports the hypotheses as they fell, and lists limitations and future work. Appendix A maps every number to its file
and command; Appendix B lists every number with its register row.

<!-- ===== 02_background.md ===== -->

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

<!-- ===== 03_methodology.md ===== -->

# Chapter 3 — Methodology

The method is the part of this thesis that was fixed before the numbers were seen, and the part that the repository
enforces mechanically. This chapter states the conditions a number must meet to appear in Chapter 5, the operation set
that makes nine different standards comparable, how each quantity is measured, which experiments were pre-registered,
and the threats to validity the design accepts.

## 3.1 Design

The study is a controlled comparison with a built system as its instrument. Five thrusts run in parallel and meet in
the results chapter: the on-chain comparison (T1), the W3C layer (T2), the connected-vehicle testbed (T3), industry
alignment with MOBI VID (T4) and the measurement framework that turns the others into tables (T5). The zero-knowledge
extension is a sixth body of work with its own pre-registration (§3.9), and the CAV scenario suite a seventh (§3.10),
both added after the first five were measured.

Every result is one of three kinds, and the text says which:

- **Measured.** A number read from a committed result file produced by a committed script on a clean tree.
- **Modelled.** A number computed from measured inputs under a stated assumption, such as the fifteen-year lifetime
  profile. Its assumption is stated beside it.
- **Reasoned.** A property read from source code, marked with an asterisk in the matrices, where a revert test cannot
  express it.

## 3.2 Conditions and the claim register

A number enters a chapter only with a row in `docs/MEASUREMENT_CONDITIONS.md` of status **V**. The row records the
claim, where it is used, its condition tag, the script and result file, the commit, and its status history. Rows are
never edited to a new value; a changed result gets a new value and the old one is kept as **S** (superseded) with the
reason. The register has 68 rows at the time of writing; its §5.D lists every superseded number so that a reader who
meets an old figure in an earlier document can see what replaced it.

| Tag | Condition | Used for |
|---|---|---|
| M0 | In-process Python, no chain | Cryptographic timings, checker, ZK proving and verification |
| M1 | Hardhat local network, in-process, automine, exact `receipt.gasUsed` | Gas of every contract operation |
| M1-H | The metrics harness: seed 42, fixed 1,100-VIN dataset, fresh accounts, `debug_traceTransaction` | Per-op gas, storage footprint, read-path cost, lifecycle, scale, throughput |
| M1-H/HTTP | The harness over HTTP JSON-RPC to a separate node | Showing the gas is identical off-process |
| M2 | Public testnet (Sepolia) | Prepared (`validate_sepolia.js`); never run |
| Sim | Seeded simulation, mock or SUMO mobility | V2V, V2I, CAV scenarios, narrowing attack |
| E | Estimate | Hand-operation times, extrapolations; never a result |

Three rules follow from the toolchain. Gas is EVM-defined but the node is not version-free: an unpinned install moved
two ERC-721 cells by 12 and 25 gas (register §5.E), so a run of record is valid only from `npm ci` and `meta.json`
records the Hardhat and Node versions. A run is stamped with the tree hashes of the measured code
(`benchmarks`, `contracts`, `hardhat.config.js`, `package-lock.json`), so a rebase that rewrites the commit does not
invalidate it (§5.F). And a run with a dirty producing tree is discarded, and the discard is written down.

## 3.3 The identical operation set

Nine standards are comparable only on operations every one of them can perform. Six were chosen, and every contract
received an adapter that maps its native primitive onto each:

| Operation | What it is for a vehicle | ERC-1056 primitive | Token primitive | Account primitive |
|---|---|---|---|---|
| Deploy | Put the registry or factory on-chain | registry deploy | collection deploy | EntryPoint or factory deploy |
| Create identity | Bring a vehicle identity into existence | first `setAttribute` on a bare address (identity is implicit) | `mint` | account deployment |
| Update attribute | Change a key or a datum | `setAttribute` | metadata or data-key write | key or data write |
| Add delegate or claim | Authorise a party or record an attestation | `addDelegate` | authorise issuer, add credential | add key or claim |
| Revoke | Withdraw a delegate, claim or identity | `revokeDelegate` | burn or status flag | remove key or claim |
| Transfer | Change the controlling owner | `changeOwner` | `transferFrom` | change owner key |

Where a standard has no such operation the cell is "—" and is never filled with an approximation. The create column
needs a caveat the tables carry as a dagger: on ERC-1056 and CVIN-Combined an identity exists without a transaction,
and the measured write is the first key publication, so that cell compares a key write with a mint or a deployment.
The metrics harness (§3.4.2) widens the set to a canonical lifecycle of 17 MOBI VID events and a set of read
operations, and the basic digital-identity set (#53–#54) adds presentation anchoring and signed execution.

## 3.4 Gas

### 3.4.1 Point benchmark (M1)

`benchmark_gas.js` deploys each contract on a fresh in-process Hardhat network (solc 0.8.24, optimizer 200 runs,
viaIR, EVM cancun, OpenZeppelin 5.0.2, chainId 31337), executes the six operations with fixed inputs, and records
`receipt.gasUsed`. The whole script is repeated thirty times on fresh networks. Gas is deterministic for fixed calldata
and pre-state, so the thirty repetitions are a determinism check, reported as σ = 0, not a sample. Continuous
integration re-runs the benchmark and fails if a value differs from the committed `gas_benchmark.json`.

### 3.4.2 The metrics harness (M1-H)

The harness (`1_blockchain-identity/benchmarks/`) is the second, broader instrument. For each of ten columns (the nine
standards with ERC-1056 in pure and wrapper mode) it runs a per-operation table (L1, "crud"), the 17-event MOBI VID
lifecycle (L2), read-path resolution against history (L3), population scaling to 1,000 identities (L6), batches and a
throughput burst. For every transaction it traces the execution and records `gasExecution` net of calldata and
refunds, SSTORE and SLOAD counts, zero-to-non-zero SSTOREs (a cold-slot count, not net state), and log bytes. For
every read it records JSON-RPC calls and bytes. Crud cells are quoted as the mode over 1 + 5 + 30 iterations with the
range in `gasUsedRange`; 27 of 110 cells vary by multiples of 12 gas through calldata zero bytes in generated
addresses, and `docs/testing/GAS_CHARTER.md` classifies every one. Random inputs are declared and seeded
(`CVIN_SEED`), so a second run reproduces the table byte for byte; a run on commit `59405ff` was reproduced on three
later commits.

### 3.4.3 What is never done with gas

Gas is never converted to currency in a result; `costUSD` exists in the harness output as an illustration with its
parameters printed and is not cited. Gas from different compiler settings is never put in one table. Gas from the
point benchmark, the harness and the testbed's own registry are three different fixtures (different accounts, cold
and warm slots, different VIN strings) and are reported in separate tables with the fixture named.

## 3.5 Latency

Latency is wall-clock on the measuring host, and the host, Python and library versions are recorded with every figure
(`docs/testing/LATENCY_CHARTER.md`). Rules:

- Statistics are taken over per-run medians: thirty seeded runs, each an independent subprocess, and the result is
  the median of the thirty run medians with a 95 % bootstrap percentile interval of that median.
- Latency is compared only within a run or a session on one host. A comparison across hosts is not made; the CAV
  suite's amendment A1 re-ran two arms rather than compare across a container change.
- A count is reported as a count. A bound of k − 1 messages is not converted to a time unless the time was measured.
- Timings taken with stage timers switched on are inflated and quoted as proportions only.
- Harness transaction latency (send to receipt in-process) is descriptive only: it has no propagation or consensus in
  it and is not compared across runs.

## 3.6 Security: two lenses

An executable suite (`test/L2-identity-system/security/`) fires 54 adversarial scenarios at deployed contracts. Each
scenario asserts that the attacking transaction reverts **with the documented expected reason** (the strict harness of
review 02) and runs a differential control showing that the authorised operation succeeds; 11 scenarios are not
applicable to the standard they target and are recorded as such. The suite is part of continuous integration, so a
regression is a failing build. A threat matrix complements it with properties a revert test cannot express (Sybil
economics, recovery availability, on-chain personal-data leakage); cells reasoned from source are marked with an
asterisk. The threat model (`docs/THREAT_MODEL.md`) names the adversary's capabilities: inject and replay traffic,
hold valid keys of other vehicles, create unlimited addresses, read the chain, and compromise a vehicle's owner key.

## 3.7 W3C conformance

An executable checker (`cv2x-testbed/scripts/w3c_compliance_checker.py`) runs 44 checks against the resolver and the
credential stack: positive checks that emitted documents carry the required structure and negative checks that forged,
tampered, expired and unsupported inputs are rejected. The score is PASS + 0.5 × PARTIAL over the executed checks; ten
qualitative SSI-principle items are assessed in prose and excluded. The gate was fixed at 90 % before the layer was
built, and continuous integration fails below 94.0 %. The external W3C DID test suite was run against the resolver's
output as a second instrument.

## 3.8 MOBI VID across backends

`mobi_vid_backend_sweep.js` maps three MOBI VID operations (birth attestation, lifecycle event, third-party attestation)
onto the unmodified contracts of five backends through their native primitives, records gas, and records for each
mapping whether the concept is native or an approximation, giving a fidelity score out of five. A forced mapping is
labelled, not hidden.

## 3.9 Pre-registrations

Five experiments were pre-registered, each with thresholds, verdict rules and amendments dated and marked post hoc
where they were:

| Experiment | File | Items |
|---|---|---|
| Infrastructure messaging (V2I, I2I) | `docs/design/INFRASTRUCTURE_PREREG.md` | I1 SPaT-to-BSM cost ratio in [0.80, 1.20]; I2 every registered attack rejected; I3 at most k − 1 messages after revocation; I4, I5 reported without verdict |
| Lifecycle parity and pseudonym pool | `docs/PLAN_MOBI_SUMO.md` §A.2 | M4 centralised vs MOBI VID V2 per operation; M5 pseudonym pool gas within ±10 % of ≈1.44 M |
| Zero-knowledge extension | `docs/zkp/PLAN_1_ZKP_AND_AGENT_IDENTITY.md` | Z-E1 prove < 2 s; Z-E2 verify < 50 ms; Z-E3 gate gas; Z-E4 proof size; Z-E5 the narrowing attack succeeds undefended; Z-E6 the custodian keeps ≥ 90 % honest service while bounding leakage; Z-E7 an unsalted VIN hash is reversible |
| CAV scenario suite | `docs/cav-scenarios/PREREGISTRATION.md` (2026-11-30) | H-1 to H-10, amendments A1–A3, H-6b |
| Harness determinism | `docs/testing/GAS_CHARTER.md` | Byte-identical re-run as the acceptance criterion |

A pre-registered verdict that failed is reported as failed (M5 gas, Z-E6, H-2, H-6). Trial runs with seed 1 are
disclosed in the CAV pre-registration and never reported as results.

## 3.10 The CAV scenario suite (post-freeze)

Six connected-vehicle applications on SUMO 1.28.0 through `libsumo`: a truck platoon with a join (C1), hard-braking
warning on a highway (C2), a signalised intersection with SPaT and MAP (C3), emergency-vehicle preemption (C4), a
cooperative on-ramp merge (C5) and a congested urban grid (C6), in 15 arms, 30 seeds each. Every message is signed and
verified under both stacks on the same traffic, alternating message by message. The quantity of interest is
*headroom*: the largest factor by which every verification could slow down before the p99 arrival-to-verified time
exceeds the application's budget, with single-server first-in first-out verification at each receiver. Thresholds:
identity at most a tenth of each budget (H-1), headroom at least ten (H-2), SSI within twice PKI (H-3), every attack
refused (H-4), revocation exposure bounded by the re-check interval (H-5, H-6), the physical effect of the check
(H-7, H-8), and the affordability of a re-check every second and of a replay flood (H-9, H-10). Budgets and their
sources are in `docs/cav-scenarios/REQUIREMENTS.md`.

## 3.11 Threats to validity

- **Construct.** The six operations are an intersection; they price what every standard can do and are silent about
  what each also does. §6.3 treats that asymmetry as a result rather than a gap.
- **Internal.** Comments-only changes move unit-precise gas through the metadata hash (a NatSpec pass moved ERC-735
  creation by +12 and two deployments by −12), so every figure names its commit. Three fixtures give three ERC-1056
  creation figures (52,594 point benchmark; 76,830 harness; 54,868 testbed), and the text names the fixture every time.
- **External.** Hardhat in-process is not a public chain for latency, though it is for gas. The V2V campaign of record
  uses mock mobility; the CAV suite uses SUMO. Both exclude the radio.
- **Statistical.** Gas has no variance to estimate. Latency intervals are bootstrap intervals of a median over thirty
  runs and say nothing about another host.
- **Reporting.** The frozen chapters carry figures the register has since superseded; this draft uses the current rows
  and Appendix B lists each.

<!-- ===== 04_implementation.md ===== -->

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

<!-- ===== 05_results.md ===== -->

# Chapter 5 — Results

Every number here is of status V in the claim register at `99bb5e7` (default branch `172a99b` merged) or is read from the named result file. Register
rows are cited as `#n`. Gas is in gas units and is exact; latencies are medians of per-run medians with 95 % bootstrap
intervals unless stated. Condition tags are from §3.2.

## 5.1 Setup of record

| Item | Value |
|---|---|
| Compiler and EVM | solc 0.8.24, optimizer 200 runs, viaIR, compiled for cancun; Hardhat 2.28.6 executes under its default `osaka` schedule |
| Network | Hardhat in-process, chainId 31337, automine; HTTP JSON-RPC variant for #39 |
| Libraries | OpenZeppelin 5.0.2, ethers v6, Node 22 (lockfile) |
| Point benchmark run of record | `4_comparison-framework/results/gas_comparison.csv`, re-run of record `e3a8014` (2026-10-31, after the `mintVehicle` re-entrancy fix); every cell but the ERC-721 deployment identical to the 2026-10-24 run |
| Harness run of record | `results/metrics/latest` = `2026-10-31T03-29-43Z_291a801` |
| V2V campaign of record | `cv2x-testbed/sumo/run_v2v_stats.py`, 50 vehicles, 10 Hz, 20 s, seeds 1–30 (#27) |
| CAV suite | SUMO 1.28.0, 15 arms × 30 seeds, Xeon 2.10 GHz, Python 3.13.18, coincurve 21.0.0 (#63–#68) |
| ZK tier | circom 2.2.2, snarkjs, Groth16, code `978988e` (#56–#62) |

## 5.2 RQ1: gas across nine standards

### 5.2.1 The point benchmark (M1, N = 30, σ = 0)

**Table 5.1 — Gas per operation, identical operation set.** Source: `gas_comparison.csv` (#25). "—" means the
standard has no such operation. † ERC-1056 and CVIN-Combined identities exist without a transaction; the cell is the
first key publication on a bare identity, not a creation.

| Standard | Deploy | Create identity | Update attribute | Add delegate / claim | Revoke | Transfer |
|---|---:|---:|---:|---:|---:|---:|
| CVIN-Combined | 1,531,487 | **52,216**† | 35,116 | 291,977 | 73,248 | 51,747 |
| ERC-1056 | 958,726 | 52,594† | 35,494 | 54,831 | 35,046 | 51,754 |
| ERC-1155 | 2,871,435 | 107,729 | 51,199 | 80,131 | 33,049 | 86,298 |
| LSP8 | 1,670,271 | 152,644 | 55,133 | — | 42,116 | 80,568 |
| MOBI-VID-V2 (profile) | 4,370,866 | 299,165 | 307,254 | 57,667 | 75,404 | 200,155 |
| ERC-725 | — (per identity) | 519,384 | 137,096 | 119,996 | 43,388 | 28,390 |
| ERC-721 | 2,787,288 | 545,101 | 119,737 | 48,302 | 27,677 | 174,670 |
| ERC-4337 | 456,294 (EntryPoint) | 759,088 | 49,343 (direct); 96,173 via EntryPoint | 47,557 | 25,429 | 28,539 |
| ERC-725xy | — (per identity) | 1,680,816 | 49,937 | — | — | 28,834 |
| ERC-735 | — (per identity) | **1,757,893** | 83,341 | 298,358 | 72,195 | 28,812 |

Findings:

1. **The create column spans 33.7×**, from 52,216 to 1,757,893 (#25). The three cost classes of §2.2 appear in order:
   first-write-on-implicit-identity (52k), mint (108k to 545k), deployment per identity (519k to 1.76 M). ERC-735 is
   the heaviest, ERC-725xy second, ERC-4337 third; the frozen chapter 5 called ERC-4337 second-highest and its own
   table does not support that.
2. **Account-abstraction indirection costs a fixed 46,830 gas per operation**: the same attribute write is 49,343 direct
   and 96,173 through the EntryPoint (#25). The harness measures the same overhead at +47,116 on its fixture (#34).
   Bundler and paymaster costs are excluded; the figure is a lower bound.
3. **Storing a verifiable claim on-chain costs several times an event write** wherever it is done: 291,977
   (CVIN-Combined) and 298,358 (ERC-735) for a claim with an issuer signature, against 54,831 for an ERC-1056 delegate.
4. **Update does not separate the classes the way creation does.** ERC-721 and ERC-725 update at 3.4× and 3.9× ERC-1056,
   not 10×. That is the half of H1 that is not supported.
5. **Transfer is cheapest on the per-identity contracts** (28k to 29k, an owner-key write) and dearest on the token
   (174,670) and the profile (200,155), which move a record with the owner.

The ordering is stable under optimizer runs of 1, 200 and 10,000 and every message-call operation moves by a fraction
of a percent; only the ERC-725xy deployment moves, trading code size for runtime cost. The HTTP-RPC condition (#39)
gives every gas value identical to the in-process run on all 491 common cells.

### 5.2.2 The harness per-operation table (M1-H)

The harness uses fresh accounts and the fixed dataset, so its cells differ from Table 5.1 by cold and warm slot effects
and by what each adapter counts as "create". They are reported separately and never mixed.

**Table 5.2 — Harness L1, create (C1) and set attribute (U3), gas.** Source: `results/metrics/latest/tables/crud_gas.md` (#34).

| Column | C1 create | U3 set attribute |
|---|---:|---:|
| ERC-1056 (pure) | 76,830 | 35,024 |
| ERC-1056 (wrapper) | 145,684 | 44,677 |
| ERC-1155 | 107,729 | 80,131 |
| LSP8 | 135,544 | 100,574 |
| CVIN-Combined | 271,402 | 51,742 |
| ERC-721 | 402,567 | 120,061 |
| ERC-725 | 656,480 | 119,996 |
| ERC-4337 | 808,431 | 94,651 (141,767 as a UserOperation) |
| ERC-725xy | 1,730,753 | 95,334 |
| ERC-735 | 1,757,893 | 318,054 |

The not-applicable cells are findings in themselves: ERC-735, ERC-1155, ERC-725xy and LSP8 have no delegate
primitive; ERC-735 and LSP8 have no issuer-key anchor; only pure ERC-1056 and ERC-4337 have a relayed write path. The
relayed path costs +27,622 on ERC-1056 (62,646 against 35,024) and +47,116 on ERC-4337 (#50).

### 5.2.3 On-chain footprint

The harness traces every transaction. For the same attribute write, ERC-1056 executes 1 SSTORE with 0 fresh slots and
288 bytes of log; ERC-721 4 SSTOREs with 4 fresh; ERC-725 5 with 4; ERC-735 13 with 12 (#49). Over the 17-event
lifecycle the zero-to-non-zero SSTORE counts are 8 (ERC-1056), 9 (wrapper), 92 (ERC-721), 83 (ERC-725), 149 (ERC-735),
21 (ERC-1155), 38 (ERC-725xy), 42 (LSP8), 37 (ERC-4337) and 81 (CVIN-Combined) (#35); they count writes, not net
state.

## 5.3 H4: MOBI VID across backends, and the hybrid

**Table 5.3 — MOBI VID operations on five backends.** Source: `mobi_vid_backends.json` (`mobi_vid_backend_sweep.js`).
Gas is the sweep's value on the merged contracts before the WM-2 C2 attestation hardening; fidelity is native support
for birth anchor, lifecycle events, multi-party attestation, verifiable claims, revocation.

| Backend | Birth attestation | Lifecycle event | Third-party attestation | Fidelity |
|---|---:|---:|---:|---|
| ERC-1056 | 51,944 | 34,928 | 61,501 (approximation: owner-signed) | 3 / 5 |
| ERC-1155 | mint | credential mint | second issuer mints, no link | 3 / 5 |
| ERC-735 | 295,242 | 295,277 | claim | 5 / 5 |
| CVIN-Combined | claim | claim | claim | 5 / 5 |
| MOBI-VID-V2 | birth record | typed event | attestation record | 5 / 5 |

Birth and lifecycle records are native everywhere. Third-party attestation is native only where the chain holds a
signature-checked record: on ERC-1056 the signed-attribute path verifies a signature on-chain but the signer must be
the owner, so it cannot express an independent party, and the on-chain footprint of a genuine attestation is the
owner authorising the attester as a delegate (54,843 gas); on ERC-1155 the nearest analogue is a second issuer minting
a corroborating credential with no signature and no link to the event. The MOBI profile records the most structure
(typed events, odometer, jurisdiction, roles, a verified flag, the salted VIN hash) and pays for it; its purpose-built
attestation is nonetheless the lightest native attestation in the sweep because it stores a compact record rather
than a full claim struct. On the fidelity-per-gas plane CVIN-Combined is the cheapest backend to reach 5 / 5. Whether
that makes it non-dominated depends on the criteria; §5.6.3 and §6.1 give the six-criterion answer.

The pre-registered lifecycle parity experiment (M4, #33) prices the same operations through the Python layer against
a centralised registry: birth 14.13 ms and 398,298 gas on MOBI VID V2 against 0.0028 ms centralised; lifecycle event
11.86 ms and 255,267 gas against 0.0064 ms; ownership transfer 11.51 ms and 182,144 gas against 0.0019 ms (n = 50,
median). The milliseconds are HTTP round trips to the node; the gas is the chain's.

## 5.4 RQ4: identity verification in the message path

### 5.4.1 V2V, the campaign of record (#27)

**Table 5.4 — Verification time per message at the receiver, ms, 50 vehicles, 10 Hz, 20 s, seeds 1–30.**

| Path | Cold (first contact) | Warm (per message) |
|---|---|---|
| SSI (secp256k1, `V2VSafetyCredential`) | 0.363 [0.355, 0.387] | **0.142 [0.141, 0.143]** (p95 of run medians 0.146) |
| PKI (IEEE 1609.2-style, P-256) | 0.210 [0.204, 0.214] | 0.090 [0.089, 0.091] |
| Verifications | 1,650,318 | |
| Attacks injected / rejected | 210 (7 × 30) / 210 | |
| Benign messages rejected | 0 | |

Verifying a pre-issued credential off-chain adds a seventh of a millisecond per warm message and a third on first
contact. SSI is slower than PKI and the intervals do not overlap, so the difference is resolved; both are small against
a 100 ms message interval. The Phase 5 stage timers (indicative, one seed) split the SSI cold path into 0.259 ms of
credential verification and binding and 0.167 ms of signature recovery, and the PKI cold path into 0.126 ms of chain,
validity and revocation-list checks and 0.097 ms of ECDSA; with timers on only the proportions are usable, and they say
the credential stage, not the signature, dominates the SSI cold path.

The Phase 5 rogue-vehicle run (one seed, indicative) rejected 617 of 617 receptions from an uncredentialed rogue and
517 of 517 from a tampering one (500 at the signature, 17 at the binding). A replaying rogue had 17 of 517 receptions
accepted: relays to receivers outside the original sender's neighbourhood, inside the freshness window, that had never
heard the original. A per-receiver replay cache cannot detect that case; it is carried to Chapter 7 as a limitation.

### 5.4.2 The price of freshness (#32, #37, #52, #55)

A verifier that resolves the sender's identity through the registry on every message (k = 1) takes a median 14.284 ms;
one that resolves once and caches (k = ∞) takes 0.346 ms. The amortised mean follows t_eff = 0.346 + 13.938 / k ms
within 1 to 4 %, so re-checking every message costs about forty times the cached path (#32). A one-call probe
(`getIdentityInfo`, with a full resolution only if the identity moved) costs 3.0 to 3.2 ms against 14.1 to 14.8 ms for
the full refresh (#37); measured back to back on one host, the chain part is 18.80 ms for the full refresh (4 RPCs) and
5.85 ms for the probe (1 RPC), 3.2× cheaper (#55). Through the testbed's provider interface the uncached ERC-1056
`verify_message` costs 15.513 ms against 0.226 ms for PKI, and `register_identity` 17.970 ms against 3.691 ms (#21).
The signed message itself is 596 bytes carrying a DID against 1.08 to 1.11 kB carrying a PEM certificate (#23).

### 5.4.3 Infrastructure messaging: I1 to I5 on verifier v3 (#44–#48)

| Item | Pre-registered | Observed | Verdict |
|---|---|---|---|
| I1: warm SPaT verify ÷ warm BSM verify | in [0.80, 1.20]; falsified above 2.0 | median of 30 per-run ratios **1.197** [1.193, 1.201] | at the edge of the band, not falsified |
| I2: every registered attack rejected for its reason | 15 checks (12 attacks, 3 warm variants) | 15 of 15, 30 of 30 runs; no legitimate SPaT rejected | PASS |
| I3: messages accepted after revocation with re-check every k | at most k − 1 | 0 / 4 / 24 for k = 1 / 5 / 25; every remaining message with no re-check | PASS |
| I4: on-chain cost of a roadside-unit identity | reported | creation 0; key anchor 52,582–52,606 over seeds 1–30 (seed 1: 52,606); endpoint 34,050; hand-over 51,754; rotate 35,510; revoke old key 35,062 | reported |
| I5: cryptographic cost on the controller → RSU → vehicle path | reported | **0.805 ms** [0.800, 0.810], sum of four per-run medians, not a path latency | reported |

The pre-registered expectation that I4 runs would be byte-identical did not hold for random keys and holds once the
keys are derived from a declared seed (amendment A4; every difference is a multiple of 12 gas from calldata zero bytes).

### 5.4.4 The CAV scenario suite on real SUMO traffic (#63–#68, post-freeze)

**Table 5.5 — Identity share of budget and hardware headroom, main arms, median over 30 seeds.** Source:
`docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`. Headroom is the factor by which every verification could slow before the
p99 arrival-to-verified time exceeds the budget.

| Scenario | High-rate class (budget) | Identity share, p99, PKI / SSI | Headroom PKI | Headroom SSI | PKI ÷ SSI | Neighbours, median (max) |
|---|---|---|---|---|---|---|
| C1 truck platoon with a join | PCM (10 ms), BSM (100 ms) | PCM 3.2 % / 7.3 %; BSM 0.3 % / 0.7 % | 19.0 [17.8, 19.9] | 10.2 [9.8, 10.9] | 1.84 | 13 (17) |
| C2 hard-braking warning | BSM (100 ms) | 0.4 % / 0.9 % | 76.4 | 46.7 [43.0, 48.4] | 1.63 | 7 (12) |
| C3 signalised intersection | BSM, SPaT (100 ms) | 0.4 % / 0.9 % | 19.9 | 12.7 [12.2, 13.1] | 1.59 | 19 (39) |
| C4 emergency preemption | BSM (100 ms) | 0.3 % / 0.6 % | 24.9 | 16.0 [15.8, 16.5] | 1.55 | 18 (45) |
| C5 cooperative merge | BSM (100 ms) | 0.4 % / 0.9 % | 33.1 | 20.4 [19.3, 21.8] | 1.64 | 17 (26) |
| C6 congested grid | BSM (100 ms) | 0.3 % / 0.7 % | 13.2 | 8.5 [8.1, 8.8] | 1.56 | 40 (74) |

**Table 5.6 — Pre-registered verdicts as observed.**

| Id | Threshold | Observed | Verdict |
|---|---|---|---|
| H-1 identity share ≤ 10 % of every high-rate budget | | largest 7.3 % (C1 PCM, SSI); 16 of 16 within | PASS |
| H-2 headroom ≥ 10 in every scenario and stack | | 11 of 12; C6 SSI 8.5 | **FAIL** |
| H-3 PKI ÷ SSI headroom ≤ 2.0 | | 1.55 to 1.84 | PASS |
| H-4 every attack refused (#64) | | **5,438,171 of 5,438,171**, 27 attack rows, each with its pre-registered reason | PASS |
| H-5 re-check every k: accepted after revocation < k | | k = 30: 24 (0.80 s); k = 5: 4; k = 1: 0 | PASS |
| H-6 no re-check: every receiver still accepts the revoked member at the end | | vehicle layer 30 of 30; role layer 8 of 30 | **FAIL** as written |
| H-6b (amendment A3) no *trusting* receiver refuses; every *late* receiver refuses | | 157 role and 180 vehicle trusting receivers, 0 refusals; 22 late receivers, 22 refusals | PASS |
| H-7 verified preemption shortens the emergency trip | | 60.1 s [60.1, 60.2] with preemption; unfinished (≥ 95.0 s) without, 30 of 30; saving ≥ 34.9 s | PASS |
| H-8 the check stops the intruder | | 0 grants with the check; median 55 grants per run without; +1.70 s [1.66, 1.83] cross-street waiting | PASS |
| H-9 re-check every 10 messages keeps ≥ 80 % of headroom | | 0.936 [0.885, 0.958] | PASS |
| H-10 a 300 msg/s replay flood keeps ≥ 80 % of headroom | | SSI 1.065, PKI 1.055 | PASS |

Two failures are results. H-2 asked for a factor of ten everywhere; in the densest grid, with a median 40 neighbours in
range, SSI leaves 8.5. H-6 failed because its test counted a truck that joined the platoon after the revocation and
refused the revoked member on first contact, which is the first-contact check working; the re-test as worded (H-6b,
pre-registered after the pattern had been seen and labelled so) passed on all 30 seeds with a per-receiver record. A
status check that adds 10 ms to each first-contact verification leaves C1 platoon control with a headroom of 0.7; one
that adds 100 ms cannot meet any budget at any hardware speed. The two main arms run in both sessions differ by up to
40 % in headroom between hosts (C1 SSI 7.3 against 10.2), which is why headroom is compared only within one session.

## 5.5 RQ3: W3C conformance (#4, #24)

The internal checker scores **94.3 %**: 41 PASS, 1 PARTIAL, 2 FAIL of 44 executed checks against DID Core v1.0 and VC
Data Model v2.0, with the ten SSI-principle items assessed in prose and excluded. The two failures are the deliberate
Data Integrity deviations (canonical JSON, unregistered cryptosuite) counted as failures by design; a third deviation,
the thesis-defined `credentialStatus`, is not visible in the score. The score was 93.2 % until the resolver returned
`methodNotSupported` for an unknown method, which moved one check from PARTIAL to PASS without changing the scoring.
The VC layer's own suite and the contract-binding suite (28 of 28 and 47 of 47 at #5, a superseded headline: both now run inside the 380 Python and 564 Hardhat totals of §5.1) pass. The external W3C DID test suite
passes **335 of 336** generated tests (identifier 3/3, core properties 88/88, production 48/48, consumption 3/3), also on
a `did:ethr` minted by the MOBI registry (#24).

What the score is matters more than its value. It is a structural self-score: most checks inspect documents the code
itself emits, and a security-relevant change to the verifier can leave it unchanged. It shows that on-chain identities
can be expressed in DID and VC structures through a resolution and issuance layer; it does not show third-party
conformance, and the resolver of record does not read chain state, so the external suite says nothing about whether
the documents track rotation or deactivation.

## 5.6 RQ2: security

### 5.6.1 The executable suite (#28)

Of 54 scenarios, 11 are not applicable to their target and **43 of 43 applicable attacks are defended**: each reverted
with its documented expected reason, with the differential control succeeding. The suite stays green in continuous
integration because the contracts defend.

### 5.6.2 The threat matrix

**Table 5.7 — Security profile per standard.** ✓ defended · ◐ partial · ✗ vulnerable · * reasoned from source · n/a.
Source: `security-analysis/results/security_matrix.json`.

| Standard | Impersonation | Replay | Identity theft | Sybil cost | Recovery | Privacy (VIN) |
|---|---|---|---|---|---|---|
| ERC-1056 | ✓ | ✓ | ◐ | ✗ | ✗* | ✓ |
| ERC-721 | ✓ | n/a* | ✗ | ✓ | ✗* | ✗ |
| ERC-725 | ✓ | n/a* | ◐ | ◐ | ✗* | ✓ |
| ERC-735 | ✓ | ◐ | ◐ | ◐ | ✗* | ✗ |
| ERC-1155 | ✓ | n/a* | ✓ (soulbound) | ✓ | ◐ (issuer re-bind) | ✗ |
| ERC-4337 | ✓ | ✓ | ◐ | ◐ | ✓ (guardian; D15) | ◐ |
| LSP8 | ✓ | n/a* | ✗ | ✓ | ◐ | ✗ |
| MOBI-VID-V2 | ✓ | ✓ | ◐ | ✓ | ✗* | ✓ (hashed VIN) |
| CVIN-Combined | ✓ | ◐ | ◐ | ✗ | ✗* | ◐ |
| W3C VC/VP (off-chain) | ✓ | ✓ | ✓ | ◐ | ◐ | ✓ |

Recovery is the sharpest differentiator. Only ERC-4337 offers on-chain key recovery, executed in the suite and
preserving the identity's address across a compromised owner key, with the open defect that the guardian keeps control
afterwards (D15). ERC-1155 and LSP8 offer issuer-mediated re-binding; the rest have none, so a compromised key is a
permanent loss. Identity theft follows the transfer model: on ERC-721 and LSP8 a stolen token moves the identity and
the VIN with it. Plaintext VINs are the norm on-chain: read-back found one on ERC-721, ERC-735, ERC-1155 and LSP8; the
MOBI profile stores a salted hash and ciphertext. The Sybil cell for ERC-1056 and CVIN-Combined is ✗ because an
identity costs nothing to create; the ✓ cells rest on issuer gating, not on gas, and so survive a free-gas network.

### 5.6.3 Found and fixed: `attestEvent` (#28, D54)

The MOBI registry's `attestEvent` originally stored an attestation signature it never verified. It was gated only by
the attester's role, so any role holder could attach any signature to any event, and a captured signature could be
replayed. The fix recovers the attester from a domain-separated, EIP-191, low-s signature and reverts on a mismatch;
the WM-2 C2 hardening added the owner-or-delegate check and one attestation per attester per event. Before-and-after
tests show a valid attestation succeeds and forged, wrong-key and replayed ones revert. Cost: 121,110 gas unverified
(July build) → 192,718 with recovery → **198,694 execution gas** after C2 (`receipt.gasUsed` 222,058–222,082 with
calldata zero bytes). The matrix's replay cell for the profile moved from partial to defended. A second found-and-fixed item, `mintVehicle` re-entrancy on ERC-721 (PR #24, re-run of record `e3a8014`), moved the
ERC-721 deployment 2,787,276 → 2,787,288 and no other cell.

### 5.6.4 The pseudonym pool (#38)

A pre-registered experiment put twenty pseudonyms per five-minute epoch on the ERC-1056 registry as delegates. Gas:
1,113,456 for the first epoch and 1,096,368 after, which is 0.76× the pre-registered ≈1.44 M and outside the ±10 %
band, so the gas verdict is **FAIL**. Linkability: one `eth_getLogs` on the identity returns all 60 pseudonyms, so
the delegate design is fully linkable by construction. Attribute-free per-pseudonym `did:ethr` identities cost 0 gas
and are not linkable by that query; with one attribute each they cost 1,454,728 (self-funded, re-linked by funding
transfers) or 1,586,908 (relayed, linked to the relayer's clients) per epoch. The result is that an event-log registry
is the wrong place for pseudonyms, which is what the SCMS design already says.

### 5.6.5 H5: the six-criterion dominance analysis (#36)

Over six declared criteria (lifetime gas, fresh storage writes, read-path RPC calls at history 50, read-path time after
the lifecycle, core operations supported, constant-time on-chain credential check), the Pareto frontier on cost alone is
{ERC-1056, ERC-1056 wrapper}; adding the read path adds ERC-1155 and ERC-725xy; on all six it is {ERC-1056, wrapper,
ERC-721, ERC-1155, ERC-725xy, ERC-4337}. **CVIN-Combined is dominated by ERC-4337 on all six criteria** and by five
substrates on cost alone. ERC-725 and ERC-735 are dominated on every set.

## 5.7 RQ1 extensions: scaling and lifetime (#26, #30, #31, #35)

**RQ-S1, marginal cost.** Fifty sequential appends on each standard give a constant marginal cost from the second
operation on (exact least-squares slope 0, R² undefined by design); the only dependence on position is a one-time
17,100-gas penalty on the first write of each cold counter or length slot. Appending is O(1) in gas because history is
aggregated off-chain at read time.

**RQ-S2, lifetime.** **Table 5.8 — Modelled fifteen-year lifetime gas** (1 birth, 35 appends across maintenance,
inspection and recall, 3 transfers; a model over an assumed profile, ±50 % band on the recurring load). Source:
`scaling_lifetime.json` at `291a801`.

| Standard | Lifetime gas | Composition |
|---|---:|---|
| ERC-1056 | **1,450,146** | 52,594 + 35 × 35,494 + 3 × 51,754 |
| ERC-1155 | 1,865,183 | |
| CVIN-Combined | 9,831,477 | claims at ≈280k each |
| MOBI-VID-V2 | 9,858,020 | typed events |
| ERC-735 | 11,692,104 | 1,757,893 + 35 × 281,365 + transfers |

The harness's 17-event MOBI VID lifecycle gives the same reversal on measured rather than modelled totals (#35):
ERC-1056 1,050,809 (wrapper 1,025,469), ERC-1155 1,261,575, LSP8 1,508,413, ERC-4337 2,221,290, CVIN-Combined
2,559,537, ERC-721 2,706,685, ERC-725xy 2,956,507, ERC-725 3,155,103, ERC-735 5,797,561; ERC-1056 is cheapest by 2.58×
over ERC-721 and 3.00× over ERC-725 (#30). Which standard is economical depends on whether the workload is creation or
history, a dimension the point benchmark cannot see.

**RQ-S3, verification scaling.** Per-vehicle verification time per broadcast interval grows linearly in the number of
neighbours at **0.156 ms per neighbour** (R² 1.0000) and does not saturate in the tested range; linear extrapolation
places saturation at **P\* ≈ 641** neighbours, an extrapolation that counts cryptographic load only (#26; the frozen
chapter's 609 is superseded). Verification time is flat in claim count up to 16 claims (0.186 to 0.190 ms) and rises to
0.301 ms at 32 (`scaling_verify.json`). On the read side, resolving an ERC-1056 identity after fifty history entries
takes 112 RPC calls and 87 KB in a median 113.287 ms in-process (p95 139.429), descriptive only (#31; the earlier run `7a59058` read 153.786 ms); the read path, not the write
path, is where history costs time, which is why the verifier caches.

## 5.8 The basic digital-identity set (#53, #54)

Mapping the hub's twelve-function interface onto the ten columns: Set A (identity and keys) is 12 of 12 natively only
on ERC-4337; ERC-1056 pure, ERC-725 and CVIN-Combined reach 11 of 12 (no executor); the wrapper and ERC-721 10; ERC-725xy
9; ERC-735, ERC-1155 and LSP8 8. Set B (credentials) is 5 of 5 on all but ERC-721 and ERC-1155 (no presentation write
path), ERC-735 and LSP8. A presentation anchor costs 34,206 on ERC-1056, 50,992 on CVIN-Combined, 71,764 on ERC-4337,
72,369 on ERC-725xy, 119,996 on ERC-725 and 294,628 on ERC-735; a signed execute 39,328 on ERC-725xy and 39,242 on
ERC-4337, and nowhere else. ERC-4337 is the only column every mapped operation of which is a native primitive.

## 5.9 RQ5: the zero-knowledge tier and the Steward (#56–#62)

**Table 5.9 — ZK-VIN cost and the pre-registered expectations.**

| Quantity | Value | Expectation | Verdict |
|---|---|---|---|
| Circuit | 3,498 constraints (1,667 non-linear), 3,505 wires, 6 public and 27 private inputs, 1 output | | |
| Prove, median (N = 10) | **398.6 ms** (360.2–431.5) | Z-E2 < 10 s | PASS |
| Verify off-chain, median (N = 30) | **18.42 ms** (15.45–26.59) | Z-E1 < 100 ms | PASS |
| `ZkVinGate.admit`, on-chain Groth16 | **301,660** gas; anchor 51,558; verifier deploy 500,396, gate 580,616 | Z-E3 | PASS |
| Proof size | 256 B calldata (725 B JSON), 7 public signals | Z-E4 | PASS |
| Schnorr proof-of-knowledge tx | 28,775 gas | | |
| Unsalted VIN hash, serial unknown | reversed in **3.58 s** (10⁶ candidates, 279,587 /s, one core) | Z-E7 | PASS |
| Narrowing attack, undefended | model year recovered exactly within 5 queries, 30 of 30 seeds | Z-E5 | PASS |
| Steward: leakage bound | ≤ 3.0 bits on all 60 pre-registered and 30 post-hoc insider runs | Z-E6 (a) | holds |
| Steward: honest service ≥ 90 % | < 90 % on 25 of 60 runs (minimum 70.0 %) | Z-E6 (b) | **FAIL** |

Six of seven expectations pass and one fails as pre-registered. A static per-verifier cap holds one identity to 2.0
bits but loses to a Sybil split of the verifier (5.0 bits, exact recovery on 30 of 30); the Steward's adaptive budget
holds leakage under the bound at the price of refusing too many honest requests. Against the budgets of RQ1 and RQ4
the tier is feasible at registration (one `admit` at 301,660 gas, about six ERC-1056 key writes) and at session time
(18 ms to verify), and not per message: 18.42 ms against a 0.142 ms warm verify. The manual-burden inventory (#62)
counts 7,268 field multiplications to verify one Schnorr proof by hand and 92,623 for a 6-bit threshold proof; the
counts are exact and the hand times are estimates (E).

## 5.10 Test totals of record

At the grand report of record (`sandbox/grand/report/GRAND_REPORT.md` on the default branch, 2026-12-11): smoke 11
adapters; L1 99 passing; L1 + L2 Hardhat 564 passing; L3 + L4 Python 380 passed; 92 demos, 1,758 steps, 597 transactions mined, 60 flagged, 0 failures; 12 of 12
lifecycle use cases. Nothing skipped.

<!-- ===== 06_discussion.md ===== -->

# Chapter 6 — Discussion

## 6.1 The frontier, and what sits on it

The thesis expected (H5) that no single standard would dominate and that a hybrid would sit on the frontier. The first
half is borne out by every table in Chapter 5. The standards cheapest to instantiate (ERC-1056, CVIN-Combined) are the
most exposed to Sybil enrolment because an identity costs nothing; the issuer-gated standards resist it at a higher
creation cost; only ERC-4337 recovers a compromised key on-chain and it pays 46,830 gas per operation for the account
indirection; the standards with the richest on-chain record (ERC-735, MOBI VID V2) are the dearest to live with. No
total order exists on the security axis, and the cost axis reverses between creation and lifetime.

The second half depends on the plane. On the two axes the backend sweep measures, fidelity to MOBI VID against gas,
CVIN-Combined is the cheapest backend to reach full fidelity, and that is a fact about it. On the six criteria the
dominance analysis declares (#36), it is dominated by ERC-4337 on every one and by five substrates on cost alone. The
six-criterion result is the stronger one because it includes what the two-axis plane cannot see: a vehicle that stores
its safety-critical claims on-chain pays the claim price for every one of them, and its lifetime cost (9,831,477 gas)
is seven times the event-log standard's. The hybrid's real property is tunability: its lifetime cost moves between the
ERC-1056 and ERC-735 profiles as the fraction of events recorded as claims moves from zero to one. That is a design
lever, not a point on a frontier, and H5's second half is reported as not supported.

## 6.2 Which standard, when

The results support a decision procedure rather than a winner.

- **An event-log registry (ERC-1056) when the workload is history.** It is the cheapest to create, the cheapest over a
  lifetime by 2.6× to 8× (#30, Table 5.8), writes one storage slot per attribute, and resolves to a `did:ethr` with a
  standard resolver. Its costs are elsewhere: Sybil resistance must come from admission control because gas provides
  none; a third-party attestation is off-chain; the read path grows linearly in history (112 RPC calls at fifty
  entries, #31), so verifiers cache, and the cache is the revocation exposure of §6.4.
- **A soulbound credential token (ERC-1155) when the identity must not move and issuers must be able to re-bind it.**
  Second cheapest over a lifetime, non-transferable by the holder, with issuer-mediated recovery. It has no delegate
  primitive and stores the VIN in plaintext as built.
- **A smart account (ERC-4337) when recovery matters more than per-operation cost.** The only on-chain key recovery
  in the set, the only column on which every mapped operation is native (#54), the fixed 46,830-gas indirection on
  every write, and the open question of guardian permanence (D15).
- **A claim holder (ERC-735) or the MOBI profile when a contract, not a verifier, must read the attestation.** Native
  multi-party attestation, constant-time on-chain reads, and the highest cost on every axis.
- **Not a transferable NFT (ERC-721, LSP8) for the identity itself.** The token moves the identity and the VIN with
  it; the transfer costs 174,670 gas; the natural uses of the token (royalties, tolls) are the features that carry
  twenty of the first twenty-six latent defects (§6.3).

The infrastructure experiments add a corollary: a roadside unit's identity on ERC-1056 costs 0 to create, 52,606 to
anchor a key, 34,050 for a service endpoint and 35,062 to revoke a key (#47), so the administrative side of a
signalised corridor is priced in tens of thousands of gas per station, and its hot path costs 0.805 ms of cryptography
end to end (#48).

## 6.3 Feature asymmetry: the union against the intersection

The comparison measures an intersection: six operations every standard can perform. The sandbox makes the union
explicit. The declared union is 13 options × 14 capability families; the exercised surface is 92 demos covering every
public function of every contract. MOBI VID V2 exposes 54 public functions, the ERC-721 stack 52, ERC-1155 29, and the
ERC-1056 registry 16, performing its most important act, bringing an identity into existence, with no function at all.
The six operations touch between 1 and 7 of each option's fourteen families; the rest is surface the comparison never
priced.

Three axes organise the asymmetry. **Creation** is implicit, minted or deployed, and the word names three trust models
as well as three cost classes. **Veracity** is on-chain or off-chain: five options hold claims a contract can read and
enforce who writes them (MOBI VID's 11 × 9 issuer matrix is checked in 88 demo steps); the other four rely on
credentials that are true only when a verifier runs, and the sandbox showed what that means when a verifier trusted
the key inside the message (D11, fixed). **Cryptography is a design surface**: signed off-chain execution exists on
four options and uses three incompatible signing conventions (raw digest, EIP-191, UserOperation hash), so the two
claim contracts cannot accept each other's claims (D25b); hashing choices range from keccak attribute keys to salted
SHA-256 with AES-GCM; and a VIN that is case-sensitive on three token options mints a second identity from a lower-cased
string (D13, fixed). The baselines add the curve: P-256 signs a BSM in 0.054 ms and secp256k1 in 0.401 ms, a sevenfold
difference on the hot path that follows from choosing Ethereum's curve, not from blockchain as such.

The asymmetry has a budget. Capability the vehicle never uses on the V2V path is paid for in deployment size (ERC-721
2,787,288 gas; MOBI VID V2 4,370,866) and in attack surface: of the first 26 latent defects the demos and verification
passes found, 20 lived in features outside the measured intersection and six were rated high because they touched a
thesis claim. Implemented surface is not free even when it is never called. The recommendation of Chapter 7 is stated
on the three axes for that reason: choose the creation class the deployment can afford, the veracity model the
verifiers can run, and one signature scheme across every contract the vehicle will meet.

## 6.4 The cost of knowing: revocation freshness

Every sub-millisecond figure in §5.4 rests on a cache, and the cache is where the risk sits. The thesis measured the
same quantity four ways and they agree. In milliseconds, re-checking the registry on every message costs forty times
the cached path (14.284 against 0.346 ms, #32), and a one-call probe cuts the chain part from 18.80 to 5.85 ms (#55).
In messages, a verifier that re-checks every k-th message accepts at most k − 1 after a revocation, and reaches the
bound in the worst run (I3, #46; H-5, #65: 24 messages at k = 30, 4 at k = 5, 0 at k = 1). In seconds on a real
platoon, 24 messages is 0.80 s. In traffic outcomes, a receiver that already trusts a revoked member goes on trusting
it to the end of the run on both layers unless it re-checks (H-6b, 157 and 180 trusting receivers, 0 refusals, #68),
while a receiver that meets it for the first time refuses it (22 of 22).

The engineering consequence is a parameter, not a mechanism. The identity layer does not express the cache lifetime;
it is chosen by the deployment, and the CAV suite prices the choice: a re-check every second costs 6.4 % of headroom in
the densest scenario (H-9), a re-check on every platoon-control message costs half of it, and a status check that adds
10 ms to every first contact leaves a platoon with no headroom at all. The PKI baseline has the same exposure in a
different shape (it refuses a revoked vehicle at its next new certificate and never again once the pool has been
seen), which the suite reports and does not test. The pre-registered I1 result, a SPaT verification at 1.197× a BSM
verification, says the additional binding checks of a role credential cost a fifth more than a plain signature check
and no more; the hardening of verifier v3 did not move it out of its band.

## 6.5 The identity-dependent transaction

Four of the taxonomy's 26 gates are exercised on-chain in this repository, and each has a measured price. An
authentication gate (owner or delegate) is a storage read and costs what the operation behind it costs. An
authorisation gate (issuer role) adds a mapping read and the 11 × 9 matrix check. A status gate (revocation, the
`revoked` flag with `previousChange`) adds a flag and the resolver's walk. A knowledge gate, the ZK-VIN `admit`, costs
301,660 gas and is the only one a contract could not otherwise check: the contract learns that the sender knows the
opening of a commitment without learning the opening. The found-and-fixed `attestEvent` is the cautionary case: an
authorisation gate stood where an authentication gate was needed, and the fix (recover the signer, bind the digest,
once per event) cost 77,584 execution gas over the unverified version. Gates compose, and each one a transaction
crosses is a line in its gas.

## 6.6 What the V2V results do and do not say

They say that verifying a pre-issued credential against cached state costs a seventh of a millisecond per message on a
2 GHz core, that it is 1.6× PKI, that on real SUMO traffic the identity path never exceeds 7.3 % of an application's
budget, and that in every scenario with a headroom above ten an on-board unit ten times slower than the host still
meets the budget. They do not say that a ledger belongs on the message path: nothing here reads a chain per message,
and the one experiment that did (k = 1) costs forty times the cached path. They do not say anything about radio, medium
access or queueing beyond the verifier's own queue. And they do not transfer across hosts: the two arms run twice
differed by up to 40 % in headroom between sessions, which is the size of the host effect and the reason the latency
charter forbids cross-host comparison. H3 is supported at the verification-step scope and no wider.

## 6.7 The W3C score as a structural measure

A 94.3 % self-score and 335 of 336 on the external DID suite show that the identities of nine contracts can be expressed
in DID documents and VC 2.0 credentials through one resolver and one issuer. They are a measure of expressibility. The
three deviations (canonical JSON, a thesis-defined cryptosuite, a thesis-defined status list) are each the simplest
thing that could work on an EVM key, and each is counted against the score or named beside it. The resolver of record
synthesises documents without reading chain state, so the score is silent on whether a document tracks a rotation or a
deactivation, which is the property the hub's specification chapters find every option must supply by construction.
H2 is supported in that narrower sense.

## 6.8 The ZK tier and the agent that operates it

Zero-knowledge vehicle identity is feasible where the budgets allow it and infeasible where they do not, and the
boundary falls where H6 predicted: registration (one 301,660-gas admit, about six ERC-1056 key writes) and session time
(18 ms to verify) are in budget; per message is not (18.42 ms against 0.142 ms). The proof's one public output, a scoped
nullifier, is what makes the tier a privacy tier rather than a pseudonym pool: stable within a scope, unlinkable across
scopes, and uncorrelatable with the salted on-chain hash. The unsalted hash a naive design would store is reversed in
3.58 s on one core (#60), which is why the MOBI profile salts it.

The Steward is the thesis's constructive evidence on agents. It holds the vehicle's secrets, compiles verifier requests
into proofs, and bounds what a verifier can learn by asking; its own authority is a delegation credential on the same
identity stack it serves. Against the pre-registered narrowing attack it holds leakage to 3.0 bits on every run,
including 30 insider runs added post hoc, and it fails its honest-service level on 25 of 60 runs. That failure is
informative: the static cap that serves everyone loses the secret to a Sybil split of the verifier (5.0 bits), and the
adaptive budget that keeps the secret refuses too many honest requests. The trade is real, it is measured, and it is
the custodian's to make. What transfers to agents in general is the interface and the delegation chain; what does not
transfer is the registration authority that roots a vehicle's chain and the physical singularity that makes a vehicle
countable, which no agent registry supplies.

## 6.9 On-chain reality

Two findings of the implementation side are easy to miss from the specification side. First, unit-precise gas moves
for reasons that have nothing to do with the operation: a comments-only NatSpec pass moved ERC-735 creation by +12 and
two deployments by −12 through the metadata hash; an unpinned Hardhat moved two cells by +12 and +25; calldata zero
bytes move 27 of 110 harness cells by multiples of 12 as generated addresses change. Every figure therefore names its
commit and its toolchain, and a reader who meets a figure 12 gas away from one here is probably reading the same
measurement. Second, the defects were in the research code, not the standards, and they were found by exercising
surface: an unreachable birth record (D18), a severed change list (D21, D22), an impostor-accepting verifier (D11), a
stored but unverified signature (the `attestEvent` of §5.6.3), a verifier that accepted another intersection's SPaT
(D28). A standard that specifies less has less surface to get wrong, and that is a security property of ERC-1056 as
much as its gas is.

<!-- ===== 07_conclusion.md ===== -->

# Chapter 7 — Conclusion

## 7.1 Summary

This thesis built nine blockchain identity contracts and a MOBI Vehicle Identity registry, ran one set of vehicle
identity operations on each, and measured gas exactly and deterministically. It built a W3C resolution and credential
layer over them and scored it with an executable checker and the external DID test suite. It built a connected-vehicle
testbed with twelve lifecycle use cases and put credential verification into a simulated V2V receive path with real
cryptography, a PKI baseline, attack injection and thirty seeded runs, then into roadside infrastructure with
pre-registered checks, then into six connected-vehicle applications on real SUMO traffic. It fired 54 attack scenarios at
the contracts, found and fixed an unverified attestation signature, modelled a fifteen-year lifetime, built a
zero-knowledge VIN tier and a custodian agent, and attacked the custodian. Every number it reports is in a committed
file with a claim-register row and a status.

## 7.2 Answers to the research questions

**RQ1, performance.** Creating a vehicle identity spans 33.7× across the nine standards, from a 52,216-gas first key
write on an implicit identity to a 1,757,893-gas per-vehicle deployment, in three cost classes fixed by the design
(implicit, minted, deployed). Update does not separate the classes (3.4× to 3.9×). Account abstraction costs a fixed
46,830 gas per operation. Over a lifetime the ordering reverses: the event-log standard is cheapest by 2.6× to 8×, and
the claim-based standards pay the claim price for every event. Marginal cost is constant in history; read cost is not.

**RQ2, security.** No architecture best resists the whole threat model. Of 43 applicable attacks, 43 are defended on
every standard that can express the operation; the differentiators are recovery (on-chain only on ERC-4337, with the
guardian keeping control afterwards), identity theft (the transferable tokens move the identity), Sybil cost (zero on
implicit creation, issuer-gated elsewhere) and on-chain VIN leakage (plaintext on four standards). An authorisation
gate standing where an authentication gate was needed was the one real vulnerability found, and its fix cost 77,584
execution gas.

**RQ3, conformance.** Yes, to a 94.3 % structural self-score and 335 of 336 external DID tests, through one resolver and
one issuer, with three deliberate deviations counted. The mismatches that remain are structural: RDF canonicalisation
and a registered cryptosuite have no natural EVM-key form, and a resolver that does not read chain state cannot be
scored on rotation or deactivation.

**RQ4, real-time feasibility.** Verifying a pre-issued credential against cached state costs 0.142 ms per warm message
[0.141, 0.143], 1.6× the PKI baseline, and on real SUMO traffic at most 7.3 % of any application's latency budget, with
hardware headroom from 8.5 to 46.7. Designs that read the chain per message cost forty times the cached path. The
cost of the cache is a revocation exposure of exactly k − 1 messages at a re-check interval of k, measured in messages,
seconds and traffic outcomes.

**RQ5, zero-knowledge privacy.** Feasible at registration (301,660 gas) and session time (18.42 ms to verify) and not per
message; the proof is 256 bytes and the circuit 3,498 constraints. Operating it safely needs a custodian that bounds
what verifiers learn by asking; the custodian built here holds leakage to 3.0 bits and misses its honest-service level,
a trade it makes visibly.

## 7.3 The hypotheses as they fell

| | Verdict | Basis |
|---|---|---|
| H1 creation | Supported (indicative, Lineage B): 10.4× between the ERC-1056 first key write and the ERC-721 mint; by construction against a per-identity deployment | Table 5.1 |
| H1 update | **Not supported**: 3.4× and 3.9× | Table 5.1 |
| H2 | Supported in the structural sense: 94.3 % on the thesis's checker, with the deviations counted | #4, #24 |
| H3 | Supported at the verification-step scope: 0.142 ms warm; 14.3 ms with a chain read per message | #27, #32 |
| H4 | Supported with a fidelity gradient: 5 of 5 on three backends, 3 of 5 on two; event-log cheapest, claim-based and purpose-built faithful | Table 5.3 |
| H5 first half | Supported: no total order on any pair of axes | Chapter 5 |
| H5 second half | **Not supported**: the hybrid is dominated on all six declared criteria | #36 |
| H6 | Partly supported: feasibility and the custodian's necessity hold; the custodian's pre-registered service level fails | #56–#62 |

The frozen chapter 1's "all five hypotheses supported" is withdrawn by this table.

## 7.4 Contributions, restated against the evidence

1. Nine standards and a profile on one task, with exact gas and a dominance analysis (Chapter 5; #25, #34–#36).
2. A W3C layer scored by two instruments (#4, #24).
3. Identity verification in the V2V path, in roadside infrastructure and in six SUMO applications, with
   pre-registered verdicts including two failures (#27, #44–#48, #63–#68).
4. A found-and-fixed attestation defect and an 81-entry defect log (#28; `docs/DEFECT_LOG.md`).
5. MOBI VID on five backends with recorded fidelity (`mobi_vid_backends.json`).
6. A lifetime model that reverses the creation ranking (#26, #30, #35).
7. A ZK-VIN tier and a custodian agent, evaluated as pre-registered (#56–#62).
8. A re-runnable testbed with a claim register, a defect log, pre-registrations and guards shown to fire (Appendix A).

## 7.5 Limitations

- Every latency is the identity cost alone on one host; the radio, medium access and network stack are excluded, and
  headroom does not transfer across hosts.
- Gas is from an in-process Hardhat network under the `osaka` schedule; the Sepolia witness was not run. Gas is
  EVM-defined, so this limits latency and inclusion claims, not gas.
- The ERC-4337 EntryPoint and LSP8 are minimal; their gas is a lower bound.
- The W3C score is a self-score of expressibility; the resolver of record does not read chain state.
- The ZK setup uses fixed entropy; no soundness claim is made. The anonymity set of the nullifier is not studied.
- The VIN cipher's key custody is out of scope, and one path on which a plaintext VIN can reach the chain is open (D64).
- A relayed replay to a receiver that never heard the original is not detected by a per-receiver cache (17 of 517,
  one seed).
- The lifetime cost is a model over an assumed event profile.
- The V2V campaign of record uses mock mobility; the CAV suite uses SUMO and was run after the thesis freeze.
- The PKI baseline has no permission model, so role-class attack and revocation results are SSI results only.
- Six defects remain open at low or medium severity and are named where they narrow a claim.

## 7.6 Future work

- Run the Sepolia witness (M2) and a second EVM chain to show gas invariance and measure inclusion latency.
- Give the CAV engine a trace export (decision CAV-3) and run the headroom arms on a dedicated host (CAV-2).
- Replace the fixed-entropy setup with a multi-party ceremony and study the nullifier's anonymity set; measure BBS+
  and SD-JWT on the hot path.
- Close D15 (guardian permanence) with a time-boxed guardian, and D64.
- Carry the Steward's leakage budget into a live red-team with human verifiers, and test the delegation chain on an
  ERC-8004 agent registry.
- Re-measure the nine contracts under the hub's pre-registered protocol so that Lineage A and B can share one table.

## 7.7 Closing

The thesis set out to tell a practitioner which standard should root a vehicle's identity. The code answers with a
procedure rather than a name: choose how identities come into being by what the fleet can afford over twenty years,
not at birth; choose where truth lives by who will check it; choose one signature scheme; cache, and decide how long,
knowing exactly what each second of staleness costs. The vehicle was the case. The custodian that operates its proofs
is the first step past it.

<!-- ===== A_artifact_map_and_reproduction.md ===== -->

# Appendix A — Artifact map and reproduction

Paths are relative to the repository root. Every command runs from a clean checkout after `npm ci` in
`1_blockchain-identity/` and `pip install -r requirements.txt` in `cv2x-testbed/`.

## A.1 Where each result comes from

| Result (chapter section) | Script | Result file | Register |
|---|---|---|---|
| Gas per operation, 9 standards (§5.2.1) | `1_blockchain-identity/scripts/benchmark_gas.js` | `4_comparison-framework/results/gas_comparison.csv`, `gas_benchmark.json` | #25 |
| Harness L1 crud, L2 lifecycle, L3 reads, L6 scale (§5.2.2–5.2.3, §5.7) | `1_blockchain-identity/benchmarks/` (`npm run metrics`) | `1_blockchain-identity/results/metrics/latest/` (`crud.json`, `tables/*.md`, `meta.json`) | #29–#31, #34–#36, #39, #49–#51 |
| MOBI VID backend sweep (§5.3) | `scripts/mobi_vid_backend_sweep.js` | `4_comparison-framework/results/mobi_vid_backends.json` | — |
| Scaling: marginal, lifetime, verify (§5.7) | `scripts/benchmark_scaling.js`; `cv2x-testbed/sumo/run_verify_scaling.py` | `4_comparison-framework/results/scaling_*.json` | #26 |
| V2V campaign (§5.4.1) | `cv2x-testbed/sumo/run_v2v_stats.py` | `cv2x-testbed/results/v2v_stats*.json` | #27 |
| Freshness-k (§5.4.2) | `cv2x-testbed/scripts/experiment_freshness.py` | `cv2x-testbed/results/freshness_*.md` | #32, #37, #52, #55 |
| PKI vs ERC-1056 through the provider interface (§5.4.2) | `cv2x-testbed/scripts/experiment_pki_vs_erc1056.py` | `cv2x-testbed/results/pki_vs_erc1056.md` | #21, #22, #23 |
| Infrastructure I1–I5 (§5.4.3) | `cv2x-testbed/sumo/infrastructure_layer.py`, `run_infra_stats.py` | `cv2x-testbed/results/infra_*.json`; `4_comparison-framework/results/infrastructure_gas.json` | #44–#48 |
| CAV scenario suite (§5.4.4) | `cv2x-testbed/cav/run_cav_stats.py`, `h6_retest.py`; `docs/cav-scenarios/make_atlas.py` | `cv2x-testbed/cav/results/*.json`, `results_h6/h6_retest.json`; `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` | #63–#68 |
| W3C checker (§5.5) | `cv2x-testbed/scripts/w3c_compliance_checker.py` | `cv2x-testbed/results/w3c_compliance.json` | #4 (#5 superseded) |
| External DID test suite (§5.5) | `docs/conformance/W3C_DID_TEST_SUITE.md` §8 | same | #24 |
| Security suite (§5.6.1) | `test/L2-identity-system/security/securityScenarios.test.js`, `attackHarness.js`; `scripts/security_scenarios.js` | `security-analysis/results/security_matrix.json` | #28 |
| attestEvent fix (§5.6.3) | `test/L2-identity-system/per-option/mobi/*` | register note | #28, D54 |
| Pseudonym pool (§5.6.4) | `scripts/experiment_pseudonym_pool.js` | `4_comparison-framework/results/pseudonym_pool.json` | #38 |
| Lifecycle parity M4 (§5.3) | `cv2x-testbed/scripts/experiment_lifecycle_parity.py` | `cv2x-testbed/results/lifecycle_parity.md` | #33 |
| Basic digital-identity set (§5.8) | harness, basic-set run | `results/metrics/latest/tables/basic_set.md` | #53, #54 |
| ZK tier (§5.9) | `5_zkp-agent-identity/bench/*`, `attacks/*` | `5_zkp-agent-identity/results/{zkvin_bench,gas_zk,sigma_bench,vin_bruteforce,attacks,manual_burden}.json` | #56–#62 |
| Union, mechanism matrix, demos (§6.3) | `sandbox/grand/run.py all` | `sandbox/grand/report/{GRAND_REPORT,asymmetry,L1-asymmetry,demos}.md` | — |
| Test totals (§5.10) | `npx hardhat test`; `pytest` | `sandbox/grand/report/GRAND_REPORT.md` | — |

## A.2 Commands

```
# contracts, gas, harness
cd 1_blockchain-identity && npm ci
npx hardhat test                                  # L1 + L2 Hardhat suites
node scripts/benchmark_gas.js                     # point benchmark -> 4_comparison-framework/results
npm run metrics                                   # harness -> results/metrics/<run>; promote to latest
node scripts/benchmark_scaling.js
node scripts/mobi_vid_backend_sweep.js
node scripts/experiment_pseudonym_pool.js

# W3C layer and testbed
cd ../cv2x-testbed && pip install -r requirements.txt
pytest                                            # L3 + L4 Python suites
python scripts/w3c_compliance_checker.py
python scripts/test_use_cases.py                  # 12 lifecycle use cases
python sumo/run_v2v_stats.py --seeds 1-30         # V2V campaign of record
python scripts/experiment_pki_vs_erc1056.py       # needs a Hardhat node on :8545

# CAV suite (SUMO 1.28.0 + libsumo)
python cav/run_cav_stats.py --arms main --seeds 1-30
python cav/h6_retest.py
python ../docs/cav-scenarios/make_atlas.py

# ZK tier
cd ../5_zkp-agent-identity && make bench           # circuit, prove/verify, gas, attacks

# everything
python3 sandbox/grand/run.py all
tools/prepush_check.sh                             # the CI gates, locally
```

## A.3 Continuous integration

| Workflow | What it enforces |
|---|---|
| `.github/workflows/test-contracts.yml` | Hardhat suites; a skipped test fails the job |
| `.github/workflows/benchmark.yml` | Re-runs the point benchmark and fails on any difference from the committed `gas_benchmark.json`; `docs/blueprints/make_blueprints.py --check` (212 locked values, 24 sheets) |
| `.github/workflows/w3c-compliance.yml` | Fails below 94.0 % |

## A.4 Run-of-record rules (from the register §5)

- A run of record has `dirty = false` for the producing code; `meta.json` records Hardhat and Node and must match
  the lockfile; the four measured-code hashes identify the run across rebases.
- Harness crud cells are modes over 36 iterations with `gasUsedRange`; `gasExecution` is net of calldata and refunds.
- Latency is descriptive only in the harness; the testbed's latencies are medians of per-run medians with bootstrap
  intervals, compared within one host and session.
- Superseded figures and the reason each was superseded are in register §5.D.

<!-- ===== B_number_register.md ===== -->

# Appendix B — Every number in this draft, with its source

Status is the register's at `172a99b` (default branch, 2026-12-11). Where the frozen chapters or the hub carry a different value, the last column
says so.

| Number | Where used | Source | Status | Note |
|---|---|---|---|---|
| 52,216 / 52,594 / 107,729 / 152,644 / 299,165 / 519,384 / 545,101 / 759,088 / 1,680,816 / 1,757,893 create gas | §5.2.1 | `gas_comparison.csv`; #25 | V | hub Table 6.7 agrees |
| 33.7× create spread | §5.2.1 | #25 | V | frozen ch.5 "~34×"; 32.2× is superseded (S) |
| +46,830 EntryPoint indirection (49,343 → 96,173) | §5.2.1 | #25 | V | 46,862 is superseded (S) |
| 3.4× / 3.9× update (ERC-721, ERC-725 vs ERC-1056) | §5.2.1 | `gas_comparison.csv` | V | |
| Deploy 958,726 / 2,787,288 / 2,871,435 / 1,670,271 / 4,370,866 / 456,294 / 1,531,487 | §5.2.1 | `gas_comparison.csv` at `e3a8014` | V | 2,787,276 (NatSpec run) is history; agrees with hub B-D-721 |
| Harness C1/U3 cells; +47,116; +27,622 | §5.2.2 | #34, #50 | V | |
| SSTORE footprints 1/4/5/13; lifecycle 8/9/92/83/149/21/38/42/37/81 | §5.2.3 | #49, #35 | V | |
| MOBI sweep gas 51,944 / 34,928 / 61,501 / 295,242 / 295,277; 54,843 delegate | §5.3 | `mobi_vid_backends.json` | file | pre-C2 attestation values |
| M4 parity 14.13 / 11.86 / 11.51 ms; 398,298 / 255,267 / 182,144 gas | §5.3 | #33 | V | |
| V2V 0.142 [0.141, 0.143]; 0.363 [0.355, 0.387]; 0.090; 0.210; 1,650,318; 210 | §5.4.1 | #27 | V | frozen ch.5 0.153/0.399/0.094/150 are S |
| Stage timers 0.259 / 0.167 / 0.126 / 0.097 ms; rogue 617/617, 517/517, 17/517 | §5.4.1 | Phase 5 run, seed 6 | indicative | one seed |
| Freshness 14.284 / 0.346 ms; t_eff = 0.346 + 13.938/k | §5.4.2 | #32 | V | |
| Probe 3.0–3.2 ms vs 14.1–14.8; 18.80 vs 5.85 ms (3.2×) | §5.4.2 | #37, #55 | V | |
| 15.513 vs 0.226 ms verify; 17.970 vs 3.691 ms register | §5.4.2 | #21 | V | |
| 596 B vs 1.08–1.11 kB | §5.4.2 | #23 | V | |
| I1 1.197 [1.193, 1.201] | §5.4.3 | #44 | V | frozen text 1.226; hub reads 1.197 as PASS, register says "at the edge of the band, not falsified" |
| I2 15 checks, 30/30; I3 0/4/24; I4 0, 52,582–52,606, 34,050, 51,754, 35,510, 35,062; I5 0.805 [0.800, 0.810] | §5.4.3 | #45–#48 | V | |
| CAV headroom and shares (Table 5.5), verdicts (Table 5.6), 5,438,171, 24/4/0, 157/180/22, 60.1 s, ≥ 34.9 s, 55 grants, 1.70 s, 0.936, 1.065/1.055, 50.9 %/41.2 % | §5.4.4 | #63–#68; `CAV_SCENARIO_ATLAS.md` | V | post-freeze |
| 94.3 %; 41/1/2 of 44; 93.2 % history; 28/28; 47/47 | §5.5 | #4, #5 | V | |
| 335/336 | §5.5 | #24 | V | |
| 43/43 defended, 11 n/a of 54 | §5.6.1 | #28 | V | |
| attestEvent 121,110 → 192,718 → 198,694 execution (receipt 222,058–222,082) | §5.6.3 | #28 | V | |
| Pseudonym pool 1,113,456 / 1,096,368; 0.76×; 60/60 linkable; 1,454,728 / 1,586,908 | §5.6.4 | #38 | V | |
| Dominance frontier; CVIN-Combined dominated on all six | §5.6.5, §6.1 | #36 | V | |
| 17,100 cold-slot step | §5.7 | #26; `scaling_marginal.json` | V | |
| Lifetime 1,450,146 / 1,865,183 / 9,831,477 / 9,858,020 / 11,692,104 | §5.7 | `scaling_lifetime.json` at `291a801`; #26 | V | 11,692,092 pre-NatSpec is history |
| Lifecycle 17 events: 1,050,809 … 5,797,561; 2.58× / 3.00× | §5.7 | #35, #30 | V | |
| 0.156 ms/neighbour, R² 1.0000, P* ≈ 641 | §5.7 | #26 | V | frozen ch.5 0.164 / 609 are S |
| Verify 0.186–0.190 ms to 16 claims, 0.301 at 32 | §5.7 | `scaling_verify.json` | file | |
| 112 RPC / 87 KB / 113.287 ms at h = 50 | §5.7 | #31 (run `291a801`) | V, descriptive | 153.786 ms (run `7a59058`) is history; agrees with hub B-res-h50 |
| Set A/B coverage; P1 34,206 / 50,992 / 71,764 / 72,369 / 119,996 / 294,628; X1 39,328 / 39,242 | §5.8 | #53, #54 | V | |
| 3,498 constraints, 3,505 wires; 398.6 ms; 18.42 ms; 301,660; 51,558; 500,396; 580,616; 256 B; 28,775; 3.58 s; 279,587/s | §5.9 | #56–#60 | V | |
| Narrowing 5 queries 30/30; 2.0 / 5.0 / ≤ 3.0 bits; < 90 % on 25/60, min 70.0 % | §5.9 | #61 | V (Sim) | |
| 7,268 and 92,623 field multiplications | §5.9 | #62 | counts V, times E | |
| Test totals 11 / 99 / 564 / 380 / 92 / 1,758 / 597 / 60 / 0 / 12 | §5.10 | `GRAND_REPORT.md` on the default branch (2026-12-11) | — | hub B-T-376 quotes 380's predecessor 376 (grand report `291a801`); same lineage, later date |
| 81 defect entries; 26 / 20 / 6 | §4.9, §6.3 | `DEFECT_LOG.md`; `section-feature-asymmetry.md` | — | 26/20/6 as of 2026-10-04 |
| 13 × 14 union; 11 × 9 = 99; 88/88; 54 / 52 / 29 / 16 functions | §6.3 | `sandbox/grand/report/` | — | |
| 0.054 ms P-256 vs 0.401 ms secp256k1 sign | §6.3 | #21 | V | |
| 7,517 Solidity lines | §4 | `wc -l` at `172a99b` | — | |

## B.1 Labels used by the hub for the same things

| This draft | Hub (Unified Option Crosswalk v1.0) |
|---|---|
| ERC-1056 (uPort-style) / vehicle profile | O1 / O1-vp |
| ERC-721 | O3 |
| LSP8 | O3-LSP8 |
| ERC-1155 | O2 |
| ERC-725 (734 shape) | O6-734 |
| ERC-725xy | O5-xy |
| ERC-735 | O6-735 |
| ERC-4337 | O7 |
| CVIN-Combined | O18 reference build |
| MOBI-VID-V2 | unnumbered application profile |
| RQ1 / RQ2 / RQ3 / RQ4 / RQ5 (this repository) | RQ2a gas / RQ2c security / RQ2b conformance / RQ-V verification step / RQ-V2 feasibility and RQ3a custodian |
| H1–H6 | the spoke's pre-stated expectations, reported in hub §6.9 |

## B.2 Where this draft and the hub drafts of 2026-11-21 differ

The full comparison, row by row with proposed rulings, is `HUB_RECONCILIATION_2026-12-12.md`. In short:

- I1: hub U6 §6.3.3 reports 1.197 as "inside the band, so I1 passes"; register #44 words the verdict "at the edge of
  the band, not falsified". This draft follows the register.
- `ZkVinGate.admit`: register #58 now 301,660 (re-run 2026-11-30); hub B-G-ZK 301,163 (superseded in this repository). Python tests 380 (default branch) vs hub 376 (`291a801`).
- Lifecycle ERC-735 (#35) 5,797,561 is not in the hub tables; the hub's Table 6.6 lifetime row for ERC-735 is the
  modelled 11,692,104, which agrees with this draft.
- The CAV suite (#63–#68) is not in the hub drafts; it reached the hub only as PR #1's source import.

<!-- ===== content-blocks/CB-01-ALT-1-the-thesis-as-one-table.md (alternate, extends Ch. 1 §1.3, §1.6; Ch. 7 §7.2, §7.3) ===== -->


# Chapter 1, closed by one table: question, hypothesis, instrument, result, verdict, row

§1.3 states five research questions and six hypotheses; §1.6 says where each is answered. This alternate replaces
§1.6 with a single table that carries each question from its hypothesis through the instrument that tested it to
the register row that holds the result and the verdict Chapter 7 reaches. A reader who finishes Chapter 1 then
knows the whole thesis's shape and can read the chapters in any order. It depends on CB-AUTH-1 only in that the
question and hypothesis wording in column two will follow the author's rewrite; the structure does not change.

## 1A.1 The table

| Question | Hypothesis | Instrument (Ch. 3) | Where measured | Result of record | Verdict (§7.3) |
|---|---|---|---|---|---|
| RQ1 gas and read-path cost across nine standards | H1: minimal-state ≥ 10× cheaper than rich-state for creation and update | point benchmark M1 (N = 30, σ = 0), metrics harness M1-H, footprint | §5.2 | #25, #34, #49 | creation supported (indicative, Lineage B); update **not supported** (3.4× to 3.9×) |
| RQ-S1, RQ-S2 scaling and lifetime | (extension of H1) | population sweep, 15-year model | §5.7 | #26, #30, #31, #35 | marginal cost constant in history; lifetime ranking reverses |
| RQ2 security against the V2X threat model | (no numeric hypothesis; H5 first half) | executable attack suite, threat matrix | §5.6 | #28, #36 | 43 of 43 defended where expressible; no architecture best on all axes; one real defect found and fixed |
| RQ3 W3C conformance | H2: ≥ 90 % aggregate compliance reachable | internal checker, external DID test suite | §5.5 | #4, #24 | supported in the structural sense (94.3 %; 335 of 336) |
| RQ4 real-time feasibility | H3: off-chain verification meets the V2V budget; chain-read designs do not | V2V harness (30 seeds, PKI baseline), freshness-k, I1–I5, CAV suite on SUMO | §5.4 | #27, #32, #37, #44–#48, #63–#69 | supported at the verification-step scope (0.142 ms warm; 14.3 ms with a chain read); H-2 and H-6 failed as registered |
| H4 MOBI VID across backends | H4: realisable on every backend; cheapest on event-log, most faithful on claim-based, hybrid best on fidelity per gas | five-backend lifecycle, parity against a centralized registry | §5.3 | #33, `mobi_vid_backends.json` | supported with a fidelity gradient (5 of 5 on three backends, 3 of 5 on two) |
| H5 the frontier | H5: no standard dominates; a hybrid sits on the frontier | six-criterion dominance analysis | §5.6.5, §6.1 | #36 | first half supported; second half **not supported** (hybrid dominated on all six) |
| RQ5 zero-knowledge privacy and its operation | H6: feasible at registration and session time, not per message; safe operation needs a bounded custodian | ZK-VIN bench and gate, narrowing attack, Steward with pre-registered Z-E1 to Z-E7 | §5.9 | #56–#62 | partly supported: feasibility and the custodian's necessity hold; the custodian's service level **fails** |

## 1A.2 What the table replaces and what it adds

It replaces §1.6's organisation paragraph, which says the same by chapter, and it moves the §7.3 verdicts to the
front of the thesis, where the frozen chapter 1's "all five hypotheses supported" used to stand. That sentence is
withdrawn by §7.3; putting the verdict column here withdraws it in the place it was made. The cost is that a
reader meets two "not supported" and one "fails" before any evidence; the draft's position is that this is the
right order for a thesis whose method chapter argues for pre-registration, and the alternative is to keep the table
without its last column and let §7.3 hold the verdicts.

<!-- ===== content-blocks/CB-02-ALT-1-where-the-state-lives.md (alternate, extends Ch. 2 §2.2, Ch. 4 §4.2, Ch. 6 §6.1) ===== -->


# The nine substrates, sorted by one question: where does the identity state live?

§2.2 introduces the nine standards by their design and what "create an identity" means in each. This alternate
asks one question of each standard, where the state that a verifier must trust actually sits, and lets that
question order the chapter. The order it produces is the cost order Chapter 5 measures, and the feature order
Chapter 6 argues from, which is the reason to try it.

## 2A.1 The question

A verifier that receives a vehicle's signed message must decide whether the signing key belongs to the claimed
identity now. Whatever the standard, that decision reads some state. The state can be:

1. **in the log** (events emitted by a registry; nothing in contract storage names the identity);
2. **in a token's storage slot** (a mapping keyed by token id or by a `bytes32` derived from the VIN);
3. **in a contract that is the identity** (one deployed account per vehicle, with its own key set);
4. **in a smart account validated by a third party** (an EntryPoint that runs the account's validation code);
5. **split** (keys in the log, claims in storage, under one owner gate).

Each placement fixes what a write costs before any measurement, because each fixes how many storage slots change,
and fixes what a verifier must do to read, because each fixes how many calls or log scans rebuild the identity.

## 2A.2 The five placements and the nine standards

| Placement | Standards | A write touches | A verifier reads | Measured in |
|---|---|---|---|---|
| Log | ERC-1056 | zero or one slot (the `changed` pointer) plus an event | the event history, or a resolver's cache of it | #25 create and update columns; #26 lifetime |
| Token storage | ERC-721, LSP8, ERC-1155 | the owner slot, a balance slot, and for LSP8 a data slot keyed by the VIN hash | one or two `view` calls | #25 mint rows; #49 footprint |
| Identity-as-contract | ERC-725, ERC-725xy, ERC-735 | a new contract at creation, then key or claim slots in it | a call to the vehicle's own contract | #25 deploy column; #35 lifetime (ERC-735 highest) |
| Smart account | ERC-4337 | a new account plus EntryPoint bookkeeping per UserOperation | the account's validation path, through the EntryPoint | #25, #35 |
| Split | CVIN-Combined | as the log for keys; as storage for claims | the log for keys, storage for claims | #25, #35 |

Two consequences follow without a measurement. Creation is cheapest where it writes least, so the log placement
creates for the cost of an event and the identity-as-contract placement creates for the cost of a deployment, and
nothing in between can change that order. Lifetime cost depends on the mix of operations, because a placement that
is cheap to create can be expensive to read back if the verifier must scan a log, which is why Chapter 5 measures a
17-event lifecycle (#35) and a 15-year projection (#26) rather than a single operation.

## 2A.3 What the placement decides besides cost

- **Revocation.** In the log placement, revoking is another event; a verifier that cached the log is stale until
  it re-reads (§2.4.3, §6.4, register #32 and #37). In token and contract placements, revocation is a slot write
  that the next `view` call sees.
- **Portability.** A token moves by `transferFrom`; an identity-as-contract moves by changing its key set; a log
  identity moves by `changeOwner`. The MOBI VID profile (§2.3, §4.2.7) needs the second: a vehicle changes owner
  without changing VIN.
- **Claims and attestations.** Only the contract and split placements hold third-party claims on-chain (ERC-735,
  CVIN-Combined). The others carry claims off-chain as verifiable credentials (§2.1.2) and anchor at most a hash.
- **Delegation.** The log and smart-account placements have delegation in the standard (`addDelegate`, session
  keys); the token placements add it as an approval; the contract placements add it as a key purpose.

These four rows are the feature-asymmetry matrix of §6.3 read along one axis.

## 2A.4 Why this ordering is not the one the draft uses

§2.2 orders by standard number because readers arrive knowing the standards by name. The placement ordering is
better for a reader who wants to predict Chapter 5 from Chapter 2, and worse for a reader looking up ERC-735. The
two can coexist: §2.2's table stays, and this block's table 2A.2 becomes a second table or a figure beside it, with
the column "Measured in" as the chapter's forward reference. No new number is introduced; every cell points at a
register row the draft already cites.

<!-- ===== content-blocks/CB-03-ALT-1-what-the-rules-caught.md (alternate, extends Ch. 3 §3.2, §3.11 (an alternate telling of the methodology through the defects its rules caught)) ===== -->


# What the rules caught: the methodology told through its own failures (alternate to Ch. 3 §3.2 and §3.11)

Chapter 3 states the measurement discipline as rules: condition tags, a claim register with a status per row, a run
of record on a clean tree, a stale-figure checker, pre-registration before a run. Stated as rules they read as good
intentions. This block tells the same methodology the other way: as the list of things the rules caught in this
repository, taken from the defect log's sections F and G (the adversarial review of 2026-10-09 and the audit that
closed work milestone WM-1 on 2026-10-10), with the rule each one belongs to. Every item is a defect in the thesis's
own apparatus, not in a contract. A committee reading §3.11's threats to validity may find this the more convincing
form.

## The register kept values the harness had already moved (D43, D44, D50, D58)

**Rule 1 (register status).** Six V rows (#29, #30, #34–#36, #39) still carried pre-merge harness values after the
harness was re-run on 2026-10-09; ERC-735 creation read 1,535,776 where the run of record said 1,757,881 (D43). The
stale-figure checker had been told to stop flagging 1,535,776 (superseded) on the strength of the stale row (D44). Seven more V rows
rested on producing code that had changed after the stamped commit, and said nothing about it (D50). Row #31 quoted
ERC-1056 resolution at h = 50 as "≈65–71 ms" (superseded) where its run of record read 103.177 ms (D58). What came out of it:
status V now means re-executed on the trunk with a stamp, the stamp inventory column names the code that changed, and
§5.D of the register lists every superseded value so that a reader meeting one in old text can place it.

## The "dirty tree" flag could never be true (D33, D49)

**Rule 2 (run of record on a clean tree).** The run stamp in three producers used repository-relative pathspecs from a
subdirectory, so `git status` was asked about paths that did not exist and the flag was always clean (D33). After the
fix, code outside the scoped paths (the security harness, the testbed scripts, post-processing) still did not mark a
run dirty (D49). The stamp now anchors at the repository root and the scope is listed in the header of every result
file; `check_stamps.py` reads it back, and its own inventory had the negation of `tree_clean` inverted (D34). The rule
that every result file carries `code_clean` and `tree_clean` as two separate booleans is the residue of these three.

## The stale-figure checker let live stale figures pass (D35, D48)

**Rule 3 (no superseded figure in live text).** The checker scanned 7 files; a history marker matched as a substring
("old " inside "cold "), number formatting let 1,535,776 through as 1535776, and one value it called stale was current
(D35). In its third round, test-count phrasings ("217 tests", "369-test") were not matched and an ordinary word
excused a whole line (D48). It now scans 310 files, with a pending list for the frozen chapters whose fix is a hub
import (35 pending at `99bb5e7`), and its `stale_numbers.yaml` carries rounded and arrowed forms. The appendices in
this draft are generated and checked for the same reason: a hand-copied table is a stale figure waiting to happen.

## "Deterministic" without "for fixed inputs" (D45, I4 amendment A4)

**Rule 4 (gas is exact for fixed inputs, and inputs include the keys).** Gas was called "deterministic, byte-identical"
without the qualifier; I4's two-run range understated the spread because the keys were random (D45). The
pre-registration's amendment A4 fixed the key seed before the registered re-run and I4 was reported over 30 runs; the
12-gas calldata zero-byte phenomenon (CB-MN-1) is what the rule was missing. The gas charter (`GAS_CHARTER.md`, Appendix
F.5) lists the 33 harness cells that vary and why.

## A hypothesis called "Pareto-optimal" without its scope (D46)

**Rule 5 (a verdict carries its scope).** Chapter 7 called H5 Pareto-optimal without the six-criterion scope that
register #36 requires. The row now names the criteria and the finding is reported as "H5 first half supported, second
half not", which is how §7.3 of this draft states it.

## Tests that could not fail (D55, D47, D56)

**Rule 6 (a count is a result only if a guard would notice its fall).** VC proof options were not pinned, so a mutant
that changed the signing payload passed 358 tests; odometer rollback had no positive test; forged attestations were
untested (D55). No guard noticed a deleted test or demo, and pull requests ran no CI (D47). `npx hardhat test` rewrote
tracked report files as a side effect, so a test run could change a result (D56). The test counts in §5.1 (564 and
380) are guarded by `check_test_counts.py` because of D47; the security matrix is written to an untracked run
directory because of D56; the grand report's 92 demos exist because of D55.

## The register and the chapter disagreed on the same number (D59, D60, D62)

**Rule 7 (one source per number).** Chapter 6 said 90 injected attacks (3 × 30; superseded) where the result file said 150 (D59);
row #33's headline latencies came from a first run whose bytecode was gone, with the committed files holding a second
run (D60); a scope-change entry cited the parity result as #30 where it is #33 (D62). The convention that every number
in this draft carries its row, and that Appendix B lists them all, is the answer to these three, and the hub
reconciliation sheet of 2026-12-12 is the same rule applied across two repositories.

## What this list is for

Section 3.11 names threats to validity in the usual categories. This list is the evidence that the apparatus was
tested against itself and found wanting fourteen times in two days, and fixed. A reader who wants to know whether a
number in this thesis can be trusted should ask which of these rules protects it and look for the row.

⟦AUTHOR: whether this replaces §3.11's prose or becomes §3.12; and whether to name the reviewer passes (after-action
reports 11 and 12) as the methodology's own audit, in your words.⟧

<!-- ===== content-blocks/CB-03-ALT-2-threats-as-a-matrix.md (alternate, extends Ch. 3 §3.11, Ch. 1 §1.5, Ch. 7 §7.5) ===== -->


# Threats to validity as a matrix: threat, what was done about it, what remains, where it bites

§3.11 names five threat classes in a paragraph each; §1.5 draws the boundaries of the evidence; §7.5 lists eleven
limitations. The three sections say the same things from three distances. This alternate folds them into one table
with four columns, so that an examiner can see for every threat whether it was *controlled*, *measured*, *bounded by
a rule* or *left open*, and which result it narrows. Nothing is added; the sections are re-cut.

## 3B.1 The matrix

| # | Threat | Class | What was done | Residual | Result it narrows |
|---|---|---|---|---|---|
| T1 | The six-operation set is an intersection; it prices what every standard can do and is silent on the rest | construct | asymmetry treated as a result (§6.3, `CB-06-1-asymmetry-tables.md`); the basic digital-identity set (#53, #54) adds a second, wider set | a standard's native strengths outside both sets are described, not priced | RQ1 ranking |
| T2 | Comment-only changes move gas through the metadata hash (12-gas class, `CB-MN-1-twelve-gas.md`) | internal | every figure names its commit; `benchmark.yml` fails on any changed value | none for reported figures; a reader comparing across commits must read the commit | every gas figure |
| T3 | Three fixtures give three ERC-1056 creation figures (#25 point, #29 harness, #22 testbed) | internal | the text names the fixture every time; fixtures are never mixed in one table (rule, §3.4.3) | a reader quoting one figure without its fixture | RQ1 |
| T4 | Hardhat in-process is not a public chain | external | gas is EVM-defined, so the gas claims stand; latency and inclusion claims are scoped to the local chain; the Sepolia witness (M2) is prepared | inclusion latency unmeasured; the witness run not executed | RQ4 chain-read arms (#32); nothing in gas |
| T5 | Mobility is simulated (mock in the V2V campaign #27; SUMO in the CAV suite #63) and the radio, medium access and network stack are excluded | external | stated as a lower bound on end-to-end latency (§1.5); cryptography is real in every figure | end-to-end latency unknown; the identity share of budget is a floor | RQ4 |
| T6 | Latency does not transfer across hosts (up to 40 % between sessions, §5.4.4) | external, statistical | the latency charter forbids cross-host comparison; headroom compared within one session only | an absolute headroom number is host-relative | H-2, H-9, H-10 |
| T7 | Gas has no variance; latency intervals are bootstraps of a median over 30 runs | statistical | intervals reported with every latency median; N stated | intervals describe this host and these seeds | every latency figure |
| T8 | The frozen chapters carry figures the register has since superseded | reporting | this draft uses current rows only; Appendix B lists each change; the stale-figure checker fails on a superseded value quoted without a history marker | the frozen text itself is not corrected (THESIS_FREEZE) | reading the two volumes together |
| T9 | The ERC-4337 EntryPoint and LSP8 are feature-minimal | construct | stated; their gas is a lower bound on a full implementation | the ranking of these two columns could move with a full implementation | RQ1 columns 4337, LSP8 |
| T10 | The W3C score is a self-score by a checker over documents the code emits | construct | second instrument: the external DID test suite, 335 of 336 (#24); deviations counted | no third-party certification | RQ3 |
| T11 | The ZK trusted setup uses fixed entropy; nullifier anonymity set not studied | construct | no soundness claim made; figures are performance characterisation | soundness and anonymity unaddressed | RQ5 |
| T12 | The PKI baseline has no permission model | construct | role-class attack and revocation results reported as SSI-only | PKI role results absent; H-4 and H-5 are one-sided comparisons | H-4, H-5, I2 |
| T13 | A relayed replay to a receiver that never heard the original is not caught by a per-receiver cache (17 of 517, one seed) | internal | reported as found; not re-thresholded | one attack class with a known gap | H-4's reasons column |
| T14 | The lifetime model assumes an event profile | construct | the profile is stated and the model re-runnable (#26) | a different fleet profile gives a different reversal point | RQ-S2, #26 |
| T15 | Six defects remain open at low or medium severity | internal | each named where it narrows a claim (§4.9; Appendix G) | D15 guardian permanence, D53, D57, D60, D61, D64, D65 | per defect |
| T16 | The CAV suite ran after the freeze | reporting | labelled post-freeze wherever cited (#63–#69) | the frozen volume does not contain it | the hub's Ch. 6/7, if it imports |

## 3B.2 Reading the matrix

Of sixteen threats, four are *controlled* by a rule a machine enforces (T2, T3, T8, T6's charter), five are
*measured or bounded* by a second instrument or a stated bound (T1, T5, T7, T10, T14), and seven are *left open and
named* (T4, T9, T11, T12, T13, T15, T16). None is undisclosed. The pattern is the one the method chapter argues for:
where a threat could be turned into a check, it was; where it could not, it is named next to the result it narrows,
so the reader meets it there and not only here.

## 3B.3 Placement

The matrix can replace §3.11 outright (the paragraphs survive as the "What was done" column), with §1.5 and §7.5
reduced to pointers at it. The alternative is to keep all three and add the matrix as an appendix table; that
costs a page and buys nothing the three sections do not already say.

<!-- ===== content-blocks/CB-04-1-contracts-walkthrough.md (continued, extends Ch. 4 §4.2) ===== -->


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

<!-- ===== content-blocks/CB-04-ALT-1-what-the-tests-prove.md (alternate, extends Ch. 4 §4.8, §4.9; Ch. 5 §5.10) ===== -->


# Chapter 4, told by what each test suite proves

The implementation chapter is written layer by layer (§4.1 to §4.7), with the tests at the end (§4.8). This
alternate inverts it: it takes each test suite of record and says what claim in the thesis would be unsupported if
that suite were removed. It suits a reader who trusts code only as far as it is exercised, and it makes the
"nothing skipped" rule (§4.8) load-bearing rather than decorative. Counts are those of the grand report of record
regenerated 2026-12-11 on the default branch (§4.8, §5.10).

## 4A.1 The suites, and the claim each one carries

| Suite (count of record) | What it exercises | Thesis claim it carries | If removed |
|---|---|---|---|
| L1 identity mechanisms, Hardhat (99 passing) | each of the nine contracts' create, update, delegate, revoke, transfer paths in isolation | that the nine implementations do what §4.2 says, so that the gas table (#25) compares like with like | the gas table would compare nine contracts whose operations are only asserted equivalent |
| L1 + L2 per-option, regression and security, Hardhat (564 passing) | option-by-option behaviour of every contract, the regression tests for each defect fixed, the 43 security scenarios (#28) | that every high-severity defect in the log is closed by a test, and that "43/43 defended" means reverted with the documented reason | the defect log would be a list of promises; the security result would be a one-off run |
| L3 + L4 Python (380 passed) | the testbed's providers and use cases, the W3C checker, the comparison framework's readers | that the latency campaign (#27) measured the code path described in §4.4.2, and that the 94.3 % score (#4) is computed by code that is itself tested | the V2V and conformance results would rest on scripts with no test of their own |
| Demos (92, 1,758 steps, 597 transactions, 0 failures) | every documented operation of every contract run against a live local chain, with the expected revert reasons | that the contracts walk-through (`CB-04-1`) describes executable behaviour, including the flagged steps that are expected reverts | the walkthrough's typed "Reading" lines would be unverified prose |
| Lifecycle use cases (12 of 12) | the MOBI VID I and II lifecycles end to end across backends | that H4 (§5.3) compares full lifecycles, not single calls | the backend comparison would be a per-operation table only |

## 4A.2 The guards

Three workflows run on every push (§4.8), and the local pre-push script runs the same gates. Each is a guard on a
thesis number, not on code style.

| Guard | Protects | How it fails |
|---|---|---|
| `test-contracts.yml` | the "nothing skipped" totals (§5.10) | a skipped or pending test fails the job |
| `benchmark.yml` | the point benchmark (#25) and the blueprint data lock | any gas value that differs from the committed `gas_benchmark.json` fails |
| `w3c-compliance.yml` | the conformance score (#4) | a score below 94.0 % fails |
| `tools/prepush_check.sh` | every generated document, the register's internal consistency, the stale-figure scan, the content-block generators of this directory | any `--check` that finds its emitted file stale, any register row whose source disagrees, any superseded figure quoted without a history marker |

Rule 1.3.11 of the style guide requires that every guard be shown to fire on a broken version before it counts as
evidence; §4.8 states that this holds for the three workflows. For the content-block generators added in 2026-12
the probe was the same each time: the generator's `--check` run against the committed copy after an upstream
re-run of the testbed, which it reported stale (the 2026-12-21 refresh of `CB-04-1` and `CB-06-1` after a 12 to 36
gas movement is the most recent instance, recorded in `WORK_PATHS.md` §0).

## 4A.3 The defect log as the sixth suite

§4.9 reads the defect log as a result. In this ordering it is the suite that exercised the *writing*: 81 entries
found by the verification passes, the demos, the audits and the pre-registered re-runs. Every high-severity entry
is closed by a regression test in the layer that owns the path, so each is also a row of the second suite above.
The six that remain open at low or medium severity are named where they narrow a claim. Appendix G
(`CB-APP-G-defect-log.md`) lists all 81 with the figure each one changed, marked as history.

## 4A.4 What the ordering costs

The layer ordering of §4.1 to §4.7 explains how the system is built; this ordering explains why its numbers can be
believed. A thesis needs both, and the second is shorter. The recommended placement is as §4.8 expanded into a
section of its own with tables 4A.1 and 4A.2, leaving §4.1 to §4.7 as they are; the alternative, leading Chapter 4
with this block, suits the paper cuts more than the thesis.

<!-- ===== content-blocks/CB-05-1-cav-per-scenario.md (continued, extends Ch. 5 §5.4.4) ===== -->


# The six CAV scenarios, one page each (continued from Ch. 5 §5.4.4)

Every number below is the atlas's (`docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`, generated from the runs of record):
the median over 30 seeded runs with the 95 % bootstrap interval of the median in brackets, on one host (Xeon 2.10 GHz
× 4, Python 3.13.18, SUMO 1.28.0 through `libsumo`). Latencies are the identity cost alone over an ideal radio, so
they are lower bounds on the total. *Headroom* is the largest slowdown of every verification at which the p99
arrival-to-verified time stays inside the class budget with the receiver's utilisation below 1 (`cav/vqueue.py`);
*share* is the p99 identity cost of a class divided by its budget. Budgets and rates come from `REQUIREMENTS.md` §1–2
and are whole end-to-end budgets, of which identity is one consumer. The atlas's own tables are not repeated where a
pointer serves; what each page adds is the scenario read on its own.

## C1 — Truck platoon under CACC, with a join

**Traffic.** Six trucks hold a 0.6 s time gap under SUMO's CACC model (Milanés et al. 2014 gives 0.6 s as the shortest
CACC gap). A seventh truck approaches the tail and asks to join. Neighbours in range: 13 (max 17).

**Messages and budgets.** BSM at 10 Hz, budget 100 ms (R-BSM, 3GPP TS 22.185). Platoon control message (PCM) at
30 Hz, budget 10 ms (R-PLATOON, TS 22.186 Table 5.2-1, highest degree of automation). Join request and
acknowledgement, budget 10 ms, event class without a threshold.

**Roles.** PCMs and the join exchange are role-class: a member holds a platoon credential listing the message types it
may sign. The leader answers only a verified, permitted request; the joiner switches to CACC only on a verified answer.
That is a gated action. The PKI baseline has no permission model, so for PCMs its figures are authentication only.

**Attacks.** A passenger car holding a platoon credential from an authority nobody trusts sends PCMs and a join
request. `ghost_member_pcm` 5,490 of 5,490 refused (all attack counts: #64), `ghost_join_request` 1,830 of 1,830, reason `credential_invalid`,
in each of the three arms. 0 unauthorised joins.

**Main arm.** Per-class (deliveries per run; warm verify PKI / SSI; p99 sign+verify PKI / SSI; headroom PKI / SSI):

| Class | Deliveries | Warm verify ms | p99 ms | Headroom |
|---|---|---|---|---|
| BSM (100 ms) | 46,632 | 0.098 / 0.150 | 0.321 / 0.670 | 26.7 / 15.1 |
| PCM (10 ms) | 52,800 | 0.099 / 0.180 | 0.318 / 0.729 | 19.0 / 10.2 |
| PJOIN, PJOIN_ACK (10 ms) | 1 each | 0.107 / –, 0.103 / – | 0.187 / 0.672, 0.189 / 0.626 | – |

Scenario headroom is the PCM's: PKI **19.0** [17.8, 19.9], SSI **10.2** [9.8, 10.9], ratio 1.84 [1.81, 1.88]. The PCM
share is the suite's largest, 3.2 % / 7.3 % (PKI / SSI) of 10 ms. The time gap held is 0.69 [0.69, 0.70] s; the join
is granted on a verified request in 29 of 30 runs (one run had no request).

**Comparison arms.** `refresh_k30` and `refresh_k1` re-check the signer's credential every 30th or every message. At
the revocation of member p3 (H-5): with k = 30 the worst receiver accepted 15 (max 24) further role messages, 0.80 s;
with k = 1, none. With no re-check (`main`) the role layer kept accepting for the rest of the run: 450 messages,
15.00 s, 5 receivers still accepting at the end (H-6, read with amendment A2 and H-6b: no *trusting* receiver refused
and all 22 *late* receivers refused the first message). A re-check on every message costs headroom: PCM headroom falls
to 50.9 % of its value under SSI (a registry look-up per message) and 41.2 % under PKI (full certificate validation).

**Reported without a hypothesis.** The extra-cost table: a status check of +10 ms on first contact or re-check takes
the PCM's SSI headroom from 10.2 to 0.7; +100 ms cannot be met at any hardware speed.

**Limits specific to C1.** The 10 ms budget is the tightest in the suite and belongs to the highest automation degree;
TS 22.186 allows 20–25 ms at lower degrees (`REQUIREMENTS.md` §3). The main arm was run twice (amendment A1); the
first session's SSI headroom was 7.3 [7.1, 7.4] against 10.2 of record, which is the size of the host effect.

## C2 — Hard-braking warning on a highway

**Traffic.** Highway flow; one vehicle brakes hard and repeats an event warning at 10 Hz while decelerating (ETSI TS
101 539-2 OR12 for the 10 Hz). Followers brake by SUMO's own car-following model whether or not a warning arrives, so
the scenario gates no action. Neighbours in range: 7 (max 12).

**Messages and budgets.** BSM at 10 Hz, 100 ms. EEBL warning, budget 50 ms (R-EVENT, 5GAA Day One Deployment Guide
Table 5, event BSM with the critical flag), event class without a threshold (528 deliveries per run).

**Roles.** None: both messages are vehicle-class and both stacks verify them.

**Attacks.** `replay_after_2s`, `replay_in_window`, `tampered_warning`: 150 of 150 refused each, under PKI and under SSI
(these layers give no reason string).

**Main arm.**

| Class | Deliveries | Warm verify ms | p99 ms | Headroom |
|---|---|---|---|---|
| BSM (100 ms) | 31,228 | 0.094 / 0.139 | 0.415 / 0.856 | 76.4 / 46.7 |
| EEBL (50 ms) | 528 | 0.093 / 0.138 | 0.358 / 0.743 | 67.0 / 40.7 |

Scenario headroom PKI **76.4** [70.4, 78.9], SSI **46.7** [43.0, 48.4], the suite's largest: the light traffic leaves the
verifier nearly idle. Ratio 1.63 [1.60, 1.65].

**Reported without a hypothesis.** Where the warning lands: 10 [10, 10] receivers hold a verified warning per run, 6 of
them behind the braking vehicle, 4 of those with a positive stopping margin at a 1.0 s reaction time and 4.5 m/s²
(both the suite's own working figures). The warning's identity cost at p99 is 0.74 ms under SSI; at 33 m/s that is
2.5 cm of travel.

**Limits specific to C2.** No action is gated, so nothing about collision outcomes follows. ETSI's 300 ms warning
latency and 80 ms receiver share (`REQUIREMENTS.md` §3) are not used as budgets; against the 80 ms share the BSM
headroom would be about 0.8 of the quoted value, and the atlas does not quote it for that reason.

## C3 — Signalised intersection with SPaT and MAP

**Traffic.** One signalised junction; every third departure is a receiver. A roadside unit at the junction broadcasts
the signal phase and timing (SPaT, 10 Hz, CTI 4501) and the map (MAP, 1 Hz); the SPaT content is the real state of
SUMO's signal. Neighbours in range: 19 (max 39).

**Messages and budgets.** BSM 100 ms; SPaT and MAP 100 ms (R-SIGNAL, 5GAA Table 5). SPaT is high-rate (4,254
deliveries); MAP is an event class (426).

**Roles.** SPaT and MAP are role-class: an RSU credential names the intersection it may speak for and the message types
it may send.

**Attacks.** Four, each refused by the role layer for its own pre-registered reason, 3,690 of 3,690 each: `rogue_rsu`
(authority nobody trusts) `credential_invalid`; `tampered_spat` (state changed after signing) `wrong_key`; `other_rsu`
(a genuine RSU of another intersection) `binding`; `map_only_rsu` (permitted MAP only, sending SPaT) `not_permitted`.

**Main arm.**

| Class | Deliveries | Warm verify ms | First contact ms | p99 ms | Headroom |
|---|---|---|---|---|---|
| BSM (100 ms) | 99,978 | 0.096 / 0.142 | 0.246 / 0.430 | 0.425 / 0.862 | 19.9 / 12.7 |
| SPAT (100 ms) | 4,254 | 0.097 / 0.171 | 0.248 / 0.450 | 0.417 / 0.886 | 20.4 / 13.1 |
| MAP (100 ms) | 426 | 0.099 / 0.175 | 0.239 / 0.457 | 0.409 / 0.901 | – |

Scenario headroom PKI **19.9** [19.3, 20.6], SSI **12.7** [12.2, 13.1], ratio 1.59 [1.55, 1.63]. The SPaT share is 0.4 % /
0.9 %, the same as the BSM's: the infrastructure message costs what a vehicle message costs, which is what the
testbed's I1 experiment found at a ratio of 1.197 (#44) and this suite finds again inside an application.

**Reported without a hypothesis.** First contact with the signal: a receiver first holds a verified SPaT 289.1
[289.1, 289.1] m before the stop line (the closest over all runs 288.2 m), close to the 300 m radio range; first-contact verification takes 0.43 ms (SSI) and 0.28 ms (PKI).

**Limits specific to C3.** CTI 4501's own bound is on SPaT broadcast latency against the signal (≤ 300 ms), not on
verification; the 100 ms is 5GAA's packet delay budget used as the envelope.

## C4 — Emergency-vehicle signal preemption

**Traffic.** An arterial with three signals. The emergency vehicle obeys the signals, so any time it gains is
preemption's. Within range of the next signal it sends a signal request (SRM) once a second (the suite's own figure;
no sourced rate was found). An ordinary car, the intruder, sends the same requests with an emergency credential from
an authority nobody trusts. Neighbours in range: 18 (max 45).

**Messages and budgets.** BSM 100 ms (172,804 deliveries, the suite's second-largest load). SRM and SSM 100 ms
(R-SIGNAL), event classes of 37 deliveries each.

**Roles.** The controller grants green on the requester's approach only for an SRM that verifies under the role layer
with a credential permitting SRM, and answers with a signal status message (SSM). The green is held 6 s (own figure).

**Attacks.** `unauthorised_preemption`, refused `credential_invalid` in all five arms: 2,625 (main), 2,719
(no_preemption), 1,718 (accept_all, where the role layer still records the refusal and the controller acts regardless), 2,445
(revocation_k5), 2,024 (revocation_kinf), each sent = refused.

**Main arm.** BSM warm verify 0.093 / 0.144 ms, p99 0.298 / 0.609, headroom PKI **24.9** [24.8, 25.9], SSI **16.0**
[15.8, 16.5], ratio 1.55 [1.55, 1.56], the suite's smallest ratio. SRM headroom 37.2 / 24.1; SSM 25.6 / 16.2.

**Comparison arms: the physical effect of the check (H-7, H-8).**

| Arm | EV travel time, s | EV waiting, s | Grants to the intruder per run | Cross-street mean waiting, s |
|---|---|---|---|---|
| main (verified preemption) | 60.1 [60.1, 60.2] | 0.0 | 0 | 6.99 [6.85, 7.32] |
| no_preemption | ≥ 95.0 (30 of 30 unfinished; counted as 95) | 30.7 [30.7, 30.8] | 0 | 7.07 [6.99, 7.31] |
| accept_all (no identity check) | 60.1 [60.1, 60.2] | 0.0 | 55 | 8.74 [8.54, 9.04] |

Paired by seed, preemption saves at least 34.9 [34.8, 34.9] s; removing the check lets the intruder take 55 greens at
3 signals per run and adds 1.70 [1.66, 1.83] s of mean waiting on the cross streets. The identity check is what stops
the intruder, and its absence has a measurable traffic cost. These three arms report counts and outcomes only; their
latency figures are not results (they ran three at a time).

**Revocation.** With the EV's role revoked before the second signal: `revocation_k5` worst controller accepted 1 (max 4)
further requests, 3.60 s (H-5 PASS); `revocation_kinf` 8 (max 12), 11.10 s, one controller still accepting at the end.

**Limits specific to C4.** The no-preemption travel time is censored at the run's end, so the saving is a lower bound.
The intruder's grant count depends on the 6 s hold and the 1 Hz request rate, both own figures.

## C5 — Cooperative on-ramp merge

**Traffic.** A vehicle on the ramp, a fixed distance short of the merge point, asks the mainline vehicle that will
arrive just behind it to open a gap; that vehicle eases off only for a request that verifies and answers; the merger
records the agreement only for a verified answer. Neighbours in range: 17 (max 26). 12 [11, 12] requests per run,
12 [11, 12] agreed.

**Messages and budgets.** BSM 100 ms (179,426 deliveries, the suite's largest). Manoeuvre request and answer
(MCM_REQ, MCM_ACK), budget 10 ms (R-MANOEUVRE, TS 22.186 Table 5.3-1, cooperative lane change, higher automation),
event classes of 12 deliveries each.

**Roles.** None: both manoeuvre messages are vehicle-class, so both stacks verify them. The check that the answering
identity is the vehicle addressed is an application check outside the identity layers and is stated as not covered.

**Attacks.** `replayed_answer` (a genuine answer replayed 2 s later to the next merger) 120 of 120 refused;
`tampered_answer` 30 of 30; under PKI and SSI alike.

**Main arm.**

| Class | Deliveries | Warm verify ms | p99 ms | Headroom |
|---|---|---|---|---|
| BSM (100 ms) | 179,426 | 0.097 / 0.144 | 0.447 / 0.950 | 33.1 / 20.4 |
| MCM_REQ (10 ms) | 12 | 0.105 / 0.154 | 0.530 / 1.015 | 25.0 / 14.7 |
| MCM_ACK (10 ms) | 12 | 0.104 / 0.159 | 0.316 / 0.674 | 25.6 / 15.7 |

Scenario headroom PKI **33.1** [32.1, 35.1], SSI **20.4** [19.3, 21.8], ratio 1.64 [1.62, 1.67]. The manoeuvre p99
under SSI, 1.015 ms, is a tenth of the 10 ms budget on a dozen samples per run, which is why the class carries no
threshold.

**Comparison arm.** `no_cooperation` (no manoeuvre messages; the merge is SUMO's own): request point to merged
5.90 [5.85, 6.00] s with cooperation against 5.90 [5.85, 6.05] s without; the merger's lowest speed differs by 0.00
[0.00, 0.03] m/s, paired. Cooperation as implemented changes the merge's kinematics by nothing measurable; the
scenario's value is the identity cost of the exchange and the two refused attacks, not a traffic gain.

**Limits specific to C5.** SUMO's lane-change model performs the merge in both arms; the no-cooperation comparison shows the eased gap changed its kinematics by nothing measurable, so no traffic gain is claimed.

## C6 — Congested urban grid, the load case

**Traffic.** A 5 × 5 grid of signals 150 m apart, filled for 30 s before any message is sent. Radio range covers most
of the grid; ten vehicles are the receivers. Neighbours in range: 40 (max 74), the suite's peak.

**Messages and budgets.** BSM only, 100 ms, 123,144 deliveries per run across the ten receivers.

**Roles and attacks.** None in the main arm. Arm `flood`: an attacker re-sends to every receiver packages the receiver
has already accepted; `replay_flood` 2,694,360 of 2,694,360 refused under each stack by the replay check, the
refusals still occupying the verifier.

**Main arm.** BSM warm verify 0.102 / 0.156 ms, p99 0.343 / 0.737, headroom PKI **13.2** [12.8, 13.8], SSI **8.5**
[8.1, 8.8], ratio 1.56 [1.55, 1.58]. SSI's 8.5 is the one cell under H-2's threshold of 10 and the reason H-2 reads
FAIL (11 of 12): an on-board unit 8.5 times slower than this host still meets the budget here, not 10 times.

**Comparison arms.** `refresh_k10` (a registry re-check every tenth message, about once a second at 10 Hz): SSI
headroom ratio to main 0.936 [0.885, 0.958] (H-9 PASS, ≥ 0.80). `flood`: headroom ratio to main SSI 1.065, PKI 1.055
(H-10 PASS); the flood did not starve the verifier because the freshness and replay-cache check runs before signature verification (`cv2x-testbed/identity/freshness.py`), so a replayed package costs a digest look-up, not a signature check.

**Reported without a hypothesis.** Extra-cost table: +10 ms on first contact takes SSI headroom from 8.5 to 7.4; +100 ms
cannot be met. The main arm was run twice (amendment A1): first session SSI 7.5 [7.1, 7.6], of record 8.5 [8.1, 8.8].

**Limits specific to C6.** The grid's receiver hears most of the grid under an ideal radio; a real channel would lose
packets and lower the verifier's load, so this is the pessimistic case for identity and the optimistic one for the
radio.

## Reading across the six

The ordering of SSI headroom, C2 46.7 > C5 20.4 > C4 16.0 > C3 12.7 > C1 10.2 > C6 8.5, follows load (deliveries per
receiver per second and the budget), not cryptography: the warm verify time is within 0.139–0.180 ms under SSI in
every scenario. The PKI ÷ SSI ratio sits in 1.55–1.84 everywhere (H-3 PASS). What varies by two orders of magnitude
is the application's envelope. That is the finding Chapter 6 §6.4 carries forward: whether SSI fits is a property of
the application, read off this table, not of the stack alone.

⟦AUTHOR: which scenarios the supervisors want foregrounded; whether C2's stopping-margin assumption (1.0 s, 4.5 m/s²)
is the one to keep; whether the C4 traffic-cost result (1.70 s cross-street waiting without the check) is strong enough
to lead §6.4 as the suite's headline.⟧

<!-- ===== content-blocks/CB-05-2-recheck-sweep.md (continued, extends Ch. 5 §5.4.4, Ch. 6 §6.4) ===== -->


# The re-check sweep: exposure against cost at five intervals (continued from §5.4.4 and §6.4)

The suite measured a revocation re-check at three isolated points: the platoon at k = 1 and k = 30, the grid at
k = 10. Amendment A4 of the CAV pre-registration (2026-12-11, written before the runs it concerns, after all of the
suite's results) added one study to join the points: C1 and C6 at k = 1, 3, 10, 30 and never, seeds 1 to 20, ten
configurations per seed run back to back in an order rotated by seed so that every ratio is paired within minutes on
the same host. 200 runs, code `4678a78`, clean, 2026-12-11, one at a time. The report is
`docs/cav-scenarios/RECHECK_SWEEP.md` (generated, with a `--check` in prepush); the register row is #69. Every number
here is that report's.

## The four pre-registered statements and how they fell

| Id | Statement | Observed | Verdict |
|---|---|---|---|
| K-1 | C1, both SSI layers, every k: messages accepted after the revocation (worst receiver, worst run) are fewer than k | 0 / 1 / 8 / 25 at k = 1 / 3 / 10 / 30 (vehicle layer; role layer 0 / 0 / 6 / 24) | PASS |
| K-2 | SSI: the median paired ratio of headroom to "never" does not fall as k grows | C1 0.604, 0.792, 0.876, 0.904; C6 0.381, 0.650, 0.789, 0.858 | PASS |
| K-3 | C1, SSI: some swept k keeps ≥ 0.90 of platoon-control headroom **and** bounds exposure at 1.0 s on both layers | none: k = 10 bounds exposure (0.80 s) at ratio 0.876 [0.828, 0.914]; k = 30 reaches 0.904 but leaves 2.43 s on the vehicle layer | **FAIL** |
| K-4 | C6, SSI, k = 10: the median ratio lies inside register #67's interval [0.885, 0.958] | 0.789 [0.730, 0.911] | **FAIL** |

## The platoon (C1, platoon control, 10 ms budget)

| k | SSI headroom | SSI ratio to never | PKI headroom | PKI ratio | Role layer: accepted after revocation, worst run (s) | Vehicle layer: same |
|---|---|---|---|---|---|---|
| 1 | 4.77 | 0.604 [0.550, 0.642] | 7.12 | 0.479 [0.458, 0.501] | 0 (0.00) | 0 (0.00) |
| 3 | 6.09 | 0.792 [0.715, 0.856] | 10.26 | 0.708 [0.639, 0.746] | 0 (0.00) | 1 (0.10) |
| 10 | 7.08 | 0.876 [0.828, 0.914] | 12.28 | 0.858 [0.779, 0.875] | 6 (0.18) | 8 (0.80) |
| 30 | 7.45 | 0.904 [0.848, 0.935] | 13.71 | 0.910 [0.868, 0.959] | 24 (0.80) | 25 (2.43) |
| never | 8.00 | 1.000 | 14.75 | 1.000 | 450 (15.00) | 150 (15.00) |

## The grid (C6, safety message, 100 ms budget)

| k | SSI headroom | SSI ratio | PKI headroom | PKI ratio |
|---|---|---|---|---|
| 1 | 2.94 | 0.381 [0.341, 0.432] | 4.95 | 0.417 [0.384, 0.458] |
| 3 | 4.60 | 0.650 [0.594, 0.675] | 7.84 | 0.669 [0.619, 0.705] |
| 10 | 5.93 | 0.789 [0.730, 0.911] | 9.52 | 0.817 [0.763, 0.908] |
| 30 | 6.65 | 0.858 [0.798, 0.944] | 10.54 | 0.878 [0.852, 0.919] |
| never | 7.99 | 1.000 | 12.15 | 1.000 |

## What the sweep adds to §6.4

**The exposure bound of §6.4 holds at every swept k.** The thesis's statement that a cache costs exactly k − 1
messages of exposure (I3, #46; H-5, #66) was measured at three points; K-1 confirms it at five, on two layers, with the
worst receiver never reaching k. The seconds follow the message rate: 25 messages at 30 Hz on the platoon-control
layer is 0.80 s, the same 25 on the 10 Hz vehicle layer is 2.43 s. Exposure in seconds is a property of the slower
layer a receiver trusts, which is why K-3 asks for the bound on both.

**Most of the cost of re-checking is gone by k = 10.** Headroom kept rises from 0.604 at k = 1 to 0.876 at k = 10 and
0.904 at k = 30 in the platoon, and from 0.381 to 0.789 to 0.858 in the grid. The grid pays more at every k because it
has more neighbours to re-check (40 in range against 13); the re-check cost scales with how many identities a receiver
is tracking, not with the budget.

**There is no free interval for the platoon, and the sweep says so rather than choosing one.** K-3 is the thesis's own
design question (0.90 of headroom and 1.0 s of exposure are its thresholds, not a standard's). The interval at k = 10
includes 0.90, so the miss is narrow, and k = 30 passes the headroom test but not the exposure one. A platoon operator
choosing k trades one against the other; §6.4's conclusion that the price of a cache is a bounded exposure now has a
price list, and no row on it is free.

**K-4: the earlier point was not reproduced, and the register keeps both.** Register #67 reported 0.936 [0.885, 0.958]
for C6 at k = 10 from the suite's own session; the sweep's median is 0.789 [0.730, 0.911]. The intervals overlap, the
seed counts differ (30 against 20), and the sessions differ, but the sweep's median lies outside #67's interval. #67
keeps its value and its pass against H-9's 0.80 as history; the sweep's figure is the current estimate of the cost of a
re-check every ten messages in the grid. H-9's verdict would still be PASS at 0.789, but the margin is narrower than
§5.4.4 states, and that sentence should carry the sweep's figure beside #67's. This is the second time the suite has
measured a between-session host effect (amendment A1's C1 and C6 re-runs were the first), and it is the reason the
charter allows headroom comparisons within one session only.

**Absolute headroom is not comparable with the suite's.** The "never" rows here (SSI 8.00 in the platoon, 7.99 in the
grid) are lower than the suite's main arms (10.2 and 8.5); they were produced on the shared host in a different
session. Only the paired ratios travel.

## What the sweep cannot show

A re-check here is an in-process verification. A re-check that reads a chain or a status service costs more (atlas §3:
+10 ms on the first contact takes the platoon's SSI headroom from 10.2 to 0.7), and the shape measured here would bend
earlier. Twenty seeds, one shared host, an ideal radio.

⟦AUTHOR: whether §5.4.4's H-9 sentence should now read "0.936 [0.885, 0.958] in the suite's session; 0.789
[0.730, 0.911] in the sweep (#69)", and whether K-3's thresholds (0.90, 1.0 s) are the ones you want to defend, or
whether the platoon's operator should be given the table and no verdict.⟧

<!-- ===== content-blocks/CB-05-ALT-1-verdict-ledger.md (alternate, extends Ch. 5 (whole chapter, alternate order), Ch. 3 §3.9) ===== -->


# Chapter 5, told as a ledger: every question asked in advance, and what the run said

Chapter 5 as drafted is ordered by research question (RQ1 gas, RQ4 latency, RQ3 conformance, RQ2 security, RQ5 the
ZK tier). This alternate keeps every number where it is and changes only the order of telling: it walks the
pre-registered items in the order they were registered, states each threshold, and then the verdict. It suits a
reader (an examiner, a reviewer of the paper cut) who wants to know first whether the thesis kept its promises and
only then what the numbers are. The full verdict table with observed values and source files is Appendix F.0
(`CB-APP-F-preregistrations.md`); this block does not repeat the observed values, it points to them.

## 5A.1 What was promised

Twenty-six items carry a pre-registered threshold or a pre-registered "reported, no verdict" status. They come from
five documents (Appendix F.1 to F.5): the MOBI and SUMO plan (M4, M5), the infrastructure pre-registration (I1 to
I5), the ZK tier plan (Z-E1 to Z-E7) and the CAV scenario suite (H-1 to H-10). Four amendments (A1 to A4) and two
post-hoc markers are recorded inside those documents, each dated.

## 5A.2 The ledger

| Group | Items | Threshold kind | Outcome | Where the number is |
|---|---|---|---|---|
| ZK tier, bench | Z-E1, Z-E2, Z-E4 | latency and size ceilings | three PASS | F.0; `zkvin_bench.json` |
| ZK tier, chain | Z-E3 | exact `gasUsed` ceiling | PASS | #58 |
| ZK tier, attacks | Z-E5, Z-E7 | attack must succeed within a budget (an *undefended* baseline) | two PASS | #61, #60 |
| ZK tier, Steward | Z-E6 | leakage ceiling **and** service floor on every seed | FAIL on the service floor; leakage held | #61; §5.9 Table 5.9 |
| CAV headroom | H-1, H-2, H-3 | share and headroom floors per scenario and stack | H-1 PASS, H-2 FAIL (one row of twelve), H-3 PASS | #63; §5.4.4 |
| CAV security | H-4, H-5, H-6 | every attack rejected; bounded staleness; no re-check | H-4 PASS, H-5 PASS, H-6 FAIL (test design fault, verdict kept; H-6b re-test #68) | #64, #65, #68; `CB-05-2-recheck-sweep.md` |
| CAV applications | H-7, H-8, H-9, H-10 | paired differences with intervals excluding zero or ratio floors | four PASS | #66 (H-7, H-8), #67 (H-9, H-10); §5.4.4 |
| Infrastructure | I1 | ratio band [0.80, 1.20], falsified above 2.0 | at the edge of the band, not falsified | #44 |
| Infrastructure | I2, I3 | every attack rejected; staleness ≤ k − 1 | two PASS | #45, #46 |
| Infrastructure | I4, I5 | reported, no verdict | reported | #47, #48 |
| MOBI parity | M4 writes; M4 history | ≥ 10× on three writes; equal on cached read | PASS ×3; FAIL on the cached read | #33; §5.3 |
| Pseudonym pool | M5 gas; M5 linkability | ≈ 1.44 M gas ± 10 %; linkable yes/no | FAIL on gas (cheaper than predicted); PASS, fully linkable | #38; §5.6.4 |

Counted over the 26 rows of F.0: 18 PASS (counting M4's three writes as one row), 5 FAIL, 2 reported without a
verdict, 1 at the edge of its band. Every FAIL is reported with the pre-registered threshold beside it, and none was
re-thresholded after the run (rule 1.3.9).

## 5A.3 Reading the five failures

The failures are the part of this ordering that the research-question ordering spreads across four sections.

- **H-2 (one scenario of six, one stack).** The C6 SSI arm's median headroom is below the floor of 10. The
  other eleven (scenario, stack) rows clear it. §5.4.4 reads this as the suite finding the one case where the
  verifier budget is tight, not as a general shortfall; the paper cut (`CB-PAPER-2-cav-headroom.md`) makes the
  same point in one sentence.
- **H-6 (no re-check).** The pre-registered statement was "every receiver still accepts the revoked identity at
  the end, every run". It failed on the role layer because a truck that joined the platoon *after* the revocation
  refused the revoked member on first contact, which is the first-contact check working, not a receiver changing
  its mind. The verdict was kept as FAIL, the pattern was labelled, and the statement as meant (no *trusting*
  receiver refuses; every *late* receiver refuses) was pre-registered as H-6b and passed on all 30 seeds (#68).
- **M4 history query.** The cached read on the centralized baseline is faster, by a ratio set by the baseline's
  serialisation, where the plan expected parity. It is a measurement of the two Python paths, not of the chain.
- **M5 gas.** The pool is cheaper than the ≈ 1.44 M prediction by about a quarter. A prediction that errs in the
  cheap direction is still a missed threshold and is listed as one.
- **Z-E6 Steward.** Leakage stayed under the ceiling on every run; honest service fell under the 90 % floor on a
  sizeable minority of runs. §6.8 reads the two together: the agent protects the secret at the price of refusing
  honest requests more often than specified.

## 5A.4 What this ordering buys

Three things. First, the thesis's promise-keeping is auditable in one table rather than across a chapter. Second,
the failures sit together, so a reader cannot miss them. Third, the edge case (I1) is visible as what it is: a
number inside the band by 0.003 with the verdict worded by the register as "not falsified" and by the hub as "PASS"
(hub ruling R-7, `HUB_RECONCILIATION_2026-12-12.md`). The cost is that the gas ranking (RQ1), which has no
pre-registered threshold because it was the thesis's first and exploratory measurement, appears only by
reference. If this alternate replaces §5.2 to §5.9 the gas ranking needs its own short lead section, which the
current §5.2.1 already is.

⟦AUTHOR: say in two sentences whether the thesis should lead with the ledger (promise-keeping first) or with the
gas ranking (the result most readers come for). The default in the draft is the gas ranking first; this block is
the alternative.⟧

<!-- ===== content-blocks/CB-06-1-asymmetry-tables.md (continued, extends Ch. 6 §6.3) ===== -->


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

From `sandbox/grand/report/L1-asymmetry.md` (generated 2026-12-17T02:06:41.090Z).

Generated 2026-12-17T02:06:41.090Z by `cd 1_blockchain-identity && npx hardhat test test/L1-identity-mechanisms/*.test.js` (11 options × 9 mechanisms, 99 records; each record is a fresh deploy + create).

✓ gas = the adapter ran the mechanism (exact gasUsed of the measured transaction; 0 = no transaction, e.g. implicit creation or a view) · — = NotApplicable (reason below) · ✗ = adapter error or failed assertion · · = not run

| Mechanism | cvin-combined | erc-1056-uport | erc-1056-vehicle | erc-1155 | erc-4337 | erc-721 | erc-725 | erc-725xy | erc-735 | lsp8 | mobi-vid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| create | ✓ 0 | ✓ 77836 | ✓ 54655 | ✓ 107729 | ✓ 759088 | ✓ 545197 | ✓ 519384 | ✓ 1730753 | ✓ 1757893 | ✓ 152644 | ✓ 276895 |
| controller-change | ✓ 68835 | ✓ 68842 | ✓ 53882 | ✓ 89793 | ✓ 28527 | ✓ 179562 | ✓ 28378 | ✓ 28822 | ✓ 28800 | ✓ 80568 | ✓ 180171 |
| key-or-delegate | ✓ 72284 | ✓ 72219 | ✓ 35044 | — | ✓ 47569 | — | ✓ 137096 | — | — | — | ✓ 57655 |
| attribute | ✓ 51622 | ✓ 52016 | ✓ 37180 | ✓ 96478 | ✓ 94471 | ✓ 120137 | — | ✓ 95166 | — | ✓ 100346 | ✓ 37529 |
| claim | ✓ 316451 | — | — | ✓ 80131 | — | — | — | — | ✓ 322950 | ✓ 148879 | ✓ 287354 |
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

<!-- ===== content-blocks/CB-06-ALT-1-decision-matrix.md (alternate, extends Ch. 6 §6.2 (the five bullets as one figure)) ===== -->


# Which standard, when: the matrix (alternate to Ch. 6 §6.2)

§6.2 gives the decision procedure as five bullets. This block gives the same procedure as one figure a reader can
take in at a glance, with the row of each cell. Create gas is the point benchmark's (Table 5.1, #25; first key write
for the implicit class). Lifetime gas is the harness's measured 17-event lifecycle (#35), not the modelled fifteen-year
figure of Table 5.8. Security columns read off the 60-cell matrix (#28, Appendix D: the privacy, recovery and identity-theft cells) and §5.6. Shading is the thesis's
reading, stated in §6.2, not a score.

![Decision matrix](../figures/decision_matrix.svg)

| Standard | Creation class | Create gas [#25] | Lifetime gas, 17 events [#35] | Sybil cost | Recovery on chain | Identity movable by holder | Attestation readable in EVM | Relayed / signed path | VIN on chain |
|---|---|---|---|---|---|---|---|---|---|
| ERC-1056 | implicit | 52,594 | 1,050,809 | zero | no | no (key) | no | yes (+27,622) | no |
| CVIN-Combined | implicit | 52,216 | 2,559,537 | zero | no | no (key) | yes (claims) | no | claim data readable |
| ERC-1155 | minted | 107,729 | 1,261,575 | issuer-gated | issuer re-bind | no (soulbound) | yes (credential) | no | plaintext |
| LSP8 | minted | 152,644 | 1,508,413 | authority-gated | authority re-bind | yes (token) | no | no | plaintext (+ hashed id) |
| MOBI-VID-V2 | minted | 299,165 | — (the lifecycle is this profile's own) | manufacturer-gated | no | no (owner call) | yes (record) | no | salted hash |
| ERC-721 | minted | 545,101 | 2,706,685 | manufacturer-gated | no | yes (token) | no | no | plaintext |
| ERC-725 | deployed | 519,384 | 3,155,103 | deployment | no | no (owner) | no | stub (D23) | no |
| ERC-4337 | deployed | 759,088 | 2,221,290 | deployment | guardian | no (owner) | no | yes (+46,830) | app-dependent |
| ERC-725xy | deployed | 1,680,816 | 2,956,507 | deployment | no | no (owner) | no | yes (execute) | data key (D24) |
| ERC-735 | deployed | 1,757,893 | 5,797,561 | deployment | no | no (owner) | yes (claims) | no | plaintext |

**How to read it.** Rows are ordered by creation class and then create gas. The first two columns are the cost
structure of §5.2 (three classes, 33.7× spread); the third is the reversal of §5.7 (the event-log standard cheapest over a
lifetime by 2.6× to 8×). The middle four are the differentiators §7.2 names for RQ2: Sybil cost, recovery, identity
theft, on-chain attestation. The last two are the relayed-execution and VIN-leakage properties of §6.3 and §5.6.4. No row is
green across; that is H5's first half. The hybrid's row is the only one green on both an implicit creation and an
EVM-readable attestation, and red on nothing, which is the two-axis reading of §6.1; its lifetime column is what the
six-criterion analysis (#36) sees and the two-axis plane does not.

⟦AUTHOR: whether the shading is the reading you want to defend, cell by cell; in particular whether a token that the
holder can move should be red (identity theft) or neutral (a sale is a legitimate transfer).⟧

<!-- ===== content-blocks/CB-06-ALT-2-from-the-road-inward.md (alternate, extends Ch. 6 (whole chapter, alternate order), Ch. 5 §5.4.4, §5.4.2) ===== -->


# Chapter 6, told from the road inward

The discussion as drafted starts at the frontier (§6.1, the dominance analysis), moves through the decision procedure
(§6.2) and the feature asymmetry (§6.3), and reaches the road in §6.4 to §6.6. This alternate starts on the road,
where the thesis's last and only real-traffic measurements were taken, and works inward: from what a vehicle in
traffic needs of its identity, to what that costs on the message path, to what it costs on the chain, to which
standard can carry it. It suits a reader whose question is "would this work in a corridor?" before "which ERC?".
Every number is one the draft already cites; the order is the only change.

## 6B.1 On the road: what six applications asked of identity

Six connected-vehicle applications on real SUMO traffic (§5.4.4, #63) asked the identity layer two things: verify
every high-rate message within the application's budget, and refuse every forged, replayed or unauthorised one.
The second it did completely (5,438,171 of 5,438,171 refused, #64). The first it did with a headroom of 8.5 to 46.7
(Table 5.5): in five scenarios of six an on-board unit ten times slower than the host still meets every budget, and
in the densest grid, with a median 40 neighbours in range, the factor is 8.5 for SSI and 13.2 for PKI. The identity
share of any high-rate budget never exceeds 7.3 %. That is the whole demand the road makes, and the layer meets it
with room to spare except in the one place the suite was designed to find (H-2).

Two applications showed what the check is for. Verified preemption shortened the emergency vehicle's trip by at
least 34.9 s against runs that did not finish without it (H-7, #66). The intruder who claims the emergency role
gets zero grants with the check and a median of 55 without, at a cost to cross-street traffic of 1.70 s of waiting
(H-8, #66). These are the thesis's two traffic-outcome results, and they belong first because they are the only
results a traffic engineer can read without knowing what a gas unit is.

## 6B.2 The price of trusting: revocation on the message path

Meeting the budget rests on a cache, and §6.4's four agreeing measurements of what the cache costs follow directly.
A re-check every k messages bounds the exposure at k − 1 (I3 #46; H-5 #65: 24 messages, 0.80 s, at k = 30) and the
re-check sweep (#69, `CB-05-2-recheck-sweep.md`) prices each k. A receiver that never re-checks trusts a revoked
member to the end of the run (H-6b, #68); one that meets it for the first time refuses it. A re-check every ten
messages keeps 93.6 % of headroom in the densest scenario (H-9, #67); a status check that adds 10 ms to every first
contact leaves the platoon none (§5.4.4). The deployment chooses k. The thesis's contribution is the price list, in
messages, seconds, headroom and traffic outcome.

## 6B.3 Inward to the message: what verification costs and against what

The cached verify costs 0.142 ms warm (#27), 1.6× the PKI baseline, and reading the chain on every message costs
forty times that (14.284 against 0.346 ms, #32); a one-call probe cuts the chain part to 5.85 ms (#55). §6.6's
boundaries apply unchanged: identity cost only, one host, no radio, no transfer of headroom across hosts (up to 40 %
between sessions). The road results of 6B.1 were produced by this verify path and no other; nothing on the message
path reads a chain.

## 6B.4 Inward to the chain: what the identity costs to exist

Only now does gas enter. The identity the road verified had to be created, keyed, attested, perhaps recovered and
eventually revoked on a chain, and the nine standards price that from a 52,216-gas first key write to a
1,757,893-gas deployment at creation (#25) and from 1,050,809 to the claim-based standards' multiples over a 17-event
lifecycle (#35), with the creation ranking reversing over fifteen years (#26). A roadside unit's identity on the
event-log standard costs tens of thousands of gas per station to administer (#47) and 0.805 ms of cryptography on
its back-haul hot path (#48). The knowledge gate, ZK-VIN `admit`, costs 301,660 gas once at registration (#58) and
nothing per message (§6.5).

## 6B.5 Which standard can carry the road

§6.2's decision procedure is the destination of this ordering rather than its start, and it reads differently from
here. The road asked for a cached verify, a bounded re-check and a refusal on first contact; every standard in the
set can supply those, because they are properties of the verifier and the credential, not of the registry. What the
registry decides is what the fleet pays to exist and recover (6B.4) and what it exposes (§6.3: Sybil cost, VIN in
plaintext, transferable identity). So the choice the road leaves open is the choice §6.1 frames: no total order, a
procedure rather than a winner, and the hybrid as a tunable lever rather than a frontier point (#36).

## 6B.6 What this ordering costs

The dominance analysis (#36) and the feature asymmetry (§6.3) lose their position as the chapter's opening argument
and become its conclusion. For an examiner in distributed systems that is a loss; for one in transportation it is the
order they would have chosen. The two orderings share every section body; only §6.1's first paragraph and this
block's 6B.1 are written for their position.

⟦AUTHOR: which examiner you are writing §6 for. If the committee is weighted toward transportation, this ordering;
if toward distributed systems or security, the draft's. Two sentences.⟧

<!-- ===== content-blocks/CB-07-ALT-1-decision-guide.md (alternate, extends Ch. 6 §6.2, Ch. 7 §7.2 (an alternate closing: the same evidence as a decision guide for a practitioner)) ===== -->


# If you are building this: the thesis as a decision guide (alternate to Ch. 7)

Chapter 7 closes the thesis as a thesis: research questions answered, hypotheses as they fell, contributions
restated. This block closes the same evidence the other way round, as the questions an engineer standing up a vehicle
identity system would ask, each answered with the measured figure and its register row. Nothing here is new; it is
Chapters 5 and 6 re-ordered by decision. It is an *alternate* block: a committee may prefer one or the other as §7.2,
or this may become a two-page insert in Chapter 6.

## Q1. Should the identity be a token, an account, or an event log?

Decide by what the workload is and who must read it.

| If the workload is… | Choose | Because (figure, row) | And accept |
|---|---|---|---|
| mostly history: attributes, endpoints, key rotation, ownership changes, read by an off-chain resolver | an event-log registry (ERC-1056) | cheapest to create (first key write 52,216 gas, #25) and cheapest over a 17-event lifetime by 2.6× to 8× (#30, Table 5.8) | Sybil resistance from admission control, not gas; attestations off chain; a read path that grows with history (112 RPC calls at 50 entries, #31), so verifiers cache, and the cache is Q4 |
| an identity that must not move, with issuers able to re-bind it | a soulbound credential token (ERC-1155) | second cheapest over a lifetime; holder transfers closed by an `_update` override; issuer-mediated recovery demonstrated (#28) | no delegate primitive; VIN in plaintext as built |
| recovery after key loss matters more than per-operation cost | a smart account (ERC-4337) | the only on-chain key recovery in the set; every mapped operation native (#54) | +46,830 gas on every write for the EntryPoint indirection (#25); the guardian stays after recovery (D15, open) |
| a contract, not a verifier, must read the attestation inside the EVM | a claim holder (ERC-735) or the MOBI profile | native multi-party attestation; constant-time on-chain reads | the highest cost on every axis: a per-vehicle deployment of 1,757,893 gas, and the claim price on every lifecycle event |
| none of the above | not a transferable NFT for the identity itself (ERC-721, LSP8) | the token moves the identity and the VIN with it (identity theft, §5.6); transfer 174,670 gas; twenty of the first twenty-six latent defects sat in the marketplace features (§6.3) | — |

The hybrid (CVIN-Combined) is the first row with the fourth row's claim store bolted on under one owner gate; its
creation is implicit and its claim write costs 316,465 gas in the L1 fixture (Appendix D of the asymmetry block). It is
the thesis's own proposal and it is priced, not recommended, here.

## Q2. Is the stack secure enough to deploy?

Against the threat model as exercised: 43 of 43 applicable attacks are defended on every standard that can express the
operation (#28), and the one real vulnerability found, an authorisation gate where an authentication gate was needed in
the MOBI attestation path, was fixed at a cost of 77,584 execution gas (121,110 → 198,694, #28). What separates the
standards is not whether they defend but what they cannot express: recovery (ERC-4337 only), identity theft (the
transferable tokens), Sybil cost (zero on implicit creation) and VIN leakage (plaintext on four). Read the 60-cell
matrix in Appendix D before choosing; the N/A cells are the decision.

## Q3. Will it keep up with the traffic?

Yes, for the cached path, by a wide margin on this host. Verifying a pre-issued credential against cached state costs
0.142 ms per warm message [0.141, 0.143], 1.6× the PKI baseline (#27). On real SUMO traffic the identity cost is at most
7.3 % of any application's latency budget (C1 platoon control, 10 ms) and the hardware headroom runs from 8.5 (a
congested grid) to 46.7 (a highway warning) (#63). The headroom is a property of the application's load, not of the
cryptography: warm verify is 0.139–0.180 ms everywhere. What does not keep up is a design that reads the chain per
message: forty times the cached path (#37, §6.4).

## Q4. How stale may the cache be?

Exactly as stale as you let it. With a re-check every k messages a revoked identity is accepted for at most k − 1
further messages, measured at k = 1, 5, 25 (I3, #46), k = 1, 5, 30 (H-5, #66) and k = 1, 3, 10, 30 (K-1, #69). The
price list (CB-05-2): a re-check every message keeps 0.604 of platoon-control headroom and 0.381 of the grid's; every
tenth message keeps 0.876 and 0.789; every thirtieth 0.904 and 0.858. In seconds the exposure is set by the slowest
layer a receiver trusts (25 messages is 0.80 s at 30 Hz and 2.43 s at 10 Hz). There is no interval that keeps 0.90 of
the platoon's headroom and bounds exposure to one second on both layers (K-3 FAIL); choose which to give up. With no
re-check, a revoked platoon member is trusted to the end of the run (450 messages, 15 s) by every receiver that already
trusted it (H-6b), and a controller that does not check grants an intruder 55 greens a run and adds 1.70 s of waiting on
the cross streets (H-8, #67).

## Q5. What about the VIN?

Do not put it on chain in plaintext (four standards do as built) and do not hash it unsalted: a SHA-256 of a VIN with
a known manufacturer and model year is reversed in 3.58 s on one core (Z-E7, #62). A Groth16 proof that a VIN belongs to
a committed set costs 301,660 gas to verify on chain at admission (#58) and 18.42 ms off chain, so it belongs at
registration or session start, not per message (Z-E1, Z-E2). If verifiers may ask range questions about the VIN's
attributes, a custodian is needed: the undefended narrowing attack recovers the model year in five queries (Z-E5), the
custodian built here holds leakage to 3.0 bits and serves too few honest requests (70 % at worst; Z-E6 FAIL). That
trade is open.

## Q6. Will it interoperate?

Structurally, yes: 94.3 % on the W3C self-score and 335 of 336 external DID tests through one resolver and one issuer
(#4). The remaining mismatches are not fixable in the contracts: RDF canonicalisation and a registered cryptosuite have
no natural EVM-key form, and a resolver that does not read chain state cannot be scored on rotation or deactivation.

## Q7. How much of this transfers off this laptop?

Gas figures transfer exactly, under the conditions of §3.4 (same compiler, optimiser, inputs; 33 harness cells vary by
12-gas calldata steps and are flagged in Appendix C). Latency figures do not transfer as absolutes: the same arm run in
two sessions on the same host model gave SSI headroom 7.3 and 10.2 (amendment A1), and the same grid re-check gave 0.936
and 0.789 (K-4). Ratios paired within a session are what travel. The radio is ideal throughout; every latency is a lower
bound on the total.

⟦AUTHOR: whether this block replaces §7.2 or sits in Chapter 6; and the one recommendation you are willing to sign,
if any: the draft prices the hybrid and does not recommend it.⟧

⟦AUTHOR: for Q1's last row, the sentence on the 2020 CVIN NFT design in your words, since the ERC-721 lineage is yours.⟧

<!-- ===== content-blocks/CB-07-ALT-2-position-statement.md (alternate, extends Ch. 7 §7.2, §7.3, §7.7 (one-page replacement or preface)) ===== -->


# The conclusion as a one-page position statement

§7.1 to §7.7 close the thesis in the order the chapters came. This alternate is the same conclusion as a single
page of positions: what the author now holds to be true about blockchain identity for vehicles, each position with
the evidence that earned it and the limit that bounds it. It can replace §7.2 and §7.7, or sit before §7.1 as the
page a committee member reads first. Every figure is one the draft cites; the form is the only addition.

## Position 1. The question "which standard?" has no answer, and that is the result.

Nine standards and a profile ran one set of vehicle-identity operations. On no pair of axes is there a total order
(#36): the cheapest to create are the cheapest to attack by enrolment, the only one that recovers a key on-chain pays
46,830 gas on every operation for the privilege, and the richest on-chain record is the dearest to live with. The
thesis expected a hybrid on the frontier and found it dominated on all six declared criteria; its property is
tunability, not dominance. The honest deliverable is a decision procedure (§6.2), and the thesis stands behind the
procedure rather than any row of the table.

## Position 2. Cost is decided before the first transaction, and it reverses over a lifetime.

Where the identity's state lives fixes its cost class (implicit, minted, deployed), a 33.7× span at creation (#25).
Over fifteen years the event-log standard is cheapest by 2.6× to 8× and the claim-based standards pay the claim
price for every event (#26, #35). A fleet should choose by what it can afford over twenty years, not at birth.
Limit: the lifetime is a model over an assumed event profile; the gas is from a local EVM, exact but unwitnessed on
a public chain.

## Position 3. The ledger belongs nowhere near the message path, and identity verification belongs on it.

A cached verify costs 0.142 ms per message, 1.6× PKI (#27); a chain read per message costs forty times that (#32).
On real SUMO traffic the identity path took at most 7.3 % of any application's budget and left a hardware headroom
of 8.5 to 46.7 (#63), while refusing every one of 5,438,171 forged, replayed or unauthorised messages (#64). Limit:
identity cost alone, one host, no radio; headroom does not transfer across hosts.

## Position 4. Caching is a parameter with a price, and the price is now known.

A verifier that re-checks every k messages accepts at most k − 1 after a revocation; the thesis measured that bound
in messages, seconds, headroom and traffic outcome, and found the same answer four ways (§6.4). The deployment, not
the identity layer, chooses k; the thesis's contribution is the price list.

## Position 5. Standards compliance is structural, and the structure is the finding.

A 94.3 % self-score and 335 of 336 external DID tests (#4, #24) through one resolver and one issuer. What remains
unmet is not effort: RDF canonicalisation and a registered cryptosuite have no natural EVM-key form, and a resolver
that does not read chain state cannot be scored on rotation. The score describes the fit between two standards
families, not a defect in either.

## Position 6. Privacy on-chain is affordable once and never per message, and it needs a custodian.

ZK-VIN admits a vehicle for 301,660 gas at registration and verifies off-chain in 18.42 ms (#58); nothing is proved
per message. Verifiers can still learn by asking: an undefended narrowing attack recovers the model year in five
queries (#61). The custodian built to stop that holds leakage to 3.0 bits and misses its honest-service level, a
trade it makes visibly rather than silently.

## Position 7. The method is a contribution, and the failures are part of it.

Every number is in a committed file with a register row and a status; every pre-registered threshold was kept and
five of twenty-six items failed as registered (`CB-05-ALT-1-verdict-ledger.md`); 81 defects were logged and every
high-severity one closed by a test (#28, Appendix G). The frozen chapter 1's "all five hypotheses supported" is
withdrawn by §7.3. A thesis that cannot be wrong in public has not measured anything.

⟦AUTHOR: Position 8, yours. The one thing you now believe about vehicle identity that the evidence did not force
on you but the five years of CVIN did. One paragraph, marked as opinion.⟧

⟦AUTHOR: whether this page replaces §7.2 and §7.7, prefaces Chapter 7, or is the abstract's long form for the
defence. One line.⟧

<!-- ===== content-blocks/CB-APP-C-gas-tables.md (appendix, extends App. A) ===== -->


# Appendix C — Gas tables, all three fixtures

Three fixtures, three tables, never mixed: the point benchmark prices one identical operation set on fixed inputs; the harness uses fresh accounts and the seeded 1,100-VIN dataset and widens the set; the testbed measures its own vehicle-profile registry through the Python provider. The same name ("create", "ERC-1056") therefore carries a different figure in each, and Chapter 3 §3.11 says why. Gas is in gas units, never currency.

## C.1 Point benchmark (M1, N = 30, σ = 0)

Source: `4_comparison-framework/results/gas_comparison.csv` (solc 0.8.24 (optimizer on, 200 runs, viaIR); OpenZeppelin 5.0.2; network hardhat-local; measured 2026-10-31T03:26:55.992Z). Register #25. Each cell is exact `receipt.gasUsed`, byte-identical across 30 fresh-network runs. Relative cost is against the cheapest standard for that operation. † ERC-1056 and CVIN-Combined identities exist without a transaction; the create cell is the first key publication.

| Standard | Deploy (rel.) | Create identity (rel.) | Update attribute (rel.) | Update via EntryPoint (rel.) | Add delegate / claim (rel.) | Revoke (rel.) | Transfer (rel.) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ERC-1056† | 958,726 (2.10×) | 52,594 (1.01×) | 35,494 (1.01×) | — | 54,831 (1.15×) | 35,046 (1.38×) | 51,754 (1.82×) |
| ERC-721 | 2,787,288 (6.11×) | 545,101 (10.44×) | 119,737 (3.41×) | — | 48,302 (1.02×) | 27,677 (1.09×) | 174,670 (6.15×) |
| ERC-725 | — | 519,384 (9.95×) | 137,096 (3.90×) | — | 119,996 (2.52×) | 43,388 (1.71×) | 28,390 (1.00×) |
| ERC-725xy | — | 1,680,816 (32.19×) | 49,937 (1.42×) | — | — | — | 28,834 (1.02×) |
| ERC-735 | — | 1,757,893 (33.67×) | 83,341 (2.37×) | — | 298,358 (6.27×) | 72,195 (2.84×) | 28,812 (1.01×) |
| ERC-1155 | 2,871,435 (6.29×) | 107,729 (2.06×) | 51,199 (1.46×) | — | 80,131 (1.68×) | 33,049 (1.30×) | 86,298 (3.04×) |
| ERC-4337 | 456,294 (1.00×) | 759,088 (14.54×) | 49,343 (1.41×) | 96,173 (1.00×) | 47,557 (1.00×) | 25,429 (1.00×) | 28,539 (1.01×) |
| LSP8 | 1,670,271 (3.66×) | 152,644 (2.92×) | 55,133 (1.57×) | — | — | 42,116 (1.66×) | 80,568 (2.84×) |
| MOBI-VID-V2 | 4,370,866 (9.58×) | 299,165 (5.73×) | 307,254 (8.75×) | — | 57,667 (1.21×) | 75,404 (2.97×) | 200,155 (7.05×) |
| CVIN-Combined† | 1,531,487 (3.36×) | 52,216 (1.00×) | 35,116 (1.00×) | — | 291,977 (6.14×) | 73,248 (2.88×) | 51,747 (1.82×) |

## C.2 Metrics harness L1 (M1-H): per-operation gas, mode and range

Source: `1_blockchain-identity/results/metrics/latest/crud.json`, run `2026-10-31T03-29-43Z_291a801`, Hardhat 2.28.6, Node v22.22.0, measured-code hashes benchmarks `d91134e`, contracts `ca0c8cc`. Register #34, #50, #54. A cell is the mode of `receipt.gasUsed` over 1 + 5 + 30 iterations; a cell marked ‡ varied between iterations and its range follows in brackets (cause per cell: `docs/testing/GAS_CHARTER.md`, almost always calldata zero bytes, 12 gas per byte). n/a: the standard has no such operation.

| Operation | ERC-1056 | ERC-1056 (wrapper) | ERC-721 | ERC-725 | ERC-735 | ERC-1155 | ERC-725xy | LSP8 | ERC-4337 | CVIN-Combined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C1_create_identity | 76,830 | 145,684 | 402,567‡ [399,767–402,567] | 656,480‡ [656,468–656,480] | 1,757,893 | 107,729 | 1,730,753 | 135,544‡ [135,544–152,644] | 808,431 | 271,402‡ [271,352–271,402] |
| C2_create_with_attributes | 367,000 | 234,631 | 570,797 | 1,496,440‡ [1,496,404–1,496,452] | 2,558,496‡ [2,558,472–2,558,521] | 107,729 | 1,963,543 | 373,187‡ [373,103–373,187] | 1,153,124 | 1,015,730‡ [1,015,666–1,015,730] |
| U1_rotate_controller | 51,754 | 57,188 | 179,470‡ [176,670–179,470] | 28,390 | 28,812 | 89,805 | 28,834 | 83,380‡ [80,580–83,380] | 28,539 | 68,847 |
| U2_add_delegate | 55,143 | 64,742 | 48,314 | 119,852 | n/a | n/a | n/a | n/a | 47,569 | 72,308 |
| U3_set_attribute | 35,024 | 44,677 | 120,061 | 119,996 | 318,054‡ [318,005–318,054] | 80,131 | 95,334 | 100,574‡ [100,550–100,574] | 94,651 | 51,742 |
| U4_transfer_vehicle | 51,754 | 57,188 | 182,374 | 28,390 | 28,812 | 89,805 | 28,834 | 83,380‡ [83,368–83,380] | 28,539 | 68,847 |
| U5_meta_tx | 62,646‡ [62,634–62,646] | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 141,767‡ [141,731–141,767] | n/a |
| D1_revoke_delegate | 32,868 | 41,888 | 26,174 | 57,200 | n/a | n/a | n/a | n/a | 25,429 | 37,742 |
| D2_revoke_attribute | 34,576 | n/a | n/a | 57,316 | 96,611‡ [96,601–96,611] | 33,049 | 33,880 | 37,807‡ [37,788–37,807] | 33,469 | 34,198 |
| D3_deactivate_identity | 34,230 | 43,809 | 27,689‡ [27,677–27,689] | 23,091 | 28,596 | 39,565 | 23,182 | 43,044‡ [43,032–43,044] | 28,323 | 51,016 |
| V1_issuer_key_anchor | 55,143 | 55,143 | 422,713 | 119,852 | n/a | 51,281 | 49,745‡ [49,721–49,745] | n/a | 49,151‡ [49,139–49,151] | 55,208 |
| V3_anchor_status | 33,918 | 33,918 | 142,909 | 119,996 | 345,920‡ [345,908–345,945] | 80,131 | 49,805 | 54,893‡ [54,881–54,893] | 49,211 | 294,195‡ [294,145–294,195] |
| V5_revoke_credential | 33,470 | 33,470 | 125,821 | 43,388 | 92,273‡ [92,264–92,273] | 33,049 | 27,322 | 32,231‡ [32,219–32,231] | 26,809 | 93,498‡ [93,488–93,498] |
| P1_create_presentation | 34,206‡ [34,194–34,206] | 45,257‡ [45,245–45,257] | n/a | 119,996 | 294,868‡ [294,844–294,893] | n/a | 72,369‡ [72,357–72,369] | n/a | 71,764‡ [71,752–71,764] | 50,992‡ [50,980–50,992] |
| X1_execute_call | n/a | n/a | n/a | n/a | n/a | n/a | 39,328 | n/a | 39,242 | n/a |

33 cells vary between iterations; every other cell is identical across all 36.

### C.2.1 Deployments measured by the harness

| Contract | Adapter | gasUsed |
|---|---|---:|
| CVINCombinedIdentity | CVIN-Combined | 1,531,487 |
| EthereumDIDRegistry | ERC-1056 | 958,726 |
| CVINVehicleDIDRegistry | ERC-1056 | 1,753,537 |
| EthereumDIDRegistry | ERC-1056 (wrapper) | 958,726 |
| CVINVehicleDIDRegistry | ERC-1056 (wrapper) | 1,753,537 |
| CVINVehicleCredential1155 | ERC-1155 | 2,871,435 |
| CVINMinimalEntryPoint | ERC-4337 | 456,294 |
| CVINVehicleAccount (issuer account) | ERC-4337 | 759,088 |
| CVINVehicleNFT | ERC-721 | 2,787,288 |
| CVIN_DID_ERC725 (issuer identity) | ERC-725 | 519,384 |
| CVINVehicleERC725XY (issuer account) | ERC-725xy | 1,680,816 |
| CVINVehicleLSP8 | LSP8 | 1,670,271 |

## C.3 Metrics harness L2: the 17-event MOBI VID lifecycle

Source: `1_blockchain-identity/results/metrics/latest/lifecycle.json`, same run. Register #30, #35. Total is Σ gasUsed over supported events; zero→non-zero SSTOREs count writes, not net state.

| Standard | Lifetime gas (17 events) | Events skipped (n/a) | Transactions | Zero→non-zero SSTOREs | Log bytes |
|---|---:|---:|---:|---:|---:|
| ERC-1056 | 1,050,809 | 0 | 26 | 8 | 6,464 |
| ERC-1056 (wrapper) | 1,025,469 | 0 | 20 | 9 | 6,592 |
| ERC-721 | 2,706,685 | 0 | 17 | 92 | 4,288 |
| ERC-725 | 3,155,103 | 0 | 26 | 83 | 3,072 |
| ERC-735 | 5,797,561 | 3 | 19 | 149 | 12,960 |
| ERC-1155 | 1,261,575 | 2 | 18 | 21 | 6,944 |
| ERC-725xy | 2,956,507 | 2 | 16 | 38 | 3,744 |
| LSP8 | 1,508,413 | 3 | 15 | 42 | 8,288 |
| ERC-4337 | 2,221,290 | 0 | 25 | 37 | 3,968 |
| CVIN-Combined | 2,559,537 | 0 | 19 | 81 | 7,648 |

### C.3.1 Per-event gas

| # | Event | ERC-1056 | ERC-1056 (wrapper) | ERC-721 | ERC-725 | ERC-735 | ERC-1155 | ERC-725xy | LSP8 | ERC-4337 | CVIN-Combined |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | VID-I birth certificate | 366,892 | 234,595 | 567,985 | 1,496,416 | 2,558,521 | 107,717 | 1,963,531 | 390,275 | 1,153,112 | 1,015,668 |
| 2 | Issuer key anchor | 72,243 | 72,243 | 422,713 | 136,952 | n/a | 51,281 | 49,745 | n/a | 49,151 | 72,308 |
| 3 | Registration credential anchored | 33,918 | 33,918 | 142,897 | 119,996 | 345,945 | 80,119 | 49,805 | 54,893 | 49,211 | 294,157 |
| 4 | Insurance credential anchored | 33,918 | 33,918 | 125,797 | 119,996 | 345,920 | 63,019 | 49,805 | 54,893 | 49,211 | 294,157 |
| 5 | Service endpoint published | 35,012 | 44,665 | 102,961 | 119,996 | 318,017 | 63,019 | 95,334 | 100,574 | 94,651 | 51,730 |
| 6 | Service record 1 | 35,542 | 45,269 | 125,677 | 119,996 | 340,959 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 7 | Service record 2 | 35,542 | 45,269 | 125,677 | 119,996 | 340,959 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 8 | Service record 3 | 35,542 | 45,269 | 125,677 | 119,996 | 340,934 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 9 | Service record 4 | 35,542 | 45,269 | 125,677 | 119,996 | 340,934 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 10 | Service record 5 | 35,542 | 45,269 | 125,677 | 119,996 | 340,959 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 11 | Delegate key added (k1) | 55,131 | 64,730 | 48,314 | 119,852 | n/a | n/a | n/a | n/a | 47,569 | 55,196 |
| 12 | Key rotation (k1 to k2) | 87,987 | 106,606 | 31,214 | 192,830 | n/a | n/a | n/a | n/a | 30,469 | 92,926 |
| 13 | Ownership transfer (resale) | 51,742 | 57,176 | 177,562 | 28,390 | 28,812 | 215,455 | 28,834 | 80,568 | 28,539 | 51,735 |
| 14 | Re-registration credential | 33,918 | 33,918 | 125,797 | 119,996 | 345,920 | 63,031 | 49,805 | 54,893 | 49,211 | 294,161 |
| 15 | Credential revocation (old insurance) | 33,470 | 33,470 | 125,809 | 49,218 | 92,273 | 36,511 | 27,322 | 32,231 | 26,809 | 93,492 |
| 16 | Second ownership transfer | 34,646 | 40,084 | 179,574 | 28,390 | 28,812 | 221,767 | 28,834 | 80,580 | 28,539 | 34,639 |
| 17 | End-of-life deactivation | 34,222 | 43,801 | 27,677 | 23,091 | 28,596 | 145,636 | 23,182 | 42,116 | 28,323 | 33,908 |

## C.4 Testbed registry (`cv2x-testbed/contracts/ERC1056Registry.sol`), receipt gas

Source: `cv2x-testbed/results/pki_vs_erc1056.md` (commit `0b39570`, dirty False, solc 0.8.20). Register #22. This is the vehicle-profile registry, not `EthereumDIDRegistry`; its figures are not interchangeable with C.1 or C.2. The range is calldata zero bytes of random keys over n = 50.

| Operation | gas (receipt) | range |
|---|---:|---|
| deploy | 944,729 | — |
| register_identity | 54,868 | 54,844–54,868 |
| issue_credential | 37,807 | 37,783–37,807 |
| revoke_credential | 75,609 | 75,597–75,609 |

<!-- ===== content-blocks/CB-APP-D-security-and-v2v.md (appendix, extends Ch. 5 §5.4, §5.6) ===== -->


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

Read from `4_comparison-framework/security-analysis/results/security_matrix.json` (generated 2026-11-30T00:12:42Z; on-chain layer commit `db9e00a`, solc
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

- *Impersonation / Forgery* — **DEFENDED** (executed). Mechanism: issuer signature recovered via secp256k1 and matched against the address embedded in the issuer DID (or a trusted-issuer registry) Evidence: baseline genuine VC verified=True; forged-issuer VC rejected (errors: ['[signature] recovered signer 0xe285f4a433f21e6c5cd1addaca051c6a435dcf5f does not match issuer did:ethr:0x1:0xdddddddddddddddddddddddddddddddddddddddd']); tampered-claim VC rejected (errors: ['[signature] recovered signer 0x5c03d4686421888e3d0dd702cd572a47379ee9e9 does not match issuer did:ethr:0x1:0x59e7EbA1cDe7d94385c287DC61da0aad4d314658']).
- *Replay* — **DEFENDED** (executed). Mechanism: VP proof binds a verifier-supplied challenge (nonce) + domain; verifier rejects any challenge mismatch Evidence: fresh presentation accepted=True; same VP replayed with a stale challenge rejected (errors: ['[vp_challenge] challenge mismatch (possible replay)']).
- *Identity Theft / Transfer* — **DEFENDED** (executed). Mechanism: holder binding: the VP must be signed by the key controlling the holder DID (VP proof), and the VP holder must be the credential subject (review 02 S-1); a stolen credential is unusable without the subject's key, under the subject's DID or the thief's own Evidence: (a) thief claiming the victim's holder DID but signing with its own key: presentation rejected (errors: ['[vp_signature] presentation signed by 0x322424798f4577d0c33daf2532d8b79bc824b5d0, not holder did:ethr:0x1:0x3f80CaD429A4E558e80F98E6C24B99A111899c4C']). (b) thief presenting the victim's credential under its OWN did:ethr, VP signed by the thief (a valid VP proof): presentation rejected (errors: ["[holder_binding] presentation holder did:ethr:0x1:0x44f9C5160b805Eb8719120D8549Af800E71a1e21 is not the credential subject ['did:ethr:0x1:0x3f80CaD429A4E558e80F98E6C24B99A111899c4C']"]). A copied/stolen credential cannot be replayed by a third party.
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

<!-- ===== content-blocks/CB-APP-F-preregistrations.md (appendix, extends Ch. 3 §3.9) ===== -->


# Appendix F — The pre-registrations, verbatim, with verdicts

F.0 is the verdict table. F.1 to F.5 reproduce the pre-registration documents as committed, with headings demoted
two levels and nothing else changed; the SHA-256 of each source file is given so the copy can be checked against
the repository. Amendments are inside the documents, each dated and marked post hoc or not by its author.

## F.0 Verdicts

Observed values come from the committed verdict file named in the last column, or from the thesis register row
(`docs/MEASUREMENT_CONDITIONS.md`) where the verdict was recorded there. A marker names the amendment that bears on the item.

| Item | Threshold | Observed | Verdict | Amendment / post-hoc marker | Source |
|---|---|---|---|---|---|
| Z-E1 | verify median < 100 ms | 18.42 ms (N = 30; 15.45–26.59) | PASS |  | `5_zkp-agent-identity/results/zkvin_bench.json` (commit `978988e`) |
| Z-E2 | prove median < 10 s | 398.6 ms (N = 10; 360.2–431.5) | PASS |  | `5_zkp-agent-identity/results/zkvin_bench.json` (commit `978988e`) |
| Z-E4 | proof calldata < 1024 bytes | 256 B calldata (725 B JSON), 7 public signals | PASS |  | `5_zkp-agent-identity/results/zkvin_bench.json` (commit `978988e`) |
| H-1 | median share <= 0.10 for every high-rate class and stack | 16 of 16 rows; largest share 0.0729 (C1 PCM SSI) | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-2 | median scenario headroom >= 10 for every scenario and stack | 11 of 12 rows; lowest C6 SSI 8.53 | FAIL |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-3 | median headroom ratio PKI/SSI <= 2.0 in every scenario | 6 of 6 rows | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-4 | rejected = sent for every attack in every arm; role-layer reasons as pre-registered | 27 of 27 rows; 5,438,171 of 5,438,171 rejected | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-5 | SSI role layer: maximum accepted after revocation < k (k = 30, 5); = 0 (k = 1) | k = 30: max 24; k = 5: max 4; k = 1: max 0 | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-6 | no re-check: every receiver that trusts the revoked identity still accepts it at the end, every run | SSI-role: 8 of 30 runs; SSI-vehicle: 30 of 30 runs | FAIL | A2 post-hoc breakdown; test design fault, verdict kept | `cv2x-testbed/cav/results/verdicts.json` |
| H-7 | median paired (no_preemption - main) travel time > 0, interval excluding 0 | saving median 34.9 s [34.8, 34.9]; 30 of 30 unfinished without preemption | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-8 | (a) main: 0 grants to the intruder; (b) accept_all: >= 1 grant every run; (c) cross-street waiting accept_all - main > 0, interval excluding 0 | (a) 0 grants; (b) grants median 55, 30 of 30 runs; (c) +1.70 s [1.66, 1.83] | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-9 | median paired (headroom SSI refresh_k10 / main) >= 0.80 | SSI 0.936 [0.885, 0.958] | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-10 | median paired (headroom flood / main) >= 0.80, each stack | PKI 1.055; SSI 1.065 | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-6b | every run, both layers: a trusting receiver exists, none refuses after the revocation, each accepts in the last second | SSI-role: 157 trusting, 0 refused; 22 late, 22 refused first; SSI-vehicle: 180 trusting, 0 refused; 0 late, 0 refused first | PASS | A3: written after the H-6 data; not a blind prediction | `cv2x-testbed/cav/results_h6/h6_retest.json` |
| I1 SPaT ÷ BSM warm verify | median ratio in [0.80, 1.20]; falsified > 2.0 | 1.197 [1.193, 1.201] | at the edge of the band, not falsified |  | register #44 |
| I2 forged / out-of-scope infrastructure messages rejected | every injected attack rejected for its reason | 15 of 15 checks, 30 of 30 runs; no legitimate SPaT rejected | PASS |  | register #45 |
| I3 trust in a revoked RSU, re-check every k | max accepted after revocation ≤ k − 1 for every finite k | 0 / 4 / 24 for k = 1 / 5 / 25; k = ∞ never refuses | PASS |  | register #46 |
| I4 on-chain cost of an RSU identity | reported | key anchor 52,582–52,606 gas over seeds (seed 1: 52,606); endpoint 34,050; hand-over 51,754; rotate 35,510; revoke 35,062 | reported | A4 fixed the key seed before the registered re-run | register #47 |
| I5 I2I back-haul cryptographic cost | reported | 0.805 ms [0.800, 0.810], sum of four per-run medians | reported |  | register #48 |
| M4 centralized registry ≥ 10× faster for writes | ≥ 10× on birth, lifecycle event, transfer (median, n = 50) | ≈1,850–5,930× (birth 0.0028 vs 14.13 ms; event 0.0064 vs 11.86; transfer 0.0019 vs 11.51) | PASS ×3 |  | register #33 |
| M4 history query equal once cached | equal | 0.240 vs 0.017 ms cached (ratio 0.072, set by the baseline's serialisation) | FAIL |  | register #33 |
| M5 pseudonym pool gas | ≈ 1.44 M gas per epoch ± 10 % | 1,113,456 first epoch, then 1,096,368 (0.76×) | FAIL |  | register #38 |
| M5 pseudonym pool linkability | fully linkable from chain data (yes/no, query shown) | one eth_getLogs on DIDDelegateChanged returns 60/60 | PASS (fully linkable) |  | register #38 |
| Z-E3 on-chain Groth16 verification | exact gasUsed < 350,000 | ZkVinGate.admit 301,660 gas (run 2026-11-30) | PASS |  | register #58 |
| Z-E5 undefended narrowing attack | model year recovered exactly within ⌈log2 32⌉ = 5 queries on every seed | exact on 30 of 30 seeds within 5 queries | PASS | A1 fixed the parameters before the first run | register #60 |
| Z-E6 Steward: leakage ≤ 3.0 bits and honest service ≥ 90 %, every seed, both variants | both conditions on all 30 seeds | leakage ≤ 3.0 bits on all 60 runs (and 30 post-hoc insider runs); service < 90 % on 25 of 60 (min 70.0 %) | FAIL | A2 insider variant is post hoc and reported separately | register #61 |
| Z-E7 unsalted VIN hash reversed | < 1 hour on this host | 3.58 s (10⁶ candidates, one core) | PASS |  | register #62 |

## F.1 Infrastructure messaging I1–I5

Source `docs/design/INFRASTRUCTURE_PREREG.md`, 133 lines, SHA-256 `0e25d47e3f791efdf93f14c39e74d4879694e0cbeba234cbb32e73c3f5ffe475`.

### Pre-registration — Infrastructure Messaging Experiments I1–I5

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Locked:** 2026-10-09, in the commit that adds this file, **before the first run**. Any later change
is appended as a dated amendment below; the original text is never edited.
**Design:** `docs/design/INFRASTRUCTURE_MESSAGING.md` (approved by the author 2026-10-09 with defaults
I-a…I-d: back-haul included and reported only; RSU layer in the visualisation; chapter-5 section if run).
**Crux:** C3 (`docs/thesis/CRUX_REGISTER.md`).

#### 1. Common conditions
| Item | Value |
|---|---|
| Harness | `cv2x-testbed/sumo/sumo_identity_integration.py --simulate --rsu` (mock mobility; SUMO not installed, decision S-b) |
| Statistics driver | `cv2x-testbed/sumo/run_infra_stats.py`, same method as `run_v2v_stats.py`: independent subprocesses, seeds 1…30 |
| Duration / vehicles | 20 s simulated per run, 50 vehicles, 10 Hz BSM (unchanged V2V population: 70 % SSI, 30 % PKI) |
| Infrastructure | 4 RSUs along the 5 km highway at x = 625, 1875, 3125, 4375 m, each with its signal controller; 1 traffic-management centre (TMC) |
| Identities | road authority = issuer DID (trusted anchor); RSU, controller and TMC each a `did:ethr` with a credential from the authority listing permitted message types |
| V2I | each RSU signs a SPaT at 10 Hz (EIP-191 over canonical JSON with a signed timestamp); delivered to the ≤ 8 nearest vehicles within 300 m (the BSM radio model) |
| I2I | each controller signs a signal-state update every 1 s → its RSU verifies; the TMC signs a timing plan every 5 s → each controller verifies |
| Verification | freshness window (T-9 policy); signature recovery; cold path = credential verification (trusted issuer, validity, revocation, subject binding) + permitted-type check; warm path = cached signer address + permitted type |
| Condition tags | latency M0 (in-process, no radio); gas M1 (Hardhat local) |

#### 2. Hypotheses, measures and verdict rules
| ID | Question | Measure | PASS if | FAIL (falsified) if | Otherwise |
|---|---|---|---|---|---|
| **I1** | Does SPaT verification fit the same budget as BSM? | per run: median warm SPaT verify ÷ median warm SSI BSM verify (same run); across 30 runs: median ratio with 95 % bootstrap CI | median ratio in [0.80, 1.20] | median ratio > 2.0 | "outside band, not falsified" |
| **I2** | Are forged or out-of-scope infrastructure messages rejected? | injected per run: (a) unsigned SPaT; (b) SPaT signed with a key that is not the claimed RSU's; (c) SPaT from an RSU whose credential permits MAP only; (d) SPaT from a vehicle (its credential permits BSM/DENM); (e) SPaT from an RSU credentialed by an untrusted authority; (f) stale SPaT (5 s old); (g) forged I2I controller update | every attack rejected in every run | any attack accepted in any run | — |
| **I3** | How long do vehicles keep trusting a revoked RSU? | the authority revokes RSU 1's credential at t = 10 s; verifiers re-check revocation every k-th message from a cached signer, k ∈ {1, 5, 25, ∞}; count SPaT accepted per (vehicle, RSU 1) after revocation | for every finite k, max accepted after revocation ≤ k − 1 | any finite k exceeds k − 1 | k = ∞ is reported (expected: never stops) |
| **I4** | What does an RSU identity cost on chain? | gas: anchor the RSU's verification key as an ERC-1056 attribute; change of controller; revocation of the RSU identity — on `EthereumDIDRegistry` | reported (no verdict) | — | — |
| **I5** | What does the I2I back-haul add? | per run: median (controller sign + RSU verify + RSU SPaT sign + vehicle warm SPaT verify), and the TMC → controller hop | reported (no verdict) | — | — |

#### 3. What will be reported regardless of outcome
All five rows enter the claim register (#44–#48) with their verdicts as they fall; a FAIL is reported
as a FAIL. The `--rsu` flag is off by default, so the V2V results of record (#27) are unaffected;
a run without `--rsu` must reproduce the same message, verification and attack counts.

#### 4. Amendments

##### Amendments A1–A3 — 2026-10-09, **post hoc** (recorded after the first runs at `1e690c3`)
Raised by the adversarial review of after-action report 11 (finding A-F2): three departures had been
recorded only in after-action report 10 and the register. They are recorded here, marked post hoc.
- **A1 (I1).** I1 runs with k = ∞ (no revocation re-check on the warm SPaT path), because the warm
  BSM path it is compared with has none (decision F-A). I1 therefore compares warm paths without
  revocation checking; the cost of a re-check is **not** measured by I3 either (I3 counts messages).
  In this harness the re-check is an in-process lookup; a chain read costs milliseconds (#37, #40).
- **A2 (I4).** ERC-1056 has no identity-level revocation. The nearest operation, revocation of the
  RSU's key attribute (`revokeAttribute`), is measured; message-level RSU revocation is the
  credential registry (I3).
- **A3 (I5).** The measure as specified (median of the per-message sum along controller → RSU →
  vehicle) is not computable: in the harness the RSU's SPaT does not consume the controller's update,
  so there is no per-message chain. What is computed is the median across runs of the **sum of four
  per-run median operation costs**. It is a cost of the cryptographic operations on that path, not a
  path latency (no update period, queuing, network or tail).

##### Amendment A4 — 2026-10-09, **before any code change or run of pass 11**
The adversarial review (after-action report 11, findings B-F1…B-F5) showed that the verifier did not
bind message fields to the credential (a valid RSU could sign SPaT for another intersection), did not
reject replays inside the freshness window (the design promised a replay check), did not re-check
credential expiry on the warm path, and reported every timestamp failure as "stale"; and that I2
recorded only whether an attack was rejected, not why, and only against first-contact receivers.
The verifier is hardened (field binding to `intersectionId` and `stationId`; a per-receiver replay
cache inside the window; warm-path expiry; reasons stale, future, replay, binding kept distinct),
and the experiments are re-run at the new commit as the runs of record. The first runs (#44–#48 at
`1e690c3`) stay in the register as history.
- **I2 (extended).** Thirteen checks per run, each with an expected rejection reason. Against a
  receiver with no cached state: (a) unsigned → `unsigned`; (b) wrong key → `wrong_key`; (c) MAP-only
  RSU signs SPaT → `not_permitted`; (d) vehicle credential (issuer outside the infrastructure trust
  list) → `credential_invalid`; (e) untrusted authority → `credential_invalid`; (f) stale (5 s) →
  `stale`; (g) forged controller update → `wrong_key`; **(h)** a valid RSU signs SPaT naming another
  RSU's intersection → `binding`; **(i)** a captured legitimate SPaT replayed to the same receiver
  inside the window → `replay`; **(j)** SPaT timestamped 0.5 s in the future → `future`. Against a
  receiver that has already cached the signer (warm): **(b-w)** → `wrong_key`; **(c-w)** → `not_permitted`;
  **(f-w)** → `stale`. **PASS** iff all 13 are rejected with their expected reason in every run;
  **FAIL** if any is accepted, or rejected for a different reason, in any run.
- **I1** rule unchanged (A1 applies). The hardened SPaT warm path does work the BSM warm path does not
  (binding compare, replay lookup; the BSM replay cache is off in the harness), so any bias is against
  SPaT. I1 is run with no other job on the host.
- **I3** rule unchanged.
- **I4** is run twice; the two gas tables are expected to be byte-identical (reported).
- **I5** is reported under the A3 definition.
- **Bootstrap.** Each reported quantity gets its own `random.Random(20260719)` (finding A-F9), so a
  quantity's CI no longer depends on how many quantities were computed before it. The I1 ratio CI was
  the first computed and is unaffected by this change.


##### Amendment A5 — 2026-10-10, **post hoc** (recorded at the close of WM-1, from the milestone audit)
- **(d) changed meaning in A4 without saying so** (audit finding A-9). As registered on 2026-10-09, (d) was
  "SPaT from a vehicle (its credential permits BSM/DENM)", a test of the permitted-type check. In A4 and
  in the harness, (d) signs with a vehicle credential from the V2V issuer, which the infrastructure
  verifier does not trust, so it is rejected as `credential_invalid` — the same branch as (e). The
  permitted-type check for a credential from the trusted authority is exercised by (c) and (c-w). I2's
  13 checks are therefore **10 distinct attacks plus 3 warm variants**, and they exercise 9 distinct
  rejection branches; A4 added 6 checks to the original 7, not 12 (the design's §7 said 12).
- **A4's heading said "before any code change or run of pass 11"** (audit finding P-9). Commit
  `b1d3f72` changed the harness header two minutes before A4 (`98e64e4`); it touched only the run-identity
  metadata (`PRODUCING_PATHSPECS`, `code_clean`), no measured path. Read A4's heading as "before any
  change to the verifier and before any registered re-run".
- **Latency reporting** (audit finding A-5). The register's latency rule asks for median and p95 after
  three discarded warm-ups; the I1 and I5 driver discards no warm-up and reports no p95. The p95 of the
  run medians is computed from the committed per-run data and stated in rows #44 and #48 with this deviation.

##### Amendment A6 — 2026-10-14, **before any change to the verifier for WM-2 C0 and before any registered re-run**
The WM-1 audit found six robustness faults in the verifier (`docs/DEFECT_LOG.md` D37–D42). WM-2 step C0
fixes them in a **verifier v3**, and I1, I2, I3 and I5 are re-run at the new commit as the runs of record;
the runs at `f1f9e37` stay in the register as history. I4 (gas) is not re-run: no contract changes.
- **D37, size and depth.** Before canonicalisation, the message and the credential are walked without
  recursion. A message deeper than 32 levels, or with more than 5,000 values, is rejected as `malformed`.
- **D38, field binding no longer fails open.** For `rsu` and `controller` credentials, `stationId` and
  `intersectionId` are mandatory. A SPaT or MAP must carry `rsu` and `intersection`; a SignalStateUpdate
  must carry `intersection`. A missing claim or field is rejected as `binding`. The check runs at the same
  point as the existing binding check, after the permitted-type check, so the expected reasons of the 13
  registered checks are unchanged.
- **D39, `refresh_every`.** It must be an integer of at least 1, or None (infinity). Booleans, floats, NaN
  and infinity raise an error. The harness's `--refresh-k` takes a positive integer or `inf`; anything else
  is a parser error, not a crash.
- **D40, credential validity clock.** No change to behaviour. A credential's validity window is calendar
  time, while the harness's injected clock is simulation seconds, so the two cannot be compared. Both
  paths check credential validity against the wall clock (the canonical VC verifier on the cold path,
  `time.time()` on the warm path). This is now documented in the verifier.
- **D41, DID method and network.** On the cold path the sender DID must be `did:ethr:<network>:<address>`,
  with the authority's network and the recovered address. Otherwise it is rejected as `wrong_key`.
- **D42, the I2 gate.** The three warm variants must have been verified warm (`cold` false). A warm
  variant that ran cold fails I2.
- **I2 (extended), 15 checks.** Two checks join the 13 of A4:
  - **(k)** a valid RSU signs a SPaT without its `rsu` field, expected `binding`. On verifier v2 this was
    accepted (D38).
  - **(l)** a valid RSU signs a SPaT whose payload is nested 200 levels deep, expected `malformed`. On
    verifier v2 this was accepted (D37).

  **PASS** iff all 15 are rejected with their expected reason in every run and the three warm variants
  ran warm. **FAIL** otherwise.
- **I1, I3, I5.** Rules unchanged. The warm SPaT path gains the walk of D37 and the mandatory-field
  checks of D38. Any bias this adds is against SPaT. I1 is run with no other job on the host.

## F.2 MOBI VID and SUMO plan (pre-registration of M4 and M5 in §A.2)

Source `docs/PLAN_MOBI_SUMO.md`, 110 lines, SHA-256 `6ee077e8c6d6782de553908d11f7bbcb3f63163e394145678c37f24273f50019`.

### Plan — MOBI VID Work and SUMO Work

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Date:** 2026-09-25
**Inputs:** `docs/REVIEW_CV2X_TESTBED_LINEAGE.md` (what exists and what drifted),
`docs/LATENCY_BUDGET.md` (the budget the SUMO experiments must answer to),
`docs/MEASUREMENT_CONDITIONS.md` (how results are reported).

Every experiment below is **pre-registered** here: hypothesis, metric, N, environment
header, stopping rule. Results go to the claim register with status V only if the
script on the trunk produced them.

---

#### Part A — MOBI VID

##### A.0 Where it stands
Contracts: `MOBIVIDRegistry.sol` (VID I), `MOBIVIDRegistryV2.sol` (VID II: 11 event
types, 9 issuer roles, attestations), both under `1_blockchain-identity/contracts/MOBI/`
and mirrored in `cv2x-testbed/contracts/`. Python: `2_w3c-ssi-layer/mobi-vid/`
(birth certificate, lifecycle events, registry client; 32 tests). Results:
five-backend realisation sweep (`4_comparison-framework/results/mobi_vid_backends.*`)
with gas and a fidelity grade per backend; the attestEvent found-and-fixed gas change
(121,110 → 192,718). Open: no clause-by-clause reconciliation with the standard text;
the ZK VIN tier from the VID I spec is unbuilt; the centralized lifecycle-parity
comparison is unrun.

##### A.1 Steps

| # | Step | Method | Output | Effort |
|---|---|---|---|---|
| M1 ◐ 2026-10-03 | **Clause-level reconciliation with the MOBI text** — done to the public preview; body is member-only (SC-14) | Fetch the VID I preview PDF (linked in `MOBI_VID_RESEARCH.md`) and any public VID II material; build a checklist table: clause → contract/Python element → test → status | `docs/MOBI_VID_CHECKLIST.md` (to be created by this step; does not exist yet); SC entry if any clause is out of scope | 1 day |
| M2 | **Fidelity gradient into chapter 5** | Turn `mobi_vid_backends.csv` into the chapter table and one figure (gas vs fidelity, five backends); state the "native=no" approximations per cell | figure + table; register row | ½ day |
| M3 | **Regression test for the attestEvent fix** | A Hardhat test that asserts the vulnerable path is closed and pins the gas of the fixed path (192,718 ± 0) | test file; CI covers it | ½ day |
| M4 ✅ 2026-10-03 | **Lifecycle-parity comparison (review §3.3)** — done, register #30 | Extend `experiment_pki_vs_erc1056.py` with a `centralized_registry` backend for birth / lifecycle-event / ownership-transfer / history-query; n=50; same reporting | `cv2x-testbed/results/lifecycle_parity.*`; register row; SC-13 closed | 1 day |
| M5 | **Pseudonym pool on ERC-1056 (review §5.4)** | 20 `addDelegate` with `validTo`, rotation every 5 min of simulated time; measure gas per rotation and linkability (can an observer link two pseudonyms of one vehicle from chain data alone?); compare with SCMS's design | results + a bounded privacy section (SC-02 partially closed) | 1–2 days |
| M6 | **VIN privacy: record the ZK tier as future work** | SC-12 entry; one paragraph in chapter 7 | scope log | ½ hour |
| M7 | **MOBI on Sepolia (M2 condition)** | When RPC + funded key exist as environment secrets: deploy VID I/II, run birth + one event + one attestation, confirm gas equals Hardhat to the unit, record block-inclusion latency | register rows with tag M2; `v0.9.0` cut | ½ day once credentials exist |

##### A.2 Pre-registration for M4 and M5
- **M4 hypothesis:** the centralized registry is ≥10× faster than MOBI-VID-V2 for
  birth and lifecycle writes (local), equal for history queries once the chain
  history is cached; **metric:** median/p95 ms, n=50, plus gas for chain writes;
  **stopping rule:** none — a single full run; **threat:** the centralized registry is
  in-process (no network), so its figures are a lower bound, stated.
- **M5 hypothesis:** a 20-delegate pseudonym pool costs ≈20 × addDelegate (≈1.44 M gas)
  per rotation epoch and is fully linkable from chain data (all delegates hang off one
  identity) — i.e. ERC-1056 delegates give *key* rotation, not *identity* unlinkability,
  unlike SCMS pseudonyms; **metric:** gas; linkability as a yes/no with the linking
  query shown; **consequence:** the privacy section states that SSI-on-Ethereum needs
  per-pseudonym identities (cheap, since creation is implicit) rather than delegates
  to match SCMS.

---

#### Part B — SUMO

##### B.0 Where it stands
`cv2x-testbed/sumo/`: highway-intersection network, routes, `simulation.sumocfg`,
`sumo_identity_integration.py` (TraCI mode and `--simulate` mock-mobility mode; PKI
and SSI identity layers; `run_attack_tests`), `run_verify_scaling.py`,
`run_v2v_stats.py`. Results exist for `--simulate` only: 50 vehicles (35 SSI, 15 PKI),
10 Hz, 300 m radius, 30 seeds, sign/verify cold and warm. No SUMO binary has been
available in any session; `pip index versions eclipse-sumo` is checked in the
after-action report §3 (S7).

##### B.1 Prerequisite
**S0 — install SUMO.** `pip install eclipse-sumo` (provides `sumo`, `sumo-gui`,
`netconvert` and the `traci`/`sumolib` Python packages) or the OS package. Needs
the author's go-ahead for the session (it is a ~100 MB install) or a local run on
the author's machine. Verify with `sumo --version` and a 10 s headless run of the
existing `simulation.sumocfg`.

##### B.2 Experiments (in order; each is one script invocation plus the report step)

| # | Experiment | Hypothesis | Metric | Design | Output |
|---|---|---|---|---|---|
| S1 | **TraCI mode vs mock mobility** | The identity-layer latencies do not depend on the mobility model (mock ≈ TraCI within p95 overlap); neighbour counts do | sign/verify median/p95; neighbours per vehicle per step | same network, 50 vehicles, 30 seeds, both modes | validates the existing `--simulate` results or replaces them |
| S2 | **Full pipeline timing** | receive → resolve → verify → trust decision fits the J2945/1 identity budget for the off-chain design and not for the per-message chain read | per-message pipeline ms, median/p95, N ≥ 30 seeds; P*(0.5) empirical | instrument the harness at the four stage boundaries; run SSI with k = ∞ (cached) and k = 1 (chain per message) | `LATENCY_BUDGET.md` §3 rows move from E to V |
| S3 | **Freshness sweep** | P*(0.5) vs k follows t_eff = 0.4 + 2.5/k ms; the knee is at k ≈ 25 | P* per k | k ∈ {1, 5, 25, 100, ∞} | the design-frontier figure for chapter 6 |
| S4 | **Density scaling** | Verify cost is linear in neighbours; saturation P* matches the analytic figure within 10 % | messages verified per 100 ms vs vehicles in range | 50 → 100 → 200 vehicles on the existing network (extend routes), 30 seeds each | replaces bundle-lineage #26/#27 with trunk-verified rows |
| S5 | **Mixed fleet trust** | SSI and PKI vehicles interoperate with no added latency beyond the verify cost difference | cross-type verify latency; failed verifications = 0 | 50 % / 50 % fleet | answers roadmap Test 3 |
| S6 | **VeReMi replay (review §5.2)** | Identity catches 100 % of forged *senders* and 0 % of forged *payloads* | detection rate by attack class | replay VeReMi attack traces through `SSIIdentityLayer.verify` | SC-01 revived in bounded form; a chapter-6 division-of-labour argument |
| S7 | **Attack tests under mobility** | Sybil and replay are rejected at the identity layer in motion as they are in the contract harness | rejection rate, added latency | `run_attack_tests` in TraCI mode | roadmap Phase 7 at the SUMO level |
| S8 | **MOSAIC coupling (stretch)** | A channel model changes delivered-message counts, not identity cost per message | delivered messages, verify cost | Eclipse MOSAIC + SNS; port the identity step as a MOSAIC app | future work unless time permits |

##### B.3 Reporting rules for every SUMO result
Environment header (SUMO version, network file hash, step length, BSM rate, radius,
receiver cap, seeds, CPU, commit); mobility mode stated in the first sentence; N and
median/p95 for latency; condition tag M0 for the identity path (no chain) and M1 where
the chain is read; results files under `cv2x-testbed/sumo/results/` with the run tag
in the filename; register rows added before chapter text cites them.

##### B.4 Risks
- SUMO install blocked in the session → run locally and commit the results files with
  the header; the analysis scripts are deterministic on the JSON.
- The existing network is small (one intersection); density scaling to 200 vehicles
  may need a longer highway segment — `netconvert` from an OSM extract is the standard
  route.
- VeReMi traces are Veins-formatted; a 50-line adapter to the harness's BSM structure
  is needed.

---

#### Part C — Order of execution and what needs the author

1. S0 needs a **go-ahead** (install in session) or a **local run**.
2. M7 needs **Sepolia RPC + key** as environment secrets.
3. Everything else is executable now: M1–M6, S1–S7 in the order listed; S1–S3 first
   because they convert the largest number of estimate rows to verified rows.

## F.3 Zero-knowledge proofs and the agent wrapper (expectations Z-E1–Z-E7)

Source `docs/zkp/PLAN_1_ZKP_AND_AGENT_IDENTITY.md`, 205 lines, SHA-256 `712e7db8ed4a20848b24e1051b098a3b582ae17840fd8527b38b65468b6d2c83`.

### Plan 1 — Zero-Knowledge Proofs, Identity, and the Agent Wrapper: Integration, Build, Proof

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Written:** 2026-10-15, before execution (style guide rule 1.3.5: a plan the author asked for is delivered before
execution starts). Executed in the same session; the execution record is `docs/AFTER_ACTION_REPORT_28.md`.
**Branch:** continues `claude/cv2x-testbed-setup-011CUz5ay5VfEAsZzv5cexDy` at `b7997f8` (fast-forwarded; no merge).
**Supersedes:** nothing. **Extends:** idea I-09 (zero-knowledge VIN tier), idea I-10 (selective disclosure), scope
change SC-12 (ZK tier deferred), focus F1's open gap AR-5 ("a knowledge-of-opening dependency would disclose the
opening or need a proof"), focus F3 (modes of chain interaction, the mediated mode).
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`, `docs/MEASUREMENT_CONDITIONS.md`.
**Companion:** `PLAN_1_PHASED_PROMPTS.md` (the same plan cut into phases with self-contained prompts),
`PLAN_2_FULL_CIRCLE_WRITING.md` and `PLAN_2_PHASED_PROMPTS.md` (the writing series, run in another chat).

---

#### 0. The answer first

The author's brief has two halves. The first half asks for zero-knowledge proofs (ZKP) to enter the project
properly: primitives, a worked identity example, tests, measured and qualitative properties, a standalone
paper with a literature review, an algorithm breakdown with flowcharts, and a report of what was built. The
second half makes a claim and asks for it to be proved: **zero-knowledge identity is not something a person can
operate by hand, so it needs a permanent software custodian; the custodian it needs has exactly the shape of an
AI agent wrapping an identity; and that agent in turn needs the identity system this thesis built.** The loop
closes: identity for machines (vehicles, the Internet of Vehicles, agents), and machines for identity.

This plan turns the claim into six propositions, each with a demonstration that could fail, and builds the code,
measurements, figures and documents that test them. The writing series that celebrates and narrates the
result is Plan 2 and is not executed here.

#### 1. The claim as falsifiable propositions

| # | Proposition | Demonstration (built in this plan) | It fails if |
|---|---|---|---|
| **P1** | ZKPs close gaps the project left open: the ZK VIN tier (SC-12, I-09), the knowledge-of-opening dependency (AR-5), predicate disclosure beyond salted-digest selective disclosure (I-10) | ZK-VIN: a Groth16 circuit proving VIN-bound facts (authorised manufacturer, model year at or above a threshold, registration region) against the on-chain commitment, without revealing the VIN; verified off chain and in a contract that gates an identity-dependent transaction | the circuit cannot bind to the anchored commitment, or a valid proof can be produced without the opening |
| **P2** | Operating these primitives by hand is not merely tedious but unsafe and, for a proof system, infeasible | a measured inventory of one ZK-VIN presentation (hex characters handled, field operations, constraint count) priced at published hand-computation rates and human transcription error rates | a person could plausibly complete and check one presentation by hand in a working day |
| **P3** | The custodian the primitives need has a definite requirements profile (always available, holds keys, translates intent to policy, computes proofs, keeps state across interactions, adapts) and that profile matches an agent wrapper | a working identity agent ("the Steward") that does each of these, end to end, against the project's own stack | a fixed library without state, language understanding or adaptation meets the same requirements equally well (tested by ablation in P5) |
| **P4** | An agent wrapper is safe only if it is bounded: the language model proposes, a deterministic kernel disposes | prompt-injection and malicious-model tests: a model told to leak the VIN cannot cause a disclosure outside the owner's signed policy | any injected instruction changes what is disclosed |
| **P5** | Zero knowledge per proof is not privacy over a session: a verifier that asks many individually zero-knowledge predicates can reconstruct the secret (a new attack vector for predicate credentials), and an adaptive custodian stops it where a static rule does not | the **predicate-narrowing ("twenty questions") attack** and its **Sybil-split** variant, run against no defence, a static per-verifier cap, and the Steward's leakage-budget kernel with a reinforcement-learned responder | the static rule stops both variants as well as the adaptive one, or the agent stops the attack only by refusing honest verifiers |
| **P6** | Agents need identity too, and the project's DID/VC stack gives it to them | the Steward holds its own DID and a delegation credential signed by the vehicle owner (scope, expiry, revocable); verifiers check the chain owner → agent → proof | a verifier cannot tell an authorised agent from an unauthorised one |

Kill criteria are in the last column. A proposition that fails is reported as failed (rule 1.2.1).

##### 1.1 Pre-registered expectations (written before any measurement; rule 1.2.7)

These are expectations, not hypotheses of the thesis. They are recorded so that the report cannot tune to them.

| Id | Expectation | Condition | Verdict rule |
|---|---|---|---|
| Z-E1 | ZK-VIN Groth16 verification off chain (snarkjs, warm) takes under 100 ms, inside the V2V budget used for H3 | M0, this host | PASS iff median of N=30 < 100 ms |
| Z-E2 | ZK-VIN proving takes under 10 s on this host, so it belongs at registration or session start, not per message | M0 | PASS iff median of N=10 < 10 s; reported either way |
| Z-E3 | On-chain verification in the gate contract costs under 350,000 gas | M1 | PASS iff exact gasUsed < 350,000 |
| Z-E4 | A Groth16 proof is under 1 KiB as calldata (8 field elements) | by construction | PASS iff ABI-encoded proof < 1,024 bytes |
| Z-E5 | The undefended narrowing attack recovers model year exactly in at most ⌈log2(range)⌉ queries | simulation, seeded | PASS iff recovered on every seed |
| Z-E6 | The Steward holds adversary leakage under its budget on every seed of both attack variants, while serving at least 90 % of honest requests | simulation, seeded, 30 seeds | PASS iff both hold on all 30 seeds |
| Z-E7 | An unsalted SHA-256 of a VIN restricted to one manufacturer and model year is reversed by brute force on this host in under one hour | M0 | PASS iff measured rate × space < 3,600 s |

#### 2. Scope

**In.** Hash functions, commitments, Merkle trees, sigma protocols (Schnorr, Chaum–Pedersen, Cramer–Damgård–
Schoenmakers OR proofs, bit-decomposition range proofs), Fiat–Shamir, nullifiers, one SNARK (Groth16 via circom
and snarkjs) with an on-chain verifier; the ZK-VIN example; the Steward agent; the attack and defence; the
manual-burden inventory; three reports; figures; tests; CI; thesis integration map.

**Out (to-dos, §8).** STARKs, Bulletproofs and BBS+ implementations (surveyed, not built); a multi-party trusted
setup ceremony; recursive proofs; on-vehicle hardware timing; a live language model in CI.

**Placement.** Code in a new top-level layer `5_zkp-agent-identity/` (numbered after the four existing layers,
because it sits on top of all of them). Documents in `docs/zkp/`. Hardhat configuration beside the Phase 2 one,
`1_blockchain-identity/hardhat.zkp.config.js`, so Phase 1 sources, scopes and results of record are untouched.

#### 3. Work packages

| WP | Work | Output | Gate |
|---|---|---|---|
| WP0 | Plans and after-action report 28 opened | this file, `PLAN_1_PHASED_PROMPTS.md`, `PLAN_2_*.md`, `AFTER_ACTION_REPORT_28.md` | committed and pushed before WP1 |
| WP1 | Sources: a verified bibliography for ZKP history, identity, privacy, SSI, data economy, agent identity, hand-computation and error rates | `docs/zkp/SOURCES_ZKP.md` | every cited item has a reachable URL or DOI and a one-line note of what it supports |
| WP2 | **Primitives library `zkid`** (pure Python, readable, secp256k1): transcript and Fiat–Shamir, SHA-256/Keccak commitments, Pedersen commitments with a nothing-up-my-sleeve generator, Schnorr proof of knowledge, Chaum–Pedersen equality, CDS OR proofs, bit and range proofs, threshold proofs, Merkle trees, scoped nullifiers | `5_zkp-agent-identity/zkid/` | pytest: completeness, soundness (tampered and replayed proofs rejected), **special soundness by extraction** (two accepting transcripts with one commitment yield the witness) and **honest-verifier zero knowledge by simulation** (simulated transcripts accepted without the witness, distribution checks) |
| WP3 | **ZK-VIN circuit** (circom 2, circomlib Poseidon, comparators, Merkle inclusion), local Groth16 setup, proving and verification | `5_zkp-agent-identity/circuits/`, build script, committed artefacts with SHA-256 manifest | a valid witness proves and verifies; each false statement (wrong manufacturer, low model year, wrong region, wrong salt) fails witness generation |
| WP4 | **On-chain verifier and gate**: generated Groth16 verifier plus `ZkVinGate`, an identity-dependent transaction whose dependency is knowledge of the opening of the anchored commitment (closes AR-5), with scoped nullifiers against replay | `5_zkp-agent-identity/contracts/`, Hardhat tests | valid proof accepted; tampered proof, wrong commitment, replayed nullifier, wrong scope rejected; gas recorded |
| WP5 | **The Steward** (agent wrapper): vault, policy kernel, plain-English policy compiler (offline grammar, plus an optional language-model backend behind a strict schema), proof engine, leakage monitor, adaptive responder, hash-chained audit log, delegation credential and agent DID | `5_zkp-agent-identity/steward/` | pytest: policy compiled from English matches the expected structure; kernel refuses everything outside policy; delegation verified; audit chain tamper-evident |
| WP6 | **Attack and defence**: narrowing attack, Sybil-split variant, prompt injection, proof replay, linkage across verifiers; defences none / static / Steward | `5_zkp-agent-identity/attacks/` | Z-E5, Z-E6 evaluated over 30 seeds; injection and replay tests pass |
| WP7 | **Measurements**: sigma-protocol and Groth16 timings and sizes (M0), gate gas (M1), VIN brute force (M0), manual-burden inventory (E, from cited rates) | `5_zkp-agent-identity/results/*.json` with host, versions, commit, `code_clean` | every number produced by a committed script; proposed register rows written, not added as V without the author |
| WP8 | **Figures** (generated from committed data by a committed script): ZK pipeline flowchart, sigma protocol, ZK-VIN circuit, disclosure spectrum, agent architecture, hex wall, manual-versus-agent, attack leakage, learning curve, benchmarks, SSI spectrum tables | `5_zkp-agent-identity/figures/*.png`, `make_figures.py --check` | the check fails on stale data (shown to fire) |
| WP9 | **Three reports** (below) and the README gallery | `docs/zkp/*.md`, README section | each report states author, date, what binds it; every number names its source file |
| WP10 | CI, grand-run hook, after-action report closed, handback addendum | workflow steps; AAR 19 | CI green on the closing commit, or the failure reported |

#### 4. The worked example: ZK-VIN

A vehicle's MOBI VID birth record anchors a commitment to its VIN on chain (Phase 1 built salted-hash anchoring
and AES-GCM VIN encryption; SC-12 left the third tier). ZK-VIN supplies it.

**Statement.** "I know a VIN, a model year, a region code and a salt such that the Poseidon commitment of them
equals the commitment anchored for my identity; the VIN's world manufacturer identifier (its first three
characters) is in the set of authorised manufacturers whose Merkle root is published; the model year is at least
the verifier's threshold; the region equals the verifier's region; and here is a nullifier for this verifier's
scope, bound to this verifier's challenge."

**Public inputs.** commitment, manufacturer root, minimum model year, region, scope, challenge. **Public output.**
nullifier = Poseidon(salt, scope). **Private inputs.** the 17 VIN characters, model year, salt, Merkle path.

**Why it matters here.** A salted digest proves equality only (AR-5). Plain selective disclosure (Phase 1's
SD-JWT-style digests) reveals the attribute it discloses. ZK-VIN reveals one bit per predicate and nothing that
links two verifiers (scoped nullifiers), and a contract can depend on it.

#### 5. The Steward: the agent wrapper

```
 owner (plain English)            verifier / RSU / dApp / other agent
        │                                     │
        ▼                                     ▼
 ┌──────────────────────── Steward (agent DID + delegation VC) ─────────────────────┐
 │ Interpreter (language model or grammar) ──proposes──▶ Policy kernel (deterministic)│
 │                                                      │  budgets, scopes, consent   │
 │ Leakage monitor ◀──────── every disclosure ──────────┤  allow / coarsen / refuse   │
 │ Adaptive responder (Q-learning over request features)┘                            │
 │ Proof engine (zkid sigma proofs, Groth16 via snarkjs)   Vault (keys, salts, never  │
 │ Audit log (hash chain, Merkle root anchorable)          leave; agent signs, model  │
 │                                                          never sees them)          │
 └──────────────────────────────────────────────────────────────────────────────────┘
        │                                     │
        ▼                                     ▼
  ERC-1056 / MOBI VID / ZkVinGate        W3C VC verifier (Phase 1 layer)
```

The model never holds a key and never decides a disclosure. That separation is P4.

#### 6. The attack vector (P5)

**Predicate narrowing.** Every ZK-VIN proof reveals one bit ("model year ≥ t"). A verifier that chooses t
adaptively runs a binary search and learns the exact model year in about log2(range) proofs, each of them
zero-knowledge. The same works on any ordered attribute (birth date, odometer, mileage band). Each proof is
correct; the leak is in the protocol of asking. **Sybil split.** The verifier spreads its queries over many
verifier identities so that a per-verifier cap never trips. **Defences compared.** (a) none; (b) a static cap of
k proofs per verifier; (c) the Steward: a global leakage budget per attribute (bits of entropy removed from the
candidate set, across all verifiers), coarsening (answer a weaker predicate on a public bucket boundary) before
refusing, and a responder that learns from reward (honest service minus leaked bits) which response to give to
which request pattern. The demonstration shows (b) beating the single-verifier attack and losing to the Sybil
split, and (c) adapting to both. That is the "new attack vector, and the system adapts" the author asked for.

#### 7. The documents

| Document | Purpose | Notes |
|---|---|---|
| `docs/zkp/REPORT_A_ZKP_INTEGRATION.md` | What was built, tested and measured; primitives; the example; quantitative and qualitative properties; integration with each project layer; thesis map | build report, technical |
| `docs/zkp/REPORT_B_ZKP_AND_IDENTITY.md` | The standalone paper: introduction, history, cryptographic foundations (hashing, commitments, asymmetric cryptography, Merkle trees, pairings), ZKP taxonomy, ZKP and blockchains, identity and PII, privacy, data control, SSI, the reality of on-chain and anchored data, a mini literature review, algorithm breakdowns with flowcharts, **one integrated narrative-yet-technical section** and **one verbose technical section**, potential, limits | paper, to be cut down for the thesis |
| `docs/zkp/REPORT_C_AGENT_WRAPPED_IDENTITY.md` | The full-circle argument with evidence: the manual-burden proof, the custodian requirements, the agent wrapper, data hegemony and the user-as-product model, SSI as a spectrum (not a binary), the two tables (baseline identity-management functions; SSI extension) with this build's coverage, partial implementation by constraint, the brutal interface and the mediated one, plain-English rules, the attack and the adaptation, agents needing identity | argument, technical with narrative |
| `docs/zkp/SOURCES_ZKP.md` | the bibliography | verified links |
| `docs/zkp/THESIS_INTEGRATION_MAP.md` | which section goes into which chapter; proposed register rows; proposed RQ5 / H6 for the author's decision | author decisions marked |

#### 8. To-dos and liberties (things to try, to prove a thrust)

Marked **[try]** where this session attempts them, **[later]** where they are written down only.

1. **[try]** Schnorr proof of key knowledge verified on chain through the `ecrecover` trick, to compare a
   sigma-protocol verifier's gas with Groth16's.
2. **[try]** Brute-force reversal of an unsalted VIN hash, as the concrete reason salts and ZK exist (Z-E7).
3. **[try]** Simulator and extractor tests that make "zero knowledge" and "soundness" executable, not asserted.
4. **[try]** Ablation: the Steward with its learner off, with its interpreter off, with its global budget off.
5. **[try]** The Steward as a holder for a non-vehicle principal (an AI agent's own credential), to show the
   stack serves agents as subjects, not only as wrappers.
6. **[later]** BBS+ signatures for multi-message selective disclosure; compare with ZK-VIN.
7. **[later]** A PLONK or Halo2 version with a universal setup, removing the circuit-specific ceremony.
8. **[later]** Recursive aggregation of many vehicles' proofs at an RSU.
9. **[later]** On-vehicle timing on an embedded board (I-23 hardware path).
10. **[later]** A live language-model red team against the kernel in a scheduled job.
11. **[later]** A multi-party trusted setup with recorded transcripts.
12. **[later]** Mapping ZK-VIN onto the EU digital identity wallet's predicate requirements (I-17).

#### 9. Risks

| Risk | Effect | Mitigation |
|---|---|---|
| circom fails to build here | no SNARK | build from source with cargo; fall back to the circom2 WebAssembly package; worst case, the sigma-protocol layer still proves P1–P6 except the on-chain SNARK |
| The single-party setup is insecure | a reader mistakes it for production | stated on every artefact and in every report: the toxic waste is known to this host; a production deployment needs a ceremony (to-do 11) |
| Simulation results read as field results | over-claim | every simulation number is labelled as simulation with its seeds |
| The language-model backend cannot run in CI | untested path | the schema and kernel are tested with a scripted malicious model; the live backend is optional and never decides |
| Manual-burden numbers are estimates | read as measurements | status E; every rate cited; the operation counts themselves are measured |

#### 10. Order of execution

WP0 → WP1 (in the background) → WP2 → WP3 → WP4 → WP5 → WP6 → WP7 → WP8 → WP9 → WP10, with a commit and push at
each package boundary (rule 1.3.2).

#### Amendments

**A1 (2026-10-15, before any run of the attack simulation; not post hoc).** Z-E5 and Z-E6 are evaluated under these
parameters, fixed before the simulator was first executed: attribute model year, uniform prior over 1995–2026 (32
values, 5 bits); 40 honest requests per episode from six accredited insurers plus a 10 % share of first-time
unaccredited honest insurers; honest thresholds on a 5-year bucket boundary with probability 0.7, otherwise uniform
over 1996–2025; one adversary making 12 adaptive bisection queries interleaved at random, from one identity
(variant *single*) or a fresh identity per query (variant *Sybil*); defences: none; static cap of 2 answers per
verifier; global budget only (3.0 bits, no coarsening); Steward with fixed responder (3.0 bits, 5-year coarsening);
Steward with learned responder (the same plus Q-learning trained on seeds 10,000–12,999, disjoint from evaluation
seeds 1–30); Steward learner without budget (ablation). Honest service counts a request as served when the answer
settles the requester's question (an exact answer, or a coarsened proof that holds). Z-E6 is read per seed, as
written: on every one of the 30 seeds, adversary leakage ≤ 3.0 bits in both variants **and** honest service ≥ 90 %.

**A2 (2026-10-15, post hoc: added after the first trial run of the attack simulator, which was a wiring check on a
dirty tree and is not reported as a result).** The trial showed that in A1's threat model the adversary never holds
an accreditation credential, so a learner can separate it from honest verifiers by that feature alone, and the
ablation "learner without budget" looked strongest. That is an artefact of the threat model, not a defence. A third
variant, *insider* (the adversary's single identity holds an accreditation credential, as a malicious but licensed
insurer would), is added and reported separately under `post_hoc_A2_insider`. It does not enter Z-E5 or Z-E6, whose
definitions and verdicts are unchanged. The learner is not retrained on it. No code that produces the pre-registered
variants changed: the new branch is taken only when `variant == "insider"`.

## F.4 The CAV scenario suite H-1–H-10

Source `docs/cav-scenarios/PREREGISTRATION.md`, 191 lines, SHA-256 `6427ad1b9f36f2c81896754d6a29241bc713a2f11c569394df35656862c2ff2f`.

### CAV Scenario Suite — Pre-registration

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written and committed:** 2026-11-30, before any run of record.
**Plan:** `docs/PLAN_CAV_SCENARIOS.md`. **Budgets and their sources:** `docs/cav-scenarios/REQUIREMENTS.md`.
**Rule:** verdicts are reported as observed, pass or fail. An explanation found after the runs is labelled post hoc.

#### 1. What was seen before this was written (disclosure)

The suite was developed against single runs with **seed 1** of each arm, on the host that will make the runs of
record. Those development values are listed in section 6 so that a reader can judge how each threshold relates to
what was already known. Two thresholds below (H-2 and H-1 for platoon control) are ones the development runs suggest
SSI will **not** meet in every scenario. They are kept, because they are the thresholds a designer would ask for.

One property of the PKI baseline was found during development and is therefore not a hypothesis: the baseline changes
pseudonym certificate every 100 messages from a pool of 20, and checks its revocation list only when it meets a
certificate for the first time. A revoked vehicle is refused at its next new certificate, and never again once all
20 certificates have been seen. PKI revocation exposure is reported, with no threshold.

#### 2. Design

| Item | Fixed value |
|---|---|
| Scenarios and arms | The 6 scenarios and 15 arms of `cv2x-testbed/cav/registry.py` at the commit of this file |
| Runs | 30 per arm, seeds 1 to 30 (the SUMO seed and the engine's seed) |
| Simulator | SUMO 1.28.0 through `libsumo`; networks built by `netconvert` from the committed sources |
| Stacks | Every message is signed and verified under both stacks on the same traffic; the order alternates message by message |
| Latency arms | The 10 arms in `LATENCY_ARMS` run one at a time, nothing else running. The other 5 arms report counts and traffic outcomes and may run 3 at a time; their latency figures are not results |
| Warm-up | None discarded. First-contact verifications are part of the workload |
| Exclusions | None. A failed run stops the driver; no run is dropped or repeated selectively |
| Statistic | For each quantity, one value per run; the result is the **median over the 30 runs** with a 95 % bootstrap confidence interval of the median (10,000 resamples, seed 20261130) |
| Paired comparisons | Arms of one scenario are compared run by run (same seed). The statistic is the median of the 30 differences or ratios, with the same interval |
| Code state | Runs of record come from a clean producing-code scope (`code_clean = true` in each result's header) |

**Definitions.**
- *Identity cost of a delivery* = time to sign the message + time to verify it at that receiver.
- *Share* = p99 of the identity cost of a class within one run, divided by the class budget.
- *Headroom H* (`cav/vqueue.py`) = the largest slowdown of every verification time at which the p99 time from arrival
  to verified stays within the budget and the receiver's utilisation stays below 1, with single-server first-in
  first-out verification and the arrival times of the traffic. Signing is not in the queue.
- *High-rate class* = a critical class with at least 1,000 deliveries per stack in the run. *Scenario headroom* = the
  smallest H among the scenario's high-rate classes. Event classes with fewer deliveries (join, warning, signal
  request, merge request) have their H reported, without a threshold, because a per-run p99 of a few dozen samples
  is the worst sample.

#### 3. Hypotheses and thresholds

| Id | Hypothesis | Quantity and threshold | Arms |
|---|---|---|---|
| **H-1** Identity share | Identity uses at most a tenth of each application's latency budget | For every high-rate class and each stack: median share ≤ 0.10 | main arm of C1 to C6 |
| **H-2** Headroom | An on-board unit ten times slower than the test host still meets every budget | For each scenario and each stack: median scenario headroom ≥ 10 | main arm of C1 to C6 |
| **H-3** SSI against PKI | SSI costs less than twice what PKI costs, under load | For each scenario: median of (scenario headroom PKI ÷ scenario headroom SSI) ≤ 2.0 | main arm of C1 to C6 |
| **H-4** Attacks | Every injected forgery or replay is refused | In every run of every arm, rejected = sent for every attack; role-layer attacks carry the reason listed in section 4 | all arms |
| **H-5** Revocation, bounded | With a re-check every k messages, a revoked identity is accepted for fewer than k further messages at any receiver | SSI role layer, maximum over receivers and runs: < 30 (C1, k = 30); < 5 (C4, k = 5); = 0 (C1, k = 1) | C1 refresh_k30, refresh_k1; C4 revocation_k5 |
| **H-6** Revocation, unbounded | With no re-check, a receiver that already trusts a revoked identity never refuses it | SSI role and vehicle layers: in every run, every receiver holding the identity still accepts it at the end of the run | C1 main |
| **H-7** Preemption works | Authenticated preemption shortens the emergency vehicle's trip | Median of (travel time no_preemption − travel time main), paired by seed: > 0, interval excluding 0. A run in which the vehicle does not finish counts its travel time as the time to the end of the run | C4 main, no_preemption |
| **H-8** The check is what stops the intruder | (a) main: 0 grants to the intruder in every run. (b) accept_all: at least 1 grant in every run. (c) Cross-street mean waiting time is higher in accept_all than in main: median paired difference > 0, interval excluding 0 | C4 main, accept_all |
| **H-9** A re-check every second is affordable | Median of (scenario headroom SSI refresh_k10 ÷ main), paired by seed: ≥ 0.80 | C6 main, refresh_k10 |
| **H-10** A replay flood does not starve the verifier | Median of (scenario headroom flood ÷ main), paired by seed: ≥ 0.80, each stack | C6 main, flood |

H-1's tenth and H-2's factor of ten are the thesis's own design thresholds, not taken from a standard. The nearest
published figure is Krishnan and Weimerskirch's 10 to 20 ms of acceptable security delay against a 100 ms message
interval (`REQUIREMENTS.md` section 3).

#### 4. Expected rejection reasons (H-4)

| Scenario | Attack | Layer | Expected reason |
|---|---|---|---|
| C1 | `ghost_member_pcm`, `ghost_join_request` | role | `credential_invalid` |
| C2 | `replay_in_window`, `replay_after_2s`, `tampered_warning` | PKI and SSI vehicle | rejected (these layers give no reason) |
| C3 | `rogue_rsu` / `tampered_spat` / `other_rsu` / `map_only_rsu` | role | `credential_invalid` / `wrong_key` / `binding` / `not_permitted` |
| C4 | `unauthorised_preemption` | role | `credential_invalid` |
| C5 | `tampered_answer`, `replayed_answer` | PKI and SSI vehicle | rejected |
| C6 flood | `replay_flood` | PKI and SSI vehicle | rejected |

#### 5. Reported without a hypothesis

First-contact distance and time to the decision point (M3); neighbours in range and deliveries per second (M4); the
headroom when each first-contact or refresh verification carries an extra 1, 10 or 100 ms (a status check, for
example a chain read); PKI revocation exposure; the merge with and without cooperation (C5); the stopping margins
of the receivers of the hard-braking warning (C2); the cost of a re-check on every message (C1 refresh_k1).

#### 6. Development values seen (seed 1, one run each)

| Quantity | PKI | SSI |
|---|---|---|
| C1 main, PCM headroom | 13.9 | 7.7 |
| C1 main, PCM p99 identity cost (ms; budget 10) | 0.45 | 0.95 |
| C1 main, BSM headroom | 19.5 | 11.0 |
| C3 main, BSM headroom (40 s) | 21.9 | 13.3 |
| C4 main, BSM headroom | 17.5 | 11.6 |
| C5 main, BSM headroom | 31.1 | 18.4 |
| C6 main, BSM headroom | 11.4 | 7.7 |
| C6 refresh_k10, BSM headroom | 10.6 | 6.7 |
| C6 flood, BSM headroom | 10.9 | 7.1 |
| C1 refresh_k30, maximum accepted after revocation (role layer) | | 24 |
| C4 revocation_k5, maximum accepted after revocation (role layer) | | 1 |
| C4 emergency vehicle travel time: main 60.8 s; no_preemption not finished in the run (the departure time was then moved earlier) | | |
| C4 grants to the intruder: main 0; accept_all 55, at 3 signals | | |
| C4 cross-street mean waiting: main 7.0 s; accept_all 9.8 s | | |

#### 7. Stated limits

- The radio is ideal: no loss, no channel access delay. Latencies are the identity cost alone and lower bounds on
  the total.
- H is a ratio against this host and this implementation (Python, `coincurve`, `cryptography`). It does not describe
  a product.
- The PKI baseline has no permission model; for role-class messages its figures are authentication only.
- Message encoding is the testbed's JSON. No on-air sizes are claimed.
- Mobility is SUMO's models. C2 gates no action on the warning; C1, C4 and C5 gate one.
- Budgets are whole end-to-end budgets (`REQUIREMENTS.md` section 1).

#### Amendments

Any change after the first run of record is added here with its date and reason.

**A1 (2026-12-03), written before the runs it concerns.** The runs of record began on 2026-11-30 with the main arms
of C2, C3, C1, C5 and C6. The session then stopped for three days, and the container's kernel build changed in
between, so the later runs may be on a different physical machine of the same CPU model. Hypotheses H-9 and H-10, and
the C1 re-check comparison, divide one arm's headroom by another's, and the latency charter allows such a comparison
only within one host. Therefore the **C1 and C6 main arms are run again, immediately before their comparison arms**,
and the second runs are the results of record for those two arms. The first-session files are kept unchanged in
`cv2x-testbed/cav/results/session1/` and the atlas reports them beside the second runs. No value from the first
session was used to decide this: the decision follows from the break alone. The first-session medians were
SSI 7.25 and PKI 13.53 (C1), SSI 7.46 and PKI 11.90 (C6). The C2, C3 and C5 main arms are not re-run: no hypothesis
divides their headroom by another arm's. C4 had not started.

**A2 (2026-12-03), written after the runs; it changes no verdict.** H-6 is reported **FAIL**: on the SSI role layer,
all receivers of the revoked platoon member still accepted it at the end in 8 of 30 runs (30 of 30 on the vehicle
layer). The test as written counts every receiver that heard the member after the revocation at 45 s. In 22 runs the
joining truck joined after 45 s, met the revoked role credential for the first time, and refused it; that is the
first-contact check working, not a receiver that "already trusts" the identity. The hypothesis text and the test
therefore disagree, and the fault is in the test's design, fixed before the runs. The verdict is not changed and the
arm is not re-run. The atlas reports the breakdown (runs with a refusal, runs with a late join) from the committed
result files and labels it as read after the runs. A per-receiver record of first trust would be needed to test the
hypothesis as worded; the result files do not hold one. One run (seed 8) has no join: the joining truck never came
within the request distance of the platoon's tail.

**A3 (2026-12-03), written before the run it concerns: H-6b, the re-test of H-6 as worded.** The author asked for
H-6 to be tested as its text reads. H-6 keeps its FAIL; H-6b is a new hypothesis with its own run.

- **Disclosure.** This is written after the H-6 data and after a diagnostic look at seeds 1 and 8 (amendment A2). The
  pattern H-6b tests has therefore been seen. H-6b confirms or refutes it with a per-receiver record on all 30 seeds;
  it is not a blind prediction.
- **Run.** C1 main, seeds 1 to 30, the unchanged engine and scenario (`cv2x-testbed/cav/engine.py`, `c1_platoon.py`),
  driven by a new script `cv2x-testbed/cav/h6_retest.py` that reads the engine's delivery trace. Counts only, so the
  runs may be parallel. Result: `cv2x-testbed/cav/results_h6/h6_retest.json`.
- **Definitions.** For the revoked member and each SSI layer (role: platoon-control class; vehicle: BSM class), a
  receiver is **trusting** if it accepted at least one message of that layer from the member before the revocation
  time, and **late** if its first message of that layer from the member arrives at or after the revocation time.
- **H-6b threshold.** In every one of the 30 runs and on both layers: at least one trusting receiver exists; every
  trusting receiver refuses no message from the member after the revocation; and every trusting receiver accepts at
  least one in the last second of the run. Any refusal by a trusting receiver in any run is a FAIL.
- **Reported without a threshold.** The number of late receivers per run and how many of them refuse the member's
  first message.

**A4 (2026-12-11), written before the runs it concerns: the re-check sweep, hypotheses K-1 to K-4.** The suite
measured a re-check at three isolated points (C1 at k = 1 and 30, C6 at k = 10). It does not say how exposure and
cost move between them, so no re-check interval can be chosen from it. This amendment adds one study. It changes no
earlier hypothesis, verdict or result file.

- **Disclosure.** Written after all of the suite's results. Already seen: C1 keeps 50.9 % of SSI platoon-control
  headroom at k = 1; exposure at k = 30 is at most 24 messages (0.80 s on the role layer, 2.43 s on the vehicle
  layer); C6 keeps 0.936 [0.885, 0.958] at k = 10 (register #65, #67). Seen today while sizing and testing the
  driver, one run each: C6 never, seed 1 (SSI headroom 7.3); C1 k = 1, seed 1 (platoon-control SSI headroom 3.6);
  C1 k = 3, seed 2 (platoon-control SSI headroom 6.3; exposure 0 messages on the role layer and 1 on the vehicle
  layer). K-1 and K-4 therefore confirm or refute patterns already seen. K-2 and K-3 concern values of k not yet run
  on all seeds.
- **Run.** C1 (`c1_platoon`) and C6 (`c6_grid`), the unchanged engine, scenarios and networks, with a re-check
  every k messages for k = 1, 3, 10, 30 and never: 10 configurations. **Seeds 1 to 20** (20, not the suite's 30, to
  keep the session to about four and a half hours; stated here before the runs). One run at a time, nothing else
  running. The 10 configurations of a seed run back to back, in an order rotated by seed, so that every ratio is
  paired within minutes on the same host. Driver: `cv2x-testbed/cav/recheck_sweep.py`. Result:
  `cv2x-testbed/cav/results_k/recheck_sweep.json`. No run is dropped; a failed run stops the driver.
- **Statistics.** Headroom is the pre-registered quantity of section 2, on the tightest high-rate class: platoon
  control (10 ms) in C1 and the safety message (100 ms) in C6. The *ratio* of a run is its headroom divided by the
  headroom of the "never" run of the same seed. Results are medians over the 20 seeds with a 95 % bootstrap interval
  of the median (10,000 resamples, seed 20261211). Exposure is the suite's: messages accepted after the revocation
  by the worst receiver, and the seconds until the last of them, for the revoked platoon member in C1. C6 has no
  revocation, so it gives cost only.
- **K-1, exposure is bounded by k.** C1, both SSI layers, every k in 1, 3, 10, 30: the worst receiver's count,
  taken at its largest over the 20 runs, is less than k.
- **K-2, cost falls as k grows.** For SSI in C1 and in C6, the median ratio does not decrease along k = 1, 3, 10, 30.
- **K-3, the platoon has a workable interval.** For SSI in C1, at least one swept k has a median ratio of at least
  0.90 **and** an exposure of at most 1.0 s on both layers in every run. The 0.90 and the 1.0 s are this work's own
  design thresholds; no standard states them.
- **K-4, the earlier C6 point is reproduced.** For SSI in C6 at k = 10, the median ratio lies inside the interval
  of register #67, 0.885 to 0.958.
- **Reported without a threshold.** The same ratios for PKI; headroom in absolute terms (a within-session figure, not
  to be compared with the suite's); the table of k against exposure and ratio, from which a reader may choose k.
- **What this cannot show.** The cost of a re-check here is an in-process verification. A re-check that reads a
  chain or a status service costs more (atlas §3). The sweep gives the shape of the trade-off on this host only.

## F.5 The gas charter (class G rules every gas figure obeys)

Source `docs/testing/GAS_CHARTER.md`, 100 lines, SHA-256 `171c69ddb9aaef887d5cc15af093729e91685709fdf7ee5b13bdcab2ba591214`.

### Gas Charter (Class G)

**Generated** by `docs/testing/gas_charter.py`; do not edit. **Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-10-15 (WM-2 step B2; TSR P4-3; guide rule 1.1.10).

#### 1. The rule
Every gas figure quoted in the thesis or the register is in exactly one class, and is quoted as its class says.

| Class | Meaning |
|---|---|
| G-exact | deterministic for its inputs: one value, quoted as exact |
| G-seeded | an incidental random input fixed by a recorded seed: exact for that seed |
| G-first-call | deterministic, but the first call meets different contract state: two exact values (first call, steady state) |
| G-mode | varies across the iterations of one cell with per-iteration inputs (keys, signatures, ids), each deterministic, so the cell reproduces run to run: the mode is quoted, with the range beside it |
| G-range | the varying input is the thing measured: a range over declared seeds or runs |
| G-derived | computed from other gas figures; inherits their classes |
| G-history | a record of how a past run's gas moved; not a current measurement |

#### 2. The metrics harness's varying cells (run of record `7a9a996`)

Of **119** transaction cells (36 iterations each: 1 exact + 5 warm-up + 30 samples), **33** vary in total gas. The harness's own `gasDeterministic` flag tracks **execution** gas only (its comment: total gas "may differ by a few units through calldata zero-byte pricing"), so it marks 15 cells; the other 18 vary in calldata only. The harness tables quote the **mode**; `crud.json` stores each cell's `gasUsedRange`. Causes, computed from every iteration in `raw.jsonl`:

| Cause | Cells |
|---|---:|
| calldata zero bytes | 30 |
| execution path differs | 7 |
| value-dependent opcode cost | 4 |
| first-call state | 4 |

| Standard | Operation | mode | min | max | Δ execution | Δ EVM steps | cause | harness flag | class |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| cvin | `C1_create_identity` | 271,402 | 271,352 | 271,402 | 26 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| cvin | `C2_create_with_attributes` | 1,015,730 | 1,015,666 | 1,015,730 | 52 | 16 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| cvin | `P1_create_presentation` | 50,992 | 50,980 | 50,992 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| cvin | `V3_anchor_status` | 294,195 | 294,145 | 294,195 | 26 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| cvin | `V5_revoke_credential` | 93,498 | 93,488 | 93,498 | 2 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| erc1056 | `P1_create_presentation` | 34,206 | 34,194 | 34,206 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc1056 | `U5_meta_tx` | 62,646 | 62,634 | 62,646 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc1056w | `P1_create_presentation` | 45,257 | 45,245 | 45,257 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc4337 | `P1_create_presentation` | 71,764 | 71,752 | 71,764 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc4337 | `U5_meta_tx` | 141,767 | 141,731 | 141,767 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc4337 | `V1_issuer_key_anchor` | 49,151 | 49,139 | 49,151 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc721 | `C1_create_identity` | 402,567 | 399,767 | 402,567 | 2800 | 0 | first-call state (same storage writes; a slot already warm or set) | execution varies | G-first-call |
| erc721 | `D3_deactivate_identity` | 27,689 | 27,677 | 27,689 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc721 | `U1_rotate_controller` | 179,470 | 176,670 | 179,470 | 2800 | 0 | first-call state (same storage writes; a slot already warm or set) | execution varies | G-first-call |
| erc725 | `C1_create_identity` | 656,480 | 656,468 | 656,480 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc725 | `C2_create_with_attributes` | 1,496,440 | 1,496,404 | 1,496,452 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc725xy | `P1_create_presentation` | 72,369 | 72,357 | 72,369 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc725xy | `V1_issuer_key_anchor` | 49,745 | 49,721 | 49,745 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc735 | `C2_create_with_attributes` | 2,558,496 | 2,558,472 | 2,558,521 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `D2_revoke_attribute` | 96,611 | 96,601 | 96,611 | 2 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| erc735 | `P1_create_presentation` | 294,868 | 294,844 | 294,893 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `U3_set_attribute` | 318,054 | 318,005 | 318,054 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `V3_anchor_status` | 345,920 | 345,908 | 345,945 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `V5_revoke_credential` | 92,273 | 92,264 | 92,273 | 3 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| lsp8 | `C1_create_identity` | 135,544 | 135,544 | 152,644 | 17100 | 0 | first-call state (one more new storage slot) | execution varies | G-first-call |
| lsp8 | `C2_create_with_attributes` | 373,187 | 373,103 | 373,187 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `D2_revoke_attribute` | 37,807 | 37,788 | 37,807 | 5 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| lsp8 | `D3_deactivate_identity` | 43,044 | 43,032 | 43,044 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `U1_rotate_controller` | 83,380 | 80,580 | 83,380 | 2800 | 0 | calldata zero bytes; first-call state (same storage writes; a slot already warm or set) | execution varies | G-mode |
| lsp8 | `U3_set_attribute` | 100,574 | 100,550 | 100,574 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `U4_transfer_vehicle` | 83,380 | 83,368 | 83,380 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `V3_anchor_status` | 54,893 | 54,881 | 54,893 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `V5_revoke_credential` | 32,231 | 32,219 | 32,231 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |

**What follows.**
- **No random input.** The harness draws every fresh key from `keccak256("cvin-bench/fresh-key/v1", 42, i)` and every credential hash from a salted keccak, both skipping values with a zero byte (register §5.A), and ethers signs deterministically (RFC 6979). A cell therefore reproduces from run to run (register §5.A, reproducibility). What varies is the input from one iteration to the next: the 36 iterations of a cell use 36 different keys, and the values derived from them (signatures, token ids, created addresses) are not filtered for zero bytes. These cells are G-mode, not G-seeded: the mode is reproducible, and a single cell is quoted with its `gasUsedRange`.
- **The fix, at A6.** Extending the zero-byte rule from keys and hashes to every derived calldata value (or quoting the range per cell) would move the calldata cells to G-exact. The harness code is frozen until its re-run of record (WM-2 A6, N-19), so the change lands there.
- **First-call state:** deterministic. The first iteration meets a contract-global slot in a different state; quote the steady state (the mode) and, where the first call matters, its value too.
- **Mechanisms not isolated:** the 8-step execution-path difference and the 2–5 gas value-dependent difference follow the per-iteration key and signature, but are not traced to an opcode. That is stated, not assumed. The plan's guess of "address-dependent storage" is not borne out: no varying cell changes its storage writes except lsp8 C1, which is first-call state.

#### 3. Register rows that report gas (status V)

| Row | Class | Why |
|---|---|---|
| #1 | G-exact | Hardhat test suite, fixed signers |
| #3 | G-exact | gas-reporter average over the suite's calls; exact for the suite, not a single operation |
| #6 | G-derived | ratio of exact creation costs (#25) |
| #21 | G-range | testbed ERC1056Registry writes in the PKI-vs-ERC-1056 experiment: receipt gas over 50 iterations varies by calldata zero bytes; the row quotes the maximum with the range in the result file |
| #22 | G-range | the row reports 37,767–37,791 from calldata zero bytes |
| #25 | G-exact | benchmark_gas.js with fixed signers and its own run-to-run determinism check |
| #26 | G-derived | scaling and lifetime figures built from exact per-operation costs |
| #28 | G-exact | security scenarios with fixed accounts; the attestEvent gas is a single run |
| #29 | G-mode | metrics harness: modes of 36 iterations; varying cells in §2 |
| #30 | G-mode | metrics harness lifecycle: sums of per-operation modes |
| #31 | G-mode | metrics harness scale: modes; the row notes ≤ 12 gas from tokenId width |
| #33 | G-range | lifecycle parity: the row reports birth 398,274–398,298 |
| #34 | G-mode | metrics harness: modes of 36 iterations; varying cells in §2 |
| #35 | G-mode | metrics harness lifecycle: sums of per-operation modes |
| #36 | G-derived | dominance analysis over #34 and #35 |
| #38 | G-exact | pseudonym pool: the row states gas exact |
| #39 | G-mode | metrics harness over HTTP-RPC: gas identical to the in-process run of record (#29, #34, #35); modes as there |
| #42 | G-history | gas moved by the 2026-10-04 defect fixes |
| #43 | G-history | gas moved by the pass-06 fixes |
| #47 | G-range | I4 over declared seeds 1–30; seed 1 exact (WM-2 B1) |
| #49 | G-mode | metrics harness storage and log counts; gas column inherits §2 |
| #50 | G-mode | metrics harness: ERC-1056 U5 varies 62,634–62,646 (calldata only); U3 exact |
| #54 | G-mode | metrics harness: P1 and X1 cells are modes; re-run on the merged tree, run 2026-10-21T03-28-59Z_a9e2a28 |
| #58 | G-exact | layer 5 measure_gas.js: fixed proof and signers, receipt gas; view rows are eth_estimateGas |

24 rows classified; every V row whose claim mentions gas (22) has a class.

<!-- ===== content-blocks/CB-APP-G-defect-log.md (appendix, extends Ch. 4 §4.5, Ch. 6 §6.3) ===== -->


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

<!-- ===== content-blocks/CB-APP-H-glossary.md (appendix, extends front matter or back matter) ===== -->


# Appendix H — Glossary of terms as this thesis uses them

Terms are defined as the thesis uses them, which is sometimes narrower than the field does. Each entry points to
the section where the term is first used with that meaning. No numbers appear here; they are in the sections.

## H.1 Measurement vocabulary

| Term | As used here | First used |
|---|---|---|
| Claim register | `docs/MEASUREMENT_CONDITIONS.md`: one row per reported figure with its value, source file, commit and status. Every number in the thesis cites a row. | §3.2 |
| Status V / E / S / U / B | Verified on the trunk / estimated / superseded by a later row / unverified / blocked. Only V rows are quoted as current; S rows appear only with a history marker. | §3.2, Appendix B |
| Run of record | The single run whose outputs a register row quotes, identified by timestamp and commit in its `meta.json`; valid only from a clean tree after `npm ci`. | §3.2, §5.1 |
| Fixture | One of three deployment contexts in which gas is measured: the point benchmark, the metrics harness, the testbed registry. Figures from different fixtures are never placed in one table. | §3.4.3 |
| Point benchmark (M1) | Thirty repetitions of one operation set on fresh deployments; gas variance is zero by construction. | §3.4.1 |
| Metrics harness (M1-H) | The per-operation and lifecycle harness over all nine standards, with its own run of record. | §3.4.2 |
| Twelve-gas class | A movement of gas in multiples of 12 caused by calldata zero-byte counts or by the metadata hash after a comments-only change; reported as a property of the EVM, not noise. | `CB-MN-1`, §3.11 |
| Lineage A / Lineage B | The hub's terms: A is its sandbox comparison; B is this repository's applied vehicular system. Nothing here is compared cell by cell with A. | Front matter |
| Pre-registration | A threshold committed to the repository before the run that tests it; amendments are dated inside the document and marked post hoc or not. | §3.9, Appendix F |
| Verdict | PASS or FAIL against the pre-registered threshold as written; never re-thresholded; "reported" where no threshold was registered. | §3.9 |
| Headroom | The factor by which every verification could slow before the p99 arrival-to-verified time exceeds the application's budget; a host-relative number. | §5.4.4 |
| Identity share | The fraction of a message class's latency budget consumed by the identity check at p99. | §5.4.4 |
| Freshness-k | A verifier that re-reads the registry every k-th message; exposure after a revocation is at most k − 1 messages. | §5.4.2, §6.4 |
| Dominance analysis | Pairwise comparison over six declared criteria; a standard is dominated if another is at least as good on all six and better on one. | §5.6.5 |
| Charter | A committed rule set (gas charter, latency charter) that the pre-push script enforces, e.g. no cross-host latency comparison. | §3.5 |
| Guard and probe | A check that fails the build; a probe is the demonstration that it fails on a broken version. A guard without a probe is not evidence. | §4.8 |
| Freeze (THESIS_FREEZE) | The thesis text of record frozen on a dated commit; this draft does not edit it and labels later work post-freeze. | §1.5 |
| History marker | A word (superseded, history, was, pre-merge) on a line that quotes a superseded figure, so the stale-figure checker accepts it as a quotation of the past. | Appendix B |

## H.2 Identity vocabulary

| Term | As used here | First used |
|---|---|---|
| DID, DID document | A W3C decentralised identifier and the document a resolver returns for it; here `did:ethr` resolved from an ERC-1056 registry. | §2.1.2 |
| Verifiable credential, presentation | A signed claim set and its holder-signed wrapper, per the VC Data Model; verified off-chain against cached issuer state. | §2.1.2 |
| Implicit / minted / deployed creation | The three cost classes of identity creation: an event write, a token write, a contract per identity. | §2.2 |
| Event-log identity | An identity whose state is reconstructed from registry events (ERC-1056); nothing in storage names it. | §2.2, §4.2.1 |
| Soulbound | A token that the holder cannot transfer; here the ERC-1155 birth credential. | §4.2.3 |
| Claim holder | A per-identity contract storing issuer-signed claims on-chain (ERC-735). | §4.2.4 |
| Smart account, EntryPoint, UserOperation | ERC-4337's account contract, the singleton that validates and executes for it, and the signed request it processes. | §4.2.5 |
| Hybrid (CVIN-Combined) | This thesis's contract: event-log keys with on-chain claims under one owner gate. | §4.2.6 |
| MOBI VID | The Mobility Open Blockchain Initiative's vehicle identity profile; VID I is the birth record, VID II the lifecycle events. | §2.3, §4.2.7 |
| Pseudonym pool | A set of delegate keys rotated on a schedule so that messages are not trivially linkable; measured for gas and linkability. | §5.6.4 |
| Revocation exposure | The messages, seconds or traffic outcomes during which a verifier still trusts a revoked identity. | §6.4 |
| Identity-dependent transaction, gate | A contract call whose outcome depends on an identity check; the check is a gate of one of four kinds (authentication, authorisation, status, knowledge). | §2.7, §6.5 |
| Feature asymmetry | The difference between what every standard can do (the measured intersection) and what each also does (the union). | §6.3 |

## H.3 Vehicular vocabulary

| Term | As used here | First used |
|---|---|---|
| V2V, V2I, I2I | Vehicle-to-vehicle, vehicle-to-infrastructure and infrastructure-to-infrastructure messaging. | §2.4 |
| BSM, SPaT, PCM | Basic Safety Message, Signal Phase and Timing, Platoon Control Message: the message classes whose budgets the CAV suite uses. | §2.4.2, §5.4.4 |
| SCMS | The Security Credential Management System, the incumbent V2X PKI and this thesis's baseline shape. | §2.4.1 |
| RSU, TMC | Roadside unit and traffic management centre, the infrastructure identities of I1 to I5. | §4.4.3 |
| SUMO, TraCI | The traffic simulator and its control interface used by the CAV suite; the V2V campaign of record uses a mock mobility model instead. | §3.10, §4.4.4 |
| Scenario C1 to C6 | Truck platoon with a join, hard-braking warning, signalised intersection, emergency preemption, cooperative merge, congested grid. | §5.4.4 |
| Arm | One configuration of a scenario (main, attack, no-preemption, flood, refresh-k); thirty seeds each. | §3.10 |

## H.4 Zero-knowledge vocabulary

| Term | As used here | First used |
|---|---|---|
| ZK-VIN | A Groth16 circuit proving knowledge of a VIN commitment's opening and a predicate on it, verified on-chain once at registration. | §4.7.2 |
| Nullifier | The public value that prevents one proof being replayed as a second registration; its anonymity set is not studied. | §4.7.2, §7.5 |
| Narrowing attack | A verifier that learns a private attribute by a sequence of yes/no predicate queries. | §5.9 |
| Steward | The custodian agent that answers predicate queries on the vehicle's behalf under a leakage budget. | §4.7.3 |
| Leakage (bits) | The information about the private attribute a verifier gains from the Steward's answers, bounded per verifier. | §5.9 |
| zkid | The sigma-protocol primitives (Schnorr-style proofs) used beside Groth16. | §4.7.1 |

<!-- ===== content-blocks/CB-APP-I-figure-atlas.md (appendix, extends App. A; every chapter's figure list) ===== -->


# Appendix I — Figure atlas: every committed visual, where it comes from and where it goes

Generated from the tree; do not edit. One row per visual committed under `docs/`, grouped by the family that produces it,
with the generator that draws it, the manifest that captions it, the chapter the family's own integration notes send it to,
and whether a chapter may cite it. Titles are taken from the family's manifest where one names the file; numbers in
captions stay in the manifests, which carry their own register rows. The rule of §3.2 applies to figures as to tables:
a chapter cites a figure only if every value drawn in it is a register row of status V or a result file of record.

**191 visuals in 14 families.** Visual-trace figures illustrate one seed and are not evidence; X-series items are
exploratory and not citable until promoted; everything else is generated from results of record and guarded by a `--check`.

## I.0 Families

| Family | Items | Generator | Chapter home | May a chapter cite it? |
|---|---:|---|---|---|
| BP Blueprint set (author-directed) | 45 | `docs/blueprints/make_blueprints.py (SVG), render_png.js (PNG)` | Ch. 1 (BP-001); Ch. 3 (BP-401, 104, 106, 102); Ch. 4 (BP-101, 103, 105, 201–205, 601); Ch. 5 (BP-501–503, 403); Ch. 6 (BP-402, 302, 304); appendix: full set | citable: every value read from the results of record; `make_blueprints.py --check` in CI |
| DWG Technical data package drawings | 7 | `docs/tdp/make_blueprints.py` | Ch. 4 (general arrangement, substrate assembly, verification engine, freshness governor, evidence line); Ch. 3 (threat envelope); Ch. 4 §4.7 (ZK-VIN gate and Steward) | citable: generated from code; `make_blueprints.py --check` in prepush |
| FOCUS Phase 2 focus figures | 4 | `docs/phase2/focus/make_focus_figures.py` | Ch. 5 §5.2.3 (state vs lifetime gas), §5.7 (read cost vs history), §5.3 (lifecycle parity) | citable: register rows named in the manifest; `--check` in prepush |
| CAV CAV scenario suite figures | 2 | `docs/cav-scenarios/make_atlas.py` | Ch. 5 §5.4.4 (headroom by scenario; C4 preemption arms) | citable: drawn from `cv2x-testbed/cav/results`; atlas `--check` in prepush |
| PRES Presentation figures | 8 | `docs/presentation/make_presentation.py` | Ch. 5 (create gas, lifetime, V2V latency, freshness-k, I1 per run, I3 bound); Ch. 3 (register); defence | citable: from the results of record; `--check` in prepush |
| DASH Dashboards and review figures | 15 | `docs/figures/make_dashboard_data.py, make_verification_figure.py, make_review_figures.py, make_result_cards.py` | Appendix A (verification dashboard); internal review record | dashboards citable (register-driven); review figures descriptive |
| IDTX IDTx / identity-function-set figures | 17 | `docs/idtx_core/figures/make_idtx_figures.py, make_p2…p6_figures.py` | Ch. 2 §2.7 (taxonomy, primitive stack); Ch. 6 §6.5 (gates, cost vs coverage, compound scenarios) | citable where the manifest names a register row; taxonomy figures are conceptual |
| ROOTS2 Roots thread, phase 2 | 18 | `docs/roots/phase2/figures/make_phase2_figures_v0-2.py` | Ch. 2 (full-stack atlas, secured-by chains); Ch. 6 §6.9 (measured vs designed, coverage matrix, V2X bottleneck, revocation tail) | v0-2 files current; un-suffixed files are the v0-1 history |
| ROOTS1 Roots thread, phase 1 (R3 breaking points) | 6 | `see `docs/roots/phase1/README.md`` | Ch. 2 §2.4 (stack requirements, breaking-point heatmap, trilemma, HAA-1 trust boundary, three flows) | conceptual; cite the R3 document, not a number |
| VIS Visual traces: road frames, contact matrices, attack board, replay | 43 | `cv2x-testbed/sumo/viz/thesis_figures.py, sumo_views.py` | Ch. 4 §4.4.2 (message path, V-1 to V-4); Ch. 5 §5.4 (V-5 to V-16) | illustrative: one seed from a named trace; the evidence is the 30-run statistics (#27, #44–#48). Captions say so. |
| ILL Illustrations and poster | 6 | `docs/visual/illustrations/make_diagrams.py; docs/visual/poster/build_poster.py` | Ch. 4 (message path, rotation vs DID, verification paths); defence poster | conceptual diagrams; the poster quotes register rows |
| DECK Defence deck renders | 12 | `docs/visual/deck/build_deck.js` | defence (`CB-TALK-1`) | renders of slides; not cited in chapters |
| X X-series (exploratory, Claude-initiated) | 7 | `docs/figures/x_series/make_x_series.py` | none until promoted | **not citable** in a chapter until the author promotes an item into an author-directed series |
| TCS Implementation-side draft figures | 1 | `tools/thesis_code_side/make_decision_matrix.py` | Ch. 6 §6.2 (`CB-06-ALT-1`) | citable: cells read from the security matrix and register |

⟦AUTHOR: which families enter the thesis volume at full size (default: blueprints BP-000 first, as `INTEGRATION.md` says),
which are cited by reference only, and whether any X-series item is promoted.⟧

## I.BP Blueprint set (author-directed)

Generator: `docs/blueprints/make_blueprints.py (SVG), render_png.js (PNG)`. Chapter home: Ch. 1 (BP-001); Ch. 3 (BP-401, 104, 106, 102); Ch. 4 (BP-101, 103, 105, 201–205, 601); Ch. 5 (BP-501–503, 403); Ch. 6 (BP-402, 302, 304); appendix: full set. Citable: every value read from the results of record; `make_blueprints.py --check` in CI. Per `docs/blueprints/INTEGRATION.md`. Sheets carry a programme-style title block that is the thesis's own.

Caption source: `docs/blueprints/PLAN_1_BLUEPRINT_PROGRAMME.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/blueprints/sheets/BP-000` | svg | Drawing index, legend and how to read a sheet |
| `docs/blueprints/sheets/BP-001` | svg | General arrangement — the layer ladder, inboard profile |
| `docs/blueprints/sheets/BP-100` | svg | Primitive and function atlas |
| `docs/blueprints/sheets/BP-101` | svg | Cryptographic primitive library — parts list |
| `docs/blueprints/sheets/BP-102` | svg | EVM primitives and the gas schedule the registries pay |
| `docs/blueprints/sheets/BP-103` | svg | ERC-1056 registry — section through the engine |
| `docs/blueprints/sheets/BP-104` | svg | The basic digital-ID set — IMinimalSSI F1–F12 and the catalogue ops |
| `docs/blueprints/sheets/BP-105` | svg | CVIN-Combined hybrid — section through the thesis's own engine |
| `docs/blueprints/sheets/BP-106` | svg | Nine substrates — comparative sections, state model and create gas |
| `docs/blueprints/sheets/BP-107` | svg | ERC-721 vehicle NFT — section |
| `docs/blueprints/sheets/BP-108` | svg | ERC-725 basic proxy — section |
| `docs/blueprints/sheets/BP-109` | svg | ERC-725 X+Y smart account — section |
| `docs/blueprints/sheets/BP-110` | svg | ERC-735 claim holder — section |
| `docs/blueprints/sheets/BP-111` | svg | ERC-1155 soulbound credentials — section |
| `docs/blueprints/sheets/BP-112` | svg | ERC-4337 account + minimal EntryPoint — section |
| `docs/blueprints/sheets/BP-113` | svg | LSP8 identifiable asset (minimal) — section |
| `docs/blueprints/sheets/BP-201` | svg | DID resolution assembly — did:ethr event walk to DID document |
| `docs/blueprints/sheets/BP-202` | svg | Verifiable credential — structure and the six-stage verify pipeline |
| `docs/blueprints/sheets/BP-203` | svg | Selective disclosure and presentation — challenge and domain binding |
| `docs/blueprints/sheets/BP-204` | svg | MOBI VID I birth certificate — VIN privacy data flow |
| `docs/blueprints/sheets/BP-205` | svg | MOBI VID II lifecycle event and on-chain attestation (found-and-fixed) |
| `docs/blueprints/sheets/BP-301` | svg | Sequence — vehicle birth registration |
| `docs/blueprints/sheets/BP-302` | svg | Sequence — V2V BSM verification at 10 Hz with freshness-k cache |
| `docs/blueprints/sheets/BP-303` | svg | Sequence — ownership transfer and key rotation |
| `docs/blueprints/sheets/BP-304` | svg | State machine — vehicle identity over its life (17 events, roles) |
| `docs/blueprints/sheets/BP-305` | svg | Sequence — regular maintenance (use case 2) |
| `docs/blueprints/sheets/BP-306` | svg | Sequence — insurance claim after an accident (use case 4) |
| `docs/blueprints/sheets/BP-307` | svg | Sequence — manufacturer recall across a fleet (use case 5) |
| `docs/blueprints/sheets/BP-308` | svg | Sequence — cross-border import with presentation (use case 6) |
| `docs/blueprints/sheets/BP-309` | svg | Sequence — fleet management (use case 7) |
| `docs/blueprints/sheets/BP-310` | svg | Sequence — emissions testing and registration renewal (use case 8) |
| `docs/blueprints/sheets/BP-311` | svg | Sequence — theft and recovery (use case 9) |
| `docs/blueprints/sheets/BP-312` | svg | Sequence — autonomous-vehicle data sharing (use case 10) |
| `docs/blueprints/sheets/BP-313` | svg | Sequence — dealership trade-in and certified resale (use case 11) |
| `docs/blueprints/sheets/BP-314` | svg | Sequence — end-of-life decommission (use case 12) |
| `docs/blueprints/sheets/BP-401` | svg | Threat model — adversaries, trust bulkheads, security goals |
| `docs/blueprints/sheets/BP-402` | svg | Security-guarantee inheritance — what the ledger gives, what the application adds |
| `docs/blueprints/sheets/BP-403` | svg | Attack matrix — 54 cells, 43/43 applicable defended |
| `docs/blueprints/sheets/BP-501` | svg | Gas ladder — create-identity cost across the ten substrates |
| `docs/blueprints/sheets/BP-502` | svg | Latency budget — J2945/1 100 ms, P*(f), the freshness-k curve |
| `docs/blueprints/sheets/BP-503` | svg | CAV scenario instruments — headroom and verdicts |
| `docs/blueprints/sheets/BP-601` | svg | Deployment and test harness — the shipyard |
| `docs/blueprints/sheets/BP-701` | svg | Consensus and finality — deck L2 |
| `docs/blueprints/sheets/BP-702` | svg | Network and people — deck L1 |
| `docs/blueprints/sheets/BP-703` | svg | Compute, keys and energy — deck L0 |

## I.DWG Technical data package drawings

Generator: `docs/tdp/make_blueprints.py`. Chapter home: Ch. 4 (general arrangement, substrate assembly, verification engine, freshness governor, evidence line); Ch. 3 (threat envelope); Ch. 4 §4.7 (ZK-VIN gate and Steward). Citable: generated from code; `make_blueprints.py --check` in prepush.

Caption source: `docs/tdp/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/tdp/drawings/DWG-001` | svg | SIDE ELEVATION — the seven planes of the testbed, Phase 1 code per plane; a plane depends  |
| `docs/tdp/drawings/DWG-002` | svg | EXPLODED VIEW — ten substrate cylinders between the JS adapter manifold (benchmarks) and t |
| `docs/tdp/drawings/DWG-003` | svg | PROCESS FLOW — the message verification engine: eight stations in series; every rejection  |
| `docs/tdp/drawings/DWG-004` | svg | MECHANISM — the freshness governor: a per-sender message counter that forces a chain re-ch |
| `docs/tdp/drawings/DWG-005` | svg | PROCESS LINE — how a number travels from a producer to a document, and the inspection stat |
| `docs/tdp/drawings/DWG-006` | svg | ENVELOPE — adversaries A1-A4 against goals G1-G8 (docs/THREAT_MODEL.md), the lens that tes |
| `docs/tdp/drawings/DWG-007` | svg | PROCESS FLOW — layer 5: a vehicle proves a VIN predicate without the VIN (ZK-VIN) and a bo |

## I.FOCUS Phase 2 focus figures

Generator: `docs/phase2/focus/make_focus_figures.py`. Chapter home: Ch. 5 §5.2.3 (state vs lifetime gas), §5.7 (read cost vs history), §5.3 (lifecycle parity). Citable: register rows named in the manifest; `--check` in prepush.

Caption source: `docs/phase2/focus/FIGURES.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/phase2/focus/figures/f1_read_cost_vs_history` | svg | F1-2 Read cost against history |
| `docs/phase2/focus/figures/f1_state_vs_gas` | svg | F1-1 State written and lifetime gas |
| `docs/phase2/focus/figures/f2_lifecycle_parity` | svg | F2-1 Lifecycle operations, centralized vs on chain |
| `docs/phase2/focus/figures/f3_write_paths` | svg | F3-1 Direct and relayed writes |

## I.CAV CAV scenario suite figures

Generator: `docs/cav-scenarios/make_atlas.py`. Chapter home: Ch. 5 §5.4.4 (headroom by scenario; C4 preemption arms). Citable: drawn from `cv2x-testbed/cav/results`; atlas `--check` in prepush.

Caption source: `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/cav-scenarios/figures/c4_preemption_arms` | svg | Preemption arms |
| `docs/cav-scenarios/figures/headroom_by_scenario` | svg | Headroom by scenario |

## I.PRES Presentation figures

Generator: `docs/presentation/make_presentation.py`. Chapter home: Ch. 5 (create gas, lifetime, V2V latency, freshness-k, I1 per run, I3 bound); Ch. 3 (register); defence. Citable: from the results of record; `--check` in prepush.

Caption source: `docs/presentation/make_presentation.py`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/presentation/figures/f1_create_gas` | png | Create-identity gas, sorted |
| `docs/presentation/figures/f2_lifetime` | png | Lifetime cost ranking with its sensitivity band |
| `docs/presentation/figures/f3_v2v_latency` | png | Verification latency with confidence intervals |
| `docs/presentation/figures/f4_freshness_k` | png | Verify cost falls steeply from k = 1 to k = 5; the one-call probe cuts the k = 1 cost |
| `docs/presentation/figures/f5_i1_per_run` | png | I1 per run: the hardened SPaT path sits about 10 % above the BSM path in every run |
| `docs/presentation/figures/f6_i3_bound` | png | I3: per-run maxima never exceed the pre-registered bound k − 1; it is reached in the worst |
| `docs/presentation/figures/f7_register` | png | The claim register over WM-1 and its audit: five new verified rows (infrastructure), one r |
| `docs/presentation/figures/f8_review` | png | What the adversarial review found, by reviewer and severity |

## I.DASH Dashboards and review figures

Generator: `docs/figures/make_dashboard_data.py, make_verification_figure.py, make_review_figures.py, make_result_cards.py`. Chapter home: Appendix A (verification dashboard); internal review record. Dashboards citable (register-driven); review figures descriptive.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/figures/contribution_record` | html | contribution record (from the file name) |
| `docs/figures/master_atlas` | html | master atlas (from the file name) |
| `docs/figures/result_cards` | html | result cards (from the file name) |
| `docs/figures/results_dashboard` | html | results dashboard (from the file name) |
| `docs/figures/review_architecture` | png | review architecture (from the file name) |
| `docs/figures/review_criteria_matrix` | png | review criteria matrix (from the file name) |
| `docs/figures/review_roadmap_timeline` | png | review roadmap timeline (from the file name) |
| `docs/figures/verification_dashboard` | html, png, svg | verification dashboard (from the file name) |
| `docs/figures/x_series/X-01_operation_gas_heatmap` | png | X 01 operation gas heatmap (from the file name) |
| `docs/figures/x_series/X-02_fleet_amortisation` | png | X 02 fleet amortisation (from the file name) |
| `docs/figures/x_series/X-03_rank_reversal_create_vs_lifetime` | png | X 03 rank reversal create vs lifetime (from the file name) |
| `docs/figures/x_series/X-04_security_cost_frontier` | png | X 04 security cost frontier (from the file name) |
| `docs/figures/x_series/X-05_freshness_tradeoff` | png | X 05 freshness tradeoff (from the file name) |
| `docs/figures/x_series/X-06_read_path_calls_vs_latency` | png | X 06 read path calls vs latency (from the file name) |
| `docs/figures/x_series/X-07_state_vs_history` | png | X 07 state vs history (from the file name) |

## I.IDTX IDTx / identity-function-set figures

Generator: `docs/idtx_core/figures/make_idtx_figures.py, make_p2…p6_figures.py`. Chapter home: Ch. 2 §2.7 (taxonomy, primitive stack); Ch. 6 §6.5 (gates, cost vs coverage, compound scenarios). Citable where the manifest names a register row; taxonomy figures are conceptual.

Caption source: `docs/idtx_core/FIGURES.md`, `docs/idtx_core/figures/FIGURES_P2.md`, `docs/idtx_core/figures/FIGURES_P4.md`, `docs/idtx_core/figures/FIGURES_P5.md`, `docs/idtx_core/figures/FIGURES_P6.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/idtx_core/figures/p1_1_lifecycle_ring` | svg | Lifecycle ring |
| `docs/idtx_core/figures/p1_2_primitive_stack` | svg | Primitive stack |
| `docs/idtx_core/figures/p1_3_three_axis_taxonomy` | svg | IDTx three-axis taxonomy |
| `docs/idtx_core/figures/p1_4_three_worlds` | svg | Same decision, three worlds |
| `docs/idtx_core/figures/p1_5_inventory_funnel` | svg | Inventory funnel |
| `docs/idtx_core/figures/p1_6_minimal_to_full` | svg | Minimal set to full SSI |
| `docs/idtx_core/figures/p2_1_function_system_heatmap` | svg | Function x system heat map |
| `docs/idtx_core/figures/p2_2_tradeoff_profile` | svg | Trade-off profile |
| `docs/idtx_core/figures/p4_1_agent_idtx_taxonomy` | svg | Agent-IDTx classes on the taxonomy |
| `docs/idtx_core/figures/p4_2_ac3_ordering_race` | svg | AC3 revoke-agent-mid-task ordering race |
| `docs/idtx_core/figures/p4_3_two_objects` | svg | Two objects: alignment vs mechanism performance |
| `docs/idtx_core/figures/p5_1_cost_vs_coverage` | svg | Cost vs coverage scatter |
| `docs/idtx_core/figures/p5_2_footprint_vs_read` | svg | Footprint vs read-path tradeoff |
| `docs/idtx_core/figures/p5_3_cost_ranking` | svg | Lifetime-gas cost ranking |
| `docs/idtx_core/figures/p6_1_single_idtx_atoms` | svg | The six single-IDTx atoms on the taxonomy |
| `docs/idtx_core/figures/p6_2_c3_split_brain_platoon` | svg | C3 split-brain platoon: non-uniform revocation-visibility |
| `docs/idtx_core/figures/p6_3_compound_scenario_map` | svg | The compound scenario map (7 compounds) |

## I.ROOTS2 Roots thread, phase 2

Generator: `docs/roots/phase2/figures/make_phase2_figures_v0-2.py`. Chapter home: Ch. 2 (full-stack atlas, secured-by chains); Ch. 6 §6.9 (measured vs designed, coverage matrix, V2X bottleneck, revocation tail). V0-2 files current; un-suffixed files are the v0-1 history. Figures FIG-R15 and FIG-R16 take every number from `r7_calc_v0-2.py`.

Caption source: `docs/roots/phase2/figures/FIGURES_INDEX_v0-2.md`, `docs/roots/phase2/figures/FIGURES_INDEX.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/roots/phase2/figures/FIG-R10_reverse_anchor_categories` | svg | Reverse-anchor categories: where each RV category starts and which layers its rows anchor  |
| `docs/roots/phase2/figures/FIG-R10_reverse_anchor_categories_v0-2` | svg | Reverse-anchor categories: where each RV category starts and which layers its rows anchor  |
| `docs/roots/phase2/figures/FIG-R11_coverage_matrix` | svg | Coverage matrix: 19 RV categories × 22 measurement dimensions |
| `docs/roots/phase2/figures/FIG-R11_coverage_matrix_v0-2` | svg | Coverage matrix: 19 RV categories × 22 measurement dimensions (four-state, PN-27) |
| `docs/roots/phase2/figures/FIG-R12_anchor_chain_revocation_v0-2` | svg | Lead anchor chain: revokeCredential and the revocation window W |
| `docs/roots/phase2/figures/FIG-R12_anchor_chain_vc_endorsement` | svg | Anchor chain (a): VC endorsement — licence class upgrade (class 7 → class 5) |
| `docs/roots/phase2/figures/FIG-R13_new_breaking_points_heatmap` | svg | New breaking points by sub-layer × attack class (extends Phase 1 FIG-R2) |
| `docs/roots/phase2/figures/FIG-R13_new_breaking_points_heatmap_v0-2` | svg | New breaking points by sub-layer × attack class (extends Phase 1 FIG-R2) |
| `docs/roots/phase2/figures/FIG-R14_phase1_phase2_map` | svg | Phase 1 to Phase 2 map: documents, directions and tag ownership |
| `docs/roots/phase2/figures/FIG-R14_phase1_phase2_map_v0-2` | svg | Phase 1 to Phase 2 map: documents, directions and tag ownership (all R1–R9 issued) |
| `docs/roots/phase2/figures/FIG-R15_v2x_bottleneck_v0-2` | svg | V2X safety-message path: verification load vs neighbours — hardware and airtime bind befor |
| `docs/roots/phase2/figures/FIG-R16_revocation_tail_v0-2` | svg | Revocation latency W with intermittent RSU backhaul: mean vs tail quantiles |
| `docs/roots/phase2/figures/FIG-R7_full_stack_atlas` | svg | Full-stack atlas: LH + L0.1–L7.3 with key IMP/PRO/ALG/HW/SCF items |
| `docs/roots/phase2/figures/FIG-R7_full_stack_atlas_v0-2` | svg | Full-stack atlas: LH + L0.1–L7.3 with key IMP/PRO/ALG/HW/SCF items |
| `docs/roots/phase2/figures/FIG-R8_measured_vs_designed` | svg | Measured vs designed — the honesty map, one row per sub-layer |
| `docs/roots/phase2/figures/FIG-R8_measured_vs_designed_v0-2` | svg | Measured vs designed — the honesty map, one row per sub-layer |
| `docs/roots/phase2/figures/FIG-R9_secured_by_chains` | svg | Secured-by chains: four vertical traces from function or message to silicon |
| `docs/roots/phase2/figures/FIG-R9_secured_by_chains_v0-2` | svg | Secured-by chains: four vertical traces from function or message to silicon |

## I.ROOTS1 Roots thread, phase 1 (R3 breaking points)

Generator: `see `docs/roots/phase1/README.md``. Chapter home: Ch. 2 §2.4 (stack requirements, breaking-point heatmap, trilemma, HAA-1 trust boundary, three flows). Conceptual; cite the R3 document, not a number.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R1_stack_requirements` | svg | The eight-layer stack with the I2I and identity requirements (R3 Part I) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R2_breaking_point_heatmap` | svg | Breaking-point heat-map: layers × attack classes (R3 Part II) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R3_trilemma_solutions` | svg | The trilemma as a cost surface, with the programme's solutions placed (R3 Part III) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R4_HAA1_trust_boundary` | svg | HAA-1 hybrid anchored architecture with the trust boundaries drawn (R3 Part III, P3 §2) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R5_three_flows` | svg | Three identity flows traced down the stack (R3 Part IV) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R6_secured_by_graph` | svg | Who secures whom: the dependency graph from an I2I transaction down to the roots (R3 Part  |

## I.VIS Visual traces: road frames, contact matrices, attack board, replay

Generator: `cv2x-testbed/sumo/viz/thesis_figures.py, sumo_views.py`. Chapter home: Ch. 4 §4.4.2 (message path, V-1 to V-4); Ch. 5 §5.4 (V-5 to V-16). Illustrative: one seed from a named trace; the evidence is the 30-run statistics (#27, #44–#48). Captions say so..

Caption source: `docs/visual/FIGURES.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/visual/figures/packet_anatomy/F7_packet_anatomy` | png, svg | One message, anatomised |
| `docs/visual/figures/pairs/pair_t010` | png | pair t010 (from the file name) |
| `docs/visual/figures/pairs/pair_t020` | png | pair t020 (from the file name) |
| `docs/visual/figures/pairs/pair_t030` | png | SUMO beside the identity layer |
| `docs/visual/figures/pairs/pair_t040` | png | pair t040 (from the file name) |
| `docs/visual/figures/replay/replay_rogue_t12` | png | replay rogue t12 (from the file name) |
| `docs/visual/figures/replay/replay_sim_median_end` | png | replay sim median end (from the file name) |
| `docs/visual/figures/replay/replay_sumo_t45` | png | replay sumo t45 (from the file name) |
| `docs/visual/figures/replay/replay_viewer_t15` | png | replay viewer t15 (from the file name) |
| `docs/visual/figures/sim_50v_20s_seed1/F3_latency_strip` | png | Every verification against the budget |
| `docs/visual/figures/sim_50v_20s_seed1/F5_cold_warm_hist` | png | Cold vs warm |
| `docs/visual/figures/sim_50v_20s_seed6/F1_road_frame_t000` | png, svg | The road at t = 0 s |
| `docs/visual/figures/sim_50v_20s_seed6/F1_road_frame_t010` | png, svg | F1 road frame t010 (from the file name) |
| `docs/visual/figures/sim_50v_20s_seed6/F1_road_frame_t015` | png, svg | The road at t = 15 s |
| `docs/visual/figures/sim_50v_20s_seed6/F2_contact_matrix_veh_045` | png, svg | Verify once, check every message |
| `docs/visual/figures/sim_50v_20s_seed6/F3_latency_strip` | png | Every verification against the budget |
| `docs/visual/figures/sim_50v_20s_seed6/F4_attack_board` | png, svg | Attack board |
| `docs/visual/figures/sim_50v_20s_seed6/F5_cold_warm_hist` | png, svg | Cold vs warm |
| `docs/visual/figures/sim_50v_20s_seed6/F6_safety_events` | png, svg | Safety messages ride the verified path |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_replay/F9_rejections` | png | Rejected, and why |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_tamper/F9_rejections` | png | Rejected, and why |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F1_road_frame_t012` | png | The rogue on the road |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F2_contact_matrix_veh_035` | png | A receiver hit by the rogue |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F8_cold_stages` | png | Where cold latency goes |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F9_rejections` | png | Rejected, and why |
| `docs/visual/figures/sumo_coldmap/coldmap_sumo_traci_60s` | png | Where trust is paid for |
| `docs/visual/figures/sumo_contact_sheet` | png | sumo contact sheet (from the file name) |
| `docs/visual/figures/sumo_traci_60s/F1_road_frame_t015` | png | The road at t = 15 s |
| `docs/visual/figures/sumo_traci_60s/F1_road_frame_t045` | png | F1 road frame t045 (from the file name) |
| `docs/visual/figures/sumo_traci_60s/F2_contact_matrix_highway_flow_trucks.0` | png | F2 contact matrix highway flow trucks.0 (from the file name) |
| `docs/visual/figures/sumo_traci_60s/F3_latency_strip` | png | Every verification against the budget |
| `docs/visual/figures/sumo_traci_60s/F4_attack_board` | png | Attack board |
| `docs/visual/figures/sumo_traci_60s/F5_cold_warm_hist` | png | Cold vs warm |
| `docs/visual/figures/sumo_traci_60s/F6_safety_events` | png | Safety messages ride the verified path |
| `docs/visual/sumo_frames/frame_00000` | png | frame 00000 (from the file name) |
| `docs/visual/sumo_frames/frame_00050` | png | frame 00050 (from the file name) |
| `docs/visual/sumo_frames/frame_00100` | png | frame 00100 (from the file name) |
| `docs/visual/sumo_frames/frame_00150` | png | frame 00150 (from the file name) |
| `docs/visual/sumo_frames/frame_00200` | png | frame 00200 (from the file name) |
| `docs/visual/sumo_frames/frame_00250` | png | frame 00250 (from the file name) |
| `docs/visual/sumo_frames/frame_00300` | png | frame 00300 (from the file name) |
| `docs/visual/sumo_frames/frame_00350` | png | frame 00350 (from the file name) |
| `docs/visual/sumo_frames/frame_00400` | png | frame 00400 (from the file name) |

## I.ILL Illustrations and poster

Generator: `docs/visual/illustrations/make_diagrams.py; docs/visual/poster/build_poster.py`. Chapter home: Ch. 4 (message path, rotation vs DID, verification paths); defence poster. Conceptual diagrams; the poster quotes register rows. One rejected title illustration is kept as a prompt file only.

Caption source: `docs/visual/illustrations/README.md`, `docs/visual/poster/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/visual/illustrations/P1_message_path` | png, svg | hand-built SVG |
| `docs/visual/illustrations/P2_rotation_vs_did` | png, svg | hand-built SVG |
| `docs/visual/illustrations/P3_verification_paths` | png, svg | hand-built SVG; steps in the order of the verifiers in |
| `docs/visual/illustrations/P4_attack_wall` | jpg | Gamma image model, 2026-11-29 |
| `docs/visual/poster/cvin_v2v_poster_A1` | pdf | cvin v2v poster A1 (from the file name) |
| `docs/visual/poster/cvin_v2v_poster_A1_preview` | png | cvin v2v poster A1 preview (from the file name) |

## I.DECK Defence deck renders

Generator: `docs/visual/deck/build_deck.js`. Chapter home: defence (`CB-TALK-1`). Renders of slides; not cited in chapters.

Caption source: `docs/visual/deck/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/visual/deck/png/slide-01` | png | slide 01 (from the file name) |
| `docs/visual/deck/png/slide-02` | png | slide 02 (from the file name) |
| `docs/visual/deck/png/slide-03` | png | slide 03 (from the file name) |
| `docs/visual/deck/png/slide-04` | png | slide 04 (from the file name) |
| `docs/visual/deck/png/slide-05` | png | slide 05 (from the file name) |
| `docs/visual/deck/png/slide-06` | png | slide 06 (from the file name) |
| `docs/visual/deck/png/slide-07` | png | slide 07 (from the file name) |
| `docs/visual/deck/png/slide-08` | png | slide 08 (from the file name) |
| `docs/visual/deck/png/slide-09` | png | slide 09 (from the file name) |
| `docs/visual/deck/png/slide-10` | png | slide 10 (from the file name) |
| `docs/visual/deck/png/slide-11` | png | slide 11 (from the file name) |
| `docs/visual/deck/png/slide-12` | png | slide 12 (from the file name) |

## I.X X-series (exploratory, Claude-initiated)

Generator: `docs/figures/x_series/make_x_series.py`. Chapter home: none until promoted. **not citable** in a chapter until the author promotes an item into an author-directed series. Each carries a red stamp saying so.

Caption source: `docs/figures/x_series/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/figures/x_series/X-01_operation_gas_heatmap` | png | 01 operation gas heatmap |
| `docs/figures/x_series/X-02_fleet_amortisation` | png | 02 fleet amortisation |
| `docs/figures/x_series/X-03_rank_reversal_create_vs_lifetime` | png | 03 rank reversal |
| `docs/figures/x_series/X-04_security_cost_frontier` | png | 04 security–cost frontier |
| `docs/figures/x_series/X-05_freshness_tradeoff` | png | 05 freshness trade-off |
| `docs/figures/x_series/X-06_read_path_calls_vs_latency` | png | 06 read path |
| `docs/figures/x_series/X-07_state_vs_history` | png | 07 state vs history |

## I.TCS Implementation-side draft figures

Generator: `tools/thesis_code_side/make_decision_matrix.py`. Chapter home: Ch. 6 §6.2 (`CB-06-ALT-1`). Citable: cells read from the security matrix and register.

Caption source: `docs/thesis-code-side/content-blocks/CB-06-ALT-1-decision-matrix.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/thesis-code-side/figures/decision_matrix` | svg | Which standard, when: the nine standards and the hybrid on nine criteria (Ch. 6 §6.2) |

<!-- ===== content-blocks/CB-DEF-1-examiner-questions.md (alternate, extends Ch. 7 §7.5, Ch. 3 §3.11, Ch. 5 (the failures), defence preparation) ===== -->


# An examiner's question bank, with the answer the evidence supports and where it is

Each question is one a committee member could put from the draft's own limitations, failures and open defects. The
answer column gives the answer the committed evidence supports, nothing more, and the last column says where the
reader can check it. Numbers are the register's; the block adds no new ones. Questions marked ◆ have no complete
answer in the evidence and the honest reply is the one written.

## Q.1 On the method

| # | Question | Answer the evidence supports | Where |
|---|---|---|---|
| 1 | Why should I trust gas measured on a local Hardhat node? | Gas is defined by the EVM, so the same bytecode under the same fork rules costs the same on any EVM chain. The local node limits latency and inclusion claims, not gas. The public-testnet witness (M2) was prepared and not run. | §1.5, §3.4, §7.5 |
| 2 | Your intervals are over thirty seeds on one host. What do they mean on another? | Nothing about another host. The latency charter forbids cross-host comparison; two sessions on different hosts differed by up to 40 % in headroom, and that is why headroom is compared within one session only. | §6.6, §5.4.4, T6 in `CB-03-ALT-2` |
| 3 | You changed the hypotheses after the freeze. | Chapter 1's hypotheses were frozen 2026-10-30. Items pre-registered after that (the CAV suite, the ZK tier) are labelled post-freeze wherever cited, their thresholds were committed before the runs, and the one re-test (H-6b) is labelled as pre-registered after the pattern was seen. The frozen "all five supported" is withdrawn in §7.3. | §3.9, §7.3, Appendix F |
| 4 | Six operations across nine standards: aren't you pricing the lowest common denominator? | Yes, by design; the intersection is what makes the table comparable. What each standard does beyond it is treated as a result in §6.3 and the wider basic-identity set (#53, #54) is a second table. | §3.3, §6.3 |
| 5 | Three different creation figures for ERC-1056 appear in the thesis. Which is right? | All three, for three fixtures (point benchmark, harness, testbed) with different deployment contexts; the text names the fixture at every figure and never mixes them in one table. | §3.11 T3, `CB-APP-C` |

## Q.2 On the results

| # | Question | Answer the evidence supports | Where |
|---|---|---|---|
| 6 | H1 said ten times cheaper for update and you found under four. Why keep H1? | H1 is reported as not supported for update. The thesis keeps the hypothesis as stated and the verdict beside it rather than re-thresholding. | §7.3, Table 5.1 |
| 7 | Your own hybrid is dominated on every criterion. What was the point of building it? | To test H5's second half, which failed. What it shows is tunability: lifetime cost moves between the event-log and claim-holder profiles as the claim fraction moves. That is a design lever, reported as such. | §6.1, #36 |
| 8 | Is 0.142 ms per message meaningful when the radio is excluded? | It is the identity cost alone and a lower bound on end-to-end latency. Its use is relative: 1.6× PKI, forty times less than a chain read per message, and at most 7.3 % of any application budget on SUMO traffic. | §5.4.1, §6.6, #27, #63 |
| 9 | H-2 failed. Does the identity layer fit the densest scenario or not? | The pre-registered floor was a factor of ten everywhere; the congested grid leaves 8.5 for SSI and 13.2 for PKI. It fits on the host with margin; a unit ten times slower would not. The floor was the suite's, and it was kept. | §5.4.4 Table 5.5 |
| 10 | H-6 failed and then you passed H-6b. Isn't that moving the goalposts? | H-6 as written counted a truck that joined after the revocation and refused the member on first contact, which is the check working. H-6 is kept as FAIL; H-6b states what was meant, was pre-registered after the pattern was seen and labelled so, and passed with a per-receiver record. Both verdicts are in the table. | §5.4.4, #65, #68 |
| 11 | The Steward misses its service level on a large minority of runs. Is it fit for purpose? | It holds leakage under the ceiling on every run and refuses honest requests too often; the trade is visible and reported as a FAIL of Z-E6(b). Fit for purpose depends on which side an operator prefers to err on. | §5.9, §6.8, #61 |
| 12 | Your PKI baseline has no permission model. Doesn't that make the role-layer comparison one-sided? | Yes. Role-class attack and revocation results are reported as SSI-only, and the suite says what the PKI baseline does and does not test. | §6.4, §7.5, T12 |
| 13 | I1 is "at the edge of the band, not falsified". The hub says PASS. Which is it? | The same number, 1.197 against a band of [0.80, 1.20]. The register words it conservatively; the hub reads it as inside the band. The ruling is the author's (R-7) and both wordings are recorded. | #44, `HUB_RECONCILIATION_2026-12-12.md` R-7 |

## Q.3 On what is open

| # | Question | Answer the evidence supports | Where |
|---|---|---|---|
| 14 | D15: the guardian stays as a permanent super-owner after recovery. Is that a design or a bug? | Open at medium severity, named where it narrows the ERC-4337 recovery claim. Closing it with a time-boxed guardian is listed as future work. ◆ The intended recovery model is the author's to state. | `docs/DEFECT_LOG.md` D15, §6.2, §7.6 |
| 15 | D64: a plaintext VIN can reach the chain through the testbed's address derivation. | Open; named as the one path on which a plaintext VIN can reach the chain, and listed in future work. The ZK tier addresses the general question; this path is in the testbed, not the contracts. | D64, §7.5 |
| 16 | D53: a stranger can seize the owner of identity zero on the DID registry. | Open at low impact; the identity `0x0` is not a vehicle, and the finding is recorded against the reference registry as built. ◆ Whether to patch the reference contract or document the property is a decision. | D53 |
| 17 | D60: the headline lifecycle-parity latencies are from a run whose bytecode is gone. | Recorded; the row of record (#33) is the pre-registered M4 run with n = 50, and the hub's dirty-run row is the subject of ruling R-4. | D60, #33, R-4 |
| 18 | Seventeen relayed replays of 517 got through on one seed. | Reported as found and not re-thresholded: a per-receiver cache cannot see a replay of a message the receiver never heard. It is one attack class with a known gap. | §7.5, T13 |
| 19 | The Sepolia witness was never run. Why not? | It needs an RPC and a funded key as environment secrets, neither of which the repository holds; the script is committed and the run is the first item of future work. | §7.6, Appendix A |
| 20 | Nothing here was measured on a public chain, a radio, or a real vehicle. What has been shown? | That the identity path's own cost fits inside every budget with stated margin on one host, that the cache it relies on has a priced exposure, and that nine standards order themselves by design before any measurement. The boundaries are drawn in §1.5 and nothing is claimed across them. | §1.5, §6.6, §7.7 |

## Q.4 On contribution

| # | Question | Answer the evidence supports | Where |
|---|---|---|---|
| 21 | What is new here that a practitioner could not have worked out from the standards' texts? | The size of the span (33.7× at creation), the reversal over a lifetime, the price of freshness in four units that agree, the finding that the hybrid is dominated, and a defect in the attestation path that reading the text did not reveal. | §7.2, §7.4 |
| 22 | Which contribution would you defend if you could keep only one? | ◆ The author's answer. The evidence supports two candidates: the nine-standard table with its dominance analysis (#25, #36), or the priced revocation exposure on real traffic (#63–#69). | §7.4 |
| 23 | What would you do differently? | Run the headroom arms on a dedicated host and export traces; run the Sepolia witness first, not last; give the PKI baseline a permission model before the CAV suite; close D15 and D64 before the freeze. | §7.6 |

⟦AUTHOR: question 22, in your words, and whichever of 14, 16 and 22 you want to answer before the defence rather
than at it.⟧

⟦AUTHOR: add the three questions you most fear. The bank is only as useful as the questions you would not have
chosen.⟧

<!-- ===== content-blocks/CB-MN-1-twelve-gas.md (method-note, extends Ch. 3 §3.11, Ch. 6 §6.9) ===== -->


# Method note: why unit-precise gas moves by 12

Gas is deterministic for fixed calldata, bytecode and pre-state. Three things move a figure without changing what the
operation does, and all three were seen in this repository:

1. **Calldata zero bytes (EIP-2028).** A zero byte costs 4 gas and a non-zero byte 16, so a generated address or key
   with one more zero byte costs 12 gas less. 27 of 110 harness crud cells vary this way between iterations; I4's RSU
   key anchor ranges 52,582–52,606 across seeds (#47). Remedy: seed every incidental input and report the mode with
   the range; report an input that is the thing measured as a range over declared seeds.
2. **The metadata hash.** A comments-only NatSpec pass changed the compiler's embedded metadata hash, which is part of
   the deployment calldata, and moved ERC-735 creation (a deployment) 1,757,881 → 1,757,893 and two deployments
   by −12 (report 38). Execution gas was unchanged. Remedy: every unit-precise figure names its commit; a bytecode
   equivalence check (tools/run_identity/bytecode_equiv.py) separates metadata moves from code moves.
3. **The toolchain.** An unpinned Hardhat 2.29.1 moved two ERC-721 cells by +12 and +25 against the lockfile's 2.28.6
   (register §5.E). Remedy: runs of record come from npm ci only, and meta.json records hardhat and node.

A reader who meets a figure 12 gas from one in this thesis is almost certainly reading the same measurement under one
of these three. A figure that differs by more is a code change, and the register's superseded rows say which.

<!-- ===== content-blocks/CB-PAPER-1-nine-standards.md (paper-cut, extends Ch. 5 §5.2 §5.6.5 §5.7, Ch. 6 §6.1–6.3) ===== -->


# Paper cut 1 — Nine Blockchain Identity Standards on One Vehicular Operation Set: Exact Gas, Lifetime Reversal, and the Price of the Unused Surface

*Shape: 8 pages, two-column. Register rows in footnote form `[#n]`. No number here is new; every one is in Chapter 5
or 6 with its row. Section word budgets are given in brackets as a cutting guide. Figures and tables are named by their
thesis numbers; the paper renumbers them.*

## Abstract [150 words]

We implement nine Ethereum identity standards (ERC-1056, ERC-721, ERC-725, ERC-725xy, ERC-735, ERC-1155, ERC-4337,
LSP8, a MOBI VID V2 application profile) and one hybrid as vehicle identities under one compiler, one optimiser setting
and one identical six-operation set, and measure exact gas on a local chain (N = 30, σ = 0 for fixed inputs). Creating
an identity spans 33.7×, in three cost classes fixed by the design (implicit, minted, deployed), while updating spans
3.4–3.9×. Account abstraction adds a fixed 46,830 gas per operation. Over a modelled fifteen-year lifetime the order
reverses: the event-log standard is cheapest by 2.6–8×, and claim-storing standards pay the claim price per event. A
six-criterion dominance analysis places the hybrid off the frontier, dominated by ERC-4337. A feature-asymmetry audit
of the declared union (13 options × 14 families) against the exercised surface (92 demos, 1,758 steps) finds twenty of
the first twenty-six latent defects in features outside the measured intersection. We state when each standard fits
and release the harness.

## 1. Problem [½ page]

Vehicles need an identity that a verifier can check on the road and a regulator can trace over fifteen years. The
Ethereum ecosystem offers at least nine standards that could carry it, and the literature compares them by feature
tables, not by measurement on one workload. The question this paper answers is narrow and reproducible: for the same
six operations a vehicle identity must support, what does each standard cost in gas, exactly, and does the answer change
when the workload is a lifetime rather than a birth? A second question follows from doing the first honestly: what
does each standard carry that the operation set never touches, and what does that surface cost?

Contributions: (i) nine standards plus a hybrid implemented to one operation set under one toolchain, with the
condition under which every figure is exact [#25, Ch. 3 §3.4]; (ii) a creation/update/lifetime cost structure with
three classes and a reversal [#25, #30, #35]; (iii) a six-criterion dominance analysis [#36]; (iv) the feature-asymmetry
method and its defect yield [§6.3]; (v) a decision procedure [§6.2].

## 2. The nine contracts and the operation set [1 page]

One paragraph per standard from Ch. 4 §4.2.1–4.2.7, cut to two sentences each: what the identity *is* (an address with
an event log; a token; a per-vehicle contract; a smart account; a hybrid; a profile) and what creation means for it.
Table 4.1 (file, standard, lines, what it adds) as the paper's Table 1.

The operation set: create identity, update attribute, add delegate or claim, revoke, transfer, resolve. Each standard
maps the six to its own primitives; "—" where no primitive exists is a finding, not a gap in the method (Ch. 3 §3.3,
and the N/A reasons of the asymmetry block). Resolve is a read and costs no gas; it is measured in time in the thesis
and omitted here.

## 3. Method [1 page]

**Exactness.** solc 0.8.24, optimiser 200 runs with viaIR, cancun, OpenZeppelin 5.0.2, Hardhat 2.28.6, chainId 31337.
Thirty runs per cell, σ = 0 for fixed inputs; inputs include the keys, so random keys move calldata by multiples of 12
gas (the zero-byte rule) and are fixed by seed (Ch. 3 §3.4, CB-MN-1). The ordering is stable under optimiser runs of 1,
200 and 10,000 and under an HTTP-RPC node (491 of 491 common cells identical [#39]).

**Two fixtures, never mixed.** The point benchmark (Table 5.1) deploys once and measures each operation on a prepared
identity; the metrics harness (Table 5.2) uses fresh accounts and a fixed dataset and so sees cold-slot effects and a
different notion of "create" for the deployed class. Every number says which fixture it comes from.

**Lifetime.** A modelled profile (1 birth, 35 appends, 3 transfers, ±50 % band on the recurring load) priced from the
point benchmark [#30], and a measured 17-event lifecycle on the harness [#35]. Both are reported; they agree on the
order.

**Dominance.** Six declared criteria: lifetime gas, fresh storage writes, read-path RPC calls at history 50, read-path
time after the lifecycle, core operations supported, constant-time on-chain credential check [#36].

**Asymmetry.** Per-option manifests declare 14 capability families (M measured / I implemented / — not applicable); an
L1 test matrix observes 9 mechanisms on 11 options with gas; 92 demos exercise every public function (Ch. 6 §6.3, CB-06-1).

## 4. Results [3 pages]

**4.1 Creation spans 33.7×; update does not.** Table 5.1 as the paper's Table 2. Create: 52,216 (hybrid, first key
write on an implicit identity) to 1,757,893 (ERC-735, a per-vehicle deployment) [#25]. The three classes appear in order:
implicit (52k), minted (108k–545k), deployed (519k–1.76 M). Update: 35,116–137,096, with ERC-721 and ERC-725 at 3.4× and
3.9× of ERC-1056, not 10×; the half of H1 that fails. Transfer is cheapest where it is an owner-key write (28k) and dearest
where a record moves with the owner (174,670 ERC-721; 200,155 MOBI).

**4.2 Account abstraction costs a fixed 46,830 gas per operation.** 49,343 direct against 96,173 through the EntryPoint
[#25]; the harness measures +47,116 on its own fixture [#34, #50]; bundler and paymaster costs excluded, so a lower
bound. The only other relayed write path, ERC-1056's signed attribute, costs +27,622 [#50].

**4.3 A verifiable claim on chain costs several event writes.** 291,977 (hybrid) and 298,358 (ERC-735) for a claim with a
recovered issuer signature against 54,831 for an ERC-1056 delegate [#25].

**4.4 Footprint.** For the same attribute write: ERC-1056 1 SSTORE, 0 fresh slots, 288 bytes of log; ERC-721 4/4;
ERC-725 5/4; ERC-735 13/12 [#49]. Over the 17-event lifecycle, fresh-slot writes run from 8 (ERC-1056) to 149 (ERC-735)
[#35]. Figure: fresh slots per lifecycle, one bar per standard.

**4.5 The lifetime reversal.** Table 5.8 as the paper's Table 3: ERC-1056 1,450,146; ERC-1155 1,865,183; hybrid
9,831,477; MOBI 9,858,020; ERC-735 11,692,104 [#30]. Measured 17-event totals agree on the order and give ERC-1056
cheapest by 2.58× over ERC-721 and 3.00× over ERC-725 [#35]. Marginal cost is constant from the second append
(slope 0; a one-time 17,100-gas cold-slot penalty) [#26]. Which standard is economical depends on whether the workload is
a birth or a history, and a point benchmark cannot see that.

**4.6 Dominance.** On cost alone the frontier is {ERC-1056, its wrapper}; adding the read path adds ERC-1155 and
ERC-725xy; on all six criteria it is {ERC-1056, wrapper, ERC-721, ERC-1155, ERC-725xy, ERC-4337}. The hybrid is dominated
by ERC-4337 on all six and by five substrates on cost alone; ERC-725 and ERC-735 on every set [#36]. On the two-axis
fidelity-against-gas plane of the MOBI backend sweep the hybrid is the cheapest backend to reach full fidelity (Table
5.3); the paper reports both planes and says why the six-criterion one is the stronger.

## 5. Asymmetry and defects [1 page]

The comparison measures an intersection of six; the sandbox makes the union explicit: 13 options × 14 families declared,
92 demos over every public function. MOBI VID V2 exposes 54 public functions, ERC-721 52, ERC-1056 16, bringing an
identity into existence with none. Three axes organise the asymmetry: creation (implicit, minted, deployed are three
trust models as well as three cost classes); veracity (five options hold claims a contract can read; four rely on a
verifier running); cryptography as a design surface (three incompatible signing conventions on four options, so the
two claim contracts cannot accept each other's claims, D25b). The budget: of the first 26 latent defects found, 20
lived outside the measured intersection; six were rated high because they touched a thesis claim. The one real
vulnerability, an authorisation gate where authentication was needed in the MOBI attestation path, cost 77,584
execution gas to fix [#28]. Table: the union table of CB-06-1 §1, compressed to M/I/— counts per option.

## 6. Related work and limits [½ page]

Related work: the feature-table comparisons of DID methods and the gas studies of single standards (to be cited from
`SOURCES.md`; the thesis's Chapter 2 §2.4). Limits: one local chain, one compiler setting (ordering shown stable under
three optimiser settings); gas, not currency; the lifetime is a model over an assumed profile, with a measured 17-event
lifecycle beside it; the operation set is an intersection by construction; the hybrid is the authors' own and is priced,
not recommended.

## 7. Which standard, when [½ page]

Ch. 6 §6.2's five bullets as a table (CB-07-ALT-1, Q1): an event-log registry when the workload is history; a soulbound
credential when the identity must not move and issuers must re-bind it; a smart account when recovery matters more than
per-operation cost; a claim holder or the profile when a contract must read the attestation; not a transferable NFT for
the identity itself. The corollary for infrastructure: a roadside-unit identity on ERC-1056 costs 0 to create, 52,606 to
anchor a key, 35,062 to revoke [#47].

---

**Cutting notes.** The thesis text to lift, in order: §5.2.1 findings 1–5 (verbatim, trimmed), §5.2.3, §5.7 RQ-S1 and
RQ-S2, §5.6.5, §6.1 paragraph 2, §6.3 paragraphs 1–3, §6.2 bullets. Tables: 5.1, 5.8, and the M/I/— count lines of the
asymmetry union. One figure to draw: fresh-slot writes per lifecycle (data in #35). Everything else is cut.

⟦AUTHOR: target venue and page limit (the shape assumes 8 pages two-column; a 6-page venue loses §4.4 and §5's table).⟧

⟦AUTHOR: author list and the priority sentence, if any, in your words and bounded by the search in SOURCES.md §8.⟧

<!-- ===== content-blocks/CB-PAPER-2-cav-headroom.md (paper-cut, extends Ch. 5 §5.4.4, Ch. 6 §6.4 §6.6; CB-05-1, CB-05-2) ===== -->


# Paper cut 2 — Headroom: Measuring the Identity Path Inside Six Connected-Vehicle Applications on Real Traffic

*Shape: 6–8 pages. Every interval kept. Figures 1 and 2 are the committed SVGs under `docs/cav-scenarios/figures/`.
Register rows `[#n]`. Section budgets in brackets.*

## Abstract [150 words]

Identity verification is one consumer of a V2X application's latency budget, and its share is usually asserted, not
measured inside the application. We define *headroom*: the largest factor by which every verification at a receiver
could slow before the p99 arrival-to-verified time exceeds the class budget, under single-server FIFO verification on
the message arrivals of real traffic. We measure it for a PKI stack (ECDSA P-256, pseudonym certificates) and an SSI
stack (W3C credentials, secp256k1, role credentials) inside six SUMO scenarios (platoon, hard-braking warning,
signalised intersection, emergency preemption, cooperative merge, congested grid), 15 arms, 30 seeds each, with budgets
taken from 3GPP TS 22.185/22.186 and the 5GAA deployment guide. Identity uses at most 7.3 % of any budget; SSI headroom
runs from 8.5 to 46.7 and costs 1.55–1.84× PKI; 5,438,171 of 5,438,171 injected attacks are refused; a revocation
re-check every k messages bounds exposure at k − 1, at a cost we price at five intervals. Two of ten pre-registered
hypotheses fail and are reported as such.

## 1. Introduction [¾ page]

The published budgets are end-to-end: 100 ms for a basic safety message (TS 22.185), 10 ms for platoon control and
cooperative lane change at the highest automation degree (TS 22.186), 50 ms for an event warning and 100 ms for signal
messages (5GAA). Whether an identity layer fits is normally argued from a microbenchmark (one verify takes x ms) and a
rate. That argument ignores the arrival process: receivers meet bursts, first contacts cost more than warm verifies,
and a role check costs more than a signature. We measure the identity cost where it is paid, at each receiver inside
the application, on SUMO traffic, and summarise it as a single number per scenario that an integrator can use: how much
slower the on-board unit may be than the test host.

Contributions: the headroom measure and its queue model (§2); six scenarios with budgets sourced clause by clause (§3);
a pre-registered evaluation with its two failures (§4); the exposure-against-cost trade of revocation re-checks at
five intervals (§5); the physical effect of the identity check on traffic in one scenario (§6).

## 2. The measure [¾ page]

Definitions from the pre-registration §2, verbatim: identity cost of a delivery = sign + verify at that receiver;
share = p99 identity cost of a class within one run ÷ class budget; headroom H (`cav/vqueue.py`) = the largest slowdown
of every verification time at which the p99 time from arrival to verified stays within the budget and the receiver's
utilisation stays below 1, single-server FIFO, with the arrival times of the traffic; signing is not in the queue.
High-rate class = a critical class with ≥ 1,000 deliveries per stack per run; scenario headroom = the smallest H among
the scenario's high-rate classes. Event classes (join, warning, signal request, merge) have H reported without a
threshold because a per-run p99 of a few dozen samples is the worst sample. Statistics: one value per run, median over
30 seeds with a 95 % bootstrap CI of the median (10,000 resamples); arms of a scenario compared run by run (same seed).
Both stacks sign and verify every message on the same traffic, order alternating message by message.

## 3. Scenarios, budgets, stacks [1 page]

Table 1 = REQUIREMENTS.md §1 (five budgets with source clause and quote) and §2 (rates: BSM 10 Hz, PCM 30 Hz, SPaT 10 Hz,
MAP 1 Hz, radio 300 m, CACC gap 0.6 s). Table 2 = one line per scenario from CB-05-1: traffic, high-rate classes, roles,
attacks, neighbours in range (C1 13, C2 7, C3 19, C4 18, C5 17, C6 40 median). The PKI baseline changes certificate every
100 messages (a deployed system: about every five minutes), so its first-contact count is pessimistic; it has no
permission model, so for role-class messages its figures are authentication only, stated as a limit. SUMO 1.28.0 via
libsumo; Python with coincurve and cryptography; Xeon 2.10 GHz × 4; ideal radio.

## 4. Pre-registered results [1½ pages]

Table 3 = atlas §2 (share, headroom PKI and SSI with intervals, ratio, neighbours). Table 4 = the verdicts (Table 5.6 of
the thesis): H-1 PASS (16 of 16; largest share 7.3 %, C1 PCM SSI); **H-2 FAIL** (11 of 12; C6 SSI 8.5 [8.1, 8.8] under
the threshold of 10); H-3 PASS (1.55–1.84); H-4 PASS (5,438,171 of 5,438,171 over 27 attack rows, each for its
pre-registered reason); H-5 PASS (24 / 4 / 0 accepted after revocation at k = 30 / 5 / 1); **H-6 FAIL as written**
(role layer 8 of 30 runs) with amendment A2's diagnosis (22 late joiners refusing at first contact) and H-6b PASS (157
and 180 trusting receivers, 0 refusals; 22 late, 22 refusals); H-7, H-8 (§6); H-9 PASS (0.936 [0.885, 0.958]); H-10 PASS
(SSI 1.065, PKI 1.055). The two failures are results: H-2 says the design threshold of ten is not met in the densest
scenario under SSI; H-6's failure is a test that counted first-contact refusals as trust, and the re-test as worded
passes. Both are reported with their amendments and dates. Figure 1 = the atlas's headroom figure.

**The finding to lead with.** Headroom orders by load, not by cryptography: warm verify is 0.139–0.180 ms under SSI in
every scenario, while headroom spans 8.5 to 46.7. Whether an identity layer fits an application is a property of the
application's arrival process read against its budget.

## 5. Revocation: exposure against cost [1 page]

Four measurements of one quantity agree [Ch. 6 §6.4]. In messages: a re-check every k accepts at most k − 1 after a
revocation (H-5; I3 of the testbed [#46]; K-1 of the sweep at k = 1, 3, 10, 30 [#69]). In seconds: 25 messages is 0.80 s on
a 30 Hz layer and 2.43 s on a 10 Hz one. In headroom: Table 5 = CB-05-2's two tables (SSI keeps 0.604 / 0.792 / 0.876 /
0.904 of platoon-control headroom at k = 1 / 3 / 10 / 30, and 0.381 / 0.650 / 0.789 / 0.858 in the grid). In traffic:
with no re-check a revoked platoon member is trusted to the end of the run by every receiver that already trusted it
(450 messages, 15 s). No swept interval keeps 0.90 of the platoon's headroom and bounds exposure to one second on both
layers (K-3 FAIL); the operator trades one against the other and the paper gives the table rather than a choice. A
status check that adds 10 ms to every first contact leaves the platoon no headroom at all (atlas §3: 10.2 → 0.7).

## 6. The physical effect of the check [½ page]

Figure 2 = `c4_preemption_arms.svg`. Verified preemption: emergency-vehicle travel 60.1 s [60.1, 60.2]; without
preemption ≥ 95.0 s (30 of 30 unfinished); without the identity check the same 60.1 s but 55 green grants per run to
an intruder at 3 signals and +1.70 s [1.66, 1.83] of mean waiting on the cross streets (H-7, H-8 PASS). The identity
check is what stops the intruder, and its absence is measurable in traffic, not only in security terms.

## 7. Limits [½ page]

Ideal radio (figures are the identity cost alone and lower bounds on the total); headroom is a ratio against this host
and implementation and should not be compared across hosts (the same arm in two sessions gave SSI 7.3 and 10.2; the
same re-check 0.936 and 0.789); the PKI baseline has no permission model and a 100-message certificate interval;
budgets are whole end-to-end budgets; mobility is SUMO's; C2 gates no action; encoding is JSON with no on-air size
claimed; the suite's own thresholds (a tenth, a factor of ten, 0.90, 1.0 s) are design choices, not a standard's.

---

**Cutting notes.** Lift the atlas's §1 bullets for the abstract's numbers, §2 and its detail table for Table 3, §4 for the
exposure table, §5 for Figure 2's caption, §7 for the attack table, §9 for limits; the pre-registration §2 and §3 for the
measure and thresholds; RECHECK_SWEEP §3–§4 for Table 5. Nothing in the paper is outside those files.

⟦AUTHOR: venue (ITS, VNC, VTC) and whether the PKI baseline needs a permission model before submission; if it does,
the role-class comparisons in §4 become SSI-only and the paper says so.⟧

<!-- ===== content-blocks/CB-TALK-1-ten-minutes.md (alternate, extends Ch. 7 §7.1–7.3 (the thesis as a ten-minute talk track)) ===== -->


# Ten minutes: a talk track for the defence or a seminar

*Twelve slides, about fifty seconds each. Every number carries its row. Speaker text in prose; what the slide shows in
italics. Cut slides 6 and 9 for a seven-minute version.*

**1. The question (0:00).** *One line: "Which blockchain identity standard should carry a vehicle's identity, and at
what cost?"* Nine Ethereum standards could carry it. They are compared in the literature by feature tables. I compared
them by building all nine to one operation set and measuring, then putting the result into a vehicle's receive path on
real traffic. Everything I will show is a number in a committed file with a register row; the rows are on the slides.

**2. What was built (0:50).** *Table 4.1: nine contracts plus the MOBI profile and a hybrid; one W3C layer; a testbed
with twelve lifecycle use cases; a SUMO suite; a ZK tier.* Seventeen Solidity files under one compiler setting, a
resolver and issuer scored by an executable checker, 564 Hardhat and 380 Python tests, 92 demos over every public
function, and 69 register rows, each with a status.

**3. Creation spans 33.7×, update does not (1:40).** *Table 5.1, the create and update columns.* Creating an identity
costs 52,216 gas on an implicit identity and 1,757,893 on a per-vehicle deployment [#25]: three classes, fixed by the
design. Updating spans only 3.4–3.9×. The hypothesis that update would separate the standards as creation does is not
supported, and I say so.

**4. The lifetime reversal (2:30).** *Table 5.8 and the measured 17-event totals.* Over a lifetime the order turns
over: the event-log standard is cheapest by 2.6× to 8× [#30, #35], and the standards that store claims pay the claim
price on every event. Whether a standard is economical depends on whether your workload is a birth or a history, and a
point benchmark cannot see that.

**5. No standard dominates, and neither does mine (3:20).** *The six-criterion frontier [#36].* On cost alone the
frontier is the event-log registry and its wrapper. On six criteria it is six standards. The hybrid I proposed is
dominated by ERC-4337 on all six. On the two-axis plane of fidelity against gas it is the cheapest to reach full
fidelity; the six-criterion result is the stronger one and I report it as the finding.

**6. The unused surface has a price (4:10).** *The union table: 13 options × 14 families; 92 demos.* The comparison
measures six operations; the standards declare fourteen capability families. Of the first 26 latent defects the demos
found, 20 lived in features outside what was measured. One was real: an authorisation gate where authentication was
needed in the attestation path; its fix cost 77,584 gas [#28]. Implemented surface is not free even when never called.

**7. Security: 43 of 43, and what cannot be expressed (5:00).** *The 60-cell matrix.* Every applicable attack is
defended on every standard that can express the operation [#28]. The differences are the N/A cells: only ERC-4337
recovers a key on chain; the transferable tokens move the identity with the token; implicit creation makes Sybil
enrolment free; four standards hold the VIN in plaintext.

**8. Does it keep up with traffic? (5:50).** *Table 5.5: six scenarios, headroom 8.5 to 46.7.* Verifying a cached
credential costs 0.142 ms per message, 1.6× PKI [#27]. Inside six SUMO applications identity takes at most 7.3 % of any
budget [#63]. The headroom, how much slower the on-board unit may be, runs from 8.5 in a congested grid to 46.7 on a
highway, and that spread is the application's load, not the cryptography: warm verify is 0.14–0.18 ms everywhere.

**9. The cost of knowing (6:40).** *CB-05-2's table: exposure against headroom at five intervals.* All of that rests on a
cache, and a cache is a revocation exposure. Re-check every k messages and a revoked identity is accepted at most k − 1
more times, measured three ways [#46, #66, #69]. The price: every message keeps 0.60 of platoon headroom, every tenth
0.88, every thirtieth 0.90; and 25 messages is 0.8 s on one layer and 2.4 s on another. No interval is free, and I give
the table rather than a choice.

**10. The check has a physical effect (7:30).** *Figure 2: emergency preemption under three policies.* With the
identity check an emergency vehicle crosses the corridor in 60.1 s and no intruder is granted a green. Without
preemption it does not finish. Without the check it still crosses in 60.1 s, but an intruder takes 55 greens a run and
cross-street waiting rises by 1.7 s [#67]. The check is what stops the intruder, and its absence is measurable in
traffic.

**11. The VIN and the zero-knowledge tier (8:20).** *Table 5.9.* An unsalted VIN hash is reversed in 3.6 s [#62]. A
Groth16 proof of set membership costs 301,660 gas at admission [#58] and 18 ms to verify off chain, so it belongs at
registration, not per message. The custodian that bounds what verifiers learn by asking holds leakage to 3 bits and
serves too few honest requests; that pre-registered expectation fails and the trade is open.

**12. What I claim (9:10).** *The hypotheses as they fell (Table 7.3).* Two hypotheses are not supported and one
partly; the frozen chapter's "all five supported" is withdrawn. What stands: a cost structure in three classes with a
lifetime reversal, a security matrix with its N/A cells as the decision, a headroom measure that puts the identity cost
inside the application, and a priced exposure for the cache every fast design needs. Thank you.

⟦AUTHOR: slide 12's closing sentence in your words, and whether slide 5 should lead with the two-axis plane (the
hybrid's strength) or the six-criterion result (its weakness); the draft leads with the weakness.⟧

⟦AUTHOR: the one-sentence origin story for slide 1 or 2, from the 2020 CVIN work, if you want it in the talk.⟧
