# W-nn — <Component name>

<!-- Dossier template (plan docs/PLAN_STACK_WALKTHROUGH.md §4). Keep the ten sections, their order and their
titles. A section that does not apply says so in one line. Every number carries its register row (#n, status V in
docs/MEASUREMENT_CONDITIONS.md) or is read from a result file named in the sentence; nothing is typed from memory.
Cross-reference drawings as BP-nnn, atlas rows as IMP-/SCF-/ALG-, defects as Dn. The header lines below are filled
from stack/stack.yaml. Delete this comment. -->

**Layer:** L? — … · **Kind:** contract | library | experiment | baseline | algorithm | tool | environment | data | measurement | process
**Standard:** … · **Code:** `…` · **Register rows:** #… · **Drawings:** BP-… · **Atlas:** IMP-… · **Defects:** D…
**Runner stages:** `…` · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** YYYY-MM-DD (after-action report nn)

## 1. What it is

One paragraph a reader outside the field can follow. Then the precise statement: what the component takes in,
what it keeps, what it gives out, and in which process it runs (on chain, in a vehicle, in a verifier, in a test).

## 2. Why it is secure

The guarantee in one sentence. What it rests on: the primitive (W-26), the ledger property (W-27, W-28), the
check in code (file and line). Which threat-model goals it serves (G1 to G8) against which adversaries (A1 to A4),
and where the guarantee stops: what it does not protect against, and who is trusted (T1 to T4).

## 3. Why it is needed

The requirement in the vehicle setting that this part meets (the message, the lifecycle event, the party, the budget),
and what breaks without it. Name the research question it serves (RQ1 to RQ4).

## 4. Why this choice

Why the standard was chosen, or why the thesis defined its own; the alternatives that were considered and what
decided against them (with the document where the decision is recorded).

## 5. The standard build and its consequences

What a build that follows the standard as written does. Then the consequences of building the standard, each as a
row, before any statement about this repository's departures.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | … | good / bad / depends | spec clause, upstream code, register row, paper |

## 6. Our build against the standard

What this repository keeps, changes, adds and omits, with file and line; what each departure buys and what it costs.
Then, in two short tables: the security goals this build meets, partly meets or does not meet; and the research
questions and hypotheses the component's measurements bear on (RQ1 to RQ4, H1 to H5), with the register row of each.

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|

## 7. Detail

Algorithms, data structures, digests, state layout, gas-relevant layout, resolution procedure, failure modes. As deep
as the code goes, with the line. Drawings and atlas rows cross-referenced. Defects found in this component, with
their status.

## 8. Runs and reporting

Which runner stages exercise the component, what each measures, the result of record for each measure (register
row, file), and the latest committed reproduction's verdict against it (`stack/runs/`).

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|

## 9. Running it yourself, with other settings

The commands. The profile settings that apply to this component, what each changes, what a reader should expect to
move (latency with the host; gas with the inputs that are the thing measured) and not to move (gas with seeded
incidental inputs; verdicts).

## 10. Open items

Decisions pending for the author (by id), defects open (Dn), caveats carried into the thesis.
