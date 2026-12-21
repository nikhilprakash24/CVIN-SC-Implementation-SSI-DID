# Hub reconciliation sheet — 2026-12-12

**For:** the author's ruling. **Compares:** this repository at `99bb5e7` (default branch `172a99b` of 2026-12-11 merged
into `claude/blissful-maxwell-hnhmb2`) against the hub's `docs/07_audits_plans/numbers_of_record_v1-0.csv` at
`cvin-sc@28ca8cb` (302 lines; the 61 Lineage B, testbed, simulation and spoke rows are the subject; the Lineage A rows
are the hub's own and are not touched). **Rule:** this sheet changes nothing. Every line is a proposed ruling with the
file that would change. The hub was read, not edited.

**Outcome in one line.** 44 of the 61 hub rows agree with the current spoke value. Six carry a value the spoke has since
moved (one by a code re-run, two by a later grand report, three by a different run being quoted). One is a wording
disagreement on a verdict. The remaining rows are history rows and agree by construction. Twelve spoke register rows the
thesis draft uses have no hub row at all.

## 1. Hub rows whose value differs from the spoke's current value

| # | Hub row | Hub value | Spoke value now | Spoke source | Which is current | Proposed ruling |
|---|---|---|---|---|---|---|
| R-1 | `B-G-ZK` | 301,163 gas, `ZkVinGate.admit` | **301,660** (anchor 51,558; verifier deploy 500,396; gate deploy 580,616; `verifyProof` view 256,026; Schnorr tx 28,775) | register #58, `5_zkp-agent-identity/results/gas_zk.json` at code `6f5f18c`, run 2026-11-30, code clean | Spoke. The gate was re-measured on 2026-11-30 after the resolver and gate changes; Z-E3 still PASS (< 350,000). The hub's 301,163 is the `978988e` run | Update `B-G-ZK` to 301,660 and add `B-G-ZK-old` 301,163 (superseded). Hub U6 Table 6.9 and TDP-004 text change with it. Note the run post-dates the 31 Oct freeze: either admit under the freeze exception or keep 301,163 and say so |
| R-2 | `B-T-376` | 376 Python tests passed | **380** | `sandbox/grand/report/GRAND_REPORT.md` on the default branch (regenerated 2026-12-11 after the resolver change `997cddd`, PR #24) | Spoke, later date, same lineage | Decide under the freeze: (a) keep 376 at `291a801` as of record and add `B-T-380` as post-freeze; or (b) move to 380. Default here: (a), with the draft stating both |
| R-3 | `B-T-564` note "CONFLICT 563" | 564 | 564 | same grand report | Agree | Close the conflict note: 563 (`243c2bb`) is a date difference, not a conflict |
| R-4 | `T-life-birth` | 33.051 vs 0.0041 ms, from `lifecycle_parity.md` run `2051159`, **git_dirty True** | **14.13 / 20.77 ms vs 0.0028 / 0.0076** (398,298 gas); lifecycle event 11.86 vs 0.0064 (255,267); transfer 11.51 vs 0.0019 (182,144) | register #33 (M4, pre-registered, n = 50; row of record) | Spoke. The hub quotes a dirty-tree run that the spoke's own rule 1.1.6 discards; #33 is the run of record | Replace `T-life-birth` with #33's values and mark the dirty run history. Keep the `history_query_cached FAIL (0.0703×)` note if #33 carries it |
| R-5 | `T-mobi-deploy` | 5,435,562 gas, `lifecycle_parity.md` env, dirty tree | not quoted in the draft; the testbed registry deploy of record is #22's 944,729 (ERC1056Registry) and the bench MOBI-VID-V2 deploy 4,370,866 | #22, #25 | Neither is wrong; they are different contracts and the hub row rests on a dirty run | Mark `T-mobi-deploy` indicative (dirty) or drop; never place beside 4,370,866 |
| R-6 | `B-NS-life735` note "register #26 at e3a8014 still prints 11,692,092" | 11,692,104 | **11,692,104** in `scaling_lifetime.json` at `291a801`; register #26's claim text still carries 11,692,092 in its history clause | `4_comparison-framework/results/scaling_lifetime.json` | Agree on the value; the register's text is the stale part | Spoke housekeeping: re-state #26's lifetime clause from the current file (a docs-only change on the spoke, allowed by the freeze since it is the register, not `docs/thesis/**`) |
| R-7 | `B-SPaT` verdict | 1.197 [1.193, 1.201]; hub U6 §6.3.3 reads it as "inside the band, so **I1 passes**" | same number; register #44 words the verdict "**at the edge of the band, not falsified**" | register #44 | Same number, two verdict wordings. The pre-registration's pass band is [0.80, 1.20]; 1.197 is inside it, and the upper CI bound 1.201 is outside | Ruling needed. Options: (i) PASS with "upper interval bound 1.201 crosses 1.20" stated; (ii) keep the register's wording. The draft (this repository) uses (ii) |

## 2. Hub rows that agreed only after the merge of 2026-12-11

These were listed as divergences in the first version of the draft; they were this branch being behind the default
branch, not disagreements. Both sides now agree.

| Hub row | Value | Spoke source |
|---|---|---|
| `B-D-721` | 2,787,288 (after `mintVehicle` re-entrancy fix, PR #24, re-run `e3a8014`) | `gas_comparison.csv`; register #25 |
| `B-D-721-old` note "amend C.4 rule 4 to e3a8014" | agreed | — |
| `B-res-h50` | 112 RPC / 87 KB / 113.287 ms (run `291a801`); 153.786 ms (`7a59058`) is history | register #31 |
| `B-harness-run` | `2026-10-31T03-29-43Z_291a801` | `results/metrics/latest/meta.json` |

## 3. Hub rows that agree

`ERC1056-create-0 / -52594 / -178935 / -52612 (S) / -54655 / -76830 / -54868`, `B-T-201` (history), `B-T-99`, `B-T-92`,
`B-T-182`, `B-NS-735`, `B-NS-735-old`, `B-NS-MOBI`, `B-NS-MOBI-old`, `B-G-721c`, `B-G-725c`, `B-G-725xyc`, `B-G-4337c`,
`B-G-1155c`, `B-G-CVINc`, `B-G-4337tax`, `B-G-spread`, `B-G-H1` (contested in the same way on both sides: 52,594 is a key
write), `B-ZK-t`, `B-W3C`, `B-V2V-warm`, `B-V2V-warm-old`, `B-V2V-cold`, `B-V2V-pki`, `B-V2V-att`, `B-V2V-fp`,
`B-Pstar`, `B-life1056`, `B-L2-life`, `S-rogue-unc`, `S-rogue-rep`, `S-rogue-tam`, `S-stage-cred`, `S-stage-pki`,
`S-stage-sig`, `T-fresh-k1`, `T-fresh-kinf`, `T-pki-verify`, `T-pki-reg`, `T-1056-deploy`, `SU-563` (S), `SU-words`.

Two hub notes worth keeping: `B-G-721c` flags 545,197 for "erc-721 create" in the grand report's L1 matrix against
545,101 in the point benchmark (different fixture: the L1 mechanism matrix mints under the sandbox adapter); `B-G-725xyc`
flags the harness's 1,730,753 against the benchmark's 1,680,816 (the harness creates with the VIN key set). Both are
fixture differences, both are named in the draft's Chapter 3 §3.11, and neither needs a ruling.

## 4. Spoke register rows the draft uses that have no hub row

The hub's register stops at what the unified drafts of 2026-11-21 cite. The implementation-side draft cites these in
addition; each is status V in the spoke register. If the hub admits them, each needs a `B-` or `T-` id.

| Spoke row | What | Used in draft |
|---|---|---|
| #21 (full), #23 | PKI vs ERC-1056 all seven operations; message size 596 B vs 1.08–1.11 kB | §5.4.2 |
| #28 | 43/43 defended; attestEvent 121,110 → 192,718 → 198,694 execution gas | §5.6.1, §5.6.3 |
| #35 | 17-event lifecycle, all ten columns (ERC-735 5,797,561) | §5.7 |
| #36 | H5 six-criterion dominance analysis | §5.6.5, §6.1 |
| #37, #52, #55 | Freshness probe vs full refresh; same-host replicates; 18.80 vs 5.85 ms | §5.4.2, §6.4 |
| #38 | Pseudonym pool: gas FAIL 0.76×, fully linkable | §5.6.4 |
| #45–#48 | I2 15/15, I3 k − 1, I4 seeded ranges, I5 0.805 ms | §5.4.3 |
| #49, #50 | SSTORE footprint; relayed writes +27,622 / +47,116 | §5.2.2–5.2.3 |
| #53, #54 | Basic digital-identity set coverage and P1/X1 gas | §5.8 |
| #56, #59, #60, #61, #62 | Circuit size; sigma timings; VIN brute force 3.58 s; narrowing attack and Z-E6 FAIL; manual burden | §5.9 |
| #63–#68 | The CAV scenario suite (post-freeze) | §5.4.4 |
| `mobi_vid_backends.json` | Five-backend sweep gas and fidelity (no spoke register row either; hub U6 author note E-3 already asks for one) | §5.3 |

## 5. Frozen-chapter figures both registers mark superseded (no ruling needed)

V2V 0.153 / 0.399 / 0.094 / 150 attacks (now 0.142 / 0.363 / 0.090 / 210, #27); P* 609 and 0.164 ms/neighbour (now 641
and 0.156, #26); I1 1.226 (now 1.197, #44); "ERC-4337 second-highest" (third); "all five hypotheses supported" (H1 update
and H5 second half not supported); superseded values 32.2× and 46,862 (now 33.7× and 46,830, #25); 93.2 % (now 94.3 %, #4).

## 6. What would change where, if the rulings above are taken as proposed

| Place | Change |
|---|---|
| hub `numbers_of_record_v1-0.csv` | `B-G-ZK` → 301,660 (+ old row); `T-life-birth` → #33 values (+ dirty-run history row); `T-mobi-deploy` marked dirty; `B-T-564` conflict note closed; `B-T-380` added as post-freeze or not; new rows for §4 if admitted |
| hub U6 v2.0 | §6.3.3 I1 verdict wording; Table 6.9 admit gas; §6.1.5 test counts; §6.4 sweep gas (E-3) |
| spoke register | #26 lifetime clause re-stated to 11,692,104 |
| this draft | nothing until a ruling; Appendix B already carries the current values |

*Written by the drafting pass of 2026-12-12 for the author; a ruling is the author's and is dated when given.*
