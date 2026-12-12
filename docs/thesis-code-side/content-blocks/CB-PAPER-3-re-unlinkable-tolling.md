---
id: CB-PAPER-3-re-unlinkable-tolling
kind: paper-cut
extends: Ch. 5, Ch. 6
sources: [docs/research-expansion/results/X1.md, P2.1.md, P4.1.md, register #38]
status: stub
opened_by: sessions/2026-10-15_research-improvements_research-expansion.md
author_slots: 1
---

# Paper cut 3: the cost of an unlinkable road toll (SP-11)

Shape: 6–8 pages, covering:
- **The linkability problem:** rotating ERC-1056 delegates still link trips through the DID, by #38 and X1.
- **The construction:** group membership per class, a nullifier per (corridor, epoch), and anonymous prepaid notes.
- **Cost and privacy:**
  - 352k gas against 110.6k for a plain toll, H8 pre-registered;
  - proving time;
  - an anonymity-set analysis;
  - fiat cost per vehicle-year on L1 and L2 (P4.1).
- **Limits:** the single-party setup, and replay of a proof against another deployment of the same contract.

⟦AUTHOR: venue (PETS, PoPETs short, VNC) and whether a multi-party setup is required before submission.⟧
⟦PROMPT: Cut from results/P2.1.md and P4.1.md; keep the anonymity-set caveats; state the setup status in the abstract.⟧
