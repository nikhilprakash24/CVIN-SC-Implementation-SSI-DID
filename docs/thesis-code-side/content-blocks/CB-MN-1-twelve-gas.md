---
id: CB-MN-1-twelve-gas
kind: method-note
extends: Ch. 3 §3.11, Ch. 6 §6.9
sources: [register §5.D §5.E §5.F, docs/testing/GAS_CHARTER.md, docs/AFTER_ACTION_REPORT_38.md]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# Method note: why unit-precise gas moves by 12

Gas is deterministic for fixed calldata, bytecode and pre-state. Three things move a figure without changing what the
operation does, and all three were seen in this repository:

1. **Calldata zero bytes (EIP-2028).** A zero byte costs 4 gas and a non-zero byte 16, so a generated address or key
   with one more zero byte costs 12 gas less. 27 of 110 harness crud cells vary this way between iterations; I4's RSU
   key anchor ranges 52,582–52,606 across seeds (#47). Remedy: seed every incidental input and report the mode with
   the range; report an input that is the thing measured as a range over declared seeds.
2. **The metadata hash.** A comments-only NatSpec pass changed the compiler's embedded metadata hash, which is part of
   the deployment calldata, and moved ERC-735 creation (a deployment) from 1,757,881 to 1,757,893 and two deployments
   by −12 (report 38). Execution gas was unchanged. Remedy: every unit-precise figure names its commit; a bytecode
   equivalence check (tools/run_identity/bytecode_equiv.py) separates metadata moves from code moves.
3. **The toolchain.** An unpinned Hardhat 2.29.1 moved two ERC-721 cells by +12 and +25 against the lockfile's 2.28.6
   (register §5.E). Remedy: runs of record come from npm ci only, and meta.json records hardhat and node.

A reader who meets a figure 12 gas from one in this thesis is almost certainly reading the same measurement under one
of these three. A figure that differs by more is a code change, and the register's superseded rows say which.
