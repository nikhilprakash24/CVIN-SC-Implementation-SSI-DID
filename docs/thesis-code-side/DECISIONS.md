# Decisions for the author — everything that waits on you, in one sheet

Date of this sheet: 2026-12-21. Branch `claude/thesis-code-side-continued-179747311532740`, PR #39. Each row names
the decision, the default that is in effect until you rule, the options as the work path sees them, and where to
write the ruling so the generators and the checks pick it up. Nothing here has been decided for you; every default
is the conservative one (change nothing frozen, push nothing to the hub, add no register row).

## 1. Repository and branch

| Id | Decision | Default in effect | Options | Where to record |
|---|---|---|---|---|
| D-1 | Merge PR #39 | Open, not merged | (a) merge as is; (b) request changes on specific blocks; (c) hold until the author blocks are filled | GitHub |
| D-2 | Fate of the old branch `claude/blissful-maxwell-hnhmb2` | Left on the remote with commits that PR #39 carries | delete it after D-1 | GitHub |
| D-3 | The reading copy | One dated file, regenerated on every change, older copies removed | (a) keep as is; (b) pin a copy per examiner round; (c) stop generating | `tools/thesis_code_side/make_reading_copy.py` |

## 2. Work-path rulings (from `WORK_PATHS.md` §4)

| Id | Decision | Default in effect | Options | Where to record |
|---|---|---|---|---|
| W-1 | Does this draft feed the hub's Ch. 6–7, or stand as the implementation companion volume? | Companion; nothing pushed to the hub | companion / feeds hub / both (hub imports blocks byte-identically) | `WORK_PATHS.md` §4, then the hub's own plan |
| W-2 | Where content blocks live | Spoke, `docs/thesis-code-side/content-blocks/` | spoke / hub | `WORK_PATHS.md` §4 |
| W-3 | Which §B.2 divergences become hub rulings | None ruled, all listed | rule R-1…R-7 below | `HUB_RECONCILIATION_2026-12-12.md`, then `hub_patch/` |
| W-4 | Session documents | One per Code session | per session / per branch | `WORK_PATHS.md` §4 |

## 3. Hub rulings (from `HUB_RECONCILIATION_2026-12-12.md`; proposed rows ready in `hub_patch/numbers_of_record_proposed_rows.csv`)

| Id | Quantity | Spoke says | Hub says | Default in effect | Your ruling options |
|---|---|---|---|---|---|
| R-1 | `ZkVinGate.admit` gas | 301,660 (#58, clean re-run 2026-11-30) | 301,163 (B-G-ZK) | spoke value current; hub value listed as history | apply `B-G-ZK` / `B-G-ZK-old` rows from `hub_patch/` |
| R-2 | Python tests passed | 380 (grand report 2026-12-11) | 376 (B-T-376) | spoke later-date value in this draft | (a) keep 376 at the freeze and add `B-T-380` post-freeze; (b) replace |
| R-3 | Hardhat tests | 564 | 564 with a "CONFLICT 563" note | agree | close the conflict note (date difference) |
| R-4 | Lifecycle birth latency | #33 row of record (clean, n = 50) | `T-life-birth` from a dirty run | spoke | replace the hub row with #33's values |
| R-5 | MOBI deploy gas | not quoted (different contracts: #22, #25) | 5,435,562 from a dirty run | neither replaces the other | mark the hub row indicative, or re-run clean |
| R-6 | ERC-735 lifetime | 11,692,104 (file of record) | 11,692,104; register text carries 11,692,092 in its history clause | agree on value | tidy the register's history clause or leave as history |
| R-7 | I1 verdict wording | "at the edge of the band, not falsified" (#44) | "inside the band, I1 passes" | register wording in this draft | one wording for both documents |

## 4. Numbers awaiting approval

| Id | Decision | Default in effect | Where |
|---|---|---|---|
| N-1 | Drafted register rows #70–#97 from the research-expansion work path | Not in `docs/MEASUREMENT_CONDITIONS.md`; the `-re-` blocks say "drafted, not V" beside every figure; the citation audit lists them separately | `sessions/2026-10-15_research-improvements_research-expansion.md`; `CB-AUTH-4-re-scope-and-hypotheses.md` |
| N-2 | Whether #2, #3, #42, #43, #57 (V rows the draft never cites) need a sentence | Not cited; #1 and #2 are test-suite-context gas, #42/#43 are history rows, #57 is covered by Table 5.9 | `CITATION_AUDIT.md` last section |

## 5. Author-input blocks and slots

| Block or slot | What only you can write | Status |
|---|---|---|
| CB-AUTH-1 | contributions and research questions in your words; which contributions are principal (3 slots) | open |
| CB-AUTH-2 | the 2020 CVIN paper's assumptions about identity, in the paper's wording; AURORA testbed status; verify the hub U1 sentences pre-filled and marked [VERIFY-AT-SOURCE] (2 slots) | pre-filled, open |
| CB-AUTH-3 | attribution and AI-use statement, consistent with the supervisors' agreed disclosure (1 slot) | open |
| CB-AUTH-4-re | scope and hypotheses for the research-expansion path; approval of N-1 | open (other path) |
| CB-03-ALT-1 | whether the block replaces §3.11 or sits beside it | 1 slot |
| CB-04-1 | the CVIN-Combined design rationale in your words: why events for the identity path and claims in storage | 1 slot |
| CB-05-1 | which scenarios the supervisors want foregrounded; whether C2's stopping-margin assumption stands | 1 slot |
| CB-05-2 | whether the sweep enters Ch. 5 or stays an appendix | 1 slot |
| CB-05-ALT-1 | lead with the ledger or with the gas ranking | 1 slot |
| CB-06-ALT-1 | whether the cell shading is the reading you will defend, cell by cell | 1 slot |
| CB-07-ALT-1 | whether it replaces §7.2; the sentence on the 2020 CVIN NFT design in your words | 2 slots |
| CB-PAPER-1 | target venue and page limit; author list and priority sentence | 2 slots |
| CB-PAPER-2 | venue (ITS, VNC, VTC); whether the PKI baseline needs a permission model before submission | 1 slot |
| CB-06-ALT-2 | which examiner §6 is written for: transportation (road inward) or distributed systems (frontier first) | 1 slot |
| CB-07-ALT-2 | Position 8 in your words, marked as opinion; where the page goes (replaces §7.2/§7.7, prefaces Ch. 7, or defence abstract) | 2 slots |
| CB-DEF-1 | question 22 in your words; which of 14, 16, 22 to answer before the defence; the three questions you most fear | 2 slots |
| CB-APP-I | which figure families enter the volume at full size, which are cited by reference, whether any X-series item is promoted | 1 slot |
| CB-TALK-1 | slide 12's closing sentence; whether slide 5 leads with the two-axis plane; the one-sentence origin story | 2 slots |

Nineteen slots in this path's drafted blocks, six in the three author blocks, plus CB-AUTH-4-re from the other path.

## 5b. Tables without a number

Fourteen tables in chapters 1 to 7 and the appendices carry no numbered caption (`LISTS_OF_FIGURES_AND_TABLES.md`). Default: left as in-text tables. Option: number them in the UBC style, which the list makes a one-pass job.

## 6. Alternates that need a decision to be placed

| Alternate | Replaces or sits beside | Decision |
|---|---|---|
| CB-01-ALT-1 the thesis as one table | §1.6 | replaces §1.6 with the verdict column (default) or without it |
| CB-03-ALT-2 threats as a matrix | §3.11, §1.5, §7.5 | replaces §3.11 with §1.5 and §7.5 as pointers (default) or added as an appendix table |
| CB-02-ALT-1 where the state lives | §2.2 | second table beside §2.2 (default) or replaces its ordering |
| CB-03-ALT-1 what the rules caught | §3.2, §3.11 | a section of Ch. 3 or an appendix |
| CB-04-ALT-1 what the tests prove | §4.8 | expand §4.8 (default) or lead Ch. 4 with it |
| CB-05-ALT-1 verdict ledger | Ch. 5 order | gas ranking first (default) or ledger first |
| CB-06-ALT-2 from the road inward | Ch. 6 order | frontier first (default) or road first |
| CB-07-ALT-2 position statement | §7.2, §7.3, §7.7 | sectioned conclusion (default), one-page replacement, or preface |
| CB-06-ALT-1 decision matrix | §6.2 | figure in §6.2 (default) or appendix |
| CB-07-ALT-1 decision guide | §6.2, §7.2 | a §7.2 rewrite or a standalone one-pager |
| CB-TALK-1 ten minutes | — | defence opening or a separate talk |
| CB-DEF-1 examiner questions | — | private defence preparation (default) or an appendix |
| CB-APP-H glossary | front or back matter | back matter (default) or front |
| CB-APP-I figure atlas | App. A | index appendix (default) or folded into each chapter's list of figures |

The generated `SLOT_INDEX.md` lists every slot with its line, both work paths included, and fails pre-push if a block's header count disagrees with its body.

## 7. How to rule

Edit the "Default in effect" cell to the ruling, or write the ruling in the file the last column names. For hub
rows, copy the chosen lines from `hub_patch/numbers_of_record_proposed_rows.csv` into the hub's
`numbers_of_record_v1-0.csv` in your own `cvin-sc` session. Then run `tools/prepush_check.sh`; the citation audit,
the stale-figure checker and every generator re-read the register and the blocks.
