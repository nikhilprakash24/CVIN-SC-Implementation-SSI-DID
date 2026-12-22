# W-18 — ERC-725 X/Y account

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** ERC-725X (generic executor: CALL, CREATE, CREATE2, STATICCALL, DELEGATECALL) and ERC-725Y (generic key/value store), the LUKSO-maintained form · **Code:** `1_blockchain-identity/contracts/ERC725xy/CVINVehicleERC725XY.sol` (505 lines), `CVINExecuteTarget.sol` (test target); adapter `sandbox/options/erc-725xy/adapter.js`, `1_blockchain-identity/benchmarks/adapters/erc725xy.adapter.js` · **Register rows:** #25, #34, #35, #36, #53, #54 · **Drawings:** BP-106 · **Atlas:** IMP-L5.1-02 · **Defects:** D24 (open, author decision)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

The modern account design: the vehicle is a smart account that can hold ether, call other contracts, deploy contracts of its own, and keep any number of named values that other contracts can read. Its address is the identifier; one owner is the controlling key; the VIN and birth attributes are entries in its store.

Precisely: `CVINVehicleERC725XY` (`CVINVehicleERC725XY.sol:69`) has `_owner` (`:100`) and `_store` (`:103`). The Y half: `getData` (`:193`), `getDataBatch` (`:200`), `setData` (`:219`), `setDataBatch` (`:227`), event `DataChanged` (`:138`), plus the vehicle keys `VIN_KEY`, `MAKE_KEY`, `MODEL_KEY`, `YEAR_KEY` (`keccak256("cvin:…")`, `:90–96`) with `setVehicleBirthAttributes` (`:262`) and `getVehicleVIN` (`:277`). The X half: `execute` (`:291`) and `executeBatch` (`:309`) over five operation types, dispatched by `_execute` (`:340`) to real `call`, `staticcall`, `delegatecall`, `create` and `create2` (`:373–460`), with revert data bubbled up (`:466`) and ERC-165 ids for 165, 725X and 725Y (`:499`). Ownership: `owner`, `transferOwnership`, `renounceOwnership` (`:166–184`). It was added in v0.8.0 to close the last missing standard (`INVENTORY.md`).

## 2. Why it is secure

**The guarantee.** Only the owner writes the store or executes; every stored value is readable by any contract in one call; a failed call reverts the whole operation with the callee's reason.

**What it rests on.** `onlyOwner` (`:142`) on `setData`, `setDataBatch`, `execute`, `executeBatch`, `transferOwnership`, `renounceOwnership`; parameter guards per operation type (CREATE and CREATE2 need a zero target; STATICCALL and DELEGATECALL need zero value; `:340–371`); `_verifyCallResult` bubbling (`:466`). Harness: the per-option suite covers all five operations, batches, the store and ownership; ERC-725xy is not in the security harness (TDP finding F-3: "not in harness"), so no attack cells are reported for it.

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| Unrestricted DELEGATECALL | a benign-looking target can overwrite slot 0 (`_owner`) or the store; spec-conformant, and it bricks the identity | `:63`; D24 |
| `executeBatch` does not reconcile `msg.value` with the sum of values (the reference does) | ether accounting is the caller's | `:64` |
| No reentrancy guard | protection is owner-only access | `:65` |
| `setData` is payable | an attribute write can carry ether into the account by mistake | `:65`; option README |
| The VIN is freely rewritable and duplicable across accounts | no uniqueness, no immutability, no index | D24; option README |
| No expiry, no claims, no delegate model | a cleared key is indistinguishable from a never-set one | L1 N/A reasons |
| No `changed` pointer | history is a log scan; `Executed` carries only the 4-byte selector | option README |
| Single-step `renounceOwnership` | freezes an account that keeps asserting its VIN | group document §2 |

## 3. Why it is needed

As the account that can *act*: pay a toll, call a charging contract, deploy a child. The thesis's catalogue op X1 (`execute`) is native only here and on ERC-4337 (#54: 39,328 gas against 39,242). And as the storage-readable comparator: `getVehicleVIN` is an on-chain read, where ERC-1056's attributes are events (W-14 S4). It gives the read-path frontier its second member: "cost + read path = ERC-1056, wrapper, ERC-1155, ERC-725xy" (#36).

## 4. Why this choice

Built because ERC-725's current form is X/Y and v0.8.0 lacked it; built faithfully by hand rather than inherited because the reference package calls OpenZeppelin 4's three-argument `verifyCallResult` and the project pins OpenZeppelin 5.0.2 (`:29–53`; group document, standards table).

## 5. The standard build and its consequences

The standard build is the LUKSO `ERC725X` and `ERC725Y` contracts: five operation types, batch variants, `DataChanged`, ERC-165 ids `0x7545acac` and `0x629aa694` (group document, standards table). Consequences:

| # | Consequence | Direction | Evidence or source |
|---|---|---|---|
| S1 | Creation is the heaviest of the nine: deployment plus the VIN key, 1,680,816 gas. | bad | `gas_benchmark.json` (#25: second to ERC-735) |
| S2 | Attributes are storage, readable by contracts, and cost a cold slot each: `setData` 49,937. | good for reads; the price of storage | `gas_benchmark.json`; L1 attribute 95,166 (with the key's first write in the mechanism) |
| S3 | The account can call, deploy and pay: identity-dependent actions need no second contract. | good | demo `signed-execution.js`; #54 X1 |
| S4 | DELEGATECALL is an executor opcode the owner may point anywhere. | bad (D24) | `:63` |
| S5 | Control rotates with `transferOwnership`: 28,834 gas; the identifier is stable. | good | `gas_benchmark.json` |
| S6 | No delegate, claim or revocation primitive. | bad for identity semantics | `gas_benchmark.json` addDelegateOrClaim and revoke null |
| S7 | Lifetime 2,956,507 gas over 17 events (two events not applicable), 38 zero→nonzero SSTOREs. | bad | #35; `lifecycle_totals.csv` |
| S8 | Data keys are plain `keccak256` strings, not LSP2 JSON-schema keys. | bad for LUKSO interoperability | group document, 725Y row |

## 6. Our build against the standard

### 6.1 Kept, changed, added, omitted

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | all five operations with the real opcodes; batch; revert bubbling; CREATE2 salt from the trailing 32 bytes of `data`; the ERC-165 ids | `:340–504` | fidelity | — |
| kept | `getData`/`setData` and batches; `DataChanged` | `:193–258` | fidelity | — |
| changed | plain `onlyOwner` and `require` strings instead of `OwnableUnset` and custom errors; no LSP20 reverse verification | `:142`; group document | no OZ 4 dependency | different revert data from the reference |
| added | the four vehicle keys, `setVehicleBirthAttributes`, `getVehicleVIN` | `:90–96`, `:262`, `:277` | a birth record in four writes | no uniqueness or immutability (D24) |
| added | `CVINExecuteTarget` as a test target | `CVINExecuteTarget.sol` | proves the calls are real | — |
| omitted | `msg.value` reconciliation in `executeBatch` | `:64` | — | caller's responsibility |

### 6.2 Security goals

| Goal | This build | Evidence |
|---|---|---|
| G1 authenticity | met (owner only) | per-option suite; not in the security harness |
| G2 claims | not applicable | L1 N/A |
| G3 replay | not applicable (the owner signs the outer transaction) | — |
| G4 authorisation | met for the owner; no roles | — |
| G5 Sybil cost | a deployment per identity; no issuer | `gas_benchmark.json` |
| G6 recoverability | not met | — |
| G7 PII | not met (VIN in the store, readable by anyone) | `:277` |
| G8 theft resistance | partial (a stolen owner key, or a DELEGATECALL, takes the account) | D24 |

### 6.3 Research questions and hypotheses

| Question | Contribution | Rows |
|---|---|---|
| RQ1 (H1) | the heaviest create; a cheap transfer | #25 |
| RQ2 (H5) | on the "cost + read path" frontier and the six-criterion frontier (lower-bound lifetimes, †) | #36 |
| H4 | Set A 9/12 with X1 native | #53, #54 |

## 7. Detail

### 7.1 The executor

`_execute(op, target, value, data)` (`:340`): op 0 CALL → `_executeCall` (`:373`); 1 CREATE → `_deployCreate` (`:415`, assembly `create`); 2 CREATE2 → `_deployCreate2` (`:439`, salt = last 32 bytes of `data`, address `keccak256(0xff ‖ account ‖ salt ‖ keccak256(initcode))`); 3 STATICCALL → `_executeStaticCall` (`:388`); 4 DELEGATECALL → `_executeDelegateCall` (`:401`). The `Executed` event is emitted *before* the call with the selector only (`:116`, `:486`); `ContractCreated` after a deploy (`:128`). The demo shows CALL to `CVINExecuteTarget.setValue` with `lastCaller` equal to the account, STATICCALL return data, a bubbled `willRevert`, a value transfer via `receive`, a batch, and DELEGATECALL clobbering the owner (option README).

### 7.2 The store

`_store[bytes32] = bytes` (`:103`); `_setData` (`:245`) writes and emits. A clear (`setData(key, 0x)`) refunds the slot (demo `revocation.js`). Lifetime: 38 zero→nonzero SSTOREs over 15 applicable events (`lifecycle_totals.csv`); the VID-I birth record (four keys) costs 1,963,531 including deployment (`lifecycle_gas.csv`, event 1).

### 7.3 Defects

| Defect | What | Status |
|---|---|---|
| D24 | unrestricted DELEGATECALL; payable `setData`; rewritable, duplicable VIN | open (author: document the executor hazard; VIN immutability after creation) |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | `CVINVehicleERC725XY.test.js` (all five operations, batch, store, ownership); L1 for `erc-725xy` | `L1-asymmetry.json` (create 1,730,753; controller-change 28,822; attribute 95,166; revoke 33,870; signed-op 76,352) | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: identical in every cell |
| `gas-benchmark` | the ERC-725xy column | #25: create 1,680,816; update 49,937; transfer 28,834; delegate/claim and revoke null | same |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npm run test:erc725xy
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-725xy/demos/signed-execution.js   # five operations, the DELEGATECALL clobber
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-725xy/demos/creation.js            # CREATE and CREATE2 from the identity
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` | fixture keys | nothing in gas | every cell |
| the stored value's length | `setData` gas (bytes storage grows with length) | the update cell if you change the demo's value | create |

## 10. Open items

- D24 (author decision). The executor hazard is the standard's; the VIN's mutability is this profile's.
- Not in the security harness (TDP F-3): adding its cells is a possible extension of W-30.
