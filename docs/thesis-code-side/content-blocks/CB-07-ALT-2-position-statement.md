---
id: CB-07-ALT-2-position-statement
kind: alternate
extends: Ch. 7 §7.2, §7.3, §7.7 (one-page replacement or preface)
sources: [07_conclusion.md, 06_discussion.md §6.1–6.2, docs/MEASUREMENT_CONDITIONS.md rows #4 #24 #25 #26 #27 #28 #32 #36 #58 #61 #63 #64]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 2
---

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
