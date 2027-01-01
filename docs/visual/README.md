# docs/visual — the simulation, shown

| What | Where |
|---|---|
| The plan: what we can do, what would be awesome, shot list, style, image prompts | `VISUAL_PLAN.md` |
| Phases with copy-paste prompts to run one at a time | `VISUAL_PHASES_PROMPTS.md` |
| Trace format (additive to the trunk's cvin-v2v-trace/1) | `TRACE_SCHEMA.md` |
| Captions, commands and claims per figure | `FIGURES.md` |
| How this relates to other sessions' visual work | `VISUAL_PLAN.md` §9 |
| Reference traces (mock mobility 30 v / 30 s; real SUMO 60 s) | `traces/` |
| Figures F1–F6 per trace, replay screenshot, SUMO contact sheet | `figures/` |
| SUMO-GUI frames captured headless (1600×900, every 5 s) | `sumo_frames/` |
| Live in-browser run with real signatures and attacks (plan: `LAB_PLAN.md`) | `lab/lab.html` |
| Lab exhibits: 14 runnable exhibits, three depths, tours (plan and as-built: `LAB_EXHIBITS_PLAN.md`) | `lab/exhibits.html` |
| Real runs: six CAV scenarios played back from SUMO traces (R1 to R6 on the exhibits page) | `lab/real.js`, `lab/cav_*.js` |
| Attack board for the six CAV scenarios, grouped, from the results of record | `figures/cav_attack_board.py`, `figures/cav/` |
| Demonstration guide: five routes through the lab for professors, with lines to say, rows to cite and questions to expect | `DEMO_GUIDE.md`, `lab/routes.json`, `lab/exhibits.html#route-committee` |
| Show mode for a room (key `s` on the exhibits page) and a recorded backup of the committee route | `lab/demo.js`, `lab/show_record.js`, `lab/show/committee.mp4` |
| Printed handout per demonstration route, for the audience | `lab/make_handout.js`, `lab/show/handout_<route>.pdf` |
| Stills from every exhibit, with captions | `lab/stills/STILLS.md` |
| One command: harness, figures, replay | `run_visual.sh` |
| Interactive replay viewer (open, pick a trace from `traces/`) | `replay/replay.html` |

Regenerate everything:

```bash
cd cv2x-testbed/sumo
python3 sumo_identity_integration.py --simulate --duration 30 --vehicles 30 --seed 42 \
    --results /tmp/v2v.json --trace ../../docs/visual/traces/sim_50v_20s_seed6.jsonl.gz
python3 viz/thesis_figures.py ../../docs/visual/traces/sim_50v_20s_seed6.jsonl.gz --t 0 15 --focus veh_001
```

## Interaction lab

`lab-site/` is the source of the public interaction lab: six scenarios, eight
self-checking experiments, fourteen exhibits, recorded results and a guide.
See `lab-site/README.md`.
