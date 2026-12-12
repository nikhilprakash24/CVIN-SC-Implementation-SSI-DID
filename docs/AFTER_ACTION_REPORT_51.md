# After-Action Report 51 — The Stack Walkthrough, Phase 1

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-12, before any build work. **Closed:** see section 6.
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
| P1-0 | plan and this report committed first | committed before any build file | see execution log |
| P1-1 | `stack/stack.yaml`: 32 components, fields per plan §1 | every component has layer, code, dossier path; every path exists | |
| P1-2 | `stack/make_stack_map.py` → `docs/stack/STACK_MAP.svg`, `docs/stack/README.md`; `--check` | `--check` exits 0 after a build and 1 after a probe edit | |
| P1-3 | `stack/run_stack.py`, profiles `quick`, `standard`; `stack/README.md` | `quick` exits 0 here; tracked files unchanged after the run | |
| P1-4 | one `quick` run committed under `stack/runs/` | report lists every stage with rc, seconds, summary, and the determinism verdicts | |
| P1-5 | `docs/stack/TEMPLATE.md`; exemplar dossier W-14 | ten sections; every number carries a register row; stale-figure check clean | |
| P1-6 | map check in `tools/prepush_check.sh` and `.github/workflows/test-contracts.yml`; history glob for `stack/runs/` | `tools/prepush_check.sh` exits 0 | |
| P1-7 | this report closed; push | | |

## 4. Execution log

- 2026-12-12 — opened; plan Rev A and this report committed first.

## 5. Decisions taken in this pass

- The component prefix is `W-` (collides with nothing). Layer numbers are the atlas's (plan ST-4 default).
- Runner reports are reproductions, never results of record (plan ST-1 default); the run folder is a history glob.

## 6. Close

Open.
