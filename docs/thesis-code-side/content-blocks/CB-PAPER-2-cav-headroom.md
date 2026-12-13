---
id: CB-PAPER-2-cav-headroom
kind: paper-cut
extends: Ch. 5 §5.4.4, Ch. 6 §6.4 §6.6; CB-05-1, CB-05-2
sources: [docs/cav-scenarios/CAV_SCENARIO_ATLAS.md, PREREGISTRATION.md, REQUIREMENTS.md, RECHECK_SWEEP.md; register #63–#69]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

# Paper cut 2 — Headroom: Measuring the Identity Path Inside Six Connected-Vehicle Applications on Real Traffic

*Shape: 6–8 pages. Every interval kept. Figures 1 and 2 are the committed SVGs under `docs/cav-scenarios/figures/`.
Register rows `[#n]`. Section budgets in brackets.*

## Abstract [150 words]

Identity verification is one consumer of a V2X application's latency budget, and its share is usually asserted, not
measured inside the application. We define *headroom*: the largest factor by which every verification at a receiver
could slow before the p99 arrival-to-verified time exceeds the class budget, under single-server FIFO verification on
the message arrivals of real traffic. We measure it for a PKI stack (ECDSA P-256, pseudonym certificates) and an SSI
stack (W3C credentials, secp256k1, role credentials) inside six SUMO scenarios (platoon, hard-braking warning,
signalised intersection, emergency preemption, cooperative merge, congested grid), 15 arms, 30 seeds each, with budgets
taken from 3GPP TS 22.185/22.186 and the 5GAA deployment guide. Identity uses at most 7.3 % of any budget; SSI headroom
runs from 8.5 to 46.7 and costs 1.55–1.84× PKI; 5,438,171 of 5,438,171 injected attacks are refused; a revocation
re-check every k messages bounds exposure at k − 1, at a cost we price at five intervals. Two of ten pre-registered
hypotheses fail and are reported as such.

## 1. Introduction [¾ page]

The published budgets are end-to-end: 100 ms for a basic safety message (TS 22.185), 10 ms for platoon control and
cooperative lane change at the highest automation degree (TS 22.186), 50 ms for an event warning and 100 ms for signal
messages (5GAA). Whether an identity layer fits is normally argued from a microbenchmark (one verify takes x ms) and a
rate. That argument ignores the arrival process: receivers meet bursts, first contacts cost more than warm verifies,
and a role check costs more than a signature. We measure the identity cost where it is paid, at each receiver inside
the application, on SUMO traffic, and summarise it as a single number per scenario that an integrator can use: how much
slower the on-board unit may be than the test host.

Contributions: the headroom measure and its queue model (§2); six scenarios with budgets sourced clause by clause (§3);
a pre-registered evaluation with its two failures (§4); the exposure-against-cost trade of revocation re-checks at
five intervals (§5); the physical effect of the identity check on traffic in one scenario (§6).

## 2. The measure [¾ page]

Definitions from the pre-registration §2, verbatim: identity cost of a delivery = sign + verify at that receiver;
share = p99 identity cost of a class within one run ÷ class budget; headroom H (`cav/vqueue.py`) = the largest slowdown
of every verification time at which the p99 time from arrival to verified stays within the budget and the receiver's
utilisation stays below 1, single-server FIFO, with the arrival times of the traffic; signing is not in the queue.
High-rate class = a critical class with ≥ 1,000 deliveries per stack per run; scenario headroom = the smallest H among
the scenario's high-rate classes. Event classes (join, warning, signal request, merge) have H reported without a
threshold because a per-run p99 of a few dozen samples is the worst sample. Statistics: one value per run, median over
30 seeds with a 95 % bootstrap CI of the median (10,000 resamples); arms of a scenario compared run by run (same seed).
Both stacks sign and verify every message on the same traffic, order alternating message by message.

## 3. Scenarios, budgets, stacks [1 page]

Table 1 = REQUIREMENTS.md §1 (five budgets with source clause and quote) and §2 (rates: BSM 10 Hz, PCM 30 Hz, SPaT 10 Hz,
MAP 1 Hz, radio 300 m, CACC gap 0.6 s). Table 2 = one line per scenario from CB-05-1: traffic, high-rate classes, roles,
attacks, neighbours in range (C1 13, C2 7, C3 19, C4 18, C5 17, C6 40 median). The PKI baseline changes certificate every
100 messages (a deployed system: about every five minutes), so its first-contact count is pessimistic; it has no
permission model, so for role-class messages its figures are authentication only, stated as a limit. SUMO 1.28.0 via
libsumo; Python with coincurve and cryptography; Xeon 2.10 GHz × 4; ideal radio.

## 4. Pre-registered results [1½ pages]

Table 3 = atlas §2 (share, headroom PKI and SSI with intervals, ratio, neighbours). Table 4 = the verdicts (Table 5.6 of
the thesis): H-1 PASS (16 of 16; largest share 7.3 %, C1 PCM SSI); **H-2 FAIL** (11 of 12; C6 SSI 8.5 [8.1, 8.8] under
the threshold of 10); H-3 PASS (1.55–1.84); H-4 PASS (5,438,171 of 5,438,171 over 27 attack rows, each for its
pre-registered reason); H-5 PASS (24 / 4 / 0 accepted after revocation at k = 30 / 5 / 1); **H-6 FAIL as written**
(role layer 8 of 30 runs) with amendment A2's diagnosis (22 late joiners refusing at first contact) and H-6b PASS (157
and 180 trusting receivers, 0 refusals; 22 late, 22 refusals); H-7, H-8 (§6); H-9 PASS (0.936 [0.885, 0.958]); H-10 PASS
(SSI 1.065, PKI 1.055). The two failures are results: H-2 says the design threshold of ten is not met in the densest
scenario under SSI; H-6's failure is a test that counted first-contact refusals as trust, and the re-test as worded
passes. Both are reported with their amendments and dates. Figure 1 = the atlas's headroom figure.

**The finding to lead with.** Headroom orders by load, not by cryptography: warm verify is 0.139–0.180 ms under SSI in
every scenario, while headroom spans 8.5 to 46.7. Whether an identity layer fits an application is a property of the
application's arrival process read against its budget.

## 5. Revocation: exposure against cost [1 page]

Four measurements of one quantity agree [Ch. 6 §6.4]. In messages: a re-check every k accepts at most k − 1 after a
revocation (H-5; I3 of the testbed [#46]; K-1 of the sweep at k = 1, 3, 10, 30 [#69]). In seconds: 25 messages is 0.80 s on
a 30 Hz layer and 2.43 s on a 10 Hz one. In headroom: Table 5 = CB-05-2's two tables (SSI keeps 0.604 / 0.792 / 0.876 /
0.904 of platoon-control headroom at k = 1 / 3 / 10 / 30, and 0.381 / 0.650 / 0.789 / 0.858 in the grid). In traffic:
with no re-check a revoked platoon member is trusted to the end of the run by every receiver that already trusted it
(450 messages, 15 s). No swept interval keeps 0.90 of the platoon's headroom and bounds exposure to one second on both
layers (K-3 FAIL); the operator trades one against the other and the paper gives the table rather than a choice. A
status check that adds 10 ms to every first contact leaves the platoon no headroom at all (atlas §3: 10.2 → 0.7).

## 6. The physical effect of the check [½ page]

Figure 2 = `c4_preemption_arms.svg`. Verified preemption: emergency-vehicle travel 60.1 s [60.1, 60.2]; without
preemption ≥ 95.0 s (30 of 30 unfinished); without the identity check the same 60.1 s but 55 green grants per run to
an intruder at 3 signals and +1.70 s [1.66, 1.83] of mean waiting on the cross streets (H-7, H-8 PASS). The identity
check is what stops the intruder, and its absence is measurable in traffic, not only in security terms.

## 7. Limits [½ page]

Ideal radio (figures are the identity cost alone and lower bounds on the total); headroom is a ratio against this host
and implementation and should not be compared across hosts (the same arm in two sessions gave SSI 7.3 and 10.2; the
same re-check 0.936 and 0.789); the PKI baseline has no permission model and a 100-message certificate interval;
budgets are whole end-to-end budgets; mobility is SUMO's; C2 gates no action; encoding is JSON with no on-air size
claimed; the suite's own thresholds (a tenth, a factor of ten, 0.90, 1.0 s) are design choices, not a standard's.

---

**Cutting notes.** Lift the atlas's §1 bullets for the abstract's numbers, §2 and its detail table for Table 3, §4 for the
exposure table, §5 for Figure 2's caption, §7 for the attack table, §9 for limits; the pre-registration §2 and §3 for the
measure and thresholds; RECHECK_SWEEP §3–§4 for Table 5. Nothing in the paper is outside those files.

⟦AUTHOR: venue (ITS, VNC, VTC) and whether the PKI baseline needs a permission model before submission; if it does,
the role-class comparisons in §4 become SSI-only and the paper says so.⟧
