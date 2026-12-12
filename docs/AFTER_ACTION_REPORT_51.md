# After-Action Report 51 — The four gaps the test-family charters flagged

**Author:** Nikhil Prakash (MASc, UBC ECE). **Opened:** 2026-12-12, before the work. **Status:** OPEN.
**Branch:** `claude/testing-suite-organization-z5j7dc`, restarted from the default branch at `172a99b`.
**Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`; the charters in `docs/testing/charters/`. Thesis text is frozen and is not edited here.
**Report number:** 51 is the next free number across every branch on the remote at opening (the highest is 50).

## Plan

| # | Gap (charter) | Work | Gate |
|---|---|---|---|
| G1 | H5 criteria changed after pre-registration (Q) | dated, post hoc amendment in `docs/CVIN-DATA-COLLECTION-FRAMEWORK.md` §Amendments; pointer from register row #36 | the amendment states the original criteria, the change, the reason, and whether the original test can still be run |
| G2 | ERC-725 has no per-option unit file (F, N) | `test/L2-identity-system/per-option/ERC725/` with functional and negative tests, including the contract's documented deviations | the tests pass; each negative names its exact revert; the register gains the file with no unmapped test |
| G3 | Use-case suite passes on "returns without raising" (I) | an explicit end-state oracle per use case, computed from the registry state the use case leaves | every use case asserts at least one end state; a mutated use case fails |
| G4 | ERC-725xy absent from the strict security grid (A) | an ERC-725xy block with the six attacks; results produced through the promote step; register #28 restated with the old value kept | each applicable cell DEFENDED on its exact revert with a passing control; regenerated tables; every document check current |

G4 moves a result of record, so it runs last, from a clean tree.

## Phase log

| Step | Commit | Result |
|---|---|---|
