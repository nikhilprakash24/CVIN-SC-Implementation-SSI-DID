# Phase-5 cost / coverage figures — data tables (P5-1, P5-2, P5-3)

**Generated** by `docs/idtx_core/figures/make_p5_figures.py`; do not edit. Each table is the data behind one Phase-5 figure in this directory (the table view of the SVG). The script is Python-stdlib only (no matplotlib) and emits deterministic SVG. **Author:** Nikhil Prakash (MASc, UBC ECE).

**Measurement condition (stated in every figure).** Tag **M1-H**, run of record `2026-10-23T00-49-12Z_1f4ace0` (commit `1f4ace0`, solc 0.8.24, target cancun, optimizer runs=200, viaIR, N=30, Hardhat in-process automine). Gas is EVM execution gas; no gas price, no fiat.

**Sources (read, NOT re-derived — every number is copied from a committed table of the run of record; no interpolation, no recalled values).** `docs/idtx_core/p5/MEASURED_MATRIX.md` (WP 5.1 assembly, §1A-D), citing `1_blockchain-identity/results/metrics/latest/tables/`: `analysis_basic_set.md` (A6 coverage), `lifecycle_gas.md` (L2 'Lifetime total', register **#35**), `lifecycle_totals.md` (L2 zero->nonzero SSTOREs, register **#49**), `scale.md` (L3 `h=50|R3_resolve_document`, register **#51**). This file is kept **separate from `FIGURES.md`, `FIGURES_P2.md` and `FIGURES_P4.md`** on purpose so the Phase-1 `make_idtx_figures.py --check`, Phase-2 `make_p2_figures.py --check` and Phase-4 `make_p4_figures.py --check` (each byte-compares only its own table) stay green.

**The † caveat (carried once).** A † lifetime total omits lifecycle events whose primitive the substrate genuinely lacks (an n/a-by-design op, not a missing measurement); per register #35 these totals are **not directly comparable** with full totals and **understate, not overstate**, the gap.

## P5-1 Cost vs coverage (`p5_1_cost_vs_coverage.svg`)
x = 17-event lifetime gas (#35); y = function-set coverage = Set A ops supported + Set B ops supported, out of 17 (A6). ERC-4337 (the only native 12/12) is marked with a star + green ring; † flags the excl.-n/a totals. The centerpiece: admission is not the cost frontier (F1).

**Y-axis caveat (native function-set coverage, not apples-to-apples completeness).** Coverage/17 is **native function-set coverage**: an op a substrate cannot support because it is structurally impossible for that standard (an n/a-by-design op, e.g. a delegate op on a single-key credential) is counted here as *not covered*, exactly as if it were a missing feature. Unlike the gas axis — whose † marks and "excl. k n/a" totals flag the n/a-by-design gaps — the coverage axis carries no such per-point mark, so a low coverage number mixes "chose not to implement" with "cannot by design." Read P5-1 as a native-coverage-vs-cost plot, **not** as an apples-to-apples completeness ranking; the n/a-by-design distinction is the one in MEASURED_MATRIX §4 caveat 4.

| Substrate | Lifetime gas (#35) | Set A (A6) | Set B (A6) | Coverage /17 | Native 12/12 |
|---|---:|---:|---:|---:|:--:|
| ERC-1056 | 1,050,809 | 11/12 | 5/5 | 16/17 | no |
| ERC-1056 (wrapper) | 1,025,469 | 10/12 | 5/5 | 15/17 | no |
| ERC-721 | 2,706,685 | 10/12 | 4/5 | 14/17 | no |
| ERC-725 | 3,155,103 | 11/12 | 5/5 | 16/17 | no |
| ERC-735 † | 5,797,561 | 8/12 | 4/5 | 12/17 | no |
| ERC-1155 † | 1,261,575 | 8/12 | 4/5 | 12/17 | no |
| ERC-725xy † | 2,956,507 | 9/12 | 5/5 | 14/17 | no |
| LSP8 † | 1,508,413 | 8/12 | 3/5 | 11/17 | no |
| ERC-4337 | 2,221,290 | 12/12 | 5/5 | 17/17 | **yes** |
| CVIN-Combined | 2,559,537 | 11/12 | 5/5 | 16/17 | no |

**F1.** ERC-4337 is the sole natively complete substrate (17/17) yet its 2,221,290 gas is rank 5 of 10 — **2.11x** the ERC-1056 baseline and **2.17x** the cheapest (ERC-1056 wrapper, 1,025,469). The cheapest substrates reach only 15-16/17; the dearest (ERC-735, 5,797,561†) reaches only 12/17. Native completeness and cost are orthogonal.

## P5-2 Footprint vs read-path (`p5_2_footprint_vs_read.svg`)
Per substrate (ordered by SSTOREs ascending): write footprint = zero->nonzero SSTOREs over the 17-event lifecycle (#49); read path = R3 `resolve_document` at h=50 (#51), as RPC call count and bytes.

| Substrate | Zero->nonzero SSTOREs (#49) | h=50 read RPC calls (#51) | h=50 read bytes (#51) |
|---|---:|---:|---:|
| ERC-1056 | 8 | 112 | 87,033 |
| ERC-1056 (wrapper) | 9 | 55 | 57,323 |
| ERC-1155 † | 21 | 3 | 908 |
| ERC-4337 | 37 | 61 | 18,164 |
| ERC-725xy † | 38 | 2 | 17,992 |
| LSP8 † | 42 | 3 | 18,060 |
| CVIN-Combined | 81 | 107 | 85,978 |
| ERC-725 | 83 | 61 | 15,540 |
| ERC-721 | 92 | 7 | 31,388 |
| ERC-735 † | 149 | 3 | 180,558 |

**F2.** ERC-1056 has the lowest write footprint (**8** SSTOREs) — attributes live in events, which no contract can read — so R3 resolution grows in RPC calls with history (**14 -> 32 -> 112** at h=1/10/50, the highest absolute read-call count — tied in absolute growth (Δ98) with CVIN-Combined, which inherits the shape, 9 -> 27 -> 107, also Δ98). The footprint is **moved** from write-state to read-path, not saved. **F3.** ERC-735 is worst on BOTH: highest SSTOREs (**149**) and fastest-growing read bytes (**180,558 B** at h=50). **F4.** ERC-1155 is the only genuinely O(1) read path (**3 calls / 908 B** flat across all h), paid for with the narrowest coverage tier (Set A 8/12, Set B 4/5).

## P5-3 Lifetime-gas cost ranking (`p5_3_cost_ranking.svg`)
Ten substrates ranked cheapest -> dearest lifetime gas (#35); ERC-4337 (native 12/12) marked at its rank.

| Rank | Substrate | Lifetime gas (#35) | Note |
|---:|---|---:|---|
| 1 | ERC-1056 (wrapper) | 1,025,469 |  |
| 2 | ERC-1056 | 1,050,809 |  |
| 3 | ERC-1155 | 1,261,575 | † excl. n/a events (not directly comparable) |
| 4 | LSP8 | 1,508,413 | † excl. n/a events (not directly comparable) |
| 5 | ERC-4337 | 2,221,290 | **the only native 12/12 — NOT the cheapest** |
| 6 | CVIN-Combined | 2,559,537 |  |
| 7 | ERC-721 | 2,706,685 |  |
| 8 | ERC-725xy | 2,956,507 | † excl. n/a events (not directly comparable) |
| 9 | ERC-725 | 3,155,103 |  |
| 10 | ERC-735 | 5,797,561 | † excl. n/a events (not directly comparable) |

The cost ranking and the footprint ranking (#49) do not coincide (ERC-721 is 7th on cost but 9th on footprint; ERC-4337 is 5th on cost but 4th on footprint): a single admit/reject verdict hides a two-dimensional cost surface, and the admitted substrate (ERC-4337) is top of neither ranking (MEASURED_MATRIX.md §3).

_All cells assembled from the committed run of record `2026-10-23T00-49-12Z_1f4ace0` (commit `1f4ace0`); register rows #35 (lifetime gas), #49 (footprint), #51 (read cost) of `docs/MEASUREMENT_CONDITIONS.md`._
