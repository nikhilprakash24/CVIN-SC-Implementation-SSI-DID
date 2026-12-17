# Phase 4 Examiner Pass — Objections and Dispositions

**Produced:** 2026-11-30. Blind examiner; cross-checked the Steward code, `ZkVinGate.sol`, `test_steward.py`, EIP-8004
at source, and a live 2026 agent-authorization literature sweep. **Verdict: not defensible as-is**, but defects are
concentrated and fixable, not structural.

**What held (examiner's own credit, recorded so the revision doesn't over-correct):** the IDTx definition in 4.3 §0 is
verbatim-identical to ANALYSIS.md §4.1; every Steward `file:line` citation checks out; ERC-8004 claims are accurate at
source (scope-less/expiry-less delegation, no agent-deactivation, inert `"active":true`); AC2 is correctly and
repeatedly marked **external** (no quiet credit for ERC-8004's reputation registry); AC1 is explicitly "not a new
mechanism"; maturity caveats are stated up front; no [abs]/[recalled] cell is load-bearing in the final claims.

## Disposition key: REVISION (coherent rewrite) · FIX (mechanical) · SOURCE (needs the new cluster read at source)

| # | Severity | Objection | Disposition |
|---|---|---|---|
| **F1** | FATAL | "ZkVinGate.admit is the only on-chain AGENT-IDTx" **contradicts the doc's own definition.** `admit(identity,…)` names the **vehicle** (knowledge-of-opening of a VIN commitment); the agent is only an optional relayer (`ZkVinGate.sol:14`) and `admit` has **no `msg.sender` check**. By 4.3 §0's own definition (depended-on state = an agent-specific property P1–P4/EXT-3), the repo realises **zero** on-chain agent-IDTx. | **REVISION.** Relabel throughout 4.1 §3.2/§4, 4.3 Summary, 4.4 §3 A1: **no on-chain agent-IDTx (AC1–AC4) is realised end-to-end**; `ZkVinGate.admit` is a *vehicle*-identity IDTx reused by an agent as relayer. Rewrite every "on-chain agent contribution" sentence to that honest baseline. Annotate the superseded PROGRESS log lines. |
| **M1** | MAJOR | Object-I "barely measured / only AgentDID & AIP" **under-read the 2026 cluster** (the project's recurring pattern, milder): Open Agent Passport (OAP — measures pre-action authorization-enforcement latency, **median 53 ms, N=1000, 4,437-case adversarial testbed**), ScopeGate (PDP/PEP fail-closed per-call), Authorization Drift Benchmark (13 LLMs, 25,207 trajectories), AuthBench, EAL-Bench, CAPE-Bench. | **SOURCE + REVISION.** Profile OAP/ScopeGate/ADB at source; add to §2. **Narrow the residual to its genuinely-defensible form:** no shared, admission-gated, independently-reproduced, cross-implementation benchmark of an identity-**gated-transaction's cost** (OAP is single-study, off-chain, tool-call enforcement — not that). Drop "only AgentDID and AIP." Note this also means authorization-alignment "sooner" is if anything *understated* (good for the thesis). |
| **M2** | MAJOR | "mirrors the human/vehicle residual one-to-one" is overstated and **contradicted by the doc's own §3b** (which concedes the agent side is worse: single-study + unsettled definition vs human-side deployed T-REX). | **FIX.** Replace "mirrors one-to-one" with "is the agent-side analogue, but on *strictly weaker* ground — less deployed reality, unsettled definition (Otsuka's five gaps)." Consistent across 4.2 §2 and 4.4 §1. |
| **M3** | MAJOR | AC4 / EXT-4 bounded-disclosure budget is **not agent-specific** — `LeakageMonitor` is indifferent to whether the answerer is an agent or a human SSI wallet; the mechanism is forced by *repeated automated predicate disclosure*, not by agency. Load-bearing because it's one of only two "implemented" classes. | **REVISION.** Recharacterise EXT-4/AC4 as a Steward disclosure-control contribution to **automated SSI generally**, whose *necessity* is heightened by autonomy but whose *mechanism* is not agent-specific. Stop counting it as "agents force new function-set members." |
| **M4** | MAJOR | "the LLM can never widen its own authority" is a **universal claim on thin evidence** — a construction argument (`is_narrower_or_equal`) + a 3-case test, no property-based/adversarial soundness test, no live LLM. | **FIX.** Downgrade to "by construction, any adopted draft must pass a monotone-narrowing check, exercised by N cases; soundness is *argued*, not exhaustively tested, and no live model was in the loop." (Or add a fuzz test — out of scope this pass; the downgrade is the fix.) |
| m1 | MINOR | Object I/II boundary is principled + honest ("disables enforcement" reading is correct) but drawn to leave exactly the thesis's corner empty; OAP-style enforcement latency left unreckoned. | **FIX.** One sentence siting OAP-style pre-action-enforcement latency as "object-I-adjacent but off-chain / not identity-gated-transaction" — show the empty corner is *chosen*, not assumed. |
| m2 | MINOR | NHI "144:1" is an [abs] secondary figure, load-bearing for "less drag ⇒ faster." | **FIX.** Hedge to "widely reported to outnumber humans by one-to-two orders of magnitude (secondary industry figures, [abs])." |
| m3 | MINOR | AC3 is AR-10 relabeled — honestly disclosed, but adds framing not mechanism. | **FIX.** State explicitly: AC3 contributes **framing, not mechanism**, over AR-10. |
| m4 | MINOR | A6 "on-chain admit callable by the owner's agent" is loose — `admit` has no caller restriction. | **FIX.** "Callable by anyone; admissibility rests on the proof, not caller identity." |

**Single most important fix (examiner):** F1 — the repo realises zero on-chain agent-IDTx; `ZkVinGate.admit` is a
vehicle-identity IDTx an agent may relay. Every "on-chain agent contribution" sentence must be rewritten to that
baseline. The agent contribution is then honestly: the **off-chain** Steward (delegation + bounded disclosure +
narrowing, prototype), the **agent-IDTx taxonomy** (AC1–AC4 as a workload class, mostly specified/external), and the
**object-I gap** for agents — not an on-chain agent-IDTx implementation.
