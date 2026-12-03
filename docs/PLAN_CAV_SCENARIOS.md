# PLAN — The Identity Path Inside CAV Scenarios (the CAV scenario suite)

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-11-30, before any code of the suite.
**Brief (the author, 2026-11-30):** "go well above and beyond here and place it within CAV scenarios".
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`; `docs/thesis/THESIS_FREEZE.md` (no edit under `docs/thesis/`; results
reach the thesis only as a hub import).

## 1. The question

The testbed has measured what one identity check costs: SSI warm verify 0.142 ms, PKI 0.090 ms (register #27),
linear in neighbours (#26), with a freshness curve (#32, #37, #55). Every one of those runs used **simulated
mobility** (`--simulate`) and one generic message flow, and each was judged against one fixed budget (100 ms).

A connected and automated vehicle (CAV) does not run "a message flow". It runs applications: a platoon holding a
0.6 s gap, a vehicle crossing an intersection it cannot see into, an ambulance asking a signal for green. Each has
its own message set, rate, latency budget, neighbour count and failure consequence. **This plan places the measured
identity path inside those applications, in real SUMO traffic, and asks of each: what share of the application's
budget does identity take, how much slower could the on-board unit be before the application breaks, and what does
a revoked or forged identity cost in metres, seconds and signal phases?**

## 2. Relation to other work (guide rule 1.3.6, written before building)

| Other work | Relation |
|---|---|
| `cv2x-testbed/sumo/sumo_identity_integration.py` and the infrastructure layer (#27, #44, #48) | **Reused unchanged** as the identity layers (imported, not edited). Their results stay the results of record for per-message cost. |
| Research-expansion X-series (`docs/PLAN_RESEARCH_EXPANSION.md`: toll corridor, rental handoff, X4 dual-stack intersection, X5 ambulance green wave) | **Complementary.** The X-series composes identity *services* (payment, delegation, nullifiers) into stories. This suite places the *per-message authentication path* into cooperative-driving applications. C4 below (emergency preemption) is the plain authenticated case; X5 adds anonymity and audit on top and is not built here. |
| `docs/PLAN_MOBI_SUMO.md` S2 (pipeline timing against the J2945/1 budget) | This suite supplies application-specific budgets where S2 had one. |
| Simulation visuals (`claude/simulation-visual-plan-gp4exp`, decision B-2) | Untouched. This suite's figures are its own. |
| The active cv2x workspace session | New code lives in new directories. Shared registers (claim register, claims.yaml, test register, index, CI) are edited last, in one commit, after a fetch. |

## 3. What is built

A package `cv2x-testbed/cav/` and a folder `docs/cav-scenarios/`.

**3.1 Engine.** A TraCI-driven runner on **real SUMO** (pinned `eclipse-sumo`, `traci`, `sumolib` 1.28.0):
- one SUMO network and demand per scenario, built from committed plain-XML sources by `netconvert`;
- a radio model that is deliberately simple and stated: every vehicle within a scenario range receives every
  message (no cap of 8 receivers), in-process delivery, no loss, no channel access delay;
- real signing and verification through the existing PKI, SSI and infrastructure (role-credential) layers;
- per-sender transmit phase inside the message period, seeded;
- a trace of every delivery: receiver, arrival time, message class, measured verify time, cold or warm, verdict.

**3.2 Application-level measures (the "placing").** For each scenario and each stack:

| Measure | Definition |
|---|---|
| **M1 Identity share** | p95 and p99 of (sign + verify) for the scenario's message class, as a share of that application's latency budget from its standard |
| **M2 Hardware headroom H** | The trace is replayed through a single-server FIFO verification queue with every service time multiplied by a slowdown factor *s*. H is the largest *s* at which the p99 time from arrival to verified stays inside the budget and the queue is stable. H says how many times slower than the test host an on-board unit may be. It is a ratio, so it carries between hosts better than a millisecond figure. |
| **M3 First contact** | For each new peer: the cold verification time, and the distance and time left to the scenario's decision point (conflict point, platoon join, stop line) when the peer first becomes trusted |
| **M4 Peak load** | Neighbours in range and verifications per second per receiver, from the traffic itself |
| **M5 Revocation exposure** | After an identity is revoked mid-scenario: messages, seconds and metres for which receivers still accept it, against the refresh interval k |
| **M6 Scenario attack** | Each scenario injects its own attack; every injected message must be rejected, with the reason recorded |
| **M7 Physical effect** | Where identity gates an action (C4: a signal grants green only to a verified, permitted request), the traffic outcome with and without it |

**3.3 Scenarios.**

| Id | Scenario | Messages | Decision point | Attack (M6) |
|---|---|---|---|---|
| C1 | Highway platoon (CACC), with a join | BSM + platoon control | gap keeping; join accepted | ghost member without the platoon credential; revoked member (M5) |
| C2 | Emergency electronic brake light on a highway | BSM + event warning | follower's braking onset | replayed warning; warning from an unknown issuer |
| C3 | Signalised intersection, occluded approaches | BSM + SPaT/MAP from an RSU | conflict point; stop line | forged SPaT; RSU from a rogue authority |
| C4 | Emergency vehicle signal preemption | BSM + signal request / status | signal phase change | request from a vehicle without the emergency role; revoked role (M5, M7) |
| C5 | Cooperative on-ramp merge | BSM + manoeuvre request / response | merge gap agreed | response signed by a vehicle not in the gap |
| C6 | Congested urban grid | BSM | none (load case for M2, M4) | replay flood |

A vulnerable-road-user scenario (pedestrian messages) is listed as deferred, not built.

## 4. Phases and gates

| Phase | Work | Gate |
|---|---|---|
| 0 | This plan; requirement sources read and tabled (`docs/cav-scenarios/REQUIREMENTS.md`), each number with its document, clause and a quote | No budget enters the suite without a read source; an unsourced budget is marked as the thesis's own working figure |
| 1 | Engine, queue replay, role layer with refresh, trace format; unit tests | Tests pass; each guard shown to fire (a deliberately wrong input fails) |
| 2 | Scenarios C1–C6: network, demand, application logic, attack; one test per scenario on real SUMO | Each scenario runs, its attack is rejected, its decision point is observed |
| 3 | **Pre-registration** (`docs/cav-scenarios/PREREGISTRATION.md`): hypotheses, thresholds, N, statistics, exclusions, committed before any run of record | The pre-registration commit precedes every result commit |
| 4 | Runs of record: 30 seeded runs per scenario from clean code, stamped; statistics | N ≥ 30; code clean; verdicts stated as observed, pass or fail |
| 5 | Scenario atlas (generated document and figures); register rows; claims entries; latency classes; test register; index | Every number in the atlas has a register row and a claims entry; all repo checks pass |
| 6 | CI runs the suite's tests on real SUMO; after-action report; a hub-import note for the thesis | CI green; no test skipped |

## 5. Defaults taken (the author may overturn any)

| Id | Default | Why |
|---|---|---|
| CAV-a | Real SUMO for every run of record; no `--simulate` path in the suite | The point is real traffic; a mock path would be a second system to keep honest |
| CAV-b | Identity layers imported, not edited | Keeps #27, #44, #48 valid and avoids a clash with the workspace session |
| CAV-c | Role-gated messages (platoon control, signal request, SPaT) use the SSI role-credential layer only; the PKI baseline in this repo has no permission model | Stated as a limit: M1–M4 compare both stacks on BSM-class messages; M5–M7 are SSI results |
| CAV-d | Message encoding stays the testbed's canonical JSON | Byte counts are therefore reported as the testbed's, not as ASN.1 on-air sizes |
| CAV-e | The radio is ideal (no loss, no channel delay) | Identity cost is isolated; the result is a lower bound on total latency and is labelled so |
| CAV-f | Slowdown *s* scales service time only | Arrival times stay those of the traffic; stated in the pre-registration |

## 6. What this does not claim

It is not a channel study, not a vehicle-dynamics validation, and not an on-board-unit benchmark. H is a headroom
ratio against the test host, not a statement about any product. Mobility is SUMO's car-following and lane-change
models. Thesis text is frozen; nothing here edits it.
