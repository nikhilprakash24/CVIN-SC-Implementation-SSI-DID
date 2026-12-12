---
id: CB-05-2-re-composed-scenarios
kind: continued
extends: Ch. 5 (new section after §5.4)
sources: [docs/research-expansion/results/X1.md, P0.2.md, P1.1.md, P1.4.md, P2.4.md, P3.2.md, P4.3.md, P4.4.md, P5.1.md, P5.2.md, P6.4.md, drafted rows #70–#97]
status: stub
opened_by: sessions/2026-10-15_research-improvements_research-expansion.md
author_slots: 2
---

# Composed vehicle services: one (gas, latency, exposure) row per scenario

Shape: one table and one short paragraph per scenario. The scenarios are:
- X1, the toll corridor
- X2, the rental handoff
- X3, the used-car sale
- X4, the dual-stack intersection
- X5, the ambulance green wave
- X6, Plug & Charge
- X7, recall to OTA
- X8, the black box
- X10, the robotaxi
- X11, the parking inversion

Each row gives:
- the primitives composed
- the write gas per service event
- the read or decision latency, with its condition tag
- what the counterparty learns (the exposure list)
- the attack cells and their outcomes

Every number is a **drafted** row (#70–#97) until the author approves it in `docs/MEASUREMENT_CONDITIONS.md`. Until then, the block says "drafted, not V" beside each figure.

⟦AUTHOR: one paragraph per scenario on why it matters in deployment, from your industry and MOBI experience, in your words.⟧
⟦AUTHOR: which scenarios enter the thesis body and which go to an appendix (decision AD-1).⟧
⟦PROMPT: Draft this block from the results notes listed in sources. Use one table row per scenario, the exposure lists as written in each note, and the X1 format for exposure.⟧
