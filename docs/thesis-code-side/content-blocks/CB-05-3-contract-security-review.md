---
id: CB-05-3-contract-security-review
kind: continued
extends: Ch. 5 §5.6 (after §5.6.3), Ch. 4 §4.8
sources: [docs/smart-contracts/06-security-review.md, docs/smart-contracts/00-architecture.md, docs/smart-contracts/01-erc1056-did-registry.md, register #25, #34, #39, #58, 5_zkp-agent-identity/results/gas_zk.json, 4_comparison-framework/results/gas_comparison.csv, 1_blockchain-identity/test/L2-identity-system/per-option/ERC721/mintReentrancy.regression.test.js, 5_zkp-agent-identity/test-contracts/zkvin_gate.test.js, 5_zkp-agent-identity/mutate_zkvin_gate.sh, tools/check_natspec.js, tools/bytecode_manifest.js]
status: drafted
opened_by: sessions/2026-12-12_upbeat-hawking_contracts-phase-3.md
author_slots: 2
---

# Contract security review: two found-and-fixed defects, and the guards that keep the annotation true (continued from Ch. 5 §5.6)

This block reports the review made while every contract was annotated function by function
(`docs/smart-contracts/`, PRs #15 and #24). It is the same kind of result as §5.6.3: a defect found by reading
and testing the artefact, reproduced by a test that fails before the fix, and fixed with the cost of the fix
measured. Every figure cites its register row or result file.

## 1. Method

Each caveat written during annotation was re-checked for exploitability by tracing a path from a real caller to
a broken invariant, and each was given one of three verdicts: fixed, open and documented, or not exploitable.
Contract code was changed only where the path was real and the fix was in proportion, because any change to
contract code can move results of record (see `CB-MN-1-twelve-gas`). A static analyser (Slither 0.11.6) was run
as a second reader; its findings were triaged one by one in `docs/smart-contracts/06-security-review.md` §3.

## 2. Verdicts

| Finding | Contract | Verdict | Evidence |
|---|---|---|---|
| Re-entrancy in `mintVehicle`: a receiver holding the manufacturer role could mint one VIN twice from the ERC-721 receiver callback | `CVINVehicleNFT` | Fixed | `mintReentrancy.regression.test.js`: fails before the fix, passes after |
| Front-running of `admit`: a proof copied from the mempool could be resubmitted with another action and spend the vehicle's nullifier | `ZkVinGate` | Fixed | binding and front-run cases in `zkvin_gate.test.js`; reproduced on the old contract |
| Single-party Groth16 trusted setup | `Groth16Verifier` | Open, documented | research setup with fixed entropy; a deployment needs a multi-party ceremony |
| Guardian can replace the owner at once | `CVINVehicleAccount` | Open, a design choice | the recovery path the owner configures |
| `updateOwnershipMapping` callable by anyone | `CVINVehicleDIDRegistry` | Not exploitable | it succeeds only after the ERC-1056 owner's own `changeOwner` |
| No low-s check on signatures | `CVINVehicleAccount`, `CVINCombinedIdentity` | Not exploitable | replay is keyed on a nonce and on (issuer, topic), never on signature bytes |

## 3. The two fixes and what they cost

**`mintVehicle`.** The VIN index is now written before the token is minted, so the receiver's callback already
sees the VIN as taken. Execution gas is unchanged: `mintVehicle` stays at 545,101 gas (#25). The source edit
changed the contract's embedded metadata hash, which moved ERC-721 deployment 2,787,276 → 2,787,288 gas
(#25, #34; +12, the phenomenon of `CB-MN-1-twelve-gas`); the gas results of record were re-run for it.

**`ZkVinGate.admit`.** The proof's public challenge was a fixed value per service. The gate now requires it to
equal a hash of the gate, the chain, the service, the service's nonce, the identity, the action and the
submitter, so a copied proof fails for any other submitter or action. The circuit already constrains the
challenge as a public input, so the circuit, the trusted setup, the keys and the pinned verifier are unchanged.
`admit` costs 301,660 gas (#58; it was 301,163 before the fix, +497), inside the pre-registered Z-E3 limit of 350,000.
A proof is now made for one call: the prover must know the submitter and the action in advance.

⟦AUTHOR: one sentence on whether binding the proof to the submitter fits the Steward's role as the party that
submits on the owner's behalf (Ch. 6 §6.8), in your words.⟧

## 4. A test-gap result

A mutation probe removes or weakens each guard of `ZkVinGate` in turn and requires the test suite to fail on
every mutant. On its first run three of twelve mutants survived: no test covered the governor-only service
registration, the unknown-service refusal or the region signal. One added test kills them; with the two
binding mutants added for the front-running fix, none of fourteen survives
(`5_zkp-agent-identity/mutate_zkvin_gate.sh`).

## 5. An interoperability finding (no fix in the contracts)

The CVIN wrapper and the MOBI registries key ERC-1056 delegate types, services and the vehicle key by keccak256
of the name, where the did:ethr method uses the ASCII name padded to 32 bytes. A stock did:ethr resolver
therefore drops those entries from the DID document; only the raw events record them
(`docs/smart-contracts/01-erc1056-did-registry.md`). The repository's resolver reads them when constructed
with `decode_cvin_hashed_names=True`; the default stays spec-faithful, and the W3C conformance result (#4) is
unchanged by the option. The contracts were not changed: 18 of the repository's 26 result producers read the
contracts involved, so an in-place change would re-open most results of record for a naming convention.

⟦AUTHOR: ruling on whether the thesis reports this as a limitation of the artefact (Ch. 7) or as a finding on
ERC-1056 practice (Ch. 6 §6.3), and whether a follow-up build should adopt the ASCII names.⟧

## 6. Guards in continuous integration

Three checks keep the annotation and this review true as the code changes: a NatSpec coverage check over every
project contract (`tools/check_natspec.js`), a manifest that pins each contract's executable bytecode with the
metadata tail removed, so comment-only edits pass and any code change must be declared
(`tools/bytecode_manifest.js`), and the mutation probe of §4. A generated API reference
(`docs/smart-contracts/api/`) is checked against the sources in the same job.
