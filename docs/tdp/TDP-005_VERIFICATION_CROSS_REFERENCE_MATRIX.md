# TDP-005 — Verification Cross-Reference Matrix

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Generated** by `docs/tdp/make_vcrm.py` from `docs/tdp/requirements.yaml`, the claim register (`docs/MEASUREMENT_CONDITIONS.md`), `docs/figures/dashboard_snapshot.json`, the tracked tree and `.github/workflows`. Do not edit by hand; edit the YAML and regenerate. Checked in CI.
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`; `docs/tdp/README.md` (TDP-000) for conventions.
**Format:** MIL-STD-961E section order (1 scope, 2 applicable documents, 3 requirements, 4 verification, 5 packaging, 6 notes). Format only; no certification is claimed.

## 0. Totals

| Status | Count | Meaning |
|---|---|---|
| VERIFIED | 53 | every evidence row V; files and CI present; threshold met; nothing pending |
| PARTIAL | 1 | some evidence V; at least one row non-V, a threshold unmet, an item missing, or a named trunk item still open |
| OPEN | 0 | no V evidence |

Register at generation: E 7, S 10, V 52 (69 rows).

## 1. Matrix

| Req | Title | Method | Evidence rows (status) | Threshold / verdict | Inspection | Status | Not met |
|---|---|---|---|---|---|---|---|
| SYS-01 | Identical operation set across substrates | Inspection | #25 (V), #34 (V) | — | 2/2 files | **VERIFIED** | — |
| SYS-02 | One evidence register for every number | Inspection | — | — | 3/3 files; CI step found | **VERIFIED** | — |
| SYS-03 | Declared conditions per measurement | Inspection | #25 (V), #27 (V), #34 (V) | — | 1/1 files | **VERIFIED** | — |
| SYS-04 | Basic digital-ID set coverage | Analysis | #53 (V), #54 (V) | — | — | **VERIFIED** | — |
| PRF-01 | Nine-standard gas table, deterministic | Test | #25 (V) | 30/30 runs byte-identical: actual `True` → met | 2/2 files; CI step found | **VERIFIED** | — |
| PRF-02 | Create-identity ratio stated under its definition | Analysis | #6 (V), #25 (V) | — | — | **VERIFIED** | — |
| PRF-03 | Lifecycle gas over seventeen events | Test | #30 (V), #35 (V) | — | 2/2 files | **VERIFIED** | — |
| PRF-04 | Lifetime cost model with sensitivity band | Analysis | #26 (V) | — | 1/1 files | **VERIFIED** | — |
| PRF-05 | On-chain footprint and read cost against history | Test | #31 (V), #49 (V), #51 (V) | — | — | **VERIFIED** | — |
| PRF-07 | Relayed and account-abstracted write cost | Test | #34 (V), #50 (V) | — | — | **VERIFIED** | — |
| PRF-06 | Dominance analysis on declared criteria | Analysis | #36 (V) | — | 1/1 files | **VERIFIED** | — |
| SEC-01 | Executable revert harness, strict reasons | Test | #28 (V) | 43 applicable cells DEFENDED: actual `43` → met | 1/1 files | **VERIFIED** | — |
| SEC-02 | Signed generation time, freshness window and replay cache | Test | #21 (V), #45 (V) | — | 2/2 files | **VERIFIED** | — |
| SEC-03 | Revocation staleness bounded by the re-check cadence | Test | #32 (V), #37 (V), #46 (V) | I3 at k=25 PASS (bound 24): actual `PASS` → met | — | **VERIFIED** | — |
| SEC-04 | Revoked key under clock skew | Test | #32 (V), #37 (V) | — | 1/1 files | **VERIFIED** | — |
| SEC-05 | Attestation authority | Test | #28 (V) | — | — | **VERIFIED** | — |
| SEC-06 | VIN confidentiality on chain | Inspection | #28 (V) | — | 2/2 files | **PARTIAL** | pending: D64 (open) |
| SEC-07 | Pseudonym pool observability | Test | #38 (V) | pre-registered verdict as it fell: **FAIL** | — | **VERIFIED** | — |
| STD-01 | Internal structural checker at or above ninety percent | Test | #4 (V) | score >= 90: actual `94.3` → met | 1/1 files; CI step found | **VERIFIED** | — |
| STD-02 | External DID test suite | Test | #24 (V) | 335 of 336 generated tests: actual `335` → met | 1/1 files | **VERIFIED** | — |
| STD-03 | MOBI-VID-inspired lifecycle on several backends | Demonstration | #30 (V), #33 (V) | — | 2/2 files | **VERIFIED** | — |
| STD-04 | Database parity for lifecycle writes | Test | #33 (V) | pre-registered verdict as it fell: **FAIL** | — | **VERIFIED** | — |
| RTV-01 | Warm credential verification inside the identity budget share | Test | #27 (V) | SSI warm verify median <= 0.5 ms: actual `0.14225` → met | 1/1 files | **VERIFIED** | — |
| RTV-02 | Uncached chain read at message time reported | Test | #21 (V) | — | — | **VERIFIED** | — |
| RTV-03 | Freshness-k curve with both refresh modes | Test | #32 (V), #37 (V), #52 (V), #55 (V) | — | 1/1 files | **VERIFIED** | — |
| RTV-04 | Signed message size | Test | #23 (V) | — | — | **VERIFIED** | — |
| INF-01 | SPaT verification cost against BSM (I1) | Test | #44 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| INF-02 | Registered attacks rejected for their reasons (I2) | Test | #45 (V) | 30/30 runs, all 15 checks as expected: actual `30` → met | 1/1 files | **VERIFIED** | — |
| INF-03 | Revoked roadside unit trusted for at most k minus 1 messages (I3) | Test | #46 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| INF-04 | Roadside unit identity cost on chain (I4) | Test | #47 (V) | — | 1/1 files | **VERIFIED** | — |
| INF-05 | Back-haul operation cost (I5) | Test | #48 (V) | — | — | **VERIFIED** | — |
| EVD-01 | Run stamp with per-producer scope | Inspection | — | — | 3/3 files; CI step found | **VERIFIED** | — |
| EVD-02 | Promotion only from a clean run | Test | — | — | 2/2 files | **VERIFIED** | — |
| EVD-03 | Pre-registration before any run, amendments dated | Inspection | #44 (V), #45 (V), #46 (V), #47 (V), #48 (V), #33 (V), #38 (V) | — | 2/2 files | **VERIFIED** | — |
| EVD-04 | Generated documents regenerated and checked | Inspection | — | — | 4/4 files; CI step found | **VERIFIED** | — |
| EVD-05 | Every guard shown to fire | Demonstration | — | — | 3/3 files; CI step found | **VERIFIED** | — |
| EVD-06 | Full suite with no skips | Test | — | — | 2/2 files; CI step found | **VERIFIED** | — |
| L5-01 | ZK-VIN circuit size | Inspection | #56 (V) | — | 1/1 files | **VERIFIED** | — |
| L5-02 | ZK-VIN proving and verification time (Z-E1, Z-E2, Z-E4) | Test | #57 (V) | pre-registered verdict as it fell: **Z-E1 verify median < 100 ms: PASS; Z-E2 prove median < 10 s: PASS; Z-E4 proof calldata < 1024 bytes: PASS** | — | **VERIFIED** | — |
| L5-03 | On-chain Groth16 verification in the gate (Z-E3) | Test | #58 (V) | pre-registered verdict as it fell: **Z-E3 admit (on-chain Groth16 verification in the gate) < 350,000 gas: PASS** | — | **VERIFIED** | — |
| L5-04 | Sigma-protocol primitive counts | Test | #59 (V) | — | — | **VERIFIED** | — |
| L5-05 | Unsalted VIN hash reversal (Z-E7) | Test | #60 (V) | — | — | **VERIFIED** | — |
| L5-06 | Predicate-narrowing attack and the bounded custodian (Z-E5, Z-E6) | Test | #61 (V) | pre-registered verdict as it fell: **Z-E5 undefended single-verifier attack recovers the exact value in <= 5 queries on every seed: PASS; Z-E6 Steward keeps adversary leakage <= 3.0 bits AND serves >= 90% of honest requests, on every seed of both variants: FAIL** | — | **VERIFIED** | — |
| L5-07 | Manual-burden inventory | Analysis | #62 (V) | — | — | **VERIFIED** | — |
| CAV-01 | Identity share of each application's latency budget (H-1) | Test | #63 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| CAV-02 | Hardware headroom against every budget (H-2) | Test | #63 (V) | pre-registered verdict as it fell: **FAIL** | — | **VERIFIED** | — |
| CAV-03 | SSI against PKI under load (H-3) | Test | #63 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| CAV-04 | Scenario attacks refused (H-4) | Test | #64 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| CAV-05 | Revocation bounded by the re-check cadence in a platoon and at a signal (H-5) | Test | #65 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| CAV-06 | Revocation unbounded without a re-check (H-6, H-6b) | Test | #65 (V), #68 (V) | pre-registered verdict as it fell: **FAIL** | — | **VERIFIED** | — |
| CAV-07 | Authenticated signal preemption shortens the emergency vehicle's trip (H-7) | Test | #66 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| CAV-08 | The identity check is what stops the intruder (H-8) | Test | #66 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| CAV-09 | A re-check every ten messages is affordable in the densest scenario (H-9) | Test | #67 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |
| CAV-10 | A replay flood does not starve the verifier (H-10) | Test | #67 (V) | pre-registered verdict as it fell: **PASS** | — | **VERIFIED** | — |

## 2. Reverse index: register row → requirements

| Row | Status | Requirements |
|---|---|---|
| #4 | V | STD-01 |
| #6 | V | PRF-02 |
| #21 | V | SEC-02, RTV-02 |
| #23 | V | RTV-04 |
| #24 | V | STD-02 |
| #25 | V | SYS-01, SYS-03, PRF-01, PRF-02 |
| #26 | V | PRF-04 |
| #27 | V | SYS-03, RTV-01 |
| #28 | V | SEC-01, SEC-05, SEC-06 |
| #30 | V | PRF-03, STD-03 |
| #31 | V | PRF-05 |
| #32 | V | SEC-03, SEC-04, RTV-03 |
| #33 | V | STD-03, STD-04, EVD-03 |
| #34 | V | SYS-01, SYS-03, PRF-07 |
| #35 | V | PRF-03 |
| #36 | V | PRF-06 |
| #37 | V | SEC-03, SEC-04, RTV-03 |
| #38 | V | SEC-07, EVD-03 |
| #44 | V | INF-01, EVD-03 |
| #45 | V | SEC-02, INF-02, EVD-03 |
| #46 | V | SEC-03, INF-03, EVD-03 |
| #47 | V | INF-04, EVD-03 |
| #48 | V | INF-05, EVD-03 |
| #49 | V | PRF-05 |
| #50 | V | PRF-07 |
| #51 | V | PRF-05 |
| #52 | V | RTV-03 |
| #53 | V | SYS-04 |
| #54 | V | SYS-04 |
| #55 | V | RTV-03 |
| #56 | V | L5-01 |
| #57 | V | L5-02 |
| #58 | V | L5-03 |
| #59 | V | L5-04 |
| #60 | V | L5-05 |
| #61 | V | L5-06 |
| #62 | V | L5-07 |
| #63 | V | CAV-01, CAV-02, CAV-03 |
| #64 | V | CAV-04 |
| #65 | V | CAV-05, CAV-06 |
| #66 | V | CAV-07, CAV-08 |
| #67 | V | CAV-09, CAV-10 |
| #68 | V | CAV-06 |

V rows cited by no requirement: #1, #2, #3, #22, #29, #39, #42, #43, #69. A V row no requirement cites is evidence without a stated purpose; TDP-PLAN phase 3 decides whether to add a requirement or leave the row as supporting data.

## 3. Requirement-to-test trace (phase 8)

A `TC-` entry is a test-register id (`docs/testing/test_register.yaml`); a path is the producing script or the record for a measurement the register has no entry for (N-15, A7). The build fails on an unknown id or a missing path.

| Req | Method | Tests and producers |
|---|---|---|
| SYS-01 | Inspection | `TC-cvin-combined-C1-F`, `TC-erc-1056-uport-C1-F`, `TC-erc-1056-vehicle-C1-F`, `TC-erc-1155-C1-F`, `TC-erc-4337-C1-F`, `TC-erc-721-C1-F`, `TC-erc-725-C1-F`, `TC-erc-725xy-C1-F`, `TC-erc-735-C1-F`, `TC-lsp8-C1-F`, `TC-mobi-vid-C1-F`, `sandbox/grand/smoke.js` |
| SYS-02 | Inspection | `docs/testing/check_docs_numbers.py` |
| SYS-03 | Inspection | `docs/MEASUREMENT_CONDITIONS.md` |
| SYS-04 | Analysis | `1_blockchain-identity/analysis/analysis.js`, `docs/BASIC_ID_SET_EXTENSION.md` |
| PRF-01 | Test | `1_blockchain-identity/scripts/benchmark_gas.js`, `4_comparison-framework/performance-metrics/run_gas_stats.py` |
| PRF-02 | Analysis | `1_blockchain-identity/scripts/benchmark_gas.js` |
| PRF-03 | Test | `1_blockchain-identity/benchmarks/run.js` |
| PRF-04 | Analysis | `1_blockchain-identity/scripts/benchmark_scaling.js` |
| PRF-05 | Test | `1_blockchain-identity/benchmarks/run.js` |
| PRF-07 | Test | `1_blockchain-identity/benchmarks/run.js` |
| PRF-06 | Analysis | `1_blockchain-identity/analysis/analysis.js` |
| SEC-01 | Test | `TC-cvin-combined-identityHijack-A`, `TC-erc-1056-uport-identityHijack-A`, `TC-erc-1155-identityHijack-A`, `TC-erc-4337-identityHijack-A`, `TC-erc-721-identityHijack-A`, `TC-erc-725-identityHijack-A`, `TC-erc-735-identityHijack-A`, `TC-lsp8-identityHijack-A`, `TC-mobi-vid-identityHijack-A`, `1_blockchain-identity/test/L2-identity-system/security/securityScenarios.test.js` |
| SEC-02 | Test | `cv2x-testbed/tests/test_t9_freshness.py`, `sandbox/py-suites/L3-ssi/test_infrastructure_v3.py` |
| SEC-03 | Test | `cv2x-testbed/tests/test_freshness_k.py`, `cv2x-testbed/sumo/run_infra_stats.py` |
| SEC-04 | Test | `cv2x-testbed/tests/test_d51_chain_time.py` |
| SEC-05 | Test | `1_blockchain-identity/test/L2-identity-system/per-option/MOBIVID/attestEventRegression.test.js` |
| SEC-06 | Inspection | `cv2x-testbed/scripts/test_vin_encryption.py` |
| SEC-07 | Test | `1_blockchain-identity/scripts/experiment_pseudonym_pool.js`, `1_blockchain-identity/test/L2-identity-system/per-option/ERC1056/PseudonymPool.test.js` |
| STD-01 | Test | `cv2x-testbed/scripts/w3c_compliance_checker.py` |
| STD-02 | Test | `docs/conformance/W3C_DID_TEST_SUITE.md` |
| STD-03 | Demonstration | `1_blockchain-identity/scripts/mobi_vid_backend_sweep.js` |
| STD-04 | Test | `cv2x-testbed/scripts/experiment_lifecycle_parity.py`, `cv2x-testbed/tests/test_lifecycle_parity.py` |
| RTV-01 | Test | `cv2x-testbed/sumo/run_v2v_stats.py` |
| RTV-02 | Test | `cv2x-testbed/scripts/experiment_pki_vs_erc1056.py` |
| RTV-03 | Test | `cv2x-testbed/scripts/experiment_freshness_k.py`, `cv2x-testbed/tests/test_freshness_k_probe.py` |
| RTV-04 | Test | `cv2x-testbed/scripts/experiment_pki_vs_erc1056.py` |
| INF-01 | Test | `cv2x-testbed/sumo/run_infra_stats.py` |
| INF-02 | Test | `cv2x-testbed/sumo/run_infra_stats.py`, `sandbox/py-suites/L3-ssi/test_infrastructure_v3.py` |
| INF-03 | Test | `cv2x-testbed/sumo/run_infra_stats.py` |
| INF-04 | Test | `1_blockchain-identity/scripts/infrastructure_gas.js` |
| INF-05 | Test | `cv2x-testbed/sumo/run_infra_stats.py` |
| EVD-01 | Inspection | `docs/testing/probe_run_identity.sh` |
| EVD-02 | Test | `tools/run_identity/test_promote.py` |
| EVD-03 | Inspection | `docs/design/INFRASTRUCTURE_PREREG.md` |
| EVD-04 | Inspection | `docs/tdp/probe_tdp_checks.sh` |
| EVD-05 | Demonstration | `docs/tdp/probe_tdp_checks.sh` |
| EVD-06 | Test | `sandbox/grand/run.py`, `docs/testing/check_test_counts.py` |
| L5-01 | Inspection | `5_zkp-agent-identity/circuits/build_circuit.sh` |
| L5-02 | Test | `5_zkp-agent-identity/scripts/prove_and_verify.js`, `5_zkp-agent-identity/bench/run_all.sh` |
| L5-03 | Test | `5_zkp-agent-identity/scripts/measure_gas.js`, `5_zkp-agent-identity/test-contracts/zkvin_gate.test.js` |
| L5-04 | Test | `5_zkp-agent-identity/bench/sigma_bench.py`, `5_zkp-agent-identity/tests/test_zkid.py` |
| L5-05 | Test | `5_zkp-agent-identity/bench/vin_bruteforce.py` |
| L5-06 | Test | `5_zkp-agent-identity/attacks/run_attacks.py`, `5_zkp-agent-identity/tests/test_attacks.py`, `5_zkp-agent-identity/tests/test_steward.py` |
| L5-07 | Analysis | `5_zkp-agent-identity/bench/manual_burden.py` |
| CAV-01 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-02 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-03 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-04 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-05 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-06 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py`, `cv2x-testbed/cav/h6_retest.py` |
| CAV-07 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-08 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-09 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |
| CAV-10 | Test | `cv2x-testbed/cav/run_cav_stats.py`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/cav-scenarios/make_atlas.py` |

## 4. Limits carried

| Req | Declared limit |
|---|---|
| SYS-01 | Minimal representative implementations of ERC-4337 and LSP8 (chapter 4 caveats); "excl. n/a" totals are not comparable with full totals (#35). |
| SYS-02 | The checker scans tracked Markdown only; HTML and SVG outputs are held by their generators' --check instead. |
| SYS-03 | No M2 (public testnet) measurement exists on the trunk (N-11). |
| SYS-04 | The F-numbering inside the sets is pending the canon archive ([B1]); strict native admission (ERC-4337 only) is a stricter question than the canon's pattern-realised admission (#54). |
| PRF-01 | M1 only (local Hardhat, cancun); operation definitions differ per standard and are declared per row. |
| PRF-02 | H1's update and lifetime halves are not supported (#35); the split verdict is the one to report. |
| PRF-03 | Run of record 2026-10-31T03-29-43Z_291a801 (re-run for the mintVehicle fix, PR |
| PRF-04 | A model over an assumed profile, not a measurement of a fleet. |
| PRF-05 | SSTORE opcodes counted, not net slots; per-identity contract code not counted (#49). |
| PRF-07 | Gas only; who pays and who is trusted are not measured; the ERC-1056 signed digest omits the chain id (D52). |
| PRF-06 | The O(1) on-chain credential check is a design property assigned per adapter, not a measurement; CVIN-Combined is dominated by ERC-4337 on all six criteria (#36). |
| SEC-01 | 11 cells are declared not applicable; the on-chain script accepts any revert, so "43/43" refers to the strict harness only (#28). |
| SEC-02 | A fresh message relayed inside the window to a receiver that never heard it is not detected (#45); ERC-1056 signed operations do not bind the chain id (D52, G3 narrowed). |
| SEC-03 | A message count, not a time; the verifier cache does not expire; the registry is in-process for I3 (#46). |
| SEC-04 | Rows |
| SEC-05 | The signature check is in place; since WM-2 C2 (report 22) the attester must also be the vehicle's owner or its veriKey delegate, once per event (D54 fixed); the role list is still granted registry-wide. |
| SEC-06 | The cv2x testbed derives a vehicle identity from an unsalted VIN hash (D64, open); the matrix row is structural, not a measurement of linkability. |
| SEC-07 | Chain-layer linkability only; radio, timing and position linkability are out of scope (SC-02). |
| STD-01 | Self-scored and structural; the DID Core checks test a synthesised document (C5 gap). WM-2 C1 (report 21) made did:ethr resolution read the chain when given a provider, but the checker resolves without one, so its documents are still synthesised. |
| STD-02 | The denominator is 336 generated tests, not 441; DID-URL dereferencing is not run. |
| STD-03 | 2 of 8 VID I MUSTs met; the profile is "MOBI-VID-inspired, checked against the public texts" (SC-14a). |
| STD-04 | Writes PASS (at least 10x); "equal once cached" FAIL (ratio set by the baseline's serialisation); the baseline is a lower bound. |
| RTV-01 | M0, mock mobility, one host; re-run on the one trunk at A3b (2026-10-23, |
| RTV-02 | The ERC-1056 column is the cv2x registry, not EthereumDIDRegistry (K-5); the PKI baseline is in-process, a lower bound on deployed PKI. |
| RTV-03 | The knee is the most host-sensitive figure; no finite k reached P*(0.5)=100 on |
| RTV-04 | Bytes only; no channel model, so no airtime or loss figure follows from it. |
| INF-01 | The ratio moved outside its band on verifier v3 and the cause is not isolated (different host builds); not falsified. |
| INF-02 | Not covered - a fresh message relayed to a receiver that never saw it within the 1 s window. |
| INF-03 | In-process registry; message count, not time; no cache expiry. |
| INF-04 | Per-credential issuance costs no gas in this design and is not measured. |
| INF-05 | The harness does not chain the SPaT to the controller update; queuing, network and tail are excluded. |
| EVD-01 | The metrics harness takes its measured-code flag from the shared helper since A6 (2026-10-23, D33 closed by it). |
| EVD-02 | A run at an earlier commit cannot pass the promote step and is copied with a manifest as a declared deviation (report 19). |
| EVD-03 | Amendments A1-A3 were post hoc and are marked so. |
| EVD-04 | The contribution record depends on git history and is regenerated at each pass's close, not checked in CI. |
| EVD-05 | A probe proves the guard can trip, not that it trips on every fault class. |
| EVD-06 | Three MOBI demo steps hash block.timestamp and are declared timestamp-dependent (B1). |
| L5-01 | A property of the committed circuit, not a timing; the Groth16 keys come from an insecure single-party setup (research code). |
| L5-02 | Host-dependent; the proving time has N = 10 and is descriptive only under the latency charter; the sizes are unaffected. |
| L5-03 | M1 only; view figures are gas estimates, not receipts. |
| L5-04 | Pure-Python reference code, not constant time and not an optimised library; counts exact, timings not comparable across hosts. |
| L5-05 | The extrapolations beyond the measured space (VDS unknown; GPU rate) are estimates (E), cited not measured. |
| L5-06 | A simulation (Sim) with scripted agents, not people or deployed adversaries; Z-E6 FAIL on service (25 of 60 runs below 90 percent, minimum 70.0); a global budget alone bounds leakage as well as the Steward does; the insider variant is post hoc. |
| L5-07 | Counts V; times and error probabilities E (cited human rates, not measured on people). |
| CAV-01 | latency share only; the budgets are the thesis's own design values, not taken from a standard. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-02 | FAIL as it fell: 11 of 12, SSI in the congested grid (C6) at 8.5; every other cell at or above 10. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-03 | PKI ÷ SSI headroom between 1.55 and 1.84; a ratio under load, not an absolute latency. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-04 | 5,438,171 of 5,438,171 refused across 27 attack rows; attacks are at the message layer, with the registered reasons. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-05 | at most 24 (k = 30), 4 (k = 5), 0 (k = 1); a message count. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-06 | H-6 FAIL as worded (the test counted receivers that joined after the revocation); H-6b PASS on the unchanged engine with a per-receiver record: 0 of 157 role-layer and 0 of 180 vehicle-layer trusting receivers refused, all 22 late joiners refused; A3 was pre-registered before its run but after a diagnostic look at two seeds, so it confirms, it does not discover. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-07 | the no-preemption vehicle does not finish inside the run in 30 of 30 runs (censored at 95.0 s), so the 34.9 s saving is a lower bound; mobility and signal logic are SUMO's. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-08 | 0 grants with the check, median 55 per run without; cross-street waiting 1.70 s higher; a counterfactual arm with the check removed, not an attack rate. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-09 | 0.936 [0.885, 0.958]; the platoon's every-message re-check leaves about half the headroom (reported, no hypothesis). Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
| CAV-10 | 1.065 (SSI) and 1.055 (PKI); the flood is replays the cache refuses, not a channel-level denial of service. Real SUMO 1.28.0 (libsumo) mobility with an ideal radio (no loss, no MAC, no propagation delay); one shared Intel Xeon 2.10 GHz host; hardware headroom is a single-server FIFO replay of the measured trace, not a measurement on an on-board unit; thresholds are the thesis's own design thresholds (atlas). |
