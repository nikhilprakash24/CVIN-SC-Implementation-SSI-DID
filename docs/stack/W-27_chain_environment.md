# W-27 — Chain and execution environment

**Layer:** L1 to L4 — Primitives, authenticated data, agreement, execution (this dossier: L3, L4 and L5.1) · **Kind:** environment
**Standard:** Ethereum execution semantics (the EVM and its gas schedule; EIP-2028 calldata pricing; EIP-170 contract-size limit, disabled here); the Hardhat Network as the realisation measured; a consortium chain (Besu, QBFT) as designed; Sepolia as the pending public witness · **Code:** `1_blockchain-identity/hardhat.config.js`, `cv2x-testbed/hardhat.config.js`, `1_blockchain-identity/scripts/validate_sepolia.js`, `cv2x-testbed/docker` · **Register rows:** #22, #25, #39, #47, #58 and the condition tags of `docs/MEASUREMENT_CONDITIONS.md` §1 and §5 · **Drawings:** BP-102 · **Atlas:** ALG-19, ALG-19a, ALG-20, ALG-21, IMP-L3.2-02, IMP-L3.2-05, IMP-L4.3-01, IMP-L4.3-02, IMP-L5.1-01, IMP-L5.1-03 · **Defects:** D45 (fixed), D51 (fixed), D63 (open)
**Runner stages:** `compile` (and every on-chain stage runs on it) · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

A contract is only a text until something executes it. This component is the thing that executes every contract
in the stack and keeps the result: a machine with a fixed instruction set and a fixed price per instruction (the
EVM), a chain that orders transactions and makes them final (agreement), rules for who may write and how much
writing a block holds (economics and capacity), and the client software that realises all three. The thesis
measures on one realisation and designs for another.

Precisely, three environments appear in the repository, and only the first has produced a number:

| Environment | What it is | Status | Where |
|---|---|---|---|
| **Hardhat Network** (chain id 31337, in process or on localhost) | a single-process development chain: one block per transaction (automine), no block interval, no peers, in-memory state | **measured**: every gas and chain-latency row (tags M1, M1-H, M1-H/HTTP) | `1_blockchain-identity/hardhat.config.js:55–58`; `results/metrics/latest/meta.json` |
| the testbed's Hardhat or Ganache node (chain id 1337, interval mining 1,000 ms) | the same client, configured with a one-second block time for the V2V experiments; a Ganache service in the compose file on port 8545 | measured for the testbed's rows (#21, #22, #32); Ganache configured, no row uses it | `cv2x-testbed/hardhat.config.js:15–21`, `:26–29`; `cv2x-testbed/docker/docker-compose.yml:71–78` |
| a consortium chain (Hyperledger Besu, QBFT) and public networks (Sepolia, mainnet, Polygon) | the deployment target the design names; the public witness the gas figures are to be checked on | **designed, not run**: Besu is a name in `cv2x-testbed/V2_DESIGN.md:391` and nothing more; Sepolia has a harness and no run | `hardhat.config.js:59–83` (network entries); `scripts/validate_sepolia.js`; `SEPOLIA_VALIDATION.md` |

The conditions every number is stamped with (`docs/MEASUREMENT_CONDITIONS.md` §1, §5.A): solc 0.8.24, optimizer
on at 200 runs, `viaIR`, compiled for `cancun`, executed under the Hardhat default fork (recorded as `osaka` in the
harness meta), `allowUnlimitedContractSize: true`, block gas limit 60,000,000 read from the node, automine on,
OpenZeppelin 5.0.2, Hardhat 2.28.6 (`meta.json` fields `solc`, `evmVersion`, `optimizerRuns`, `viaIR`,
`network.hardfork`, `network.blockGasLimit`, `network.automine`).

## 2. Why it is secure

**The guarantee.** Whatever security the ledger gives to the value it settles, it gives in the same measure to the
identity records it carries, because an identity operation is an ordinary transaction: same keys, same chain id,
same mempool, same validators, same EVM, same gas schedule, same finality (`docs/blueprints/SECURITY_GUARANTEE_INHERITANCE.md` §1–2;
threat model T1, chain integrity). That is the whole argument for an identity registry on a public ledger rather
than a bespoke one, and it holds "up to a line": the ledger guarantees the code ran as written, not that the code
was right (§3 of the same document; W-30 measures what sits above the line).

**What it rests on, per sub-layer (atlas L3 to L5.1).**

- *Deterministic execution (L5.1).* Every node runs the same bytecode under the same gas schedule, so `onlyOwner`,
  the role gates and `ecrecover` run as written for everyone. Gas is therefore exact and reproducible for fixed
  bytecode, calldata, pre-state and fork: the nine-standard table reproduces byte for byte across thirty runs
  (#25, determinism check) and on another host (the committed reproduction, §8).
- *Ordering and finality (L3).* On a real chain, consensus; on Hardhat, trivially, because there is one process
  and one block per transaction (atlas ALG-19: *N_v* = 1, finality immediate, PF-39). Gas transfers from this
  environment to any EVM chain; latency and finality do not (atlas §L3 header; register §1, M1 rule).
- *Chain time (L5.1).* `block.timestamp` decides delegate expiry in W-14 (`validDelegate`), attestation domains
  in W-23 and deadlines in W-25. After D51 the testbed provider decides key validity against the latest block
  timestamp rather than the verifier's wall clock, one `eth_getBlockByNumber` per full resolution (register §3,
  D51 note; atlas IMP-L5.1-03).
- *Admission and capacity (L4).* On the executed chain there is no fee market and no validator set: permissioning
  lives entirely in contract roles, each a single externally owned key (atlas IMP-L4.2-03). The block gas limit
  is an instrument value (60,000,000, a Hardhat default), not a design parameter (atlas IMP-L4.3-01).

**Where the guarantee stops.**

| Boundary | What it means | Where it is recorded |
|---|---|---|
| Automine is not consensus | no safety, no liveness, no adversarial validator was ever exercised; the ordering, finality and censorship-resistance rows of the inheritance argument are the *target* chain's, not the measured one's | atlas §L3 header, PF-39; register §1 (M1 latency "is not public-network latency") |
| Nothing has run on a public network | the external-validity witness (gas reproduced on Sepolia to a tolerance) is pending access: an RPC URL and a funded test key | `SEPOLIA_VALIDATION.md`; register §1 tag M2 "not yet run" |
| `allowUnlimitedContractSize` | the EIP-170 limit of 24,576 bytes is off; the ERC-725xy and ERC-735-class contracts deploy here and might not deploy unchanged on a public chain | `hardhat.config.js:57`; atlas IMP-L4.3-02 ("a deployability caveat") |
| Compiled for `cancun`, executed under the client default | a fork difference between compile target and execution; the register records both | `MEASUREMENT_CONDITIONS.md` §5.A; AR-18 correction |
| Gas "must match to the unit" only for execution gas | intrinsic gas moves with calldata zero bytes (4 against 16 gas per byte, EIP-2028), so random addresses move a cell by multiples of 12 gas; the Sepolia harness allows a 100-gas tolerance | register §1 correction AR-18; `validate_sepolia.js:59`; #47 (multiples of 12 gas over declared seeds) |
| Contract roles are one key each | a consortium's validator set is a quorum; a contract role is not; losing the issuer key is losing the issuer | atlas IMP-L4.2-03; D16 part (silent `transferRegistryAuthority`) |
| USD is an estimate | gas is a resource count; the dollar conversion is dated and labelled E | #20; `meta.derivedCostParams` |

Trusted: the client (Hardhat 2.28.6 and its EthereumJS EVM and precompiles, atlas IMP-L1.2-05), and on the target
chain its validators (T1). Not defended: consensus attacks (threat model §2, "explicitly assumed not available").

## 3. Why it is needed

1. **A bench that gives the same answer twice (RQ1, H1).** The cost comparison of nine substrates is only a
   comparison if every one is measured under one compiler, one fork, one gas schedule and one pre-state. Hardhat
   in process gives exactly that, and gives it in seconds: the whole Hardhat tree runs in 17 to 20 s here
   (`stack/runs/2026-12-12T09-09-10Z_quick`), which is what makes thirty-run determinism checks and a 54-cell
   attack harness affordable at every commit.
2. **A chain the identity layer can read (RQ3, RQ4).** The resolver (W-09) and the providers (W-05) read events
   and state over JSON-RPC; the read-path costs of #31 and #51 (RPC calls and bytes per resolution) and the
   freshness experiments of W-08 need a node that answers `eth_getLogs`, `eth_call` and `eth_getBlockByNumber`.
3. **A target the design can name (RQ2).** The security inheritance argument needs a ledger that settles value
   under consensus; the design names a permissioned Besu/QBFT consortium or a public chain. Without a named
   target the argument has no floor to inherit.

What breaks without it: no gas figure, no on-chain security verdict, no chain-backed freshness result.

## 4. Why this choice

- **Hardhat over Ganache, Anvil or a Besu devnet** for measurement: in-process execution with exact receipts,
  `debug_traceTransaction` for SSTORE and SLOAD counts (#30's zero-to-nonzero slots), deterministic accounts, and
  one toolchain shared by the contracts, the harness, the security suite and the sandbox demos. Ganache survives
  only in the compose file (atlas IMP-L3.2-05); Anvil is absent (atlas KD-R6-01).
- **`cancun` as the compile target** because it is the current fork with the opcodes the optimizer uses under
  `viaIR`; the register records that execution runs under the client default and that gas is reported with that
  stated (§5.A).
- **`allowUnlimitedContractSize`** so that the heaviest standards (ERC-725xy, ERC-735) could be measured as written
  rather than split; the caveat is carried (§2).
- **Interval mining on the testbed chain** (1,000 ms) so that the V2V experiments see a block time, and the
  freshness-k re-check has something to be stale against (`cv2x-testbed/hardhat.config.js:15–21`).
- **Sepolia as the witness** rather than mainnet: free test ether, public explorer, the same EVM; the harness
  validates a thesis-critical subset of three standards (ERC-1056, ERC-725xy, CVIN-Combined) and records
  transaction hashes anyone can check (`SEPOLIA_VALIDATION.md` §"What this is").
- **A consortium chain as the deployment design** because vehicle identity has an issuer (a road authority, a
  manufacturer) and a fee-free, permissioned chain fits a regulated fleet; the decision is recorded as design
  (atlas SOL-02, IMP-L4.1-01), not as a measurement.

## 5. The standard build and its consequences

The standard build is "an EVM chain as the ledger": any client that conforms to the execution specification. The
consequences below are of that choice, observed on Hardhat and carried to the target.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **Gas is exact and portable.** For fixed bytecode, calldata, pre-state and fork, every conforming client charges the same gas. | good: a result measured in seconds in process is a claim about every EVM chain | #25 (σ = 0 over 30 runs); #39 (HTTP-RPC run: every gas value identical to in-process on 491 cells) |
| S2 | **Latency and finality are not portable.** They belong to the client, the host and the consensus. | bad for any claim beyond "lower bound"; the register forbids comparing a tag's figure with another tag's target | register §1 rules; guide rule 1.1.7 |
| S3 | **Intrinsic gas depends on calldata zero bytes.** A random address or signature moves a cell by multiples of 12 gas. | depends: exact only with seeded or declared inputs | #47 (52,582–52,606 over seeds 1–30); #22 (54,844–54,868); AR-18 |
| S4 | **Storage is the cost.** A zero-to-nonzero SSTORE dominates every write; the gas ladder of BP-106 is a ladder of slots. | good for an event-log design (W-14: 8 such writes over 17 events) and bad for state-heavy ones (ERC-721: 92; ERC-725: 83) | #30 |
| S5 | **Logs are cheap and unreadable by contracts.** An event costs a fraction of a slot and no contract can read it back. | depends: W-14's attributes; W-25's workaround | #49 (U3: 1 SSTORE, 288 B of log on ERC-1056) |
| S6 | **Contract size is capped at 24,576 bytes on a public chain (EIP-170).** | bad for the heaviest standards unless split or proxied | `hardhat.config.js:57` (disabled here); atlas IMP-L4.3-02 |
| S7 | **Chain id is an identity.** Signatures that omit it replay across chains with the same contract address. | bad where omitted | D52 (W-14); W-23 binds it |
| S8 | **Chain time is the proposer's.** `block.timestamp` is honest within client rules, not a clock. | depends: expiry and deadlines are chain-time; a verifier's wall clock must not substitute for it | D51 (fixed), D63 (residual) |
| S9 | **Capacity is a block gas limit times a block interval.** On automine there is no interval, so throughput figures here are client throughput, not chain throughput. | bad for any TPS claim | `meta.json` `scenarioSeconds.throughput`; atlas PF-49 (both parameters design) |
| S10 | **Admission is governance.** Who may deploy, issue and attest is a contract role on a public chain and a permissioning rule on a consortium one. | depends | atlas IMP-L4.2-01 to -03 |
| S11 | **Fees are a market on a public chain and zero on a consortium one.** | depends: USD figures are estimates with a date | #20 (E) |

## 6. Our build against the standard

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | standard EVM semantics through Hardhat's EthereumJS EVM; no fork, no custom precompile | `hardhat.config.js` | portability of every gas figure (S1) | nothing measured about consensus |
| changed (instrument) | automine, one process, no peers | `hardhat.config.js:55–58` | seconds per full run; exact receipts; tracing | no finality, no liveness (S2) |
| changed (instrument) | `allowUnlimitedContractSize: true` | `:57` | ERC-725xy and ERC-735 measured as written | deployability caveat (S6) |
| changed (instrument) | five compiler entries, 0.8.24 with `viaIR` for the measured contracts | `:8–53` | one toolchain for every standard | `viaIR` makes bytecode and gas depend on the optimizer's IR pipeline; pinned, recorded |
| added | interval mining at 1,000 ms on the testbed chain, chain id 1337 | `cv2x-testbed/hardhat.config.js:15–21` | a block time for the freshness experiments | two chain ids in one repository; the register names which rows use which (§1.1) |
| added | run stamps that record client, compiler, fork, block gas limit, automine and the measured tree's hash with every run | `results/metrics/latest/meta.json`; W-32 | a number never travels without its conditions | — |
| added | a public-witness harness with a 100-gas calldata tolerance | `scripts/validate_sepolia.js:59`, `:564–583` | an external-validity check anyone can verify on an explorer | pending an RPC URL and a funded key; not run |
| designed, not built | Besu/QBFT consortium, Ganache service, ns-3 radio | `V2_DESIGN.md:385–396`; `docker-compose.yml:71–78` | a named deployment target for the inheritance argument | every consensus-level property is design, not evidence |
| omitted | EIP-1559 fee modelling, L2 fee modelling, mempool behaviour | — | — | cost in money is an estimate (#20) |

### 6.1 Security goals, this build

| Goal | Met by the environment? | Evidence |
|---|---|---|
| T1 chain integrity (ordering, finality, immutability) | assumed for the target; trivially true and untested on automine | inheritance document §2; atlas PF-39 |
| G1, G4 (the checks run as written) | yes: deterministic execution | #28 (43/43 defended, every revert with its documented reason) |
| G3 replay across chains | only where the application binds the chain id | D52; `MOBIVIDRegistryV2.sol:439` |
| G5 Sybil cost | the environment prices creation in gas; whether that is a cost depends on the fee regime (zero on a consortium chain) | #25 (cost proxies); atlas IMP-L4.1-01 |
| G7 confidentiality | none: everything on the chain is public to A4 | threat model A4 |

### 6.2 Research questions and hypotheses

| Question | What this component contributes | Rows |
|---|---|---|
| RQ1 cost (H1) | the instrument every gas figure is read on; the determinism that lets a single exact value stand for a cell; the calldata rule that turns random inputs into ranges | #25, #22, #47, #39 |
| RQ2 security (H5) | the floor every substrate inherits equally (so inheritance does not rank them; cost, latency and application-layer barriers do) | inheritance document §5 |
| RQ4 real-time V2V (H3) | the chain-backed part of the verify path (a full refresh is five RPCs, 14.284 ms median at k = 1 on a local node; a probe one call, 3.035 ms); the finding that the identity cost at message time must be off chain | #32, #37 |
| External validity | pending: the Sepolia witness (M2) | register §1, "not yet run" |

## 7. Detail

### 7.1 The measured instrument, field by field

| Condition | Value | Recorded in |
|---|---|---|
| client | Hardhat Network 2.28.6, EthereumJS EVM | `meta.json` `hardhat`; `package.json` |
| chain id | 31337 (contracts tree); 1337 (testbed tree) | `hardhat.config.js:56`; `cv2x-testbed/hardhat.config.js:16` |
| compiler | solc 0.8.24, optimizer 200 runs, `viaIR`, target `cancun` | `hardhat.config.js:11–19`; `meta.json` `solc`, `optimizerRuns`, `viaIR`, `evmVersion` |
| executing fork | the client default (`osaka` in the harness meta) | `MEASUREMENT_CONDITIONS.md` §5.A; `meta.json` `network.hardfork` |
| mining | automine (contracts); automine plus a 1,000 ms interval (testbed) | `meta.json` `network.automine`; `cv2x-testbed/hardhat.config.js:17–20` |
| block gas limit | 60,000,000, read from the node | `meta.json` `network.blockGasLimit` |
| contract size | unlimited | `hardhat.config.js:57` |
| accounts | the Hardhat default mnemonic for roles; fresh keys `sk_i = keccak256(abi.encode("cvin-bench/fresh-key/v1", 42, i))` in the harness; `CVIN_SEED` for the sandbox | `meta.json` `conditions.freshKeys`; `sandbox/lib/determinism.js` |
| library | OpenZeppelin 5.0.2 | `package.json:78–79` |

### 7.2 How a gas figure travels from this environment to another

Execution gas is the same on every conforming client for the same bytecode, calldata, pre-state and fork.
Intrinsic gas is 21,000 plus calldata (4 gas per zero byte, 16 per non-zero) plus, for a deploy, the initcode
terms; the harness separates the two (`gasExecution = gasUsed − intrinsic`, §5.B) and flags only execution gas as
deterministic. A new network means new addresses and pre-state, so the Sepolia harness compares within a 100-gas
calldata tolerance and expects execution gas exact (`validate_sepolia.js:59`, `:564`). The dry run of that harness
on Hardhat reproduces the baseline exactly on almost every operation (`SEPOLIA_VALIDATION.md` §"Dry-run").

### 7.3 What the environment does not reproduce

| Property | Measured here | On the target |
|---|---|---|
| confirmation latency | the local JSON-RPC hop only (≈1–2 ms per call on localhost, M1-H/HTTP) | block interval plus propagation plus finality rule |
| throughput | 200 queued transactions on one node, 3 bursts | block gas limit over block interval, under consensus |
| finality | immediate (one block per transaction) | QBFT: 2f+1 commit seals; Gasper: epoch pairs (atlas ALG-20, ALG-20c; standard text, not verified in this repository) |
| fees | `gasPrice` local; USD a dated estimate | a market, or zero on a consortium chain |
| censorship, reorganisation, validator misbehaviour | not exercised | the target's |

### 7.4 Defects in this component

| Defect | What | Status |
|---|---|---|
| D45 | gas determinism stated without "for fixed inputs" | fixed (rule and statements qualified; ranges over declared seeds) |
| D51 | key validity against the verifier's wall clock instead of chain time | fixed (one `eth_getBlockByNumber` per full resolution) |
| D63 | the probe path's residual: an expired key kept until the next full resolution if the chain clock jumps more than the margin | open; test-chain condition only |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `compile` | that the pinned compiler and settings build every contract | the compiled artifacts CI checks against the testbed's tracked ones | `stack/runs/2026-12-12T09-09-10Z_quick`: "Nothing to compile" (a warm cache); the environment header records Node v22.23.5, Hardhat 2.28.6 |
| `gas-benchmark` | that this host's EVM reproduces the table (the portability claim S1, on a different host and Node version from the run of record) | #25 (Node v22.22.0 at the run of record) | identical in every one of 122 gas cells |
| `hardhat-tree` | the L1 report's 636 cells under `CVIN_SEED=1` | `sandbox/grand/report/L1-asymmetry.json` | identical in every cell |
| `freshness-k`, `testbed-tests` (`standard`, `full`) | a node the runner starts on `rpc_port`; chain-backed verification cost | #32, #37 | the run's own figures, compared within the run |
| the Sepolia witness | not a runner stage: needs `SEPOLIA_RPC_URL` and a funded key | none (M2 not run) | — |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,gas-benchmark          # does your EVM reproduce the table?
python3 stack/run_stack.py --profile standard --only freshness-k --set rpc_port=8551
cd 1_blockchain-identity && npx hardhat clean && npx hardhat compile             # a cold build, to see the pinned compiler run
cd 1_blockchain-identity && npx hardhat run scripts/validate_sepolia.js           # the witness harness as a dry run on Hardhat
cd 1_blockchain-identity && npx hardhat node --port 8545                          # a localhost node (M1-H/HTTP condition)
```

What moves with the host: every latency (chain hops included) and the seconds per stage. What must not move:
any gas cell, provided the toolchain matches (`solc 0.8.24`, optimizer 200, `viaIR`, Hardhat 2.28.6, OpenZeppelin
5.0.2). If a cell moves, compare the `metadata` block of the run's `gas_benchmark.json` with the committed one
before anything else. To run the real witness: set `SEPOLIA_RPC_URL` and `PRIVATE_KEY` in
`1_blockchain-identity/.env` and follow `SEPOLIA_VALIDATION.md`; expect execution gas exact and `gasUsed` within
100 gas.

## 10. Open items

- The Sepolia run (M2): waits on an RPC URL and a funded test key from the author; the only legitimate source of
  "resolution with a blockchain lookup" latency (register §1).
- The consortium design (Besu/QBFT, free gas, node permissioning) is design only; no genesis, no trace.
- The compile-target/execution-fork difference is recorded, not resolved (§5.A).
- D63 (probe path under a jumping chain clock).
