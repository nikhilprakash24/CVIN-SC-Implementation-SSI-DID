---
id: CB-05-2-recheck-sweep
kind: continued
extends: Ch. 5 §5.4.4, Ch. 6 §6.4
sources: [docs/cav-scenarios/RECHECK_SWEEP.md, docs/cav-scenarios/PREREGISTRATION.md amendment A4, cv2x-testbed/cav/results_k/recheck_sweep.json, register #69, docs/AFTER_ACTION_REPORT_50.md]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

# The re-check sweep: exposure against cost at five intervals (continued from §5.4.4 and §6.4)

The suite measured a revocation re-check at three isolated points: the platoon at k = 1 and k = 30, the grid at
k = 10. Amendment A4 of the CAV pre-registration (2026-12-11, written before the runs it concerns, after all of the
suite's results) added one study to join the points: C1 and C6 at k = 1, 3, 10, 30 and never, seeds 1 to 20, ten
configurations per seed run back to back in an order rotated by seed so that every ratio is paired within minutes on
the same host. 200 runs, code `4678a78`, clean, 2026-12-11, one at a time. The report is
`docs/cav-scenarios/RECHECK_SWEEP.md` (generated, with a `--check` in prepush); the register row is #69. Every number
here is that report's.

## The four pre-registered statements and how they fell

| Id | Statement | Observed | Verdict |
|---|---|---|---|
| K-1 | C1, both SSI layers, every k: messages accepted after the revocation (worst receiver, worst run) are fewer than k | 0 / 1 / 8 / 25 at k = 1 / 3 / 10 / 30 (vehicle layer; role layer 0 / 0 / 6 / 24) | PASS |
| K-2 | SSI: the median paired ratio of headroom to "never" does not fall as k grows | C1 0.604, 0.792, 0.876, 0.904; C6 0.381, 0.650, 0.789, 0.858 | PASS |
| K-3 | C1, SSI: some swept k keeps ≥ 0.90 of platoon-control headroom **and** bounds exposure at 1.0 s on both layers | none: k = 10 bounds exposure (0.80 s) at ratio 0.876 [0.828, 0.914]; k = 30 reaches 0.904 but leaves 2.43 s on the vehicle layer | **FAIL** |
| K-4 | C6, SSI, k = 10: the median ratio lies inside register #67's interval [0.885, 0.958] | 0.789 [0.730, 0.911] | **FAIL** |

## The platoon (C1, platoon control, 10 ms budget)

| k | SSI headroom | SSI ratio to never | PKI headroom | PKI ratio | Role layer: accepted after revocation, worst run (s) | Vehicle layer: same |
|---|---|---|---|---|---|---|
| 1 | 4.77 | 0.604 [0.550, 0.642] | 7.12 | 0.479 [0.458, 0.501] | 0 (0.00) | 0 (0.00) |
| 3 | 6.09 | 0.792 [0.715, 0.856] | 10.26 | 0.708 [0.639, 0.746] | 0 (0.00) | 1 (0.10) |
| 10 | 7.08 | 0.876 [0.828, 0.914] | 12.28 | 0.858 [0.779, 0.875] | 6 (0.18) | 8 (0.80) |
| 30 | 7.45 | 0.904 [0.848, 0.935] | 13.71 | 0.910 [0.868, 0.959] | 24 (0.80) | 25 (2.43) |
| never | 8.00 | 1.000 | 14.75 | 1.000 | 450 (15.00) | 150 (15.00) |

## The grid (C6, safety message, 100 ms budget)

| k | SSI headroom | SSI ratio | PKI headroom | PKI ratio |
|---|---|---|---|---|
| 1 | 2.94 | 0.381 [0.341, 0.432] | 4.95 | 0.417 [0.384, 0.458] |
| 3 | 4.60 | 0.650 [0.594, 0.675] | 7.84 | 0.669 [0.619, 0.705] |
| 10 | 5.93 | 0.789 [0.730, 0.911] | 9.52 | 0.817 [0.763, 0.908] |
| 30 | 6.65 | 0.858 [0.798, 0.944] | 10.54 | 0.878 [0.852, 0.919] |
| never | 7.99 | 1.000 | 12.15 | 1.000 |

## What the sweep adds to §6.4

**The exposure bound of §6.4 holds at every swept k.** The thesis's statement that a cache costs exactly k − 1
messages of exposure (I3, #46; H-5, #66) was measured at three points; K-1 confirms it at five, on two layers, with the
worst receiver never reaching k. The seconds follow the message rate: 25 messages at 30 Hz on the platoon-control
layer is 0.80 s, the same 25 on the 10 Hz vehicle layer is 2.43 s. Exposure in seconds is a property of the slower
layer a receiver trusts, which is why K-3 asks for the bound on both.

**Most of the cost of re-checking is gone by k = 10.** Headroom kept rises from 0.604 at k = 1 to 0.876 at k = 10 and
0.904 at k = 30 in the platoon, and from 0.381 to 0.789 to 0.858 in the grid. The grid pays more at every k because it
has more neighbours to re-check (40 in range against 13); the re-check cost scales with how many identities a receiver
is tracking, not with the budget.

**There is no free interval for the platoon, and the sweep says so rather than choosing one.** K-3 is the thesis's own
design question (0.90 of headroom and 1.0 s of exposure are its thresholds, not a standard's). The interval at k = 10
includes 0.90, so the miss is narrow, and k = 30 passes the headroom test but not the exposure one. A platoon operator
choosing k trades one against the other; §6.4's conclusion that the price of a cache is a bounded exposure now has a
price list, and no row on it is free.

**K-4: the earlier point was not reproduced, and the register keeps both.** Register #67 reported 0.936 [0.885, 0.958]
for C6 at k = 10 from the suite's own session; the sweep's median is 0.789 [0.730, 0.911]. The intervals overlap, the
seed counts differ (30 against 20), and the sessions differ, but the sweep's median lies outside #67's interval. #67
keeps its value and its pass against H-9's 0.80 as history; the sweep's figure is the current estimate of the cost of a
re-check every ten messages in the grid. H-9's verdict would still be PASS at 0.789, but the margin is narrower than
§5.4.4 states, and that sentence should carry the sweep's figure beside #67's. This is the second time the suite has
measured a between-session host effect (amendment A1's C1 and C6 re-runs were the first), and it is the reason the
charter allows headroom comparisons within one session only.

**Absolute headroom is not comparable with the suite's.** The "never" rows here (SSI 8.00 in the platoon, 7.99 in the
grid) are lower than the suite's main arms (10.2 and 8.5); they were produced on the shared host in a different
session. Only the paired ratios travel.

## What the sweep cannot show

A re-check here is an in-process verification. A re-check that reads a chain or a status service costs more (atlas §3:
+10 ms on the first contact takes the platoon's SSI headroom from 10.2 to 0.7), and the shape measured here would bend
earlier. Twenty seeds, one shared host, an ideal radio.

⟦AUTHOR: whether §5.4.4's H-9 sentence should now read "0.936 [0.885, 0.958] in the suite's session; 0.789
[0.730, 0.911] in the sweep (#69)", and whether K-3's thresholds (0.90, 1.0 s) are the ones you want to defend, or
whether the platoon's operator should be given the table and no verdict.⟧
