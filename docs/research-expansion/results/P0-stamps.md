# Stamp check after merging PR #28 (2026-11-30)

**Context.** PR #28 (`57dfab4`, report 38) made "code changed since the run of record" a CI gate. Any branch that adds contracts or touches shared producer code now fails it. Each flagged result must be re-run, or exempted with a reason.

**What failed.** After the default branch (PR #28) was merged into this branch, `docs/testing/check_stamps.py --check-coverage` reported "code changed since the run of record" for three result sets:
- `1_blockchain-identity/results/metrics/latest/meta.json`
- `1_blockchain-identity/results/metrics-rpc/latest/meta.json`
- `4_comparison-framework/results/infrastructure_gas_runs/run_*.json`

The default branch alone passes this check.

**Why.** These producers declare the whole `1_blockchain-identity/contracts` directory as an input (`@hardhat`). Phase 0 of the research expansion added contracts there:
- `Scenarios/CVINTollCorridor`, `CVINTestStable`, `CVINTrustRegistry`, `CVINTollCorridorTR`;
- `CVINCombinedIdentityTyped`, `CVINVehicleClaimHolderTyped`, `MOBIVIDRegistryV2Typed`.

None of these producers deploys any of them.

**Evidence.** Both trees were compiled with the same toolchain (solc 0.8.24, viaIR, optimizer 200, cancun) and compared with `tools/run_identity/bytecode_equiv.py`:
- default branch `e55b290`;
- this branch after the merge.

The result was 19 artifacts compared:
- every artifact present in both trees is byte-identical once the metadata hash is stripped;
- the only differences are the 10 artifacts that exist on one side only, which are the new contracts and their interfaces.

The recorded numbers therefore still describe the code they ran.

**Action.** The three paths are added to `KNOWN_STALE` in `docs/testing/check_stamps.py` with this reason. The results were not re-run.

**Author decision.** Either keep the exemption, or narrow the `@hardhat` input set so that producers list only the contracts they deploy. The narrower input set removes this class of false positive for every future contract.

## Second group: producers that import the VC layer

**Flagged results:**
- `4_comparison-framework/results/w3c_compliance.json`
- `cv2x-testbed/sumo/results/{infrastructure_revocation,infrastructure_stats,v2v_latency_stats}.json`

**Cause.** WP 0.5 edited `vc_issuer.py` (+12 lines) and `vc_verifier.py` (+114 / −2; the two removed lines are a docstring and a signature line). The change is additive:
- `issue_credential(status_lists=None)`: without the argument, the output is unchanged.
- `CredentialVerifier(status_list_credentials=None)` plus `_check_bitstring_entry`. This branch is reached only for `type == "BitstringStatusListEntry"`.

**One real difference on default paths.** `_check_one_status` now does one extra string comparison per status entry. That is the cold verify path (#27: 0.363 ms). The warm path does no status check. The effect is below the measurement's resolution, but it is not zero. That is why these results are exempted with a stated reason rather than called identical.

**Evidence.**
- The full Python suite passes: 465, 0 skipped.
- The W3C compliance checker, re-run on this branch, gives **94.3%** (41 PASS, 1 PARTIAL, 2 FAIL of 44). That is unchanged.

## Third group: this branch's own producer
`cv2x-testbed/results/x1_toll_corridor.json` was re-run on the merged tree, so its stamp is current. It is not exempted.

## Exemptions added to `KNOWN_STALE`
- 13 contract-based paths, with the bytecode-equivalence reason.
- 4 paths that import the VC layer, with the additive-change reason.

The reasons are kept per group so that a future reader can tell them apart.

**Author decision.**
- Keep these exemptions, or re-run the producers of record on a clean tree that includes Phase 0.
- Separately, decide whether to narrow `@hardhat` to the contracts each producer deploys. With the current inputs, every future contract added under `contracts/` triggers this gate again.
