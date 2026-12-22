---
id: CB-01-ALT-1-the-thesis-as-one-table
kind: alternate
extends: Ch. 1 §1.3, §1.6; Ch. 7 §7.2, §7.3
sources: [01_introduction.md §1.3 (RQ1–RQ5, H1–H6), 03_methodology.md §3.1–3.10, 07_conclusion.md §7.2–7.3, docs/MEASUREMENT_CONDITIONS.md rows #4 #24 #25 #26 #27 #28 #32 #33 #36 #56–#62 #63 #64]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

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
