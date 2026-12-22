---
id: CB-03-ALT-2-threats-as-a-matrix
kind: alternate
extends: Ch. 3 §3.11, Ch. 1 §1.5, Ch. 7 §7.5
sources: [03_methodology.md §3.11, 01_introduction.md §1.5, 07_conclusion.md §7.5, 06_discussion.md §6.6, docs/MEASUREMENT_CONDITIONS.md rows #22 #25 #29 #32 #35 #63, docs/testing/latency_charter.py, docs/testing/gas_charter.py, docs/DEFECT_LOG.md]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Threats to validity as a matrix: threat, what was done about it, what remains, where it bites

§3.11 names five threat classes in a paragraph each; §1.5 draws the boundaries of the evidence; §7.5 lists eleven
limitations. The three sections say the same things from three distances. This alternate folds them into one table
with four columns, so that an examiner can see for every threat whether it was *controlled*, *measured*, *bounded by
a rule* or *left open*, and which result it narrows. Nothing is added; the sections are re-cut.

## 3B.1 The matrix

| # | Threat | Class | What was done | Residual | Result it narrows |
|---|---|---|---|---|---|
| T1 | The six-operation set is an intersection; it prices what every standard can do and is silent on the rest | construct | asymmetry treated as a result (§6.3, `CB-06-1-asymmetry-tables.md`); the basic digital-identity set (#53, #54) adds a second, wider set | a standard's native strengths outside both sets are described, not priced | RQ1 ranking |
| T2 | Comment-only changes move gas through the metadata hash (12-gas class, `CB-MN-1-twelve-gas.md`) | internal | every figure names its commit; `benchmark.yml` fails on any changed value | none for reported figures; a reader comparing across commits must read the commit | every gas figure |
| T3 | Three fixtures give three ERC-1056 creation figures (#25 point, #29 harness, #22 testbed) | internal | the text names the fixture every time; fixtures are never mixed in one table (rule, §3.4.3) | a reader quoting one figure without its fixture | RQ1 |
| T4 | Hardhat in-process is not a public chain | external | gas is EVM-defined, so the gas claims stand; latency and inclusion claims are scoped to the local chain; the Sepolia witness (M2) is prepared | inclusion latency unmeasured; the witness run not executed | RQ4 chain-read arms (#32); nothing in gas |
| T5 | Mobility is simulated (mock in the V2V campaign #27; SUMO in the CAV suite #63) and the radio, medium access and network stack are excluded | external | stated as a lower bound on end-to-end latency (§1.5); cryptography is real in every figure | end-to-end latency unknown; the identity share of budget is a floor | RQ4 |
| T6 | Latency does not transfer across hosts (up to 40 % between sessions, §5.4.4) | external, statistical | the latency charter forbids cross-host comparison; headroom compared within one session only | an absolute headroom number is host-relative | H-2, H-9, H-10 |
| T7 | Gas has no variance; latency intervals are bootstraps of a median over 30 runs | statistical | intervals reported with every latency median; N stated | intervals describe this host and these seeds | every latency figure |
| T8 | The frozen chapters carry figures the register has since superseded | reporting | this draft uses current rows only; Appendix B lists each change; the stale-figure checker fails on a superseded value quoted without a history marker | the frozen text itself is not corrected (THESIS_FREEZE) | reading the two volumes together |
| T9 | The ERC-4337 EntryPoint and LSP8 are feature-minimal | construct | stated; their gas is a lower bound on a full implementation | the ranking of these two columns could move with a full implementation | RQ1 columns 4337, LSP8 |
| T10 | The W3C score is a self-score by a checker over documents the code emits | construct | second instrument: the external DID test suite, 335 of 336 (#24); deviations counted | no third-party certification | RQ3 |
| T11 | The ZK trusted setup uses fixed entropy; nullifier anonymity set not studied | construct | no soundness claim made; figures are performance characterisation | soundness and anonymity unaddressed | RQ5 |
| T12 | The PKI baseline has no permission model | construct | role-class attack and revocation results reported as SSI-only | PKI role results absent; H-4 and H-5 are one-sided comparisons | H-4, H-5, I2 |
| T13 | A relayed replay to a receiver that never heard the original is not caught by a per-receiver cache (17 of 517, one seed) | internal | reported as found; not re-thresholded | one attack class with a known gap | H-4's reasons column |
| T14 | The lifetime model assumes an event profile | construct | the profile is stated and the model re-runnable (#26) | a different fleet profile gives a different reversal point | RQ-S2, #26 |
| T15 | Six defects remain open at low or medium severity | internal | each named where it narrows a claim (§4.9; Appendix G) | D15 guardian permanence, D53, D57, D60, D61, D64, D65 | per defect |
| T16 | The CAV suite ran after the freeze | reporting | labelled post-freeze wherever cited (#63–#69) | the frozen volume does not contain it | the hub's Ch. 6/7, if it imports |

## 3B.2 Reading the matrix

Of sixteen threats, four are *controlled* by a rule a machine enforces (T2, T3, T8, T6's charter), five are
*measured or bounded* by a second instrument or a stated bound (T1, T5, T7, T10, T14), and seven are *left open and
named* (T4, T9, T11, T12, T13, T15, T16). None is undisclosed. The pattern is the one the method chapter argues for:
where a threat could be turned into a check, it was; where it could not, it is named next to the result it narrows,
so the reader meets it there and not only here.

## 3B.3 Placement

The matrix can replace §3.11 outright (the paragraphs survive as the "What was done" column), with §1.5 and §7.5
reduced to pointers at it. The alternative is to keep all three and add the matrix as an appendix table; that
costs a page and buys nothing the three sections do not already say.
