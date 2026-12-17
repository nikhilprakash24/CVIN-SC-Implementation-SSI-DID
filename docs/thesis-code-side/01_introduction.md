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
