---
id: CB-APP-H-glossary
kind: appendix
extends: front matter or back matter
sources: [00_front_matter.md, 02_background.md, 03_methodology.md, 04_implementation.md, docs/MEASUREMENT_CONDITIONS.md (status legend), docs/STYLE_AND_RIGOUR_GUIDE.md, docs/testing/latency_charter.py, docs/testing/gas_charter.py]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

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
