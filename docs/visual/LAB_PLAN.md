# Runnable visual results: plan and status

Goal: see the identity protocol work, and be able to run it, without setting
anything up. Sits on top of Phases 0 to 8 in `VISUAL_PLAN.md`.

## What was looked at

- **Other sessions' work in this repo.** Results board and cards
  (`docs/figures/`), blueprint sheets (`docs/blueprints/`), CAV scenario atlas
  (`docs/cav-scenarios/`), use-case scenarios X1 to X11
  (`cv2x-testbed/scenarios/`), dual stack (`cv2x-testbed/sumo/dual_stack.py`),
  the register (`docs/MEASUREMENT_CONDITIONS.md`, rows #27, #44 to #48, #63 to
  #69). None of them is live: all are stills or tables.
- **MOBI's published figures** (VID white paper, technical specification, use
  cases, reference implementation, architecture page). Their diagrams are
  deliberately plain: actor wallets as nested boxes, a row of actors over one
  ledger bar, a stakeholder by use-case tick matrix. The drama is in the stock
  photography, not the diagrams.
- **Conventions a specialist expects.** W3C issuer, holder, verifier over a
  registry with no issuer to verifier arrow. The ledger is touched at
  enrolment and revocation, never per message. Pseudonym certificates rotate
  and are not a persistent identity.

## Rules taken from that

1. Per-message arrows never touch the ledger lane. The lane is drawn, and
   left empty, on purpose.
2. Solid arrow means radio. Dashed arrow means a local lookup.
3. Borrow the MOBI tick-matrix idiom for the lifecycle. Do not borrow their
   blue, wordmark, badge or trademarked terms.
4. The spray colour means rejected, attacker or finding. Nothing else.
5. Browser timings are labelled as browser timings. Thesis numbers appear
   only in the results-of-record table, with their register row.

## Built (L1)

| Item | Where |
|---|---|
| Interaction lab: live run with real ECDSA (P-256 through WebCrypto, secp256k1 with Ethereum signed-message hashing), road view, five attack buttons, per-message sequence, event log, verify-time strip plot, contact matrix, results of record, lifecycle tick matrix | `lab/lab.html` |
| One command: harness with trace, figures, offline replay page | `run_visual.sh` |

The lab is a re-implementation for demonstration. It is not a result of
record and is in no register row.

## Status, 2026-12-22

L2 to L6 are covered by `lab-site/`: scenario picker (Road), message outcomes
from the committed traces (On the record), wallet before and after
(Transactions), generated results data (`build_work_data.py`), dual signatures
(exhibit E4). The table below is kept as the original plan.

## Original next steps

| Step | What | Why |
|---|---|---|
| L2 | Scenario picker in the lab: platoon join, emergency vehicle priority, ramp merge (C1, C4, C5) | The CAV results have figures but no interaction view |
| L3 | Alluvial of message outcomes from a real trace: sent, signature, credential state, accepted or dropped | Rejection reasons as quantities, drawn from `rx.why` |
| L4 | Wallet before-and-after panel for enrolment, sale, recall, decommission | Shows state change on the slow path |
| L5 | Feed the lab's results table from `dashboard_snapshot.json` instead of typed values | One source of numbers |
| L6 | Dual-stack toggle: each message carries both signatures | Mirrors X4 |
