# After-Action Report 51 — The Stack Walkthrough, Phase 1

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-12, before any build work. **Closed:** 2026-12-12 (phase 1 done; the author asked to stop and come back before phase 2).
**Brief (the author):** show the entire stack running and simulating; explain every part at every layer, centred on a
visual of our stack with identifiers leading to the write-ups; for each part its security, need, choice, the
consequences of a standard build, our build against the standard, detail, runs, and how to run it with other
settings. Plan, then Phase 1, then stop.
**Plan:** `docs/PLAN_STACK_WALKTHROUGH.md` (Rev A), written and committed before this report's first step.

## 1. Orientation (read-only, before the plan)

- Trunk `c07c489` (merge of PR #22 and PR #35; report 50 closed). Work branch `claude/amazing-ride-gamh4u`.
- Toolchain here: Node v22.23.5, Python 3.13.18; `npm ci` in `1_blockchain-identity` (1,080 packages) and in
  `5_zkp-agent-identity` (96); the pinned Python set and the SUMO 1.28.0 wheels installed; contracts compiled.
- Trial runs to size the stages, disclosed as trials (guide rule 1.2.9; none is a result): whole Hardhat tree 564
  passing in 17 s; VC suite 118 passed; compliance checker 94.3 %; use cases 12/12; ZK-VIN prove-and-verify script
  green; one C2 CAV run of 10 s and one 5 s V2V simulation each under 2 s. The Hardhat run rewrote
  `sandbox/grand/report/L1-asymmetry.{json,md}` (the L1 tests write the report); both restored from HEAD.
- Finding for the runner's design: three stages rewrite tracked files (the L1 report, the nine-standard benchmark,
  the compliance checker's JSON export). The runner snapshots, compares and restores them (plan principle 2).

## 2. Relation to other work (guide rule 1.3.6)

Builds on the trunk after PR #35. Adds `stack/` and `docs/stack/`, one plan, this report, one history glob in
`docs/testing/stale_numbers.yaml`, one check in `tools/prepush_check.sh` and CI. Edits no contract, script, test,
result file or thesis chapter. Reuses `docs/blueprints/data.py` for any measured value drawn on the map.

## 3. Steps and gates

| Step | What | Gate | Result |
|---|---|---|---|
| P1-0 | plan and this report committed first | committed before any build file | done (`bbcabd1`) |
| P1-1 | `stack/stack.yaml`: 32 components, fields per plan §1 | every component has layer, code, dossier path; every path exists | done; the generator refuses to build on a missing path (probed) |
| P1-2 | `stack/make_stack_map.py` → `docs/stack/STACK_MAP.svg`, `docs/stack/README.md`; `--check` | `--check` exits 0 after a build and 1 after a probe edit | done; probed twice (tampered index: exit 1; missing model path: exit 1); map rendered and inspected at full size |
| P1-3 | `stack/run_stack.py`, profiles `quick`, `standard` (and `full`); `stack/README.md` | `quick` exits 0 here; tracked files unchanged after the run | done; `git status` clean after the run but for the run folder |
| P1-4 | one `quick` run committed under `stack/runs/` | report lists every stage with rc, seconds, summary, and the determinism verdicts | done: `stack/runs/2026-12-12T09-09-10Z_quick/`, 13 of 13 stages ok, from the clean tree at `04a7af8` |
| P1-5 | `docs/stack/TEMPLATE.md`; exemplar dossier W-14 | ten sections; every number carries a register row; stale-figure check clean | done; `check_docs_numbers.py`: 0 stale in 287 files (35 pending items are the known thesis-freeze ones) |
| P1-6 | map check in `tools/prepush_check.sh` and `.github/workflows/test-contracts.yml`; history glob for `stack/runs/` | `tools/prepush_check.sh` exits 0 | done; PREPUSH OK (after `git fetch --unshallow`: the stamp-coverage check needs full history, as CI's `fetch-depth: 0` already provides) |
| P1-7 | this report closed; push | | done |

## 4. Execution log

- 2026-12-12 — opened; plan Rev A and this report committed first (`bbcabd1`).
- 2026-12-12 — model, map generator, runner, profiles, template, W-14 dossier, guard hooks committed (`04a7af8`).
  Before the commit, two trial runs of the runner (disclosed as trials): the first marked `hardhat-tree` and
  `gas-benchmark` as failed because the leaf-by-leaf comparison counted a timestamp and two note texts as moved
  cells; the comparison was then made to count note and stamp leaves apart from cells (section 5, finding 2).
- 2026-12-12 — reproduction of record for this phase from the clean tree at `04a7af8`: profile `quick`, 13 of 13 stages
  ok, 45 s of stage time. Committed under `stack/runs/`.
- 2026-12-12 — `tools/prepush_check.sh` PREPUSH OK; this report closed; pushed.

## 4a. What the reproduction showed

| Stage | This host | Against the record |
|---|---|---|
| `hardhat-tree` | 564 passing, 34 pending | `L1-asymmetry.json`: identical in all 636 cells; one demo note's `claimId` text differs (a hash of an unseeded input inside a note, not a cell) |
| `gas-benchmark` | the ten create cells as committed | `gas_benchmark.json`: identical in all 122 gas cells; the `attestEvent` figure quoted inside one note text read 222,082 against the committed 222,070, inside the 222,058–222,082 range register #28 declares for that path (calldata zero bytes) |
| `compliance` | 94.3 % | equals #4 |
| `mobi-vid-suite`, `vc-suite`, `use-cases`, `zk-tests`, `zk-prove` | 43, 118, 12/12, 49, 10 PASS lines | all green |
| `v2v-sim` (20 vehicles, 10 s) | SSI warm median 0.197 ms on this host; 7 failures = the 7 injected attacks | the figure is of this host and this size; #27 is 50 vehicles × 30 runs × 30 s on another build |
| `cav-run` (C2, 20 s) | 11 vehicles, 5,354 of 5,354 SSI safety messages accepted | a wiring check, not a statistic |

## 5. Decisions taken in this pass, and findings

- The component prefix is `W-` (collides with nothing). Layer numbers are the atlas's (plan ST-4 default).
- Runner reports are reproductions, never results of record (plan ST-1 default); the run folder is a history glob.
- Finding 1 (process): the clone a cloud session starts from is shallow, so `check_stamps.py --check-coverage` cannot
  see the stamp-only commits and the pre-push guard fails until `git fetch --unshallow`. CI is unaffected
  (`fetch-depth: 0`). Worth one line in the guard's message; not done in this pass.
- Finding 2 (reporting): two generated result files carry run-dependent text that is not a measured cell: the L1
  report's demo note quotes a `claimId` of an unseeded input, and the nine-standard benchmark's MOBI note quotes the
  unseeded `attestEvent` gas (inside #28's declared range). Neither is a defect of a result of record (CI compares
  `gasUsed` cells only, and #28 declares the range); both would make a byte-for-byte comparison fail, which is why the
  runner compares cells and counts note and stamp texts apart. If the author wants the files byte-reproducible, the
  two notes need the seeded fixture (WM-2 B1) or the figure removed from the note; recorded here, not in the defect log.
- Not done, on purpose: no register row (nothing new is measured), no change under `docs/thesis/`, no change to any
  producer, scenario or network.

## 6. Close

Phase 1 is done and the author asked to come back before phase 2. Verified state at the close:

- branch `claude/amazing-ride-gamh4u`, three commits after the trunk `c07c489`; pushed;
- `python3 stack/make_stack_map.py --check`, `tools/prepush_check.sh`: clean;
- `python3 stack/run_stack.py --profile quick`: 13 of 13 on this host, report committed;
- dossiers: 1 of 32 (W-14); the index names the phase of each of the other 31.

To resume: read `docs/PLAN_STACK_WALKTHROUGH.md` §5, choose phase 2, 3 or 4 (any order), open after-action report 52
first, and write each dossier from `docs/stack/TEMPLATE.md` against W-14 as the exemplar. Decisions ST-1 to ST-5 keep
their defaults until the author says otherwise.
