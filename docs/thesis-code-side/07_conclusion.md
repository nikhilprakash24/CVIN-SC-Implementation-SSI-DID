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
