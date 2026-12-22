# Presenting through the lab: exhibits plan

The lab today shows one thing: vehicles on a loop, first contact against
cached checks, five attacks. This plan turns it into a stage that can present
each part of the thesis in turn, at three depths, and hand back stills for
the written document.

Status: plan only. Nothing here is built. Built items are in `LAB_PLAN.md`.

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
