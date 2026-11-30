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
| 3 | ERC-1155 | 1,261,575 | † excl. 2 n/a events (delegate-add #11, key-rotation #12 — no delegate / key-manager primitive) |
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

### 1E — Nearest real-world ID system (Phase-2 placement)

**Not part of the measured run of record.** Every cell here is a `[src]`/`[sec]` *qualitative* placement
against the ten Phase-2 reference systems of `docs/idtx_core/p2/COMPARISON.md` (S1 OAuth/OIDC, S2 SAML,
S3 X.509 PKI, S4 eIDAS/EUDI, S5 mDL, S6 V2X/SCMS, S7 SSI DID+VC, S8 ERC-3643/ONCHAINID, S9 WebAuthn/FIDO2,
S10 ledgerless SSI). **These are not M1-H measurements and must not be reported as measured.** Each substrate
is mapped to the Phase-2 system it most resembles in **identity architecture** — the trust locus, the place
identity state lives, and how a verifier reads it (COMPARISON §1's two-dimensional plane) — not by superficial
analogy. The evidence tag is that of the Phase-2 cell being matched to.

| Substrate | Nearest Phase-2 system | Shared identity-architecture property | Strength |
|---|---|---|---|
| ERC-1056 | **S7 SSI (DID+VC)** `[src]` | Event-sourced on-chain DID registry, key-is-identifier, document rebuilt by append-only log replay — **is** did:ethr | **identity** (not analogy) |
| ERC-1056 (wrapper) | **S7 SSI (DID+VC)** `[src]` | Same event-sourced DID method; a VIN→DID namespace index adds an eIDAS-style binding to an external legal identifier | strong |
| ERC-721 | **S5 mDL** `[src]` (breaks) | Issuer-minted credential bound to an owner, ownership = control — but **transferability has no Phase-2 counterpart** | **forced / breaks** |
| ERC-725 | **S8 ERC-3643/ONCHAINID** `[src]` | Contract-as-identity with purpose-scoped on-chain keys (MGMT/ACTION/CLAIM) — the ONCHAINID key-manager half | strong |
| ERC-735 | **S8 ERC-3643/ONCHAINID** `[src]` | Claim registry gated by a trusted-issuer set — ERC-735 **is** the ONCHAINID claim standard; off-chain twin is S3 X.509 | strong |
| ERC-1155 | **S5 mDL** `[src]` | Soulbound (non-transferable) issuer-signed credential badge, presented/checked as-is — a faithful device-credential fit | moderate |
| ERC-725xy | **S8 ERC-3643/ONCHAINID** `[src]` | ERC-725 contract-identity with a generic attribute store **and** native `execute` (ERC-725X) — the ONCHAINID account | strong |
| LSP8 | **S5 mDL** `[src]` (breaks) | Authority-written credential record bound to a token — but it is a **transferable** token-identity, same break as ERC-721 | **forced / breaks** |
| **ERC-4337** | **S7 SSI (DID+VC)** `[src]` | Self-sovereign account that both authenticates (`validateUserOp`) and acts (`execute`) natively — realizes S7's S9-key + S8-action combination | strong |
| CVIN-Combined | **S8 ERC-3643/ONCHAINID** `[src]` | S7 event-sourced base **plus** contract-readable claims gated by trusted issuers (`hasValidClaim`) — the ONCHAINID `isVerified` model | strong |

**Per-mapping justification (one paragraph each; tag is the matched Phase-2 cell's).**

- **ERC-1056 → S7 SSI (DID+VC).** This is not an analogy but an *identity*: COMPARISON §1 defines S7 as "`did:ethr`
  over ERC-1056." The shared architecture is the event-sourced DID registry — every key is an identifier, the DID
  document is reconstructed by replaying an append-only on-chain log (COMPARISON §2 `resolve` footnote 4; matrix §1D,
  read grows 14→32→112 calls in history). `[src: ERC-1056; DID Core 1.0; VC DM 2.0]`
- **ERC-1056 (wrapper) → S7 SSI (DID+VC).** The same registry/event-sourced DID method as pure ERC-1056, so the base
  placement is identical S7. The one architectural difference — the VIN→DID index (`getDIDFromVIN`, FUNCTION_MAP F:resolve)
  — binds the self-created identifier to a legally meaningful external identifier, a lean toward S4 eIDAS's "identifier
  bound to a proofed entity"; but trust still sits on the controlling key, so S7 is nearest. `[src: ERC-1056]`
- **ERC-721 → S5 mDL (the analogy breaks).** ERC-721 is issuer-minted (`mintVehicle`) and resolved by `ownerOf`, which
  looks like S5's authority-provisioned, holder-bound credential. **But its defining property — the identity token is a
  freely transferable bearer instrument (`transferFrom` = change of control) — has no counterpart anywhere in Phase-2:
  no real-world ID is transferable (you cannot sell your driving licence).** S5 is therefore only the *nearest* system,
  and the match is forced; the transferable-identity model is a genuine gap in the Phase-2 set. `[src: AAMVA v1.6 §2/§3.8]`
- **ERC-725 → S8 ERC-3643/ONCHAINID.** ONCHAINID is built on ERC-725 + ERC-735; ERC-725 is the key-manager half.
  The shared architecture is a contract-as-identity carrying purpose-scoped on-chain keys (MANAGEMENT/ACTION/CLAIM,
  FUNCTION_MAP F:delegate/F:attribute) — exactly S8's key model. `[src: ERC-3643 §Identity Registry; ERC-725 §ERC725X]`
- **ERC-735 → S8 ERC-3643/ONCHAINID.** ERC-735 *is* the ONCHAINID claim standard; S8 reads `addClaim` claims on-chain
  and gates on a Trusted Issuers Registry (`authorizeIssuer`, FUNCTION_MAP F:issueCredential). The shared property is a
  contract-readable claim registry with trusted-issuer attestation. Its off-chain twin is S3 X.509 (CA-signed attribute
  claims verified against a trust root), the pre-ledger original of "issue → verify → revoke." `[src: ERC-3643 §Trusted Issuers Registry; RFC 5280 §4.1]`
- **ERC-1155 → S5 mDL.** A soulbound (non-transferable) issuer-minted credential badge: the holder has no write or
  presentation path (P1 n/a, §1A), the credential is checked by a single `hasCredential` read (§1D, O(1) 3 calls / 908 B
  flat). This matches S5's issuer-signed, holder-bound, non-transferable device credential well — the non-transferability
  is the faithful part. It breaks only on richness: S5 supports holder-driven selective disclosure (`createPresentation`
  Native), which the badge cannot. `[src: AAMVA v1.6 §4.2 selective data release]`
- **ERC-725xy → S8 ERC-3643/ONCHAINID.** The same ERC-725/ONCHAINID lineage as ERC-725, distinguished by a working
  generic data store (`setData`) and a real `execute` (ERC-725X OPERATION_CALL, FUNCTION_MAP F:execute — Native here,
  a stub in plain ERC-725). S8's own `execute` cell is Composed over ERC-725X, so this is the direct standard match.
  `[src: ERC-725 §ERC725X execute]`
- **LSP8 → S5 mDL (the analogy breaks).** LSP8 attaches an authority-written per-token data record (`setDataForTokenId`,
  "authority-written only") to the identity, which resembles S5/eIDAS's authority-issued credential — indeed LSP8 is
  *more* centralized than SSI (the holder cannot self-assert). **But, like ERC-721, the identity lives in a transferable
  token (`transfer`), and that transferability has no Phase-2 counterpart.** Nearest = S5, forced on the same gap as ERC-721.
  `[src: AAMVA v1.6 §2/§3.8]`
- **ERC-4337 → S7 SSI (DID+VC).** ERC-4337 is the only substrate that is natively 12/12 (§1A) because it is the only
  identity that can also *act*: a self-sovereign account that both validates its own operations (`validateUserOp`) and
  executes (`execute`). Within Phase-2 only S7 has native `execute` (COMPARISON §2), and S7's own distinction (COMPARISON
  §4) is the combination of FIDO2-like self-created key control (S9) with on-chain action (S8) — which ERC-4337 realizes
  most fully. The pluggable-validation architecture (signature scheme decoupled from a fixed EOA) echoes S9/WebAuthn's
  programmable authenticator, but S9 cannot act, so S7 is the nearest whole-system match. `[src: ERC-4337/725x execute; WebAuthn §4]`
- **CVIN-Combined → S8 ERC-3643/ONCHAINID.** The thesis hybrid carries an S7 event-sourced base (it inherits ERC-1056's
  event-replay read shape, §1D 9→27→107 calls) *plus* the one architectural feature that distinguishes S8 from S7:
  **contract-readable claims gated by trusted issuers** (`hasValidClaim`, FUNCTION_MAP F:verifyCredential) — precisely S8's
  `isVerified` ONCHAINID model, and the capability COMPARISON §2 note AR-1 names as the one place S8 out-capabilities the
  thesis's own ERC-1056 base. `[src: ERC-3643 isVerified]`

**Honest summary — strong vs forced, and the one real gap.**
- **Strong (architecture shared, not merely analogous):** ERC-1056 and ERC-1056 (wrapper) → **S7** (ERC-1056 *is* S7's
  definition); the ERC-725 / ERC-735 / ERC-725xy / CVIN-Combined cluster → **S8** (this is the ONCHAINID lineage —
  ERC-725 keys + ERC-735 claims = ONCHAINID, so the cluster genuinely lands on S8, not by coincidence); ERC-4337 → **S7**
  (native-executing self-sovereign account); ERC-1155 → **S5** (non-transferable issuer credential, a clean fit).
- **Forced / the analogy breaks:** **ERC-721 and LSP8**. Both are *transferable token-identities*, and **no Phase-2
  system models a transferable identity** — real-world IDs are never bearer instruments you can hand to another party.
  S5 is only their nearest neighbour (issuer-provisioned holder credential); the transfer semantics are a true gap in the
  reference set, flagged honestly rather than papered over. (This is the matrix's counterpart to COMPARISON §2's own
  finding that `createPresentation` has *no* native ERC — here it is the reverse: a native EVM primitive, token transfer,
  with no identity-world analogue.)
- **No substrate is left unplaceable**, but the two token-identities (ERC-721, LSP8) have **no good analogue** on their
  defining property and are placed only approximately; every other substrate has a genuine architectural home.

**What the cross-domain mapping buys.** The quantitative-proxy reading holds **only for the two Phase-2 systems whose
architecture *is* the EVM substrate** — S7 SSI (`did:ethr` = ERC-1056) and S8 ERC-3643/ONCHAINID (ERC-725 keys + ERC-735
claims). For those two, each measured EVM profile (§1A–1D) is a genuine **quantitative proxy for "what this identity
architecture costs on-chain,"** because the architecture and the measured substrate are the same object. The event-sourced
SSI point (S7) is priced by ERC-1056 — the cheapest substrate at ~1.05M lifetime gas (§1B) and lowest footprint at 8 SSTOREs
(§1C) — so "did:ethr-style self-sovereign identity on an EVM" has a measured floor. The contract-readable trusted-issuer claim
architecture (S8/ONCHAINID) is priced by the ERC-725/735/CVIN cluster, where ERC-735's claim machinery is the single most
expensive substrate (5.80M gas, 149 SSTOREs, §1B/§1C) — so the mapping quantifies the on-chain premium of contract-readable
claims over event-sourced attributes. **For the off-ledger systems the mapping does NOT price the architecture.** S5 mDL and
S6 V2X/SCMS are off-ledger, zero-gas PKI systems; where a substrate (ERC-1155 → S5) merely resembles their credential *pattern*,
the measured gas (e.g. ERC-1155's genuinely O(1) read path, 3 calls / 908 B flat, §1D) prices **an EVM re-implementation of a
superficially similar pattern**, not the real S5/S6 architecture, which carries no gas of any kind. **Caveat (ties to COMPARISON
§3 T5):** even for S7/S8 these numbers price the *on-chain EVM realization*, not any system's total cost — S4 eIDAS, S5 mDL and
S6 V2X run off-ledger with no gas at all, paying instead in amortized PKI/infrastructure capital. The mapping therefore reads
strictly as: *for an EVM-native architecture (S7/S8), this is its measured on-chain gas/footprint/read cost; for an off-ledger
one (S5/S6), this is only what a superficially similar EVM pattern would cost* — a marginal-cost proxy, per T5's two-cost-view
caveat, never a total-cost-of-ownership claim about the Phase-2 system itself, and never a TCO claim about an off-ledger system.

---

## §2 — Findings from the measured data

Each finding states the numbers that support it; all from §1 cells above.

**F1 — The only native 12/12 substrate is not the cheapest.** ERC-4337 is the sole substrate that is
natively `Admitted` (Set A 12/12, Set B 5/5; A6), because it is the only identity that can also *act*
(`X1 execute`). Yet its lifetime gas is **2,221,290** (#35) — and **at least two full-lifecycle substrates
(both ERC-1056 variants, full 17-event totals with no † exclusion) are cheaper** than the sole native 12/12:
ERC-1056 wrapper at 1,025,469 and ERC-1056 at 1,050,809, i.e. **2.17×** and **2.11×** below ERC-4337. (It
sits at **rank 5 of 10** overall, but ranks 3–4 above it — ERC-1155 1,261,575†, LSP8 1,508,413† — are
**†-partial totals** that omit n/a-by-design events and are *not directly comparable* with full totals, so
the headline deliberately leans on the two full-total variants, not on rank 5.) Native completeness and cost are
orthogonal: admission does not predict the frontier. (Figure P5-1 plots this as coverage/17 vs gas; that
y-axis is **native function-set coverage** — an n/a-by-design op counts as not-covered, so the coverage
axis is not an apples-to-apples completeness ranking the way the gas axis, with its † n/a flags, is; see §4
caveat 4 and FIGURES_P5 P5-1.)

**F2 — ERC-1056's low state footprint is bought with history-dependent read cost.** ERC-1056 has the
lowest on-chain write footprint of all ten — **8** zero→nonzero SSTOREs over the lifecycle (#49), vs
92 (ERC-721), 149 (ERC-735). It keeps attributes in **events**, which no contract can directly read.
The cost reappears on the read path: R3 resolution grows in RPC calls with history, **14 → 32 → 112**
calls at h = 1/10/50 (#51) — the **highest absolute read-call count**, tied in absolute call growth
(Δ98) with CVIN-Combined, which inherits the same event-replay shape (9 → 27 → 107, also Δ98; multiplicatively
8.0× for ERC-1056 vs 11.9× for CVIN). The footprint is not saved, it is **moved** from write-state
to read-path.

**F3 — ERC-735 is the worst on both state and log cost.** ERC-735 has the highest SSTORE footprint
(**149**, 18.63× baseline per `analysis_ratios.md`) *and* the highest log-bytes (**12,960**, #49), *and*
the fastest-growing read bytes (13,774 → 44,398 → **180,558** B at h = 1/10/50, #51), *and* the most
expensive lifetime gas (5,797,549†, #35). Its per-op U3 footprint alone is 12 zero→nonzero SSTOREs
(13 SSTORE opcodes executed) / 1,024 log bytes (#49) — the per-claim issuer-registry + sticky-revocation
machinery (register #25 K-2).

**F4 — ERC-1155 is the only genuinely O(1) read path.** R3 stays **3 calls / 908 bytes flat** across
all h (#51) — it stores one credential-badge slot, no document to replay. It pays for this with the
narrowest coverage tier (Set A 8/12, Set B 4/5; A6: soulbound, holder cannot present, no delegates).

**F5 — CVIN-Combined on the fidelity-per-gas frontier.** From the Pareto/dominance table
(`analysis_pareto.md` = A3): on the two cost axes (lifetime gas, SSTOREs) CVIN-Combined is **dominated
by** ERC-1056, ERC-1056 (wrapper), ERC-1155, LSP8 and ERC-4337. **ERC-4337 dominates CVIN-Combined
even after dropping the R3-median-ms axis** that §4 caveat 1 disavows (it is a local JSON-RPC hop, not
network latency): on each of the five remaining criteria ERC-4337 is at least as good and strictly
better on four — cheaper (2,221,290 vs 2,559,537 gas, #35), lower-footprint (37 vs 81 SSTOREs, #49),
fewer h=50 read calls (61 vs 107, #51) and more core ops (18 vs 17, A3), tying only on the O(1)
on-chain credential check (both yes). The dominance therefore does not rest on the disavowed ms axis.
Its coverage is 11/12 Set A + 5/5 Set B (one short of ERC-4337's 12/12), yet ERC-4337 is both cheaper
and lower-footprint, so ERC-4337 Pareto-dominates CVIN-Combined. The hybrid's claim storage is the cost
driver: lifecycle event 3 (credential anchor) costs **294,157** vs ERC-1056's 33,918 (`lifecycle_gas.md`).
Only ERC-1056 and ERC-1056 (wrapper) are on the frontier for *every* criterion set (A3 "Dominated by" = "—").
(Note on two coverage counts: A3's "Core ops supported" uses an **18-op** denominator — 18 for ERC-1056/ERC-4337 —
whereas Figure P5-1's coverage/17 gives ERC-4337 17/17 and ERC-1056 16/17. The two differ only by the **extension
ops (R2/U4/U5)**, which A3 counts and the basic Set A+B /17 does not; they move in the same direction for every
substrate, so this is a denominator difference, not a contradiction.)

> **Reconciliation with SP-6 (demonstrated, not asserted — examiner M1).** The SP-6 side-paper calls CVIN-Combined
> "Pareto-optimal on the fidelity-per-gas frontier," meaning *lowest total gas of any **5/5-fidelity MOBI-VID credential
> backend***. That candidate set is verifiable at source (`4_comparison-framework/results/mobi_vid_backends.json`,
> commit `ddb9b05`): the backends that reach **fidelity 5/5** are **ERC-735 (885,808 gas)**, **CVIN-Combined
> (423,352)**, and **MOBI-VID-V2 (828,477)** — summed over the three measured credential ops (birth / lifecycle /
> third-party attestation). Among those three, **CVIN-Combined is the cheapest 5/5 backend** (423,352 < 828,477 <
> 885,808), which is exactly SP-6's claim. The 3/5 backends (ERC-1056 148,373, ERC-1155 250,891) are cheaper but do
> **not** reach 5/5 fidelity, so they do not refute it. **Crucially, ERC-4337 is NOT in this candidate set at all** —
> the sweep (`scripts/mobi_vid_backend_sweep.js`) realises the MOBI-VID credential lifecycle on credential substrates;
> ERC-4337 is a full account, not a credential-backend realisation, so it cannot be "a cheaper equal-fidelity backend."
> SP-6's optimality therefore stands on its own axis. (Note: SP-6's quoted figures `421,263 / 798,621 / 870,577` are
> from an earlier run; the current run of record gives `423,352 / 828,477 / 885,808` — same ordering, same conclusion,
> a run-version difference Ch 5 should cite to the current numbers.)
>
> The **F5** dominance is a different question: the **full 17-event identity lifecycle across all ten substrates**,
> where the 12/12 ERC-4337 account dominates CVIN-Combined. Both hold, as answers to two different questions — *best
> credential backend at 5/5 fidelity* (SP-6, candidate set {ERC-735, CVIN-Combined, MOBI-VID-V2}) vs *cheapest full
> identity substrate* (F5, all ten). Ch 5 should carry both verbatim. **The earlier `[Author check]` is resolved: SP-6
> claims backend-axis optimality, which the data confirms; it does not claim full-lifecycle optimality, so F5 does not
> refute it.**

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
5. ERC-4337 2,221,290  ← the only native 12/12; rank 5 (ranks 3–4 are †-partial totals, so the robust statement is that both full-total ERC-1056 variants at ranks 1–2 are cheaper)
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
   and read-cost cells requested for §1 are present in the committed `latest/` tables. The one
   non-measured column, §1E (nearest real-world system), is now filled — but every cell there is an
   explicitly `[src]`/`[sec]` **Phase-2 qualitative placement**, not an M1-H measurement, and is marked
   as such; it adds no measured value and must never be reported as one.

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
