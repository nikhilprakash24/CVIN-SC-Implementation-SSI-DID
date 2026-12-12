---
id: CB-APP-F-preregistrations
kind: appendix
extends: Ch. 3 §3.9
sources: [docs/design/INFRASTRUCTURE_PREREG.md, docs/PLAN_MOBI_SUMO.md, docs/zkp/PLAN_1_ZKP_AND_AGENT_IDENTITY.md, docs/cav-scenarios/PREREGISTRATION.md, docs/testing/GAS_CHARTER.md, cv2x-testbed/cav/results/verdicts.json, cv2x-testbed/cav/results_h6/h6_retest.json, 5_zkp-agent-identity/results/zkvin_bench.json, register #33 #38 #44–#48 #58 #60–#62]
status: drafted
generated_by: tools/thesis_code_side/make_prereg_appendix.py (do not edit; run the script)
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Appendix F — The pre-registrations, verbatim, with verdicts

F.0 is the verdict table. F.1 to F.5 reproduce the pre-registration documents as committed, with headings demoted
two levels and nothing else changed; the SHA-256 of each source file is given so the copy can be checked against
the repository. Amendments are inside the documents, each dated and marked post hoc or not by its author.

## F.0 Verdicts

Observed values come from the committed verdict file named in the last column, or from the thesis register row
(`docs/MEASUREMENT_CONDITIONS.md`) where the verdict was recorded there. A marker names the amendment that bears on the item.

| Item | Threshold | Observed | Verdict | Amendment / post-hoc marker | Source |
|---|---|---|---|---|---|
| Z-E1 | verify median < 100 ms | 18.42 ms (N = 30; 15.45–26.59) | PASS |  | `5_zkp-agent-identity/results/zkvin_bench.json` (commit `978988e`) |
| Z-E2 | prove median < 10 s | 398.6 ms (N = 10; 360.2–431.5) | PASS |  | `5_zkp-agent-identity/results/zkvin_bench.json` (commit `978988e`) |
| Z-E4 | proof calldata < 1024 bytes | 256 B calldata (725 B JSON), 7 public signals | PASS |  | `5_zkp-agent-identity/results/zkvin_bench.json` (commit `978988e`) |
| H-1 | median share <= 0.10 for every high-rate class and stack | 16 of 16 rows; largest share 0.0729 (C1 PCM SSI) | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-2 | median scenario headroom >= 10 for every scenario and stack | 11 of 12 rows; lowest C6 SSI 8.53 | FAIL |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-3 | median headroom ratio PKI/SSI <= 2.0 in every scenario | 6 of 6 rows | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-4 | rejected = sent for every attack in every arm; role-layer reasons as pre-registered | 27 of 27 rows; 5,438,171 of 5,438,171 rejected | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-5 | SSI role layer: maximum accepted after revocation < k (k = 30, 5); = 0 (k = 1) | k = 30: max 24; k = 5: max 4; k = 1: max 0 | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-6 | no re-check: every receiver that trusts the revoked identity still accepts it at the end, every run | SSI-role: 8 of 30 runs; SSI-vehicle: 30 of 30 runs | FAIL | A2 post-hoc breakdown; test design fault, verdict kept | `cv2x-testbed/cav/results/verdicts.json` |
| H-7 | median paired (no_preemption - main) travel time > 0, interval excluding 0 | saving median 34.9 s [34.8, 34.9]; 30 of 30 unfinished without preemption | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-8 | (a) main: 0 grants to the intruder; (b) accept_all: >= 1 grant every run; (c) cross-street waiting accept_all - main > 0, interval excluding 0 | (a) 0 grants; (b) grants median 55, 30 of 30 runs; (c) +1.70 s [1.66, 1.83] | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-9 | median paired (headroom SSI refresh_k10 / main) >= 0.80 | SSI 0.936 [0.885, 0.958] | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-10 | median paired (headroom flood / main) >= 0.80, each stack | PKI 1.055; SSI 1.065 | PASS |  | `cv2x-testbed/cav/results/verdicts.json` |
| H-6b | every run, both layers: a trusting receiver exists, none refuses after the revocation, each accepts in the last second | SSI-role: 157 trusting, 0 refused; 22 late, 22 refused first; SSI-vehicle: 180 trusting, 0 refused; 0 late, 0 refused first | PASS | A3: written after the H-6 data; not a blind prediction | `cv2x-testbed/cav/results_h6/h6_retest.json` |
| I1 SPaT ÷ BSM warm verify | median ratio in [0.80, 1.20]; falsified > 2.0 | 1.197 [1.193, 1.201] | at the edge of the band, not falsified |  | register #44 |
| I2 forged / out-of-scope infrastructure messages rejected | every injected attack rejected for its reason | 15 of 15 checks, 30 of 30 runs; no legitimate SPaT rejected | PASS |  | register #45 |
| I3 trust in a revoked RSU, re-check every k | max accepted after revocation ≤ k − 1 for every finite k | 0 / 4 / 24 for k = 1 / 5 / 25; k = ∞ never refuses | PASS |  | register #46 |
| I4 on-chain cost of an RSU identity | reported | key anchor 52,582–52,606 gas over seeds (seed 1: 52,606); endpoint 34,050; hand-over 51,754; rotate 35,510; revoke 35,062 | reported | A4 fixed the key seed before the registered re-run | register #47 |
| I5 I2I back-haul cryptographic cost | reported | 0.805 ms [0.800, 0.810], sum of four per-run medians | reported |  | register #48 |
| M4 centralized registry ≥ 10× faster for writes | ≥ 10× on birth, lifecycle event, transfer (median, n = 50) | ≈1,850–5,930× (birth 0.0028 vs 14.13 ms; event 0.0064 vs 11.86; transfer 0.0019 vs 11.51) | PASS ×3 |  | register #33 |
| M4 history query equal once cached | equal | 0.240 vs 0.017 ms cached (ratio 0.072, set by the baseline's serialisation) | FAIL |  | register #33 |
| M5 pseudonym pool gas | ≈ 1.44 M gas per epoch ± 10 % | 1,113,456 first epoch, then 1,096,368 (0.76×) | FAIL |  | register #38 |
| M5 pseudonym pool linkability | fully linkable from chain data (yes/no, query shown) | one eth_getLogs on DIDDelegateChanged returns 60/60 | PASS (fully linkable) |  | register #38 |
| Z-E3 on-chain Groth16 verification | exact gasUsed < 350,000 | ZkVinGate.admit 301,660 gas (run 2026-11-30) | PASS |  | register #58 |
| Z-E5 undefended narrowing attack | model year recovered exactly within ⌈log2 32⌉ = 5 queries on every seed | exact on 30 of 30 seeds within 5 queries | PASS | A1 fixed the parameters before the first run | register #60 |
| Z-E6 Steward: leakage ≤ 3.0 bits and honest service ≥ 90 %, every seed, both variants | both conditions on all 30 seeds | leakage ≤ 3.0 bits on all 60 runs (and 30 post-hoc insider runs); service < 90 % on 25 of 60 (min 70.0 %) | FAIL | A2 insider variant is post hoc and reported separately | register #61 |
| Z-E7 unsalted VIN hash reversed | < 1 hour on this host | 3.58 s (10⁶ candidates, one core) | PASS |  | register #62 |

## F.1 Infrastructure messaging I1–I5

Source `docs/design/INFRASTRUCTURE_PREREG.md`, 133 lines, SHA-256 `0e25d47e3f791efdf93f14c39e74d4879694e0cbeba234cbb32e73c3f5ffe475`.

### Pre-registration — Infrastructure Messaging Experiments I1–I5

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Locked:** 2026-10-09, in the commit that adds this file, **before the first run**. Any later change
is appended as a dated amendment below; the original text is never edited.
**Design:** `docs/design/INFRASTRUCTURE_MESSAGING.md` (approved by the author 2026-10-09 with defaults
I-a…I-d: back-haul included and reported only; RSU layer in the visualisation; chapter-5 section if run).
**Crux:** C3 (`docs/thesis/CRUX_REGISTER.md`).

#### 1. Common conditions
| Item | Value |
|---|---|
| Harness | `cv2x-testbed/sumo/sumo_identity_integration.py --simulate --rsu` (mock mobility; SUMO not installed, decision S-b) |
| Statistics driver | `cv2x-testbed/sumo/run_infra_stats.py`, same method as `run_v2v_stats.py`: independent subprocesses, seeds 1…30 |
| Duration / vehicles | 20 s simulated per run, 50 vehicles, 10 Hz BSM (unchanged V2V population: 70 % SSI, 30 % PKI) |
| Infrastructure | 4 RSUs along the 5 km highway at x = 625, 1875, 3125, 4375 m, each with its signal controller; 1 traffic-management centre (TMC) |
| Identities | road authority = issuer DID (trusted anchor); RSU, controller and TMC each a `did:ethr` with a credential from the authority listing permitted message types |
| V2I | each RSU signs a SPaT at 10 Hz (EIP-191 over canonical JSON with a signed timestamp); delivered to the ≤ 8 nearest vehicles within 300 m (the BSM radio model) |
| I2I | each controller signs a signal-state update every 1 s → its RSU verifies; the TMC signs a timing plan every 5 s → each controller verifies |
| Verification | freshness window (T-9 policy); signature recovery; cold path = credential verification (trusted issuer, validity, revocation, subject binding) + permitted-type check; warm path = cached signer address + permitted type |
| Condition tags | latency M0 (in-process, no radio); gas M1 (Hardhat local) |

#### 2. Hypotheses, measures and verdict rules
| ID | Question | Measure | PASS if | FAIL (falsified) if | Otherwise |
|---|---|---|---|---|---|
| **I1** | Does SPaT verification fit the same budget as BSM? | per run: median warm SPaT verify ÷ median warm SSI BSM verify (same run); across 30 runs: median ratio with 95 % bootstrap CI | median ratio in [0.80, 1.20] | median ratio > 2.0 | "outside band, not falsified" |
| **I2** | Are forged or out-of-scope infrastructure messages rejected? | injected per run: (a) unsigned SPaT; (b) SPaT signed with a key that is not the claimed RSU's; (c) SPaT from an RSU whose credential permits MAP only; (d) SPaT from a vehicle (its credential permits BSM/DENM); (e) SPaT from an RSU credentialed by an untrusted authority; (f) stale SPaT (5 s old); (g) forged I2I controller update | every attack rejected in every run | any attack accepted in any run | — |
| **I3** | How long do vehicles keep trusting a revoked RSU? | the authority revokes RSU 1's credential at t = 10 s; verifiers re-check revocation every k-th message from a cached signer, k ∈ {1, 5, 25, ∞}; count SPaT accepted per (vehicle, RSU 1) after revocation | for every finite k, max accepted after revocation ≤ k − 1 | any finite k exceeds k − 1 | k = ∞ is reported (expected: never stops) |
| **I4** | What does an RSU identity cost on chain? | gas: anchor the RSU's verification key as an ERC-1056 attribute; change of controller; revocation of the RSU identity — on `EthereumDIDRegistry` | reported (no verdict) | — | — |
| **I5** | What does the I2I back-haul add? | per run: median (controller sign + RSU verify + RSU SPaT sign + vehicle warm SPaT verify), and the TMC → controller hop | reported (no verdict) | — | — |

#### 3. What will be reported regardless of outcome
All five rows enter the claim register (#44–#48) with their verdicts as they fall; a FAIL is reported
as a FAIL. The `--rsu` flag is off by default, so the V2V results of record (#27) are unaffected;
a run without `--rsu` must reproduce the same message, verification and attack counts.

#### 4. Amendments

##### Amendments A1–A3 — 2026-10-09, **post hoc** (recorded after the first runs at `1e690c3`)
Raised by the adversarial review of after-action report 11 (finding A-F2): three departures had been
recorded only in after-action report 10 and the register. They are recorded here, marked post hoc.
- **A1 (I1).** I1 runs with k = ∞ (no revocation re-check on the warm SPaT path), because the warm
  BSM path it is compared with has none (decision F-A). I1 therefore compares warm paths without
  revocation checking; the cost of a re-check is **not** measured by I3 either (I3 counts messages).
  In this harness the re-check is an in-process lookup; a chain read costs milliseconds (#37, #40).
- **A2 (I4).** ERC-1056 has no identity-level revocation. The nearest operation, revocation of the
  RSU's key attribute (`revokeAttribute`), is measured; message-level RSU revocation is the
  credential registry (I3).
- **A3 (I5).** The measure as specified (median of the per-message sum along controller → RSU →
  vehicle) is not computable: in the harness the RSU's SPaT does not consume the controller's update,
  so there is no per-message chain. What is computed is the median across runs of the **sum of four
  per-run median operation costs**. It is a cost of the cryptographic operations on that path, not a
  path latency (no update period, queuing, network or tail).

##### Amendment A4 — 2026-10-09, **before any code change or run of pass 11**
The adversarial review (after-action report 11, findings B-F1…B-F5) showed that the verifier did not
bind message fields to the credential (a valid RSU could sign SPaT for another intersection), did not
reject replays inside the freshness window (the design promised a replay check), did not re-check
credential expiry on the warm path, and reported every timestamp failure as "stale"; and that I2
recorded only whether an attack was rejected, not why, and only against first-contact receivers.
The verifier is hardened (field binding to `intersectionId` and `stationId`; a per-receiver replay
cache inside the window; warm-path expiry; reasons stale, future, replay, binding kept distinct),
and the experiments are re-run at the new commit as the runs of record. The first runs (#44–#48 at
`1e690c3`) stay in the register as history.
- **I2 (extended).** Thirteen checks per run, each with an expected rejection reason. Against a
  receiver with no cached state: (a) unsigned → `unsigned`; (b) wrong key → `wrong_key`; (c) MAP-only
  RSU signs SPaT → `not_permitted`; (d) vehicle credential (issuer outside the infrastructure trust
  list) → `credential_invalid`; (e) untrusted authority → `credential_invalid`; (f) stale (5 s) →
  `stale`; (g) forged controller update → `wrong_key`; **(h)** a valid RSU signs SPaT naming another
  RSU's intersection → `binding`; **(i)** a captured legitimate SPaT replayed to the same receiver
  inside the window → `replay`; **(j)** SPaT timestamped 0.5 s in the future → `future`. Against a
  receiver that has already cached the signer (warm): **(b-w)** → `wrong_key`; **(c-w)** → `not_permitted`;
  **(f-w)** → `stale`. **PASS** iff all 13 are rejected with their expected reason in every run;
  **FAIL** if any is accepted, or rejected for a different reason, in any run.
- **I1** rule unchanged (A1 applies). The hardened SPaT warm path does work the BSM warm path does not
  (binding compare, replay lookup; the BSM replay cache is off in the harness), so any bias is against
  SPaT. I1 is run with no other job on the host.
- **I3** rule unchanged.
- **I4** is run twice; the two gas tables are expected to be byte-identical (reported).
- **I5** is reported under the A3 definition.
- **Bootstrap.** Each reported quantity gets its own `random.Random(20260719)` (finding A-F9), so a
  quantity's CI no longer depends on how many quantities were computed before it. The I1 ratio CI was
  the first computed and is unaffected by this change.


##### Amendment A5 — 2026-10-10, **post hoc** (recorded at the close of WM-1, from the milestone audit)
- **(d) changed meaning in A4 without saying so** (audit finding A-9). As registered on 2026-10-09, (d) was
  "SPaT from a vehicle (its credential permits BSM/DENM)", a test of the permitted-type check. In A4 and
  in the harness, (d) signs with a vehicle credential from the V2V issuer, which the infrastructure
  verifier does not trust, so it is rejected as `credential_invalid` — the same branch as (e). The
  permitted-type check for a credential from the trusted authority is exercised by (c) and (c-w). I2's
  13 checks are therefore **10 distinct attacks plus 3 warm variants**, and they exercise 9 distinct
  rejection branches; A4 added 6 checks to the original 7, not 12 (the design's §7 said 12).
- **A4's heading said "before any code change or run of pass 11"** (audit finding P-9). Commit
  `b1d3f72` changed the harness header two minutes before A4 (`98e64e4`); it touched only the run-identity
  metadata (`PRODUCING_PATHSPECS`, `code_clean`), no measured path. Read A4's heading as "before any
  change to the verifier and before any registered re-run".
- **Latency reporting** (audit finding A-5). The register's latency rule asks for median and p95 after
  three discarded warm-ups; the I1 and I5 driver discards no warm-up and reports no p95. The p95 of the
  run medians is computed from the committed per-run data and stated in rows #44 and #48 with this deviation.

##### Amendment A6 — 2026-10-14, **before any change to the verifier for WM-2 C0 and before any registered re-run**
The WM-1 audit found six robustness faults in the verifier (`docs/DEFECT_LOG.md` D37–D42). WM-2 step C0
fixes them in a **verifier v3**, and I1, I2, I3 and I5 are re-run at the new commit as the runs of record;
the runs at `f1f9e37` stay in the register as history. I4 (gas) is not re-run: no contract changes.
- **D37, size and depth.** Before canonicalisation, the message and the credential are walked without
  recursion. A message deeper than 32 levels, or with more than 5,000 values, is rejected as `malformed`.
- **D38, field binding no longer fails open.** For `rsu` and `controller` credentials, `stationId` and
  `intersectionId` are mandatory. A SPaT or MAP must carry `rsu` and `intersection`; a SignalStateUpdate
  must carry `intersection`. A missing claim or field is rejected as `binding`. The check runs at the same
  point as the existing binding check, after the permitted-type check, so the expected reasons of the 13
  registered checks are unchanged.
- **D39, `refresh_every`.** It must be an integer of at least 1, or None (infinity). Booleans, floats, NaN
  and infinity raise an error. The harness's `--refresh-k` takes a positive integer or `inf`; anything else
  is a parser error, not a crash.
- **D40, credential validity clock.** No change to behaviour. A credential's validity window is calendar
  time, while the harness's injected clock is simulation seconds, so the two cannot be compared. Both
  paths check credential validity against the wall clock (the canonical VC verifier on the cold path,
  `time.time()` on the warm path). This is now documented in the verifier.
- **D41, DID method and network.** On the cold path the sender DID must be `did:ethr:<network>:<address>`,
  with the authority's network and the recovered address. Otherwise it is rejected as `wrong_key`.
- **D42, the I2 gate.** The three warm variants must have been verified warm (`cold` false). A warm
  variant that ran cold fails I2.
- **I2 (extended), 15 checks.** Two checks join the 13 of A4:
  - **(k)** a valid RSU signs a SPaT without its `rsu` field, expected `binding`. On verifier v2 this was
    accepted (D38).
  - **(l)** a valid RSU signs a SPaT whose payload is nested 200 levels deep, expected `malformed`. On
    verifier v2 this was accepted (D37).

  **PASS** iff all 15 are rejected with their expected reason in every run and the three warm variants
  ran warm. **FAIL** otherwise.
- **I1, I3, I5.** Rules unchanged. The warm SPaT path gains the walk of D37 and the mandatory-field
  checks of D38. Any bias this adds is against SPaT. I1 is run with no other job on the host.

## F.2 MOBI VID and SUMO plan (pre-registration of M4 and M5 in §A.2)

Source `docs/PLAN_MOBI_SUMO.md`, 110 lines, SHA-256 `6ee077e8c6d6782de553908d11f7bbcb3f63163e394145678c37f24273f50019`.

### Plan — MOBI VID Work and SUMO Work

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Date:** 2026-09-25
**Inputs:** `docs/REVIEW_CV2X_TESTBED_LINEAGE.md` (what exists and what drifted),
`docs/LATENCY_BUDGET.md` (the budget the SUMO experiments must answer to),
`docs/MEASUREMENT_CONDITIONS.md` (how results are reported).

Every experiment below is **pre-registered** here: hypothesis, metric, N, environment
header, stopping rule. Results go to the claim register with status V only if the
script on the trunk produced them.

---

#### Part A — MOBI VID

##### A.0 Where it stands
Contracts: `MOBIVIDRegistry.sol` (VID I), `MOBIVIDRegistryV2.sol` (VID II: 11 event
types, 9 issuer roles, attestations), both under `1_blockchain-identity/contracts/MOBI/`
and mirrored in `cv2x-testbed/contracts/`. Python: `2_w3c-ssi-layer/mobi-vid/`
(birth certificate, lifecycle events, registry client; 32 tests). Results:
five-backend realisation sweep (`4_comparison-framework/results/mobi_vid_backends.*`)
with gas and a fidelity grade per backend; the attestEvent found-and-fixed gas change
(121,110 → 192,718). Open: no clause-by-clause reconciliation with the standard text;
the ZK VIN tier from the VID I spec is unbuilt; the centralized lifecycle-parity
comparison is unrun.

##### A.1 Steps

| # | Step | Method | Output | Effort |
|---|---|---|---|---|
| M1 ◐ 2026-10-03 | **Clause-level reconciliation with the MOBI text** — done to the public preview; body is member-only (SC-14) | Fetch the VID I preview PDF (linked in `MOBI_VID_RESEARCH.md`) and any public VID II material; build a checklist table: clause → contract/Python element → test → status | `docs/MOBI_VID_CHECKLIST.md` (to be created by this step; does not exist yet); SC entry if any clause is out of scope | 1 day |
| M2 | **Fidelity gradient into chapter 5** | Turn `mobi_vid_backends.csv` into the chapter table and one figure (gas vs fidelity, five backends); state the "native=no" approximations per cell | figure + table; register row | ½ day |
| M3 | **Regression test for the attestEvent fix** | A Hardhat test that asserts the vulnerable path is closed and pins the gas of the fixed path (192,718 ± 0) | test file; CI covers it | ½ day |
| M4 ✅ 2026-10-03 | **Lifecycle-parity comparison (review §3.3)** — done, register #30 | Extend `experiment_pki_vs_erc1056.py` with a `centralized_registry` backend for birth / lifecycle-event / ownership-transfer / history-query; n=50; same reporting | `cv2x-testbed/results/lifecycle_parity.*`; register row; SC-13 closed | 1 day |
| M5 | **Pseudonym pool on ERC-1056 (review §5.4)** | 20 `addDelegate` with `validTo`, rotation every 5 min of simulated time; measure gas per rotation and linkability (can an observer link two pseudonyms of one vehicle from chain data alone?); compare with SCMS's design | results + a bounded privacy section (SC-02 partially closed) | 1–2 days |
| M6 | **VIN privacy: record the ZK tier as future work** | SC-12 entry; one paragraph in chapter 7 | scope log | ½ hour |
| M7 | **MOBI on Sepolia (M2 condition)** | When RPC + funded key exist as environment secrets: deploy VID I/II, run birth + one event + one attestation, confirm gas equals Hardhat to the unit, record block-inclusion latency | register rows with tag M2; `v0.9.0` cut | ½ day once credentials exist |

##### A.2 Pre-registration for M4 and M5
- **M4 hypothesis:** the centralized registry is ≥10× faster than MOBI-VID-V2 for
  birth and lifecycle writes (local), equal for history queries once the chain
  history is cached; **metric:** median/p95 ms, n=50, plus gas for chain writes;
  **stopping rule:** none — a single full run; **threat:** the centralized registry is
  in-process (no network), so its figures are a lower bound, stated.
- **M5 hypothesis:** a 20-delegate pseudonym pool costs ≈20 × addDelegate (≈1.44 M gas)
  per rotation epoch and is fully linkable from chain data (all delegates hang off one
  identity) — i.e. ERC-1056 delegates give *key* rotation, not *identity* unlinkability,
  unlike SCMS pseudonyms; **metric:** gas; linkability as a yes/no with the linking
  query shown; **consequence:** the privacy section states that SSI-on-Ethereum needs
  per-pseudonym identities (cheap, since creation is implicit) rather than delegates
  to match SCMS.

---

#### Part B — SUMO

##### B.0 Where it stands
`cv2x-testbed/sumo/`: highway-intersection network, routes, `simulation.sumocfg`,
`sumo_identity_integration.py` (TraCI mode and `--simulate` mock-mobility mode; PKI
and SSI identity layers; `run_attack_tests`), `run_verify_scaling.py`,
`run_v2v_stats.py`. Results exist for `--simulate` only: 50 vehicles (35 SSI, 15 PKI),
10 Hz, 300 m radius, 30 seeds, sign/verify cold and warm. No SUMO binary has been
available in any session; `pip index versions eclipse-sumo` is checked in the
after-action report §3 (S7).

##### B.1 Prerequisite
**S0 — install SUMO.** `pip install eclipse-sumo` (provides `sumo`, `sumo-gui`,
`netconvert` and the `traci`/`sumolib` Python packages) or the OS package. Needs
the author's go-ahead for the session (it is a ~100 MB install) or a local run on
the author's machine. Verify with `sumo --version` and a 10 s headless run of the
existing `simulation.sumocfg`.

##### B.2 Experiments (in order; each is one script invocation plus the report step)

| # | Experiment | Hypothesis | Metric | Design | Output |
|---|---|---|---|---|---|
| S1 | **TraCI mode vs mock mobility** | The identity-layer latencies do not depend on the mobility model (mock ≈ TraCI within p95 overlap); neighbour counts do | sign/verify median/p95; neighbours per vehicle per step | same network, 50 vehicles, 30 seeds, both modes | validates the existing `--simulate` results or replaces them |
| S2 | **Full pipeline timing** | receive → resolve → verify → trust decision fits the J2945/1 identity budget for the off-chain design and not for the per-message chain read | per-message pipeline ms, median/p95, N ≥ 30 seeds; P*(0.5) empirical | instrument the harness at the four stage boundaries; run SSI with k = ∞ (cached) and k = 1 (chain per message) | `LATENCY_BUDGET.md` §3 rows move from E to V |
| S3 | **Freshness sweep** | P*(0.5) vs k follows t_eff = 0.4 + 2.5/k ms; the knee is at k ≈ 25 | P* per k | k ∈ {1, 5, 25, 100, ∞} | the design-frontier figure for chapter 6 |
| S4 | **Density scaling** | Verify cost is linear in neighbours; saturation P* matches the analytic figure within 10 % | messages verified per 100 ms vs vehicles in range | 50 → 100 → 200 vehicles on the existing network (extend routes), 30 seeds each | replaces bundle-lineage #26/#27 with trunk-verified rows |
| S5 | **Mixed fleet trust** | SSI and PKI vehicles interoperate with no added latency beyond the verify cost difference | cross-type verify latency; failed verifications = 0 | 50 % / 50 % fleet | answers roadmap Test 3 |
| S6 | **VeReMi replay (review §5.2)** | Identity catches 100 % of forged *senders* and 0 % of forged *payloads* | detection rate by attack class | replay VeReMi attack traces through `SSIIdentityLayer.verify` | SC-01 revived in bounded form; a chapter-6 division-of-labour argument |
| S7 | **Attack tests under mobility** | Sybil and replay are rejected at the identity layer in motion as they are in the contract harness | rejection rate, added latency | `run_attack_tests` in TraCI mode | roadmap Phase 7 at the SUMO level |
| S8 | **MOSAIC coupling (stretch)** | A channel model changes delivered-message counts, not identity cost per message | delivered messages, verify cost | Eclipse MOSAIC + SNS; port the identity step as a MOSAIC app | future work unless time permits |

##### B.3 Reporting rules for every SUMO result
Environment header (SUMO version, network file hash, step length, BSM rate, radius,
receiver cap, seeds, CPU, commit); mobility mode stated in the first sentence; N and
median/p95 for latency; condition tag M0 for the identity path (no chain) and M1 where
the chain is read; results files under `cv2x-testbed/sumo/results/` with the run tag
in the filename; register rows added before chapter text cites them.

##### B.4 Risks
- SUMO install blocked in the session → run locally and commit the results files with
  the header; the analysis scripts are deterministic on the JSON.
- The existing network is small (one intersection); density scaling to 200 vehicles
  may need a longer highway segment — `netconvert` from an OSM extract is the standard
  route.
- VeReMi traces are Veins-formatted; a 50-line adapter to the harness's BSM structure
  is needed.

---

#### Part C — Order of execution and what needs the author

1. S0 needs a **go-ahead** (install in session) or a **local run**.
2. M7 needs **Sepolia RPC + key** as environment secrets.
3. Everything else is executable now: M1–M6, S1–S7 in the order listed; S1–S3 first
   because they convert the largest number of estimate rows to verified rows.

## F.3 Zero-knowledge proofs and the agent wrapper (expectations Z-E1–Z-E7)

Source `docs/zkp/PLAN_1_ZKP_AND_AGENT_IDENTITY.md`, 205 lines, SHA-256 `712e7db8ed4a20848b24e1051b098a3b582ae17840fd8527b38b65468b6d2c83`.

### Plan 1 — Zero-Knowledge Proofs, Identity, and the Agent Wrapper: Integration, Build, Proof

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Written:** 2026-10-15, before execution (style guide rule 1.3.5: a plan the author asked for is delivered before
execution starts). Executed in the same session; the execution record is `docs/AFTER_ACTION_REPORT_28.md`.
**Branch:** continues `claude/cv2x-testbed-setup-011CUz5ay5VfEAsZzv5cexDy` at `b7997f8` (fast-forwarded; no merge).
**Supersedes:** nothing. **Extends:** idea I-09 (zero-knowledge VIN tier), idea I-10 (selective disclosure), scope
change SC-12 (ZK tier deferred), focus F1's open gap AR-5 ("a knowledge-of-opening dependency would disclose the
opening or need a proof"), focus F3 (modes of chain interaction, the mediated mode).
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`, `docs/MEASUREMENT_CONDITIONS.md`.
**Companion:** `PLAN_1_PHASED_PROMPTS.md` (the same plan cut into phases with self-contained prompts),
`PLAN_2_FULL_CIRCLE_WRITING.md` and `PLAN_2_PHASED_PROMPTS.md` (the writing series, run in another chat).

---

#### 0. The answer first

The author's brief has two halves. The first half asks for zero-knowledge proofs (ZKP) to enter the project
properly: primitives, a worked identity example, tests, measured and qualitative properties, a standalone
paper with a literature review, an algorithm breakdown with flowcharts, and a report of what was built. The
second half makes a claim and asks for it to be proved: **zero-knowledge identity is not something a person can
operate by hand, so it needs a permanent software custodian; the custodian it needs has exactly the shape of an
AI agent wrapping an identity; and that agent in turn needs the identity system this thesis built.** The loop
closes: identity for machines (vehicles, the Internet of Vehicles, agents), and machines for identity.

This plan turns the claim into six propositions, each with a demonstration that could fail, and builds the code,
measurements, figures and documents that test them. The writing series that celebrates and narrates the
result is Plan 2 and is not executed here.

#### 1. The claim as falsifiable propositions

| # | Proposition | Demonstration (built in this plan) | It fails if |
|---|---|---|---|
| **P1** | ZKPs close gaps the project left open: the ZK VIN tier (SC-12, I-09), the knowledge-of-opening dependency (AR-5), predicate disclosure beyond salted-digest selective disclosure (I-10) | ZK-VIN: a Groth16 circuit proving VIN-bound facts (authorised manufacturer, model year at or above a threshold, registration region) against the on-chain commitment, without revealing the VIN; verified off chain and in a contract that gates an identity-dependent transaction | the circuit cannot bind to the anchored commitment, or a valid proof can be produced without the opening |
| **P2** | Operating these primitives by hand is not merely tedious but unsafe and, for a proof system, infeasible | a measured inventory of one ZK-VIN presentation (hex characters handled, field operations, constraint count) priced at published hand-computation rates and human transcription error rates | a person could plausibly complete and check one presentation by hand in a working day |
| **P3** | The custodian the primitives need has a definite requirements profile (always available, holds keys, translates intent to policy, computes proofs, keeps state across interactions, adapts) and that profile matches an agent wrapper | a working identity agent ("the Steward") that does each of these, end to end, against the project's own stack | a fixed library without state, language understanding or adaptation meets the same requirements equally well (tested by ablation in P5) |
| **P4** | An agent wrapper is safe only if it is bounded: the language model proposes, a deterministic kernel disposes | prompt-injection and malicious-model tests: a model told to leak the VIN cannot cause a disclosure outside the owner's signed policy | any injected instruction changes what is disclosed |
| **P5** | Zero knowledge per proof is not privacy over a session: a verifier that asks many individually zero-knowledge predicates can reconstruct the secret (a new attack vector for predicate credentials), and an adaptive custodian stops it where a static rule does not | the **predicate-narrowing ("twenty questions") attack** and its **Sybil-split** variant, run against no defence, a static per-verifier cap, and the Steward's leakage-budget kernel with a reinforcement-learned responder | the static rule stops both variants as well as the adaptive one, or the agent stops the attack only by refusing honest verifiers |
| **P6** | Agents need identity too, and the project's DID/VC stack gives it to them | the Steward holds its own DID and a delegation credential signed by the vehicle owner (scope, expiry, revocable); verifiers check the chain owner → agent → proof | a verifier cannot tell an authorised agent from an unauthorised one |

Kill criteria are in the last column. A proposition that fails is reported as failed (rule 1.2.1).

##### 1.1 Pre-registered expectations (written before any measurement; rule 1.2.7)

These are expectations, not hypotheses of the thesis. They are recorded so that the report cannot tune to them.

| Id | Expectation | Condition | Verdict rule |
|---|---|---|---|
| Z-E1 | ZK-VIN Groth16 verification off chain (snarkjs, warm) takes under 100 ms, inside the V2V budget used for H3 | M0, this host | PASS iff median of N=30 < 100 ms |
| Z-E2 | ZK-VIN proving takes under 10 s on this host, so it belongs at registration or session start, not per message | M0 | PASS iff median of N=10 < 10 s; reported either way |
| Z-E3 | On-chain verification in the gate contract costs under 350,000 gas | M1 | PASS iff exact gasUsed < 350,000 |
| Z-E4 | A Groth16 proof is under 1 KiB as calldata (8 field elements) | by construction | PASS iff ABI-encoded proof < 1,024 bytes |
| Z-E5 | The undefended narrowing attack recovers model year exactly in at most ⌈log2(range)⌉ queries | simulation, seeded | PASS iff recovered on every seed |
| Z-E6 | The Steward holds adversary leakage under its budget on every seed of both attack variants, while serving at least 90 % of honest requests | simulation, seeded, 30 seeds | PASS iff both hold on all 30 seeds |
| Z-E7 | An unsalted SHA-256 of a VIN restricted to one manufacturer and model year is reversed by brute force on this host in under one hour | M0 | PASS iff measured rate × space < 3,600 s |

#### 2. Scope

**In.** Hash functions, commitments, Merkle trees, sigma protocols (Schnorr, Chaum–Pedersen, Cramer–Damgård–
Schoenmakers OR proofs, bit-decomposition range proofs), Fiat–Shamir, nullifiers, one SNARK (Groth16 via circom
and snarkjs) with an on-chain verifier; the ZK-VIN example; the Steward agent; the attack and defence; the
manual-burden inventory; three reports; figures; tests; CI; thesis integration map.

**Out (to-dos, §8).** STARKs, Bulletproofs and BBS+ implementations (surveyed, not built); a multi-party trusted
setup ceremony; recursive proofs; on-vehicle hardware timing; a live language model in CI.

**Placement.** Code in a new top-level layer `5_zkp-agent-identity/` (numbered after the four existing layers,
because it sits on top of all of them). Documents in `docs/zkp/`. Hardhat configuration beside the Phase 2 one,
`1_blockchain-identity/hardhat.zkp.config.js`, so Phase 1 sources, scopes and results of record are untouched.

#### 3. Work packages

| WP | Work | Output | Gate |
|---|---|---|---|
| WP0 | Plans and after-action report 28 opened | this file, `PLAN_1_PHASED_PROMPTS.md`, `PLAN_2_*.md`, `AFTER_ACTION_REPORT_28.md` | committed and pushed before WP1 |
| WP1 | Sources: a verified bibliography for ZKP history, identity, privacy, SSI, data economy, agent identity, hand-computation and error rates | `docs/zkp/SOURCES_ZKP.md` | every cited item has a reachable URL or DOI and a one-line note of what it supports |
| WP2 | **Primitives library `zkid`** (pure Python, readable, secp256k1): transcript and Fiat–Shamir, SHA-256/Keccak commitments, Pedersen commitments with a nothing-up-my-sleeve generator, Schnorr proof of knowledge, Chaum–Pedersen equality, CDS OR proofs, bit and range proofs, threshold proofs, Merkle trees, scoped nullifiers | `5_zkp-agent-identity/zkid/` | pytest: completeness, soundness (tampered and replayed proofs rejected), **special soundness by extraction** (two accepting transcripts with one commitment yield the witness) and **honest-verifier zero knowledge by simulation** (simulated transcripts accepted without the witness, distribution checks) |
| WP3 | **ZK-VIN circuit** (circom 2, circomlib Poseidon, comparators, Merkle inclusion), local Groth16 setup, proving and verification | `5_zkp-agent-identity/circuits/`, build script, committed artefacts with SHA-256 manifest | a valid witness proves and verifies; each false statement (wrong manufacturer, low model year, wrong region, wrong salt) fails witness generation |
| WP4 | **On-chain verifier and gate**: generated Groth16 verifier plus `ZkVinGate`, an identity-dependent transaction whose dependency is knowledge of the opening of the anchored commitment (closes AR-5), with scoped nullifiers against replay | `5_zkp-agent-identity/contracts/`, Hardhat tests | valid proof accepted; tampered proof, wrong commitment, replayed nullifier, wrong scope rejected; gas recorded |
| WP5 | **The Steward** (agent wrapper): vault, policy kernel, plain-English policy compiler (offline grammar, plus an optional language-model backend behind a strict schema), proof engine, leakage monitor, adaptive responder, hash-chained audit log, delegation credential and agent DID | `5_zkp-agent-identity/steward/` | pytest: policy compiled from English matches the expected structure; kernel refuses everything outside policy; delegation verified; audit chain tamper-evident |
| WP6 | **Attack and defence**: narrowing attack, Sybil-split variant, prompt injection, proof replay, linkage across verifiers; defences none / static / Steward | `5_zkp-agent-identity/attacks/` | Z-E5, Z-E6 evaluated over 30 seeds; injection and replay tests pass |
| WP7 | **Measurements**: sigma-protocol and Groth16 timings and sizes (M0), gate gas (M1), VIN brute force (M0), manual-burden inventory (E, from cited rates) | `5_zkp-agent-identity/results/*.json` with host, versions, commit, `code_clean` | every number produced by a committed script; proposed register rows written, not added as V without the author |
| WP8 | **Figures** (generated from committed data by a committed script): ZK pipeline flowchart, sigma protocol, ZK-VIN circuit, disclosure spectrum, agent architecture, hex wall, manual-versus-agent, attack leakage, learning curve, benchmarks, SSI spectrum tables | `5_zkp-agent-identity/figures/*.png`, `make_figures.py --check` | the check fails on stale data (shown to fire) |
| WP9 | **Three reports** (below) and the README gallery | `docs/zkp/*.md`, README section | each report states author, date, what binds it; every number names its source file |
| WP10 | CI, grand-run hook, after-action report closed, handback addendum | workflow steps; AAR 19 | CI green on the closing commit, or the failure reported |

#### 4. The worked example: ZK-VIN

A vehicle's MOBI VID birth record anchors a commitment to its VIN on chain (Phase 1 built salted-hash anchoring
and AES-GCM VIN encryption; SC-12 left the third tier). ZK-VIN supplies it.

**Statement.** "I know a VIN, a model year, a region code and a salt such that the Poseidon commitment of them
equals the commitment anchored for my identity; the VIN's world manufacturer identifier (its first three
characters) is in the set of authorised manufacturers whose Merkle root is published; the model year is at least
the verifier's threshold; the region equals the verifier's region; and here is a nullifier for this verifier's
scope, bound to this verifier's challenge."

**Public inputs.** commitment, manufacturer root, minimum model year, region, scope, challenge. **Public output.**
nullifier = Poseidon(salt, scope). **Private inputs.** the 17 VIN characters, model year, salt, Merkle path.

**Why it matters here.** A salted digest proves equality only (AR-5). Plain selective disclosure (Phase 1's
SD-JWT-style digests) reveals the attribute it discloses. ZK-VIN reveals one bit per predicate and nothing that
links two verifiers (scoped nullifiers), and a contract can depend on it.

#### 5. The Steward: the agent wrapper

```
 owner (plain English)            verifier / RSU / dApp / other agent
        │                                     │
        ▼                                     ▼
 ┌──────────────────────── Steward (agent DID + delegation VC) ─────────────────────┐
 │ Interpreter (language model or grammar) ──proposes──▶ Policy kernel (deterministic)│
 │                                                      │  budgets, scopes, consent   │
 │ Leakage monitor ◀──────── every disclosure ──────────┤  allow / coarsen / refuse   │
 │ Adaptive responder (Q-learning over request features)┘                            │
 │ Proof engine (zkid sigma proofs, Groth16 via snarkjs)   Vault (keys, salts, never  │
 │ Audit log (hash chain, Merkle root anchorable)          leave; agent signs, model  │
 │                                                          never sees them)          │
 └──────────────────────────────────────────────────────────────────────────────────┘
        │                                     │
        ▼                                     ▼
  ERC-1056 / MOBI VID / ZkVinGate        W3C VC verifier (Phase 1 layer)
```

The model never holds a key and never decides a disclosure. That separation is P4.

#### 6. The attack vector (P5)

**Predicate narrowing.** Every ZK-VIN proof reveals one bit ("model year ≥ t"). A verifier that chooses t
adaptively runs a binary search and learns the exact model year in about log2(range) proofs, each of them
zero-knowledge. The same works on any ordered attribute (birth date, odometer, mileage band). Each proof is
correct; the leak is in the protocol of asking. **Sybil split.** The verifier spreads its queries over many
verifier identities so that a per-verifier cap never trips. **Defences compared.** (a) none; (b) a static cap of
k proofs per verifier; (c) the Steward: a global leakage budget per attribute (bits of entropy removed from the
candidate set, across all verifiers), coarsening (answer a weaker predicate on a public bucket boundary) before
refusing, and a responder that learns from reward (honest service minus leaked bits) which response to give to
which request pattern. The demonstration shows (b) beating the single-verifier attack and losing to the Sybil
split, and (c) adapting to both. That is the "new attack vector, and the system adapts" the author asked for.

#### 7. The documents

| Document | Purpose | Notes |
|---|---|---|
| `docs/zkp/REPORT_A_ZKP_INTEGRATION.md` | What was built, tested and measured; primitives; the example; quantitative and qualitative properties; integration with each project layer; thesis map | build report, technical |
| `docs/zkp/REPORT_B_ZKP_AND_IDENTITY.md` | The standalone paper: introduction, history, cryptographic foundations (hashing, commitments, asymmetric cryptography, Merkle trees, pairings), ZKP taxonomy, ZKP and blockchains, identity and PII, privacy, data control, SSI, the reality of on-chain and anchored data, a mini literature review, algorithm breakdowns with flowcharts, **one integrated narrative-yet-technical section** and **one verbose technical section**, potential, limits | paper, to be cut down for the thesis |
| `docs/zkp/REPORT_C_AGENT_WRAPPED_IDENTITY.md` | The full-circle argument with evidence: the manual-burden proof, the custodian requirements, the agent wrapper, data hegemony and the user-as-product model, SSI as a spectrum (not a binary), the two tables (baseline identity-management functions; SSI extension) with this build's coverage, partial implementation by constraint, the brutal interface and the mediated one, plain-English rules, the attack and the adaptation, agents needing identity | argument, technical with narrative |
| `docs/zkp/SOURCES_ZKP.md` | the bibliography | verified links |
| `docs/zkp/THESIS_INTEGRATION_MAP.md` | which section goes into which chapter; proposed register rows; proposed RQ5 / H6 for the author's decision | author decisions marked |

#### 8. To-dos and liberties (things to try, to prove a thrust)

Marked **[try]** where this session attempts them, **[later]** where they are written down only.

1. **[try]** Schnorr proof of key knowledge verified on chain through the `ecrecover` trick, to compare a
   sigma-protocol verifier's gas with Groth16's.
2. **[try]** Brute-force reversal of an unsalted VIN hash, as the concrete reason salts and ZK exist (Z-E7).
3. **[try]** Simulator and extractor tests that make "zero knowledge" and "soundness" executable, not asserted.
4. **[try]** Ablation: the Steward with its learner off, with its interpreter off, with its global budget off.
5. **[try]** The Steward as a holder for a non-vehicle principal (an AI agent's own credential), to show the
   stack serves agents as subjects, not only as wrappers.
6. **[later]** BBS+ signatures for multi-message selective disclosure; compare with ZK-VIN.
7. **[later]** A PLONK or Halo2 version with a universal setup, removing the circuit-specific ceremony.
8. **[later]** Recursive aggregation of many vehicles' proofs at an RSU.
9. **[later]** On-vehicle timing on an embedded board (I-23 hardware path).
10. **[later]** A live language-model red team against the kernel in a scheduled job.
11. **[later]** A multi-party trusted setup with recorded transcripts.
12. **[later]** Mapping ZK-VIN onto the EU digital identity wallet's predicate requirements (I-17).

#### 9. Risks

| Risk | Effect | Mitigation |
|---|---|---|
| circom fails to build here | no SNARK | build from source with cargo; fall back to the circom2 WebAssembly package; worst case, the sigma-protocol layer still proves P1–P6 except the on-chain SNARK |
| The single-party setup is insecure | a reader mistakes it for production | stated on every artefact and in every report: the toxic waste is known to this host; a production deployment needs a ceremony (to-do 11) |
| Simulation results read as field results | over-claim | every simulation number is labelled as simulation with its seeds |
| The language-model backend cannot run in CI | untested path | the schema and kernel are tested with a scripted malicious model; the live backend is optional and never decides |
| Manual-burden numbers are estimates | read as measurements | status E; every rate cited; the operation counts themselves are measured |

#### 10. Order of execution

WP0 → WP1 (in the background) → WP2 → WP3 → WP4 → WP5 → WP6 → WP7 → WP8 → WP9 → WP10, with a commit and push at
each package boundary (rule 1.3.2).

#### Amendments

**A1 (2026-10-15, before any run of the attack simulation; not post hoc).** Z-E5 and Z-E6 are evaluated under these
parameters, fixed before the simulator was first executed: attribute model year, uniform prior over 1995–2026 (32
values, 5 bits); 40 honest requests per episode from six accredited insurers plus a 10 % share of first-time
unaccredited honest insurers; honest thresholds on a 5-year bucket boundary with probability 0.7, otherwise uniform
over 1996–2025; one adversary making 12 adaptive bisection queries interleaved at random, from one identity
(variant *single*) or a fresh identity per query (variant *Sybil*); defences: none; static cap of 2 answers per
verifier; global budget only (3.0 bits, no coarsening); Steward with fixed responder (3.0 bits, 5-year coarsening);
Steward with learned responder (the same plus Q-learning trained on seeds 10,000–12,999, disjoint from evaluation
seeds 1–30); Steward learner without budget (ablation). Honest service counts a request as served when the answer
settles the requester's question (an exact answer, or a coarsened proof that holds). Z-E6 is read per seed, as
written: on every one of the 30 seeds, adversary leakage ≤ 3.0 bits in both variants **and** honest service ≥ 90 %.

**A2 (2026-10-15, post hoc: added after the first trial run of the attack simulator, which was a wiring check on a
dirty tree and is not reported as a result).** The trial showed that in A1's threat model the adversary never holds
an accreditation credential, so a learner can separate it from honest verifiers by that feature alone, and the
ablation "learner without budget" looked strongest. That is an artefact of the threat model, not a defence. A third
variant, *insider* (the adversary's single identity holds an accreditation credential, as a malicious but licensed
insurer would), is added and reported separately under `post_hoc_A2_insider`. It does not enter Z-E5 or Z-E6, whose
definitions and verdicts are unchanged. The learner is not retrained on it. No code that produces the pre-registered
variants changed: the new branch is taken only when `variant == "insider"`.

## F.4 The CAV scenario suite H-1–H-10

Source `docs/cav-scenarios/PREREGISTRATION.md`, 191 lines, SHA-256 `6427ad1b9f36f2c81896754d6a29241bc713a2f11c569394df35656862c2ff2f`.

### CAV Scenario Suite — Pre-registration

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written and committed:** 2026-11-30, before any run of record.
**Plan:** `docs/PLAN_CAV_SCENARIOS.md`. **Budgets and their sources:** `docs/cav-scenarios/REQUIREMENTS.md`.
**Rule:** verdicts are reported as observed, pass or fail. An explanation found after the runs is labelled post hoc.

#### 1. What was seen before this was written (disclosure)

The suite was developed against single runs with **seed 1** of each arm, on the host that will make the runs of
record. Those development values are listed in section 6 so that a reader can judge how each threshold relates to
what was already known. Two thresholds below (H-2 and H-1 for platoon control) are ones the development runs suggest
SSI will **not** meet in every scenario. They are kept, because they are the thresholds a designer would ask for.

One property of the PKI baseline was found during development and is therefore not a hypothesis: the baseline changes
pseudonym certificate every 100 messages from a pool of 20, and checks its revocation list only when it meets a
certificate for the first time. A revoked vehicle is refused at its next new certificate, and never again once all
20 certificates have been seen. PKI revocation exposure is reported, with no threshold.

#### 2. Design

| Item | Fixed value |
|---|---|
| Scenarios and arms | The 6 scenarios and 15 arms of `cv2x-testbed/cav/registry.py` at the commit of this file |
| Runs | 30 per arm, seeds 1 to 30 (the SUMO seed and the engine's seed) |
| Simulator | SUMO 1.28.0 through `libsumo`; networks built by `netconvert` from the committed sources |
| Stacks | Every message is signed and verified under both stacks on the same traffic; the order alternates message by message |
| Latency arms | The 10 arms in `LATENCY_ARMS` run one at a time, nothing else running. The other 5 arms report counts and traffic outcomes and may run 3 at a time; their latency figures are not results |
| Warm-up | None discarded. First-contact verifications are part of the workload |
| Exclusions | None. A failed run stops the driver; no run is dropped or repeated selectively |
| Statistic | For each quantity, one value per run; the result is the **median over the 30 runs** with a 95 % bootstrap confidence interval of the median (10,000 resamples, seed 20261130) |
| Paired comparisons | Arms of one scenario are compared run by run (same seed). The statistic is the median of the 30 differences or ratios, with the same interval |
| Code state | Runs of record come from a clean producing-code scope (`code_clean = true` in each result's header) |

**Definitions.**
- *Identity cost of a delivery* = time to sign the message + time to verify it at that receiver.
- *Share* = p99 of the identity cost of a class within one run, divided by the class budget.
- *Headroom H* (`cav/vqueue.py`) = the largest slowdown of every verification time at which the p99 time from arrival
  to verified stays within the budget and the receiver's utilisation stays below 1, with single-server first-in
  first-out verification and the arrival times of the traffic. Signing is not in the queue.
- *High-rate class* = a critical class with at least 1,000 deliveries per stack in the run. *Scenario headroom* = the
  smallest H among the scenario's high-rate classes. Event classes with fewer deliveries (join, warning, signal
  request, merge request) have their H reported, without a threshold, because a per-run p99 of a few dozen samples
  is the worst sample.

#### 3. Hypotheses and thresholds

| Id | Hypothesis | Quantity and threshold | Arms |
|---|---|---|---|
| **H-1** Identity share | Identity uses at most a tenth of each application's latency budget | For every high-rate class and each stack: median share ≤ 0.10 | main arm of C1 to C6 |
| **H-2** Headroom | An on-board unit ten times slower than the test host still meets every budget | For each scenario and each stack: median scenario headroom ≥ 10 | main arm of C1 to C6 |
| **H-3** SSI against PKI | SSI costs less than twice what PKI costs, under load | For each scenario: median of (scenario headroom PKI ÷ scenario headroom SSI) ≤ 2.0 | main arm of C1 to C6 |
| **H-4** Attacks | Every injected forgery or replay is refused | In every run of every arm, rejected = sent for every attack; role-layer attacks carry the reason listed in section 4 | all arms |
| **H-5** Revocation, bounded | With a re-check every k messages, a revoked identity is accepted for fewer than k further messages at any receiver | SSI role layer, maximum over receivers and runs: < 30 (C1, k = 30); < 5 (C4, k = 5); = 0 (C1, k = 1) | C1 refresh_k30, refresh_k1; C4 revocation_k5 |
| **H-6** Revocation, unbounded | With no re-check, a receiver that already trusts a revoked identity never refuses it | SSI role and vehicle layers: in every run, every receiver holding the identity still accepts it at the end of the run | C1 main |
| **H-7** Preemption works | Authenticated preemption shortens the emergency vehicle's trip | Median of (travel time no_preemption − travel time main), paired by seed: > 0, interval excluding 0. A run in which the vehicle does not finish counts its travel time as the time to the end of the run | C4 main, no_preemption |
| **H-8** The check is what stops the intruder | (a) main: 0 grants to the intruder in every run. (b) accept_all: at least 1 grant in every run. (c) Cross-street mean waiting time is higher in accept_all than in main: median paired difference > 0, interval excluding 0 | C4 main, accept_all |
| **H-9** A re-check every second is affordable | Median of (scenario headroom SSI refresh_k10 ÷ main), paired by seed: ≥ 0.80 | C6 main, refresh_k10 |
| **H-10** A replay flood does not starve the verifier | Median of (scenario headroom flood ÷ main), paired by seed: ≥ 0.80, each stack | C6 main, flood |

H-1's tenth and H-2's factor of ten are the thesis's own design thresholds, not taken from a standard. The nearest
published figure is Krishnan and Weimerskirch's 10 to 20 ms of acceptable security delay against a 100 ms message
interval (`REQUIREMENTS.md` section 3).

#### 4. Expected rejection reasons (H-4)

| Scenario | Attack | Layer | Expected reason |
|---|---|---|---|
| C1 | `ghost_member_pcm`, `ghost_join_request` | role | `credential_invalid` |
| C2 | `replay_in_window`, `replay_after_2s`, `tampered_warning` | PKI and SSI vehicle | rejected (these layers give no reason) |
| C3 | `rogue_rsu` / `tampered_spat` / `other_rsu` / `map_only_rsu` | role | `credential_invalid` / `wrong_key` / `binding` / `not_permitted` |
| C4 | `unauthorised_preemption` | role | `credential_invalid` |
| C5 | `tampered_answer`, `replayed_answer` | PKI and SSI vehicle | rejected |
| C6 flood | `replay_flood` | PKI and SSI vehicle | rejected |

#### 5. Reported without a hypothesis

First-contact distance and time to the decision point (M3); neighbours in range and deliveries per second (M4); the
headroom when each first-contact or refresh verification carries an extra 1, 10 or 100 ms (a status check, for
example a chain read); PKI revocation exposure; the merge with and without cooperation (C5); the stopping margins
of the receivers of the hard-braking warning (C2); the cost of a re-check on every message (C1 refresh_k1).

#### 6. Development values seen (seed 1, one run each)

| Quantity | PKI | SSI |
|---|---|---|
| C1 main, PCM headroom | 13.9 | 7.7 |
| C1 main, PCM p99 identity cost (ms; budget 10) | 0.45 | 0.95 |
| C1 main, BSM headroom | 19.5 | 11.0 |
| C3 main, BSM headroom (40 s) | 21.9 | 13.3 |
| C4 main, BSM headroom | 17.5 | 11.6 |
| C5 main, BSM headroom | 31.1 | 18.4 |
| C6 main, BSM headroom | 11.4 | 7.7 |
| C6 refresh_k10, BSM headroom | 10.6 | 6.7 |
| C6 flood, BSM headroom | 10.9 | 7.1 |
| C1 refresh_k30, maximum accepted after revocation (role layer) | | 24 |
| C4 revocation_k5, maximum accepted after revocation (role layer) | | 1 |
| C4 emergency vehicle travel time: main 60.8 s; no_preemption not finished in the run (the departure time was then moved earlier) | | |
| C4 grants to the intruder: main 0; accept_all 55, at 3 signals | | |
| C4 cross-street mean waiting: main 7.0 s; accept_all 9.8 s | | |

#### 7. Stated limits

- The radio is ideal: no loss, no channel access delay. Latencies are the identity cost alone and lower bounds on
  the total.
- H is a ratio against this host and this implementation (Python, `coincurve`, `cryptography`). It does not describe
  a product.
- The PKI baseline has no permission model; for role-class messages its figures are authentication only.
- Message encoding is the testbed's JSON. No on-air sizes are claimed.
- Mobility is SUMO's models. C2 gates no action on the warning; C1, C4 and C5 gate one.
- Budgets are whole end-to-end budgets (`REQUIREMENTS.md` section 1).

#### Amendments

Any change after the first run of record is added here with its date and reason.

**A1 (2026-12-03), written before the runs it concerns.** The runs of record began on 2026-11-30 with the main arms
of C2, C3, C1, C5 and C6. The session then stopped for three days, and the container's kernel build changed in
between, so the later runs may be on a different physical machine of the same CPU model. Hypotheses H-9 and H-10, and
the C1 re-check comparison, divide one arm's headroom by another's, and the latency charter allows such a comparison
only within one host. Therefore the **C1 and C6 main arms are run again, immediately before their comparison arms**,
and the second runs are the results of record for those two arms. The first-session files are kept unchanged in
`cv2x-testbed/cav/results/session1/` and the atlas reports them beside the second runs. No value from the first
session was used to decide this: the decision follows from the break alone. The first-session medians were
SSI 7.25 and PKI 13.53 (C1), SSI 7.46 and PKI 11.90 (C6). The C2, C3 and C5 main arms are not re-run: no hypothesis
divides their headroom by another arm's. C4 had not started.

**A2 (2026-12-03), written after the runs; it changes no verdict.** H-6 is reported **FAIL**: on the SSI role layer,
all receivers of the revoked platoon member still accepted it at the end in 8 of 30 runs (30 of 30 on the vehicle
layer). The test as written counts every receiver that heard the member after the revocation at 45 s. In 22 runs the
joining truck joined after 45 s, met the revoked role credential for the first time, and refused it; that is the
first-contact check working, not a receiver that "already trusts" the identity. The hypothesis text and the test
therefore disagree, and the fault is in the test's design, fixed before the runs. The verdict is not changed and the
arm is not re-run. The atlas reports the breakdown (runs with a refusal, runs with a late join) from the committed
result files and labels it as read after the runs. A per-receiver record of first trust would be needed to test the
hypothesis as worded; the result files do not hold one. One run (seed 8) has no join: the joining truck never came
within the request distance of the platoon's tail.

**A3 (2026-12-03), written before the run it concerns: H-6b, the re-test of H-6 as worded.** The author asked for
H-6 to be tested as its text reads. H-6 keeps its FAIL; H-6b is a new hypothesis with its own run.

- **Disclosure.** This is written after the H-6 data and after a diagnostic look at seeds 1 and 8 (amendment A2). The
  pattern H-6b tests has therefore been seen. H-6b confirms or refutes it with a per-receiver record on all 30 seeds;
  it is not a blind prediction.
- **Run.** C1 main, seeds 1 to 30, the unchanged engine and scenario (`cv2x-testbed/cav/engine.py`, `c1_platoon.py`),
  driven by a new script `cv2x-testbed/cav/h6_retest.py` that reads the engine's delivery trace. Counts only, so the
  runs may be parallel. Result: `cv2x-testbed/cav/results_h6/h6_retest.json`.
- **Definitions.** For the revoked member and each SSI layer (role: platoon-control class; vehicle: BSM class), a
  receiver is **trusting** if it accepted at least one message of that layer from the member before the revocation
  time, and **late** if its first message of that layer from the member arrives at or after the revocation time.
- **H-6b threshold.** In every one of the 30 runs and on both layers: at least one trusting receiver exists; every
  trusting receiver refuses no message from the member after the revocation; and every trusting receiver accepts at
  least one in the last second of the run. Any refusal by a trusting receiver in any run is a FAIL.
- **Reported without a threshold.** The number of late receivers per run and how many of them refuse the member's
  first message.

**A4 (2026-12-11), written before the runs it concerns: the re-check sweep, hypotheses K-1 to K-4.** The suite
measured a re-check at three isolated points (C1 at k = 1 and 30, C6 at k = 10). It does not say how exposure and
cost move between them, so no re-check interval can be chosen from it. This amendment adds one study. It changes no
earlier hypothesis, verdict or result file.

- **Disclosure.** Written after all of the suite's results. Already seen: C1 keeps 50.9 % of SSI platoon-control
  headroom at k = 1; exposure at k = 30 is at most 24 messages (0.80 s on the role layer, 2.43 s on the vehicle
  layer); C6 keeps 0.936 [0.885, 0.958] at k = 10 (register #65, #67). Seen today while sizing and testing the
  driver, one run each: C6 never, seed 1 (SSI headroom 7.3); C1 k = 1, seed 1 (platoon-control SSI headroom 3.6);
  C1 k = 3, seed 2 (platoon-control SSI headroom 6.3; exposure 0 messages on the role layer and 1 on the vehicle
  layer). K-1 and K-4 therefore confirm or refute patterns already seen. K-2 and K-3 concern values of k not yet run
  on all seeds.
- **Run.** C1 (`c1_platoon`) and C6 (`c6_grid`), the unchanged engine, scenarios and networks, with a re-check
  every k messages for k = 1, 3, 10, 30 and never: 10 configurations. **Seeds 1 to 20** (20, not the suite's 30, to
  keep the session to about four and a half hours; stated here before the runs). One run at a time, nothing else
  running. The 10 configurations of a seed run back to back, in an order rotated by seed, so that every ratio is
  paired within minutes on the same host. Driver: `cv2x-testbed/cav/recheck_sweep.py`. Result:
  `cv2x-testbed/cav/results_k/recheck_sweep.json`. No run is dropped; a failed run stops the driver.
- **Statistics.** Headroom is the pre-registered quantity of section 2, on the tightest high-rate class: platoon
  control (10 ms) in C1 and the safety message (100 ms) in C6. The *ratio* of a run is its headroom divided by the
  headroom of the "never" run of the same seed. Results are medians over the 20 seeds with a 95 % bootstrap interval
  of the median (10,000 resamples, seed 20261211). Exposure is the suite's: messages accepted after the revocation
  by the worst receiver, and the seconds until the last of them, for the revoked platoon member in C1. C6 has no
  revocation, so it gives cost only.
- **K-1, exposure is bounded by k.** C1, both SSI layers, every k in 1, 3, 10, 30: the worst receiver's count,
  taken at its largest over the 20 runs, is less than k.
- **K-2, cost falls as k grows.** For SSI in C1 and in C6, the median ratio does not decrease along k = 1, 3, 10, 30.
- **K-3, the platoon has a workable interval.** For SSI in C1, at least one swept k has a median ratio of at least
  0.90 **and** an exposure of at most 1.0 s on both layers in every run. The 0.90 and the 1.0 s are this work's own
  design thresholds; no standard states them.
- **K-4, the earlier C6 point is reproduced.** For SSI in C6 at k = 10, the median ratio lies inside the interval
  of register #67, 0.885 to 0.958.
- **Reported without a threshold.** The same ratios for PKI; headroom in absolute terms (a within-session figure, not
  to be compared with the suite's); the table of k against exposure and ratio, from which a reader may choose k.
- **What this cannot show.** The cost of a re-check here is an in-process verification. A re-check that reads a
  chain or a status service costs more (atlas §3). The sweep gives the shape of the trade-off on this host only.

## F.5 The gas charter (class G rules every gas figure obeys)

Source `docs/testing/GAS_CHARTER.md`, 100 lines, SHA-256 `171c69ddb9aaef887d5cc15af093729e91685709fdf7ee5b13bdcab2ba591214`.

### Gas Charter (Class G)

**Generated** by `docs/testing/gas_charter.py`; do not edit. **Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-10-15 (WM-2 step B2; TSR P4-3; guide rule 1.1.10).

#### 1. The rule
Every gas figure quoted in the thesis or the register is in exactly one class, and is quoted as its class says.

| Class | Meaning |
|---|---|
| G-exact | deterministic for its inputs: one value, quoted as exact |
| G-seeded | an incidental random input fixed by a recorded seed: exact for that seed |
| G-first-call | deterministic, but the first call meets different contract state: two exact values (first call, steady state) |
| G-mode | varies across the iterations of one cell with per-iteration inputs (keys, signatures, ids), each deterministic, so the cell reproduces run to run: the mode is quoted, with the range beside it |
| G-range | the varying input is the thing measured: a range over declared seeds or runs |
| G-derived | computed from other gas figures; inherits their classes |
| G-history | a record of how a past run's gas moved; not a current measurement |

#### 2. The metrics harness's varying cells (run of record `7a9a996`)

Of **119** transaction cells (36 iterations each: 1 exact + 5 warm-up + 30 samples), **33** vary in total gas. The harness's own `gasDeterministic` flag tracks **execution** gas only (its comment: total gas "may differ by a few units through calldata zero-byte pricing"), so it marks 15 cells; the other 18 vary in calldata only. The harness tables quote the **mode**; `crud.json` stores each cell's `gasUsedRange`. Causes, computed from every iteration in `raw.jsonl`:

| Cause | Cells |
|---|---:|
| calldata zero bytes | 30 |
| execution path differs | 7 |
| value-dependent opcode cost | 4 |
| first-call state | 4 |

| Standard | Operation | mode | min | max | Δ execution | Δ EVM steps | cause | harness flag | class |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| cvin | `C1_create_identity` | 271,402 | 271,352 | 271,402 | 26 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| cvin | `C2_create_with_attributes` | 1,015,730 | 1,015,666 | 1,015,730 | 52 | 16 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| cvin | `P1_create_presentation` | 50,992 | 50,980 | 50,992 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| cvin | `V3_anchor_status` | 294,195 | 294,145 | 294,195 | 26 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| cvin | `V5_revoke_credential` | 93,498 | 93,488 | 93,498 | 2 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| erc1056 | `P1_create_presentation` | 34,206 | 34,194 | 34,206 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc1056 | `U5_meta_tx` | 62,646 | 62,634 | 62,646 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc1056w | `P1_create_presentation` | 45,257 | 45,245 | 45,257 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc4337 | `P1_create_presentation` | 71,764 | 71,752 | 71,764 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc4337 | `U5_meta_tx` | 141,767 | 141,731 | 141,767 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc4337 | `V1_issuer_key_anchor` | 49,151 | 49,139 | 49,151 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc721 | `C1_create_identity` | 402,567 | 399,767 | 402,567 | 2800 | 0 | first-call state (same storage writes; a slot already warm or set) | execution varies | G-first-call |
| erc721 | `D3_deactivate_identity` | 27,689 | 27,677 | 27,689 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc721 | `U1_rotate_controller` | 179,470 | 176,670 | 179,470 | 2800 | 0 | first-call state (same storage writes; a slot already warm or set) | execution varies | G-first-call |
| erc725 | `C1_create_identity` | 656,480 | 656,468 | 656,480 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc725 | `C2_create_with_attributes` | 1,496,440 | 1,496,404 | 1,496,452 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc725xy | `P1_create_presentation` | 72,369 | 72,357 | 72,369 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc725xy | `V1_issuer_key_anchor` | 49,745 | 49,721 | 49,745 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| erc735 | `C2_create_with_attributes` | 2,558,496 | 2,558,472 | 2,558,521 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `D2_revoke_attribute` | 96,611 | 96,601 | 96,611 | 2 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| erc735 | `P1_create_presentation` | 294,868 | 294,844 | 294,893 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `U3_set_attribute` | 318,054 | 318,005 | 318,054 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `V3_anchor_status` | 345,920 | 345,908 | 345,945 | 25 | 8 | calldata zero bytes; execution path differs (EVM steps vary) | execution varies | G-mode |
| erc735 | `V5_revoke_credential` | 92,273 | 92,264 | 92,273 | 3 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| lsp8 | `C1_create_identity` | 135,544 | 135,544 | 152,644 | 17100 | 0 | first-call state (one more new storage slot) | execution varies | G-first-call |
| lsp8 | `C2_create_with_attributes` | 373,187 | 373,103 | 373,187 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `D2_revoke_attribute` | 37,807 | 37,788 | 37,807 | 5 | 0 | calldata zero bytes; value-dependent opcode cost (same EVM steps) | execution varies | G-mode |
| lsp8 | `D3_deactivate_identity` | 43,044 | 43,032 | 43,044 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `U1_rotate_controller` | 83,380 | 80,580 | 83,380 | 2800 | 0 | calldata zero bytes; first-call state (same storage writes; a slot already warm or set) | execution varies | G-mode |
| lsp8 | `U3_set_attribute` | 100,574 | 100,550 | 100,574 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `U4_transfer_vehicle` | 83,380 | 83,368 | 83,380 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `V3_anchor_status` | 54,893 | 54,881 | 54,893 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |
| lsp8 | `V5_revoke_credential` | 32,231 | 32,219 | 32,231 | 0 | 0 | calldata zero bytes | execution-deterministic | G-mode |

**What follows.**
- **No random input.** The harness draws every fresh key from `keccak256("cvin-bench/fresh-key/v1", 42, i)` and every credential hash from a salted keccak, both skipping values with a zero byte (register §5.A), and ethers signs deterministically (RFC 6979). A cell therefore reproduces from run to run (register §5.A, reproducibility). What varies is the input from one iteration to the next: the 36 iterations of a cell use 36 different keys, and the values derived from them (signatures, token ids, created addresses) are not filtered for zero bytes. These cells are G-mode, not G-seeded: the mode is reproducible, and a single cell is quoted with its `gasUsedRange`.
- **The fix, at A6.** Extending the zero-byte rule from keys and hashes to every derived calldata value (or quoting the range per cell) would move the calldata cells to G-exact. The harness code is frozen until its re-run of record (WM-2 A6, N-19), so the change lands there.
- **First-call state:** deterministic. The first iteration meets a contract-global slot in a different state; quote the steady state (the mode) and, where the first call matters, its value too.
- **Mechanisms not isolated:** the 8-step execution-path difference and the 2–5 gas value-dependent difference follow the per-iteration key and signature, but are not traced to an opcode. That is stated, not assumed. The plan's guess of "address-dependent storage" is not borne out: no varying cell changes its storage writes except lsp8 C1, which is first-call state.

#### 3. Register rows that report gas (status V)

| Row | Class | Why |
|---|---|---|
| #1 | G-exact | Hardhat test suite, fixed signers |
| #3 | G-exact | gas-reporter average over the suite's calls; exact for the suite, not a single operation |
| #6 | G-derived | ratio of exact creation costs (#25) |
| #21 | G-range | testbed ERC1056Registry writes in the PKI-vs-ERC-1056 experiment: receipt gas over 50 iterations varies by calldata zero bytes; the row quotes the maximum with the range in the result file |
| #22 | G-range | the row reports 37,767–37,791 from calldata zero bytes |
| #25 | G-exact | benchmark_gas.js with fixed signers and its own run-to-run determinism check |
| #26 | G-derived | scaling and lifetime figures built from exact per-operation costs |
| #28 | G-exact | security scenarios with fixed accounts; the attestEvent gas is a single run |
| #29 | G-mode | metrics harness: modes of 36 iterations; varying cells in §2 |
| #30 | G-mode | metrics harness lifecycle: sums of per-operation modes |
| #31 | G-mode | metrics harness scale: modes; the row notes ≤ 12 gas from tokenId width |
| #33 | G-range | lifecycle parity: the row reports birth 398,274–398,298 |
| #34 | G-mode | metrics harness: modes of 36 iterations; varying cells in §2 |
| #35 | G-mode | metrics harness lifecycle: sums of per-operation modes |
| #36 | G-derived | dominance analysis over #34 and #35 |
| #38 | G-exact | pseudonym pool: the row states gas exact |
| #39 | G-mode | metrics harness over HTTP-RPC: gas identical to the in-process run of record (#29, #34, #35); modes as there |
| #42 | G-history | gas moved by the 2026-10-04 defect fixes |
| #43 | G-history | gas moved by the pass-06 fixes |
| #47 | G-range | I4 over declared seeds 1–30; seed 1 exact (WM-2 B1) |
| #49 | G-mode | metrics harness storage and log counts; gas column inherits §2 |
| #50 | G-mode | metrics harness: ERC-1056 U5 varies 62,634–62,646 (calldata only); U3 exact |
| #54 | G-mode | metrics harness: P1 and X1 cells are modes; re-run on the merged tree, run 2026-10-21T03-28-59Z_a9e2a28 |
| #58 | G-exact | layer 5 measure_gas.js: fixed proof and signers, receipt gas; view rows are eth_estimateGas |

24 rows classified; every V row whose claim mentions gas (22) has a class.

