# CAV Scenario Atlas — the Identity Path Inside Six Connected-Vehicle Applications

**Generated** by `docs/cav-scenarios/make_atlas.py` from the runs of record in `cv2x-testbed/cav/results/`; do not edit. **Author:** Nikhil Prakash (MASc, UBC ECE). **Plan:** `docs/PLAN_CAV_SCENARIOS.md`. **Thresholds, fixed before the runs:** `PREREGISTRATION.md`. **Budgets and their sources:** `REQUIREMENTS.md`.

**Runs.** 15 arms, 450 runs, seeds 1 to 30 per arm, SUMO 1.28.0 (real traffic simulation, not simulated mobility). Host: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 logical CPUs, Python 3.13.18, cryptography 50.0.1, coincurve 21.0.0. Every figure is the median over the 30 runs with a 95 % bootstrap interval of the median in brackets. Latencies are the identity cost alone on this host: the radio is ideal, so they are lower bounds on total latency.

## 1. What the suite found

- **Identity is a small share of every application's latency budget.** The largest share is 7.3 % (C1, PCM, SSI, budget 10 ms). H-1 (at most a tenth): **PASS** (16 of 16).
- **Headroom depends on the application, not only on the cryptography.** SSI's headroom runs from 8.5 (C6) to 46.7 (C2): an on-board unit that many times slower than the test host still meets the budget. H-2 (at least 10 everywhere): **FAIL** (11 of 12).
- **SSI costs between 1.55 and 1.84 times what PKI costs** under load (ratio of headrooms). H-3 (at most 2): **PASS**.
- **Every injected attack was refused:** 5,438,171 of 5,438,171 forged, replayed or unauthorised messages, across 27 attack types and arms. H-4: **PASS**.
- **The identity check has a measurable effect on traffic.** With it, the emergency vehicle crosses the corridor in 60.1 [60.1, 60.2] s and an intruder asking for green gets none (0 grants). Without preemption the vehicle did not finish inside the run, so its trip is counted as 95.0 s, a lower bound (median saving at least 34.9 [34.8, 34.9] s; H-7 **PASS**). With the check removed, the intruder is granted green in 30 of 30 runs (median 55 grants at 3 signals; H-8 **PASS**).
- **Without a re-check, revocation does not reach a receiver that already trusts the sender.** As pre-registered, H-6 counts a run only if every receiver of the revoked platoon member still accepts it at the end; that held in 8 of 30 runs for the role layer and 30 of 30 for the vehicle layer (H-6 **FAIL**). Read after the runs (not a pre-registered test): in all 22 runs with a refusal, exactly one receiver refused and the joining truck had joined after the revocation, so it met the revoked credential for the first time and refused it. In no run did more than one receiver refuse. With a re-check every 30 messages (1 s) it was accepted for at most 24 further messages, 0.80 s (H-5 **PASS**).
- **Re-checking every second and a replay flood are both affordable in the densest scenario.** Headroom keeps 93.6 % of its value with a re-check every 10 messages (H-9 **PASS**) and 106.5 % (SSI) under a flood of 300 replays a second per receiver (H-10 **PASS**).

![Headroom by scenario](figures/headroom_by_scenario.svg)

*Figure 1. Hardware headroom by scenario and stack: the factor by which every verification could slow down before the p99 time from arrival to verified exceeds the application's budget. Dots are medians over 30 runs, bars 95 % intervals. The line at 10 is the pre-registered threshold H-2.*

## 2. Scenario by scenario

| Scenario | High-rate class (budget) | Identity share of budget, p99: PKI / SSI | Headroom: PKI | Headroom: SSI | PKI ÷ SSI | Neighbours in range, median (max) |
|---|---|---|---|---|---|---|
| **C1** Truck platoon (CACC) with a join | BSM (100 ms), PCM (10 ms) | BSM: 0.3 % / 0.7 %; PCM: 3.2 % / 7.3 % | 19.0 [17.8, 19.9] | 10.2 [9.8, 10.9] | 1.84 [1.81, 1.88] | 13 (17) |
| **C2** Hard-braking warning on a highway | BSM (100 ms) | BSM: 0.4 % / 0.9 % | 76.4 [70.4, 78.9] | 46.7 [43.0, 48.4] | 1.63 [1.60, 1.65] | 7 (12) |
| **C3** Signalised intersection (SPaT, MAP) | BSM (100 ms), SPAT (100 ms) | BSM: 0.4 % / 0.9 %; SPAT: 0.4 % / 0.9 % | 19.9 [19.3, 20.6] | 12.7 [12.2, 13.1] | 1.59 [1.55, 1.63] | 19 (39) |
| **C4** Emergency-vehicle signal preemption | BSM (100 ms) | BSM: 0.3 % / 0.6 % | 24.9 [24.8, 25.9] | 16.0 [15.8, 16.5] | 1.55 [1.55, 1.56] | 18 (45) |
| **C5** Cooperative on-ramp merge | BSM (100 ms) | BSM: 0.4 % / 0.9 % | 33.1 [32.1, 35.1] | 20.4 [19.3, 21.8] | 1.64 [1.62, 1.67] | 17 (26) |
| **C6** Congested urban grid | BSM (100 ms) | BSM: 0.3 % / 0.7 % | 13.2 [12.8, 13.8] | 8.5 [8.1, 8.8] | 1.56 [1.55, 1.58] | 40 (74) |

The scenario headroom is the smallest headroom among the scenario's high-rate classes (at least 1,000 deliveries a run).

### Per-class detail (main arms)

| Scenario | Class | Budget | Deliveries per run | Verify, warm, median ms: PKI / SSI | First contact, median ms: PKI / SSI | Sign + verify, p99 ms: PKI / SSI | Headroom: PKI / SSI |
|---|---|---|---|---|---|---|---|
| C1 | BSM | 100 ms | 46,632 | 0.098 / 0.150 | 0.232 / 0.407 | 0.321 / 0.670 | 26.7 / 15.1 |
| C1 | PCM | 10 ms | 52,800 | 0.099 / 0.180 | 0.232 / 0.411 | 0.318 / 0.729 | 19.0 / 10.2 |
| C1 | PJOIN (event class: no threshold) | 10 ms | 1 | 0.107 / – | 0.244 / 0.453 | 0.187 / 0.672 | – / – |
| C1 | PJOIN_ACK (event class: no threshold) | 10 ms | 1 | 0.103 / – | 0.253 / 0.406 | 0.189 / 0.626 | – / – |
| C2 | BSM | 100 ms | 31,228 | 0.094 / 0.139 | 0.242 / 0.407 | 0.415 / 0.856 | 76.4 / 46.7 |
| C2 | EEBL (event class: no threshold) | 50 ms | 528 | 0.093 / 0.138 | – / – | 0.358 / 0.743 | 67.0 / 40.7 |
| C3 | BSM | 100 ms | 99,978 | 0.096 / 0.142 | 0.246 / 0.430 | 0.425 / 0.862 | 19.9 / 12.7 |
| C3 | MAP (event class: no threshold) | 100 ms | 426 | 0.099 / 0.175 | 0.239 / 0.457 | 0.409 / 0.901 | – / – |
| C3 | SPAT | 100 ms | 4,254 | 0.097 / 0.171 | 0.248 / 0.450 | 0.417 / 0.886 | 20.4 / 13.1 |
| C4 | BSM | 100 ms | 172,804 | 0.093 / 0.144 | 0.224 / 0.387 | 0.298 / 0.609 | 24.9 / 16.0 |
| C4 | SRM (event class: no threshold) | 100 ms | 37 | 0.095 / 0.182 | 0.245 / 0.416 | 0.289 / 0.654 | 37.2 / 24.1 |
| C4 | SSM (event class: no threshold) | 100 ms | 37 | 0.095 / 0.178 | 0.236 / 0.411 | 0.332 / 0.656 | 25.6 / 16.2 |
| C5 | BSM | 100 ms | 179,426 | 0.097 / 0.144 | 0.244 / 0.414 | 0.447 / 0.950 | 33.1 / 20.4 |
| C5 | MCM_ACK (event class: no threshold) | 10 ms | 12 | 0.104 / 0.159 | 0.286 / – | 0.316 / 0.674 | 25.6 / 15.7 |
| C5 | MCM_REQ (event class: no threshold) | 10 ms | 12 | 0.105 / 0.154 | 0.288 / 0.456 | 0.530 / 1.015 | 25.0 / 14.7 |
| C6 | BSM | 100 ms | 123,144 | 0.102 / 0.156 | 0.245 / 0.425 | 0.343 / 0.737 | 13.2 / 8.5 |

## 3. What a status check would cost

The identity layers check revocation in process. A deployed verifier may have to ask a status service or read a chain. The table gives the scenario's SSI headroom when every first-contact or re-check verification carries an extra fixed cost. A dash means the budget cannot be met at any hardware speed, because one such check already exceeds it.

| Scenario | Class | No extra cost | + 1 ms | + 10 ms | + 100 ms |
|---|---|---|---|---|---|
| C1 | BSM | 15.1 | 15.1 | 11.7 | – |
| C1 | PCM | 10.2 | 10.2 | 0.7 | – |
| C2 | BSM | 46.7 | 46.7 | 46.0 | – |
| C3 | BSM | 12.7 | 12.7 | 12.7 | – |
| C3 | SPAT | 13.1 | 13.1 | 13.1 | – |
| C4 | BSM | 16.0 | 16.0 | 15.7 | – |
| C5 | BSM | 20.4 | 20.3 | 19.5 | – |
| C6 | BSM | 8.5 | 8.5 | 7.4 | – |

## 4. Revocation exposure

| Scenario, arm | Re-check every | Layer | Accepted after revocation, worst receiver: median over runs (max) | Seconds, max over runs | Receivers still accepting at the end |
|---|---|---|---|---|---|
| C1 main | never | SSI-role | 450 (450) | 15.00 | 5 |
| C1 main | never | SSI-vehicle | 150 (150) | 15.00 | 6 |
| C1 main | never | PKI | 88 (92) | 2.28 | 0 |
| C1 refresh_k30 | 30 messages | SSI-role | 15 (24) | 0.80 | 0 |
| C1 refresh_k30 | 30 messages | SSI-vehicle | 20 (25) | 2.43 | 0 |
| C1 refresh_k30 | 30 messages | PKI | 19 (23) | 1.84 | 0 |
| C1 refresh_k1 | 1 messages | SSI-role | 0 (0) | 0.00 | 0 |
| C1 refresh_k1 | 1 messages | SSI-vehicle | 0 (0) | 0.00 | 0 |
| C1 refresh_k1 | 1 messages | PKI | 0 (0) | 0.00 | 0 |
| C4 revocation_kinf | never | SSI-role | 8 (12) | 11.10 | 1 |
| C4 revocation_kinf | never | SSI-vehicle | 200 (612) | 61.19 | 6 |
| C4 revocation_kinf | never | PKI | 82 (86) | 7.80 | 2 |
| C4 revocation_k5 | 5 messages | SSI-role | 1 (4) | 3.60 | 0 |
| C4 revocation_k5 | 5 messages | SSI-vehicle | 3 (3) | 0.30 | 0 |
| C4 revocation_k5 | 5 messages | PKI | 3 (3) | 0.30 | 0 |

The PKI baseline has no re-check of its own. It checks its revocation list when it first meets a certificate, and it changes certificate every 100 messages from a pool of 20, so it refuses a revoked vehicle at the next new certificate and not at all once the pool has been seen. Its rows are reported, not tested.

## 5. The physical effect of the check (C4)

![Preemption arms](figures/c4_preemption_arms.svg)

*Figure 2. Emergency-vehicle preemption under three policies, 30 runs each: the vehicle's travel time over the corridor, the green grants an intruder obtains, and the mean waiting time on the cross streets. Without preemption the vehicle did not finish inside the run, so its bar is a lower bound (marked ≥).*

| Arm | Emergency vehicle travel time, s | Vehicle's waiting time, s | Grants to the intruder, per run | Cross-street mean waiting, s |
|---|---|---|---|---|
| Verified preemption | 60.1 [60.1, 60.2] | 0.0 [0.0, 0.0] | 0 | 6.99 [6.85, 7.32] |
| No preemption | 95.0 (30 of 30 runs unfinished, counted as 95) | 30.7 [30.7, 30.8] | 0 | 7.07 [6.99, 7.31] |
| No identity check | 60.1 [60.1, 60.2] | 0.0 [0.0, 0.0] | 55 | 8.74 [8.54, 9.04] |

Paired by seed: preemption saves at least 34.9 [34.8, 34.9] s (the no-preemption trip is a lower bound); removing the check adds 1.70 [1.66, 1.83] s of mean waiting on the cross streets (H-8c **PASS**).

## 6. Pre-registered verdicts, as observed

| Id | Threshold | Observed | Verdict |
|---|---|---|---|
| H-1 | median share <= 0.10 for every high-rate class and stack | largest median share 7.3 %; 16 of 16 within a tenth | **PASS** |
| H-2 | median scenario headroom >= 10 for every scenario and stack | C1 PKI 19.0; C1 SSI 10.2; C2 PKI 76.4; C2 SSI 46.7; C3 PKI 19.9; C3 SSI 12.7; C4 PKI 24.9; C4 SSI 16.0; C5 PKI 33.1; C5 SSI 20.4; C6 PKI 13.2; C6 SSI 8.5 | **FAIL** |
| H-3 | median headroom ratio PKI/SSI <= 2.0 in every scenario | C1 1.84; C2 1.63; C3 1.59; C4 1.55; C5 1.64; C6 1.56 | **PASS** |
| H-4 | rejected = sent for every attack in every arm; role-layer reasons as pre-registered | 5,438,171 of 5,438,171 refused; 27 of 27 attack rows as pre-registered | **PASS** |
| H-5 | SSI role layer: maximum accepted after revocation < k (k = 30, 5); = 0 (k = 1) | k = 30: at most 24; k = 5: at most 4; k = 1: at most 0 | **PASS** |
| H-6 | no re-check: every receiver that trusts the revoked identity still accepts it at the end, every run | SSI-role: 8 of 30 runs; SSI-vehicle: 30 of 30 runs | **FAIL** |
| H-7 | median paired (no_preemption - main) travel time > 0, interval excluding 0 | saving at least 34.9 [34.8, 34.9] s (no-preemption trips unfinished, counted to the end of the run) | **PASS** |
| H-8 | (a) main: 0 grants to the intruder; (b) accept_all: >= 1 grant every run; (c) cross-street waiting accept_all - main > 0, interval excluding 0 | (a) 0 grants; (b) 30 of 30 runs; (c) 1.70 [1.66, 1.83] s | **PASS** |
| H-9 | median paired (headroom SSI refresh_k10 / main) >= 0.80 | ratio 0.936 [0.885, 0.958] | **PASS** |
| H-10 | median paired (headroom flood / main) >= 0.80, each stack | PKI 1.055 [1.020, 1.083]; SSI 1.065 [1.045, 1.097] | **PASS** |

A FAIL is a result. H-2 asks for a factor of ten; where SSI's headroom is below it, the scenario's budget and message rate leave less room than that for a slower verifier, and section 2 gives the factor that is left.

H-6 fails on the role layer as its test was written. The test counted every receiver that heard the revoked member after the revocation at 45 s, and that includes a truck that joined the platoon later. Read after the runs: 22 runs had a refusal; in 22 of them exactly one receiver refused and the join came after the revocation; 0 runs had a late join and no refusal; the most receivers refusing in any run was 1. The result files hold counts per run, not per receiver, so this reading is an inference from those counts and a single diagnostic run, not a re-test. The verdict stays FAIL (`PREREGISTRATION.md`, amendment A2).

### H-6b, the re-test of H-6 as worded (amendment A3)

H-6 keeps its FAIL above. H-6b was pre-registered afterwards, with the pattern already seen (amendment A3 says so), and run on the unchanged engine with a per-receiver record. A receiver is *trusting* if it accepted the member before the revocation, *late* if it first heard the member after it.

| Layer | Runs holding | Trusting receivers, all runs | Of those, refusing after revocation | Late receivers, all runs | Of those, refusing the first message |
|---|---|---|---|---|---|
| SSI role | 30 of 30 | 157 | 0 | 22 | 22 |
| SSI vehicle | 30 of 30 | 180 | 0 | 0 | 0 |

H-6b: **PASS**. No receiver that trusted the member before its revocation refused it afterwards, and every receiver that first met it after the revocation refused it. Result: `cv2x-testbed/cav/results_h6/h6_retest.json` (commit `de48aff`, code clean True).

## 7. Attacks injected (H-4)

| Scenario, arm | Attack | Layer | Sent | Refused | Reason given |
|---|---|---|---|---|---|
| C1 main | `ghost_join_request` | ROLE | 1,830 | 1,830 | credential_invalid |
| C1 main | `ghost_member_pcm` | ROLE | 5,490 | 5,490 | credential_invalid |
| C1 refresh_k1 | `ghost_join_request` | ROLE | 1,830 | 1,830 | credential_invalid |
| C1 refresh_k1 | `ghost_member_pcm` | ROLE | 5,490 | 5,490 | credential_invalid |
| C1 refresh_k30 | `ghost_join_request` | ROLE | 1,830 | 1,830 | credential_invalid |
| C1 refresh_k30 | `ghost_member_pcm` | ROLE | 5,490 | 5,490 | credential_invalid |
| C2 main | `replay_after_2s` | PKI | 150 | 150 | rejected |
| C2 main | `replay_after_2s` | SSI | 150 | 150 | rejected |
| C2 main | `replay_in_window` | PKI | 150 | 150 | rejected |
| C2 main | `replay_in_window` | SSI | 150 | 150 | rejected |
| C2 main | `tampered_warning` | PKI | 150 | 150 | rejected |
| C2 main | `tampered_warning` | SSI | 150 | 150 | rejected |
| C3 main | `map_only_rsu` | ROLE | 3,690 | 3,690 | not_permitted |
| C3 main | `other_rsu` | ROLE | 3,690 | 3,690 | binding |
| C3 main | `rogue_rsu` | ROLE | 3,690 | 3,690 | credential_invalid |
| C3 main | `tampered_spat` | ROLE | 3,690 | 3,690 | wrong_key |
| C4 accept_all | `unauthorised_preemption` | ROLE | 1,718 | 1,718 | credential_invalid |
| C4 main | `unauthorised_preemption` | ROLE | 2,625 | 2,625 | credential_invalid |
| C4 no_preemption | `unauthorised_preemption` | ROLE | 2,719 | 2,719 | credential_invalid |
| C4 revocation_k5 | `unauthorised_preemption` | ROLE | 2,445 | 2,445 | credential_invalid |
| C4 revocation_kinf | `unauthorised_preemption` | ROLE | 2,024 | 2,024 | credential_invalid |
| C5 main | `replayed_answer` | PKI | 120 | 120 | rejected |
| C5 main | `replayed_answer` | SSI | 120 | 120 | rejected |
| C5 main | `tampered_answer` | PKI | 30 | 30 | rejected |
| C5 main | `tampered_answer` | SSI | 30 | 30 | rejected |
| C6 flood | `replay_flood` | PKI | 2,694,360 | 2,694,360 | rejected |
| C6 flood | `replay_flood` | SSI | 2,694,360 | 2,694,360 | rejected |

## 8. Reported without a hypothesis

- **C2, where the warning lands.** 10 [10, 10] receivers hold a verified warning per run, 6 [6, 6] of them behind the braking vehicle; 4 [4, 4] of those have a positive stopping margin at a 1.0 s reaction time and 4.5 m/s² (a stated assumption). The warning's identity cost at p99 is 0.74 ms (SSI); at 33 m/s that is 2.5 cm of travel.
- **C3, first contact with the signal.** A receiver first holds a verified SPaT 289.1 [289.1, 289.1] m before the stop line (median within a run); the closest first contact over all runs was 288.2 m. First-contact verification takes 0.43 ms (SSI) and 0.28 ms (PKI).
- **C5, the merge.** 12 [11, 12] merge requests per run, 12 [11, 12] agreed; from the request point to merged takes 5.90 [5.85, 6.00] s, against 5.90 [5.85, 6.05] s without cooperation; the merger's lowest speed differs by 0.00 [0.00, 0.03] m/s (cooperation minus none, paired). The event classes' headroom is in section 2's detail table.
- **C1, a re-check on every message.** Platoon-control headroom falls to 50.9 % of its value under SSI (a registry look-up per message) and to 41.2 % under PKI (a full certificate validation per message).
- **C1, the platoon itself.** The time gap held is 0.69 [0.69, 0.70] s; the join is granted on a verified request in 29 of 30 runs (in the others the joining truck sent no request: 1 run with 0 requests), and 0 unauthorised joins occurred.

### The two arms that were run twice (amendment A1)

The session stopped for three days after the first batch, so the C1 and C6 main arms were run again beside their comparison arms. The second runs are the results of record; the first are history.

| Arm | Headroom SSI: first session | Headroom SSI: of record | Headroom PKI: first session | Headroom PKI: of record |
|---|---|---|---|---|
| C1 main | 7.3 [7.1, 7.4] | 10.2 [9.8, 10.9] | 13.5 [12.8, 13.9] | 19.0 [17.8, 19.9] |
| C6 main | 7.5 [7.1, 7.6] | 8.5 [8.1, 8.8] | 11.9 [11.4, 12.4] | 13.2 [12.8, 13.8] |

The difference between the two sessions is the size of the host effect. It is why headroom is compared only between arms run in one session.

## 9. Limits

- **Ideal radio.** No loss and no channel access delay. Figures are the identity cost alone.
- **Headroom is a ratio against this host and this implementation** (Python with `coincurve` and `cryptography`). It does not describe a product, and it should not be compared with a headroom measured on another host.
- **The PKI baseline has no permission model.** For role-class messages (platoon control, SPaT, signal requests) its figures are authentication only, and the attack and revocation results for those messages are SSI results.
- **The PKI baseline changes certificate every 100 messages** (a deployed system: about every five minutes), so its first-contact count is high and its extra-cost figures are pessimistic.
- **Budgets are whole end-to-end budgets**; identity is one of several consumers.
- **Mobility is SUMO's.** C2 gates no action on the warning. Encoding is the testbed's JSON; no on-air size is claimed.

## 10. Provenance

| Result file | Runs | Commit | Code clean | Latency of record |
|---|---|---|---|---|
| `cv2x-testbed/cav/results/c1_platoon__main.json` | 30 | `7329c84` | True | yes |
| `cv2x-testbed/cav/results/c1_platoon__refresh_k1.json` | 30 | `7e6fed7` | True | yes |
| `cv2x-testbed/cav/results/c1_platoon__refresh_k30.json` | 30 | `7e6fed7` | True | yes |
| `cv2x-testbed/cav/results/c2_eebl__main.json` | 30 | `c669c07` | True | yes |
| `cv2x-testbed/cav/results/c3_intersection__main.json` | 30 | `8d2cb9c` | True | yes |
| `cv2x-testbed/cav/results/c4_preemption__accept_all.json` | 30 | `cc5d40e` | True | no (counts and outcomes) |
| `cv2x-testbed/cav/results/c4_preemption__main.json` | 30 | `fdfbd20` | True | yes |
| `cv2x-testbed/cav/results/c4_preemption__no_preemption.json` | 30 | `cc5d40e` | True | no (counts and outcomes) |
| `cv2x-testbed/cav/results/c4_preemption__revocation_k5.json` | 30 | `cc5d40e` | True | no (counts and outcomes) |
| `cv2x-testbed/cav/results/c4_preemption__revocation_kinf.json` | 30 | `cc5d40e` | True | no (counts and outcomes) |
| `cv2x-testbed/cav/results/c5_merge__main.json` | 30 | `8d2cb9c` | True | yes |
| `cv2x-testbed/cav/results/c5_merge__no_cooperation.json` | 30 | `cc5d40e` | True | no (counts and outcomes) |
| `cv2x-testbed/cav/results/c6_grid__flood.json` | 30 | `fdfbd20` | True | yes |
| `cv2x-testbed/cav/results/c6_grid__main.json` | 30 | `fdfbd20` | True | yes |
| `cv2x-testbed/cav/results/c6_grid__refresh_k10.json` | 30 | `fdfbd20` | True | yes |
