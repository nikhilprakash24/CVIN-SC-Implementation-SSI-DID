# Traces of the CAV scenarios

Written by `cv2x-testbed/cav/trace_export.py` in the visual layer's format, `cvin-v2v-trace/1`
(`docs/visual/TRACE_SCHEMA.md`), with the additive fields listed in `docs/cav-scenarios/HANDOFF_VISUAL.md` §3.

| File | Scenario | Arm |
|---|---|---|
| `c1_platoon__main__seed1__ssi.jsonl.gz` | C1 platoon | main: no re-check, so the revoked member stays accepted (H-6) |
| `c1_platoon__k10__seed1__ssi.jsonl.gz` | C1 platoon | re-check every 10 messages (decision CAV-4) |
| `c2_eebl__main__seed1__ssi.jsonl.gz` | C2 hard-braking warning | main |
| `c3_intersection__main__seed1__ssi.jsonl.gz` | C3 signalised intersection | main |
| `c4_preemption__main__seed1__ssi.jsonl.gz` | C4 signal preemption | main |
| `c5_merge__main__seed1__ssi.jsonl.gz` | C5 on-ramp merge | main |
| `c6_grid__main__seed1__ssi.jsonl.gz` | C6 congested grid | main |

**These are illustrations, not results of record.** Each is one run on a shared host. Quote no latency from them.
The suite's results are in `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`.

Only the SSI-stack file of each run is committed (decision S-c: commit what a figure needs). The same command
writes the PKI-stack file of the same run beside it:

```bash
cd cv2x-testbed
python3 cav/trace_export.py --all --out-dir cav/traces                         # main arm of all six, seed 1
python3 cav/trace_export.py c1_platoon main 1 --refresh 10 --out-dir cav/traces  # C1 with a re-check every 10
python3 cav/trace_export.py c4_preemption accept_all 1 --out-dir /tmp/x          # any arm of cav/registry.py
```

A regenerated file has the same events and counts and different timings. The driver fixes `PYTHONHASHSEED=0`
and writes it in the header: the engine's message counts depend on Python's string-hash seed as well as on the
seed (`docs/AFTER_ACTION_REPORT_54.md` §4).
