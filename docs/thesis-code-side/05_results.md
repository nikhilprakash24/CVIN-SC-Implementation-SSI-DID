# Chapter 5 — Results

Every number here is of status V in the claim register at `99bb5e7` (default branch `172a99b` merged) or is read from the named result file. Register
rows are cited as `#n`. Gas is in gas units and is exact; latencies are medians of per-run medians with 95 % bootstrap
intervals unless stated. Condition tags are from §3.2.

## 5.1 Setup of record

| Item | Value |
|---|---|
| Compiler and EVM | solc 0.8.24, optimizer 200 runs, viaIR, compiled for cancun; Hardhat 2.28.6 executes under its default `osaka` schedule |
| Network | Hardhat in-process, chainId 31337, automine; HTTP JSON-RPC variant for #39 |
| Libraries | OpenZeppelin 5.0.2, ethers v6, Node 22 (lockfile) |
| Point benchmark run of record | `4_comparison-framework/results/gas_comparison.csv`, re-run of record `e3a8014` (2026-10-31, after the `mintVehicle` re-entrancy fix); every cell but the ERC-721 deployment identical to the 2026-10-24 run |
| Harness run of record | `results/metrics/latest` = `2026-10-31T03-29-43Z_291a801` |
| V2V campaign of record | `cv2x-testbed/sumo/run_v2v_stats.py`, 50 vehicles, 10 Hz, 20 s, seeds 1–30 (#27) |
| CAV suite | SUMO 1.28.0, 15 arms × 30 seeds, Xeon 2.10 GHz, Python 3.13.18, coincurve 21.0.0 (#63–#68) |
| ZK tier | circom 2.2.2, snarkjs, Groth16, code `978988e` (#56–#62) |

## 5.2 RQ1: gas across nine standards

### 5.2.1 The point benchmark (M1, N = 30, σ = 0)

**Table 5.1 — Gas per operation, identical operation set.** Source: `gas_comparison.csv` (#25). "—" means the
standard has no such operation. † ERC-1056 and CVIN-Combined identities exist without a transaction; the cell is the
first key publication on a bare identity, not a creation.

| Standard | Deploy | Create identity | Update attribute | Add delegate / claim | Revoke | Transfer |
|---|---:|---:|---:|---:|---:|---:|
| CVIN-Combined | 1,531,487 | **52,216**† | 35,116 | 291,977 | 73,248 | 51,747 |
| ERC-1056 | 958,726 | 52,594† | 35,494 | 54,831 | 35,046 | 51,754 |
| ERC-1155 | 2,871,435 | 107,729 | 51,199 | 80,131 | 33,049 | 86,298 |
| LSP8 | 1,670,271 | 152,644 | 55,133 | — | 42,116 | 80,568 |
| MOBI-VID-V2 (profile) | 4,370,866 | 299,165 | 307,254 | 57,667 | 75,404 | 200,155 |
| ERC-725 | — (per identity) | 519,384 | 137,096 | 119,996 | 43,388 | 28,390 |
| ERC-721 | 2,787,288 | 545,101 | 119,737 | 48,302 | 27,677 | 174,670 |
| ERC-4337 | 456,294 (EntryPoint) | 759,088 | 49,343 (direct); 96,173 via EntryPoint | 47,557 | 25,429 | 28,539 |
| ERC-725xy | — (per identity) | 1,680,816 | 49,937 | — | — | 28,834 |
| ERC-735 | — (per identity) | **1,757,893** | 83,341 | 298,358 | 72,195 | 28,812 |

Findings:

1. **The create column spans 33.7×**, from 52,216 to 1,757,893 (#25). The three cost classes of §2.2 appear in order:
   first-write-on-implicit-identity (52k), mint (108k to 545k), deployment per identity (519k to 1.76 M). ERC-735 is
   the heaviest, ERC-725xy second, ERC-4337 third; the frozen chapter 5 called ERC-4337 second-highest and its own
   table does not support that.
2. **Account-abstraction indirection costs a fixed 46,830 gas per operation**: the same attribute write is 49,343 direct
   and 96,173 through the EntryPoint (#25). The harness measures the same overhead at +47,116 on its fixture (#34).
   Bundler and paymaster costs are excluded; the figure is a lower bound.
3. **Storing a verifiable claim on-chain costs several times an event write** wherever it is done: 291,977
   (CVIN-Combined) and 298,358 (ERC-735) for a claim with an issuer signature, against 54,831 for an ERC-1056 delegate.
4. **Update does not separate the classes the way creation does.** ERC-721 and ERC-725 update at 3.4× and 3.9× ERC-1056,
   not 10×. That is the half of H1 that is not supported.
5. **Transfer is cheapest on the per-identity contracts** (28k to 29k, an owner-key write) and dearest on the token
   (174,670) and the profile (200,155), which move a record with the owner.

The ordering is stable under optimizer runs of 1, 200 and 10,000 and every message-call operation moves by a fraction
of a percent; only the ERC-725xy deployment moves, trading code size for runtime cost. The HTTP-RPC condition (#39)
gives every gas value identical to the in-process run on all 491 common cells.

### 5.2.2 The harness per-operation table (M1-H)

The harness uses fresh accounts and the fixed dataset, so its cells differ from Table 5.1 by cold and warm slot effects
and by what each adapter counts as "create". They are reported separately and never mixed.

**Table 5.2 — Harness L1, create (C1) and set attribute (U3), gas.** Source: `results/metrics/latest/tables/crud_gas.md` (#34).

| Column | C1 create | U3 set attribute |
|---|---:|---:|
| ERC-1056 (pure) | 76,830 | 35,024 |
| ERC-1056 (wrapper) | 145,684 | 44,677 |
| ERC-1155 | 107,729 | 80,131 |
| LSP8 | 135,544 | 100,574 |
| CVIN-Combined | 271,402 | 51,742 |
| ERC-721 | 402,567 | 120,061 |
| ERC-725 | 656,480 | 119,996 |
| ERC-4337 | 808,431 | 94,651 (141,767 as a UserOperation) |
| ERC-725xy | 1,730,753 | 95,334 |
| ERC-735 | 1,757,893 | 318,054 |

The not-applicable cells are findings in themselves: ERC-735, ERC-1155, ERC-725xy and LSP8 have no delegate
primitive; ERC-735 and LSP8 have no issuer-key anchor; only pure ERC-1056 and ERC-4337 have a relayed write path. The
relayed path costs +27,622 on ERC-1056 (62,646 against 35,024) and +47,116 on ERC-4337 (#50).

### 5.2.3 On-chain footprint

The harness traces every transaction. For the same attribute write, ERC-1056 executes 1 SSTORE with 0 fresh slots and
288 bytes of log; ERC-721 4 SSTOREs with 4 fresh; ERC-725 5 with 4; ERC-735 13 with 12 (#49). Over the 17-event
lifecycle the zero-to-non-zero SSTORE counts are 8 (ERC-1056), 9 (wrapper), 92 (ERC-721), 83 (ERC-725), 149 (ERC-735),
21 (ERC-1155), 38 (ERC-725xy), 42 (LSP8), 37 (ERC-4337) and 81 (CVIN-Combined) (#35); they count writes, not net
state.

## 5.3 H4: MOBI VID across backends, and the hybrid

**Table 5.3 — MOBI VID operations on five backends.** Source: `mobi_vid_backends.json` (`mobi_vid_backend_sweep.js`).
Gas is the sweep's value on the merged contracts before the WM-2 C2 attestation hardening; fidelity is native support
for birth anchor, lifecycle events, multi-party attestation, verifiable claims, revocation.

| Backend | Birth attestation | Lifecycle event | Third-party attestation | Fidelity |
|---|---:|---:|---:|---|
| ERC-1056 | 51,944 | 34,928 | 61,501 (approximation: owner-signed) | 3 / 5 |
| ERC-1155 | mint | credential mint | second issuer mints, no link | 3 / 5 |
| ERC-735 | 295,242 | 295,277 | claim | 5 / 5 |
| CVIN-Combined | claim | claim | claim | 5 / 5 |
| MOBI-VID-V2 | birth record | typed event | attestation record | 5 / 5 |

Birth and lifecycle records are native everywhere. Third-party attestation is native only where the chain holds a
signature-checked record: on ERC-1056 the signed-attribute path verifies a signature on-chain but the signer must be
the owner, so it cannot express an independent party, and the on-chain footprint of a genuine attestation is the
owner authorising the attester as a delegate (54,843 gas); on ERC-1155 the nearest analogue is a second issuer minting
a corroborating credential with no signature and no link to the event. The MOBI profile records the most structure
(typed events, odometer, jurisdiction, roles, a verified flag, the salted VIN hash) and pays for it; its purpose-built
attestation is nonetheless the lightest native attestation in the sweep because it stores a compact record rather
than a full claim struct. On the fidelity-per-gas plane CVIN-Combined is the cheapest backend to reach 5 / 5. Whether
that makes it non-dominated depends on the criteria; §5.6.3 and §6.1 give the six-criterion answer.

The pre-registered lifecycle parity experiment (M4, #33) prices the same operations through the Python layer against
a centralised registry: birth 14.13 ms and 398,298 gas on MOBI VID V2 against 0.0028 ms centralised; lifecycle event
11.86 ms and 255,267 gas against 0.0064 ms; ownership transfer 11.51 ms and 182,144 gas against 0.0019 ms (n = 50,
median). The milliseconds are HTTP round trips to the node; the gas is the chain's.

## 5.4 RQ4: identity verification in the message path

### 5.4.1 V2V, the campaign of record (#27)

**Table 5.4 — Verification time per message at the receiver, ms, 50 vehicles, 10 Hz, 20 s, seeds 1–30.**

| Path | Cold (first contact) | Warm (per message) |
|---|---|---|
| SSI (secp256k1, `V2VSafetyCredential`) | 0.363 [0.355, 0.387] | **0.142 [0.141, 0.143]** (p95 of run medians 0.146) |
| PKI (IEEE 1609.2-style, P-256) | 0.210 [0.204, 0.214] | 0.090 [0.089, 0.091] |
| Verifications | 1,650,318 | |
| Attacks injected / rejected | 210 (7 × 30) / 210 | |
| Benign messages rejected | 0 | |

Verifying a pre-issued credential off-chain adds a seventh of a millisecond per warm message and a third on first
contact. SSI is slower than PKI and the intervals do not overlap, so the difference is resolved; both are small against
a 100 ms message interval. The Phase 5 stage timers (indicative, one seed) split the SSI cold path into 0.259 ms of
credential verification and binding and 0.167 ms of signature recovery, and the PKI cold path into 0.126 ms of chain,
validity and revocation-list checks and 0.097 ms of ECDSA; with timers on only the proportions are usable, and they say
the credential stage, not the signature, dominates the SSI cold path.

The Phase 5 rogue-vehicle run (one seed, indicative) rejected 617 of 617 receptions from an uncredentialed rogue and
517 of 517 from a tampering one (500 at the signature, 17 at the binding). A replaying rogue had 17 of 517 receptions
accepted: relays to receivers outside the original sender's neighbourhood, inside the freshness window, that had never
heard the original. A per-receiver replay cache cannot detect that case; it is carried to Chapter 7 as a limitation.

### 5.4.2 The price of freshness (#32, #37, #52, #55)

A verifier that resolves the sender's identity through the registry on every message (k = 1) takes a median 14.284 ms;
one that resolves once and caches (k = ∞) takes 0.346 ms. The amortised mean follows t_eff = 0.346 + 13.938 / k ms
within 1 to 4 %, so re-checking every message costs about forty times the cached path (#32). A one-call probe
(`getIdentityInfo`, with a full resolution only if the identity moved) costs 3.0 to 3.2 ms against 14.1 to 14.8 ms for
the full refresh (#37); measured back to back on one host, the chain part is 18.80 ms for the full refresh (4 RPCs) and
5.85 ms for the probe (1 RPC), 3.2× cheaper (#55). Through the testbed's provider interface the uncached ERC-1056
`verify_message` costs 15.513 ms against 0.226 ms for PKI, and `register_identity` 17.970 ms against 3.691 ms (#21).
The signed message itself is 596 bytes carrying a DID against 1.08 to 1.11 kB carrying a PEM certificate (#23).

### 5.4.3 Infrastructure messaging: I1 to I5 on verifier v3 (#44–#48)

| Item | Pre-registered | Observed | Verdict |
|---|---|---|---|
| I1: warm SPaT verify ÷ warm BSM verify | in [0.80, 1.20]; falsified above 2.0 | median of 30 per-run ratios **1.197** [1.193, 1.201] | at the edge of the band, not falsified |
| I2: every registered attack rejected for its reason | 15 checks (12 attacks, 3 warm variants) | 15 of 15, 30 of 30 runs; no legitimate SPaT rejected | PASS |
| I3: messages accepted after revocation with re-check every k | at most k − 1 | 0 / 4 / 24 for k = 1 / 5 / 25; every remaining message with no re-check | PASS |
| I4: on-chain cost of a roadside-unit identity | reported | creation 0; key anchor 52,582–52,606 over seeds 1–30 (seed 1: 52,606); endpoint 34,050; hand-over 51,754; rotate 35,510; revoke old key 35,062 | reported |
| I5: cryptographic cost on the controller → RSU → vehicle path | reported | **0.805 ms** [0.800, 0.810], sum of four per-run medians, not a path latency | reported |

The pre-registered expectation that I4 runs would be byte-identical did not hold for random keys and holds once the
keys are derived from a declared seed (amendment A4; every difference is a multiple of 12 gas from calldata zero bytes).

### 5.4.4 The CAV scenario suite on real SUMO traffic (#63–#68, post-freeze)

**Table 5.5 — Identity share of budget and hardware headroom, main arms, median over 30 seeds.** Source:
`docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`. Headroom is the factor by which every verification could slow before the
p99 arrival-to-verified time exceeds the budget.

| Scenario | High-rate class (budget) | Identity share, p99, PKI / SSI | Headroom PKI | Headroom SSI | PKI ÷ SSI | Neighbours, median (max) |
|---|---|---|---|---|---|---|
| C1 truck platoon with a join | PCM (10 ms), BSM (100 ms) | PCM 3.2 % / 7.3 %; BSM 0.3 % / 0.7 % | 19.0 [17.8, 19.9] | 10.2 [9.8, 10.9] | 1.84 | 13 (17) |
| C2 hard-braking warning | BSM (100 ms) | 0.4 % / 0.9 % | 76.4 | 46.7 [43.0, 48.4] | 1.63 | 7 (12) |
| C3 signalised intersection | BSM, SPaT (100 ms) | 0.4 % / 0.9 % | 19.9 | 12.7 [12.2, 13.1] | 1.59 | 19 (39) |
| C4 emergency preemption | BSM (100 ms) | 0.3 % / 0.6 % | 24.9 | 16.0 [15.8, 16.5] | 1.55 | 18 (45) |
| C5 cooperative merge | BSM (100 ms) | 0.4 % / 0.9 % | 33.1 | 20.4 [19.3, 21.8] | 1.64 | 17 (26) |
| C6 congested grid | BSM (100 ms) | 0.3 % / 0.7 % | 13.2 | 8.5 [8.1, 8.8] | 1.56 | 40 (74) |

**Table 5.6 — Pre-registered verdicts as observed.**

| Id | Threshold | Observed | Verdict |
|---|---|---|---|
| H-1 identity share ≤ 10 % of every high-rate budget | | largest 7.3 % (C1 PCM, SSI); 16 of 16 within | PASS |
| H-2 headroom ≥ 10 in every scenario and stack | | 11 of 12; C6 SSI 8.5 | **FAIL** |
| H-3 PKI ÷ SSI headroom ≤ 2.0 | | 1.55 to 1.84 | PASS |
| H-4 every attack refused (#64) | | **5,438,171 of 5,438,171**, 27 attack rows, each with its pre-registered reason | PASS |
| H-5 re-check every k: accepted after revocation < k | | k = 30: 24 (0.80 s); k = 5: 4; k = 1: 0 | PASS |
| H-6 no re-check: every receiver still accepts the revoked member at the end | | vehicle layer 30 of 30; role layer 8 of 30 | **FAIL** as written |
| H-6b (amendment A3) no *trusting* receiver refuses; every *late* receiver refuses | | 157 role and 180 vehicle trusting receivers, 0 refusals; 22 late receivers, 22 refusals | PASS |
| H-7 verified preemption shortens the emergency trip | | 60.1 s [60.1, 60.2] with preemption; unfinished (≥ 95.0 s) without, 30 of 30; saving ≥ 34.9 s | PASS |
| H-8 the check stops the intruder | | 0 grants with the check; median 55 grants per run without; +1.70 s [1.66, 1.83] cross-street waiting | PASS |
| H-9 re-check every 10 messages keeps ≥ 80 % of headroom | | 0.936 [0.885, 0.958] | PASS |
| H-10 a 300 msg/s replay flood keeps ≥ 80 % of headroom | | SSI 1.065, PKI 1.055 | PASS |

Two failures are results. H-2 asked for a factor of ten everywhere; in the densest grid, with a median 40 neighbours in
range, SSI leaves 8.5. H-6 failed because its test counted a truck that joined the platoon after the revocation and
refused the revoked member on first contact, which is the first-contact check working; the re-test as worded (H-6b,
pre-registered after the pattern had been seen and labelled so) passed on all 30 seeds with a per-receiver record. A
status check that adds 10 ms to each first-contact verification leaves C1 platoon control with a headroom of 0.7; one
that adds 100 ms cannot meet any budget at any hardware speed. The two main arms run in both sessions differ by up to
40 % in headroom between hosts (C1 SSI 7.3 against 10.2), which is why headroom is compared only within one session.

## 5.5 RQ3: W3C conformance (#4, #24)

The internal checker scores **94.3 %**: 41 PASS, 1 PARTIAL, 2 FAIL of 44 executed checks against DID Core v1.0 and VC
Data Model v2.0, with the ten SSI-principle items assessed in prose and excluded. The two failures are the deliberate
Data Integrity deviations (canonical JSON, unregistered cryptosuite) counted as failures by design; a third deviation,
the thesis-defined `credentialStatus`, is not visible in the score. The score was 93.2 % until the resolver returned
`methodNotSupported` for an unknown method, which moved one check from PARTIAL to PASS without changing the scoring.
The VC layer's own suite and the contract-binding suite (28 of 28 and 47 of 47 at #5, a superseded headline: both now run inside the 380 Python and 564 Hardhat totals of §5.1) pass. The external W3C DID test suite
passes **335 of 336** generated tests (identifier 3/3, core properties 88/88, production 48/48, consumption 3/3), also on
a `did:ethr` minted by the MOBI registry (#24).

What the score is matters more than its value. It is a structural self-score: most checks inspect documents the code
itself emits, and a security-relevant change to the verifier can leave it unchanged. It shows that on-chain identities
can be expressed in DID and VC structures through a resolution and issuance layer; it does not show third-party
conformance, and the resolver of record does not read chain state, so the external suite says nothing about whether
the documents track rotation or deactivation.

## 5.6 RQ2: security

### 5.6.1 The executable suite (#28)

Of 54 scenarios, 11 are not applicable to their target and **43 of 43 applicable attacks are defended**: each reverted
with its documented expected reason, with the differential control succeeding. The suite stays green in continuous
integration because the contracts defend.

### 5.6.2 The threat matrix

**Table 5.7 — Security profile per standard.** ✓ defended · ◐ partial · ✗ vulnerable · * reasoned from source · n/a.
Source: `security-analysis/results/security_matrix.json`.

| Standard | Impersonation | Replay | Identity theft | Sybil cost | Recovery | Privacy (VIN) |
|---|---|---|---|---|---|---|
| ERC-1056 | ✓ | ✓ | ◐ | ✗ | ✗* | ✓ |
| ERC-721 | ✓ | n/a* | ✗ | ✓ | ✗* | ✗ |
| ERC-725 | ✓ | n/a* | ◐ | ◐ | ✗* | ✓ |
| ERC-735 | ✓ | ◐ | ◐ | ◐ | ✗* | ✗ |
| ERC-1155 | ✓ | n/a* | ✓ (soulbound) | ✓ | ◐ (issuer re-bind) | ✗ |
| ERC-4337 | ✓ | ✓ | ◐ | ◐ | ✓ (guardian; D15) | ◐ |
| LSP8 | ✓ | n/a* | ✗ | ✓ | ◐ | ✗ |
| MOBI-VID-V2 | ✓ | ✓ | ◐ | ✓ | ✗* | ✓ (hashed VIN) |
| CVIN-Combined | ✓ | ◐ | ◐ | ✗ | ✗* | ◐ |
| W3C VC/VP (off-chain) | ✓ | ✓ | ✓ | ◐ | ◐ | ✓ |

Recovery is the sharpest differentiator. Only ERC-4337 offers on-chain key recovery, executed in the suite and
preserving the identity's address across a compromised owner key, with the open defect that the guardian keeps control
afterwards (D15). ERC-1155 and LSP8 offer issuer-mediated re-binding; the rest have none, so a compromised key is a
permanent loss. Identity theft follows the transfer model: on ERC-721 and LSP8 a stolen token moves the identity and
the VIN with it. Plaintext VINs are the norm on-chain: read-back found one on ERC-721, ERC-735, ERC-1155 and LSP8; the
MOBI profile stores a salted hash and ciphertext. The Sybil cell for ERC-1056 and CVIN-Combined is ✗ because an
identity costs nothing to create; the ✓ cells rest on issuer gating, not on gas, and so survive a free-gas network.

### 5.6.3 Found and fixed: `attestEvent` (#28, D54)

The MOBI registry's `attestEvent` originally stored an attestation signature it never verified. It was gated only by
the attester's role, so any role holder could attach any signature to any event, and a captured signature could be
replayed. The fix recovers the attester from a domain-separated, EIP-191, low-s signature and reverts on a mismatch;
the WM-2 C2 hardening added the owner-or-delegate check and one attestation per attester per event. Before-and-after
tests show a valid attestation succeeds and forged, wrong-key and replayed ones revert. Cost: 121,110 gas unverified
(July build) → 192,718 with recovery → **198,694 execution gas** after C2 (`receipt.gasUsed` 222,058–222,082 with
calldata zero bytes). The matrix's replay cell for the profile moved from partial to defended. A second found-and-fixed item, `mintVehicle` re-entrancy on ERC-721 (PR #24, re-run of record `e3a8014`), moved the
ERC-721 deployment 2,787,276 → 2,787,288 and no other cell.

### 5.6.4 The pseudonym pool (#38)

A pre-registered experiment put twenty pseudonyms per five-minute epoch on the ERC-1056 registry as delegates. Gas:
1,113,456 for the first epoch and 1,096,368 after, which is 0.76× the pre-registered ≈1.44 M and outside the ±10 %
band, so the gas verdict is **FAIL**. Linkability: one `eth_getLogs` on the identity returns all 60 pseudonyms, so
the delegate design is fully linkable by construction. Attribute-free per-pseudonym `did:ethr` identities cost 0 gas
and are not linkable by that query; with one attribute each they cost 1,454,728 (self-funded, re-linked by funding
transfers) or 1,586,908 (relayed, linked to the relayer's clients) per epoch. The result is that an event-log registry
is the wrong place for pseudonyms, which is what the SCMS design already says.

### 5.6.5 H5: the six-criterion dominance analysis (#36)

Over six declared criteria (lifetime gas, fresh storage writes, read-path RPC calls at history 50, read-path time after
the lifecycle, core operations supported, constant-time on-chain credential check), the Pareto frontier on cost alone is
{ERC-1056, ERC-1056 wrapper}; adding the read path adds ERC-1155 and ERC-725xy; on all six it is {ERC-1056, wrapper,
ERC-721, ERC-1155, ERC-725xy, ERC-4337}. **CVIN-Combined is dominated by ERC-4337 on all six criteria** and by five
substrates on cost alone. ERC-725 and ERC-735 are dominated on every set.

## 5.7 RQ1 extensions: scaling and lifetime (#26, #30, #31, #35)

**RQ-S1, marginal cost.** Fifty sequential appends on each standard give a constant marginal cost from the second
operation on (exact least-squares slope 0, R² undefined by design); the only dependence on position is a one-time
17,100-gas penalty on the first write of each cold counter or length slot. Appending is O(1) in gas because history is
aggregated off-chain at read time.

**RQ-S2, lifetime.** **Table 5.8 — Modelled fifteen-year lifetime gas** (1 birth, 35 appends across maintenance,
inspection and recall, 3 transfers; a model over an assumed profile, ±50 % band on the recurring load). Source:
`scaling_lifetime.json` at `291a801`.

| Standard | Lifetime gas | Composition |
|---|---:|---|
| ERC-1056 | **1,450,146** | 52,594 + 35 × 35,494 + 3 × 51,754 |
| ERC-1155 | 1,865,183 | |
| CVIN-Combined | 9,831,477 | claims at ≈280k each |
| MOBI-VID-V2 | 9,858,020 | typed events |
| ERC-735 | 11,692,104 | 1,757,893 + 35 × 281,365 + transfers |

The harness's 17-event MOBI VID lifecycle gives the same reversal on measured rather than modelled totals (#35):
ERC-1056 1,050,809 (wrapper 1,025,469), ERC-1155 1,261,575, LSP8 1,508,413, ERC-4337 2,221,290, CVIN-Combined
2,559,537, ERC-721 2,706,685, ERC-725xy 2,956,507, ERC-725 3,155,103, ERC-735 5,797,561; ERC-1056 is cheapest by 2.58×
over ERC-721 and 3.00× over ERC-725 (#30). Which standard is economical depends on whether the workload is creation or
history, a dimension the point benchmark cannot see.

**RQ-S3, verification scaling.** Per-vehicle verification time per broadcast interval grows linearly in the number of
neighbours at **0.156 ms per neighbour** (R² 1.0000) and does not saturate in the tested range; linear extrapolation
places saturation at **P\* ≈ 641** neighbours, an extrapolation that counts cryptographic load only (#26; the frozen
chapter's 609 is superseded). Verification time is flat in claim count up to 16 claims (0.186 to 0.190 ms) and rises to
0.301 ms at 32 (`scaling_verify.json`). On the read side, resolving an ERC-1056 identity after fifty history entries
takes 112 RPC calls and 87 KB in a median 113.287 ms in-process (p95 139.429), descriptive only (#31; the earlier run `7a59058` read 153.786 ms); the read path, not the write
path, is where history costs time, which is why the verifier caches.

## 5.8 The basic digital-identity set (#53, #54)

Mapping the hub's twelve-function interface onto the ten columns: Set A (identity and keys) is 12 of 12 natively only
on ERC-4337; ERC-1056 pure, ERC-725 and CVIN-Combined reach 11 of 12 (no executor); the wrapper and ERC-721 10; ERC-725xy
9; ERC-735, ERC-1155 and LSP8 8. Set B (credentials) is 5 of 5 on all but ERC-721 and ERC-1155 (no presentation write
path), ERC-735 and LSP8. A presentation anchor costs 34,206 on ERC-1056, 50,992 on CVIN-Combined, 71,764 on ERC-4337,
72,369 on ERC-725xy, 119,996 on ERC-725 and 294,628 on ERC-735; a signed execute 39,328 on ERC-725xy and 39,242 on
ERC-4337, and nowhere else. ERC-4337 is the only column every mapped operation of which is a native primitive.

## 5.9 RQ5: the zero-knowledge tier and the Steward (#56–#62)

**Table 5.9 — ZK-VIN cost and the pre-registered expectations.**

| Quantity | Value | Expectation | Verdict |
|---|---|---|---|
| Circuit | 3,498 constraints (1,667 non-linear), 3,505 wires, 6 public and 27 private inputs, 1 output | | |
| Prove, median (N = 10) | **398.6 ms** (360.2–431.5) | Z-E2 < 10 s | PASS |
| Verify off-chain, median (N = 30) | **18.42 ms** (15.45–26.59) | Z-E1 < 100 ms | PASS |
| `ZkVinGate.admit`, on-chain Groth16 | **301,660** gas; anchor 51,558; verifier deploy 500,396, gate 580,616 | Z-E3 | PASS |
| Proof size | 256 B calldata (725 B JSON), 7 public signals | Z-E4 | PASS |
| Schnorr proof-of-knowledge tx | 28,775 gas | | |
| Unsalted VIN hash, serial unknown | reversed in **3.58 s** (10⁶ candidates, 279,587 /s, one core) | Z-E7 | PASS |
| Narrowing attack, undefended | model year recovered exactly within 5 queries, 30 of 30 seeds | Z-E5 | PASS |
| Steward: leakage bound | ≤ 3.0 bits on all 60 pre-registered and 30 post-hoc insider runs | Z-E6 (a) | holds |
| Steward: honest service ≥ 90 % | < 90 % on 25 of 60 runs (minimum 70.0 %) | Z-E6 (b) | **FAIL** |

Six of seven expectations pass and one fails as pre-registered. A static per-verifier cap holds one identity to 2.0
bits but loses to a Sybil split of the verifier (5.0 bits, exact recovery on 30 of 30); the Steward's adaptive budget
holds leakage under the bound at the price of refusing too many honest requests. Against the budgets of RQ1 and RQ4
the tier is feasible at registration (one `admit` at 301,660 gas, about six ERC-1056 key writes) and at session time
(18 ms to verify), and not per message: 18.42 ms against a 0.142 ms warm verify. The manual-burden inventory (#62)
counts 7,268 field multiplications to verify one Schnorr proof by hand and 92,623 for a 6-bit threshold proof; the
counts are exact and the hand times are estimates (E).

## 5.10 Test totals of record

At the grand report of record (`sandbox/grand/report/GRAND_REPORT.md` on the default branch, 2026-12-11): smoke 11
adapters; L1 99 passing; L1 + L2 Hardhat 564 passing; L3 + L4 Python 380 passed; 92 demos, 1,758 steps, 597 transactions mined, 60 flagged, 0 failures; 12 of 12
lifecycle use cases. Nothing skipped.
