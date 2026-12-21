# Chapter Audit Addendum Against the Settled Register (2026-12)

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Written:** 2026-12-12, on the tree of pull request #24 (`claude/upbeat-hawking-9v0s2i` at `8db13c4`, the default
branch merged in, CI green). **Mode:** read-only. No chapter was changed; thesis text is frozen in this repository
until WM-2 step D1 runs under decision D-1.
**Supersedes nothing.** `CHAPTER_AUDIT_2026-10.md` (2026-10-23, register rows #1 to #62) stands; this addendum records
what the register did after it and what that does to the chapters, so D1 can run from one list.

**Sources of truth:** `docs/MEASUREMENT_CONDITIONS.md` as of `8db13c4` (rows #1 to #68), `docs/testing/claims.yaml`,
`docs/testing/check_docs_numbers.py` (the stale-figure checker; its PENDING class is the set of chapter figures
already mapped to a register row and waiting on D-1).

## Summary

| Item | Count | Where |
|---|--:|---|
| Register rows restated since the October audit | 7 (#25, #26, #31, #34, #35, #39, #58) | §1 |
| Register rows added since the October audit | 6 (#63 to #68, the CAV scenario suite) | §2 |
| Chapter figures the checker maps to a changed row (PENDING, waiting on D-1) | 37 across 7 files | §3 |
| October findings still open (chapters unchanged on those points) | 5 of 5 | §4 |
| New gap: a measured result set no chapter cites | 1 (the CAV scenario suite) | §2 |

Chapter edits since the October audit: chapter 6 gained one paragraph on the RSU-to-RSU hop (crux C3, future work);
chapter 7 corrected one gas figure to 1,757,893. Nothing else in chapters 1, 2, 4, 6 or 7 changed.

## 1. Rows restated since 2026-10-23

The NatSpec pass (PR #24) re-ran the gas producers; run of record `2026-10-31T03-29-43Z_291a801`. Deployment-gas
cells moved by small amounts; the register rows carry the new values with the old as history.

| Row | What moved | Chapter figures affected |
|---|---|---|
| #25 | Nine-standard gas table; create spread stays 52,216 → 1,757,893 (33.7×) | ch. 7 §7.2 now matches (1,757,893); ch. 1 §1.3 ratios unchanged from the October finding |
| #26 | Scaling row restated: lifetime 1,450,146 gas on the merged contracts; saturation P* ≈ 641 | ch. 5 §5.9 to be re-read against the row |
| #31 | ERC-1056 resolution at h = 50: 112 RPC calls / 87 KB, median 113.287 ms, descriptive only | ch. 5 scale section; latency charter rule applies (no cross-host comparison) |
| #34, #35 | Harness L1 and L2 cells after the re-run (e.g. ERC-735 lifecycle 5,797,561) | ch. 5 harness tables; `section-feature-asymmetry.md` lines 39, 40, 87 (checker PENDING) |
| #39 | HTTP-RPC condition: gas identical to in-process on all common cells | ch. 5 §5.4 wording unaffected |
| #58 | `ZkVinGate.admit` on-chain Groth16 verification: **301,660** gas (was 301,163); gate deploy 580,616 | ch. 5 lines 763, 769, 837; ch. 6 line 521; ch. 7 line 115; thesis README line 82 |

**Note for the author.** The supervisor-update documents of 2026-11-05 (`docs/outreach/2026-11-05_supervisor-update/`)
quote row #58 at its pre-re-run value, 301,163, and the register at 63 rows. Both were true of the 31 October freeze as
the documents were written; the re-run is dated the same day. They are sent snapshots and are left as they are; the
thesis takes 301,660 (D1).

## 2. Rows added since 2026-10-23: the CAV scenario suite (#63 to #68)

Six new V rows from the CAV scenario suite (PR #31; `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`), condition M0 on
**real SUMO 1.28.0**, both stacks on the same messages. No thesis chapter cites any of them. This is the largest
single gap D1 has to fill, and the first result set in the thesis measured on real rather than simulated mobility.

| Row | Result (one line) | Natural home |
|---|---|---|
| #63 | Identity (sign + verify, p99) takes at most 7.3 % of an application's latency budget across six CAV applications; H-1 (≤ 10 %) PASS, 16 of 16 | ch. 5 §5.4 (RQ4), beside the V2V warm/cold figures; ch. 6 §6.3 |
| #64 | 5,438,171 of 5,438,171 forged, replayed or unauthorised messages refused across 27 attack rows; H-4 PASS | ch. 5 §5.6 (RQ2) and §5.4 |
| #65 | Revocation exposure with re-check every k messages: at most 24 (k = 30), 4 (k = 5), 0 (k = 1) further messages; H-5 PASS. With no re-check the revoked member is still accepted at run end | ch. 5 §5.4.1 beside #46; ch. 6 freshness discussion |
| #66 | Emergency-vehicle signal preemption (C4): corridor crossed in 60.1 s with verified preemption; without it not inside the run (saving ≥ 34.9 s); intruder without the role gets 0 greens; H-7 PASS | ch. 5 (a physical-effect result, new kind); ch. 6 §6.6 |
| #67 | Freshness and flood cost in the densest scenario (C6, 40 neighbours): re-check every 10 keeps 0.936 of SSI headroom (H-9 PASS); a 300 msg/s replay flood leaves headroom at 1.065 (SSI), 1.055 (PKI) | ch. 5 §5.4; ch. 6 §6.3 |
| #68 | H-6b re-test on the unchanged engine: of 157 role-layer and 180 vehicle-layer receivers that accepted the member before revocation, 0 refused it afterwards, 30 of 30 runs | ch. 5 §5.4.1; ch. 7 limitations (what no-re-check costs) |

**What this does to the verdicts.** H3 (real-time) gains a second leg on real mobility (#63, #67), which strengthens
the chapter 7 verdict and removes "mobility is simulated" from the H3 caveat for these six applications (it stays for
#27's 50-vehicle run). RQ2 gains #64. The limitations list in chapter 7 ("simulated mobility and excluded network
stack") needs splitting: #27 simulated, #63 to #68 real SUMO, network stack still excluded in both.

## 3. Chapter figures mapped to a changed row (checker PENDING, 37 items)

Mechanical, from `check_docs_numbers.py` on `8db13c4`. Each is a literal in a chapter that the checker maps to the
current row; D1 replaces the literal with the row's value and, where the row's history matters, keeps the old value
as history in the sentence. Grouped by target value.

| Target (current row) | Files and lines |
|---|---|
| V2V warm verify 0.142 ms [0.141, 0.143] (#27) | thesis README 46, 77, 82; ch. 5 286, 303, 356, 531, 749; ch. 6 153, 174; ch. 7 102, 132, 168 |
| V2V cold verify 0.363 ms (#27) | thesis README 77; ch. 5 287, 531; ch. 6 154; ch. 7 104 |
| PKI warm verify 0.090 ms (#27) | ch. 5 303; ch. 6 174; ch. 7 105 |
| 210 failures = 7 injected attacks × 30 runs (#27) | ch. 6 182; ch. 7 168 |
| `ZkVinGate.admit` 301,660 gas (#58) | thesis README 82; ch. 5 763, 769, 837; ch. 6 521; ch. 7 115 |
| attestEvent execution gas 198,694 (#28) | ch. 4 267; ch. 6 84 |
| ERC-735 lifetime 11,692,104, band 6,724,999 to 16,659,210 (#26 / report 38) | ch. 5 628 |
| registerVehicle 54,868; mint gas 107,729 / 152,644 / 545,101; ERC-721 deploy 2,787,288 (current again after the PR #24 mintVehicle fix; 2,787,276 was the report-38 value), MOBI-VID-V2 4,370,866 (#34, #35) | `section-feature-asymmetry.md` 39, 40, 87 |

## 4. October findings, status on 2026-12-12

| October item | Status | Evidence |
|---|---|---|
| 1. H5 / hybrid frontier overstated in ch. 1 §1.3, §1.4 and ch. 6 §6.5, §6.7 (#36: CVIN-Combined dominated by ERC-4337 on all six criteria) | **open** | ch. 1 and ch. 6 unchanged on those sentences; ch. 7 carries the qualifier |
| 2. V2V latency stale in ch. 6 and ch. 7 | **open**, now enumerated line by line in §3 | checker PENDING |
| 3. attestEvent gas stale or mixed in ch. 4, ch. 6 §6.1 | **open** | ch. 4 267, ch. 6 84 (checker PENDING) |
| 4. W3C checker conditions: floor quoted as ≥ 90 % (register 94.0 %), "two deviations" (three), "structural self-score" label missing in ch. 1 and ch. 6 | **open** | sentences unchanged |
| 5. ch. 4 resolver description says the resolver reads no chain state ("to be changed in WM-2 C1") | **open** | C1 done 2026-10-15 (#4, #24); sentence unchanged |

Nothing from the October list closed, because chapter text was frozen pending D-1. Decision sheet of 2026-10-20 and
`STATUS_2026-10-22.md` record D-1 as "yes"; `docs/PLAN_WM-2.md` places D1 after B3 and A7, both done (report 35).
D1 is therefore unblocked on paper; what holds it is the freeze. The author decides when it lifts.

## 5. The D1 list, in order

1. §3's 37 literals, from the register (mechanical; the checker confirms when done: 0 PENDING).
2. §2: write the CAV scenario suite into ch. 5 (§5.4, §5.4.1, §5.6), ch. 6 (§6.3, §6.6) and ch. 7 (verdicts and
   limitations), citing #63 to #68; split the mobility caveat.
3. §4 items 1, 4, 5: the three wording corrections the October audit specified (H5 frontier; W3C conditions and the
   "structural self-score" label; the resolver sentence).
4. Re-run `check_docs_numbers.py` and `check_claims.py --check`; regenerate the crux register; close with a report.
