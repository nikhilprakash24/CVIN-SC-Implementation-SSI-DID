# 6 — The CVIN Consortium Network

**Author:** Nikhil Prakash (MASc, UBC ECE). **Opened:** 2026-12-12. **Plan:** `docs/PLAN_CONSORTIUM_CHAIN.md`.
**State:** stages S0 and S1 of the plan are built. The identity contracts are not deployed here yet (stage S2).

A private EVM chain on the Besu client with QBFT consensus: four validators, one member node and one read gateway.
It is the first chain in this repository that is not a single local Hardhat node.

**Every institution here is fictional, and every key is a public test key** derived from a label in
`network/spec.json`. This is a test network. Nothing in this directory onboards a real body.

## Run it

```bash
pip install web3==8.0.0 eth-account==0.14.0 pytest==9.1.1     # the versions of ci/requirements-ci.txt
python3 6_consortium-network/toolchain/fetch.py                # client and Java runtime, checksum-verified
python3 6_consortium-network/network/netctl.py up              # six nodes on 127.0.0.1
python3 6_consortium-network/network/netctl.py status
python3 6_consortium-network/network/netctl.py down
python3 -m pytest 6_consortium-network/tests -q                # brings its own network up and down; about 5 minutes
```

The fetch needs linux-x64 for the pinned Java runtime. Elsewhere, install Java 25 and set `CVIN_JAVA_HOME`.

## What is here

| Path | What it is |
|---|---|
| `toolchain/versions.json` | the pinned client and runtime, each with its SHA-256 |
| `toolchain/fetch.py` | downloads, verifies and unpacks them into `.toolchain/` (not tracked); refuses a wrong checksum |
| `network/spec.json` | the network: chain id, consensus settings, the six nodes and their fictional institutions |
| `network/genesis.json` | generated from the spec by `network/make_genesis.py`; `--check` fails when it is stale |
| `network/keys.py` | the test-key derivation |
| `network/netctl.py` | up, down, status, reset; also the `Network` class the tests use |
| `ledger/ledger_target.py` | `LedgerTarget`: deploy, transact, read, and `describe()` for result stamps |
| `tests/` | the S0 and S1 gates |

## The network

| Setting | Value |
|---|---|
| Chain id | 1129728334 (`0x4356494e`); absent from the public chain list on 2026-12-12 |
| Consensus | QBFT, validators chosen in block headers (the validator contract of decision C-3 arrives in S3) |
| Validators | four, one each for a regulator, a manufacturer, a road authority and an insurer |
| Block period | 2 s |
| Fees | none: zero base fee, zero minimum gas price, no account is funded |
| Fork at genesis | Osaka, the fork the local Hardhat chain executes under |
| Peering | static; discovery off; everything on 127.0.0.1 |
| Gateway | read methods only, and an empty account allowlist so it refuses submitted transactions |

## What the tests show

| Gate (plan §9) | Test |
|---|---|
| The fetch refuses a wrong checksum | `test_toolchain.py` |
| The committed genesis is the spec's, and its consensus field is what the client encodes | `test_genesis.py` |
| Blocks advance on every node; all four validators propose | `test_network.py` |
| An unfunded account transacts; every node sees the same receipt | `test_network.py` |
| The gateway refuses writes and serves no administrative method | `test_network.py` |
| One validator stopped: blocks continue | `test_z_faults.py` |
| Two stopped: no block in 30 s; restarted: blocks resume on one chain | `test_z_faults.py` |
| Deploy, transact and read through `LedgerTarget`; its stamp names the network | `test_ledger_target.py` |

## Limits, stated

- All six nodes share one host, one clock and one disk. No latency from this network is a result (condition `MC-L`,
  `docs/MEASUREMENT_CONDITIONS.md`).
- The fault tests assert counts of blocks inside generous waits. They measure no recovery time.
- The gateway's refusal of writes is a rule of that node. A transaction sent to another node is accepted.
- No account or node allowlist is enforced on validators or the member node yet. Governance arrives in S3.
- No test here has run on separate machines, under load, or across a client upgrade.
