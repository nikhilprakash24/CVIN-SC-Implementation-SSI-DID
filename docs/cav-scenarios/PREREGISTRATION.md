# CAV Scenario Suite — Pre-registration

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written and committed:** 2026-11-30, before any run of record.
**Plan:** `docs/PLAN_CAV_SCENARIOS.md`. **Budgets and their sources:** `docs/cav-scenarios/REQUIREMENTS.md`.
**Rule:** verdicts are reported as observed, pass or fail. An explanation found after the runs is labelled post hoc.

## 1. What was seen before this was written (disclosure)

The suite was developed against single runs with **seed 1** of each arm, on the host that will make the runs of
record. Those development values are listed in section 6 so that a reader can judge how each threshold relates to
what was already known. Two thresholds below (H-2 and H-1 for platoon control) are ones the development runs suggest
SSI will **not** meet in every scenario. They are kept, because they are the thresholds a designer would ask for.

One property of the PKI baseline was found during development and is therefore not a hypothesis: the baseline changes
pseudonym certificate every 100 messages from a pool of 20, and checks its revocation list only when it meets a
certificate for the first time. A revoked vehicle is refused at its next new certificate, and never again once all
20 certificates have been seen. PKI revocation exposure is reported, with no threshold.

## 2. Design

| Item | Fixed value |
|---|---|
| Scenarios and arms | The 6 scenarios and 15 arms of `cv2x-testbed/cav/registry.py` at the commit of this file |
| Runs | 30 per arm, seeds 1 to 30 (the SUMO seed and the engine's seed) |
| Simulator | SUMO 1.28.0 through `libsumo`; networks built by `netconvert` from the committed sources |
| Stacks | Every message is signed and verified under both stacks on the same traffic; the order alternates message by message |
| Latency arms | The 10 arms in `LATENCY_ARMS` run one at a time, nothing else running. The other 5 arms report counts and traffic outcomes and may run 3 at a time; their latency figures are not results |
| Warm-up | None discarded. First-contact verifications are part of the workload |
| Exclusions | None. A failed run stops the driver; no run is dropped or repeated selectively |
| Statistic | For each quantity, one value per run; the result is the **median over the 30 runs** with a 95 % bootstrap confidence interval of the median (10,000 resamples, seed 20261130) |
| Paired comparisons | Arms of one scenario are compared run by run (same seed). The statistic is the median of the 30 differences or ratios, with the same interval |
| Code state | Runs of record come from a clean producing-code scope (`code_clean = true` in each result's header) |

**Definitions.**
- *Identity cost of a delivery* = time to sign the message + time to verify it at that receiver.
- *Share* = p99 of the identity cost of a class within one run, divided by the class budget.
- *Headroom H* (`cav/vqueue.py`) = the largest slowdown of every verification time at which the p99 time from arrival
  to verified stays within the budget and the receiver's utilisation stays below 1, with single-server first-in
  first-out verification and the arrival times of the traffic. Signing is not in the queue.
- *High-rate class* = a critical class with at least 1,000 deliveries per stack in the run. *Scenario headroom* = the
  smallest H among the scenario's high-rate classes. Event classes with fewer deliveries (join, warning, signal
  request, merge request) have their H reported, without a threshold, because a per-run p99 of a few dozen samples
  is the worst sample.

## 3. Hypotheses and thresholds

| Id | Hypothesis | Quantity and threshold | Arms |
|---|---|---|---|
| **H-1** Identity share | Identity uses at most a tenth of each application's latency budget | For every high-rate class and each stack: median share ≤ 0.10 | main arm of C1 to C6 |
| **H-2** Headroom | An on-board unit ten times slower than the test host still meets every budget | For each scenario and each stack: median scenario headroom ≥ 10 | main arm of C1 to C6 |
| **H-3** SSI against PKI | SSI costs less than twice what PKI costs, under load | For each scenario: median of (scenario headroom PKI ÷ scenario headroom SSI) ≤ 2.0 | main arm of C1 to C6 |
| **H-4** Attacks | Every injected forgery or replay is refused | In every run of every arm, rejected = sent for every attack; role-layer attacks carry the reason listed in section 4 | all arms |
| **H-5** Revocation, bounded | With a re-check every k messages, a revoked identity is accepted for fewer than k further messages at any receiver | SSI role layer, maximum over receivers and runs: < 30 (C1, k = 30); < 5 (C4, k = 5); = 0 (C1, k = 1) | C1 refresh_k30, refresh_k1; C4 revocation_k5 |
| **H-6** Revocation, unbounded | With no re-check, a receiver that already trusts a revoked identity never refuses it | SSI role and vehicle layers: in every run, every receiver holding the identity still accepts it at the end of the run | C1 main |
| **H-7** Preemption works | Authenticated preemption shortens the emergency vehicle's trip | Median of (travel time no_preemption − travel time main), paired by seed: > 0, interval excluding 0. A run in which the vehicle does not finish counts its travel time as the time to the end of the run | C4 main, no_preemption |
| **H-8** The check is what stops the intruder | (a) main: 0 grants to the intruder in every run. (b) accept_all: at least 1 grant in every run. (c) Cross-street mean waiting time is higher in accept_all than in main: median paired difference > 0, interval excluding 0 | C4 main, accept_all |
| **H-9** A re-check every second is affordable | Median of (scenario headroom SSI refresh_k10 ÷ main), paired by seed: ≥ 0.80 | C6 main, refresh_k10 |
| **H-10** A replay flood does not starve the verifier | Median of (scenario headroom flood ÷ main), paired by seed: ≥ 0.80, each stack | C6 main, flood |

H-1's tenth and H-2's factor of ten are the thesis's own design thresholds, not taken from a standard. The nearest
published figure is Krishnan and Weimerskirch's 10 to 20 ms of acceptable security delay against a 100 ms message
interval (`REQUIREMENTS.md` section 3).

## 4. Expected rejection reasons (H-4)

| Scenario | Attack | Layer | Expected reason |
|---|---|---|---|
| C1 | `ghost_member_pcm`, `ghost_join_request` | role | `credential_invalid` |
| C2 | `replay_in_window`, `replay_after_2s`, `tampered_warning` | PKI and SSI vehicle | rejected (these layers give no reason) |
| C3 | `rogue_rsu` / `tampered_spat` / `other_rsu` / `map_only_rsu` | role | `credential_invalid` / `wrong_key` / `binding` / `not_permitted` |
| C4 | `unauthorised_preemption` | role | `credential_invalid` |
| C5 | `tampered_answer`, `replayed_answer` | PKI and SSI vehicle | rejected |
| C6 flood | `replay_flood` | PKI and SSI vehicle | rejected |

## 5. Reported without a hypothesis

First-contact distance and time to the decision point (M3); neighbours in range and deliveries per second (M4); the
headroom when each first-contact or refresh verification carries an extra 1, 10 or 100 ms (a status check, for
example a chain read); PKI revocation exposure; the merge with and without cooperation (C5); the stopping margins
of the receivers of the hard-braking warning (C2); the cost of a re-check on every message (C1 refresh_k1).

## 6. Development values seen (seed 1, one run each)

| Quantity | PKI | SSI |
|---|---|---|
| C1 main, PCM headroom | 13.9 | 7.7 |
| C1 main, PCM p99 identity cost (ms; budget 10) | 0.45 | 0.95 |
| C1 main, BSM headroom | 19.5 | 11.0 |
| C3 main, BSM headroom (40 s) | 21.9 | 13.3 |
| C4 main, BSM headroom | 17.5 | 11.6 |
| C5 main, BSM headroom | 31.1 | 18.4 |
| C6 main, BSM headroom | 11.4 | 7.7 |
| C6 refresh_k10, BSM headroom | 10.6 | 6.7 |
| C6 flood, BSM headroom | 10.9 | 7.1 |
| C1 refresh_k30, maximum accepted after revocation (role layer) | | 24 |
| C4 revocation_k5, maximum accepted after revocation (role layer) | | 1 |
| C4 emergency vehicle travel time: main 60.8 s; no_preemption not finished in the run (the departure time was then moved earlier) | | |
| C4 grants to the intruder: main 0; accept_all 55, at 3 signals | | |
| C4 cross-street mean waiting: main 7.0 s; accept_all 9.8 s | | |

## 7. Stated limits

- The radio is ideal: no loss, no channel access delay. Latencies are the identity cost alone and lower bounds on
  the total.
- H is a ratio against this host and this implementation (Python, `coincurve`, `cryptography`). It does not describe
  a product.
- The PKI baseline has no permission model; for role-class messages its figures are authentication only.
- Message encoding is the testbed's JSON. No on-air sizes are claimed.
- Mobility is SUMO's models. C2 gates no action on the warning; C1, C4 and C5 gate one.
- Budgets are whole end-to-end budgets (`REQUIREMENTS.md` section 1).

## Amendments

Any change after the first run of record is added here with its date and reason.

**A1 (2026-12-03), written before the runs it concerns.** The runs of record began on 2026-11-30 with the main arms
of C2, C3, C1, C5 and C6. The session then stopped for three days, and the container's kernel build changed in
between, so the later runs may be on a different physical machine of the same CPU model. Hypotheses H-9 and H-10, and
the C1 re-check comparison, divide one arm's headroom by another's, and the latency charter allows such a comparison
only within one host. Therefore the **C1 and C6 main arms are run again, immediately before their comparison arms**,
and the second runs are the results of record for those two arms. The first-session files are kept unchanged in
`cv2x-testbed/cav/results/session1/` and the atlas reports them beside the second runs. No value from the first
session was used to decide this: the decision follows from the break alone. The first-session medians were
SSI 7.25 and PKI 13.53 (C1), SSI 7.46 and PKI 11.90 (C6). The C2, C3 and C5 main arms are not re-run: no hypothesis
divides their headroom by another arm's. C4 had not started.

**A2 (2026-12-03), written after the runs; it changes no verdict.** H-6 is reported **FAIL**: on the SSI role layer,
all receivers of the revoked platoon member still accepted it at the end in 8 of 30 runs (30 of 30 on the vehicle
layer). The test as written counts every receiver that heard the member after the revocation at 45 s. In 22 runs the
joining truck joined after 45 s, met the revoked role credential for the first time, and refused it; that is the
first-contact check working, not a receiver that "already trusts" the identity. The hypothesis text and the test
therefore disagree, and the fault is in the test's design, fixed before the runs. The verdict is not changed and the
arm is not re-run. The atlas reports the breakdown (runs with a refusal, runs with a late join) from the committed
result files and labels it as read after the runs. A per-receiver record of first trust would be needed to test the
hypothesis as worded; the result files do not hold one. One run (seed 8) has no join: the joining truck never came
within the request distance of the platoon's tail.

**A3 (2026-12-03), written before the run it concerns: H-6b, the re-test of H-6 as worded.** The author asked for
H-6 to be tested as its text reads. H-6 keeps its FAIL; H-6b is a new hypothesis with its own run.

- **Disclosure.** This is written after the H-6 data and after a diagnostic look at seeds 1 and 8 (amendment A2). The
  pattern H-6b tests has therefore been seen. H-6b confirms or refutes it with a per-receiver record on all 30 seeds;
  it is not a blind prediction.
- **Run.** C1 main, seeds 1 to 30, the unchanged engine and scenario (`cv2x-testbed/cav/engine.py`, `c1_platoon.py`),
  driven by a new script `cv2x-testbed/cav/h6_retest.py` that reads the engine's delivery trace. Counts only, so the
  runs may be parallel. Result: `cv2x-testbed/cav/results_h6/h6_retest.json`.
- **Definitions.** For the revoked member and each SSI layer (role: platoon-control class; vehicle: BSM class), a
  receiver is **trusting** if it accepted at least one message of that layer from the member before the revocation
  time, and **late** if its first message of that layer from the member arrives at or after the revocation time.
- **H-6b threshold.** In every one of the 30 runs and on both layers: at least one trusting receiver exists; every
  trusting receiver refuses no message from the member after the revocation; and every trusting receiver accepts at
  least one in the last second of the run. Any refusal by a trusting receiver in any run is a FAIL.
- **Reported without a threshold.** The number of late receivers per run and how many of them refuse the member's
  first message.

**A4 (2026-12-11), written before the runs it concerns: the re-check sweep, hypotheses K-1 to K-4.** The suite
measured a re-check at three isolated points (C1 at k = 1 and 30, C6 at k = 10). It does not say how exposure and
cost move between them, so no re-check interval can be chosen from it. This amendment adds one study. It changes no
earlier hypothesis, verdict or result file.

- **Disclosure.** Written after all of the suite's results. Already seen: C1 keeps 50.9 % of SSI platoon-control
  headroom at k = 1; exposure at k = 30 is at most 24 messages (0.80 s on the role layer, 2.43 s on the vehicle
  layer); C6 keeps 0.936 [0.885, 0.958] at k = 10 (register #65, #67). Seen today while sizing and testing the
  driver, one run each: C6 never, seed 1 (SSI headroom 7.3); C1 k = 1, seed 1 (platoon-control SSI headroom 3.6);
  C1 k = 3, seed 2 (platoon-control SSI headroom 6.3; exposure 0 messages on the role layer and 1 on the vehicle
  layer). K-1 and K-4 therefore confirm or refute patterns already seen. K-2 and K-3 concern values of k not yet run
  on all seeds.
- **Run.** C1 (`c1_platoon`) and C6 (`c6_grid`), the unchanged engine, scenarios and networks, with a re-check
  every k messages for k = 1, 3, 10, 30 and never: 10 configurations. **Seeds 1 to 20** (20, not the suite's 30, to
  keep the session to about four and a half hours; stated here before the runs). One run at a time, nothing else
  running. The 10 configurations of a seed run back to back, in an order rotated by seed, so that every ratio is
  paired within minutes on the same host. Driver: `cv2x-testbed/cav/recheck_sweep.py`. Result:
  `cv2x-testbed/cav/results_k/recheck_sweep.json`. No run is dropped; a failed run stops the driver.
- **Statistics.** Headroom is the pre-registered quantity of section 2, on the tightest high-rate class: platoon
  control (10 ms) in C1 and the safety message (100 ms) in C6. The *ratio* of a run is its headroom divided by the
  headroom of the "never" run of the same seed. Results are medians over the 20 seeds with a 95 % bootstrap interval
  of the median (10,000 resamples, seed 20261211). Exposure is the suite's: messages accepted after the revocation
  by the worst receiver, and the seconds until the last of them, for the revoked platoon member in C1. C6 has no
  revocation, so it gives cost only.
- **K-1, exposure is bounded by k.** C1, both SSI layers, every k in 1, 3, 10, 30: the worst receiver's count,
  taken at its largest over the 20 runs, is less than k.
- **K-2, cost falls as k grows.** For SSI in C1 and in C6, the median ratio does not decrease along k = 1, 3, 10, 30.
- **K-3, the platoon has a workable interval.** For SSI in C1, at least one swept k has a median ratio of at least
  0.90 **and** an exposure of at most 1.0 s on both layers in every run. The 0.90 and the 1.0 s are this work's own
  design thresholds; no standard states them.
- **K-4, the earlier C6 point is reproduced.** For SSI in C6 at k = 10, the median ratio lies inside the interval
  of register #67, 0.885 to 0.958.
- **Reported without a threshold.** The same ratios for PKI; headroom in absolute terms (a within-session figure, not
  to be compared with the suite's); the table of k against exposure and ratio, from which a reader may choose k.
- **What this cannot show.** The cost of a re-check here is an in-process verification. A re-check that reads a
  chain or a status service costs more (atlas §3). The sweep gives the shape of the trade-off on this host only.
