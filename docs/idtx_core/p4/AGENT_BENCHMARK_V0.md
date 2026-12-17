# WP 4.4 — The Agent-Identity Benchmark: Delta over Phase-3 v0

**Author:** Nikhil Prakash (MASc, UBC ECE) · **Date:** 2026-11-29 · **Home:** companion SP-10 (or SP-9 §agents) + Ch 7.
**Builds on:** `p3/BENCHMARK_V0.md` (the human/vehicle benchmark v0), `p4/AGENT_IDENTITY_MAP.md` (4.1),
`p4/AGENT_BENCHMARK_SURVEY.md` (4.2 + 4.2b), `p4/AGENT_IDTX_CLASSES.md` (4.3).
**Evidence discipline:** no new measured number; the agent layer's maturity caveats (prototype, tabular Q-learner,
insecure single-party ZK setup, no live LLM) are carried from 4.1 and not softened.

---

## 1. Two objects, not one (the distinction the whole phase turns on)

The 2026 agent-authorization benchmarks (AUTHORIZATIONBENCH, DeputyBench; both read at source, 4.2b) measure
**object II — authorization *alignment*:** does the LLM's behaviour respect the scope it was granted. They are
*engineered to isolate behaviour from mechanism* — both deliberately **disable the enforcement check** so the model's
choice is what is scored, and neither reports any latency, throughput, cost, or gas (`AGENT_BENCHMARK_SURVEY.md` §2,
[src]).

This thesis's workload is **object I — identity-mechanism *performance*:** the cost/footprint of register, resolve,
delegate, revoke, and of a transaction whose admissibility depends on a named identity's state (the IDTx). The two
objects are complementary and non-substitutable: object II asks *will the agent choose to stay in scope*; object I asks
*what does enforcing scope cost, and can the enforcement be depended on in-transaction*. **Benchmark v0 (Phase 3) is an
object-I benchmark.** The agent delta below extends object I to agents; it does not re-do object II, which is already
served.

**Honest standing claim (agent side) — the agent-side analogue of the human residual, but on *strictly weaker*
ground:** the agent-authorization *alignment* benchmarks (AUTHORIZATIONBENCH, DeputyBench, ADB) and at least one
*pre-action enforcement* study with a latency number (Open Agent Passport / OAP: p50 53 ms, N=1,000, 4.2 §2) exist and
are shipped; what does not exist is the thesis's object: **no shared, admission-gated, independently-reproduced,
cross-implementation benchmark of an identity-*gated-transaction*'s cost.** OAP is **object-I-adjacent but off-chain and
not an identity-gated-transaction** — it measures *tool-call* enforcement latency, not the cost of a transaction gated
on another named identity's state — so the empty corner is *chosen*, not assumed. Object-I performance proper is
reported only by single self-authored studies (AgentDID, AIP), each failing A2 and A5 — the same *shape* as
Satybaldy26/Frutuoso26 on the human side, but the agent side sits on **strictly weaker** ground: **less deployed reality
(vs the human-side deployed T-REX) and an unsettled definition (Otsuka's five gaps)** (4.2 §3b). It does *not* mirror
the human residual one-to-one.

---

## 2. What the agent benchmark adds to v0

v0's workload was W1 lifecycle + W2 composition + W3 the IDTx classes (`p3/BENCHMARK_V0.md` §3.3). The agent benchmark
keeps all three and adds a fourth tier, **W4 — the agent-IDTx classes** (`p4/AGENT_IDTX_CLASSES.md`), plus two new
dependency types the human taxonomy did not carry:

| Addition | What it is | Repo status (4.1/4.3) | New vs v0 |
|---|---|---|---|
| **W4.AC1 act-under-delegation** | admissibility depends on a valid principal→agent delegation chain *and* scope coverage | off-chain decision (`delegation.py:37-55`); on-chain scope-bearing form **specified only** (no scope field in `validDelegate`) | delegation-chain verification as a workload |
| **W4.AC2 reputation-gated** | admissibility depends on the agent's reputation crossing a threshold | **external** (ERC-8004 Reputation Registry); specified, not in repo | reputation-as-state — a new dependency kind |
| **W4.AC3 revoke-agent-mid-task** | the principal revokes mid-flight; the revoke and the agent's `fulfil` race in the mempool | base `IdtxExecutor` createIntent/fulfil + Steward narrowing | the agent AR-10 ordering race as a measured condition |
| **W4.AC4 bounded-disclosure-gated** | action admissible only within the agent's cumulative leakage budget | off-chain decision (`kernel.py`, `leakage.py`); **intrinsically off-chain** | cumulative information leakage — a *second* history-typed dependency beyond v0's freshness |

**Two taxonomy extensions** the agent layer forces, both from 4.1:
1. **A second history-typed dependency: cumulative information leakage** (monotone, budget-bounded), beyond the
   freshness axis v0 already had. It is an *identity-dependent decision*, never an IDTx — publishing the history
   on-chain would itself be the leak (4.3, AC4).
2. **Delegated-authority chains** as a dependency kind: the predicate is not "this identity's state" but "this chain of
   on-behalf-of relations, each within scope," with one-directional narrowing (by construction any adopted draft must
   pass a monotone-narrowing check, `policy.py:155-182`, exercised by N cases; soundness argued, not exhaustively
   tested, no live model in the loop).

---

## 3. Agent benchmark v0 — the axis status (no overclaim)

Scored exactly as v0 was (`p3/BENCHMARK_V0.md` §3.3–3.4), carrying the open axes honestly:

| Axis | v0 (human/vehicle) | agent delta |
|---|---|---|
| **A1 workload** | ✓ (W1–W3) | ✓ W1–W3 **+ W4**; but W4.AC2 (reputation) is external and W4.AC4 is off-chain — only W4.AC1 (on-chain form) + AC3 are candidate on-chain agent-IDTx, and **no on-chain agent-IDTx is realised end-to-end: `ZkVinGate.admit` is a *vehicle*-identity IDTx relayable by an agent** (gates on the vehicle's committed opening, no `msg.sender` check), not an agent-IDTx (4.1 §3.2/§4, 4.3 §0) |
| **A2 admission rule** | **OPEN** (classification, not a reject gate) | **OPEN** — plus the object-II alignment gate (OAR-style) is a *separate* admission notion that an agent benchmark must not conflate with object-I conformance |
| **A3 metrics + conditions** | ✓ (register M-conditions) | ✓ for the on-chain tiers; **the off-chain tiers (AC1 decision path, AC4) need a decision-latency + leakage-budget metric the register does not yet define** |
| **A4 harness** | partial (W3 emit-only) | partial — the Steward is a prototype on one host (tabular Q-learner, insecure ZK setup, no live LLM, 4.1); W4 is **specified, not measured** |
| **A5 reproduction** | OPEN (maturity property, symmetric) | OPEN — same milestone ladder; applies to this proposal too |

So the agent benchmark is **v0 + W4 at the specification level, A1(partial)/A3(partial for off-chain)/A4(partial),
with A2 and A5 open** — not a running benchmark. It inherits v0's honesty: specified and partly prototyped, not a
benchmark until A5.

---

## 4. The "sooner" conclusion, calibrated (from 4.2)

Split the claim, per the survey's verdict (4.2, steel-manned):
- **More urgent — yes (high confidence):** agent payments, confused-deputy at machine speed, non-human identities
  **widely reported to outnumber humans by one-to-two orders of magnitude** (secondary industry figures, [abs]; 4.2 §3a),
  and no privacy/liability brake.
- **Arrives sooner — qualified:** the *authorization-alignment* object (II) will likely reach a shared benchmark first
  (it is defined and drag-free — three benchmarks in two months in 2026). The *identity-mechanism-performance* object
  (I) — this thesis's contribution translated to agents — **stays open on both the human and agent sides.**
- **Steel-manned counter (stated, not buried):** the agent-identity object is still structurally unstable — Otsuka et
  al. name five gaps "engineering alone will not close," the OAuth-for-agents IETF draft expired, ERC-8004's Validation
  Registry is mid-rework, A2A shipped 16 breaking changes at v1.0. One can benchmark fast and badly on an unstable
  definition.

**The Ch 7 line:** precisely because object I is open on *both* sides, the thesis's workload class — the IDTx taxonomy
as a measurable workload — is the right abstraction for both human and agent identity. That is the contribution the
agent extension inherits; it is not a claim that agents need a benchmark *more*, only that the *same* missing object-I
benchmark is more urgent and no nearer on the agent side.

---

## 5. Open items into the examiner pass (WP 4.6)
- W4.AC2 (reputation) rests on ERC-8004 as an external referent — verify no over-reliance on a registry the repo does
  not run.
- The Steward maturity caveats must survive into any thesis prose that cites W4 as "implemented."
- AgentDID / AIP (the object-I agent studies) are still [abs]; the gap claim does not rest on their internals, but an
  examiner may press — flag as the next-pass upgrade, as 4.2 did.
- Do not let "agents need a benchmark sooner" drift into "agents need identity more" — §4 states the narrow form.
