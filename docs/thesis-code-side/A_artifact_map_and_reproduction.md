# Appendix A — Artifact map and reproduction

Paths are relative to the repository root. Every command runs from a clean checkout after `npm ci` in
`1_blockchain-identity/` and `pip install -r requirements.txt` in `cv2x-testbed/`.

## A.1 Where each result comes from

| Result (chapter section) | Script | Result file | Register |
|---|---|---|---|
| Gas per operation, 9 standards (§5.2.1) | `1_blockchain-identity/scripts/benchmark_gas.js` | `4_comparison-framework/results/gas_comparison.csv`, `gas_benchmark.json` | #25 |
| Harness L1 crud, L2 lifecycle, L3 reads, L6 scale (§5.2.2–5.2.3, §5.7) | `1_blockchain-identity/benchmarks/` (`npm run metrics`) | `1_blockchain-identity/results/metrics/latest/` (`crud.json`, `tables/*.md`, `meta.json`) | #29–#31, #34–#36, #39, #49–#51 |
| MOBI VID backend sweep (§5.3) | `scripts/mobi_vid_backend_sweep.js` | `4_comparison-framework/results/mobi_vid_backends.json` | — |
| Scaling: marginal, lifetime, verify (§5.7) | `scripts/benchmark_scaling.js`; `cv2x-testbed/sumo/run_verify_scaling.py` | `4_comparison-framework/results/scaling_*.json` | #26 |
| V2V campaign (§5.4.1) | `cv2x-testbed/sumo/run_v2v_stats.py` | `cv2x-testbed/results/v2v_stats*.json` | #27 |
| Freshness-k (§5.4.2) | `cv2x-testbed/scripts/experiment_freshness.py` | `cv2x-testbed/results/freshness_*.md` | #32, #37, #52, #55 |
| PKI vs ERC-1056 through the provider interface (§5.4.2) | `cv2x-testbed/scripts/experiment_pki_vs_erc1056.py` | `cv2x-testbed/results/pki_vs_erc1056.md` | #21, #22, #23 |
| Infrastructure I1–I5 (§5.4.3) | `cv2x-testbed/sumo/infrastructure_layer.py`, `run_infra_stats.py` | `cv2x-testbed/results/infra_*.json`; `4_comparison-framework/results/infrastructure_gas.json` | #44–#48 |
| CAV scenario suite (§5.4.4) | `cv2x-testbed/cav/run_cav_stats.py`, `h6_retest.py`; `docs/cav-scenarios/make_atlas.py` | `cv2x-testbed/cav/results/*.json`, `results_h6/h6_retest.json`; `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` | #63–#68 |
| W3C checker (§5.5) | `cv2x-testbed/scripts/w3c_compliance_checker.py` | `cv2x-testbed/results/w3c_compliance.json` | #4 (#5 superseded) |
| External DID test suite (§5.5) | `docs/conformance/W3C_DID_TEST_SUITE.md` §8 | same | #24 |
| Security suite (§5.6.1) | `test/L2-identity-system/security/securityScenarios.test.js`, `attackHarness.js`; `scripts/security_scenarios.js` | `security-analysis/results/security_matrix.json` | #28 |
| attestEvent fix (§5.6.3) | `test/L2-identity-system/per-option/mobi/*` | register note | #28, D54 |
| Pseudonym pool (§5.6.4) | `scripts/experiment_pseudonym_pool.js` | `4_comparison-framework/results/pseudonym_pool.json` | #38 |
| Lifecycle parity M4 (§5.3) | `cv2x-testbed/scripts/experiment_lifecycle_parity.py` | `cv2x-testbed/results/lifecycle_parity.md` | #33 |
| Basic digital-identity set (§5.8) | harness, basic-set run | `results/metrics/latest/tables/basic_set.md` | #53, #54 |
| ZK tier (§5.9) | `5_zkp-agent-identity/bench/*`, `attacks/*` | `5_zkp-agent-identity/results/{zkvin_bench,gas_zk,sigma_bench,vin_bruteforce,attacks,manual_burden}.json` | #56–#62 |
| Union, mechanism matrix, demos (§6.3) | `sandbox/grand/run.py all` | `sandbox/grand/report/{GRAND_REPORT,asymmetry,L1-asymmetry,demos}.md` | — |
| Test totals (§5.10) | `npx hardhat test`; `pytest` | `sandbox/grand/report/GRAND_REPORT.md` | — |

## A.2 Commands

```
# contracts, gas, harness
cd 1_blockchain-identity && npm ci
npx hardhat test                                  # L1 + L2 Hardhat suites
node scripts/benchmark_gas.js                     # point benchmark -> 4_comparison-framework/results
npm run metrics                                   # harness -> results/metrics/<run>; promote to latest
node scripts/benchmark_scaling.js
node scripts/mobi_vid_backend_sweep.js
node scripts/experiment_pseudonym_pool.js

# W3C layer and testbed
cd ../cv2x-testbed && pip install -r requirements.txt
pytest                                            # L3 + L4 Python suites
python scripts/w3c_compliance_checker.py
python scripts/test_use_cases.py                  # 12 lifecycle use cases
python sumo/run_v2v_stats.py --seeds 1-30         # V2V campaign of record
python scripts/experiment_pki_vs_erc1056.py       # needs a Hardhat node on :8545

# CAV suite (SUMO 1.28.0 + libsumo)
python cav/run_cav_stats.py --arms main --seeds 1-30
python cav/h6_retest.py
python ../docs/cav-scenarios/make_atlas.py

# ZK tier
cd ../5_zkp-agent-identity && make bench           # circuit, prove/verify, gas, attacks

# everything
python3 sandbox/grand/run.py all
tools/prepush_check.sh                             # the CI gates, locally
```

## A.3 Continuous integration

| Workflow | What it enforces |
|---|---|
| `.github/workflows/test-contracts.yml` | Hardhat suites; a skipped test fails the job |
| `.github/workflows/benchmark.yml` | Re-runs the point benchmark and fails on any difference from the committed `gas_benchmark.json`; `docs/blueprints/make_blueprints.py --check` (212 locked values, 24 sheets) |
| `.github/workflows/w3c-compliance.yml` | Fails below 94.0 % |

## A.4 Run-of-record rules (from the register §5)

- A run of record has `dirty = false` for the producing code; `meta.json` records Hardhat and Node and must match
  the lockfile; the four measured-code hashes identify the run across rebases.
- Harness crud cells are modes over 36 iterations with `gasUsedRange`; `gasExecution` is net of calldata and refunds.
- Latency is descriptive only in the harness; the testbed's latencies are medians of per-run medians with bootstrap
  intervals, compared within one host and session.
- Superseded figures and the reason each was superseded are in register §5.D.
