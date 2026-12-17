# Stamp Inventory — results of record

**Generated** by `docs/testing/check_stamps.py`. A stamp = date, commit, producing-code cleanliness, toolchain. Columns *code* and *any* are both "dirty" (True = not clean): *code* covers the producing code only (what a run of record requires, guide rule 1.1.6); *any* covers every file, so False there implies clean code and True says nothing. *inert*: the code flag's source at that commit could not detect a change (after-action report 11); such a stamp is vouched for by *any* or by the hand check in the claim register. Rows without a complete stamp carry a class: *stamp producer* (the work list), *history* (a diff of two runs, exempt), *single run* (not a result of record). *code changed since*: whether the producing code of the result's family differs between the stamped commit and HEAD (yes = the result describes code the trunk no longer has; re-run or disclose).

**Scope** (WM-2 step A1, N-21): 237 tracked result JSON files outside the lineage copies (docs/prior-survey/, docs/review02/, _research-copies/, sandbox/options/, docs/figures/). aggregated run directory: 64; covered by meta.json: 13; derived: 16; external tool output: 84; history: 4; own row: 56; uncovered: 0.

51 of 58 individually listed result files carry a complete stamp.

| File | date | commit | dirty (code) | dirty (any) | code changed since | toolchain | class |
|---|---|---|---|---|---|---|---|
| `4_comparison-framework/results/gas_benchmark.json` | 2026-10-31T03:26:55.992Z | 291a801 | False | False | yes | 0.8.24 |  |
| `4_comparison-framework/results/gas_benchmark_stats.json` | 2026-10-31T03:28:26.449Z | 291a801 | False | True | yes | 0.8.24 |  |
| `4_comparison-framework/results/gas_moved_by_defect_fixes_2026-10-04.json` | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING | history: a diff between two runs of record, each stamped or registered; not a measurement |
| `4_comparison-framework/results/gas_moved_by_defect_fixes_2026-10-04_pass06.json` | 2026-10-04 | a764387 (results of reco | MISSING | MISSING | MISSING | M1: solc 0.8.24, optimiz | history: same |
| `4_comparison-framework/results/gas_moved_by_merge_2026-10-06.json` | 2026-10-06 | MISSING | MISSING | MISSING | MISSING | M1: solc 0.8.24, optimiz | history: same |
| `4_comparison-framework/results/infrastructure_gas.json` | 2026-11-30T00:12:30.281Z | db9e00a | False | False | yes | 0.8.24 |  |
| `4_comparison-framework/results/infrastructure_gas_run1.json` | 2026-10-09T06:08:42.697Z | f1f9e37 | False | True | yes | 0.8.24 |  |
| `4_comparison-framework/results/mobi_vid_backends.json` | 2026-10-31T03:29:38.981Z | 291a801 | False | True | yes | 0.8.24 | hand check: AAR-11 R3: tree clean at 02:27:39 (gas_benchmark), outputs-only commit d54178e |
| `4_comparison-framework/results/pseudonym_pool.json` | 2026-11-30T00:12:37.207Z | db9e00a | False | True | yes | 2.28.6 |  |
| `4_comparison-framework/results/scaling_lifetime.json` | 2026-10-31T03:29:36.566Z | 291a801 | False | True | yes | 0.8.24 | hand check: same |
| `4_comparison-framework/results/scaling_marginal.json` | 2026-10-31T03:29:36.524Z | 291a801 | False | True | yes | 0.8.24 | hand check: same |
| `4_comparison-framework/results/scaling_verify.json` | 2026-10-04T09:22:18+00:0 | d78e344a79705286bf7572a0 | False | False | yes | 3.11.15 |  |
| `4_comparison-framework/results/sensitivity.json` | 2026-07-24T03:18:28.250Z | MISSING | MISSING | MISSING | MISSING | 0.8.24 | stamp producer: no producer in the tree (optimizer sweep, July run); WM-2 A3 gap, pass 31 |
| `4_comparison-framework/results/w3c_compliance.json` | 2026-12-03T12:29:44.1157 | 997cdddb8246b29958c9c9ea | False (inert) | MISSING | yes | 3.13.18 |  |
| `4_comparison-framework/security-analysis/results/attack_results.json` | 2026-11-30T00:12:40.044Z | db9e00a | False | True | yes | 0.8.24 |  |
| `4_comparison-framework/security-analysis/results/onchain_security.json` | 2026-11-30T00:12:42.666Z | db9e00a | False | True | yes | 0.8.24 | hand check: same |
| `4_comparison-framework/security-analysis/results/security_matrix.json` | 2026-11-30T00:12:42Z | db9e00a75f86e2777bc8e732 | False (inert) | MISSING | yes | 3.13.18 |  |
| `cv2x-testbed/results/freshness_k.json` | 2026-10-23T00:45:05+00:0 | f1f3596 | False (from any) | False | no (comment-only) | 0.8.20+commit.a1b79de6 |  |
| `cv2x-testbed/results/freshness_k_probe.json` | 2026-10-23T00:45:47+00:0 | f1f3596 | False (inert) | True | no (comment-only) | 0.8.20+commit.a1b79de6 |  |
| `cv2x-testbed/results/freshness_k_probe_fullref.json` | 2026-10-23T00:45:24+00:0 | f1f3596 | False (inert) | True | no (comment-only) | 0.8.20+commit.a1b79de6 |  |
| `cv2x-testbed/results/freshness_k_probe_fullref_r2.json` | 2026-10-23T00:46:25+00:0 | f1f3596 | False (inert) | True | no (comment-only) | 0.8.20+commit.a1b79de6 |  |
| `cv2x-testbed/results/freshness_k_probe_r2.json` | 2026-10-23T00:46:06+00:0 | f1f3596 | False (inert) | True | no (comment-only) | 0.8.20+commit.a1b79de6 |  |
| `cv2x-testbed/results/freshness_k_samehost.json` | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING | derived: summary of the 12 stamped same-host replicates in freshness_k_samehost/ (#55, clone lineage #42); all_git_clean recorded |
| `cv2x-testbed/results/lifecycle_parity.json` | 2026-10-22T22:58:49+00:0 | 2051159 | False (inert) | True | no (comment-only) | 0.8.20+commit.a1b79de6 |  |
| `cv2x-testbed/results/pki_vs_erc1056.json` | 2026-10-22T23:58:19+00:0 | 0b39570 | False (from any) | False | no (comment-only) | 0.8.20+commit.a1b79de6 |  |
| `cv2x-testbed/results/x1_toll_corridor.json` | 2026-12-12T09:23:22+00:0 | 4ad46a30ba236b9085aa70b9 | False (inert) | MISSING | no | 3.13.18 |  |
| `cv2x-testbed/sumo/results/infrastructure_revocation.json` | 2026-10-23T00:13:18+00:0 | 0b395705838af3554d0f33ea | False | True | yes | 3.13.16 |  |
| `cv2x-testbed/sumo/results/infrastructure_stats.json` | 2026-10-23T00:07:06+00:0 | 0b395705838af3554d0f33ea | False | True | yes | 3.13.16 |  |
| `cv2x-testbed/sumo/results/v2v_latency.json` | 2026-10-23T00:43:21.5170 | MISSING | MISSING | MISSING | MISSING | MISSING | single run: default output of one harness run; the results of record are v2v_latency_stats.json |
| `cv2x-testbed/sumo/results/v2v_latency_stats.json` | 2026-10-23T00:37:55+00:0 | 0b395705838af3554d0f33ea | False | True | yes | 3.13.16 |  |
| `cv2x-testbed/sumo/results/dual_stack/dual_stack_sweep.json` | 2026-11-30T12:19:34+00:0 | 7dcacc5d18eb44f062018519 | False (inert) | MISSING | no | 3.13.18 |  |
| `4_comparison-framework/cost-model/results/cost_model.json` | 2026-12-11T10:48:45+00:0 | 0610d68d4b07423ba5b2acc9 | False (inert) | MISSING | no | 3.13.18 |  |
| `1_blockchain-identity/results/metrics/latest/meta.json` | 2026-10-31T03:29:44.320Z | 291a801dad98a05144f37d92 | False | True | yes | 0.8.24 |  |
| `1_blockchain-identity/results/metrics-rpc/latest/meta.json` | 2026-11-30T00:12:52.065Z | db9e00a75f86e2777bc8e732 | False | True | yes | 0.8.24 |  |
| `5_zkp-agent-identity/results/attacks.json` | 2026-10-15T05:15:04+00:0 | 978988e | False | False | MISSING | 3.13.16 |  |
| `5_zkp-agent-identity/results/gas_zk.json` | 2026-11-30T11:56:48.088Z | 6f5f18c | False | False | MISSING | 2.28.6 |  |
| `5_zkp-agent-identity/results/learning_curve.json` | MISSING | MISSING | MISSING | MISSING | MISSING | simulation, seeded; held | derived: written by attacks/train_responder.py; deterministic, reproduced byte for byte by bench/run_all.sh before each run of record (AAR 19) |
| `5_zkp-agent-identity/results/manual_burden.json` | 2026-10-15T05:32:58+00:0 | e780d40 | False | False | MISSING | 3.13.16 |  |
| `5_zkp-agent-identity/results/sigma_bench.json` | 2026-10-15T05:15:14+00:0 | 978988e | False | True | MISSING | 3.13.16 |  |
| `5_zkp-agent-identity/results/vin_bruteforce.json` | 2026-10-15T05:15:22+00:0 | 978988e | False | True | MISSING | 3.13.16 |  |
| `5_zkp-agent-identity/results/zkvin_bench.json` | 2026-10-15T05:15:11.485Z | 978988e | False | True | MISSING | v22.22.0 |  |
| `cv2x-testbed/cav/results/c1_platoon__main.json` | 2026-12-03T01:02:26+00:0 | 7329c84adac407e9d4962244 | False | False | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c1_platoon__refresh_k1.json` | 2026-12-03T01:43:49+00:0 | 7e6fed76e705c430361ea057 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c1_platoon__refresh_k30.json` | 2026-12-03T01:21:42+00:0 | 7e6fed76e705c430361ea057 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c2_eebl__main.json` | 2026-11-30T12:37:18+00:0 | c669c07aa18bf7a31a653b6c | False | False | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c3_intersection__main.json` | 2026-11-30T12:43:35+00:0 | 8d2cb9c59a7c32fe8198f135 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c4_preemption__accept_all.json` | 2026-12-03T04:30:54+00:0 | cc5d40ed320fb847d0784852 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c4_preemption__main.json` | 2026-12-03T03:38:01+00:0 | fdfbd2079390472594c026bd | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c4_preemption__no_preemption.json` | 2026-12-03T04:20:04+00:0 | cc5d40ed320fb847d0784852 | False | False | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c4_preemption__revocation_k5.json` | 2026-12-03T04:55:37+00:0 | cc5d40ed320fb847d0784852 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c4_preemption__revocation_kinf.json` | 2026-12-03T04:42:48+00:0 | cc5d40ed320fb847d0784852 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c5_merge__main.json` | 2026-11-30T13:24:18+00:0 | 8d2cb9c59a7c32fe8198f135 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c5_merge__no_cooperation.json` | 2026-12-03T05:12:19+00:0 | cc5d40ed320fb847d0784852 | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c6_grid__flood.json` | 2026-12-03T03:13:06+00:0 | fdfbd2079390472594c026bd | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c6_grid__main.json` | 2026-12-03T02:19:53+00:0 | fdfbd2079390472594c026bd | False | False | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results/c6_grid__refresh_k10.json` | 2026-12-03T02:45:41+00:0 | fdfbd2079390472594c026bd | False | True | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results_h6/h6_retest.json` | 2026-12-03T12:28:28+00:0 | de48aff7f4ad6db3fc38e027 | False | False | yes | 3.13.18 |  |
| `cv2x-testbed/cav/results_k/recheck_sweep.json` | 2026-12-11T14:22:54+00:0 | 4678a785347a4a3725c480de | False | False | yes | 3.13.18 |  |

## Run directories (one row each)

| Files | What | runs | complete stamps | commits | dirty (code) | dirty (any) | code changed since |
|---|---|---|---|---|---|---|---|
| `4_comparison-framework/results/infrastructure_gas_runs/run_*.json` | I4 repeated 30 times (#47) | 30 | 30 | db9e00a | False | True | yes |
| `4_comparison-framework/results/scaling_verify_repeats/*.json` | scaling-verify repeats (#26) | 16 | 8 | 38909df33fe1, d78e344a7970, f1c2399057f3, fd25d0529c6e | False (from any), None | False, None, True | None, yes |
| `cv2x-testbed/results/freshness_k_c3/c3_*.json` | WM-2 C3: #32 and #37 configurations on one host, 2 replicates each (#52) | 6 | 6 | 8216507, f660402 | False (from any) | False | yes |
| `cv2x-testbed/results/freshness_k_samehost/r*_full.json` | same-host freshness-k, full-refresh replicates (#55) | 6 | 6 | 3100e2a, 331d55c, 364ad1e, 9ede056, b151082, b3d3f65 | False (from any) | False | yes |
| `cv2x-testbed/results/freshness_k_samehost/r*_probe.json` | same-host freshness-k, probe-refresh replicates (#55) | 6 | 6 | 0cf6c3a, 676db30, 7a836dd, 7f41781, a7baac0, e3284ee | False (from any) | False | yes |

## Covered without an own stamp

| Files | Class | Why |
|---|---|---|
| `1_blockchain-identity/results/metrics/latest/*.json` | covered by meta.json | harness run of record; its meta.json carries the stamp |
| `1_blockchain-identity/results/metrics-rpc/latest/*.json` | covered by meta.json | HTTP-RPC run; its meta.json carries the stamp |
| `4_comparison-framework/results/infrastructure_gas_runs/summary.json` | derived | summary of the 30 stamped runs |
| `cv2x-testbed/sumo/results/figures/*.json` | derived | down-sampled trace for the dashboard |
| `cv2x-testbed/cav/results/verdicts.json` | derived | hypothesis statistics computed from the stamped CAV runs by docs/cav-scenarios/make_atlas.py |
| `cv2x-testbed/cav/results/session1/*.json` | history | first-session runs of two CAV main arms, re-run beside their comparison arms (pre-registration amendment A1) |
| `cv2x-testbed/results/archive-2026-10-03/*.json` | history | archived pre-merge results |
| `cv2x-testbed/results/freshness_k_c3/manifest.json` | derived | order, commits and sha256 of the six C3 runs (report 19) |
| `cv2x-testbed/results/freshness_k_samehost/*.load.json` | derived | host-load log beside each stamped same-host replicate (#55) |
| `docs/conformance/reports/**/*.json` | external tool output | jest reports of the W3C DID test suite, dated by directory (#24) |
| `docs/conformance/reports/*.json` | external tool output | W3C DID test-suite run summaries, dated by file name (#24) |
