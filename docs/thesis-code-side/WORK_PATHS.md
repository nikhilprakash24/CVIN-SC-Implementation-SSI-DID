# Work paths: where this stands, and the plan from here

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-12-12, on branch `claude/blissful-maxwell-hnhmb2`.
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`; `docs/thesis/THESIS_FREEZE.md` (nothing under `docs/thesis/**` is edited).

## 0. Update (2026-12-21)

| What changed | Detail |
|---|---|
| Branch and PR | PR #36 merged 2026-12-12. Work continued on `claude/thesis-code-side-continued-179747311532740`, restarted from the default branch; **PR #39** is open from it. |
| Second work path merged in | The research-expansion session (`sessions/2026-10-15_research-improvements_research-expansion.md`) added seven `*-re-*` blocks (CB-05-2-re, CB-06-2-re, CB-APP-G-re, CB-PAPER-3/4/5-re, CB-AUTH-4-re), all stubs, citing **drafted** register rows #70–#97 that are not in `docs/MEASUREMENT_CONDITIONS.md` yet. The `-re-` infix keeps them apart from this path's CB-05-2 and CB-APP-G. |
| Citation audit | `tools/thesis_code_side/check_citations.py` lists citations to drafted rows separately (a line must say drafted, drafts, proposed or planned); it still fails on a citation to a missing row that carries no such word, and on an unmarked superseded row. |
| Testbed re-run upstream | Two family sums in CB-04-1 and one cell in CB-06-1 moved by 12–36 gas (calldata zero bytes, `CB-MN-1`); regenerated. |
| Added since 2026-12-12 | CB-05-1, CB-05-2, CB-03-ALT-1, CB-06-ALT-1 (+SVG), CB-07-ALT-1, CB-TALK-1, CB-PAPER-1/2 text, CB-APP-G, CB-AUTH-2 pre-fill, `CITATION_AUDIT.md`, `hub_patch/`. |
| Decisions sheet | `DECISIONS.md` gathers every open decision (branch, W-1…W-4, R-1…R-7, drafted rows, slots, placement of alternates) with the default in effect. |
| Five more alternates (2026-12-21) | CB-02-ALT-1 (state placement), CB-04-ALT-1 (what the tests prove), CB-05-ALT-1 (verdict ledger), CB-06-ALT-2 (from the road inward), CB-07-ALT-2 (position statement). Every chapter 2–7 now has at least one alternate. 2026-12-22: CB-01-ALT-1 (the thesis as one table) and CB-03-ALT-2 (threats as a matrix); every chapter 1–7 now has one. Also CB-DEF-1 (examiner question bank, 23 questions with the evidence-backed answer) and CB-APP-H (glossary, no numbers). |
| Figure atlas | `CB-APP-I-figure-atlas.md` (generated, in prepush): every committed visual under `docs/` in 14 families with generator, caption source, chapter home and citability; the blueprint set, TDP drawings, focus figures, CAV atlas, presentation figures, IDTx and roots figures, visual traces, illustrations, deck, X-series. |
| Lists of figures and tables | `LISTS_OF_FIGURES_AND_TABLES.md` (generated, in prepush): per chapter, every table with its caption or the heading it sits under, the blocks that extend the chapter, the figure families the atlas sends there; a consistency section names table numbers referenced but never captioned. |
| Slot index | `SLOT_INDEX.md` (generated, in prepush): every ⟦AUTHOR⟧ and ⟦PROMPT⟧ slot across both paths with file and line. |
| Still open for the author | CB-AUTH-1/2/3 (+ CB-AUTH-4-re from the other path); 16 slots in this path's blocks; hub rulings R-1…R-7 (rows prepared in `hub_patch/`); approval of drafted rows #70–#97. |

## 1. Where this stands (2026-12-12)

| Line of work | State | Where |
|---|---|---|
| Implementation-side thesis draft, 7 chapters + 2 appendices, ≈20,300 words | Written, committed `11f13d2`, pushed; PR open from this branch | `docs/thesis-code-side/00…07, A, B` |
| Numbers | Every figure tied to a register row of status V or a named result file; current values only | `B_number_register.md` |
| Frozen spoke thesis | Untouched | `docs/thesis/` |
| Hub unified thesis U1–U7 v2.0 | Read for alignment; not edited (read-only clone) | `cvin-sc/docs/10_drafts/` |
| Post-freeze work carried into the draft | CAV suite #63–#68, I1–I5 on verifier v3, freshness #52/#55, basic set #53/#54 | Ch. 5 §5.4.3–5.4.4, §5.8 |
| Divergences from the hub | I1 verdict wording; admit gas 301,660 (register #58 after the 2026-11-30 re-run) vs hub B-G-ZK 301,163 (superseded here); Python tests 380 vs hub 376; see `HUB_RECONCILIATION_2026-12-12.md` | `B_number_register.md` §B.2 |
| Open for the author | Rewrite of all prose in the author's words; attribution statement; AI-use disclosure; whether this draft feeds the hub's Ch. 6/7 or stands as the implementation companion | §4 below |

## 2. Two work paths

The author asked for two paths with their own outputs. They run in parallel and meet in the content blocks.

### Path A — the written body: thesis → content blocks

The seven chapters are the spine. Everything that does not fit a chapter, or that extends one, is written as a
**content block**: a self-contained markdown unit with a fixed header (id, kind, source chapter, status, author-input
slots) that can be dropped into the thesis, an appendix, a paper or a talk without rewriting. Kinds:

| Kind | What it is | Examples |
|---|---|---|
| `continued` | A chapter section carried past its chapter's word budget | Ch. 4 contract-by-contract walkthroughs; Ch. 5 per-scenario CAV detail; Ch. 6 §6.3 asymmetry tables |
| `appendix` | Generated or tabular material the argument depends on | gas tables, security matrices, V2V statistics, contract inventory, defect log digest, pre-registrations, register crosswalk |
| `method-note` | A measurement rule and the evidence it rests on | the 12-gas phenomenon; run identity under rebases; latency charter |
| `paper-cut` | A result reshaped for a paper or workshop submission | the nine-standard gas paper; the CAV headroom paper; the Steward paper |
| `author-input` | A block whose body is the author's to write, with a prompt and the evidence it should use | contributions in the author's words; the 2020 CVIN lineage; the attribution statement |

Scaffold and index: `content-blocks/README.md`. First blocks created today are listed there with status.

### Path B — one document per Code session

Every Claude Code session on CVIN leaves a **session document** in `sessions/`, written at the end of the session
(and updated mid-session at step boundaries). It is the after-action report's lighter sibling, aimed at the author
rather than the examiner: what the session did, what it found, where to continue, where the author's own work slots in
(from the 2020 paper, from supervision notes, from reading), and ready-to-paste prompts for the next session. Template:
`sessions/TEMPLATE.md`. This session's document: `sessions/2026-12-11_blissful-maxwell_thesis-code-side.md`.

The two paths are linked: a session document's "where to continue" names content-block ids; a content block's
`author-input` slots name the session that opened them.

## 3. Plan

### 3.1 Immediate (this branch, this PR)
1. Open the PR for `claude/blissful-maxwell-hnhmb2` (done; merged as PR #36). Continuation: PR #39 from `claude/thesis-code-side-continued-179747311532740`.
2. Content-block scaffold, index, templates, and the first six blocks (stubs with sources and author slots).
3. Session document for this session, and the template for future ones.

### 3.2 Next session(s), Path A
| # | Block | Source | Effort |
|---|---|---|---|
| A-1 | **done 2026-12-12** `CB-04-1-contracts-walkthrough`, generated from the API reference, feature matrix, demos and defect log (`make_contracts_walkthrough.py`); the readings typed in the script | `contracts/`, `sandbox/grand/report/demos.md`, `DEFECT_LOG.md` | done |
| A-2 | **done 2026-12-12** `CB-APP-C-gas-tables`: generated by `tools/thesis_code_side/make_gas_appendix.py`, 33 varying cells flagged, `--check` in `tools/prepush_check.sh` (probe shown to fire) | `gas_comparison.csv`, `results/metrics/latest/`, `pki_vs_erc1056.md` | done |
| A-3 | **done 2026-12-12** as one block `CB-APP-D-security-and-v2v` (63 scenario cases, 60-cell matrix with every note, 30 V2V run-medians × 6, CAV verdicts and runs of record), generated by `make_security_v2v_appendix.py` | `security_matrix.json`, `v2v_stats*.json`, CAV result files | ½ session |
| A-4 | **done 2026-12-12** `CB-05-1-cav-per-scenario`: C1–C6 one page each from the atlas, scenario docstrings and requirements; one author slot | `CAV_SCENARIO_ATLAS.md`, `cav/scenarios/` | done |
| A-5 | **done 2026-12-12** `CB-APP-F-preregistrations`: five documents verbatim with SHA-256, 27-row verdict table (file-sourced where a verdict file exists, register-sourced otherwise), generated by `make_prereg_appendix.py` | `docs/design/INFRASTRUCTURE_PREREG.md`, `docs/cav-scenarios/PREREGISTRATION.md`, `docs/zkp/PLAN_1_*.md`, `PLAN_MOBI_SUMO.md` | ½ session |
| A-6 | **done 2026-12-13** `CB-PAPER-1-nine-standards`: abstract, seven sections with word budgets, every number with its row, cutting notes; venue and authorship are author slots | this draft | done |
| A-7 | **done 2026-12-13** `CB-PAPER-2-cav-headroom`: the headroom measure as the contribution, two failures as results, the sweep as §5 | atlas, pre-registration, sweep | done |
| A-8 | **done 2026-12-12** `HUB_RECONCILIATION_2026-12-12.md`: 61 hub rows compared; 7 proposed rulings (R-1…R-7), 4 resolved by the merge, 12 spoke rows absent from the hub | `B_number_register.md` §B.2 | done |
| A-10 | **done 2026-12-12** `CB-06-1-asymmetry-tables` generated (`make_asymmetry_block.py`); `CB-05-2-recheck-sweep` (register #69, K-1…K-4) drafted | grand report, `RECHECK_SWEEP.md` | done |
| A-11 | **done 2026-12-12** two *alternate* blocks: `CB-03-ALT-1-what-the-rules-caught` (methodology through defects D33–D62) and `CB-07-ALT-1-decision-guide` (Ch. 7 as a practitioner's decision guide) | `DEFECT_LOG.md`, Ch. 5–7 | done |
| A-12 | **done 2026-12-13** `CB-06-ALT-1-decision-matrix` (generated SVG + table), `CB-TALK-1-ten-minutes` (twelve-slide talk track), `CB-APP-G-defect-log` (generated, 66 rows) | §6.2, Ch. 7, `DEFECT_LOG.md` | done |
| A-14 | **done 2026-12-17** `CITATION_AUDIT.md` by `check_citations.py` (464 citations, 51 rows; 0 missing; S citations marked; in prepush); `hub_patch/` with the seven proposed hub CSV rows for R-1…R-5; CB-AUTH-2 pre-filled from the hub U1 draft | register, hub CSV | done |
| A-13 | Alternates that need you first: Ch. 1 opened from the 2020 CVIN design (CB-AUTH-2); the attribution statement (CB-AUTH-3) | — | after the author blocks |
| A-9 | **done 2026-12-12** `READING_COPY_<date>.md` by `make_reading_copy.py` (parts + drafted blocks inlined, stubs listed, word count per part; `--check` in prepush) | all | done |

### 3.3 Next session(s), Path B
| # | Item |
|---|---|
| B-1 | Backfill one session document per after-action report 46–48 (the CAV work) from the reports, so the sessions directory starts complete for the post-freeze period |
| B-2 | **done 2026-12-12** `sessions/INDEX.md` by `make_sessions_index.py` (`--check` in prepush) |
| B-3 | At the end of every future session: write the document before the handback |

### 3.4 Author-only (the slots)
Listed in `content-blocks/README.md` §3 and in each session document's "Where you add your work" section. The
biggest three: the contributions and research questions in the author's words (CB-AUTH-1); the CVIN 2020 lineage
paragraph from the paper (CB-AUTH-2); the attribution and AI-use statement (CB-AUTH-3).

## 4. Decisions the author must make (defaults in effect)

| Id | Decision | Default taken here |
|---|---|---|
| W-1 | Does `thesis-code-side` feed the hub's Ch. 6–7 (as Lineage B text), or stand as an implementation companion volume? | Companion; nothing pushed to the hub |
| W-2 | Content blocks live in the spoke or the hub? | Spoke, this directory; hub imports byte-identically as it did for the thesis |
| W-3 | Which divergences in `B_number_register.md` §B.2 are rulings for the hub? | None ruled; listed only |
| W-4 | Session documents: one per Code session, or one per branch? | One per session |
