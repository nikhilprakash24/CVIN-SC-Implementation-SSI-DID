---
id: CB-04-1-contracts-walkthrough
kind: continued
extends: Ch. 4 §4.2
sources: [1_blockchain-identity/contracts/**, sandbox/grand/report/demos.md, docs/DEFECT_LOG.md, docs/smart-contracts/00-architecture.md, docs/smart-contracts/01…05 (per-function reference with standards fidelity), docs/smart-contracts/api/ (generated from NatSpec)]
status: stub
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

# Contract-by-contract walkthrough (continued from Ch. 4 §4.2)

One page per contract, in the order of Table 4.1: purpose for a vehicle; public surface (function count from the
feature manifest); events and what a resolver rebuilds from them; the operations of the identical set and the
primitive each maps to; what the 92 demos exercised and found (defect ids); what the header says is omitted.

⟦PROMPT: For each contract under 1_blockchain-identity/contracts, read the source and its demo in sandbox/, then write
the page as described above. Take function counts from sandbox/grand/report/asymmetry.md and defects from
docs/DEFECT_LOG.md. No gas figures except those already in Ch. 5 Tables 5.1–5.2; cite the row.⟧

⟦AUTHOR: for CVIN-Combined, the design rationale paragraph in your words: why events for the identity path and claims
for the safety-critical subset, and which subset.⟧

Note (2026-12-12): the per-function reference this block needs already exists in `docs/smart-contracts/01…05` and
the generated `docs/smart-contracts/api/`; the walkthrough can be cut from them rather than re-read from the sources.
The security findings are drafted separately in `CB-05-3-contract-security-review`.
