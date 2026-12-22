# W-24 — ZkVinGate and the Groth16 verifier

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** Groth16 zk-SNARK over BN254, verified on chain by the snarkjs-generated verifier (EIP-196/197 precompiles); Schnorr proof of knowledge through `ecrecover` as the sigma-protocol baseline · **Code:** `5_zkp-agent-identity/contracts/ZkVinGate.sol`, `Groth16Verifier.sol` (generated; SHA-256 pinned in `artifacts/MANIFEST.json`), `SchnorrEcrecoverVerifier.sol`; config `1_blockchain-identity/hardhat.zkp.config.js` · **Register rows:** #56, #57, #58 · **Drawings:** none (figures in `5_zkp-agent-identity/figures/`) · **Atlas:** IMP-L6.3-03, IMP-L1.2-07, IMP-L1.2-08 · **Defects:** none logged; the front-running weakness fixed in PR #24 is recorded in #58
**Runner stages:** `zk-contracts` (`standard`, `full`); `zk-prove` exercises the off-chain half (W-13) · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

**Research code.** The Groth16 proving and verification keys come from a single-party setup with fixed entropy
(`circuits/build_circuit.sh:7, 22–24`): whoever runs the script holds the toxic waste and can forge proofs. The
keys are reproducible so the build is checkable, and for the same reason they are insecure for any deployment.

## 1. What it is

An insurer wants to know that a vehicle's manufacturer is on an approved list, that its model year is at least some
threshold and that it is registered in the insurer's region. The vehicle does not want to give the insurer its VIN,
because a VIN is a lifelong, enumerable identifier. This contract lets the vehicle's owner, or an agent acting for
the owner (W-07), submit a proof that those three facts hold for the VIN behind a commitment the owner anchored
earlier, and admits the action only if the proof checks. The verifier learns the facts and a nullifier that is the
same for this vehicle at this service and different everywhere else; it never learns the VIN.

Precisely: `ZkVinGate` is an identity-dependent transaction gate (W-25's idea with a knowledge-of-opening
dependency, `ZkVinGate.sol:4–24`). State: `registry` (the unmodified ERC-1056 `EthereumDIDRegistry`, W-14),
`verifier` (the generated `Groth16Verifier`), `governor`, `mfrRoot` (a Poseidon Merkle root of authorised
manufacturers, depth 4), `commitmentOf[identity]`, `services[serviceId]` (`scope, minModelYear, region, challenge,
active`) and `nullifierUsed[scope][nullifier]` (`:97–110`). Three functions: `anchorCommitment` by the ERC-1056
owner (`:162`), `setService` by the governor (`:175`), and `admit` by anyone (`:212`). `Groth16Verifier.verifyProof`
is the standard snarkjs template, unedited: it range-checks the seven public signals against the scalar field,
accumulates `vk_x`, and runs the pairing check with the `ecMul`, `ecAdd` and `pairing` precompiles
(`Groth16Verifier.sol:77–181`). The circuit it verifies (W-13, `circuits/zkvin.circom`) has 3,498 constraints,
3,505 wires, 6 public inputs and 27 private inputs, 1 public output (#56; `artifacts/circuit_info.txt`).
`SchnorrEcrecoverVerifier` is a gas baseline only: a Schnorr proof of knowledge of a secp256k1 key verified by the
`ecrecover` trick, tied to no identity and with no replay protection (`SchnorrEcrecoverVerifier.sol:4–28`).

## 2. Why it is secure

**The guarantee.** `admit` emits `Admitted` only if: the service is active; the proof's public commitment equals the
one the identity's ERC-1056 owner anchored; the proof's manufacturer root, minimum model year, region and scope
equal the gate's and the service's; the proof's challenge equals the binding challenge for this service, this
identity, this action and this submitter; the nullifier has never been used in this scope; and the Groth16 pairing
check passes (`ZkVinGate.sol:222–231`). Under the Groth16 soundness assumption with an honest setup, a passing
proof implies the prover knows a VIN, model year, region and salt that open the commitment, with the manufacturer in
the root's tree, the year at or above the threshold and the region as required (the statement, `zkvin.circom:7–12`).

**What it rests on.**

- *Soundness of the proof system (W-26, W-13).* Groth16 over BN254 with the pairing precompile; a tampered proof
  whose signals all match is rejected (`zkvin_gate.test.js:112`).
- *Binding to the identity (G1, G4).* Only `registry.identityOwner(identity)` may anchor (`:163`); after an
  ownership transfer the old owner cannot anchor (`test:118`). The dependency is on the named identity, not on the
  caller, so an agent or relayer may submit (AR-4; `test:45`).
- *Binding to one call (G3 against A1).* The circuit binds `scope` and `challenge`; since PR #24 the gate requires
  `challenge == bindingChallenge(serviceId, identity, action, msg.sender)`, a keccak256 over the gate, the chain id,
  the service and its stored nonce, the identity, the action and the submitter (`:191`, `:229`). A proof copied from
  the mempool with another submitter or another action is rejected (`test:100`); the fix cost +497 gas (#58).
- *One admission per (salt, scope).* The nullifier `Poseidon(salt, scope)` is spent in storage before `Admitted`
  (`:230–233`); a second `admit` reverts `NullifierUsed` (`test:45`). Replay protection is keyed on the nullifier,
  not on the proof bytes, because Groth16 proofs are malleable (`05-zkp-and-idtx.md` §3.1 notes).
- *Unlinkability across scopes (G7 against A4).* The same vehicle has a different nullifier at another service
  (`test:53`); a proof for one service cannot be used at another (`test:61`).
- *Checks before effects; no reentrancy surface.* The verifier is an immutable view; the only effect is a storage
  write and an event.
- *Fourteen mutants of the gate's guards* (anchor by anyone, inactive service, each signal unchecked, challenge
  binding ignoring submitter or action, nullifier reuse, proof unchecked, nullifier not spent) are each caught by
  the layer-5 suite (`mutate_zkvin_gate.sh`).

**Where the guarantee stops.**

| Boundary | What it means | Where |
|---|---|---|
| Insecure setup | the single-party toxic waste lets its holder forge any proof; soundness is conditional on a ceremony that was not held | `build_circuit.sh:7`; #57 note; `README.md` |
| The identity is public | which identity was admitted is visible; hiding it needs an anonymity set (Semaphore-style), noted as a to-do | `ZkVinGate.sol:21–22` |
| No AR-6 equivalent | after an ownership transfer the previous owner's commitment stays valid until overwritten (W-25's `valueOf` has the setter check; the gate does not) | `05-zkp-and-idtx.md` §3.3 |
| One admission per scope for ever | a second admission needs a new salt and a re-anchored commitment | `:230` |
| Governor and root are fixed | no setter for `governor` or `mfrRoot`; services cannot be deactivated | `:101–103`, `:175` |
| `anchorCommitment(0)` disables the identity | `admit` requires a non-zero anchor | `:224` |
| The Schnorr baseline | proves key knowledge only; resubmittable; not tied to any identity | `SchnorrEcrecoverVerifier.sol:25–26` |
| `zkid` is not constant time | the Python primitives must not hold production keys | `zkid/ec.py:1–8` |

## 3. Why it is needed

1. **VIN privacy with on-chain decisions (RQ2, G7).** W-23 hides the VIN as a hash and a ciphertext, which lets a
   verifier that knows the VIN look it up but lets no contract decide anything about it. An unsalted VIN hash with
   the serial unknown is reversed in 3.58 s for a million candidates (#60), so hashing is not hiding. The gate
   makes a statement about the VIN decidable on chain without the VIN.
2. **The missing dependency kind (W-25).** The IDTx prototype's Commitment kind proves that a digest was registered,
   not that anyone knows what is behind it (AR-5). The gate is the knowledge-of-opening counterpart.
3. **The measured cost of zero knowledge on the identity substrate (RQ1).** Whether a proof can be verified inside
   an identity transaction at an acceptable price was a pre-registered expectation (Z-E3, under 350,000 gas).

## 4. Why this choice

Groth16 was chosen because it has the smallest proof (256 B as calldata, #57) and the cheapest on-chain verifier
of the common systems, with a generated Solidity verifier that needs no library; the price is a circuit-specific
trusted setup, which the research setting accepts and labels. Poseidon is the hash because it is cheap inside an
arithmetic circuit. The sigma-protocol baseline (`SchnorrEcrecoverVerifier`) was built to answer Plan 1's to-do 1,
whether a simpler proof system would do: it verifies for 28,775 gas against the gate's 301,660 (#58), but proves
only key knowledge, not a predicate over hidden data, so it cannot replace the circuit. The plan and the verdicts:
`docs/zkp/PLAN_1_ZKP_AND_AGENT_IDENTITY.md`, `5_zkp-agent-identity/README.md`.

## 5. The standard build and its consequences

The standard build is the snarkjs pipeline as published: compile a circom circuit, run a powers-of-tau and a
circuit-specific setup, export a verification key and a Solidity verifier, prove off chain with `groth16.fullProve`,
verify on chain with `verifyProof`.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **A trusted setup per circuit.** Soundness depends on at least one honest participant in the ceremony; a circuit change needs a new phase 2. | bad for operations; acceptable when a ceremony is held | `build_circuit.sh`; #57 note |
| S2 | **Constant-size proofs and verification.** 256 B of calldata, three pairings, whatever the statement's size. | good | #57 (256 B; 7 public signals) |
| S3 | **On-chain verification is affordable but not cheap.** The pairing check dominates: `verifyProof` estimate 256,026 including the 21,000 base; `admit` 301,660. | depends: fine for an insurance or toll admission, not for a 10 Hz message path | #58; Z-E3 PASS |
| S4 | **Proving is slow relative to signing.** Prove median 398.6 ms, verify 18.42 ms off chain. | bad for real time; irrelevant for admissions | #57 (M0; proving time descriptive only, N = 10) |
| S5 | **The verifier is generated code.** Any hand edit invalidates it; the key material and the contract must move together. | good for correctness, bad for review | SHA-256 pinned in `MANIFEST.json`, checked in CI |
| S6 | **Proofs are malleable.** Two valid proofs exist for the same signals; replay protection cannot key on proof bytes. | bad unless a nullifier is used | `05-zkp-and-idtx.md` §3.1 |
| S7 | **Nothing binds a proof to a transaction unless the circuit does.** A verifier that checks only the proof can be front-run with the same proof. | bad; the gate's binding challenge is the remedy | #58 re-run note (PR #24) |
| S8 | **Public signals are the whole interface.** Everything the verifier checks must be a public input; everything hidden must be private. | depends: the statement is exactly as strong as its public signals | `zkvin.circom:60–68` |

## 6. Our build against the standard

### 6.1 Kept, changed, added, omitted

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | `Groth16Verifier.sol` as snarkjs exports it, unedited | `build_circuit.sh:29`; `MANIFEST.json` | the reference verifier; CI catches drift | GPL header; G2 coordinate order is snarkjs's |
| added | the gate: anchor by ERC-1056 owner, per-service policy, signal checks, nullifier, binding challenge | `ZkVinGate.sol:162–233` | an identity-dependent admission over hidden data | +45,634 gas over the bare verify estimate (301,660 vs 256,026, #58) |
| added (PR #24) | `bindingChallenge(serviceId, identity, action, submitter)` required as the proof's challenge | `:191–229` | no front-running from the mempool | a proof is made for one call; rotating the service nonce voids outstanding proofs; +497 gas |
| added | per-scope nullifier spend | `:230–233` | replay and cross-service linkage closed | one admission per salt and scope |
| added | the Schnorr baseline | `SchnorrEcrecoverVerifier.sol` | a measured sigma-protocol comparator (28,775 gas) | no identity, no replay protection |
| omitted | an anonymity set, a governor setter, service deactivation, a commitment-setter check (AR-6) | — | a smaller prototype | the boundaries in §2 |
| omitted | a multi-party ceremony | `build_circuit.sh` | reproducible keys | soundness conditional; research only |

### 6.2 Security goals, this build

| Goal | Met? | Evidence |
|---|---|---|
| G1 authenticity | met: anchor by the ERC-1056 owner; the dependency is the identity's state | `:163`; `test:118` |
| G2 non-forgeability | met under an honest setup; **not met against the setup's holder** | Groth16 soundness; `build_circuit.sh:7` |
| G3 replay | met: nullifier per scope; binding challenge per call | `:229–230`; `test:45`, `test:100` |
| G4 authorisation integrity | met for anchor and service; governor fixed | `:163`, `:176` |
| G5 Sybil cost | not applicable (the gate admits actions, it does not create identities) | — |
| G6 recoverability | not applicable (inherits W-14) | — |
| G7 PII confidentiality | met for the VIN, model year and manufacturer; the identity itself is public | `zkvin.circom:17`; `:21–22` |
| G8 theft resistance | partial: a stolen owner key can re-anchor | `:162` |

### 6.3 Research questions and hypotheses

| Question | What this component contributes | Rows |
|---|---|---|
| RQ1 cost | `admit` 301,660 gas; anchor 51,558; verifier deploy 500,396; gate deploy 580,616; Schnorr 28,775; Z-E3 PASS (< 350,000) | #58 |
| RQ2 security | a privacy goal (G7) met by construction rather than by policy; the front-running class of attack found and closed with a measured cost | #58 re-run note |
| RQ3 compliance | none directly; the commitment credential is the VC layer's (W-10, W-13) | — |
| RQ4 real time | proving at 398.6 ms rules the proof out of the 10 Hz path; the gate is for admissions | #57 |
| H5 (frontier) | a point beyond the nine substrates: the price of hiding the VIN on chain | #58 against #25's create cells |

## 7. Detail

### 7.1 The statement and its signals

Private: `vin[17]`, `modelYear`, `salt`, `mfrPath[4]`, `mfrIdx[4]`. Public inputs: `commitment`, `mfrRoot`,
`minModelYear`, `region`, `scope`, `challenge`. Public output: `nullifier` (`zkvin.circom:55–68`). The circuit proves
`Poseidon(packedVIN, modelYear, region, salt) == commitment`, that the manufacturer prefix of the VIN is a leaf of
the Poseidon Merkle tree with root `mfrRoot` (`MerkleInclusion(4)`, `:28–50`), `modelYear >= minModelYear`, and
`nullifier == Poseidon(salt, scope)` bound to `challenge` (`:7–12`). Signal order in the verifier's `pub[7]`:
nullifier, commitment, mfrRoot, minModelYear, region, scope, challenge (`ZkVinGate.sol:78–84`).

### 7.2 `admit`, check by check

```
s = services[serviceId]; if (!s.active) revert UnknownService();                         // :222
anchored = commitmentOf[identity]; if (anchored == 0 || pub[1] != anchored) revert SignalMismatch(1);
if (pub[2] != mfrRoot)        revert SignalMismatch(2);
if (pub[3] != s.minModelYear) revert SignalMismatch(3);
if (pub[4] != s.region)       revert SignalMismatch(4);
if (pub[5] != s.scope)        revert SignalMismatch(5);
if (pub[6] != bindingChallenge(serviceId, identity, action, msg.sender)) revert SignalMismatch(6);
if (nullifierUsed[s.scope][pub[0]]) revert NullifierUsed();
if (!verifier.verifyProof(a, b, c, pub)) revert InvalidProof();
nullifierUsed[s.scope][pub[0]] = true; emit Admitted(identity, serviceId, pub[0], action);
```

`bindingChallenge = keccak256(abi.encode(address(this), block.chainid, serviceId, services[serviceId].challenge,
identity, action, submitter)) mod r` (`:191–199`): the service's stored `challenge` acts as a nonce.

### 7.3 The verifier

Lines 25–27 hold `r` (scalar field) and `q` (base field); lines 30–68 the key α, β, γ, δ and IC0…IC7. `verifyProof`
returns `false` rather than reverting on a bad proof or an out-of-field signal; the gate turns `false` into
`InvalidProof`. The pairing input is (−A, B), (α, β), (vk_x, γ), (C, δ).

### 7.4 The Schnorr trick

`ecrecover(h, v, r, σ)` returns `address(r⁻¹(σ·Pt − h·G))`; with `r = px`, `σ = −e·px`, `h = −s·px` it returns
`address(s·G − e·P) = address(R)`, and the verifier recomputes `e = keccak256(addr(R) ‖ parity ‖ px ‖ message)`
(`SchnorrEcrecoverVerifier.sol:7–13`, `:42–64`). Prover: `zkid/schnorr_evm.py`.

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `zk-contracts` (`standard`, `full`) | `zkvin_gate.test.js`: 11 cases (fixture proof accepted, tampered rejected; one admission per scope; unlinkable nullifiers; scope bound; each signal mismatch; governor only; binding challenge; front-running rejected; tampered proof with matching signals; anchor by owner only; Schnorr) | CI job "ZkVinGate and Schnorr verifier (Hardhat)" | **not in the committed `quick` run** (`stack/runs/2026-12-12T09-09-10Z_quick/` ran `zk-prove`, the off-chain half, 10 PASS lines); run `standard` to add it |
| `scripts/measure_gas.js` (not a runner stage) | the nine gas figures of `results/gas_zk.json` | #58 (code `6f5f18c`, re-run 2026-11-30 after PR #24) | — |
| mutation probe (not a runner stage, not in CI as listed in `05-zkp-and-idtx.md`) | `mutate_zkvin_gate.sh`: 14 mutants | each must be caught | run by hand |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile standard --only compile,zk-contracts,zk-prove
cd 1_blockchain-identity && npx hardhat compile && npx hardhat --config hardhat.zkp.config.js test
bash 5_zkp-agent-identity/mutate_zkvin_gate.sh                                   # 14 mutants, each must be killed
cd 5_zkp-agent-identity && node scripts/prove_and_verify.js --bench              # off-chain prove/verify timings on your host
cd 5_zkp-agent-identity && bash circuits/build_circuit.sh                        # rebuilds keys, wasm and Groth16Verifier.sol (insecure setup; MANIFEST changes)
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| the host | — | prove and verify milliseconds (#57 is descriptive only for proving) | every gas figure of #58; the 11 verdicts; the proof size |
| a rebuilt circuit (`build_circuit.sh`) | new keys and verifier | `Groth16Verifier.sol`, `MANIFEST.json`, the fixture proof (`scripts/prove_and_verify.js --fixture` must be re-run), deploy gas | the gate's logic and its own gas |
| another `mfrRoot`, service policy or salt | a different statement | admissions for vehicles outside the tree or below the threshold fail with `SignalMismatch` | the gas |

## 10. Open items

- The setup is single-party; any deployment needs a ceremony (stated in `README.md` and #57).
- To-dos recorded in the contract: an anonymity set for the admitted identity; the AR-6 setter check; governor and
  service management.
- `docs/smart-contracts/05-zkp-and-idtx.md` §4 says no mutation probe exists for the gate; `mutate_zkvin_gate.sh`
  exists with 14 mutants. The document is stale on that point (noted here; not edited in this pass).
