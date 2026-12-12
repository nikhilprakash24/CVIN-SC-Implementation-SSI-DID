# After-Action Report 51 — The Consortium Network, Stages S0 and S1: Pin the Client, Bring Up Four Validators

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Opened:** 2026-12-12, before any build. **Closed:** open. **Brief (the author):** "let's go", in answer to the plan
`docs/PLAN_CONSORTIUM_CHAIN.md` and its decisions C-0 to C-10. **Reading of the brief:** C-0 is confirmed and the
defaults of C-1 to C-10 stand; the build starts with the first session the plan's §9 proposes, stages S0 and S1.

## 1. Claim, pushed before the work (master plan §3.4)

**What this pass builds.** A new top-level directory, `6_consortium-network/`, and nothing outside it except
records. It holds a pinned client and runtime (fetched and checksum-verified, never committed), a committed genesis
for a four-validator QBFT network, scripts to start and stop four validators, one member node and one read gateway
on one host, a `LedgerTarget` implementation, and a test suite with the S1 gate of the plan.

**No producer of record is added or run.** The pass makes no measurement. Its tests assert behaviour (blocks
advance, a stopped validator is tolerated, two are not) and report no number. No register row is claimed.

**Not touched.** Every Phase 1 contract, script, result and test; `docs/thesis/`; the CAV suite.

## 2. Relation to other work (guide rule 1.3.6)

The branch is the default branch at `c07c489` plus the plan commit `1bf5485`. Nothing from another branch is merged.
The X1 branch's `P7` trust-registry idea and the F2 plan's E-F2-1 are inputs to later stages, not to this one.

## 3. Execution log

- 2026-12-12 — opened. Decision C-0 recorded as confirmed in the decision sheet.
