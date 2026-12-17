---
id: CB-05-1-cav-per-scenario
kind: continued
extends: Ch. 5 §5.4.4
sources: [docs/cav-scenarios/CAV_SCENARIO_ATLAS.md, docs/cav-scenarios/REQUIREMENTS.md, docs/cav-scenarios/PREREGISTRATION.md, cv2x-testbed/cav/scenarios/*.py, cv2x-testbed/cav/registry.py, register #63–#68]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

# The six CAV scenarios, one page each (continued from Ch. 5 §5.4.4)

Every number below is the atlas's (`docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`, generated from the runs of record):
the median over 30 seeded runs with the 95 % bootstrap interval of the median in brackets, on one host (Xeon 2.10 GHz
× 4, Python 3.13.18, SUMO 1.28.0 through `libsumo`). Latencies are the identity cost alone over an ideal radio, so
they are lower bounds on the total. *Headroom* is the largest slowdown of every verification at which the p99
arrival-to-verified time stays inside the class budget with the receiver's utilisation below 1 (`cav/vqueue.py`);
*share* is the p99 identity cost of a class divided by its budget. Budgets and rates come from `REQUIREMENTS.md` §1–2
and are whole end-to-end budgets, of which identity is one consumer. The atlas's own tables are not repeated where a
pointer serves; what each page adds is the scenario read on its own.

## C1 — Truck platoon under CACC, with a join

**Traffic.** Six trucks hold a 0.6 s time gap under SUMO's CACC model (Milanés et al. 2014 gives 0.6 s as the shortest
CACC gap). A seventh truck approaches the tail and asks to join. Neighbours in range: 13 (max 17).

**Messages and budgets.** BSM at 10 Hz, budget 100 ms (R-BSM, 3GPP TS 22.185). Platoon control message (PCM) at
30 Hz, budget 10 ms (R-PLATOON, TS 22.186 Table 5.2-1, highest degree of automation). Join request and
acknowledgement, budget 10 ms, event class without a threshold.

**Roles.** PCMs and the join exchange are role-class: a member holds a platoon credential listing the message types it
may sign. The leader answers only a verified, permitted request; the joiner switches to CACC only on a verified answer.
That is a gated action. The PKI baseline has no permission model, so for PCMs its figures are authentication only.

**Attacks.** A passenger car holding a platoon credential from an authority nobody trusts sends PCMs and a join
request. `ghost_member_pcm` 5,490 of 5,490 refused (all attack counts: #64), `ghost_join_request` 1,830 of 1,830, reason `credential_invalid`,
in each of the three arms. 0 unauthorised joins.

**Main arm.** Per-class (deliveries per run; warm verify PKI / SSI; p99 sign+verify PKI / SSI; headroom PKI / SSI):

| Class | Deliveries | Warm verify ms | p99 ms | Headroom |
|---|---|---|---|---|
| BSM (100 ms) | 46,632 | 0.098 / 0.150 | 0.321 / 0.670 | 26.7 / 15.1 |
| PCM (10 ms) | 52,800 | 0.099 / 0.180 | 0.318 / 0.729 | 19.0 / 10.2 |
| PJOIN, PJOIN_ACK (10 ms) | 1 each | 0.107 / –, 0.103 / – | 0.187 / 0.672, 0.189 / 0.626 | – |

Scenario headroom is the PCM's: PKI **19.0** [17.8, 19.9], SSI **10.2** [9.8, 10.9], ratio 1.84 [1.81, 1.88]. The PCM
share is the suite's largest, 3.2 % / 7.3 % (PKI / SSI) of 10 ms. The time gap held is 0.69 [0.69, 0.70] s; the join
is granted on a verified request in 29 of 30 runs (one run had no request).

**Comparison arms.** `refresh_k30` and `refresh_k1` re-check the signer's credential every 30th or every message. At
the revocation of member p3 (H-5): with k = 30 the worst receiver accepted 15 (max 24) further role messages, 0.80 s;
with k = 1, none. With no re-check (`main`) the role layer kept accepting for the rest of the run: 450 messages,
15.00 s, 5 receivers still accepting at the end (H-6, read with amendment A2 and H-6b: no *trusting* receiver refused
and all 22 *late* receivers refused the first message). A re-check on every message costs headroom: PCM headroom falls
to 50.9 % of its value under SSI (a registry look-up per message) and 41.2 % under PKI (full certificate validation).

**Reported without a hypothesis.** The extra-cost table: a status check of +10 ms on first contact or re-check takes
the PCM's SSI headroom from 10.2 to 0.7; +100 ms cannot be met at any hardware speed.

**Limits specific to C1.** The 10 ms budget is the tightest in the suite and belongs to the highest automation degree;
TS 22.186 allows 20–25 ms at lower degrees (`REQUIREMENTS.md` §3). The main arm was run twice (amendment A1); the
first session's SSI headroom was 7.3 [7.1, 7.4] against 10.2 of record, which is the size of the host effect.

## C2 — Hard-braking warning on a highway

**Traffic.** Highway flow; one vehicle brakes hard and repeats an event warning at 10 Hz while decelerating (ETSI TS
101 539-2 OR12 for the 10 Hz). Followers brake by SUMO's own car-following model whether or not a warning arrives, so
the scenario gates no action. Neighbours in range: 7 (max 12).

**Messages and budgets.** BSM at 10 Hz, 100 ms. EEBL warning, budget 50 ms (R-EVENT, 5GAA Day One Deployment Guide
Table 5, event BSM with the critical flag), event class without a threshold (528 deliveries per run).

**Roles.** None: both messages are vehicle-class and both stacks verify them.

**Attacks.** `replay_after_2s`, `replay_in_window`, `tampered_warning`: 150 of 150 refused each, under PKI and under SSI
(these layers give no reason string).

**Main arm.**

| Class | Deliveries | Warm verify ms | p99 ms | Headroom |
|---|---|---|---|---|
| BSM (100 ms) | 31,228 | 0.094 / 0.139 | 0.415 / 0.856 | 76.4 / 46.7 |
| EEBL (50 ms) | 528 | 0.093 / 0.138 | 0.358 / 0.743 | 67.0 / 40.7 |

Scenario headroom PKI **76.4** [70.4, 78.9], SSI **46.7** [43.0, 48.4], the suite's largest: the light traffic leaves the
verifier nearly idle. Ratio 1.63 [1.60, 1.65].

**Reported without a hypothesis.** Where the warning lands: 10 [10, 10] receivers hold a verified warning per run, 6 of
them behind the braking vehicle, 4 of those with a positive stopping margin at a 1.0 s reaction time and 4.5 m/s²
(both the suite's own working figures). The warning's identity cost at p99 is 0.74 ms under SSI; at 33 m/s that is
2.5 cm of travel.

**Limits specific to C2.** No action is gated, so nothing about collision outcomes follows. ETSI's 300 ms warning
latency and 80 ms receiver share (`REQUIREMENTS.md` §3) are not used as budgets; against the 80 ms share the BSM
headroom would be about 0.8 of the quoted value, and the atlas does not quote it for that reason.

## C3 — Signalised intersection with SPaT and MAP

**Traffic.** One signalised junction; every third departure is a receiver. A roadside unit at the junction broadcasts
the signal phase and timing (SPaT, 10 Hz, CTI 4501) and the map (MAP, 1 Hz); the SPaT content is the real state of
SUMO's signal. Neighbours in range: 19 (max 39).

**Messages and budgets.** BSM 100 ms; SPaT and MAP 100 ms (R-SIGNAL, 5GAA Table 5). SPaT is high-rate (4,254
deliveries); MAP is an event class (426).

**Roles.** SPaT and MAP are role-class: an RSU credential names the intersection it may speak for and the message types
it may send.

**Attacks.** Four, each refused by the role layer for its own pre-registered reason, 3,690 of 3,690 each: `rogue_rsu`
(authority nobody trusts) `credential_invalid`; `tampered_spat` (state changed after signing) `wrong_key`; `other_rsu`
(a genuine RSU of another intersection) `binding`; `map_only_rsu` (permitted MAP only, sending SPaT) `not_permitted`.

**Main arm.**

| Class | Deliveries | Warm verify ms | First contact ms | p99 ms | Headroom |
|---|---|---|---|---|---|
| BSM (100 ms) | 99,978 | 0.096 / 0.142 | 0.246 / 0.430 | 0.425 / 0.862 | 19.9 / 12.7 |
| SPAT (100 ms) | 4,254 | 0.097 / 0.171 | 0.248 / 0.450 | 0.417 / 0.886 | 20.4 / 13.1 |
| MAP (100 ms) | 426 | 0.099 / 0.175 | 0.239 / 0.457 | 0.409 / 0.901 | – |

Scenario headroom PKI **19.9** [19.3, 20.6], SSI **12.7** [12.2, 13.1], ratio 1.59 [1.55, 1.63]. The SPaT share is 0.4 % /
0.9 %, the same as the BSM's: the infrastructure message costs what a vehicle message costs, which is what the
testbed's I1 experiment found at a ratio of 1.197 (#44) and this suite finds again inside an application.

**Reported without a hypothesis.** First contact with the signal: a receiver first holds a verified SPaT 289.1
[289.1, 289.1] m before the stop line (the closest over all runs 288.2 m), close to the 300 m radio range; first-contact verification takes 0.43 ms (SSI) and 0.28 ms (PKI).

**Limits specific to C3.** CTI 4501's own bound is on SPaT broadcast latency against the signal (≤ 300 ms), not on
verification; the 100 ms is 5GAA's packet delay budget used as the envelope.

## C4 — Emergency-vehicle signal preemption

**Traffic.** An arterial with three signals. The emergency vehicle obeys the signals, so any time it gains is
preemption's. Within range of the next signal it sends a signal request (SRM) once a second (the suite's own figure;
no sourced rate was found). An ordinary car, the intruder, sends the same requests with an emergency credential from
an authority nobody trusts. Neighbours in range: 18 (max 45).

**Messages and budgets.** BSM 100 ms (172,804 deliveries, the suite's second-largest load). SRM and SSM 100 ms
(R-SIGNAL), event classes of 37 deliveries each.

**Roles.** The controller grants green on the requester's approach only for an SRM that verifies under the role layer
with a credential permitting SRM, and answers with a signal status message (SSM). The green is held 6 s (own figure).

**Attacks.** `unauthorised_preemption`, refused `credential_invalid` in all five arms: 2,625 (main), 2,719
(no_preemption), 1,718 (accept_all, where the role layer still records the refusal and the controller acts regardless), 2,445
(revocation_k5), 2,024 (revocation_kinf), each sent = refused.

**Main arm.** BSM warm verify 0.093 / 0.144 ms, p99 0.298 / 0.609, headroom PKI **24.9** [24.8, 25.9], SSI **16.0**
[15.8, 16.5], ratio 1.55 [1.55, 1.56], the suite's smallest ratio. SRM headroom 37.2 / 24.1; SSM 25.6 / 16.2.

**Comparison arms: the physical effect of the check (H-7, H-8).**

| Arm | EV travel time, s | EV waiting, s | Grants to the intruder per run | Cross-street mean waiting, s |
|---|---|---|---|---|
| main (verified preemption) | 60.1 [60.1, 60.2] | 0.0 | 0 | 6.99 [6.85, 7.32] |
| no_preemption | ≥ 95.0 (30 of 30 unfinished; counted as 95) | 30.7 [30.7, 30.8] | 0 | 7.07 [6.99, 7.31] |
| accept_all (no identity check) | 60.1 [60.1, 60.2] | 0.0 | 55 | 8.74 [8.54, 9.04] |

Paired by seed, preemption saves at least 34.9 [34.8, 34.9] s; removing the check lets the intruder take 55 greens at
3 signals per run and adds 1.70 [1.66, 1.83] s of mean waiting on the cross streets. The identity check is what stops
the intruder, and its absence has a measurable traffic cost. These three arms report counts and outcomes only; their
latency figures are not results (they ran three at a time).

**Revocation.** With the EV's role revoked before the second signal: `revocation_k5` worst controller accepted 1 (max 4)
further requests, 3.60 s (H-5 PASS); `revocation_kinf` 8 (max 12), 11.10 s, one controller still accepting at the end.

**Limits specific to C4.** The no-preemption travel time is censored at the run's end, so the saving is a lower bound.
The intruder's grant count depends on the 6 s hold and the 1 Hz request rate, both own figures.

## C5 — Cooperative on-ramp merge

**Traffic.** A vehicle on the ramp, a fixed distance short of the merge point, asks the mainline vehicle that will
arrive just behind it to open a gap; that vehicle eases off only for a request that verifies and answers; the merger
records the agreement only for a verified answer. Neighbours in range: 17 (max 26). 12 [11, 12] requests per run,
12 [11, 12] agreed.

**Messages and budgets.** BSM 100 ms (179,426 deliveries, the suite's largest). Manoeuvre request and answer
(MCM_REQ, MCM_ACK), budget 10 ms (R-MANOEUVRE, TS 22.186 Table 5.3-1, cooperative lane change, higher automation),
event classes of 12 deliveries each.

**Roles.** None: both manoeuvre messages are vehicle-class, so both stacks verify them. The check that the answering
identity is the vehicle addressed is an application check outside the identity layers and is stated as not covered.

**Attacks.** `replayed_answer` (a genuine answer replayed 2 s later to the next merger) 120 of 120 refused;
`tampered_answer` 30 of 30; under PKI and SSI alike.

**Main arm.**

| Class | Deliveries | Warm verify ms | p99 ms | Headroom |
|---|---|---|---|---|
| BSM (100 ms) | 179,426 | 0.097 / 0.144 | 0.447 / 0.950 | 33.1 / 20.4 |
| MCM_REQ (10 ms) | 12 | 0.105 / 0.154 | 0.530 / 1.015 | 25.0 / 14.7 |
| MCM_ACK (10 ms) | 12 | 0.104 / 0.159 | 0.316 / 0.674 | 25.6 / 15.7 |

Scenario headroom PKI **33.1** [32.1, 35.1], SSI **20.4** [19.3, 21.8], ratio 1.64 [1.62, 1.67]. The manoeuvre p99
under SSI, 1.015 ms, is a tenth of the 10 ms budget on a dozen samples per run, which is why the class carries no
threshold.

**Comparison arm.** `no_cooperation` (no manoeuvre messages; the merge is SUMO's own): request point to merged
5.90 [5.85, 6.00] s with cooperation against 5.90 [5.85, 6.05] s without; the merger's lowest speed differs by 0.00
[0.00, 0.03] m/s, paired. Cooperation as implemented changes the merge's kinematics by nothing measurable; the
scenario's value is the identity cost of the exchange and the two refused attacks, not a traffic gain.

**Limits specific to C5.** SUMO's lane-change model performs the merge in both arms; the no-cooperation comparison shows the eased gap changed its kinematics by nothing measurable, so no traffic gain is claimed.

## C6 — Congested urban grid, the load case

**Traffic.** A 5 × 5 grid of signals 150 m apart, filled for 30 s before any message is sent. Radio range covers most
of the grid; ten vehicles are the receivers. Neighbours in range: 40 (max 74), the suite's peak.

**Messages and budgets.** BSM only, 100 ms, 123,144 deliveries per run across the ten receivers.

**Roles and attacks.** None in the main arm. Arm `flood`: an attacker re-sends to every receiver packages the receiver
has already accepted; `replay_flood` 2,694,360 of 2,694,360 refused under each stack by the replay check, the
refusals still occupying the verifier.

**Main arm.** BSM warm verify 0.102 / 0.156 ms, p99 0.343 / 0.737, headroom PKI **13.2** [12.8, 13.8], SSI **8.5**
[8.1, 8.8], ratio 1.56 [1.55, 1.58]. SSI's 8.5 is the one cell under H-2's threshold of 10 and the reason H-2 reads
FAIL (11 of 12): an on-board unit 8.5 times slower than this host still meets the budget here, not 10 times.

**Comparison arms.** `refresh_k10` (a registry re-check every tenth message, about once a second at 10 Hz): SSI
headroom ratio to main 0.936 [0.885, 0.958] (H-9 PASS, ≥ 0.80). `flood`: headroom ratio to main SSI 1.065, PKI 1.055
(H-10 PASS); the flood did not starve the verifier because the freshness and replay-cache check runs before signature verification (`cv2x-testbed/identity/freshness.py`), so a replayed package costs a digest look-up, not a signature check.

**Reported without a hypothesis.** Extra-cost table: +10 ms on first contact takes SSI headroom from 8.5 to 7.4; +100 ms
cannot be met. The main arm was run twice (amendment A1): first session SSI 7.5 [7.1, 7.6], of record 8.5 [8.1, 8.8].

**Limits specific to C6.** The grid's receiver hears most of the grid under an ideal radio; a real channel would lose
packets and lower the verifier's load, so this is the pessimistic case for identity and the optimistic one for the
radio.

## Reading across the six

The ordering of SSI headroom, C2 46.7 > C5 20.4 > C4 16.0 > C3 12.7 > C1 10.2 > C6 8.5, follows load (deliveries per
receiver per second and the budget), not cryptography: the warm verify time is within 0.139–0.180 ms under SSI in
every scenario. The PKI ÷ SSI ratio sits in 1.55–1.84 everywhere (H-3 PASS). What varies by two orders of magnitude
is the application's envelope. That is the finding Chapter 6 §6.4 carries forward: whether SSI fits is a property of
the application, read off this table, not of the stack alone.

⟦AUTHOR: which scenarios the supervisors want foregrounded; whether C2's stopping-margin assumption (1.0 s, 4.5 m/s²)
is the one to keep; whether the C4 traffic-cost result (1.70 s cross-street waiting without the check) is strong enough
to lead §6.4 as the suite's headline.⟧
