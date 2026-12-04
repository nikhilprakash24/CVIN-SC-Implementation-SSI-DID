# IDTx & the ID-System Function Set — Reviewer Index

**Author:** Nikhil Prakash (MASc, UBC ECE) · **Status:** six-phase contribution complete, every phase passed an
adversarial examiner · **PR:** #13 · **Branch:** `claude/determined-meitner-q2at9c`

This directory is a self-contained research contribution developed as a sister workstream to the thesis. It defines a
**minimal ID-system function set** and the **identity-dependent transaction (IDTx)**, places both against real-world
identity systems, argues the benchmark gap, extends the analysis to AI agents, measures ten substrates, and visualises
compound IDTx scenarios. It is **drafting material for the thesis + companion paper SP-9/SP-10**, not a finished
chapter — read it as evidence and argument staged for integration.

---

## How to review this (suggested order, ~60–90 min)

1. **This README** — the map, the honest standing claims (below), and what is / isn't claimed.
2. **`PLAN.md` + `DETAILED_PLAN.md`** — the six-phase plan, the agent team, and the **placement map** (what goes in the
   thesis body vs Appendix G vs companion paper, all returnable).
3. **Phase folders `p1/`…`p6/`** in order — each has its deliverables + an `EXAMINER_REVIEW*.md` recording what a blind
   examiner attacked and how it was answered. **Read the examiner reviews** — they are the honest audit trail.
4. **`figures/`** — 17 figures from 5 reproducible stdlib scripts; `FIGURES*.md` hold the data table behind each.
5. **`PROGRESS.md`** — the full dated work log, every WP, every correction, every examiner verdict.

Every claim carries an evidence tag: **`[src]`** = verified at a primary source, **`[sec]`** = secondary only,
**`[recalled]`** = not yet verified, stated as open. No `[recalled]` cell is load-bearing in any final claim.

---

## The honest standing claims (what the committee can rely on)

- **The function set** is "the capability surface these substrates expose for comparison," **not** a proven-minimal set.
- **The IDTx** is object-attribute ABAC realised on-chain; the **contribution is the storage-locus × encoding ×
  evaluation-point taxonomy + the on-chain freshness/ordering analysis**, *not* the guard mechanism (which is prior art,
  shipped at scale by ERC-3643/T-REX).
- **The benchmark gap**, in its defensible form: no shared, admission-gated, independently-reproduced benchmark packages
  an identity-**gated-transaction's cost**, nor the broader IDTx taxonomy as a workload. The *mechanism* exists; the
  *benchmark* does not. (The blunt "no SSI benchmark exists" is **false** and is not claimed.)
- **Agents:** the repo realises **zero on-chain agent-IDTx** (`ZkVinGate.admit` is a *vehicle* IDTx an agent may relay).
  The agent contribution is the off-chain Steward prototype + the AC1–AC4 taxonomy + the object-I gap. Authorization-
  *alignment* benchmarks exist (AUTHORIZATIONBENCH etc.); identity-mechanism-*performance* (object I) is open on both
  human and agent sides.
- **Measured (run `1f4ace0`):** admission ≠ cost — ERC-4337 is the only native 12/12 substrate yet ≥2 full-lifecycle
  substrates are cheaper. Number integrity was examiner-verified clean (every cell traces to a committed CSV).
- **Compound scenarios** are **scenario-only** workload definitions over implemented atoms; none runs end-to-end. C3
  (split-brain platoon) is the one composition-novel exposure and is a *predicted*, not measured, result.

---

## Deliverables by phase

| Phase | Question | Key deliverables | Examiner verdict |
|---|---|---|---|
| **P1** | The function set, IDTx, the benchmark gap | `p1/FUNCTION_MAP.md`, `PRIMITIVES.md`, `PSEUDOCODE.md` (author to verify), `ANALOGIES.md`, `BENCHMARK_GAP.md`, `THESIS_DRAFT.md`; figs p1_1–p1_6 | defensible after narrowing the gap claim |
| **P2** | Comparison with 10 real ID systems | `p2/COMPARISON.md` (12 fns × 10 systems); figs p2_1–p2_2 | defensible — "combination, not unique" |
| **P3** | Nearest benchmarks + benchmark v0 | `p3/BENCHMARK_PROFILES.md`, `BENCHMARK_V0.md` | defensible — reframed as a new workload class |
| **P4** | Agent identity + agent benchmark | `p4/AGENT_IDENTITY_MAP.md`, `AGENT_IDTX_CLASSES.md`, `AGENT_BENCHMARK_SURVEY.md`, `AGENT_BENCHMARK_V0.md`; figs p4_1–p4_3 | defensible — zero on-chain agent-IDTx, object I vs II |
| **P5** | 10-substrate × fn-set measured matrix | `p5/MEASURED_MATRIX.md`; figs p5_1–p5_3 | **no FATAL** — number integrity clean |
| **P6** | Compound IDTx scenarios, visualised | `p6/SCENARIOS.md` (13 scenarios); figs p6_1–p6_3 | defensible after excising a fabricated mechanism |

Each `EXAMINER_REVIEW*.md` lists every objection (FATAL/MAJOR/MINOR), its disposition, and what was verified correct.

---

## What is NOT done (author-side items, flagged throughout — none blocks review)

- **Pseudocode line-by-line check** (`p1/PSEUDOCODE.md`) — author to verify against the Solidity.
- **`cvin-sandbox-v1.3` archive** — needed to clear the `[B1]` verbatim F1–F12 signatures (Appendix G-B).
- **D51 re-run** of the superseded freshness rows #32/#37 — belongs to the measured IDTx study (paper P5).
- **Two future-work experiments:** the measured IDTx gas study, and an N-member platoon simulation to turn C3 from
  predicted to observed.
- **SP-6 vs F5** reconciliation is resolved in-doc (SP-6 is safe as written); no revision to SP-6 needed.

---

## Reproduce the figures and checks

```bash
# all 5 figure scripts are Python stdlib-only (no matplotlib), deterministic, with a --check mode:
for s in idtx p2 p4 p5 p6; do python3 docs/idtx_core/figures/make_${s}_figures.py --check; done
# intra-doc + repo-rooted link check:
python3 docs/idtx_core/check_links.py
```
All five `--check`s and the link check are green on the current head (67 references resolve). CI guards them via
`.github/workflows/idtx-core.yml`.

---

## A note on method (worth the committee's attention)

Every phase was attacked by a blind adversarial examiner before being called done, and **every examiner found a real
defect** — three were over-claims corrected into honest, narrower claims (a false "no benchmark," an agent-IDTx
mislabel, a fabricated toll-debt mechanism). The taxonomy-and-freshness core survived all six passes. The measured
phase (P5) was the only one with no FATAL, which is itself a finding: the contribution is strongest where it rests on
numbers actually run, and weakest where it rests on absence claims — so those are stated in their narrowest defensible
form throughout.
