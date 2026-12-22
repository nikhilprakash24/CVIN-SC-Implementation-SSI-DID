# Hand-off to the Visual and Simulation Session — Drawing the Six CAV Scenarios

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-22, by the CAV scenario session.
**For:** the session that owns `docs/visual/` and `cv2x-testbed/sumo/viz/` (PR #23, merged 2026-12-16).
**Brief (the author, 2026-12-20):** "a scenario focused work and hand off to the visualization and simulation code
session". **Plan:** `docs/PLAN_CAV_TRACES.md`. **Report:** `docs/AFTER_ACTION_REPORT_54.md`.

## 1. What you are being handed

The CAV suite (`cv2x-testbed/cav/`, register #63 to #69) runs six connected-vehicle scenarios on real SUMO and puts
every message through the real PKI and SSI identity layers. Until now it wrote results and no trace, so nothing
could draw it. It now writes traces in your format.

| Item | Where |
|---|---|
| Trace writer | `cv2x-testbed/cav/trace_export.py` |
| Seven committed traces (SSI stack; one run each) | `cv2x-testbed/cav/traces/`, with a `README.md` |
| What is in each trace: actors, messages, timeline, what to draw | `docs/cav-scenarios/SCENARIO_CARDS.md` (generated) |
| The measured results the figures must agree with | `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`, `RECHECK_SWEEP.md` |
| Tests, with the no-change gate | `cv2x-testbed/tests/test_cav_trace.py` |

**The request:** figures and a replay for the six scenarios, built in your layer from these traces.

## 2. How the trace is made, and why nothing went stale

`trace_export.py` holds `TracedEngine`, a subclass of `cav.engine.Engine`. It overrides seven methods, calls the
unchanged method in each, and records what passed through. `cav/engine.py`, the scenarios and the identity layers
are not edited. No producer's code scope changed, so no result of record became stale because of this work.

The gate is the one your own plan used (`docs/PLAN_SUMO_VISUALISATION.md` §3): a traced run and an untraced run of
the same seed give identical counts. It is a test, on C1, and was also checked by hand on C4.

**One finding you need.** The engine's message counts depend on Python's string-hash seed as well as on the run's
seed, because the engine iterates a set of vehicle ids. Two untraced runs of one seed gave 20,181 and 19,268
safety-message deliveries; with `PYTHONHASHSEED=0` both gave 18,954. The trace driver fixes the hash seed to 0 and
writes it in the header. Fix it yourself in anything that must match a trace count for count.

## 3. The format: `cvin-v2v-trace/1`, additive fields only

Nothing in your schema is renamed or removed. A run writes **two files, one per stack** (`__pki` and `__ssi`),
because the suite verifies every message under both stacks and your format has one verdict per delivery. In a file,
every vehicle has `pop` equal to that file's stack.

| Where | Field | Meaning |
|---|---|---|
| header | `scenario`, `title`, `arm`, `stack` | which scenario, which arm of `cav/registry.py`, which stack this file holds |
| header | `classes` | per message class: `kind` (`vehicle` or `role`), `period_s`, `budget_ms`, `critical` |
| header | `edges` | lane centre lines of the built network (`id`, `width`, `shape`), so the road can be drawn without SUMO |
| header | `duration_s`, `messages_from_s`, `backend` | run length; when messaging starts; `libsumo` or `traci` |
| header | `environment.pythonhashseed` | see §2 |
| header | `mobility` = `traci`, `rsus` = fixed stations | as in your SUMO traces |
| `enroll` | `vtype` = `vehicle` or `role:<kind>`; for a role: `role`, `permitted`, `rogue_issuer`, `x`, `y` | a role credential lists the message types its holder may sign; `x`, `y` are set for a fixed station |
| `step` | `vehicles[].heading`; `signals` {junction: SUMO light state string} | signal heads for C3, C4 and C6 |
| `tx` | `cls` (`vehicle` or `role`); `kind` is the class name (BSM, PCM, PJOIN, EEBL, SPAT, MAP, SRM, SSM, MCM_REQ, MCM_ACK) | |
| `rx` | `why` (the layer's reason on a refusal), `slow` (a first contact or a revocation re-check) | `reason` stays `rejected`, as in your V2V traces |
| `attack` | `layer` (`PKI`, `SSI`, `ROLE`), `to`; `id` is the scenario's tag; `reason` is the layer's reason | one event per injected message |
| `revoke` | `station` (the revoked identity, a vehicle or a station), `why` | your existing event |
| new `scenario` | `event` and its fields (`joined`, `ghost_chosen`, `hard_braking`, `preemption_granted`) | the engine's own log |

Differences from your traces that a reader must allow for:

- **Send times are continuous.** A sender has its own phase, so `tx.t` and `rx.t` are not multiples of the step.
- **No receiver cap.** `max_receivers` is null: every receiver in range gets the message.
- **Fixed stations send and receive.** Their ids appear in `tx.from` and `rx.to` and never in `step.vehicles`.
- **No `safety` events and no `did`, `vin`, `make` on `enroll`.**
- **No key material, signature or credential** is written. A test checks the key names.

## 4. What your readers do with a CAV trace today (tried 2026-12-22, none edited)

| Reader | Result |
|---|---|
| `sumo/render_trace.py` | runs; writes space-time, latency, animation and replay JSON. It plots position along x, which suits C1, C2 and C5 and not the intersection or the grid |
| `viz/thesis_figures.py` F2, F3, F5 | run and read correctly (contact matrix, latency strip, cold and warm) |
| `viz/thesis_figures.py` F1 road frame | runs, but shows 0 broadcasts in the step: it matches messages to the step time exactly. It also draws lanes as rows along x |
| `viz/thesis_figures.py` F4 attack board | runs, but draws one row per injected message (93 rows for C4). It needs grouping by `id` and `reason` |
| `docs/visual/replay/replay.html` | loads with no error and plays. It draws a 5 km straight road, so an intersection is folded onto one axis, and it reports role-class messages as "infrastructure messages not drawn" |
| `viz/sumo_views.py` | not tried: it reads `highway_intersection.net.xml` by a fixed path. The CAV networks are in the trace header instead |

## 5. What is yours to build (suggested, in order of value)

1. **A plan-view frame**: the road from `header.edges`, vehicles at `x`, `y` with `heading`, stations from `rsus`,
   signal heads from `step.signals`, message links for a time window, not an exact step. This one reader serves
   all six scenarios.
2. **One figure per scenario**, each stated in `SCENARIO_CARDS.md` under "To draw". The two with the most to show
   are C4 (the corridor turning green ahead of the emergency vehicle; the intruder refused) and C1 (the revoked
   member, at no re-check and at k = 10, side by side).
3. **The replay**: role-class messages drawn; a two-axis view; the scenario events and revocations on the timeline.
4. **The attack board grouped** by `id` and `reason`.
5. **Both stacks side by side**: write the PKI file with the command in `traces/README.md`. PKI has no permission
   model here, so role attacks are tested on SSI only (atlas, limits).

## 6. Rules that bind this work

- **Do not edit `cv2x-testbed/cav/engine.py`, `cav/scenarios/`, `cav/vqueue.py` or `cav/registry.py`.** They are in
  the code scope of 450 runs of record. If a figure needs a field, add it to `trace_export.py`; if that is not
  enough, ask.
- **The suite's 16 result files are already listed as known stale** in `docs/testing/check_stamps.py`, because
  PR #23 changed the harness they import. That is the author's decision and stands; do not widen it.
- **A trace is an illustration.** Its timings are one run on a shared host. A figure may show them; a caption may
  not quote them as results. Counts and latencies of record come from the atlas and register #63 to #69, and a
  figure that states a number must agree with them.
- **The failed hypotheses are drawn as they are.** With no re-check, the revoked platoon member stays accepted to
  the end of the run (H-6, and H-6b). The main-arm C1 trace shows exactly that.
- **Ideal radio.** Keep your caveat banner. Every receiver in range gets every message with no loss or delay.
- **Nothing under `docs/thesis/` is edited** (`docs/thesis/THESIS_FREEZE.md`). Figures for the thesis go through
  the hub, under its work order WO-CAV (the author admitted the CAV results on 2026-12-20, decision CAV-1).
- **Decision N-23 is open.** Nothing is shown outside the project until it is answered.

## 7. Decisions that bear on the figures

| Decision | Answer | Effect on a figure |
|---|---|---|
| CAV-4 | k = 10 for the platoon (2026-12-20) | the platoon's policy figure uses the k = 10 trace; the no-re-check trace is the contrast |
| CAV-1 | the results enter the thesis as one section and one paragraph (2026-12-20) | at most a few figures are wanted for the thesis; the hub's WO-CAV chooses them |
| CAV-2 | open: a re-run on a dedicated host | until then no headroom figure is compared across sessions |
| CAV-3 | closed by this work: the trace costs no re-run | — |

## 8. Open questions for you

1. Would a single combined file (both stacks, an added `stack` field on `tx`, `rx` and `attack`) serve the replay
   better than two files? The writer can do either; two files were chosen so that today's readers work unchanged.
2. The committed traces are 11 MB for seven files. If your decision S-c wants fewer, say which figures you will
   build and the others can be regenerated on demand.
3. Is a per-vehicle neighbour count per step wanted for C6? It can be added to `step` from the engine's state.

## 9. Relation to your lab exhibits (found 2026-12-22, when PR #41 reached the default branch)

While this hand-off was being written, your session built 14 lab exhibits (`docs/visual/LAB_EXHIBITS_PLAN.md`).
Exhibits E6 to E11 present C1 to C6. That changes what is most useful from the list in §5:

- **E6 to E11 are re-enactments** in the lab's own in-browser engine, with numbers from the register through
  `lab/record.js`. The traces here are the suite's own runs on real SUMO. The two are complementary: an exhibit
  explains a scenario; a trace shows what one real run did.
- **E14, "Play the record", is the natural reader for these traces.** If its trace mode can open a
  `cv2x-testbed/cav/traces/*.jsonl.gz` file, each of E6 to E11 gains a "what the real run did" view beside its
  re-enactment. The differences listed in §3 (continuous send times, fixed stations, role classes, two-axis roads
  in `header.edges`) are what E14 would have to allow for. It was not tried here: the lab was not on this branch
  when the readers were tried.
- **A check worth making:** each exhibit's cast, message set and script against its card in
  `SCENARIO_CARDS.md`. Where an exhibit simplifies (fewer vehicles, a shorter road), its caption should say so.
  E3 cites #69: the platoon's policy is now k = 10 (decision CAV-4).
- Items 1 and 3 of §5 (plan view; replay of role messages) may already be met by the lab's stage. If so, only the
  trace reader and the grouped attack board remain.

## 10. Start here

```bash
cd cv2x-testbed
python3 -m pytest tests/test_cav_trace.py -q                 # six tests, about three minutes, needs SUMO 1.28.0
python3 sumo/viz/thesis_figures.py cav/traces/c1_platoon__k10__seed1__ssi.jsonl.gz --out /tmp/c1 --t 46
python3 cav/trace_export.py c4_preemption main 1 --out-dir /tmp/c4   # both stacks of one run
```
