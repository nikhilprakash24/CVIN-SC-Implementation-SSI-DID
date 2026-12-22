---
id: CB-DEF-1-examiner-questions
kind: alternate
extends: Ch. 7 §7.5, Ch. 3 §3.11, Ch. 5 (the failures), defence preparation
sources: [07_conclusion.md §7.3–7.6, 03_methodology.md §3.11, 05_results.md §5.4.4 §5.9, 06_discussion.md §6.1 §6.4 §6.6, CB-03-ALT-2-threats-as-a-matrix.md, CB-05-ALT-1-verdict-ledger.md, docs/DEFECT_LOG.md D15 D53 D57 D60 D61 D64 D65, docs/MEASUREMENT_CONDITIONS.md]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 2
---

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
