---
id: CB-TALK-1-ten-minutes
kind: alternate
extends: Ch. 7 §7.1–7.3 (the thesis as a ten-minute talk track)
sources: [this draft Ch. 5–7; register rows as cited]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 2
---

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
