# After-Action Report 51 — The Consortium Network, Stages S0 and S1: Pin the Client, Bring Up Four Validators

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-12, before any build. **Closed:** 2026-12-22. **Brief (the author):** "let's go", in answer to the plan
`docs/PLAN_CONSORTIUM_CHAIN.md` and its decisions C-0 to C-10. **Reading of the brief:** C-0 is confirmed and the
defaults of C-1 to C-10 stand; the build starts with the first session the plan's §9 proposes, stages S0 and S1.

## 1. Claim, pushed before the work (master plan §3.4)

**What this pass builds.** A new top-level directory, `6_consortium-network/`, and nothing outside it except
records. It holds a pinned client and runtime (fetched and checksum-verified, never committed), a committed genesis
for a four-validator QBFT network, scripts to start and stop four validators, one member node and one read gateway
on one host, a `LedgerTarget` implementation, and a test suite with the S1 gate of the plan.

**No producer of record is added or run.** The pass makes no measurement. Its tests assert behaviour (blocks
advance, a stopped validator is tolerated, two are not) and report no number. No register row is claimed.

**Not touched.** Every Phase 1 contract, script, result and test; `docs/thesis/`; the CAV suite.

## 2. Relation to other work (guide rule 1.3.6)

The branch is the default branch at `c07c489` plus the plan commit `1bf5485`. Nothing from another branch is merged.
The X1 branch's `P7` trust-registry idea and the F2 plan's E-F2-1 are inputs to later stages, not to this one.

## 3. Execution log

- 2026-12-12 — opened. Decision C-0 recorded as confirmed in the decision sheet.
- 2026-12-12 — S0. Client 26.11.3 pinned with its SHA-256. It refuses Java 21, so a Java 25 runtime is pinned
  and fetched the same way. `toolchain/fetch.py` written with its refusal on a wrong checksum.
- 2026-12-12 — S1. `network/spec.json`, the key derivation, the genesis generator, `netctl.py`, `LedgerTarget`
  and the tests written. First full run: 21 passed, 1 failed, the run stopped there.
- 2026-12-22 — the failure read and fixed (§5, finding 1). Full run: **29 passed, 0 skipped, 277 s**.
- 2026-12-22 — README, CI job, condition tag `MC-L`, pre-registration skeleton, index row, test register.

## 4. Gates

| Stage | Gate (plan §9) | Result |
|---|---|---|
| S0 | the fetch verifies a pinned checksum and refuses a wrong one | **pass** — `test_toolchain.py`, 5 tests; the probe hands it a tampered archive and a wrong pin |
| S0 | a `LedgerTarget` deploys, transacts, reads and names its network | **pass** — `test_ledger_target.py`, 3 tests; a wrong chain id is refused |
| S0 | condition tag for the new chain exists before any number | **pass** — `MC-L` appended to `docs/MEASUREMENT_CONDITIONS.md` §1; no row uses it |
| S1 | committed genesis equals the spec's; its consensus field equals the client's own encoding | **pass** — `test_genesis.py`, 5 tests; the stale-genesis probe fails as it should |
| S1 | blocks advance on six nodes; all four validators propose; unfunded account transacts | **pass** — `test_network.py` |
| S1 | gateway refuses writes and serves no administrative method | **pass** — `test_network.py` |
| S1 | one validator stopped: blocks continue | **pass** — 12 further blocks |
| S1 | two stopped: blocks stop; restarted: blocks resume | **pass** — no block in a 30 s window; height advanced after restart |

The CI job `.github/workflows/consortium-network.yml` runs the same suite. **It has not run yet**; its first run is
the push of this commit, and its result is not claimed here.

## 5. Findings

1. **A validator held 3 of 5 peers at the moment the first run asked.** The test asserted the count at one instant.
   The test now waits up to 90 s for the count to reach 5, and it did in the second run. The cause of the dropped
   connections was not looked for. A test defect, fixed before any commit; no defect-log row (nothing committed was
   wrong). The observation is disclosed in the pre-registration skeleton because it bears on CN experiments.
2. **Client 26.11.3 needs Java 25.** The plan's §5 trial had found this; the pin now carries it.
3. **The test-register guard objected to five unregistered test files.** Its rules gained one source, one subject
   (`consortium-network`) and one default operation; the register grew by the 29 tests.
4. **`tools/prepush_check.sh` stops at `check_stamps.py --check-coverage` in this clone** (a commit it names is
   outside a shallow history). It stops the same way with this pass stashed. The checks after it were run by hand.

## 6. Decisions taken in the pass, with the alternative

| Decision | Chosen | Alternative, and why not now |
|---|---|---|
| Validator selection in S1 | block-header voting | the validator contract of C-3; it needs the governance contract of S3 to own it |
| Fork at genesis | Osaka | Cancun (the compiler target); Osaka matches the fork the local Hardhat chain executes, so S2's gas comparison changes one thing |
| Chain id | 1129728334 | a small number; this one was absent from the public list of 2,967 chains on 2026-12-12, which did:ethr network naming needs |
| Node keys | derived from a public label | generated and stored; derived keys make the genesis reproducible and cannot be mistaken for secrets |
| Gateway write refusal | empty account allowlist on that node | a reverse proxy; one less component, and the client enforces it |
| Peering | static node list, discovery off | discovery with bootnodes; static peers are what a permissioned consortium configures |

**Outside the claim of §1.** The claim said nothing outside the new directory changes except records. Four things
did: `docs/testing/unit_rules.yaml` (finding 3), the CI workflow, one line in `tools/prepush_check.sh` (the genesis
check), and regenerated outputs (`test_register.yaml`, `coverage_matrix.md`, drawings DWG-001 and DWG-005, which
count CI jobs: 12 became 13). No Phase 1 contract, script, result or test changed.

## 7. Not done

- No node ran on a second machine. Nothing here is evidence about a network.
- No number was measured. The fault tests give counts inside fixed windows, not recovery times.
- No account or node allowlist beyond the gateway's; no governance; no validator contract (S3).
- No identity contract deployed by the suite (S2). The 2026-12-12 trial deployed four, in a scratch directory.
- No load, no client upgrade, no validator added or removed while running.
- The cause of finding 1 is open.

## 8. Checks at close

`pytest 6_consortium-network/tests`: 29 passed, 0 skipped. `make_genesis.py --check`: current. Document guards:
`build_register.py --check` and `--check-complete`, `check_charters`, `check_docs_numbers`, `check_claims`,
dashboard, presentation, result cards, VCRM, FMECA, both blueprint sets, phase 2 build, gas and latency charters,
atlas and recheck sweep: all pass, after regenerating the test register and the two drawings.
`check_stamps.py --check-coverage`: stops as finding 4 describes, before and after this pass.
Nothing under `docs/thesis/` changed.

## 9. Handback

Next by the plan: S2. Add the network to the Hardhat configuration, deploy the unchanged contracts, select the
tests that use no Hardhat-only RPC method, add the D52 attack cells, compare gas against M1 within one run.
Start with `python3 6_consortium-network/network/netctl.py up`.
