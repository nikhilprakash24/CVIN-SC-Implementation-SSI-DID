# After-Action Report 52 — The Stack Walkthrough, Phase 2: the Ledger Layer and the Substrate

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-12, before any dossier was written. **Closed:** 2026-12-22.
**Brief (the author):** "continue". **Reading of the brief:** the next phase of `docs/PLAN_STACK_WALKTHROUGH.md` §5,
phase 2, with decisions ST-1 to ST-5 at their defaults (report 51 §6).

## 1. Scope

Fourteen dossiers under `docs/stack/`, from `TEMPLATE.md` against W-14 as the exemplar: the eleven ledger-layer
components W-15 to W-25 and the three substrate components W-26 to W-28. Each has the ten sections, every number a
register row or a named result file, the stale-figure check clean. The map and index regenerate as each lands.
No contract, script, test, result file, register row or thesis chapter is changed.

## 2. Relation to other work (guide rule 1.3.6)

Continues report 51 on the same branch. Sources read for each dossier: the contract itself, the group document in
`docs/smart-contracts/`, the option README and manifest under `sandbox/options/`, the L1 report, the nine-standard
table, the security matrix and attack results, the harness tables, and the register.

## 3. Steps and gates

| Step | Dossiers | Gate | Result |
|---|---|---|---|
| P2-1 | W-15 CVIN-Combined; W-16 ERC-721; W-17 ERC-725; W-18 ERC-725 X/Y | ten sections each; `check_docs_numbers.py` clean | done (one superseded pair in W-15 §5 S9, quoted from `mobi_vid_backends.csv`, rewritten in the old → new form against #25 and #26) |
| P2-2 | W-19 ERC-735; W-20 ERC-1155; W-21 ERC-4337; W-22 LSP8 | same | done |
| P2-3 | W-23 MOBI VID registries; W-24 ZkVinGate; W-25 IDTx | same | done |
| P2-4 | W-26 primitives; W-27 chain and execution; W-28 authenticated data | same | done |
| P2-5 | map and index regenerated; `tools/prepush_check.sh`; this report closed; push | PREPUSH OK | done |

## 4. Execution log

- 2026-12-12 — opened and committed before the first dossier.
- 2026-12-12 — the map check extended to enforce the template on every dossier that exists (ten sections, in order,
  exact titles; probed on a renamed section, `9e6c8f6`).
- 2026-12-12 — the fourteen dossiers drafted in four parallel passes from the sources named in §2, each with the
  template and W-14 as the exemplar; the passes were interrupted by a usage limit after writing and resumed on
  2026-12-22 for verification.
- 2026-12-22 — verification: template check clean on all 15 dossiers; every number of at least four digits in the
  fourteen files searched for in the register, the result files, the contract sources and the group documents (all
  found; one derived difference, 301,660 − 256,026 in W-24, from two #58 figures); `check_docs_numbers.py`: one hit
  (W-15, see P2-1), fixed; PREPUSH OK; committed and pushed.

## 4a. What the dossiers add that no earlier document said in one place

- For each of the nine substrates, the standard's consequences before this repository's departures, so a reader can
  tell an inherited limit (ERC-1056's missing chain id, ERC-4337's indirection, ERC-725's single owner) from a choice
  made here (the manufacturer gate, the soulbound `_update`, the consent rule on `attestEvent`).
- The representative status of ERC-4337 and LSP8 is stated in every dossier section that quotes their gas.
- W-27 reads the committed reproduction's environment header as evidence: the gas table reproduced byte for byte on a
  host the results of record never ran on.

## 5. Close

Phase 2 is done. Verified state: 15 of 32 dossiers (W-14 to W-28); `stack/make_stack_map.py --check` and
`tools/prepush_check.sh` clean; branch pushed. Next: phase 3 (W-09 to W-13, the identity layer) or phase 4 (W-01 to
W-08, the application layer), in either order, each opened with its own report. Decisions ST-1 to ST-5 keep their
defaults.
