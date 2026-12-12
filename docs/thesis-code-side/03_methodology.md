# Chapter 3 — Methodology

The method is the part of this thesis that was fixed before the numbers were seen, and the part that the repository
enforces mechanically. This chapter states the conditions a number must meet to appear in Chapter 5, the operation set
that makes nine different standards comparable, how each quantity is measured, which experiments were pre-registered,
and the threats to validity the design accepts.

## 3.1 Design

The study is a controlled comparison with a built system as its instrument. Five thrusts run in parallel and meet in
the results chapter: the on-chain comparison (T1), the W3C layer (T2), the connected-vehicle testbed (T3), industry
alignment with MOBI VID (T4) and the measurement framework that turns the others into tables (T5). The zero-knowledge
extension is a sixth body of work with its own pre-registration (§3.9), and the CAV scenario suite a seventh (§3.10),
both added after the first five were measured.

Every result is one of three kinds, and the text says which:

- **Measured.** A number read from a committed result file produced by a committed script on a clean tree.
- **Modelled.** A number computed from measured inputs under a stated assumption, such as the fifteen-year lifetime
  profile. Its assumption is stated beside it.
- **Reasoned.** A property read from source code, marked with an asterisk in the matrices, where a revert test cannot
  express it.

## 3.2 Conditions and the claim register

A number enters a chapter only with a row in `docs/MEASUREMENT_CONDITIONS.md` of status **V**. The row records the
claim, where it is used, its condition tag, the script and result file, the commit, and its status history. Rows are
never edited to a new value; a changed result gets a new value and the old one is kept as **S** (superseded) with the
reason. The register has 68 rows at the time of writing; its §5.D lists every superseded number so that a reader who
meets an old figure in an earlier document can see what replaced it.

| Tag | Condition | Used for |
|---|---|---|
| M0 | In-process Python, no chain | Cryptographic timings, checker, ZK proving and verification |
| M1 | Hardhat local network, in-process, automine, exact `receipt.gasUsed` | Gas of every contract operation |
| M1-H | The metrics harness: seed 42, fixed 1,100-VIN dataset, fresh accounts, `debug_traceTransaction` | Per-op gas, storage footprint, read-path cost, lifecycle, scale, throughput |
| M1-H/HTTP | The harness over HTTP JSON-RPC to a separate node | Showing the gas is identical off-process |
| M2 | Public testnet (Sepolia) | Prepared (`validate_sepolia.js`); never run |
| Sim | Seeded simulation, mock or SUMO mobility | V2V, V2I, CAV scenarios, narrowing attack |
| E | Estimate | Hand-operation times, extrapolations; never a result |

Three rules follow from the toolchain. Gas is EVM-defined but the node is not version-free: an unpinned install moved
two ERC-721 cells by 12 and 25 gas (register §5.E), so a run of record is valid only from `npm ci` and `meta.json`
records the Hardhat and Node versions. A run is stamped with the tree hashes of the measured code
(`benchmarks`, `contracts`, `hardhat.config.js`, `package-lock.json`), so a rebase that rewrites the commit does not
invalidate it (§5.F). And a run with a dirty producing tree is discarded, and the discard is written down.

## 3.3 The identical operation set

Nine standards are comparable only on operations every one of them can perform. Six were chosen, and every contract
received an adapter that maps its native primitive onto each:

| Operation | What it is for a vehicle | ERC-1056 primitive | Token primitive | Account primitive |
|---|---|---|---|---|
| Deploy | Put the registry or factory on-chain | registry deploy | collection deploy | EntryPoint or factory deploy |
| Create identity | Bring a vehicle identity into existence | first `setAttribute` on a bare address (identity is implicit) | `mint` | account deployment |
| Update attribute | Change a key or a datum | `setAttribute` | metadata or data-key write | key or data write |
| Add delegate or claim | Authorise a party or record an attestation | `addDelegate` | authorise issuer, add credential | add key or claim |
| Revoke | Withdraw a delegate, claim or identity | `revokeDelegate` | burn or status flag | remove key or claim |
| Transfer | Change the controlling owner | `changeOwner` | `transferFrom` | change owner key |

Where a standard has no such operation the cell is "—" and is never filled with an approximation. The create column
needs a caveat the tables carry as a dagger: on ERC-1056 and CVIN-Combined an identity exists without a transaction,
and the measured write is the first key publication, so that cell compares a key write with a mint or a deployment.
The metrics harness (§3.4.2) widens the set to a canonical lifecycle of 17 MOBI VID events and a set of read
operations, and the basic digital-identity set (#53–#54) adds presentation anchoring and signed execution.

## 3.4 Gas

### 3.4.1 Point benchmark (M1)

`benchmark_gas.js` deploys each contract on a fresh in-process Hardhat network (solc 0.8.24, optimizer 200 runs,
viaIR, EVM cancun, OpenZeppelin 5.0.2, chainId 31337), executes the six operations with fixed inputs, and records
`receipt.gasUsed`. The whole script is repeated thirty times on fresh networks. Gas is deterministic for fixed calldata
and pre-state, so the thirty repetitions are a determinism check, reported as σ = 0, not a sample. Continuous
integration re-runs the benchmark and fails if a value differs from the committed `gas_benchmark.json`.

### 3.4.2 The metrics harness (M1-H)

The harness (`1_blockchain-identity/benchmarks/`) is the second, broader instrument. For each of ten columns (the nine
standards with ERC-1056 in pure and wrapper mode) it runs a per-operation table (L1, "crud"), the 17-event MOBI VID
lifecycle (L2), read-path resolution against history (L3), population scaling to 1,000 identities (L6), batches and a
throughput burst. For every transaction it traces the execution and records `gasExecution` net of calldata and
refunds, SSTORE and SLOAD counts, zero-to-non-zero SSTOREs (a cold-slot count, not net state), and log bytes. For
every read it records JSON-RPC calls and bytes. Crud cells are quoted as the mode over 1 + 5 + 30 iterations with the
range in `gasUsedRange`; 27 of 110 cells vary by multiples of 12 gas through calldata zero bytes in generated
addresses, and `docs/testing/GAS_CHARTER.md` classifies every one. Random inputs are declared and seeded
(`CVIN_SEED`), so a second run reproduces the table byte for byte; a run on commit `59405ff` was reproduced on three
later commits.

### 3.4.3 What is never done with gas

Gas is never converted to currency in a result; `costUSD` exists in the harness output as an illustration with its
parameters printed and is not cited. Gas from different compiler settings is never put in one table. Gas from the
point benchmark, the harness and the testbed's own registry are three different fixtures (different accounts, cold
and warm slots, different VIN strings) and are reported in separate tables with the fixture named.

## 3.5 Latency

Latency is wall-clock on the measuring host, and the host, Python and library versions are recorded with every figure
(`docs/testing/LATENCY_CHARTER.md`). Rules:

- Statistics are taken over per-run medians: thirty seeded runs, each an independent subprocess, and the result is
  the median of the thirty run medians with a 95 % bootstrap percentile interval of that median.
- Latency is compared only within a run or a session on one host. A comparison across hosts is not made; the CAV
  suite's amendment A1 re-ran two arms rather than compare across a container change.
- A count is reported as a count. A bound of k − 1 messages is not converted to a time unless the time was measured.
- Timings taken with stage timers switched on are inflated and quoted as proportions only.
- Harness transaction latency (send to receipt in-process) is descriptive only: it has no propagation or consensus in
  it and is not compared across runs.

## 3.6 Security: two lenses

An executable suite (`test/L2-identity-system/security/`) fires 54 adversarial scenarios at deployed contracts. Each
scenario asserts that the attacking transaction reverts **with the documented expected reason** (the strict harness of
review 02) and runs a differential control showing that the authorised operation succeeds; 11 scenarios are not
applicable to the standard they target and are recorded as such. The suite is part of continuous integration, so a
regression is a failing build. A threat matrix complements it with properties a revert test cannot express (Sybil
economics, recovery availability, on-chain personal-data leakage); cells reasoned from source are marked with an
asterisk. The threat model (`docs/THREAT_MODEL.md`) names the adversary's capabilities: inject and replay traffic,
hold valid keys of other vehicles, create unlimited addresses, read the chain, and compromise a vehicle's owner key.

## 3.7 W3C conformance

An executable checker (`cv2x-testbed/scripts/w3c_compliance_checker.py`) runs 44 checks against the resolver and the
credential stack: positive checks that emitted documents carry the required structure and negative checks that forged,
tampered, expired and unsupported inputs are rejected. The score is PASS + 0.5 × PARTIAL over the executed checks; ten
qualitative SSI-principle items are assessed in prose and excluded. The gate was fixed at 90 % before the layer was
built, and continuous integration fails below 94.0 %. The external W3C DID test suite was run against the resolver's
output as a second instrument.

## 3.8 MOBI VID across backends

`mobi_vid_backend_sweep.js` maps three MOBI VID operations (birth attestation, lifecycle event, third-party attestation)
onto the unmodified contracts of five backends through their native primitives, records gas, and records for each
mapping whether the concept is native or an approximation, giving a fidelity score out of five. A forced mapping is
labelled, not hidden.

## 3.9 Pre-registrations

Five experiments were pre-registered, each with thresholds, verdict rules and amendments dated and marked post hoc
where they were:

| Experiment | File | Items |
|---|---|---|
| Infrastructure messaging (V2I, I2I) | `docs/design/INFRASTRUCTURE_PREREG.md` | I1 SPaT-to-BSM cost ratio in [0.80, 1.20]; I2 every registered attack rejected; I3 at most k − 1 messages after revocation; I4, I5 reported without verdict |
| Lifecycle parity and pseudonym pool | `docs/PLAN_MOBI_SUMO.md` §A.2 | M4 centralised vs MOBI VID V2 per operation; M5 pseudonym pool gas within ±10 % of ≈1.44 M |
| Zero-knowledge extension | `docs/zkp/PLAN_1_ZKP_AND_AGENT_IDENTITY.md` | Z-E1 prove < 2 s; Z-E2 verify < 50 ms; Z-E3 gate gas; Z-E4 proof size; Z-E5 the narrowing attack succeeds undefended; Z-E6 the custodian keeps ≥ 90 % honest service while bounding leakage; Z-E7 an unsalted VIN hash is reversible |
| CAV scenario suite | `docs/cav-scenarios/PREREGISTRATION.md` (2026-11-30) | H-1 to H-10, amendments A1–A3, H-6b |
| Harness determinism | `docs/testing/GAS_CHARTER.md` | Byte-identical re-run as the acceptance criterion |

A pre-registered verdict that failed is reported as failed (M5 gas, Z-E6, H-2, H-6). Trial runs with seed 1 are
disclosed in the CAV pre-registration and never reported as results.

## 3.10 The CAV scenario suite (post-freeze)

Six connected-vehicle applications on SUMO 1.28.0 through `libsumo`: a truck platoon with a join (C1), hard-braking
warning on a highway (C2), a signalised intersection with SPaT and MAP (C3), emergency-vehicle preemption (C4), a
cooperative on-ramp merge (C5) and a congested urban grid (C6), in 15 arms, 30 seeds each. Every message is signed and
verified under both stacks on the same traffic, alternating message by message. The quantity of interest is
*headroom*: the largest factor by which every verification could slow down before the p99 arrival-to-verified time
exceeds the application's budget, with single-server first-in first-out verification at each receiver. Thresholds:
identity at most a tenth of each budget (H-1), headroom at least ten (H-2), SSI within twice PKI (H-3), every attack
refused (H-4), revocation exposure bounded by the re-check interval (H-5, H-6), the physical effect of the check
(H-7, H-8), and the affordability of a re-check every second and of a replay flood (H-9, H-10). Budgets and their
sources are in `docs/cav-scenarios/REQUIREMENTS.md`.

## 3.11 Threats to validity

- **Construct.** The six operations are an intersection; they price what every standard can do and are silent about
  what each also does. §6.3 treats that asymmetry as a result rather than a gap.
- **Internal.** Comments-only changes move unit-precise gas through the metadata hash (a NatSpec pass moved ERC-735
  creation by +12 and two deployments by −12), so every figure names its commit. Three fixtures give three ERC-1056
  creation figures (52,594 point benchmark; 76,830 harness; 54,868 testbed), and the text names the fixture every time.
- **External.** Hardhat in-process is not a public chain for latency, though it is for gas. The V2V campaign of record
  uses mock mobility; the CAV suite uses SUMO. Both exclude the radio.
- **Statistical.** Gas has no variance to estimate. Latency intervals are bootstrap intervals of a median over thirty
  runs and say nothing about another host.
- **Reporting.** The frozen chapters carry figures the register has since superseded; this draft uses the current rows
  and Appendix B lists each.
