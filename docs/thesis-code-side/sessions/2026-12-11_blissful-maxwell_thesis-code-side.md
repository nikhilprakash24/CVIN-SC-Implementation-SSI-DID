# Session document — 2026-12-11/12 — `claude/blissful-maxwell-hnhmb2` — the thesis from the code side

**For:** the author. **Branch:** `claude/blissful-maxwell-hnhmb2` from `a9f1f8e`. **Commits:** `11f13d2` (the
draft), then this one (plan, blocks, session document). **PR:** opened from this branch to the default branch.
**After-action report:** none (this is the lighter sibling; open one if the branch grows).

## 1. In one paragraph
The brief was "write the full CVIN thesis from the code side; can you access everything?". Both repositories were
read: this one in full and the hub `cvin-sc` as a read-only clone. A complete seven-chapter draft with two appendices
(≈20,300 words) was written to `docs/thesis-code-side/`, outside the frozen `docs/thesis/**`, from the contracts,
harness, testbed, CAV suite, ZK tier and the claim register, using only current register values and including the
post-freeze CAV suite. Then, on the second brief, a two-path plan was written (`WORK_PATHS.md`), a content-block
scaffold with twelve blocks (one drafted, nine stubs, three author-input), and this document. Nothing in `docs/thesis/`
or in the hub was edited. No measurement was re-run.

## 2. What was produced
| Output | Path | State |
|---|---|---|
| Thesis draft, 7 chapters | `docs/thesis-code-side/01…07_*.md` | drafted; every paragraph for the author's rewrite |
| Front matter, abstract, lay summary | `00_front_matter.md` | drafted |
| Artifact map and reproduction | `A_artifact_map_and_reproduction.md` | drafted |
| Number register (every figure → row) | `B_number_register.md` | drafted; §B.2 lists divergences from the hub |
| Two-path plan | `WORK_PATHS.md` | drafted |
| Content blocks, index and 12 blocks | `content-blocks/` | 1 drafted (CB-MN-1), 8 stubs, 3 author-input |
| Session template and this document | `sessions/` | done |

## 3. What was found
- The frozen chapters carry superseded figures (V2V 0.153, P* 609, ERC-4337 "second-highest", "all five supported");
  the draft uses #27, #26, Table 5.1 and reports H1-update and H5-second-half as not supported.
- Register #44 words I1 (1.197 [1.193, 1.201]) as "at the edge of the band, not falsified"; hub U6 reads the same
  number as PASS. Ruling needed.
- Two apparent divergences from the hub (read path 153.786 vs 113.287 ms; ERC-721 deploy 2,787,276 vs 2,787,288) were
  this branch being behind: PR #24 landed the re-run of record `e3a8014` on the default branch on 2026-12-11 while the
  draft was written. Resolved by merging the default branch (`99bb5e7`); the draft now carries the current values.
- The CAV suite (#63–#68, H-2 and H-6 FAIL, H-6b PASS, 5,438,171 refusals) is not in the hub drafts of 2026-11-21.
- The repository's rule 1.3.1 forbids AI co-author trailers; commits on this branch carry none.

## 4. Where to continue
0. Done 2026-12-12: CB-APP-C-gas-tables (generated, checked in prepush) and `HUB_RECONCILIATION_2026-12-12.md` (seven
   rulings R-1…R-7 for you). The default branch was merged in (`99bb5e7`) and the draft's numbers moved to the re-run of record.
2. **CB-04-1-contracts-walkthrough**: one page per contract from source and demos.
3. **CB-05-1-cav-per-scenario**: six pages from the atlas.
4. **CB-APP-F-preregistrations**: concatenate and verdict-table.
5. **A-8 hub reconciliation**: turn `B_number_register.md` §B.2 into a ruling sheet for the author.
6. **A-9 reading copy**: concatenate everything into one file with per-chapter word counts.
7. **B-1**: backfill session documents for reports 46–48.

## 5. Where you add your work
| Slot | Where | What is needed | From |
|---|---|---|---|
| Contributions and RQs in your words | `content-blocks/CB-AUTH-1-…` → `01_introduction.md` §1.3–1.4 | rewrite; decide principal vs supporting | you |
| CVIN 2020 lineage | `CB-AUTH-2-…` → new §1.2 and `02_background.md` §2.3 | paragraph with the paper's section and figure numbers; what changed since | the 2020 paper |
| Attribution and AI-use statement | `CB-AUTH-3-…` → `00_front_matter.md` last section | the statement | you + supervisors |
| CVIN-Combined design rationale | `CB-04-1-…` | why events + claims, which subset | you |
| Rulings R-1…R-7 (admit gas 301,660 under the freeze; Python 376 vs 380; dirty-run parity row; I1 wording) | `HUB_RECONCILIATION_2026-12-12.md` | a line each | ruling |
| Rulings W-1…W-4 | `WORK_PATHS.md` §4 | a line each | ruling |
| Paper venues | `CB-PAPER-1`, `CB-PAPER-2` | venue, page limit, author list | you |
| Scenario emphasis, C2 assumption | `CB-05-1-…` | which scenarios to foreground | supervision |

## 6. Prompts to come back with
Start each new session on `claude/blissful-maxwell-hnhmb2` (or a branch from it) and paste one:

- "Read docs/thesis-code-side/content-blocks/CB-APP-C-gas-tables.md and produce the block as its PROMPT says: a
  generator script under tools/thesis_code_side/ with --check, the emitted appendix committed, the check added to
  tools/prepush_check.sh. Then update content-blocks/README.md and write sessions/<date>_<branch>_gas-appendix.md
  from sessions/TEMPLATE.md."
- "Read docs/thesis-code-side/content-blocks/CB-04-1-contracts-walkthrough.md and draft it: one page per contract in
  1_blockchain-identity/contracts, from source, sandbox demos and docs/DEFECT_LOG.md; no new numbers; leave the
  ⟦AUTHOR⟧ slot. Update the index and write the session document."
- "Read docs/thesis-code-side/content-blocks/CB-05-1-cav-per-scenario.md and draft C1–C6 one page each from
  docs/cav-scenarios/CAV_SCENARIO_ATLAS.md and cv2x-testbed/cav/scenarios/. Keep every interval. Update the index and
  write the session document."
- "Produce the hub reconciliation sheet: for every row in docs/thesis-code-side/B_number_register.md §B.2 and any
  other number that differs between this draft and /home/user/cvin-sc/docs/07_audits_plans/numbers_of_record_v1-0.csv
  (attach cvin-sc read-only), one line: quantity, this repo's value and row, hub value and NoR id, which is current,
  proposed ruling. Write it to docs/thesis-code-side/HUB_RECONCILIATION_<date>.md. Do not edit the hub."
- "Assemble docs/thesis-code-side/READING_COPY_<date>.md: front matter, chapters 1–7, drafted content blocks in
  order of their extends field, appendices A, B and any drafted CB-APP-*. Print a word count per chapter at the top."
- For your own writing session (no Code needed): open `CB-AUTH-1`, `CB-AUTH-2`, `CB-AUTH-3`, fill the ⟦AUTHOR⟧ slots,
  set status to author-reviewed, then paste the text into the chapters as each block says.

## 7. Decisions taken by default (yours to overturn)
- The draft is a companion volume, not an edit of the frozen thesis nor a push to the hub (W-1, W-2).
- Content blocks live in the spoke under `docs/thesis-code-side/content-blocks/` (W-2).
- One session document per Code session (W-4).
- The register's wording wins over the hub's where they differ (I1); listed, not ruled (W-3).
- No AI identifiers or co-author trailers in any repository artifact, per rule 1.3.1.
