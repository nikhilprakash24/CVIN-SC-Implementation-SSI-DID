---
id: CB-06-ALT-2-from-the-road-inward
kind: alternate
extends: Ch. 6 (whole chapter, alternate order), Ch. 5 §5.4.4, §5.4.2
sources: [06_discussion.md §6.1–6.6, 05_results.md §5.4.4 Tables 5.5–5.6, docs/MEASUREMENT_CONDITIONS.md rows #25 #26 #27 #30 #32 #35 #36 #46 #47 #48 #55 #58 #63–#69, docs/cav-scenarios/CAV_SCENARIO_ATLAS.md]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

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
