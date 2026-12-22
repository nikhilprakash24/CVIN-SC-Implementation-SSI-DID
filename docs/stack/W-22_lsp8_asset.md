# W-22 — LSP8 identifiable digital asset

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract (representative implementation)
**Standard:** LUKSO LSP8 Identifiable Digital Asset (representative subset; no LUKSO package); ERC725Y-style per-token data (style only) · **Code:** `1_blockchain-identity/contracts/LSP8/CVINVehicleLSP8.sol`; adapter `sandbox/options/lsp8/adapter.js` · **Register rows:** #25, #28, #34, #35, #36, #53 · **Drawings:** BP-106 · **Atlas:** — · **Defects:** D12 (second half fixed by K-8; rest open), D13 (fixed)
**Runner stages:** `hardhat-tree`, `gas-benchmark` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

A token whose id is derived from the vehicle itself. In LSP8 every token has a 32-byte identifier and its own
key-value store, so a vehicle can be the token `keccak256(normalised VIN)` and every fact about it a key under that
token. The repository's `CVINVehicleLSP8` is that collection: the contract `owner` is the issuing authority (mints,
revokes, writes data); the token owner is the vehicle owner (transfers). The contract describes itself as a
"REPRESENTATIVE IMPLEMENTATION" (`CVINVehicleLSP8.sol:18–47`): the views, the five-argument `transfer`, the
`Transfer` and `TokenIdDataChanged` event shapes and the per-token data functions with LSP8 signatures; **omitted**
are the LSP1 universal-receiver hooks, operator management, the collection-level ERC725Y store, LSP4 metadata keys
and ERC-165 registration. **Its gas is a lower bound** (#25 note).

Precisely: `_tokens[tokenId]` holds the owner and a `generation` packed in one slot (`:97–107`);
`_tokenIdData[tokenId][generation][key]` holds the data (`:117`). `mintVehicle(owner, vin)` normalises the VIN,
mints `tokenIdForVIN(vin)` and writes `DATA_KEY_VIN` (`:258–275`); `transfer(from, to, tokenId, force, data)` by the
token owner (`:338`); `revokeVehicle` burns and bumps the generation, so the token's data becomes unreachable (`:374–382`,
review-2 K-8); `setDataForTokenId` and the batch variants write the current generation (`:400`, `:431`).

## 2. Why it is secure

**The guarantee.** Only the authority mints, revokes or writes data; only the token owner moves the token; a burned
token's data is unreachable through the getters; and the token id is the hash of the normalised VIN, so one VIN is
one token.

**What it rests on.**

- *Authority gate (G1, G4 against A2).* `onlyOwner` on `mintVehicle`, `setDataForTokenId`, the batch write and
  `transferOwnership` (`:177`, `:258`, `:400`, `:431`, `:469`); `revokeVehicle` admits the authority or the token
  owner (`:376`). The harness's four applicable cells revert (`attack_results.csv`, LSP8 row 4/4; #28).
- *Token-owner transfer (G1).* `transfer` requires `msg.sender == tokenOwner == from`, `to` non-zero and not
  `from`, and with `force == false` a recipient with code (`:346–351`).
- *VIN normalisation and uniqueness (G5, D13).* `_normalizeVIN` (`:300–310`); `mintVehicle` requires the token not
  to exist (`:270`), so the lower-cased twin cannot mint a second identity.
- *Generation-scoped data (K-8).* A re-mint after a revoke starts with an empty store under a new generation
  (`:98–100`, `:382`).
- *Ledger properties (T1)* inherited (W-27).

**Where the guarantee stops.**

| Boundary | What it means | Where recorded |
|---|---|---|
| The token moves with the holder's key | a stolen vehicle key moves the whole identity; matrix Identity theft VULNERABLE (G8 not met) | matrix; `:338` |
| No LSP1 probing | `force == false` only checks that the recipient has code; a token sent to a contract that cannot move it, the collection itself included, is stuck | header `@custom:security`; D12 rest |
| `DATA_KEY_VIN` is an ordinary key | the authority can overwrite it, after which the stored VIN no longer hashes to the token id | D12 rest; demo `vin-linkage.js` |
| Plaintext VIN | stored under `DATA_KEY_VIN` and emitted; matrix Privacy VULNERABLE (G7 not met) | `:275`; matrix |
| Signatures in data are a convention | the chain never verifies an attestation stored in a data slot; a forged one is stored too | demo `claims.js`; option README |
| Old data survives in storage and logs | the generation bump hides it from the getters only | header `@custom:security` |
| The token owner can burn their own identity | — | header; `:376` |
| Recovery is authority-mediated | revoke and re-mint the same token id to a new owner; matrix Recovery PARTIAL | matrix |
| Anyone who knows a VIN can compute the token id | the identifier is derivable, which is also its convenience | header |

## 3. Why it is needed

The comparison needs the design in which the identity is a token *with its own data store*, so that attributes,
attestations and the VIN all live under one derivable identifier and a verifier reads them in one call (RQ1, RQ3).
LSP8 is the standard that pairs a non-fungible token with per-token key-value data; ERC-721 (W-16) stores records in
application structs instead. Its measured place: create 152,644 gas, attribute write 55,133 (#25), lifecycle 1,508,413
(three events not applicable), 1.44× ERC-1056 (#35). What breaks without it: the data-under-token design would have
no representative on the bench, and the LUKSO ecosystem, which builds identity on it, no point of comparison.

## 4. Why this choice

One of the nine substrates (`COMPOSITION.md` Part I). The decision to write a representative subset rather than
import `@lukso/lsp-smart-contracts` is recorded in the header: a self-contained contract "for gas benchmarking, not a
spec-complete one" (`:36–37`), so the omissions are declared and the gas is a lower bound. The alternative, the full
package with LSP1 hooks and operators, would have measured the receiver-notification protocol the vehicle setting
does not use.

## 5. The standard build and its consequences

The standard build (standard text as the contract header and
`docs/smart-contracts/03-token-standards-erc721-erc1155-lsp8.md` summarise it; not verified in this repository
beyond that): `bytes32` token ids; `totalSupply`, `balanceOf`, `tokenOwnerOf`, `tokenIdsOf`; `transfer` and
`transferBatch` with a `force` flag and a `data` payload; operators (`authorizeOperator`, `revokeOperator`,
`isOperatorFor`, `getOperatorsOf`); per-token data with batch variants; LSP1 universal-receiver notification of
sender and recipient; a collection-level ERC725Y store with LSP4 metadata keys; ERC-165 id `0x3a271706`.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **The identifier is derivable before the mint** (`tokenIdForVIN` is pure), the closest a token gets to a counterfactual id; but nothing exists until the transaction. | good | `:232`; option README |
| S2 | **Data lives under the token.** One getter per fact; batch reads; the latest value per key only. | good for reads; bad for history (odometer rollbacks are accepted; history is in logs) | `:417`, `:453`; README |
| S3 | **Transferable by the holder.** The identity moves with the key. | bad for G8 | matrix Identity theft VULNERABLE |
| S4 | **Recipient notification (LSP1)** protects against tokens sent to contracts that cannot handle them. | good in the standard; **omitted here**, so `force=false` protects less | header; D12 rest |
| S5 | **Operators** let marketplaces or agents move tokens. | depends; **omitted here** | header `@custom:security` |
| S6 | **Creation is a mint by the authority**: 152,644 gas; the collection is deployed once (1,670,271). | good for cost | #25 |
| S7 | **No signatures, no claim model.** Attestations are data values; the chain checks nothing about them. | bad for veracity | L1 N/A reasons: `key-or-delegate`, `signed-op`; `addDelegateOrClaim` null in the benchmark |
| S8 | **A burn ends the token id**; a re-mint of the same id is possible. | depends | `:374`; K-8 |

## 6. Our build against the standard

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | `bytes32` ids; the views; five-argument `transfer`; the `Transfer(operator, from, to, tokenId, force, data)` and `TokenIdDataChanged` shapes; per-token data with batch variants | `:198–222`, `:338`, `:400–460` | LSP8-shaped reads and writes | — |
| omitted | LSP1 hooks (`force` only checks code), operators, `transferBatch`, collection-level ERC725Y, LSP4 keys, ERC-165 | header `:36–45` | a small contract; gas a lower bound | the stuck-token case; no delegation of moves |
| added | `mintVehicle`, `revokeVehicle` (authority or token owner), `tokenIdForVIN`, `exists`, `DATA_KEY_*` constants | `:232–275`, `:374` | a vehicle identity on the standard | plaintext VIN; owner self-burn |
| added | generation-scoped data (K-8) | `:97–117`, `:382` | a re-minted VIN inherits nothing | old values stay in storage |
| added | VIN normalisation (D13) | `:300` | one VIN, one token | check digit not verified |
| added | hand-written `owner` / `transferOwnership`, no renounce; an extra generic `DataChanged` without tokenId | `:469`; header | tooling | `DataChanged` is ambiguous across tokens |
| changed | data keys are plain `keccak256("CVIN_…")`, not LSP2-encoded | `:72–81` | simplicity | LUKSO tooling does not decode them |

**Security goals, this build**

| Goal | Verdict | Evidence |
|---|---|---|
| G1 authenticity | met | harness 4/4 (#28) |
| G2 non-forgeability of claims | not met on chain (attestations are unverified data) | demo `claims.js` |
| G3 replay | not applicable (no signatures) | matrix Replay N/A* |
| G4 authorisation | met (authority; token owner for transfer) | `:177`, `:347` |
| G5 Sybil cost | met (authority-gated; token id unique per VIN) | matrix Sybil DEFENDED |
| G6 recoverability | partial (authority revokes and re-mints) | matrix Recovery PARTIAL |
| G7 PII | not met | matrix Privacy VULNERABLE |
| G8 theft resistance | **not met** (transferable by the holder) | matrix Identity theft VULNERABLE |

**Research questions and hypotheses**

| Question | Contribution | Rows |
|---|---|---|
| RQ1 cost (H1) | create 152,644; attribute 55,133; lifecycle 1,508,413 (three n/a), 1.44× ERC-1056; dominated on cost by ERC-1056, its wrapper, ERC-1155 (#36) | #25, #35, #36 |
| RQ2 security (H5) | the token-with-data pole: good Sybil, no theft resistance, partial recovery | #28; matrix |
| RQ3 compliance | no DID method (`did:cvin:lsp8:…` formed by the adapter); LUKSO tooling reads the shape but not the keys | option README; rubric |
| H4 MOBI VID | Set A 8/11, Set B 3/4 (no V1) | #53 |

## 7. Detail

**State.** `_tokens[tokenId] = {owner, generation}` in one slot (`:104–107`); `_tokenIdData[tokenId][generation][key]`
(`:117`); per-owner token lists maintained by `_addTokenTo` / `_removeTokenFrom` (`:481–490`). The harness lifecycle
makes 42 zero→nonzero SSTOREs (`tables/lifecycle_totals.csv`).

**Token id and normalisation** (`:232`, `:300`): `tokenId = keccak256(bytes(upper-cased VIN))`; 17 characters from
the allowed set, no I, O, Q; an off-chain verifier must upper-case before hashing exactly as the contract does.

**Transfer** (`:338–352`): token owner only; `force == true` allows an EOA recipient; `force == false` requires code
at `to` and probes nothing else.

**Revoke and generation** (`:374–382`): burns (`Transfer` to zero, `VehicleRevoked`) and increments `generation`, so
`getDataForTokenId` reads an empty store and a later `mintVehicle` of the same VIN starts fresh.

**Measured operations** (`gas_benchmark.json`, #25): deployRegistry 1,670,271; createIdentity 152,644;
updateAttribute 55,133; addDelegateOrClaim null (not supported in this representative implementation); revoke 42,116;
transferOwnership (`transfer`) 80,568. L1 (`L1-asymmetry.md`): create 152,644; controller change and transfer 80,568;
attribute 100,346; claim 148,879 (the adapter stores a signed attestation under `DATA_KEY_INSPECTION`); revoke
42,116; key-or-delegate and signed-op not applicable. Harness (`tables/crud_gas.csv`, #34): C1 135,544; U3 100,574;
V3 54,893; V5 32,231; U2, D1, V1 and P1 not applicable.

**Defects.** D13 fixed (normalisation; regression `vinNormalisation.regression.test.js`); D12's second half fixed by
K-8 (generation); D12 rest open: `DATA_KEY_VIN` overwritable by the authority; `force=false` to the collection itself
succeeds.

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | `CVINVehicleLSP8.test.js` and the normalisation regression; L1 mechanisms for `lsp8`; four security cells | `L1-asymmetry.json`; `attack_results.csv` 4/4 (#28) | `stack/runs/2026-12-12T09-09-10Z_quick/REPORT.md`: 564 passing; L1 report identical in every cell |
| `gas-benchmark` | the LSP8 column | #25 | same run: identical in every cell |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only compile,hardhat-tree,gas-benchmark
cd 1_blockchain-identity && npm run test:lsp8
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/lsp8/demos/revocation.js   # burn, generation bump, re-mint with an empty store
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| `seed` (`CVIN_SEED`) | fixture keys | nothing | every gas cell; the verdicts |
| the host | — | nothing | every gas cell |

## 10. Open items

- D12 rest: VIN immutability under `DATA_KEY_VIN`; the stuck-token case without LSP1; the author's decision.
- Carried caveats: representative subset, gas a lower bound; transferable identity (G8); plaintext VIN; attestations
  unverified on chain; old data survives the generation bump in storage and logs.
