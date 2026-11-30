# WP 5.1 — The Definitive Measured Matrix: 10 Substrates × Function Set

**Home:** Chapter 5 (RQ1 cost/coverage) · Appendix G-H (full tables).
**Produced:** 2026-11-30 (Phase 5, data-assembly pass).
**Purpose:** assemble the single authoritative function-set × substrate matrix of **measured**
values for the ten identity substrates, every cell copied from a committed table of the run of
record and cited to its CSV source and `MEASUREMENT_CONDITIONS.md` claim-register row. No new
runs, no recalled numbers: a cell with no committed source reads "not in the run of record".

**Measurement condition (M1-H style).** All gas, storage and read-path cells are from the metrics
harness run of record **`2026-10-23T00-49-12Z_1f4ace0`** (commit `1f4ace0`, solc 0.8.24, target
`cancun`, optimizer runs=200, viaIR, N=30, Hardhat in-process **automine**; the EVM executes the
Hardhat default fork). This is tag **M1-H** in `docs/MEASUREMENT_CONDITIONS.md` §1. The committed
tables under `1_blockchain-identity/results/metrics/latest/tables/` carry this run stamp; their
values reproduce the figures stated in register rows **#35** (lifetime gas), **#49** (footprint)
and **#51** (read cost), which were first stated from the equivalent earlier run `7a9a996` and are
byte-identical on the run of record. Citations below give both the table file and the register row.

> **Scope note.** The function-set definitions (Set A identity/keys incl. `X1 execute`; Set B
> credentials incl. `P1 createPresentation` = F8) are from `docs/BASIC_ID_SET_EXTENSION.md` and the
> function→symbol map `docs/idtx_core/p1/FUNCTION_MAP.md`. This document does not redefine them; it
> fills the measured cells the basic set left open (§2.2 of the extension: the catalogue lets the
> admitted set be **ranked**, not only admitted/rejected).

---

## §1 — The matrix

Rows = the ten substrates in catalogue column order. Every numeric cell is the exact committed
value; the column header names its source file (all under
`1_blockchain-identity/results/metrics/latest/tables/`) and register row.

### 1A — Function-set coverage and admission (source: `analysis_basic_set.md` = A6; cross-checked against `analysis_capabilities.md` = A2)

| Substrate | Set A x/12 | Set A missing | Set B x/5 | Set B missing | **Admitted?** (all mapped Set A+B native) |
|---|---:|---|---:|---|---|
| ERC-1056 | 11/12 | X1 | 5/5 | — | no |
| ERC-1056 (wrapper) | 10/12 | D2 X1 | 5/5 | — | no |
| ERC-721 | 10/12 | D2 X1 | 4/5 | P1 | no |
| ERC-725 | 11/12 | X1 | 5/5 | — | no |
| ERC-735 | 8/12 | U2 R4 D1 X1 | 4/5 | V1 | no |
| ERC-1155 | 8/12 | U2 R4 D1 X1 | 4/5 | P1 | no |
| ERC-725xy | 9/12 | U2 R4 D1 | 5/5 | — | no |
| LSP8 | 8/12 | U2 R4 D1 X1 | 3/5 | V1 P1 | no |
| **ERC-4337** | **12/12** | **—** | **5/5** | **—** | **yes** |
| CVIN-Combined | 11/12 | X1 | 5/5 | — | no |

Set A = 12 basic-set identity/key ops `{C1, C2, R1, R3, U1, U2, U3, D1, D2, D3, R4, X1}` (R2 and U4
are **extension** ops, not basic-set — A6 "Extension ops beyond the basic set" row). Set B = 5
credential ops `{V1, V3, V5, V6, P1}`. Admission in A6 = **native** primitive for every mapped op.

### 1B — Lifetime gas (source: `lifecycle_gas.md` = L2, "Lifetime total"; register #35)

17-event MOBI VID lifecycle, execution gas, sorted cheapest → most expensive.

| Rank | Substrate | Lifetime gas | Note |
|---:|---|---:|---|
| 1 | ERC-1056 (wrapper) | 1,025,469 | |
| 2 | ERC-1056 | 1,050,809 | baseline |
| 3 | ERC-1155 | 1,261,575 | † excl. 2 n/a events (no U2/U5 delegate ops) |
| 4 | LSP8 | 1,508,413 | † excl. 3 n/a events |
| 5 | **ERC-4337** | **2,221,290** | the only native 12/12 — **not** the cheapest |
| 6 | CVIN-Combined | 2,559,537 | |
| 7 | ERC-721 | 2,706,685 | |
| 8 | ERC-725xy | 2,956,507 | † excl. 2 n/a events |
| 9 | ERC-725 | 3,155,103 | |
| 10 | ERC-735 | 5,797,549 | † excl. 3 n/a events |

† "excl. k n/a" totals omit lifecycle events whose primitive the substrate lacks; per register #35
they are **not directly comparable** with full totals (they understate, not overstate, the gap).

### 1C — On-chain footprint: zero→nonzero SSTOREs and log bytes (source: `lifecycle_totals.md` = L2; register #49)

| Substrate | Zero→nonzero SSTOREs (17-event) | Log bytes (17-event) | Transactions |
|---|---:|---:|---:|
| ERC-1056 | 8 | 6,464 | 26 |
| ERC-1056 (wrapper) | 9 | 6,592 | 20 |
| ERC-721 | 92 | 4,288 | 17 |
| ERC-725 | 83 | 3,072 | 26 |
| ERC-735 | 149 | 12,960 | 19 |
| ERC-1155 | 21 | 6,944 | 18 |
| ERC-725xy | 38 | 3,744 | 16 |
| LSP8 | 42 | 8,288 | 15 |
| ERC-4337 | 37 | 3,968 | 25 |
| CVIN-Combined | 81 | 7,648 | 19 |

The SSTORE counter counts SSTORE opcodes with trace `gasCost >= 20000` (zero→nonzero), not net
slots, and does **not** count code a per-identity contract deploys (register #49; `MetricsCollector.js`).

### 1D — Read cost of document resolution (R3) vs history h (source: `scale.md` = L3 rows `h=*|R3_resolve_document`; register #51)

RPC calls / bytes at h = 1 · 10 · 50.

| Substrate | h=1 (RPC / B) | h=10 (RPC / B) | h=50 (RPC / B) | Read-path shape |
|---|---|---|---|---|
| ERC-1056 | 14 / 10,005 | 32 / 24,153 | 112 / 87,033 | grows in **calls** (event replay) |
| ERC-1056 (wrapper) | 6 / 9,404 | 15 / 18,203 | 55 / 57,323 | grows in calls |
| ERC-721 | 7 / 3,164 | 7 / 8,348 | 7 / 31,388 | flat calls, bytes grow |
| ERC-725 | 12 / 2,800 | 21 / 5,140 | 61 / 15,540 | grows in calls |
| ERC-735 | 3 / 13,774 | 3 / 44,398 | 3 / 180,558 | flat calls, **bytes grow fastest** |
| ERC-1155 | 3 / 908 | 3 / 908 | 3 / 908 | **O(1) flat** in both |
| ERC-725xy | 2 / 2,312 | 2 / 5,192 | 2 / 17,992 | flat calls, bytes grow |
| LSP8 | 3 / 2,380 | 3 / 5,260 | 3 / 18,060 | flat calls, bytes grow |
| ERC-4337 | 12 / 2,288 | 21 / 5,204 | 61 / 18,164 | grows in calls |
| CVIN-Combined | 9 / 8,962 | 27 / 23,102 | 107 / 85,978 | grows in calls |

### 1E — Nearest real-world ID system (Phase-2 placement) — **STUB**

Not part of the measured run of record. To be filled from `docs/idtx_core/p2/COMPARISON.md` §2
(the ten reference systems S1–S10: OIDC, SAML, LDAP/SCIM, eIDAS, mDL/ISO 18013-5, V2X/SCMS, X.509/OCSP,
etc.) and §4 ("where the thesis's on-chain SSI sits"). These are `[src]`/`[sec]` qualitative cells,
not M1-H measurements, and must not be reported as measured. Left as a stub per WP 5.1 scope.

---

## §2 — Findings from the measured data

Each finding states the numbers that support it; all from §1 cells above.

**F1 — The only native 12/12 substrate is not the cheapest.** ERC-4337 is the sole substrate that is
natively `Admitted` (Set A 12/12, Set B 5/5; A6), because it is the only identity that can also *act*
(`X1 execute`). Yet its lifetime gas is **2,221,290** (#35) — rank 5 of 10, **2.11×** the ERC-1056
baseline and **2.17×** the cheapest (ERC-1056 wrapper, 1,025,469). Native completeness and cost are
orthogonal: admission does not predict the frontier.

**F2 — ERC-1056's low state footprint is bought with history-dependent read cost.** ERC-1056 has the
lowest on-chain write footprint of all ten — **8** zero→nonzero SSTOREs over the lifecycle (#49), vs
92 (ERC-721), 149 (ERC-735). It keeps attributes in **events**, which no contract can directly read.
The cost reappears on the read path: R3 resolution grows in RPC calls with history, **14 → 32 → 112**
calls at h = 1/10/50 (#51), the steepest call-count growth of any substrate. CVIN-Combined inherits
the same event-replay shape (9 → 27 → 107). The footprint is not saved, it is **moved** from write-state
to read-path.

**F3 — ERC-735 is the worst on both state and log cost.** ERC-735 has the highest SSTORE footprint
(**149**, 18.63× baseline per `analysis_ratios.md`) *and* the highest log-bytes (**12,960**, #49), *and*
the fastest-growing read bytes (13,774 → 44,398 → **180,558** B at h = 1/10/50, #51), *and* the most
expensive lifetime gas (5,797,549†, #35). Its per-op U3 footprint alone is 13 SSTOREs / 1,024 log
bytes (#49) — the per-claim issuer-registry + sticky-revocation machinery (register #25 K-2).

**F4 — ERC-1155 is the only genuinely O(1) read path.** R3 stays **3 calls / 908 bytes flat** across
all h (#51) — it stores one credential-badge slot, no document to replay. It pays for this with the
narrowest coverage tier (Set A 8/12, Set B 4/5; A6: soulbound, holder cannot present, no delegates).

**F5 — CVIN-Combined on the fidelity-per-gas frontier.** From the Pareto/dominance table
(`analysis_pareto.md` = A3): on the two cost axes (lifetime gas, SSTOREs) CVIN-Combined is **dominated
by** ERC-1056, ERC-1056 (wrapper), ERC-1155, LSP8 and ERC-4337; on all six criteria it is **dominated
by ERC-4337** specifically. Its coverage is 11/12 Set A + 5/5 Set B (one short of ERC-4337's 12/12),
but ERC-4337 is both cheaper (2,221,290 vs 2,559,537, #35) and lower-footprint (37 vs 81 SSTOREs, #49),
so ERC-4337 Pareto-dominates CVIN-Combined. The hybrid's claim storage is the cost driver: lifecycle
event 3 (credential anchor) costs **294,157** vs ERC-1056's 33,918 (`lifecycle_gas.md`). Only ERC-1056
and ERC-1056 (wrapper) are on the frontier for *every* criterion set (A3 "Dominated by" = "—").

> **Reconciliation with SP-6 (must be stated — the claims are NOT contradictory but look it).** The SP-6
> side-paper calls CVIN-Combined "Pareto-optimal on the fidelity-per-gas frontier," citing *lowest total gas of any
> **5/5-fidelity credential backend*** (421,263 gas, from `gas_benchmark.json`/`mobi_vid_backends.json`, a
> **backend-selection** comparison among substrates that reach full credential fidelity). The F5 dominance here is over
> the **full 17-event identity lifecycle across all ten substrates**, where ERC-4337 — a 12/12 *account* that SP-6's
> credential-backend comparison does not include on the same axis — dominates. So: CVIN-Combined is on the frontier
> *among equal-fidelity credential backends* (SP-6's claim, a narrower candidate set and metric) **and** is
> full-lifecycle-dominated by ERC-4337 *across all substrates* (F5's claim). Both hold; the thesis must present them
> as answers to two different questions (best credential backend at 5/5 fidelity vs cheapest full identity substrate),
> not as a single "is CVIN-Combined optimal?" verdict. Ch 5 should carry this reconciliation verbatim so the apparent
> contradiction is pre-empted. **[Author check: confirm the 421,263 backend-comparison axis vs the full-lifecycle axis
> is the intended framing; if SP-6 means to claim full-lifecycle optimality, F5 refutes it and SP-6 needs revising.]**

---

## §3 — The ranking the basic set could not give

The basic set answers one question — admit or reject. On that question nine of ten substrates read
"no" and ERC-4337 reads "yes" (§1A), and the comparison stops. The catalogue (`BASIC_ID_SET_EXTENSION.md`
§2.2) adds measured cost and footprint so the admitted-and-near-admitted set can be **ranked**.

**Ranking on cost (lifetime gas, cheapest → most expensive; #35):**

1. ERC-1056 (wrapper) 1,025,469
2. ERC-1056 1,050,809
3. ERC-1155 1,261,575†
4. LSP8 1,508,413†
5. ERC-4337 2,221,290  ← the only native 12/12 sits mid-table
6. CVIN-Combined 2,559,537
7. ERC-721 2,706,685
8. ERC-725xy 2,956,507†
9. ERC-725 3,155,103
10. ERC-735 5,797,549†

**Ranking on footprint (zero→nonzero SSTOREs, lowest → highest; #49):**

1. ERC-1056 8
2. ERC-1056 (wrapper) 9
3. ERC-1155 21
4. ERC-4337 37
5. ERC-725xy 38
6. LSP8 42
7. CVIN-Combined 81
8. ERC-725 83
9. ERC-721 92
10. ERC-735 149

The two rankings do not coincide (ERC-721 is 7th on cost but 9th on footprint; ERC-4337 is 5th on
cost but 4th on footprint), which is the point: a single admit/reject verdict hides a two-dimensional
cost surface, and the admitted substrate (ERC-4337) is top of neither ranking.

---

## §4 — Honesty / caveats

1. **Automine single node, not a real network.** Every cell is tag **M1-H**: Hardhat in-process EVM,
   chain 31337, automine, N=30 (`MEASUREMENT_CONDITIONS.md` §1). Latency here is a local JSON-RPC hop,
   **not** public-network latency; the read-path columns (§1D) are RPC *call counts and bytes*, the
   lower bound of what a transport costs, not wall-clock ms on a WAN. No Sepolia (M2) figure exists.
2. **Gas is EVM gas, not dollars.** All gas cells are execution gas (receipt `gasUsed`), deterministic
   for fixed bytecode/calldata/pre-state; they carry no gas price and no fiat conversion.
3. **The pre-D51 freshness rows (#32 / #37) are NOT used here.** Those V2V freshness-k curves measure a
   different quantity (verifier cached/refresh latency) on a different condition, are host-dependent,
   and three of their claims held only under the D51 clock assumption. This matrix uses only the
   deterministic harness rows #35 / #49 / #51.
4. **`n/a` vs absent (per A6/A2).** A blank/`n/a` cell in the lifecycle and the "Set A/B missing" lists
   is a primitive the standard genuinely **lacks** (e.g. ERC-735/ERC-1155/ERC-725xy/LSP8 have no
   delegate primitive → U2/R4/D1 n/a; ERC-721/wrapper have no `revokeAttribute` → D2 n/a; only
   ERC-725xy and ERC-4337 have `execute` → X1 n/a elsewhere). It is **not** a missing measurement. The
   "excl. k n/a" lifetime totals (#35) omit exactly these events and are not directly comparable with
   full totals. Every non-admitted substrate is still fully measured; each gap is carried as a finding.
5. **No requested cell is "not in the run of record".** All coverage, lifetime-gas, SSTORE, log-byte
   and read-cost cells requested for §1 are present in the committed `latest/` tables. The only
   deliberately empty column is §1E (nearest real-world system), which is Phase-2 qualitative and
   stubbed by design, not a missing measurement.

### Cross-check: A6 coverage vs FUNCTION_MAP.md

Every `n/a` / "missing" entry in A6 (§1A) was checked against the n/a-by-design designations in
`FUNCTION_MAP.md` (F: add/revoke delegate; set/revoke attribute; execute; createPresentation;
issueCredential). **All agree — no disagreement found:**

- ERC-735, ERC-1155, ERC-725xy, LSP8 missing U2/R4/D1 ↔ FUNCTION_MAP "delegate n/a" (single key /
  no key manager / operators not implemented).
- ERC-1056 (wrapper) and ERC-721 missing D2 ↔ FUNCTION_MAP "D2 n/a — no revokeAttribute / append-only".
- X1 missing on all except ERC-725xy and ERC-4337 ↔ FUNCTION_MAP "execute … all others n/a"
  (ERC-725 basic's `execute` is a **stub**, correctly n/a in A6).
- P1 missing on ERC-721, ERC-1155, LSP8 ↔ FUNCTION_MAP "createPresentation n/a (holder has no write path)".
- V1 missing on ERC-735 and LSP8 ↔ FUNCTION_MAP "V1 n/a (issuer key = EOA / single authority)".
- ERC-4337 missing nothing ↔ FUNCTION_MAP "ERC-4337 execute … A6: only native 12/12".

---

_All cells assembled from the committed run of record `2026-10-23T00-49-12Z_1f4ace0` (commit `1f4ace0`).
Sources: `analysis_basic_set.md`, `analysis_capabilities.md`, `lifecycle_gas.md`, `lifecycle_totals.md`,
`scale.md`, `analysis_pareto.md`, `analysis_ratios.md` (all under
`1_blockchain-identity/results/metrics/latest/tables/`); register rows #35, #49, #51 of
`docs/MEASUREMENT_CONDITIONS.md`._
