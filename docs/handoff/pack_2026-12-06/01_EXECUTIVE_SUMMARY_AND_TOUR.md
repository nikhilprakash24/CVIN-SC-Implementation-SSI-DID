# 1. Executive Summary and Guided Tour

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-06. Part of the pack in this folder.
Every figure below is from `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` (generated from the runs of record) and has a
register row, given in brackets.

## 1.1 Summary

The thesis asks which blockchain identity standard suits connected vehicles, and research question 4 asks whether
identity checks fit the vehicle-to-everything latency budget. Before this work the answer rested on one message
class and simulated mobility (register #27). This work asks the same question inside six applications a vehicle
actually runs, on real SUMO 1.28.0 traffic, with two identity stacks verifying the same messages:

- **PKI**, a certificate stack in the style of IEEE 1609.2, as the baseline;
- **SSI**, the `did:ethr` self-sovereign stack the thesis builds.

Each application is judged against its own published latency budget, read at source
(`docs/cav-scenarios/REQUIREMENTS.md`). Ten hypotheses with thresholds were committed before any run of record
(`docs/cav-scenarios/PREREGISTRATION.md`). The suite then made 450 runs: 15 arms, 30 seeds each, every result file
stamped as produced from clean code.

**The answer:** identity is a small part of every budget, and every injected attack was refused. The margin for
slower hardware is not uniform. In the congested grid SSI's margin falls below the threshold this work set, and in
the platoon it sits at the threshold.

## 1.2 The six scenarios

| Id | Application | Critical messages and budget | What the attacker tries |
|---|---|---|---|
| C1 | Truck platoon with a join | platoon control, 10 ms; safety message, 100 ms | a ghost platoon member; a revoked member |
| C2 | Hard-braking warning on a highway | event warning, 50 ms | tampered and replayed warnings |
| C3 | Signalised intersection | signal phase and map messages, 100 ms | four kinds of forged signal message |
| C4 | Emergency-vehicle signal preemption | signal request and status, 100 ms | an intruder asking for green; a revoked role |
| C5 | Cooperative on-ramp merge | merge request and answer, 10 ms | a replayed merge answer |
| C6 | Congested urban grid | safety message, 100 ms | a replay flood of 300 messages a second per receiver |

## 1.3 The verdicts

| Id | Hypothesis, fixed before the runs | Verdict | Observed |
|---|---|---|---|
| H-1 | identity takes at most a tenth of the budget | PASS | largest share 7.3 % (C1 platoon control, SSI) [#63] |
| H-2 | headroom of at least 10 in every scenario, both stacks | **FAIL** | 11 of 12; SSI 8.5 in C6; SSI 10.2 in C1 [#63] |
| H-3 | PKI headroom is at most twice SSI's | PASS | ratio 1.55 to 1.84 [#63] |
| H-4 | every attack is refused, for the listed reason | PASS | 5,438,171 of 5,438,171 [#64] |
| H-5 | with a re-check every k messages, exposure stays below k | PASS | at most 24 at k = 30; 4 at k = 5; 0 at k = 1 [#65] |
| H-6 | with no re-check, every receiver still accepts a revoked member at the end | **FAIL** | role layer 8 of 30 runs; vehicle layer 30 of 30 [#65] |
| H-6b | H-6 re-tested per receiver (pre-registered after H-6's data, and disclosed as such) | PASS | 30 of 30 on both layers [#68] |
| H-7 | verified preemption shortens the emergency trip | PASS | 60.1 s against at least 95.0 s; saving at least 34.9 s [#66] |
| H-8 | the check is what stops the intruder | PASS | 0 green grants with it; median 55 per run without [#66] |
| H-9 | a re-check every 10 messages keeps 0.80 of headroom | PASS | 0.936 [#67] |
| H-10 | a replay flood leaves 0.80 of headroom | PASS | 1.065 (SSI), 1.055 (PKI) [#67] |

*Headroom* is the factor by which every verification could slow down before the 99th-percentile time from arrival
to verified exceeds the budget. It is a ratio against the test host, a shared four-core cloud machine. It is not a
statement about any on-board unit.

![Headroom by scenario and stack](../../cav-scenarios/figures/headroom_by_scenario.svg)

## 1.4 The five points that matter most

1. **Research question 4 now has an application-level answer.** Identity takes at most 7.3 % of any budget tested
   [#63]. The earlier answer covered one message class on simulated mobility.
2. **The two failures are findings.** SSI's headroom is 8.5 in dense traffic, so a slow on-board unit would miss the
   budget there first. H-6's test counted a truck that joined after the revocation and correctly refused; the
   verdict stays FAIL and the per-receiver re-test (H-6b) is reported beside it.
3. **Both stacks check revocation only at first contact.** Without a re-check, a revoked platoon member is accepted
   to the end of the run. With a re-check on every message the exposure is zero, and a re-check every 10 messages
   costs 6.4 % of headroom in the densest scenario [#65, #67].
4. **A status check that costs 10 ms breaks the platoon budget.** SSI's platoon-control headroom goes from 10.2 to
   0.7 (atlas §3). A design that reads a chain or a status service on each first contact cannot meet a 10 ms budget.
5. **The identity check changes traffic.** With verified preemption the emergency vehicle crosses the corridor in
   60.1 s. Without the check an intruder is granted green in 30 of 30 runs [#66].

![Emergency-vehicle preemption arms](../../cav-scenarios/figures/c4_preemption_arms.svg)

## 1.5 What limits these results

- The radio is ideal. Every latency is the identity cost alone, a lower bound on total latency.
- Headroom was measured on a shared host. The platoon's SSI headroom was 7.3 in the first session and 10.2 in the
  session of record (amendment A1 fixed which counts before the second ran). Read it as "at the threshold".
- The PKI baseline has no permission model and draws from a pool of 20 certificates.
- The tenth in H-1 and the factor of ten in H-2 are this work's own design thresholds. No standard states them.

## 1.6 Guided tour, 40 minutes

| Stop | Open | Look for | Minutes |
|---|---|---|---|
| 1 | `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` §1 and Figure 1 | the seven findings and the headroom chart | 8 |
| 2 | `docs/cav-scenarios/PREREGISTRATION.md` §1, §3 and amendments A1 to A3 | what was fixed before the runs, and what was disclosed | 8 |
| 3 | `docs/cav-scenarios/REQUIREMENTS.md` §1 | the five budgets, each with its clause and quote | 5 |
| 4 | `docs/AFTER_ACTION_REPORT_46.md` §4 and §5 | what went wrong, and the three findings about the baselines | 7 |
| 5 | `docs/blueprints/sheets/BP-503.svg` | the suite as one drawing: headroom and all verdicts | 3 |
| 6 | `docs/MEASUREMENT_CONDITIONS.md` rows #63 to #68 | the exact wording any quoted number must carry | 5 |
| 7 | `docs/DECISION_SHEET_2026-10-20.md`, rows CAV-1 to CAV-3 | the three decisions this work leaves with you | 4 |

![Blueprint sheet BP-503](../../blueprints/sheets/BP-503.svg)
