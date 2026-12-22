# Content blocks

A content block is a self-contained unit of thesis-grade text or table that can be placed in a chapter, an appendix, a
paper or a talk without rewriting. Each block is one markdown file with the header below. Blocks never duplicate a
number: they cite the register row or result file, as the chapters do.

## 1. Header (every block starts with this)

```
---
id: CB-<area>-<n>-<slug>        # e.g. CB-05-cav-per-scenario
kind: continued | alternate | appendix | method-note | paper-cut | author-input
extends: <chapter §> | —         # the section this continues, if any
sources: [<files, register rows>]
status: stub | drafted | author-reviewed | final
opened_by: sessions/<session doc>
author_slots: <n>                # count of ⟦AUTHOR⟧ slots in the body
---
```

An `⟦AUTHOR: …⟧` slot in a body is a place only the author can fill (their words, their paper, a ruling). A
`⟦PROMPT: …⟧` slot is a prompt the author can paste into a Code session to produce the block's draft.

## 2. Index

| Id | Kind | Extends | Status | File |
|---|---|---|---|---|
| CB-04-1-contracts-walkthrough | continued | Ch. 4 §4.2 | drafted (generated; `make_contracts_walkthrough.py --check` in prepush) | `CB-04-1-contracts-walkthrough.md` |
| CB-05-1-cav-per-scenario | continued | Ch. 5 §5.4.4 | drafted | `CB-05-1-cav-per-scenario.md` |
| CB-06-1-asymmetry-tables | continued | Ch. 6 §6.3 | drafted (generated; `make_asymmetry_block.py --check` in prepush) | `CB-06-1-asymmetry-tables.md` |
| CB-05-2-recheck-sweep | continued | Ch. 5 §5.4.4, Ch. 6 §6.4 | drafted | `CB-05-2-recheck-sweep.md` |
| CB-03-ALT-1-what-the-rules-caught | alternate | Ch. 3 §3.2, §3.11 | drafted | `CB-03-ALT-1-what-the-rules-caught.md` |
| CB-07-ALT-1-decision-guide | alternate | Ch. 6 §6.2, Ch. 7 §7.2 | drafted | `CB-07-ALT-1-decision-guide.md` |
| CB-06-ALT-1-decision-matrix | alternate | Ch. 6 §6.2 | drafted (generated figure + table; `make_decision_matrix.py --check`) | `CB-06-ALT-1-decision-matrix.md`, `figures/decision_matrix.svg` |
| CB-TALK-1-ten-minutes | alternate | Ch. 7 | drafted | `CB-TALK-1-ten-minutes.md` |
| CB-02-ALT-1-where-the-state-lives | alternate | Ch. 2 §2.2, Ch. 4 §4.2, Ch. 6 §6.1 | drafted | `CB-02-ALT-1-where-the-state-lives.md` |
| CB-04-ALT-1-what-the-tests-prove | alternate | Ch. 4 §4.8–4.9, Ch. 5 §5.10 | drafted | `CB-04-ALT-1-what-the-tests-prove.md` |
| CB-05-ALT-1-verdict-ledger | alternate | Ch. 5 (order), Ch. 3 §3.9 | drafted | `CB-05-ALT-1-verdict-ledger.md` |
| CB-06-ALT-2-from-the-road-inward | alternate | Ch. 6 (order) | drafted | `CB-06-ALT-2-from-the-road-inward.md` |
| CB-07-ALT-2-position-statement | alternate | Ch. 7 §7.2, §7.3, §7.7 | drafted | `CB-07-ALT-2-position-statement.md` |
| CB-01-ALT-1-the-thesis-as-one-table | alternate | Ch. 1 §1.3, §1.6; Ch. 7 §7.3 | drafted | `CB-01-ALT-1-the-thesis-as-one-table.md` |
| CB-03-ALT-2-threats-as-a-matrix | alternate | Ch. 3 §3.11, Ch. 1 §1.5, Ch. 7 §7.5 | drafted | `CB-03-ALT-2-threats-as-a-matrix.md` |
| CB-DEF-1-examiner-questions | alternate (defence) | Ch. 7 §7.5, Ch. 3 §3.11, the failures | drafted | `CB-DEF-1-examiner-questions.md` |
| CB-APP-H-glossary | appendix | front or back matter | drafted | `CB-APP-H-glossary.md` |
| CB-APP-I-figure-atlas | appendix | App. A; every chapter's figure list | drafted (generated; `make_figure_appendix.py --check` in prepush) | `CB-APP-I-figure-atlas.md` |
| CB-APP-C-gas-tables | appendix | App. A | drafted (generated; `tools/thesis_code_side/make_gas_appendix.py --check` in prepush) | `CB-APP-C-gas-tables.md` |
| CB-APP-D-security-and-v2v | appendix | Ch. 5 §5.4, §5.6 | drafted (generated; `make_security_v2v_appendix.py --check` in prepush) | `CB-APP-D-security-and-v2v.md` |
| CB-APP-G-defect-log | appendix | Ch. 4 §4.5, Ch. 6 §6.3 | drafted (generated; `make_defects_appendix.py --check`) | `CB-APP-G-defect-log.md` |
| CB-APP-F-preregistrations | appendix | Ch. 3 §3.9 | drafted (generated; `make_prereg_appendix.py --check` in prepush) | `CB-APP-F-preregistrations.md` |
| CB-MN-1-twelve-gas | method-note | Ch. 3 §3.11, Ch. 6 §6.9 | drafted | `CB-MN-1-twelve-gas.md` |
| CB-PAPER-1-nine-standards | paper-cut | Ch. 5, 6 | drafted (shape, section text and cutting notes) | `CB-PAPER-1-nine-standards.md` |
| CB-PAPER-2-cav-headroom | paper-cut | Ch. 5 §5.4.4 | drafted (shape, section text and cutting notes) | `CB-PAPER-2-cav-headroom.md` |
| CB-AUTH-1-contributions-in-own-words | author-input | Ch. 1 §1.4 | open | `CB-AUTH-1-contributions-in-own-words.md` |
| CB-AUTH-2-cvin-2020-lineage | author-input | Ch. 1, Ch. 2 | open | `CB-AUTH-2-cvin-2020-lineage.md` |
| CB-AUTH-3-attribution-statement | author-input | front matter | open | `CB-AUTH-3-attribution-statement.md` |
| CB-05-2-re-composed-scenarios | continued | Ch. 5 (new section after §5.4) | stub | `CB-05-2-re-composed-scenarios.md` |
| CB-06-2-re-composition-findings | continued | Ch. 6 (new section) | stub | `CB-06-2-re-composition-findings.md` |
| CB-APP-G-re-results-index | appendix | App. A | stub | `CB-APP-G-re-results-index.md` |
| CB-PAPER-3-re-unlinkable-tolling | paper-cut | Ch. 5, 6 | stub | `CB-PAPER-3-re-unlinkable-tolling.md` |
| CB-PAPER-4-re-zk-ubi | paper-cut | Ch. 7 future work | stub | `CB-PAPER-4-re-zk-ubi.md` |
| CB-PAPER-5-re-split-brain-revocation | paper-cut | Ch. 6 | stub | `CB-PAPER-5-re-split-brain-revocation.md` |
| CB-AUTH-4-re-scope-and-hypotheses | author-input | Ch. 1 §1.3, Ch. 3 | open | `CB-AUTH-4-re-scope-and-hypotheses.md` |

## 3. Author slots, gathered

| Slot | Block | What is needed from the author |
|---|---|---|
| Contributions and RQs in the author's words | CB-AUTH-1 | Rewrite §1.3–§1.4 of `01_introduction.md`; confirm which contributions are principal |
| The 2020 CVIN paper | CB-AUTH-2 | The paragraph on what the 2020 architecture assumed about identity, with the paper's own wording and figure reference; AURORA testbed status |
| Attribution and AI-use | CB-AUTH-3 | The statement in the author's words, consistent with the supervisors' agreed disclosure |
| Rulings W-1 to W-4 | `WORK_PATHS.md` §4 | A line each |
| Every open decision, gathered | `../DECISIONS.md` | Rule in the sheet or in the file it names |
| Every slot, gathered | `../SLOT_INDEX.md` (generated; `make_slot_index.py --check` in prepush) | Fill the slot in its file; the index follows |
| I1 verdict wording | `B_number_register.md` §B.2 | "At the edge, not falsified" (register) or "PASS" (hub) |
| Paper venues | CB-PAPER-1, CB-PAPER-2 | Target venue and page limit, so the cut can be sized |

## 4. How a block is produced

1. Open the session; name the block id in the session document under "Where to continue".
2. Draft from the sources in the header only; no new numbers without a register row.
3. Mark every author-only sentence as an `⟦AUTHOR⟧` slot rather than inventing it.
4. Set `status: drafted`, update this index, close the session document.
