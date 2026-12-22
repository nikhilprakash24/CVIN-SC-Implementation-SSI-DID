# Session document — 2026-10-24 to 2026-12-22 — `claude/upbeat-hawking-9v0s2i` — contract annotation, security review and guards

**For:** the author. **Branch:** `claude/upbeat-hawking-9v0s2i`. **Commits:** `00e566d`…`7cfcdec` (PR #15, the
catalog and NatSpec), `231e4ac`…`8db13c4` (PR #24, phase 3), and the one carrying this document.
**PR:** #15 and #24, both merged to the default branch (#24 at `172a99b`); hub PR `cvin-sc#2`, open.
**After-action report:** none (report 38 on the default branch covers the NatSpec re-run of record).

## 1. In one paragraph
The brief was to annotate every smart contract and standard in the repository, then to continue through a security
review and the integration with the other lines of work. Every contract now carries NatSpec; a catalog
(`docs/smart-contracts/`) holds the long form, with standards fidelity, usage maps, diagrams and a generated API
reference. The review found and fixed two defects, each with a test that fails before the fix, and re-ran the gas
results of record that the fixes touched. Three guards went into continuous integration. A byte-identical import of
the results was prepared for the hub. The session did not change the contracts' did:ethr name encoding (see §7), and
it did not edit `docs/thesis/**` or any hub draft.

## 2. What was produced
| Output | Path | State |
|---|---|---|
| Contract catalog, docs 00–06 | `docs/smart-contracts/` | merged |
| NatSpec on every project contract | `1_blockchain-identity/contracts/**`, `5_zkp-agent-identity/contracts/`, `phase2/idtx/contracts/` | merged |
| Generated API reference | `docs/smart-contracts/api/`, `tools/make_contract_api_docs.js` | merged; `--check` in CI |
| NatSpec coverage guard | `tools/check_natspec.js` | merged; in CI |
| Bytecode manifest guard | `tools/bytecode_manifest.js`, `docs/smart-contracts/bytecode-manifest.json` | merged; in CI |
| `ZkVinGate` mutation probe | `5_zkp-agent-identity/mutate_zkvin_gate.sh` | merged; in CI |
| Resolver option for hashed names | `2_w3c-ssi-layer/did-resolution/did_resolver.py` (`decode_cvin_hashed_names`) | merged |
| Content block, security review | `content-blocks/CB-05-3-contract-security-review.md` | drafted, 2 author slots |
| Hub import, 11 files | `cvin-sc` branch `claude/upbeat-hawking-9v0s2i`, PR #2 | open, green |

## 3. What was found (results, defects, divergences)
- **Fixed:** `CVINVehicleNFT.mintVehicle` re-entrancy. `mintVehicle` stays at 545,101 gas; ERC-721 deploy moved
  2,787,276 → 2,787,288 (#25, #34; metadata hash only).
- **Fixed:** `ZkVinGate.admit` front-running. `admit` 301,163 → 301,660 gas (#58), inside Z-E3 (< 350,000). No
  circuit, key or verifier change.
- **Test gap:** 3 of 12 `ZkVinGate` mutants survived the suite at first; now 0 of 14 survive.
- **Interoperability:** the CVIN wrapper and MOBI registries key ERC-1056 names by keccak256, so a stock did:ethr
  resolver drops their delegates, keys and services. The repository resolver reads them only with the opt-in flag;
  W3C conformance (#4) is unchanged.
- **Not exploitable, after tracing:** permissionless `updateOwnershipMapping`; missing low-s checks.
- **Open, documented:** single-party Groth16 setup; instant guardian recovery in the ERC-4337 account.
- **A flaky test, fixed:** the cv2x forged-signature test rewrote only the recovery byte about 1 run in 256, so the
  "forgery" was the original signature. Not a verifier defect.
- **Divergence from the hub:** the hub's `B-G-ZK` row and draft U6 still carry the superseded 301,163 (ruling R-1 in
  `HUB_RECONCILIATION_2026-12-12.md`).

## 4. Where to continue
1. `CB-04-1-contracts-walkthrough`: cut the one-page-per-contract walkthrough from `docs/smart-contracts/01…05`
   and `docs/smart-contracts/api/`; no source re-read is needed. First command:
   `node tools/make_contract_api_docs.js --check`.
2. `CB-05-3-contract-security-review`: fill the two author slots, then set `status: author-reviewed`.
3. Hub PR `cvin-sc#2`: merge, then apply ruling R-1 to the hub's numbers-of-record register and draft U6.
4. If a follow-up build is wanted for the did:ethr names, do it as a new contract variant measured on its own
   rows, not in place (§7).

## 5. Where you add your work
| Slot | Where | What is needed | From |
|---|---|---|---|
| Proof bound to the submitter and the Steward's role | CB-05-3 §3 | One sentence | your reading of Ch. 6 §6.8 |
| Hashed did:ethr names: limitation or finding | CB-05-3 §5 | A ruling, and whether a follow-up build adopts ASCII names | ruling |
| R-1 (admit gas) in the hub | `HUB_RECONCILIATION_2026-12-12.md` | Accept 301,660 as current | ruling |
| Merge of hub PR #2 | `cvin-sc#2` | Your merge | — |

## 6. Prompts to come back with

**For a thesis-writing chat (hub drafts; paste as is).**

> Update the unified thesis for two post-freeze results from the implementation repository
> (`CVIN-SC-Implementation-SSI-DID`, default branch at or after `172a99b`; hub import
> `docs/12_spoke_import/contracts_phase3_8e804dc/`). Treat both as Lineage B indicative and cite the source commit.
> (1) `ZkVinGate.admit` with on-chain Groth16 verification costs 301,660 gas; the earlier 301,163 is superseded (claim register #58,
> `gas_zk.json`); the pre-registered limit of 350,000 still holds. The increase is the price of binding each proof to
> its submitter and action, which closes a front-running path. (2) ERC-721 deployment is 2,787,288 gas; the earlier
> 2,787,276 is superseded (#25); minting is unchanged at 545,101. Change these in draft U6 and the reading copy wherever the old
> values appear, update `numbers_of_record_v1-0.csv` row `B-G-ZK`, and do not change any other figure. Then list every
> line you changed.

**For a thesis-writing chat (new material; paste as is).**

> Using `docs/thesis-code-side/content-blocks/CB-05-3-contract-security-review.md` as the only source, write a
> section of about 400 words for the security results chapter: two defects found by annotating the contracts
> function by function, each reproduced by a failing test and fixed, with the measured cost of each fix; one
> test-gap result from mutation testing; and one interoperability finding on did:ethr name encoding. Keep every
> number and its register row exactly as given. Leave the two ⟦AUTHOR⟧ slots as slots.

**For the next Code session (this repository, from the default branch).**

> Draft `CB-04-1-contracts-walkthrough` from `docs/smart-contracts/01…05` and `docs/smart-contracts/api/`: one page
> per contract in the order of Table 4.1. Take function counts from `sandbox/grand/report/asymmetry.md` and defect
> ids from `docs/DEFECT_LOG.md`. No gas figures except those in Ch. 5 Tables 5.1–5.2. Regenerate the reading copy
> and the sessions index, and run `tools/prepush_check.sh`.

## 7. Decisions taken by default (yours to overturn)
- **The contracts' did:ethr names were not changed in place.** 18 of the 26 result producers read the contracts
  involved, including the testbed producers behind the V2V and freshness rows, so the change would re-open most
  results of record. A scratch measurement on the unmodified `EthereumDIDRegistry` (not a result of record, no
  register row) put the gain at 0 to 300 gas per call. The resolver option covers this repository's own use.
- **Generated `Groth16Verifier.sol` is exempt from the NatSpec guard**, because it is pinned by SHA-256.
- **The hub import copies files and edits no hub draft or register**; the superseded figures are listed in the
  hub's `STATUS.md` for your action.
- **No approval was recorded on PR #24**: GitHub does not let a pull request's author approve it, and the session
  acts as the author's account.
