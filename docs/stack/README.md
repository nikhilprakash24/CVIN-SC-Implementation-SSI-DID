# The Stack Walkthrough — index

**Generated** by `stack/make_stack_map.py` from `stack/stack.yaml`; do not edit. **Author:** Nikhil Prakash (MASc, UBC ECE). **Plan:** `docs/PLAN_STACK_WALKTHROUGH.md`. **Revision of the model:** A (2026-12-12, after-action report 51).

Every part of this implementation is one component with an id. The map places each component in its layer; the id leads to the component's dossier, which follows one fixed section order (plan §4). The runner (`stack/run_stack.py`) runs the stack end to end under a settings profile and writes a dated report under `stack/runs/`; the stages column below says which stages exercise each component.

![The stack map](STACK_MAP.svg)

Components: 32. Dossiers written: 15. The remaining dossiers are written in the phase named in each row.

## L7 — Application and identity-to-identity communication

| Id | Component | Standard it implements or approximates | Dossier | Runner stages | Register rows | Drawings |
|---|---|---|---|---|---|---|
| **W-01** | V2V message path — SUMO-style V2V simulation: PKI and SSI layers sign and verify 10 Hz safety messages; injected attacks | SAE J2735 BSM at 10 Hz; IEEE 1609.2-style signing as the baseline | pending (phase 4) | `v2v-sim`, `v2v-stats` | #27, #36, #39 | BP-302, BP-502 |
| **W-02** | Infrastructure messaging — RSU, signal controller and TMC as DIDs issued by a road authority; verifier v3; signed SPaT at 10 Hz | SAE J2735 SPaT/MAP; IEEE 1609.2 application certificates and ETSI TS 103 097 as the model | pending (phase 4) | `infra-stats` | #44, #45, #46, #47, #48 | — |
| **W-03** | CAV scenario suite — Six connected-vehicle applications on real SUMO traffic, both identity stacks on the same messages | SAE J2945/1 and J2735 message classes; per-application latency budgets read at source | pending (phase 4) | `cav-run` | #63, #64, #65, #66, #67, #68, #69 | — |
| **W-04** | Lifecycle use cases and backends — Twelve end-to-end vehicle lifecycle use cases with real verification; lifecycle backends with parity | MOBI VID II lifecycle event set | pending (phase 4) | `use-cases` | #33, #35 | BP-301, BP-303, BP-304 |
| **W-05** | Identity providers and the comparison framework — One provider interface over ERC-1056, MOBI VID, the centralised registry and PKI; the framework that compares them | thesis-defined provider interface | pending (phase 4) | `testbed-tests` | #21 | — |
| **W-06** | Baselines — PKI and the centralised registry — An IEEE 1609.2-style certificate stack and a plain mutable registry, the two non-ledger comparators | IEEE 1609.2 / X.509 with P-256; a database | pending (phase 4) | `v2v-sim`, `testbed-tests` | #21, #27 | BP-402 |
| **W-07** | The Steward (agent-wrapped identity) — An agent that holds the vehicle's keys, compiles the owner's rules to a signed policy, computes proofs and bounds leakage | thesis-defined | pending (phase 4) | `zk-tests`, `steward-demo` | #59, #60, #61, #62 | — |
| **W-08** | Freshness-k and the replay cache — Re-check identity state every k messages; message age window; bounded per-receiver replay cache | thesis-defined; bounds revocation lag at k − 1 messages | pending (phase 4) | `freshness-k`, `v2v-sim` | #32, #37, #46, #65, #69 | BP-302, BP-502 |

## L6 — Identity: DIDs, credentials, profiles, proofs

| Id | Component | Standard it implements or approximates | Dossier | Runner stages | Register rows | Drawings |
|---|---|---|---|---|---|---|
| **W-09** | DID resolver — did:ethr, did:nft, did:key and did:mobi to W3C DID documents; the external W3C DID test suite | W3C DID Core v1.0; did:ethr DID method specification | pending (phase 3) | `did-resolve`, `python-layers` | #24, #26 | BP-201 |
| **W-10** | Verifiable credentials — Issuer, holder wallet with selective disclosure, seven-stage offline verifier, revocation registry, ten schemas | W3C VC Data Model v2.0; Data Integrity proofs (thesis-defined EIP-191 cryptosuite); SD-JWT-style digests | pending (phase 3) | `vc-suite` | #4 | BP-202, BP-203 |
| **W-11** | MOBI VID I and II (Python layer) — Birth certificate as a W3C VC anchored by content hash; eleven lifecycle event types; AES-256-GCM VIN cipher | MOBI VID I (birth) and VID II (lifecycle) | pending (phase 3) | `mobi-vid-suite` | #28, #34 | BP-204, BP-205 |
| **W-12** | W3C compliance checker — Forty-four executable checks against DID Core v1.0 and VC Data Model v2.0, with the two documented deviations counted as failures | W3C DID Core v1.0; VC Data Model v2.0 | pending (phase 3) | `compliance` | #4 | — |
| **W-13** | ZK-VIN and the zkid primitives — Prove manufacturer, model year and region of a committed VIN without revealing it; Groth16 circuit; sigma protocols | Groth16 over BN254; Poseidon; Fiat–Shamir; thesis-defined statement | pending (phase 3) | `zk-prove`, `zk-tests` | #55, #56, #57 | — |

## L5 — Ledger semantics: the contracts (the nine substrates and the thesis's own)

| Id | Component | Standard it implements or approximates | Dossier | Runner stages | Register rows | Drawings |
|---|---|---|---|---|---|---|
| **W-14** | ERC-1056 registry and the vehicle profile — The upstream-faithful event-log DID registry (identities exist before any transaction) and the VIN-binding wrapper | ERC-1056 Ethereum Lightweight Identity; DIF ethr-did-registry; did:ethr | [W-14_erc1056_registry.md](W-14_erc1056_registry.md) | `hardhat-tree`, `gas-benchmark`, `freshness-k` | #1, #2, #6, #25, #30, #32, #47 | BP-103, BP-106, BP-201, BP-501 |
| **W-15** | CVIN-Combined hybrid — The thesis's own substrate: an ERC-1056-style event identity with ERC-735-style on-chain claims, paying the claim price only when a claim is needed | thesis-defined composition of ERC-1056 and ERC-735 | [W-15_cvin_combined.md](W-15_cvin_combined.md) | `hardhat-tree`, `gas-benchmark` | #25, #29, #30, #34 | BP-105, BP-106 |
| **W-16** | ERC-721 vehicle NFT — The vehicle as a non-fungible token with VIN binding, roles and records; thin and monolithic variants | ERC-721 | [W-16_erc721_vehicle_nft.md](W-16_erc721_vehicle_nft.md) | `hardhat-tree`, `gas-benchmark` | #3, #6, #25 | BP-106 |
| **W-17** | ERC-725 proxy account — The 2018 proxy-account form: one owner, key store, execute | ERC-725 (proxy account, early form) | [W-17_erc725_proxy.md](W-17_erc725_proxy.md) | `hardhat-tree`, `gas-benchmark` | #25, #29 | BP-106 |
| **W-18** | ERC-725 X/Y account — Generic executor (X) and key-value data store (Y) as the vehicle's account | ERC-725X and ERC-725Y | [W-18_erc725xy_account.md](W-18_erc725xy_account.md) | `hardhat-tree`, `gas-benchmark` | #25 | BP-106 |
| **W-19** | ERC-735 claim holder — Claims signed by issuers and held on chain by the identity | ERC-735 | [W-19_erc735_claim_holder.md](W-19_erc735_claim_holder.md) | `hardhat-tree`, `gas-benchmark` | #25 | BP-106 |
| **W-20** | ERC-1155 soulbound credential — Multi-token credentials bound to the vehicle; transfer blocked so the identity cannot be stolen by moving it | ERC-1155 | [W-20_erc1155_soulbound.md](W-20_erc1155_soulbound.md) | `hardhat-tree`, `gas-benchmark` | #25, #28 | BP-106, BP-403 |
| **W-21** | ERC-4337 vehicle account and minimal EntryPoint — Account abstraction: UserOperations validated by the account, guardian recovery; a representative EntryPoint | ERC-4337 (EntryPoint is a minimal representative; gas is a lower bound) | [W-21_erc4337_account.md](W-21_erc4337_account.md) | `hardhat-tree`, `gas-benchmark` | #25, #28 | BP-106, BP-403 |
| **W-22** | LSP8 identifiable digital asset — LUKSO's identifiable asset with a data store per token, as the vehicle identity | LSP8 (representative; no LUKSO package) | [W-22_lsp8_asset.md](W-22_lsp8_asset.md) | `hardhat-tree`, `gas-benchmark` | #25 | BP-106 |
| **W-23** | MOBI VID registries (on chain) — VID I birth registration and VID II lifecycle events with owner-consented, chain-bound attestation (found and fixed); the ERC-1056 copy the layer uses | MOBI VID I and II as an application profile on ERC-1056 | [W-23_mobi_vid_registries.md](W-23_mobi_vid_registries.md) | `hardhat-tree`, `gas-benchmark`, `mobi-vid-suite` | #25, #28, #34 | BP-204, BP-205 |
| **W-24** | ZkVinGate and the Groth16 verifier — An identity-dependent transaction admitted only with a valid ZK-VIN proof; per-scope nullifier; generated verifier | Groth16 on-chain verification (snarkjs-generated verifier) | [W-24_zkvin_gate.md](W-24_zkvin_gate.md) | `zk-contracts` | #58 | — |
| **W-25** | IDTx prototype (IdtxExecutor) — Identity-dependent transactions against the unmodified ERC-1056 registry: owner, delegate and commitment dependencies | thesis-defined (Phase 2 F1) | [W-25_idtx_prototype.md](W-25_idtx_prototype.md) | `idtx-tests` | — | — |

## L1 to L4 — Primitives, authenticated data, agreement, execution

| Id | Component | Standard it implements or approximates | Dossier | Runner stages | Register rows | Drawings |
|---|---|---|---|---|---|---|
| **W-26** | Cryptographic primitives and libraries — secp256k1 ECDSA with recovery, keccak-256, EIP-191, P-256, AES-256-GCM, Poseidon; coincurve, cryptography, OpenZeppelin ECDSA, noble | SEC 2; EIP-191 and EIP-2; FIPS 186; NIST SP 800-38D | [W-26_crypto_primitives.md](W-26_crypto_primitives.md) | `vc-suite`, `zk-tests` | #27, #55 | BP-101 |
| **W-27** | Chain and execution environment — Hardhat network (chain 31337), EVM cancun, solc 0.8.24 with optimizer and viaIR, the gas schedule, block gas limit; Besu consortium as designed, Sepolia as the pending witness | Ethereum execution semantics; EIP-170 (disabled here); EIP-2028 calldata pricing | [W-27_chain_environment.md](W-27_chain_environment.md) | `compile` | #25, #47 | BP-102 |
| **W-28** | Authenticated data and storage — The event log and the changed() linked list the resolver walks; contract mappings; the bounded replay cache; the revocation registry | Ethereum receipts, logs and storage tries; thesis-defined caches | [W-28_authenticated_data.md](W-28_authenticated_data.md) | `hardhat-tree` | #29, #30, #31 | BP-103, BP-201 |

## Measurement and process (cross-cutting)

| Id | Component | Standard it implements or approximates | Dossier | Runner stages | Register rows | Drawings |
|---|---|---|---|---|---|---|
| **W-29** | Gas benchmark and metrics harness — The nine-standard gas table, the 18-operation catalogue with lifecycle and scale, scaling experiments, the pseudonym pool | thesis-defined method (operation definitions in docs/MEASUREMENT_CONDITIONS.md) | pending (phase 5) | `gas-benchmark`, `metrics-harness` | #25, #29, #30, #31, #34, #38, #40, #41 | BP-501, BP-503 |
| **W-30** | Security harness and threat model — Fifty-four attack cells with exact expected reverts and a differential control; the Dolev–Yao adversary model A1 to A4, goals G1 to G8 | thesis-defined | pending (phase 5) | `hardhat-tree` | #28 | BP-401, BP-402, BP-403 |
| **W-31** | Grand sandbox — Per-option manifests (stances), adapters, the nine uniform L1 mechanisms, demos of every public function, one runner | thesis-defined | pending (phase 5) | `hardhat-tree`, `python-layers`, `grand-demos` | — | BP-104 |
| **W-32** | Reproducibility machinery — Run stamps with clean-code flags, the determinism seed, the claim register and test register, the stale-figure and guard checks, CI | thesis-defined | pending (phase 5) | `stack-check` | — | BP-601 |

## How to run the stack

```bash
python3 stack/run_stack.py --list                    # stages and profiles
python3 stack/run_stack.py --profile quick           # about two minutes here; writes stack/runs/<stamp>/REPORT.md
python3 stack/run_stack.py --profile standard        # adds the chain-backed suites, multi-run statistics, layer 5 contracts
python3 stack/run_stack.py --profile quick --set vehicles=100 --set duration=20   # other settings
```

Prerequisites and what each profile does: `stack/README.md`. A run report is a reproduction with its own environment header; it is compared with the results of record and never replaces them (plan, decision ST-1).
