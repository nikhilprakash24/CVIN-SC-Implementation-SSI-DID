---
id: CB-APP-C-gas-tables
kind: appendix
extends: App. A
sources: [4_comparison-framework/results/gas_comparison.csv, 1_blockchain-identity/results/metrics/latest/tables/*, cv2x-testbed/results/pki_vs_erc1056.md, register #22 #25 #34 #35 #49 #50 #54]
status: stub
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Appendix C — Gas tables, all three fixtures

Three tables, generated, never hand-typed: the point benchmark (Table 5.1 in full with the relative-cost columns), the
harness L1 crud table (all ten columns, all operations, mode and range) and L2 lifecycle, and the testbed registry
gas (#22). Cells that vary by multiples of 12 gas are flagged with their cause from GAS_CHARTER.md.

⟦PROMPT: Write tools/thesis_code_side/make_gas_appendix.py that reads the three sources and emits this file, with a
--check mode that fails if the emitted file differs from the committed one. Add the check to tools/prepush_check.sh.⟧
