# Moonshot notes (WP 6.5)

**Date:** 2026-12-12 · **Status:** future-work notes only. No code, no tests, no new numbers. Figures quoted come from existing register rows or results notes, with their condition and status (most are *proposed* rows, not V status).

Each note has the same shape: problem, sketch on this repo's primitives, first experiment (with a pre-registrable hypothesis and a definition of done), main obstacle (sourced), what would justify continuing, and effort. M1, M4 and M9 are covered elsewhere in the plan and are not repeated here.

| Note | Moonshot | Builds on (results) | First experiment | Main obstacle | Effort (sessions) |
|---|---|---|---|---|---:|
| [M2](M2.md) | Verifiable autonomy | P0.6 trust registry, X1 gate | Simulated 3-layer DICE chain + model-manifest VC at a gate | Hardware roots of trust are absent (S79, S80) | 2 (+2 with hardware) |
| [M3](M3.md) | Intersection as a market | X1 escrow; X5 (not built) | Fairness simulation of 4 auction rules, then batch settlement | Slot decisions are sub-second; the chain can only settle (S87, S88) | 3 (+1 for X5) |
| [M5](M5.md) | Threshold platoons | X1 ticket, layer-5 Schnorr verifier | 3-of-5 FROST ticket verified on chain, then reshare | No trusted dealer; DKG and resharing over radio (S96) | 2 (+2) |
| [M6](M6.md) | Prove you obeyed | X11 (P2.4), X8 (P4.4), P2.1 circuit | ZK proof that one anchored vehicle-minute obeyed a speed rule | Own sensor is the prover; withheld minutes; proving cost (S79–S81) | 3 |
| [M7](M7.md) | Self-paying car | P3.1 session keys, X6 channel, X1, P6.4 | One simulated day of payments under a budget policy | Validation-time rules limit policy; agent standards are drafts (S28, S83) | 3 |
| [M8](M8.md) | DePIN compute-to-data | P4.2 anchoring, X8 consent, X6 channel, P4.1 | Per-query aggregate over 100 synthetic cars vs raw upload | Trust in who computes the aggregate (S90–S92) | 3 |
| [M10](M10.md) | Revocation at radio speed | Freshness-k #32/#37/#54/#55, X1 double check, P0.5 | Per-second CRLite-style cascade as a third refresh mode | Per-second delta budget vs CRLite's daily deltas (S95, S32) | 2 |

## Suggested order
M10 first: it reuses the freshness-k harness and gives a number against an existing V-lineage baseline. M5 and M2 next: both are two-session software probes. M3, M6, M7 and M8 each need a new simulator.

## Author decisions (listed, not taken)
1. Whether any of these enters chapter 7 as more than one paragraph.
2. Whether H-M10's 1,400-byte threshold (the M1 payload budget) is the right bar.
3. Whether M3's fairness study belongs in this thesis or a side paper.
