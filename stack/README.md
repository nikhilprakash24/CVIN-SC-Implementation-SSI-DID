# `stack/` — run the whole implementation, end to end, under your own settings

**Author:** Nikhil Prakash (MASc, UBC ECE). **Plan:** `docs/PLAN_STACK_WALKTHROUGH.md`. **Index and map:** `docs/stack/README.md`.

This folder is the executable half of the stack walkthrough. `docs/stack/` is the written half: one dossier per
component, and the map that places every component in its layer.

| File | What |
|---|---|
| `stack.yaml` | the model: 32 components, each with its layer, the standard it implements, its code, tests, producers, result files, register rows, drawings, atlas rows and dossier |
| `make_stack_map.py` | draws `docs/stack/STACK_MAP.svg` and writes `docs/stack/README.md` from the model; `--check` fails when either is stale (run by `tools/prepush_check.sh` and CI) |
| `stages.yaml` | the stage catalogue: each stage is one command of the repository's own producers or suites, with the components it exercises, the tracked files it rewrites, and how its one-line summary is read |
| `profiles/quick.yaml`, `standard.yaml`, `full.yaml` | which stages run, in which order, with which settings |
| `run_stack.py` | the runner |
| `runs/<stamp>_<profile>/` | committed reproductions: `REPORT.md`, `run.json`, `logs/`, and the files each stage wrote |

## Prerequisites

The same as `QUICKSTART.md`, in one list:

```bash
# Node 18 or later (developed on 22) and Python 3.11 or later (3.13 here)
(cd 1_blockchain-identity && npm ci && npx hardhat compile)
(cd 5_zkp-agent-identity && npm ci)                       # snarkjs for the ZK-VIN stage
pip install -r ci/requirements-ci.txt                      # the pinned set CI uses, SUMO 1.28.0 wheels included
```

The SUMO wheels (`eclipse-sumo`, `libsumo`, `sumolib`, `traci`) are needed only by the `cav-run` stage; skip it with
`--skip cav-run` if they do not install on your platform. No external RPC, funded key or paid service is needed.

## Running

```bash
python3 stack/run_stack.py --list                                   # profiles, stages, settings
python3 stack/run_stack.py --profile quick                          # about two minutes on a four-core host
python3 stack/run_stack.py --profile standard                       # about fifteen minutes; starts one Hardhat node
python3 stack/run_stack.py --profile full                           # hours; the sizes of the results of record
python3 stack/run_stack.py --profile quick --set vehicles=100 --set duration=30 --set seed=7
python3 stack/run_stack.py --profile standard --only v2v-stats,freshness-k --set runs=10
python3 stack/run_stack.py --profile quick --skip cav-run,mobi-vid-suite
python3 stack/run_stack.py --profile quick --out /tmp/myrun       # anywhere outside the repository
```

Every setting a profile names can be overridden with `--set key=value`. A setting set to `null` drops the flag that
carries it (the `full` profile does this for `cav_duration`, so the scenario runs its own length).

| Setting | Read by | Meaning | Value in the results of record |
|---|---|---|---|
| `seed` | `hardhat-tree`, `grand-demos` (as `CVIN_SEED`), `v2v-sim`, `cav-run` | the seed for incidental randomness and for the simulation | `CVIN_SEED=1`; V2V seeds 1 to 30; CAV seeds 1 to 30 |
| `vehicles`, `duration` | `v2v-sim`, `v2v-stats` | vehicles in the simulation; simulated seconds per run | 50 vehicles; 30 s per run (#27) |
| `runs`, `boot` | `v2v-stats`, `infra-stats` | seeded runs; bootstrap resamples for the interval of the median | 30 runs; 10,000 resamples |
| `fk_n`, `fk_ks` | `freshness-k` | verifies per k; the list of k | 250; `1,5,25,inf` (#32) |
| `cav_scenario`, `cav_arm`, `cav_duration` | `cav-run` | one of `c1_platoon` … `c6_grid`; the arm (`main` or a scenario's other arms); SUMO seconds | the atlas's 15 arms at full length |
| `rpc_port` | the chain the runner starts | the port of the Hardhat node for the chain-backed stages | 8545 (the experiments) or 8548 (CI) |
| `did` | `did-resolve` | the DID to resolve | — |

## What a run does and does not do

- It calls the repository's own scripts and suites; it adds no measurement code of its own. A stage's output and
  result files are kept under the run folder.
- Three stages rewrite tracked files (the L1 report, the nine-standard gas table, the infrastructure statistics). The
  runner compares the rewritten file with the committed one, cell by cell for JSON, writes the verdict in the report
  (*identical in every cell* or *MOVED*), and restores the committed file. Note and stamp texts are counted apart:
  a note may quote a figure the register declares as a range, and a stamp changes with every run. Pass
  `--keep-results` to leave the rewritten files in place (then the tree is dirty and `git diff` shows exactly what moved).
- It never writes under `docs/`, never adds a register row, and never promotes a result. A run report is a
  reproduction with its own environment header (plan, decision ST-1). A reproduction that disagrees with a result of
  record in a gas cell is a finding for `docs/DEFECT_LOG.md`.
- Latency figures in a run are of that host and that run. They are compared with other figures of the same run, not
  across runs or hosts (`docs/STYLE_AND_RIGOUR_GUIDE.md` rule 1.1.7).

## Adding a stage or a component

A stage is a block in `stages.yaml`: `id`, `title`, `components`, `cwd`, `cmd` (a list; `{setting}` placeholders;
`{out}` is the stage's folder; `{rpc_url}` the chain), `timeout_s`, optional `needs_chain`, `env`, `seeded`,
`touches` with `touches_ignore_keys`, `summary_regex` (named groups) or `summary_json` (dotted paths into a file the
stage wrote). Add the stage id to a profile. A component is a block in `stack.yaml`; every path it names must exist,
or `make_stack_map.py` refuses to build. Then regenerate the map and index and commit them with the model.
