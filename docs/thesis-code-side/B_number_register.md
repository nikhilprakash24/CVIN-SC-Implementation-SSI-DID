# Appendix B — Every number in this draft, with its source

Status is the register's at `172a99b` (default branch, 2026-12-11). Where the frozen chapters or the hub carry a different value, the last column
says so.

| Number | Where used | Source | Status | Note |
|---|---|---|---|---|
| 52,216 / 52,594 / 107,729 / 152,644 / 299,165 / 519,384 / 545,101 / 759,088 / 1,680,816 / 1,757,893 create gas | §5.2.1 | `gas_comparison.csv`; #25 | V | hub Table 6.7 agrees |
| 33.7× create spread | §5.2.1 | #25 | V | frozen ch.5 "~34×"; 32.2× is superseded (S) |
| +46,830 EntryPoint indirection (49,343 → 96,173) | §5.2.1 | #25 | V | 46,862 is superseded (S) |
| 3.4× / 3.9× update (ERC-721, ERC-725 vs ERC-1056) | §5.2.1 | `gas_comparison.csv` | V | |
| Deploy 958,726 / 2,787,288 / 2,871,435 / 1,670,271 / 4,370,866 / 456,294 / 1,531,487 | §5.2.1 | `gas_comparison.csv` at `e3a8014` | V | 2,787,276 (NatSpec run) is history; agrees with hub B-D-721 |
| Harness C1/U3 cells; +47,116; +27,622 | §5.2.2 | #34, #50 | V | |
| SSTORE footprints 1/4/5/13; lifecycle 8/9/92/83/149/21/38/42/37/81 | §5.2.3 | #49, #35 | V | |
| MOBI sweep gas 51,944 / 34,928 / 61,501 / 295,242 / 295,277; 54,843 delegate | §5.3 | `mobi_vid_backends.json` | file | pre-C2 attestation values |
| M4 parity 14.13 / 11.86 / 11.51 ms; 398,298 / 255,267 / 182,144 gas | §5.3 | #33 | V | |
| V2V 0.142 [0.141, 0.143]; 0.363 [0.355, 0.387]; 0.090; 0.210; 1,650,318; 210 | §5.4.1 | #27 | V | frozen ch.5 0.153/0.399/0.094/150 are S |
| Stage timers 0.259 / 0.167 / 0.126 / 0.097 ms; rogue 617/617, 517/517, 17/517 | §5.4.1 | Phase 5 run, seed 6 | indicative | one seed |
| Freshness 14.284 / 0.346 ms; t_eff = 0.346 + 13.938/k | §5.4.2 | #32 | V | |
| Probe 3.0–3.2 ms vs 14.1–14.8; 18.80 vs 5.85 ms (3.2×) | §5.4.2 | #37, #55 | V | |
| 15.513 vs 0.226 ms verify; 17.970 vs 3.691 ms register | §5.4.2 | #21 | V | |
| 596 B vs 1.08–1.11 kB | §5.4.2 | #23 | V | |
| I1 1.197 [1.193, 1.201] | §5.4.3 | #44 | V | frozen text 1.226; hub reads 1.197 as PASS, register says "at the edge of the band, not falsified" |
| I2 15 checks, 30/30; I3 0/4/24; I4 0, 52,582–52,606, 34,050, 51,754, 35,510, 35,062; I5 0.805 [0.800, 0.810] | §5.4.3 | #45–#48 | V | |
| CAV headroom and shares (Table 5.5), verdicts (Table 5.6), 5,438,171, 24/4/0, 157/180/22, 60.1 s, ≥ 34.9 s, 55 grants, 1.70 s, 0.936, 1.065/1.055, 50.9 %/41.2 % | §5.4.4 | #63–#68; `CAV_SCENARIO_ATLAS.md` | V | post-freeze |
| 94.3 %; 41/1/2 of 44; 93.2 % history; 28/28; 47/47 | §5.5 | #4, #5 | V | |
| 335/336 | §5.5 | #24 | V | |
| 43/43 defended, 11 n/a of 54 | §5.6.1 | #28 | V | |
| attestEvent 121,110 → 192,718 → 198,694 execution (receipt 222,058–222,082) | §5.6.3 | #28 | V | |
| Pseudonym pool 1,113,456 / 1,096,368; 0.76×; 60/60 linkable; 1,454,728 / 1,586,908 | §5.6.4 | #38 | V | |
| Dominance frontier; CVIN-Combined dominated on all six | §5.6.5, §6.1 | #36 | V | |
| 17,100 cold-slot step | §5.7 | #26; `scaling_marginal.json` | V | |
| Lifetime 1,450,146 / 1,865,183 / 9,831,477 / 9,858,020 / 11,692,104 | §5.7 | `scaling_lifetime.json` at `291a801`; #26 | V | 11,692,092 pre-NatSpec is history |
| Lifecycle 17 events: 1,050,809 … 5,797,561; 2.58× / 3.00× | §5.7 | #35, #30 | V | |
| 0.156 ms/neighbour, R² 1.0000, P* ≈ 641 | §5.7 | #26 | V | frozen ch.5 0.164 / 609 are S |
| Verify 0.186–0.190 ms to 16 claims, 0.301 at 32 | §5.7 | `scaling_verify.json` | file | |
| 112 RPC / 87 KB / 113.287 ms at h = 50 | §5.7 | #31 (run `291a801`) | V, descriptive | 153.786 ms (run `7a59058`) is history; agrees with hub B-res-h50 |
| Set A/B coverage; P1 34,206 / 50,992 / 71,764 / 72,369 / 119,996 / 294,628; X1 39,328 / 39,242 | §5.8 | #53, #54 | V | |
| 3,498 constraints, 3,505 wires; 398.6 ms; 18.42 ms; 301,660; 51,558; 500,396; 580,616; 256 B; 28,775; 3.58 s; 279,587/s | §5.9 | #56–#60 | V | |
| Narrowing 5 queries 30/30; 2.0 / 5.0 / ≤ 3.0 bits; < 90 % on 25/60, min 70.0 % | §5.9 | #61 | V (Sim) | |
| 7,268 and 92,623 field multiplications | §5.9 | #62 | counts V, times E | |
| Test totals 11 / 99 / 564 / 380 / 92 / 1,758 / 597 / 60 / 0 / 12 | §5.10 | `GRAND_REPORT.md` on the default branch (2026-12-11) | — | hub B-T-376 quotes 380's predecessor 376 (grand report `291a801`); same lineage, later date |
| 81 defect entries; 26 / 20 / 6 | §4.9, §6.3 | `DEFECT_LOG.md`; `section-feature-asymmetry.md` | — | 26/20/6 as of 2026-10-04 |
| 13 × 14 union; 11 × 9 = 99; 88/88; 54 / 52 / 29 / 16 functions | §6.3 | `sandbox/grand/report/` | — | |
| 0.054 ms P-256 vs 0.401 ms secp256k1 sign | §6.3 | #21 | V | |
| 7,517 Solidity lines | §4 | `wc -l` at `172a99b` | — | |

## B.1 Labels used by the hub for the same things

| This draft | Hub (Unified Option Crosswalk v1.0) |
|---|---|
| ERC-1056 (uPort-style) / vehicle profile | O1 / O1-vp |
| ERC-721 | O3 |
| LSP8 | O3-LSP8 |
| ERC-1155 | O2 |
| ERC-725 (734 shape) | O6-734 |
| ERC-725xy | O5-xy |
| ERC-735 | O6-735 |
| ERC-4337 | O7 |
| CVIN-Combined | O18 reference build |
| MOBI-VID-V2 | unnumbered application profile |
| RQ1 / RQ2 / RQ3 / RQ4 / RQ5 (this repository) | RQ2a gas / RQ2c security / RQ2b conformance / RQ-V verification step / RQ-V2 feasibility and RQ3a custodian |
| H1–H6 | the spoke's pre-stated expectations, reported in hub §6.9 |

## B.2 Where this draft and the hub drafts of 2026-11-21 differ

The full comparison, row by row with proposed rulings, is `HUB_RECONCILIATION_2026-12-12.md`. In short:

- I1: hub U6 §6.3.3 reports 1.197 as "inside the band, so I1 passes"; register #44 words the verdict "at the edge of
  the band, not falsified". This draft follows the register.
- `ZkVinGate.admit`: register #58 now 301,660 (re-run 2026-11-30); hub B-G-ZK 301,163 (superseded in this repository). Python tests 380 (default branch) vs hub 376 (`291a801`).
- Lifecycle ERC-735 (#35) 5,797,561 is not in the hub tables; the hub's Table 6.6 lifetime row for ERC-735 is the
  modelled 11,692,104, which agrees with this draft.
- The CAV suite (#63–#68) is not in the hub drafts; it reached the hub only as PR #1's source import.
