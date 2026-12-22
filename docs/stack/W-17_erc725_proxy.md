# W-17 — ERC-725 proxy account

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** ERC-725 in its 2017–2018 proxy-account form (v1, superseded by the X/Y split), with an ERC-734-style key store · **Code:** `1_blockchain-identity/contracts/ERC725/CVIN_DID_ERC725.sol` (161 lines; contract `CVIN_SCBasedAccOrID_DID_ERC725Basic`); adapter `sandbox/options/erc-725/adapter.js`, `1_blockchain-identity/benchmarks/adapters/erc725.adapter.js` · **Register rows:** #25, #28, #29, #30, #34, #35, #36, #53 · **Drawings:** BP-106 · **Atlas:** — · **Defects:** D23 (open, author decision)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

The oldest of the account designs: the vehicle's identity is its own small contract, deployed once, whose address is the identifier and whose owner is the controlling key. The contract keeps a list of keys with purposes (management, action, claim, encryption) in the manner of ERC-734, and offers `execute` and `approve` as the standard drafted them.

Precisely: `CVIN_SCBasedAccOrID_DID_ERC725Basic` (`CVIN_DID_ERC725.sol:27`) has `_owner`, `keys` (`:61`, `Key{purpose, keyType, key}`) and `allKeys`; functions `owner` (`:75`), `transferOwnership` (`:82`), `renounceOwnership` (`:90`), `getKey` (`:102`), `getKeys` (`:110`), `addKey` (`:120`), `removeKey` (`:130`), `execute` (`:149`) and `approve` (`:158`). Every mutation is gated by an inline `msg.sender == _owner` check; the keys take no part in authorisation (group document `docs/smart-contracts/04-…md` §1). It is deliberately a skeleton: `execute` only emits `Executed` and performs no call; `approve` has an empty body (`:20`).

## 2. Why it is secure

**The guarantee.** Only the owner changes the owner or the key list, and a key's presence is readable on chain in one call.

**What it rests on.** The inline owner check on `transferOwnership`, `renounceOwnership`, `addKey`, `removeKey`, `execute` (`:82–153`); the ledger's properties (T1). Harness: four applicable cells defended (unauthorised attribute write as `addKey`, unauthorised delegate, unauthorised revocation, identity hijack; `attack_results.csv` ERC-725 4/4; #28).

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| Keys are records, not authority | a listed MANAGEMENT key cannot act; a previous owner's key stays listed after rotation | option README; group document §1 |
| `execute` is a stub | the `Executed` log is an intent a verifier cannot trust; the L1 signed-op cell (28,358 gas) is the price of an event | `:20`; D23; L1 report |
| `approve` is a public no-op | anyone may call it; nothing happens | `:20` |
| `transferOwnership(0)` unguarded | the identity can be bricked by mistake | `:21` |
| Duplicate `addKey` | a second add pushes the id twice; `removeKey` later leaves a dangling entry whose `getKey` reads zero; `removeKey` of a missing key emits `KeyRemoved` | `:22`; option README |
| No data store, no claims, no VIN | nothing about the vehicle is on chain | L1 N/A reasons for `attribute` and `claim` |
| No recovery, no identity-level revocation | `renounceOwnership` is the only exit (owner = 0 by convention) | matrix Recovery VULNERABLE* |

## 3. Why it is needed

As the per-vehicle-contract comparator: the cost of deploying one contract per identity (519,384 gas, `gas_benchmark.json`) against a shared registry, and the shape the field's "proxy identity" proposals took before ERC-725 split into X and Y. It also supplies the key-rotation cost of the account design: `addKey` 137,096 (`gas_benchmark.json`; the L1 `key-or-delegate` cell), against ERC-1056's 54,831.

## 4. Why this choice

Built because ERC-725's first form is what early vehicle-identity proposals cite; kept as a skeleton on purpose so that the measured cost is the account's shape (deployment, key storage, enumeration), not an executor's. The full account is W-18. Whether the stub should be implemented or the signed-op cell dropped is the author's decision D23.

## 5. The standard build and its consequences

The standard build is the 2017 draft: a proxy contract with ERC-734 keys, `execute`, `approve` and the `ExecutionRequested`/`Executed`/`Approved` events (standard text; not verified in this repository beyond the group document's summary). Consequences, as observed here:

| # | Consequence | Direction | Evidence or source |
|---|---|---|---|
| S1 | Creation is a deployment, paid once per identity; no shared registry, so nothing indexes vehicles. | bad for cost; neutral for Sybil (anyone may deploy) | `gas_benchmark.json` createIdentity 519,384 (deployRegistry null); matrix Sybil PARTIAL |
| S2 | The identifier is stable (the contract address); the controller rotates with `transferOwnership`. | good | `:82`; L1 controller-change 28,378 |
| S3 | Keys are storage records with an enumeration array; adding costs 137,096, removing compacts the array (O(n)). | bad | `gas_benchmark.json`; `:130` |
| S4 | A removed key is an O(1) read (`getKey`); no expiry. | good for the read; bad for time-boxed keys | option README |
| S5 | The draft's `execute`/`approve` flow needs ERC-734 purposes to mean anything; without them the flow is a shape. | bad | D23 |
| S6 | Lifetime cost is the second highest: 3,155,103 gas over 17 events, 83 zero→nonzero SSTOREs. | bad | #30, #35; `lifecycle_totals.csv` |
| S7 | Per-identity contracts cannot share one deployment's state; every vehicle re-pays the bytecode. | bad at fleet scale | `gas_benchmark.json` |

## 6. Our build against the standard

### 6.1 Kept, changed, added, omitted

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the v1 surface: `getKey`, `addKey`, `removeKey`, `execute`, `approve`, `KeyAdded`/`KeyRemoved`/`Executed` | `:102–158` | the shape the benchmark compares | — |
| changed | a single `_owner` plays the MANAGEMENT key; no `keyHasPurpose`, no `getKeysByPurpose`, no execution ids | `:29`, group document §1 | a small contract | keys do not authorise |
| omitted | the body of `execute` and `approve` | `:149`, `:158` | — | D23 |
| added | `getKeys` enumeration, `renounceOwnership` | `:110`, `:90` | — | O(n) removal |

### 6.2 Security goals

| Goal | This build | Evidence |
|---|---|---|
| G1 authenticity | met (owner only) | harness 4/4 |
| G2 claims | not applicable | L1 N/A |
| G3 replay | not applicable (no signed operation) | `attack_results.csv` — |
| G4 authorisation | met for the owner; keys carry no authority | — |
| G5 Sybil cost | partial (a deployment per identity; no issuer) | matrix Sybil PARTIAL, cost proxy 519,384 |
| G6 recoverability | not met | matrix |
| G7 PII | met (nothing stored) | matrix Privacy DEFENDED |
| G8 theft resistance | partial (a stolen owner key moves the account; no token) | matrix Identity theft PARTIAL |

### 6.3 Research questions and hypotheses

| Question | Contribution | Rows |
|---|---|---|
| RQ1 (H1) | the per-vehicle-deployment cost; 3.00× ERC-1056 over a lifecycle | #25, #30, #35 |
| RQ2 (H5) | dominated on every criterion set | #36 |
| H4 | Set A 11/11 (12/12 less X1: `execute` is a stub) | #53, #54 |

## 7. Detail

State: `_owner` (`:29`), `keys` (`:61`), `allKeys` (`:63`). Events `OwnershipTransferred` (`:35`), `KeyAdded` (`:41`), `KeyRemoved` (`:44`), `Executed` (`:50`). The adapter's key id is `keccak256(abi.encode(address))`, the ERC-734 convention (`:53`). `removeKey` swaps the last id into the removed slot and pops (`:130–147`), so `getKeys` order changes on removal. Harness C1 create 656,480 and V5 revoke 43,388 are the same contract through the harness adapter (#29; `crud_gas.csv`). A research copy without NatSpec lives in `_research-copies/ERC725/` and is not compiled (group document, "Duplicates").

Defects: D23 (open; author: implement `execute` or drop the signed-op cell).

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | the nine L1 mechanisms for `erc-725` (no per-option test folder; the security cells) | `L1-asymmetry.json` (create 519,384; controller-change 28,378; key 137,096; revoke 41,399; signed-op 28,358); `attack_results.csv` 4/4 | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: identical in every cell |
| `gas-benchmark` | the ERC-725 column | #25: create 519,384; update (`addKey` purpose 1) 137,096; claim-key (`addKey` purpose 3) 119,996; revoke 43,388; transfer 28,390 | same |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-725/demos/keys-delegates.js    # four purposes, duplicate and missing keys
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-725/demos/signed-execution.js  # the stub, observed
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` | fixture keys | nothing in gas | every cell |
| the number of stored keys | `removeKey` gas (array compaction) | the revoke cell if you add keys before removing | create |

## 10. Open items

- D23 (author decision). The L1 signed-op figure must be quoted with "the price of an event" whenever it appears.
