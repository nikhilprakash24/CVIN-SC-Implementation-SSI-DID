# Stack run — profile `quick`, 2026-12-12T09:09:10Z

**Generated** by `stack/run_stack.py`; a reproduction, not a result of record (plan ST-1). Every figure below is from this run on this host; compare it with the register rows the dossiers cite, never cite it in their place.

## Environment

- Commit `04a7af8` on `claude/amazing-ride-gamh4u`; tree clean before the run: **True**
- Host: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 logical CPUs, Linux-6.18.44-fc-v1607-x86_64-with-glibc2.39
- Python 3.13.18; Node v22.23.5; Hardhat 2.28.6; libraries: coincurve 21.0.0, cryptography 50.0.1, eth_account 0.14.0, web3 8.0.0, numpy 2.5.3; sumolib 1.28.0
- Profile: Every layer exercised once, end to end; small simulation sizes; the determinism of the gas table and the L1 report checked against the committed files.
- Settings: `seed=1`, `vehicles=20`, `duration=10`, `did=did:ethr:0x1:0x1234567890abcdef1234567890abcdef12345678`, `cav_scenario=c2_eebl`, `cav_arm=main`, `cav_duration=20`

## Stages — 13 of 13 ok

| # | Stage | Components | ok | s | Summary | Tracked files it rewrote |
|---|---|---|---|---:|---|---|
| 1 | `compile` — Compile the contracts (solc 0.8.24, optimizer, viaIR, cancun) | W-27 | ✓ | 0.8 | state Nothing to compile | — |
| 2 | `hardhat-tree` — The whole Hardhat tree — L1 mechanisms, per-option tests, the 54-cell security harness | W-14 W-15 W-16 W-17 W-18 W-19 W-20 W-21 W-22 W-23 W-28 W-30 W-31 | ✓ | 19.6 | passing 564; pending 34 | `L1-asymmetry.json`: identical in every cell (636 cells; generatedAt not compared; 1 note or stamp text(s) differ); `L1-asymmetry.md`: changed (text differs; a generated report with the run's own stamp) |
| 3 | `gas-benchmark` — Nine-standard gas benchmark (deploy, create, update, delegate-or-claim, revoke, transfer) | W-29 W-14 W-15 W-16 W-17 W-18 W-19 W-20 W-21 W-22 W-23 | ✓ | 1.8 | create_row 52594	545101	519384	1680816	1757893	107729	759088	152644	299165	52216 | `gas_benchmark.json`: identical in every cell (122 cells; metadata not compared; 1 note or stamp text(s) differ) |
| 4 | `vc-suite` — Verifiable-credential layer tests (issuer, holder, verifier, revocation, key binding) | W-10 W-26 | ✓ | 1.6 | passed 118 | — |
| 5 | `did-resolve` — Resolve one did:ethr to a DID document (in process, no chain) | W-09 | ✓ | 0.1 | did did:ethr:0x1:0x1234567890abcdef1234567890abcdef12345678; resolve_ms 0.27 | — |
| 6 | `compliance` — W3C compliance checker (44 executable checks) | W-12 W-09 W-10 | ✓ | 0.6 | score_pct 94.3; exit 0 | — |
| 7 | `mobi-vid-suite` — MOBI VID I and II tests (starts its own Hardhat node on port 8547) | W-11 W-23 | ✓ | 4.7 | passed 43 | — |
| 8 | `use-cases` — Twelve lifecycle use cases with real verification | W-04 W-10 W-06 | ✓ | 1.9 | passed 12; total 12 | — |
| 9 | `v2v-sim` — V2V simulation — PKI and SSI layers on 10 Hz safety messages, injected attacks (20 vehicles, 10 s, seed 1) | W-01 W-06 W-08 | ✓ | 2.2 | ssi_warm_p95_ms 0.2958; ssi_warm_median_ms 0.1973; pki_warm_p95_ms 0.1628; verified 3626; failures 7; attacks tampered_pki_rejected=True; tampered_ssi_rejected=True; stale_pki_rejected=True; stale_ssi_rejected=True; replay_pki_rejected=True; replay_ssi_rejected=True; uncredentialed_sender_rejected=True | — |
| 10 | `cav-run` — One CAV scenario run on real SUMO traffic (c2_eebl, arm main, seed 1, 20 s) | W-03 W-08 | ✓ | 4.0 | vehicles_seen 11; wall_s 2.4554434080000647; neighbours_p99 8.799999999999955; bsm_ssi_deliveries 5354; bsm_ssi_accepted 5354 | — |
| 11 | `zk-prove` — ZK-VIN — one honest Groth16 proof verified, five false statements rejected | W-13 | ✓ | 1.9 | pass_lines_count 10 | — |
| 12 | `zk-tests` — Layer 5 Python tests (zkid primitives, the Steward, attacks) | W-07 W-13 W-26 | ✓ | 4.9 | passed 49 | — |
| 13 | `stack-check` — The walkthrough's own guard — map and index up to date with the model | W-32 | ✓ | 0.1 | state up to date | — |

## Stage detail

### `compile` — Compile the contracts (solc 0.8.24, optimizer, viaIR, cancun)

- Components: W-27 Chain and execution environment
- Command (in `1_blockchain-identity`): `npx hardhat compile`
- Exit code 0, 0.8 s; log `logs/compile.log`
- Summary: state Nothing to compile

### `hardhat-tree` — The whole Hardhat tree — L1 mechanisms, per-option tests, the 54-cell security harness

- Components: W-14 ERC-1056 registry and the vehicle profile, W-15 CVIN-Combined hybrid, W-16 ERC-721 vehicle NFT, W-17 ERC-725 proxy account, W-18 ERC-725 X/Y account, W-19 ERC-735 claim holder, W-20 ERC-1155 soulbound credential, W-21 ERC-4337 vehicle account and minimal EntryPoint, W-22 LSP8 identifiable digital asset, W-23 MOBI VID registries (on chain), W-28 Authenticated data and storage, W-30 Security harness and threat model, W-31 Grand sandbox
- Command (in `1_blockchain-identity`): `npx hardhat test`
- Exit code 0, 19.6 s; log `logs/hardhat-tree.log`
- Summary: passing 564; pending 34
- Rewrote `sandbox/grand/report/L1-asymmetry.json`: identical in every cell (636 cells; generatedAt not compared; 1 note or stamp text(s) differ) — restored to the committed file
    - note or stamp `records[54].note` differs (not a cell): committed `recordLifecycleEvent(REPAIR) by SERVICE_CENTER issuer; VC hash stored, signature not verif` → run `recordLifecycleEvent(REPAIR) by SERVICE_CENTER issuer; VC hash stored, signature not verif`
- Rewrote `sandbox/grand/report/L1-asymmetry.md`: changed (text differs; a generated report with the run's own stamp) — restored to the committed file

### `gas-benchmark` — Nine-standard gas benchmark (deploy, create, update, delegate-or-claim, revoke, transfer)

- Components: W-29 Gas benchmark and metrics harness, W-14 ERC-1056 registry and the vehicle profile, W-15 CVIN-Combined hybrid, W-16 ERC-721 vehicle NFT, W-17 ERC-725 proxy account, W-18 ERC-725 X/Y account, W-19 ERC-735 claim holder, W-20 ERC-1155 soulbound credential, W-21 ERC-4337 vehicle account and minimal EntryPoint, W-22 LSP8 identifiable digital asset, W-23 MOBI VID registries (on chain)
- Command (in `1_blockchain-identity`): `npx hardhat run scripts/benchmark_gas.js`
- Exit code 0, 1.8 s; log `logs/gas-benchmark.log`
- Summary: create_row 52594	545101	519384	1680816	1757893	107729	759088	152644	299165	52216
- Rewrote `4_comparison-framework/results/gas_benchmark.json`: identical in every cell (122 cells; metadata not compared; 1 note or stamp text(s) differ) — restored to the committed file
    - note or stamp `MOBI-VID-V2.addDelegateOrClaim.notes` differs (not a cell): committed `Inherited ERC-1056 addDelegate (sigAuth, 1 year). V2-native multi-party attestEvent (claim` → run `Inherited ERC-1056 addDelegate (sigAuth, 1 year). V2-native multi-party attestEvent (claim`

### `vc-suite` — Verifiable-credential layer tests (issuer, holder, verifier, revocation, key binding)

- Components: W-10 Verifiable credentials, W-26 Cryptographic primitives and libraries
- Command (in `.`): `python3 -m pytest -q 2_w3c-ssi-layer/verifiable-credentials/tests`
- Exit code 0, 1.6 s; log `logs/vc-suite.log`
- Summary: passed 118

### `did-resolve` — Resolve one did:ethr to a DID document (in process, no chain)

- Components: W-09 DID resolver
- Command (in `2_w3c-ssi-layer/did-resolution`): `python3 did_resolver.py did:ethr:0x1:0x1234567890abcdef1234567890abcdef12345678`
- Exit code 0, 0.1 s; log `logs/did-resolve.log`
- Summary: did did:ethr:0x1:0x1234567890abcdef1234567890abcdef12345678; resolve_ms 0.27

### `compliance` — W3C compliance checker (44 executable checks)

- Components: W-12 W3C compliance checker, W-09 DID resolver, W-10 Verifiable credentials
- Command (in `.`): `python3 cv2x-testbed/scripts/w3c_compliance_checker.py`
- Exit code 0, 0.6 s; log `logs/compliance.log`
- Summary: score_pct 94.3; exit 0

### `mobi-vid-suite` — MOBI VID I and II tests (starts its own Hardhat node on port 8547)

- Components: W-11 MOBI VID I and II (Python layer), W-23 MOBI VID registries (on chain)
- Command (in `2_w3c-ssi-layer/mobi-vid`): `python3 -m pytest -q tests`
- Exit code 0, 4.7 s; log `logs/mobi-vid-suite.log`
- Summary: passed 43

### `use-cases` — Twelve lifecycle use cases with real verification

- Components: W-04 Lifecycle use cases and backends, W-10 Verifiable credentials, W-06 Baselines — PKI and the centralised registry
- Command (in `.`): `python3 cv2x-testbed/scripts/test_use_cases.py`
- Exit code 0, 1.9 s; log `logs/use-cases.log`
- Summary: passed 12; total 12

### `v2v-sim` — V2V simulation — PKI and SSI layers on 10 Hz safety messages, injected attacks (20 vehicles, 10 s, seed 1)

- Components: W-01 V2V message path, W-06 Baselines — PKI and the centralised registry, W-08 Freshness-k and the replay cache
- Command (in `.`): `python3 cv2x-testbed/sumo/sumo_identity_integration.py --simulate --duration 10 --vehicles 20 --seed 1 --results /home/user/CVIN-SC-Implementation-SSI-DID/stack/runs/2026-12-12T09-09-10Z_quick/v2v-sim/v2v.json`
- Exit code 0, 2.2 s; log `logs/v2v-sim.log`
- Summary: ssi_warm_p95_ms 0.2958; ssi_warm_median_ms 0.1973; pki_warm_p95_ms 0.1628; verified 3626; failures 7; attacks tampered_pki_rejected=True; tampered_ssi_rejected=True; stale_pki_rejected=True; stale_ssi_rejected=True; replay_pki_rejected=True; replay_ssi_rejected=True; uncredentialed_sender_rejected=True

### `cav-run` — One CAV scenario run on real SUMO traffic (c2_eebl, arm main, seed 1, 20 s)

- Components: W-03 CAV scenario suite, W-08 Freshness-k and the replay cache
- Command (in `cv2x-testbed/cav`): `python3 run_one.py c2_eebl main 1 --out /home/user/CVIN-SC-Implementation-SSI-DID/stack/runs/2026-12-12T09-09-10Z_quick/cav-run/cav.json --duration 20`
- Exit code 0, 4.0 s; log `logs/cav-run.log`
- Summary: vehicles_seen 11; wall_s 2.4554434080000647; neighbours_p99 8.799999999999955; bsm_ssi_deliveries 5354; bsm_ssi_accepted 5354

### `zk-prove` — ZK-VIN — one honest Groth16 proof verified, five false statements rejected

- Components: W-13 ZK-VIN and the zkid primitives
- Command (in `5_zkp-agent-identity`): `node scripts/prove_and_verify.js`
- Exit code 0, 1.9 s; log `logs/zk-prove.log`
- Summary: pass_lines_count 10

### `zk-tests` — Layer 5 Python tests (zkid primitives, the Steward, attacks)

- Components: W-07 The Steward (agent-wrapped identity), W-13 ZK-VIN and the zkid primitives, W-26 Cryptographic primitives and libraries
- Command (in `5_zkp-agent-identity`): `python3 -m pytest`
- Exit code 0, 4.9 s; log `logs/zk-tests.log`
- Summary: passed 49

### `stack-check` — The walkthrough's own guard — map and index up to date with the model

- Components: W-32 Reproducibility machinery
- Command (in `.`): `python3 stack/make_stack_map.py --check`
- Exit code 0, 0.1 s; log `logs/stack-check.log`
- Summary: state up to date

## Reading this report

- A stage is **ok** when it exited 0, no test failed, and no tracked result file it rewrote moved in any cell.
- *identical in every cell* on the gas benchmark means this host reproduced the committed nine-standard table exactly, which is what the gas charter expects (gas is deterministic for fixed bytecode and inputs).
- Latency figures (V2V, CAV, resolver) are of this host and are only compared within this run (guide rule 1.1.7).
- Small simulation sizes in the `quick` profile are for exercising the path, not for statistics; `standard` and `full` raise them.
