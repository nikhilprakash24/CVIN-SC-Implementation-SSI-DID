# W-26 — Cryptographic primitives and libraries

**Layer:** L1 to L4 — Primitives, authenticated data, agreement, execution (this dossier: L1) · **Kind:** library
**Standard:** SEC 2 (secp256k1); EIP-2 (low-s) and EIP-191 (signed data, versions 0x00 and 0x45); FIPS 186 (ECDSA on P-256); NIST SP 800-38D (AES-GCM); keccak-256 as Ethereum uses it; Poseidon as circomlib implements it · **Code:** `2_w3c-ssi-layer/verifiable-credentials/vc_issuer.py`, `cv2x-testbed/identity/standard/pki_identity.py`, `cv2x-testbed/identity/erc1056_provider.py`, `5_zkp-agent-identity/zkid`, `1_blockchain-identity/contracts/MOBI/MOBIVIDRegistryV2.sol`, `ci/requirements-ci.txt`, `1_blockchain-identity/package.json`, `5_zkp-agent-identity/package.json` · **Register rows:** #21, #23, #27, #55, #56, #57, #58, #59, #60, #62 · **Drawings:** BP-101 · **Atlas:** ALG-01 to ALG-17, IMP-L1.2-01 to IMP-L1.2-11 · **Defects:** D53 (open), D64 (open), D22 rest (open)
**Runner stages:** `vc-suite`, `zk-tests` (and every signing or verifying stage) · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

Every guarantee the stack makes about *who* did something rests on a handful of mathematical objects: a curve on
which a private number yields a public point, a signature scheme on that curve, a hash that fixes the bytes a
signature covers, and a cipher that hides a value while a hash of it stays checkable. This component is those
objects, and the libraries that supply them to the Python, JavaScript and Solidity parts of the stack.

Precisely, the primitives the stack calls (atlas L1.1):

| Primitive | Where it is called | By |
|---|---|---|
| secp256k1 key generation and ECDSA signature, with public-key recovery | every transaction; the `…Signed` operations of W-14; the EIP-191 proof of every verifiable credential (W-10); the V2V safety message of the SSI stack (W-01) | `eth-account` (`vc_issuer.py:36–37`, `sumo_identity_integration.py:74–75`); `cryptography` for the testbed provider (`erc1056_provider.py:29–31`, `:590`); ethers v6 in the Hardhat tests and scripts (`package.json:66`); the EVM's `ecrecover` precompile in the contracts (`EthereumDIDRegistry.sol:210`, `:284`, `:357`); OpenZeppelin `ECDSA.recover` with `MessageHashUtils` in MOBI VID V2 (`MOBIVIDRegistryV2.sol:5–6`, `:445`) |
| keccak-256 | addresses, selectors, storage slots, every signed digest on chain, attribute names (`erc1056_provider.py:130`), ZK commitments' Ethereum side | the EVM; `Web3.keccak`; `zkid/hashing.py` as a readable reference |
| SHA-256 | the hash under the EIP-191 proof (`vc_issuer.py:357`, `:400`); the testbed message signature (`erc1056_provider.py:590`); the replay-cache key (`freshness.py:166`); the journal hash chain of the database backend (`phase2/backends/sqlite_lifecycle.py:54`) | `hashlib`; `cryptography` |
| ECDSA on P-256 with SHA-256; X.509 | the PKI baseline's certificates and message signatures (W-06) | `cryptography`/OpenSSL (`pki_identity.py:11–15`, `:52–53`, `:182`) |
| AES-256-GCM | the encrypted VIN beside its salted hash in MOBI VID (W-11) | `cryptography` (atlas ALG-17, `mobi_vid_provider.py`) |
| Poseidon over BN254; Groth16; BN254 pairing | the ZK-VIN commitment, the manufacturer Merkle tree (depth 4) and the nullifier; proof and on-chain verification (W-13, W-24) | circomlib 2.0.5, snarkjs 0.7.6 (`5_zkp-agent-identity/package.json:12–14`); the generated `Groth16Verifier.sol` over the EVM's bn256 precompiles |
| Sigma protocols over secp256k1 (Schnorr, Pedersen, Chaum–Pedersen, CDS OR, range, Merkle) with Fiat–Shamir | the Steward's proofs (W-07) | `zkid`, pure Python, counted, **not constant time** (`zkid/ec.py:1–8`) |

The atlas counts at least six independent secp256k1 implementations in the repository (`cryptography`/OpenSSL,
`coincurve`/libsecp256k1, `eth-keys`/`eth-account`, ethers/noble, Hardhat's EthereumJS `ecrecover`, and `zkid`):
each is a separate place a bug or an inconsistency can live (atlas §L1 header).

## 2. Why it is secure

**The guarantee.** A signature made with a private key cannot be produced without it, and the bytes it covers
cannot be changed without invalidating it; a hash fixes those bytes; a commitment hides a value and binds to it;
authenticated encryption hides a value and detects tampering. Everything above (W-10's proofs, W-14's
authorisation, W-01's message trust, W-13's proofs) borrows these four facts.

**What it rests on.**

- *Hardness assumptions.* The discrete logarithm on secp256k1 and P-256 (ECDSA), the collision and pre-image
  resistance of keccak-256 and SHA-256, the algebraic assumptions behind Poseidon, and the pairing assumptions
  behind Groth16 on BN254 (atlas L1.1 "secured by" column; `docs/THREAT_MODEL.md` §2 assumes a computationally
  bounded adversary that cannot forge secp256k1 or P-256 signatures or find keccak-256 or SHA-256 pre-images).
- *Library correctness.* The repository executes no primitive of its own on a production path. OpenSSL under
  `cryptography`, libsecp256k1 under `coincurve`, noble under ethers, the EVM's precompiles, and OpenZeppelin's
  audited `ECDSA` are the executing code (atlas IMP-L1.2-01 to -05, -11). The pinned versions CI installs are in
  `ci/requirements-ci.txt` (`coincurve==21.0.0`, `cryptography==41.0.7`, `eth-account==0.14.0`) and every latency
  row records the versions it ran with (#27: coincurve 21.0.0, cryptography 49.0.0; #21: cryptography 50.0.1).
- *Canonical encodings.* The VC verifier accepts one byte encoding per signature: exactly 65 bytes `r‖s‖v`, `v` in
  {27, 28}, low-s (`vc_issuer.py:367–392`, review 02 S-7); MOBI VID V2's attestation goes through OpenZeppelin
  `ECDSA.recover`, which enforces EIP-2 low-s and rejects a zero address (`MOBIVIDRegistryV2.sol:440`).
- *Domain separation.* The VC proof signs `sha256(canonical(document) ‖ "." ‖ canonical(proofOptions))` under
  EIP-191 version 0x45 (`vc_issuer.py:340–358`, `encode_defunct`); W-14's registry signs under EIP-191 version 0x00
  with the registry as the intended validator; MOBI VID V2 binds the contract and the chain id into the attestation
  digest (`MOBIVIDRegistryV2.sol:439`). The testbed's V2V message is signed over `signed_bytes(message,
  timestamp)` (`freshness.py:89–92`), so the generation time is inside the signature.

Threat-model goals served: G1 (authenticity), G2 (non-forgeability of claims) and G3 (replay, through the
nonces and domains the digests carry) against A1 and A2. The primitives do nothing for G5 to G8; those are
design properties of the layers above.

**Where the guarantee stops.**

| Boundary | What it means | Where it is recorded |
|---|---|---|
| The EVM's `ecrecover` precompile enforces no low-s rule and returns zero on failure | a contract that calls it raw must reject the zero signer itself; W-14's registry does not, so for identity `0x0` a stranger's `v=27, r=s=0` call succeeds | D53 (open, limited to DID 0x0); atlas PRO-16 |
| A hash does not hide a low-entropy value | an unsalted SHA-256 of a VIN whose 6-digit serial is unknown is reversed by enumeration in 3.58 s on one core (10⁶ candidates) | #60; D64 (the testbed derives an identity address from an unsalted VIN hash) |
| `zkid` is not constant time | timing side channels; it must not hold production keys and exists so every step can be read and counted | `zkid/ec.py:1–8`; #62 |
| The Groth16 keys come from a single-party setup with fixed entropy | the "toxic waste" is reproducible, so anyone can forge proofs against these keys; research code only | `circuits/build_circuit.sh:2–7`, `:23–25` |
| Six secp256k1 implementations | an inconsistency between two of them (for example in `v` handling or high-s acceptance) is a place a verifier and a signer can disagree | atlas §L1 header |
| Entropy | key generation trusts the OS CSPRNG (`secrets`, `Account.create()`); the testbed's deterministic vehicle keys are test-only and labelled INSECURE | atlas IMP-LH.1-01, IMP-LH.1-02 |
| RFC 6979 deterministic nonces | library behaviour of `eth-account` and OpenSSL, not verified in this repository | atlas ALG-02 (standard text; not verified in this repository) |

## 3. Why it is needed

Three requirements of the vehicle setting land here.

1. **Verification at the message rate (RQ4, H3).** A safety message arrives ten times a second from every
   neighbour, and the receiver must decide whom to trust before acting. The SSI stack verifies a warm message in
   0.142 ms [0.141, 0.143] and the PKI stack in 0.090 ms (#27), over 1,650,318 verifications; only the speed of
   libsecp256k1 and OpenSSL under Python makes the budget (`docs/LATENCY_BUDGET.md`) reachable at all.
2. **Authorisation that a public ledger can check (RQ2).** The chain can only decide who may write if the writer's
   key can be recovered from a signature inside the EVM: that is the `ecrecover` precompile, which every contract
   in W-14 to W-25 depends on for its owner, issuer and attester checks.
3. **Privacy that survives publication (RQ2, G7).** A VIN published on a chain is public forever. A salted hash,
   an authenticated cipher and a Poseidon commitment inside a zero-knowledge proof are the three tools the stack
   uses to publish *about* a VIN without publishing it (W-11, W-13).

What breaks without them: nothing in the stack verifies anything.

## 4. Why this choice

- **secp256k1 with recovery** is not a choice but a consequence: Ethereum accounts are secp256k1 keys, the DID
  method (`did:ethr`) names an address, and the contracts' only on-chain signature check is `ecrecover`. Choosing
  the ledger (W-27) chose the curve.
- **EIP-191 for credential proofs** is the thesis's own cryptosuite, `eip191-secp256k1-recovery-2024`
  (`vc_issuer.py:41–45`): offline verification by address recovery, no chain round trip, no registered W3C suite.
  The alternative, a registered Data Integrity suite over URDNA2015-canonicalised JSON-LD, was deliberately not
  taken, and both deviations are counted as failures by the compliance checker (W-12, #4).
- **P-256 with X.509 for the baseline** because that is what IEEE 1609.2-style vehicle PKI uses, so the baseline
  is a fair comparator, not a straw one (`pki_identity.py:51–53`; W-06).
- **SHA-256 under the signatures** rather than keccak because the Python signing libraries hash with SHA-256 and
  EIP-191's `encode_defunct` is applied to the 32-byte SHA-256 digest (`vc_issuer.py:357`), which keeps the
  signed payload a fixed size whatever the document's length.
- **Groth16 over BN254** because it is the proof system with the cheapest on-chain verifier on the EVM's bn256
  precompiles (EIP-196/197) and the only one with a snarkjs-generated Solidity verifier; the price is a
  per-circuit trusted setup (atlas ALG-12, BP-L1-06). PLONK and Halo2 were not built (atlas ALG-13).
- **A readable `zkid`** beside the libraries, so that the manual-burden inventory could count field operations
  exactly (#62) and every proof step could be tested and mutated (`mutate_zkid.sh`).

## 5. The standard build and its consequences

The standard build is "use the standardised primitives through the standard libraries and never implement one".
This repository does that on every production path, so the consequences are the standards' own.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **One curve for everything on the Ethereum side.** Accounts, DIDs, transactions, credential proofs and meta-transactions all use secp256k1 keys. | good: one key per identity serves every layer; bad: a key compromise is total (G6 is the layers' problem) | atlas ALG-01 to ALG-03 |
| S2 | **Recovery instead of verification.** ECDSA on secp256k1 recovers the public key from the signature, so a verifier needs no key in advance: the address *is* the identity. | good: offline verification; bad: the recovered address must be bound to the DID by the verifier itself (W-10's offline binding) | `vc_issuer.py:395–401`; `vc_verifier.py` header |
| S3 | **Signature malleability.** For every valid `(r, s, v)` there is a valid `(r, N − s, v ^ 1)` that recovers to the same address. Transactions are protected by EIP-2; application signatures are not unless the application enforces low-s. | bad unless enforced | `vc_issuer.py:362–392` (enforced); OpenZeppelin `ECDSA` (enforced); raw `ecrecover` in W-14 (not enforced, D53 and D22 rest) |
| S4 | **`ecrecover` returns zero on failure.** | bad: a contract that compares to a zero owner accepts garbage | D53 |
| S5 | **EIP-191 gives domain separation but, in version 0x45, no structure.** `personal_sign` prefixes the bytes; what the bytes mean is the application's canonicalisation. | depends: the thesis's sorted-key JSON canonicalisation is deterministic but not URDNA2015 | `vc_issuer.py:48–56`; #4 (the documented deviation) |
| S6 | **Hashes publish entropy, not secrets.** A hash of a structured identifier can be enumerated. | bad for VINs unless salted or keyed | #60 (3.58 s); D64; the database backend's HMAC-SHA-256 keyed hash (`sqlite_lifecycle.py:83–84`) |
| S7 | **AES-GCM is only as safe as its nonce discipline.** | depends | atlas ALG-17 (standard text; nonce handling not verified in this repository) |
| S8 | **Groth16 needs a per-circuit trusted setup.** | bad: a ceremony is part of deployment; here the setup is single-party and reproducible, which is insecure by construction | `build_circuit.sh:2–7`; atlas BP-L1-06 |
| S9 | **The on-chain verifier costs what the pairing precompiles cost.** | depends: 301,660 gas for an admission with on-chain Groth16 verification (#58), against 52,594 for publishing a key on W-14 (#25) | #58; atlas PRO-18 |
| S10 | **The libraries are the executing code.** Their versions move results by the microsecond and must travel with every latency figure. | good for correctness; a reporting burden | guide rule 1.1.7; #21, #27 environment headers |

## 6. Our build against the standard

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the standard libraries on every production path; no primitive of the repository's own executes there | `ci/requirements-ci.txt`; `package.json` files | audited code; reproducible environments | six secp256k1 implementations to keep consistent |
| added | one canonical signature encoding for credential proofs (65 bytes, `v` in {27, 28}, low-s) | `vc_issuer.py:367–392` | one proof has one byte encoding; malleability closed on the VC path (review 02 S-7) | none |
| added | a thesis-defined cryptosuite name and canonicalisation (sorted-key JSON, `sha256`, EIP-191 0x45) | `vc_issuer.py:41–56`, `:340–358` | offline verification with no chain read; fixed-size signed payload | not a registered W3C suite: two compliance checks fail by design (#4) |
| added | OpenZeppelin `ECDSA` + `MessageHashUtils` for the one attestation the chain verifies | `MOBIVIDRegistryV2.sol:5–6`, `:440–445` | low-s and zero-signer rejection on chain; the found-and-fixed path of #28 | library bytecode in the deploy |
| kept (raw) | `ecrecover` without a zero check in the ERC-1056 registry | `EthereumDIDRegistry.sol:210`, `:284`, `:357` | byte-faithful to upstream | D53 (DID `0x0` only) |
| added | SHA-256 under every testbed signature and as the replay-cache key | `erc1056_provider.py:590`; `freshness.py:166` | a cache key that does not depend on the malleable signature bytes | — |
| added | Poseidon commitment, depth-4 Merkle allowlist, per-scope nullifier in a Groth16 circuit | `zkvin.circom:7–12`, `:28–45` | proofs about a VIN without the VIN (W-13) | a 3,498-constraint circuit (#56); an insecure dev setup |
| added | `zkid`: readable, counted sigma protocols | `5_zkp-agent-identity/zkid` | exact operation counts (#59, #62); mutation-tested | not constant time; research only |
| omitted | Ed25519, BBS+, BLS12-381, CL signatures | — | — | no anonymous or device-bound credentials (atlas ALG-06, ALG-11, ALG-16) |

### 6.1 Security goals, this build

| Goal | Met by the primitives? | Evidence |
|---|---|---|
| G1 authenticity | yes, wherever a signature is checked | #28 (contracts), #27 (messages: 210 injected attacks rejected), #45 (infrastructure: 15 checks, 30/30) |
| G2 non-forgeability of claims | yes on the VC path (recovery against the issuer DID) and on the MOBI attestation (on-chain recovery) | `vc_verifier.py` stages 5 and 6; `MOBIVIDRegistryV2.sol:445` |
| G3 replay | the primitives give none; the layers add nonces, domains and the replay cache | W-14, W-08, W-23 |
| G7 PII confidentiality | only with a salt, a key or a commitment; an unsalted hash fails | #60; D64 |
| G5, G6, G8 | not addressed by primitives | — |

### 6.2 Research questions and hypotheses

| Question | What this component contributes | Rows |
|---|---|---|
| RQ4 real-time V2V (H3) | the warm verify of the SSI stack is a secp256k1 recovery over a SHA-256 digest under libsecp256k1: 0.142 ms; the PKI baseline's P-256 verify under OpenSSL: 0.090 ms; the ratio of the two stacks under load across the six CAV applications is 1.55 to 1.84 | #27, #21, #63 |
| RQ2 security | the found-and-fixed on-chain attestation verification (ecrecover with low-s), and the two open primitive-level defects (D53, D64) | #28; defect log |
| RQ3 compliance (H2) | the thesis-defined cryptosuite is the one of the two documented deviations that is cryptographic | #4 |
| RQ1 cost (H1) | on-chain `ecrecover` costs inside every `…Signed` cell (a relayed `setAttribute` is 62,646 gas against 35,024 direct); on-chain Groth16 verification 301,660 gas | #50, #58 |
| Layer 5 (Z-E expectations) | prove 398.6 ms, verify 18.42 ms medians; a Schnorr proof-of-knowledge transaction 28,775 gas via the ecrecover trick | #57, #58, #59 |

## 7. Detail

### 7.1 The three signature schemes on chain

| Scheme | Digest | Recovery | Low-s | Chain id | Where |
|---|---|---|---|---|---|
| ERC-1056 `…Signed` | `keccak256(0x19 ‖ 0x00 ‖ registry ‖ nonce ‖ identity ‖ name ‖ args)` | raw `ecrecover` | no | no (D52) | `EthereumDIDRegistry.sol:181–193` |
| MOBI VID V2 `attestEvent` | an EIP-191 0x45 hash over a digest that binds the contract and the chain id | OpenZeppelin `ECDSA.recover` | yes | yes | `MOBIVIDRegistryV2.sol:439–445` |
| Schnorr proof of knowledge | `R' = s·G − e·P` computed through `ecrecover`, addresses compared | `ecrecover` as a scalar-multiplication oracle | — | — | `SchnorrEcrecoverVerifier.sol:5–25` (atlas ALG-15) |

Three schemes, chain-id binding in one of them: the atlas calls this "uneven signature discipline" and it is
where the defect log concentrates (atlas §L5 header).

### 7.2 The credential proof, byte by byte

```
payload   = canonical(document without proof) ‖ "." ‖ canonical(proof options)      vc_issuer.py:340-349
digest    = sha256(payload)                                                          :357
message   = EIP-191 0x45: "\x19Ethereum Signed Message:\n32" ‖ digest               encode_defunct
signature = ECDSA_secp256k1(message), encoded r‖s‖v with v in {27,28}, low-s         :367-392
verify    = recover(message, signature) == address in the issuer DID                 :395-401; vc_verifier stage 6
```

`canonical` is sorted-key, minimal-separator JSON (`vc_issuer.py:48–56`), not URDNA2015 (the documented
deviation, #4). Selective disclosure hashes each claim as `sha256(salt ‖ name ‖ canonical({"v": value}))`
(`:96–101`), so a disclosed claim is checked against a digest the signature already covers (W-10).

### 7.3 The V2V message signature

The testbed provider signs `json.dumps({'message': m, 'timestamp': t}, sort_keys=True)` with `ec.ECDSA(SHA256)`
over the vehicle's secp256k1 key (`erc1056_provider.py:583–591`): the generation time is inside the signature,
which is what makes the freshness window of W-08 meaningful. The signed message carries the DID and the
timestamp beside the signature (`:594–600`); it is 596 bytes against 1,078 to 1,110 bytes for the PKI message
that carries its PEM certificate (#23).

### 7.4 Hash uses and their entropy

| Use | Hash | Salted or keyed? | Consequence |
|---|---|---|---|
| replay-cache key | SHA-256 of the signed bytes, keyed by (receiver, sender) | — | a malleated signature does not make a "new" message (`freshness.py:18–21`) |
| VC claim digests | SHA-256 | salted per claim | selective disclosure without revealing undisclosed claims |
| MOBI VID `vinHash` | keccak/SHA-256 | salted | the published hash does not enumerate |
| testbed identity address | SHA-256 of the VIN | **unsalted** | enumerable per make, plant and year (D64) |
| database journal | SHA-256 chain; VIN as HMAC-SHA-256 | keyed | tamper evidence inside the journal; VIN not enumerable from the file (`sqlite_lifecycle.py:12–20`, `:83–84`) |
| ZK-VIN commitment | Poseidon(VIN, year, region, salt) | salted | hiding and binding (atlas PF-34: hiding iff salted) |

### 7.5 Defects in this component

| Defect | What | Status |
|---|---|---|
| D53 | raw `ecrecover` with no zero-signer check seizes `owners[0x0]` | open (WM-2 C2); upstream-fidelity question |
| D64 | unsalted SHA-256 VIN → identity address in the testbed | open; the claim of VIN privacy narrowed |
| D22 rest | no low-s guard on the hybrid's signed operations | open, low |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `vc-suite` | the proof encoding, key binding, negative cases | 118 tests (`2_w3c-ssi-layer/verifiable-credentials/tests`) | `stack/runs/2026-12-12T09-09-10Z_quick`: 118 passed; environment header records coincurve 21.0.0, cryptography 50.0.1, eth_account 0.14.0 |
| `zk-tests` | the sigma protocols, Poseidon commitments, Merkle membership, the five zkid mutants' coverage | 49 tests; #59 timings | same run: 49 passed |
| `zk-prove` | one honest Groth16 proof verified, five false statements rejected | #57 | same run: 10 PASS lines |
| `v2v-sim`, `cav-run` | secp256k1 (SSI) and P-256 (PKI) verify latencies on this host | #27, #63 | same run: SSI warm median 0.197 ms at 20 vehicles, 10 s; compared within the run only |
| `hardhat-tree` | `ecrecover` paths of every contract, the attestation's low-s and zero-signer rejection | #28 | same run: 564 passing |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only vc-suite,zk-tests,zk-prove
cd 5_zkp-agent-identity && python3 bench/sigma_bench.py              # the sigma timings and exact operation counts (#59)
cd 5_zkp-agent-identity && python3 bench/vin_bruteforce.py           # the VIN enumeration (#60); seconds on one core
cd 5_zkp-agent-identity && bash mutate_zkid.sh                        # five mutants of zkid, each must be caught
pip show coincurve cryptography eth-account                          # the versions your latency figures must travel with
```

What moves: every latency with the host and the library versions; the sigma operation *counts* do not (#59).
What must not move: the proof-encoding rejections in `vc-suite`, the false-statement rejections in `zk-prove`.
A verifier built on another library must still reject high-s and `v` in {0, 1}: `vc_issuer.check_signature_encoding`
is the reference.

## 10. Open items

- D53 (zero signer on W-14's registry), D64 (unsalted VIN hash in the testbed), D22 rest (low-s on the hybrid).
- The Groth16 keys are from an insecure single-party setup; a ceremony is deployment work, not thesis work.
- No constant-time claim is made for `zkid`; no claim about RFC 6979 or AES-GCM nonce handling is made beyond
  what the libraries document (standard text; not verified in this repository).
