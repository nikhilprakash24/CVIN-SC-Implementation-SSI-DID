---
id: CB-05-ALT-1-verdict-ledger
kind: alternate
extends: Ch. 5 (whole chapter, alternate order), Ch. 3 §3.9
sources: [CB-APP-F-preregistrations.md §F.0, docs/MEASUREMENT_CONDITIONS.md rows #33 #38 #44–#48 #58 #60 #61 #63–#69, cv2x-testbed/cav/results/verdicts.json, 5_zkp-agent-identity/results/zkvin_bench.json]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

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
