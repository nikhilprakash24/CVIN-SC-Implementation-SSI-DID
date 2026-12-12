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
