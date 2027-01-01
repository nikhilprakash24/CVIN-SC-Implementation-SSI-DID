# Presenting through the lab: exhibits plan

The lab today shows one thing: vehicles on a loop, first contact against
cached checks, five attacks. This plan turns it into a stage that can present
each part of the thesis in turn, at three depths, and hand back stills for
the written document.

Status: built on 2026-12-22. All 14 exhibits, the three depths, the tour, still
export and the record data file are in `lab/`. Section 9 says what was built,
what changed from the plan, and how to retake the stills.

## 1. The idea

One page, many **exhibits**. An exhibit is a named setup of the same engine:
a road shape, a cast of actors, a message set, a script of events, and the
register rows it speaks to. The reader picks an exhibit, or follows a tour.

Every exhibit answers one question in one sentence. If it cannot, it is not
an exhibit.

## 2. Three depths, one switch

| Depth | For | Shows |
|---|---|---|
| Glance | Anyone, 20 seconds | The road, one counter, one sentence |
| Walkthrough | Committee, a talk | Scripted steps with a caption per step, play and pause |
| Bench | Specialist | All knobs, sequence view, log, matrices, raw message bytes |

Same run underneath. The switch only hides or shows panels.

## 3. Exhibits

Kept = already in the lab. Engine = needs only new setup on the current
engine. Geometry = needs a new road shape or actor type. Slow path = no road;
ledger and wallet views.

| # | Exhibit | Question it answers | Speaks to | Work |
|---|---|---|---|---|
| E1 | First contact | What does it cost to trust a stranger, and what after? | #27 | Kept |
| E2 | Attack bench | What happens to a forged, changed, replayed or relayed message? | #64, rogue traces | Kept |
| E3 | Revocation clock | How long does a revoked vehicle stay trusted? | #46, #65, #69 | Engine |
| E4 | Two signatures | What does carrying both identities cost? | X4 dual-stack sweep | Engine |
| E5 | Who is following me | What can an eavesdropper link across a rotation? | pseudonym rotation | Engine |
| E6 | Platoon join | Can a truck join a platoon inside a 10 ms budget? | C1, #63 | Geometry |
| E7 | Hard brake | Does every follower verify the warning in time? | C2, #63 | Geometry |
| E8 | Signal you can trust | Is the traffic light's message really from the light? | C3, #44, #48 | Geometry |
| E9 | Green wave | Does only a real ambulance get priority? | C4, #66 | Geometry |
| E10 | Ramp merge | Does a vehicle yield only to a verified request? | C5 | Geometry |
| E11 | Rush hour | Does it hold on a 5 by 5 grid under a replay flood? | C6, #67 | Geometry |
| E12 | A vehicle's life | Who may write what about a vehicle, and what does it cost? | MOBI registry, gas rows | Slow path |
| E13 | Toll lane | What changes at a toll gantry with a credential? | X1 toll corridor | Slow path |
| E14 | Play the record | What did the real harness actually do? | any committed trace | Trace mode |

E14 is different in kind. It loads a `cvin-v2v-trace/1` file and plays it
through the lab's views. Numbers on screen are then results of record, not
browser numbers, and the page says which.

## 4. What each exhibit must carry

1. **Question**: one sentence, shown as the title.
2. **Cast**: who is on stage, and which of them signs.
3. **Script**: timed steps for Walkthrough. Example for E3: run, revoke,
   count, change the re-check interval, revoke again.
4. **The one number**: the counter the eye should land on.
5. **Record panel**: the register rows for this exhibit, with values read
   from a data file, never typed into the page.
6. **Still**: one named frame worth printing, with a provenance footer.
7. **Limit**: one line on what the browser version does not model.

## 5. Shared stage features

| Feature | Why |
|---|---|
| Exhibit picker and link per exhibit (`#e3`) | Jump straight there in a talk |
| Tour mode: next and back through scripted steps | Present without touching knobs |
| Depth switch | One page serves all three audiences |
| Still export: PNG and SVG of the current frame with caption and footer | Screenshots are how a simulation enters the thesis |
| Fixed seed | The same still can be reproduced |
| Record data file built from the register | One source of numbers |
| Paired view: two runs side by side, one knob apart | Comparison is the thesis argument |

## 6. Rules

Carried over from `LAB_PLAN.md`: the ledger lane stays empty per message,
solid means radio, dashed means local, the spray colour means rejected,
attacker or finding. Added here:

1. Browser numbers and record numbers never share a chart axis.
2. An exhibit with no register row says so. It does not borrow one.
3. A scripted step never hides a rejection or a finding. The relay
   acceptance stays visible.
4. Every still names its seed, exhibit and step.

## 7. Phases

| Phase | Delivers | Depends on |
|---|---|---|
| S1 Stage | Exhibit registry, picker, links, depth switch, tour engine, fixed seed. E1 and E2 moved onto it | none |
| S2 Engine exhibits | E3, E4, E5, each with script and record panel | S1 |
| S3 Stills | Export with footer, a shot list per exhibit, record data file | S1 |
| S4 Road scenarios | Actor types (truck, roadside unit, signal, emergency vehicle), road shapes (line, junction, ramp, grid). E6 to E11 | S1 |
| S5 Slow path | E12 wallet before and after, E13 toll lane | S1 |
| S6 Trace mode | E14, loading committed traces | S1, S3 |
| S7 Check | Every exhibit runs headless, every record value matches the register, stills regenerate identically | all |

Suggested order: S1, S2, S3, then S4 one scenario at a time starting with
E9, then S6, then S5. E9 first because it has the clearest story and the
strongest number.

## 8. Open choices for the author

1. **First audience.** Defence committee or a general reader. It sets which
   depth is the default.
2. **How many road scenarios.** All six, or the three with the clearest
   stories (E6, E8, E9).
3. **One page or several.** One page with a picker, or one page per exhibit
   sharing an engine file. One page is simpler to share. Several are easier
   to cite.
4. **Trace mode priority.** It is the only way lab visuals become results of
   record. It could move ahead of the road scenarios.

## 9. As built

| Phase | State | Where |
|---|---|---|
| S1 Stage | Done | `lab/exhibits.html`, `lab/stage.js`, `lab/engine.js` |
| S2 Engine exhibits | Done: E3, E4, E5 | `lab/exhibits.js` |
| S3 Stills and record data | Done | `lab/shots.js`, `lab/stills/`, `lab/build_lab_data.py`, `lab/record.js` |
| S4 Road scenarios | Done: E6 to E11 | `lab/exhibits.js` |
| S5 Slow path | Done: E12, E13 | `lab/exhibits.js` |
| S6 Trace mode | Done: E14 | `lab/trace.js`, built from a committed trace |
| S7 Check | Done: 66 outcome checks across 14 tours | `node docs/visual/lab/shots.js` |

Commands:

```bash
python3 docs/visual/lab/build_lab_data.py          # rebuild record.js and trace.js
python3 docs/visual/lab/build_lab_data.py --check  # fail if either is stale
node docs/visual/lab/shots.js                      # play every tour, check it, retake stills
node docs/visual/lab/shots.js --no-shots e9        # checks only, one exhibit
```

LaTeX: `lab/stills/stills.tex` has one figure block per tour still, with
caption and label, written by the same script. CI runs
`build_lab_data.py --check`, so a changed result file fails until the record
data is rebuilt.

Stills: `lab/stills/STILLS.md` lists the 38 tour stills and 14 whole-page
captures with the caption for each. The page also has a "Save still" button
that downloads the current frame with its caption and provenance line.

The exhibits page is `lab/exhibits.html`, a separate file from the first lab
page `lab/lab.html`. Another session extended `lab.html` in parallel on
2026-12-22 (six driving scenarios and several record sections, published to
the lab's artifact link). To avoid overwriting that work, this branch leaves
`lab.html` untouched. Which page becomes the single lab is the author's call.

Differences from the plan:

1. **Paired view** is built into the exhibits that need it (E9 runs two roads
   side by side, E3 sweeps every interval, E7 and E10 have a comparison
   button). There is no general two-run view.
2. **Still export** is PNG only. No SVG export.
3. **E4** shows a cost ratio near 1 in the browser, far below the measured
   1.65 to 1.68. The browser checks certificates in native code and
   credentials in JavaScript. The exhibit says so.
4. **E9** uses a 900 m corridor with no cross traffic, so its times are not
   comparable with the thesis times. The record table carries those.
5. **Keys are random on every load.** Layout and outcomes repeat with the
   seed. Timings do not.
6. **A defect found while taking stills**: on high-density screens the road
   canvas doubled its height on every frame. Fixed in `stage.js`.

Findings the exhibits keep visible, on purpose:

- E2: a relayed fresh message is accepted.
- E3: with no re-check a revoked vehicle is trusted indefinitely.
- E5: a vehicle with one decentralized identifier is linkable by a listener.
- E11: the record table includes the two grid checks that did not pass.

## 10. Real runs (added 2026-12-22)

The CAV scenario session handed over traces of the six CAV scenarios in the
trace format of this layer (`docs/cav-scenarios/HANDOFF_VISUAL.md`). Six
exhibits now play them back in plan view.

| Exhibit | Scenario | Trace | What it shows |
|---|---|---|---|
| R1 | C1 platoon | re-check every 10, beside no re-check | join, forged platoon messages refused, revoked member refused; chart of the two arms |
| R2 | C2 hard brake | main | the warning spreading; replayed and altered copies refused |
| R3 | C3 intersection | main | signal heads, phase messages, four kinds of forged signal message refused |
| R4 | C4 priority corridor | main | three grants to the emergency vehicle; the intruder refused |
| R5 | C5 ramp merge | main | requests and answers; altered and replayed answers refused |
| R6 | C6 grid | main | first contacts when messaging starts, then cached checks |

How it works: `build_lab_data.py` cuts each trace down to `lab/cav_<key>.js`
(lane shapes, thinned positions, signal states, and per half second the
message counts, a sample of links and the forged messages). `lab/real.js`
draws it. Nothing is computed in the browser. Each data file loads only when
its exhibit is opened.

Rules kept:

- **Not results of record.** The traces are one run each on a shared host, as
  their README says. Every R exhibit and still says so, quotes no timing, and
  carries the suite's measured rows in its record table.
- **Counts must equal the trace.** `shots.js` checks sent, delivered, first
  contacts, refusals, forged messages and after-revocation counts against the
  trace totals at the end of each tour.
- **Engine untouched.** Nothing under `cv2x-testbed/cav/` is edited.

Limits: links are a sample (all refusals and role messages, up to thirty
routine ones per half second). Positions are thinned and interpolated in R4,
R5 and R6. Signal heads are one dot per approach. Only the SSI-stack file of
each run is committed, so there is no PKI side by side.

The grouped attack board from the hand-off list is
`figures/cav_attack_board.py`. It is a new script in this layer and reads the
results of record, so `viz/thesis_figures.py` and the harness scope are not
edited. Not done: changes to `replay/replay.html`; the R exhibits cover that
need.

## 11. Demonstration routes (added 2026-12-29)

This answers open choice 1 (first audience). The page keeps one default and
adds a route per audience, so the choice is made at the start of a
demonstration and not in the build.

| Route | Audience | Stops |
|---|---|---|
| `committee` | a mixed committee | E1, R4, E2, E3, E14 |
| `security` | security or cryptography examiner | E2, E3, R1, E8, E4, E5 |
| `transport` | transportation or V2X examiner | R4, R3, R2, R1, R6 |
| `systems` | distributed systems or ledger examiner | E1, E12, E13, E3, R6 |
| `limits` | a sceptic, or the limitations section | E2, E3, E5, E11, E4, R3 |

A route shows a presenter strip above the stage: the line to say, the record
rows to cite with their values, and the question to expect with its answer.
Each stop opens its exhibit at the depth that suits the audience. A route is
linkable: `exhibits.html#route-security` or `#route-security-3` for a stop.

Source: `lab/routes.json`. `build_lab_data.py` writes `lab/routes.js` and
`DEMO_GUIDE.md` from it, filling cited values from the results of record, and
refuses an unknown record key. `shots.js` walks every stop of every route.

The lines and answers are drafts in the author's voice. They state only what
the exhibits and the record tables show. The author should rehearse and edit
them in `routes.json`.

### Show mode (added 2026-12-29)

A route can be shown to a room. Show mode hides the page chrome and the
presenter's lines, enlarges the question, caption and headline number, fits
the road to the screen, and keeps the cited record values on screen. One key
(right arrow, space or a slide clicker) advances a tour step and then the
next stop. It opens on a title card with the route's stops and closes on the
route's takeaways. Other keys: `p` notes, `a` autoplay, `f` full screen.

`lab/show_record.js` records a route on autoplay. `lab/show/committee.mp4`
is the committee route, about three minutes, as a backup for a live
demonstration. It shows browser timings and single recorded runs, so it is
an illustration and not a result of record.
