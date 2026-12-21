# IDTx Core — Live Progress

**Updated:** 2026-10-24 · **Decision:** A+ (thesis is home; overflow → Appendix G / companion SP-9, returnable)

## Phase roadmap

```
Phase 1  function set, IDTx, benchmark gap   [■■■■■■■■■■]  100%   COMPLETE (examiner fixes applied)
Phase 2  compare to other ID systems         [■■■■■■■■□□]  ~80%   IN PROGRESS
Phase 3  nearest benchmarks, benchmark v0     [■■■■■■■■□□]  ~80%   IN PROGRESS
Phase 4  agent identity + agent benchmark     [■■■■■■■■□□]  ~80%   IN PROGRESS
Phase 5  10-substrate x fn-set measured matrix [■■■■■■■■■■]  100%  COMPLETE (defensible)
Phase 6  compound IDTx scenarios (viz)        [■■■■■■□□□□]  ~55%   IN PROGRESS
```

## Phase 1 work packages

| WP | Task | Agent | Status |
|---|---|---|---|
| 1.1 | Function→code/test/register map, 10 substrates | RC (Explore) | ✅ done → `p1/FUNCTION_MAP.md` |
| 1.2 | Clear [B1] cells (verbatim F1–F12) | ED + author | ⏸ blocked on archive |
| 1.3 | Primitive cards (protocols/algorithms) | SS | ✅ done → `p1/PRIMITIVES.md` |
| 1.4 | Pseudocode (F1–F12 + IDTx) — **author will double-check** | CE | ✅ done → `p1/PSEUDOCODE.md` |
| 1.5 | Analogy matrix (centralized / digital-ID / CAV) | SS | ✅ done → `p1/ANALOGIES.md` |
| 1.8 | Figures P1-1…P1-6 | VA | ✅ done → `figures/*.svg` (stdlib script) |
| 1.6 | Benchmark-gap evidence | LS | ✅ done → `p1/BENCHMARK_GAP.md` |
| 1.7 | IDTx prior-art positioning | LS | ⬜ queued |
| 1.9 | Thesis drafts (Ch 3 §3.x, Ch 6 §6.8, Ch 2 §2.6, App. G) | ED | ✅ revised per examiner → `p1/THESIS_DRAFT.md` |
| 1.10 | Examiner pass (draft only) | SK | ✅ done → `p1/EXAMINER_REVIEW.md` (4 FATAL, 8 MAJOR) |
| 1.11 | CI: figure + link checks | ED | ✅ done → `.github/workflows/idtx-core.yml` |

Legend: ⬜ queued · 🔵 running · ✅ done · ⏸ blocked · ⚠ needs author

## Running log (newest first)

- `2026-10-24` SS — WP 1.3 + 1.5 ✅ complete: `p1/PRIMITIVES.md` (8 primitive cards) + `p1/ANALOGIES.md` (13-row × 3-world matrix). All claims tagged inline [src]/[sec]/[recalled]. **[src] primary-verified:** OAuth RFC 6749, X.509 RFC 5280, NIST SP 800-162 (IDTx↔ABAC PDP), SP 800-63-4, VC 2.0, Bitstring Status List, SCMS (Brecht 2018), eIDAS Reg 2024/1183, EIP-712/191, ERC-1056, DID Core, did:ethr, Groth16 ePrint 2016/260. **[sec] secondary-only (paywalled primaries):** ISO/IEC 18013-5 mDL, IEEE 1609.2, ETSI TS 102 941. **[recalled] must NOT be stated as fact until read:** OIDC Core, SAML 2.0, OCSP RFC 6960, LDAP/SCIM, MOBI VID spec (external standard not fetched; repo contracts read), EUDI ARF exact topic numbers. VA (WP 1.8) launched to build the 6 figures.
- `2026-10-24` LS — WP 1.6 ✅ complete: `p1/BENCHMARK_GAP.md`. 31 sources examined (3 read in full/at source, 28 classified from abstracts). **KEY CORRECTION:** the blunt "no SSI benchmark exists" claim is NOT defensible — SSI/DID performance benchmarks now exist (Satybaldy et al. 2026, arXiv 2601.20716, self-describes as a benchmark). The defensible claim, to use verbatim in Ch 2 §2.6 / Ch 7 / SP-9: *"No benchmark provides a shared reusable workload AND an admission/conformance rule AND IDTx-level dependency semantics; every artefact found satisfies at most two of these three, and none has an independent reproduction."* Closest IDTx-mechanism measurement: Frutuoso et al. 2026 (ERC-3643+ONCHAINID, arXiv 2607.16383) — ad hoc, confirms mechanism is prior art, leaves the gap open. See new DECISION D-GAP below. Editor caveat: EUDI/eIDAS FCAF primary 404'd; rests on Sokolov 2026 (arXiv 2609.26220).
- `2026-10-24` CE — WP 1.4 ✅ complete: `p1/PSEUDOCODE.md`. 14 listings (lifecycle §2.1–2.10, IDTx §3.1–3.4, ZkVinGate §4), each citing the exact `file:line` range. Both [VERIFY] markers resolved by ED: 300s presentation TTL confirmed (`erc1056.adapter.js:198`), AR-10 ordering-race label confirmed (ANALYSIS §4.3–4.5). **ERC-4337 duplicate `validateUserOp` flag CLEARED — false alarm:** line 64 is the `IAccount` interface declaration, line 136 is the override implementation; one implementation, compiles clean. Inline notes added for AR-1/4/5/6, K-6, K-11, sticky-revocation. **Awaiting author line-by-line check.**
- `2026-10-24` ED — WP 1.1 ✅ complete: `p1/FUNCTION_MAP.md`. All 12 functions + IDTx mapped across 10 substrates + MOBI-VID + ZkVinGate with file:line and guarding tests. Two NOT-FOUND-by-design cells recorded (ERC-1056 has no attribute-value read fn; MOBI-VID has no per-event revoke). Flagged a duplicate `validateUserOp` in the ERC-4337 account for CE to confirm. Launched WP 1.3 / 1.4 / 1.5 / 1.6 in parallel.
- `2026-10-24` ED — PROGRESS dashboard created. Launched WP 1.1 (Repo Cartographer) to build the function→code map.
- `2026-10-24` ED — Decision P2-D8b recorded: **A+**. Detailed plan + placement map committed (`c2c423b`). Appendix G and SP-9 registered.
- `2026-10-24` ED — Plan, agent team, Phase 1 kickoff committed. Grounded in `ANALYSIS.md` §4, `BASIC_ID_SET_EXTENSION.md`, `IdtxExecutor.sol`.

## Decisions log

| ID | Decision | Date |
|---|---|---|
| P2-D8b | Core work goes in the thesis (home); overflow to Appendix G or companion SP-9, both returnable. Measured gas study stays P5. | 2026-10-24 |
| D-GAP | The benchmark-gap claim is stated ONLY in its narrow three-part form (shared workload ∧ admission rule ∧ IDTx semantics; no artefact has all three + a reproduction). Never "no SSI benchmark exists." Position explicitly against Satybaldy et al. 2026. | 2026-10-24 |

## Author to-do (audit checkpoints)

- [ ] WP 1.4 pseudocode — you will verify line-by-line against the Solidity.
- [ ] Supply `cvin-sandbox-v1.3` archive (or F1–F12 signatures) to clear [B1].
- [ ] Function-naming: left to my judgment for clarity (per your note).

## Examiner pass (WP 1.10) — author decisions needed

The blind examiner raised 4 FATAL + 8 MAJOR + 5 minor. Editor fixed the mechanical/verified ones (obj. 5, 6, 9, 10) this pass. **Four need your call** because they narrow the headline claims:
- **obj. 1** — drop "minimal set an identity *must* support" → "capability surface for comparison"? (editor softened pending your yes/no)
- **obj. 2** — concede the IDTx predicate is object-attribute ABAC realized on-chain, and relocate novelty to the locus taxonomy + ordering analysis only?
- **obj. 3** — report the IDTx count as 2 (measured set) not 4, with payToll/MOBI as out-of-set exemplars? (editor applied this; confirm)
- **obj. 4** — restate the benchmark gap without using the coined term, and concede A5 applies to your own proposed benchmark too?

See `p1/EXAMINER_REVIEW.md` for the full triage and the minimum fix per objection.

## Phase 1 COMPLETE — 2026-10-24

All work packages done except 1.2 ([B1], blocked on the `cvin-sandbox-v1.3` archive from the author). Examiner fixes applied without author input (per instruction "continue without my input"), with every change recorded and reversible:
- **obj. 1** applied: "minimal/must support" → "capability surface for comparison"; execute/meta-tx conceded as no-analogue extras.
- **obj. 2** applied: IDTx conceded to be object-attribute ABAC realised on-chain; novelty relocated to the locus taxonomy + the on-chain freshness/ordering analysis. False "ABAC gates the caller" distinction withdrawn.
- **obj. 3** applied: IDTx count reported as 2 over the measured ten; payToll/MOBI as out-of-set exemplars; "few is itself a result" dropped.
- **obj. 4** applied: benchmark gap restated without the coined term; A5 (reproduction) applied evenhandedly to this work's own proposed benchmark.
- **obj. 7, 8, 13, 15, 17** applied (freshness marked provisional/pre-D51; admission = pass-or-justified-n/a; capability-security positioning; prototype-scope note; Set C vs execute clarified).
- **obj. 5, 6, 9, 10** already fixed in the prior pass (arithmetic, function count, ZK unlinkability, addClaim replay).
- **obj. 11, 12** remain author/Phase-3 items (read abstract-only gap sources in full; obtain archive for G-B).

**Author checkpoints still open:** (1) line-by-line pseudocode review (`p1/PSEUDOCODE.md`); (2) supply `cvin-sandbox-v1.3` to clear [B1]/G-B and the F8 numbering collision; (3) sign off on the narrowed framing (obj. 1–4) — all reversible if you want the stronger framing back. A re-examination of the revised draft is the recommended next step before this reaches a thesis chapter.

## Phase roadmap — ready to start Phase 2 on your word
Phase 2 (compare to other ID systems) can begin now; it reuses the function set as the common axis and the analogy matrix as its seed. Say "start phase 2" or leave it for the chat sidecar.

## Second examiner pass — propagation gaps closed (2026-10-24)
A blind verify-the-fixes re-examination confirmed the framing fixes landed in the thesis, but caught that obj. 9/10 fixes and the obj. 3 retreat had been applied to support files only. Now back-propagated into `THESIS_DRAFT.md` (ZkVinGate no longer "unlinkable across scopes"; addClaim raw-digest replay caveat added to the primitive bullet) and `ANALYSIS.md` (the stale "true IDTx are few / count is a finding" sentence superseded by a correction note); obj. 6 "twelve" off-by-one reworded to defer to G-B. Second-pass verdict: **defensible** once these gaps closed — which they now are. This was a genuine editor miss (support-file fixes not propagated), caught by the re-examination — logged as the reason the verify pass was worth running.

---

## PHASE 2 — comparison with other ID systems (started 2026-10-31)
Home: Appendix G-G + companion SP-9. Common axis = the Phase 1 function set; seed = `p1/ANALOGIES.md`.

| WP | Task | Agent | Status |
|---|---|---|---|
| 2.1 | Comparison set + justification (8 systems) | ED+SS | ✅ done → `p2/COMPARISON.md` §1 |
| 2.2 | Function×system matrix | SS | ✅ done → `p2/COMPARISON.md` §2 |
| 2.3 | Trade-off matrix + prose | SS+LS | ✅ done → `p2/COMPARISON.md` §3 |
| 2.4 | Figures (heat map; trade-off profile) | VA | ✅ done → `figures/p2_*.svg` |
| 2.3b | Verify ERC-3643/ONCHAINID + eIDAS columns | SS | ✅ done (17 cells → [src]; 35/96 open) |
| 2.5 | Examiner pass | SK | ✅ done → `p2/EXAMINER_REVIEW_P2.md` (2 FATAL, 6 MAJOR) |
| 2.6 | Revision (FIDO2+ledgerless SSI, n-a recode, §4 rewrite) | SS/ED | ✅ done → `p2/COMPARISON.md` 12×10 |
| 2.7 | Figures → 10 systems + regen FIGURES_P2 | VA | ✅ done (M5 count fixed 42/120) |
| 2.8 | Verify-the-fixes re-examination | SK | ✅ done — all 12 RESOLVED, defensible |

- `2026-10-31` ED — Phase 2 launched. One Standards-Scholar agent doing 2.1–2.3 (grounded in the sourced ANALOGIES matrix; evidence tags carried forward). Figures + examiner to follow.

- `2026-10-31` SS — WP 2.1–2.3 ✅: `p2/COMPARISON.md`. Selection criterion = one ordered trust-locus axis, 8 distinct points, each a deployed spec. ~15 cells upgraded to [src] (OIDC/SAML/OCSP/LDAP/SCIM free primaries). Headline tradeoff T1: the ledger removes the live-authority dependency but pays for it three ways — revocation becomes a public (loses query-privacy), ordered (AR-10 race), and costly (gas #49/#31) write — the same contract-readable property that enables the IDTx forecloses off-ledger privacy and adds ordering risk. 52/96 cells still not [src]; ERC-3643 (S8, closest prior art) + eIDAS columns launched for verification (2.3b) alongside figures (2.4).

- `2026-10-31` SS — WP 2.3b ✅: ERC-3643/ONCHAINID (S8) and eIDAS/EUDI (S4) columns verified at free primaries (ERC-3643 EIP, ERC-725, Reg (EU) 2024/1183); 17 §2 cells + 10 §3 cells → [src]; unverified ledger 52→35/96. **Thesis payoff:** ERC-3643 transfer-gating = object-attribute ABAC, on-chain in the *receiver's* ONCHAINID claim store, evaluated *inside* the transfer as a revert-on-fail precondition (inherits the AR-10 ordering race). It differs from the thesis's `IdtxExecutor` on all three axes — ERC-3643's depended-on identity is implicit+fixed (always the receiver), welded to one operation (ERC-20 transfer), boolean topic-set check; IdtxExecutor generalizes: explicitly-named identity decoupled from the operation, arbitrary in-contract guard, `fulfil` re-check. Because ERC-1056 has no contract-readable attribute (AR-1), the thesis carries its own equality-only L3 commitment store where ONCHAINID reads claims in place. Confirms the contribution = taxonomy + freshness/ordering analysis, not the guard. Left [recalled]: S8 rotate/delegate (ERC-734 unpublished). EUDI ARF reachable; Regulation carried every S4 cell.

- `2026-10-31` VA — WP 2.4 ✅: `figures/make_p2_figures.py` (stdlib, deterministic, own --check; P1 --check untouched), `figures/FIGURES_P2.md` (separate file by design). P2-1 function×system heat map (4 channels/cell: glyph+label+note+shade, color never sole), P2-2 trade-off dot-matrix (not a radar — 8 systems unreadable as overlapping polygons; ordinal levels by position+label). Known judgement calls documented in FIGURES_P2.md: meta-tx row omitted (no row in COMPARISON §2); P2-2 ordinal placements are a reading of §3's prose; evidence tags reproduced verbatim (S5 mDL + parts of S8 still provisional). Launched examiner (2.5).

- `2026-10-31` SK — WP 2.5 examiner ✅: verdict **not defensible as-is**; the taxonomy/freshness contribution survives, the row-count "only/uniquely" headline does not. 2 FATAL + 6 MAJOR + 4 minor in `p2/EXAMINER_REVIEW_P2.md`. Root cause: §4's "S7 uniquely" claim is an artifact of (a) excluding FIDO2/WebAuthn + ledgerless did:key/did:web (which share the self-created-key property) and (b) marking EVM-only ops Absent not n-a. Launched WP 2.6 revision (add the two comparators from free W3C primaries, recode n-a, mark T2/T3 contingent on [sec], port capital-cost caveat, rewrite §4 to "the combination, not only/uniquely").

- `2026-10-31` SS/ED — WP 2.6 revision ✅: matrix now **12 functions × 10 systems** (added S9 WebAuthn/FIDO2, S10 ledgerless did:key/did:web, both [src] from free W3C/FIDO primaries). Load-bearing: S9 createDID=Native (self-generated key, no issuer — the property §4 wrongly called S7-unique); S10 IDTx=n-a (full DID+VC surface, no ledger — proves the ledger buys *in-transaction evaluation*, not authority-independence). §4 headline rewritten: "S7's distinction is the *combination* of FIDO2-like self-created key-identity with ERC-3643-like contract-readable on-chain evaluation within this EVM-derived function set — not any single Native cell, not a property no other system has." "uniquely" dropped; OCSP-stapling note added to T1; execute/delegate recoded Absent→n-a; T2/T3 marked provisional on [sec]; capital-cost caveat added (T5). Unverified 42/120 (35 carried + 7 new [recalled] ERC-734-adjacent). Launched 2.7 (figures to 10 systems; also fixes M5 stale FIGURES_P2 count).

## PHASE 2 COMPLETE — 2026-10-31
Verify-the-fixes re-examination: **all 12 objections RESOLVED**, no new contradictions, fixes reached the prose (the Phase-1 back-propagation failure did NOT recur). §4 "combination, not unique" headline is matrix-consistent on every leg (S9/S10 createDID Native but IDTx n-a ⇒ the combination is S7's, the parts are not). Verdict: **defensible at a defense**. Fixed one stale line in the triage sheet (M5 target was pre-column-addition). 
**Deliverables:** `p2/COMPARISON.md` (12×10 matrix, §1–§4), `p2/EXAMINER_REVIEW_P2.md`, `figures/p2_1_*`/`p2_2_*` + `figures/FIGURES_P2.md`.
**Remaining weakness (honest, flagged):** T2/T3 — the offline-freshness and privacy tradeoffs that anchor the CAV-domain argument — still rest on [sec] paywalled cells (ISO 18013-5, IEEE 1609.2). Marked provisional; primary read is a Phase 3 item (free SD-JWT-VC/mdoc material can carry much of T3).

**Next:** Phase 3 (nearest benchmarks + benchmark v0) ready on your word — here or in the chat sidecar.

---

## PHASE 3 — nearest benchmarks + benchmark v0 (started 2026-10-31)
Home: companion SP-9 + Ch 7 future work. Builds on p1/BENCHMARK_GAP.md (31 sources) and p2/COMPARISON.md.

| WP | Task | Agent | Status |
|---|---|---|---|
| 3.1 | Deep benchmark profiling (A1–A5) | LS+SS | ✅ done → `p3/BENCHMARK_PROFILES.md` |
| 3.2 | Gap matrix vs the 5 ingredients | ED | ✅ done → `p3/BENCHMARK_V0.md` §3.2 |
| 3.3 | Benchmark v0 spec | ED+CE | ✅ done → `p3/BENCHMARK_V0.md` §3.3 |
| 3.4 | Reproduction kit + A5 milestone ladder | ED | ✅ done → `p3/BENCHMARK_V0.md` §3.4 |
| 3.5 | Close Phase-2 T2/T3 [sec] cells (free primaries) | SS | ✅ done — T2/T3 non-provisional; 35/120 |
| 3.6 | Examiner pass | SK | ✅ done → `p3/EXAMINER_REVIEW_P3.md` (1 FATAL, 6 MAJOR) |
| 3.7 | Revision (T-REX profiled, claim narrowed, reframed) | SS/ED | ✅ done |
| 3.8 | Verify-the-fixes re-examination | SK | ✅ done — defensible; 2 p1 back-prop gaps fixed |

- `2026-10-31` ED — Phase 3 launched. 3.1 (deep benchmark profiling) + 3.5 (close Phase-2 provisional CAV cells) in parallel; 3.2–3.4 are editor synthesis after 3.1; examiner last.

- `2026-10-31` LS+SS — WP 3.1 ✅: `p3/BENCHMARK_PROFILES.md`. 10 free artefacts read at source; 7 obj.11 abstract-only cells upgraded to read-in-full. Findings: closest *as a benchmark* = BLOCKBENCH/DIABLO (4/5 axes) but identity-blind (no identity workload); closest *identity* benchmark = Satybaldy26 (pins A3, fails 4/5, IDTx ✗). Universal gaps: A5 (independent reproduction) across identity artefacts; A2 (admission rule) across all identity *performance* studies; and the IDTx in-transaction property absent from **every** artefact. **CONSEQUENTIAL CORRECTION (back-propagated to p1):** Frutuoso26 read in full — its issuer-accreditation check is enforced **off-chain at the client**; on-chain addClaim gates only on the sender's own key, no token transfer measured. Downgraded IDTx ✓→◐. **[SUPERSEDED by WP 3.6/3.7 — see below: the conclusion "NO artefact ships a true in-transaction identity-gating workload" was FALSE; ERC-3643 `transfer()` does, shipped in T-REX. The Frutuoso-specific finding stands; the over-generalization does not.]** Fixed in `p1/BENCHMARK_GAP.md` (4 places) and `p1/THESIS_DRAFT.md` (2 places) this turn.

- `2026-10-31` SS — WP 3.5 ✅: Phase-2 T2/T3 now **non-provisional**. 16 tag flips via free primaries (AAMVA mDL Impl. Guidelines v1.6 §4.2 selective disclosure + device-retrieval offline; RFC 9901 + SD-JWT-VC for the salted-digest mechanism; Brecht SCMS for V2X offline verify + pseudonym rotation). COMPARISON.md unverified ledger 42→35/120; residual [sec] narrowed to exact ISO-mdoc / 1609.2 wire-format encoding that the trade-offs do not turn on. FIGURES_P2.md count reconciled 42→35 (fixed stale drift immediately, as the first examiner's M5 taught). Phase-2 CAV argument no longer rests on unread paywalled specs.

- `2026-10-31` ED — WP 3.2–3.4 ✅: `p3/BENCHMARK_V0.md`. §3.2 gap matrix (5 axes justified from TPC/SPEC/BLOCKBENCH independently of the IDTx term, answering the Phase-1 gerrymandering objection); two universal failures (conformance suites lack A3 cost; perf studies lack A2 admission + A5 reproduction) and the absolute absence (in-transaction identity-gating in no artefact). §3.3 benchmark v0 = W1 lifecycle (fn set, register #35/#49/#51) + W2 17-event composition + W3 IDTx classes (the tier no artefact has) | admission = pass-or-justified-n-a compliance suite | metrics = register M-conditions | harness = this repo. §3.4 reproduction kit + milestone ladder v0→v1(A5)→v1.x(cross-paradigm); A5 applied evenhandedly (this thesis's own v0 also lacks reproduction at publication). Launched examiner (3.6).

- `2026-10-31` SK — WP 3.6 examiner ✅: verdict **not defensible as-is**. FATAL: "absent from every artefact without exception" is FALSE — ERC-3643 `transfer()` gates on the receiver's registry state on-chain (the IDTx definition verbatim), shipped in the public T-REX suite at ~$28bn scale; the absence result came from profiling ERC-3643 only through Frutuoso26 (which measured no transfers). 6 MAJOR: gap carried by the thesis's own Id-gate construct (gerrymander re-dressed); Caliper "can host" vs "ships" conflation; A5 non-standard + waived for v0; silent PROFILES→V0 scoring drift; v0 circular (in-house workload/rule/metrics); admission rule rejects no one (not an A2 gate). Launched WP 3.7 revision: profile T-REX + ERC-1404/CMTAT at source; retract "without exception" → "no complete A1–A5 benchmark has packaged an on-chain identity-gated-transfer workload"; reframe contribution as a **new workload class**, not an empty benchmark cell; concede v0 is A1/A3/A4(partial), A2/A5 open; back-propagate the narrowing to p1.

- `2026-10-31` SS/ED — WP 3.7 revision ✅: T-REX/ERC-3643 + ERC-1404/CMTAT profiled at source (new Artefacts 8/9). T-REX: Id-gate ✓ (on-chain `transfer()` → `isVerified(_to)`+`canTransfer`, [src EIP-3643]), A4 ✓, but A1/A2/A3-as-benchmark ✗ (functional test suite, not a performance workload with admission rule + metrics). CMTAT: Id-gate ✓, A3 ◐ (Taurus Sepolia PoC [src]). "Absent without exception" RETRACTED in all 4 files → narrowed claim: *the on-chain gate exists, is shipped (T-REX), deployed at scale; what's missing is a complete A1–A5 benchmark packaging it as a reusable admission-gated metric-defined workload, and nothing packages the broader IDTx taxonomy as a workload.* Contribution reframed: **a new workload class + measured substrate breadth**, not an empty benchmark cell. v0 restated A1✓/A3✓/A4-partial, **A2 & A5 OPEN**; external anchor added (ERC-3643 compliance semantics as a W3 instance). Scoring drift reconciled (M5), Caliper can-host vs ships split (M3), EUDI cells provisional (m10). Back-propagated to p1/BENCHMARK_GAP + p1/THESIS_DRAFT. Links OK. Launched re-exam (3.8).

## PHASE 3 COMPLETE — 2026-10-31
Re-examination verdict: **defensible at a defense.** F1 genuinely resolved — the ERC-3643/CMTAT concession is real and consistent across all four files; no surviving sentence overclaims mechanism novelty; contribution honestly re-pitched as **a new workload class + measured substrate breadth** with v0's A2/A5 open. The re-exam caught the recurring fix-one-file-not-the-others pattern: M4's A5 demotion and m10's provisional tag had reached p3 + thesis prose but not `p1/BENCHMARK_GAP.md`. **Both fixed this turn** (A5 bullet reworded to a symmetric maturity property; eIDAS row tagged provisional). Links OK.
**Deliverables:** `p3/BENCHMARK_PROFILES.md` (9 artefacts, A1–A5), `p3/BENCHMARK_V0.md` (gap matrix, v0 spec, reproduction kit), `p3/EXAMINER_REVIEW_P3.md`; back-propagated corrections in `p1/BENCHMARK_GAP.md` + `p1/THESIS_DRAFT.md`.
**Honest standing claim:** the on-chain identity-gated-transfer mechanism exists, is shipped (T-REX), deployed at scale; the gap is a complete A1–A5 benchmark packaging it + the broader IDTx taxonomy as a workload. v0 = A1/A3/A4(partial), A2/A5 open.

**Next:** Phase 4 (agent-identity benchmark — ERC-8004, delegation, the Steward; argue why it's more urgent + likely sooner) ready on your word — here or in the chat sidecar.

---

## PHASE 4 — agent identity + the agent-identity benchmark (started 2026-11-29)
Home: companion SP-9/SP-10 + Ch 7. Grounded in `5_zkp-agent-identity/` (Steward, ZkVinGate) + `docs/zkp/REPORT_C_AGENT_WRAPPED_IDENTITY.md`.

| WP | Task | Agent | Status |
|---|---|---|---|
| 4.1 | Map agent identity onto the fn set | RC+SS | ✅ done → `p4/AGENT_IDENTITY_MAP.md` |
| 4.2 | Agent-ID survey + sooner argument | LS | ✅ done → `p4/AGENT_BENCHMARK_SURVEY.md` |
| 4.2b | Full-read de-risk | LS | ✅ done — confirmed; 2 corrections |
| 4.3 | Agent-IDTx classes | CE | ✅ done → `p4/AGENT_IDTX_CLASSES.md` |
| 4.4 | Agent benchmark v0 delta | ED | ✅ done → `p4/AGENT_BENCHMARK_V0.md` |
| 4.5 | Figures (agent-IDTx + revoke race + 2 objects) | VA | ✅ done → `figures/p4_*.svg` |
| 4.6 | Examiner pass | SK | ✅ done → `p4/EXAMINER_REVIEW_P4.md` (1 FATAL, 4 MAJOR) |
| 4.7 | Revision (ZkVinGate relabel, OAP cluster, narrow residual) | SS/ED | ✅ done + figure corrected |
| 4.8 | Verify-the-fixes re-examination | SK | ✅ done — defensible; figure glyph leftover fixed |

- `2026-11-29` ED — Phase 4 launched. 4.1 (map agent identity onto the fn set, from the repo's Steward/ERC-8004/ZkVinGate code) + 4.2 (agent-ID eval-suite survey + the "sooner" argument) in parallel; 4.3/4.4/4.5 follow; examiner last. Carrying forward the hard-won discipline: back-propagate every correction into ALL files, no "only/first/absent" without checking prior art at source.

- `2026-11-29` RC+SS — WP 4.1 ✅: `p4/AGENT_IDENTITY_MAP.md`. 4 distinct agent-identity properties grounded in Steward code: P1 delegated authority (delegation.py:37-55), P2 bounded scope+TTL+leakage budget (no `reveal` primitive), P3 mid-task revoke + one-directional narrowing (LLM can never widen authority, policy.py:155-182), P4 non-human key custody in sealed Vault. **ERC-8004 verified at source: does NOT provide bounded/revocable/on-behalf-of delegation** — only ERC-721 operator mgmt, "no scope or expiry model", no agent-revocation fn; its registries (Identity/Reputation/Validation) are complementary to the Steward, not a substitute. **Steward is off-chain (authorising kernel = identity-dependent *decisions*, not txns); the only on-chain IDTx `ZkVinGate.admit` is a VEHICLE IDTx an agent may relay — **NOT an agent-IDTx** (corrected WP 4.6; repo realises zero on-chain agent-IDTx)** (knowledge-of-opening × L3 commitment+Groth16 × in-tx). Taxonomy extension found: cumulative information leakage as a second history-typed dependency beyond freshness. 5 agent EXTENSIONS to the fn set (delegate-with-constraints, prove-on-behalf-of, reputation-update, bounded-disclosure, tamper-evident log); **EXT-3 reputation is the open gap (ERC-8004's territory, not in repo)**. Maturity NOT overclaimed: prototype, tabular Q-learner, insecure ZK setup, no live LLM. Launched 4.3.

- `2026-11-29` LS — WP 4.2 ✅: `p4/AGENT_BENCHMARK_SURVEY.md`, 35 sources. **Decisive, Phase-3-style finding (no manufactured gap):** authorization benchmarks DO exist (AUTHORIZATIONBENCH arXiv 2610.27548 — 286 tasks, Out-of-Authorization Rate, "task completion ≠ authorization"; DeputyBench; IETF agent-security-benchmark draft). BUT they measure authorization *alignment* (does the LLM respect granted scope), NOT identity-mechanism *performance* (cost/latency of register/resolve/delegate/revoke + identity-gated txns — the IDTx workload analogue). Mainstream agent benchmarks (AgentBench/τ-bench/GAIA/AgentHarm) touch none of it. Only single-author studies (AgentDID ICDCS26, AIP) report identity-mechanism performance — each fails A2+A5 like Satybaldy/Frutuoso. **Residual gap mirrors the human-SSI gap one-to-one.** ERC-8004: deployed, forge unit tests only, no perf/conformance benchmark. A2A v1.0 (Mar 2026): has a TCK but protocol/transport conformance, defines no auth scheme of its own. **Calibrated "sooner" verdict:** MORE URGENT = yes (high conf); ARRIVES SOONER = qualified yes for authorization-alignment only, NOT for identity-performance; steel-manned counter (Otsuka 2604.23280: 5 structural gaps "engineering alone will not close"; OAuth-agent IETF draft expired; ERC-8004 Validation Registry mid-rework). Honest caveat: AUTHORIZATIONBENCH/DeputyBench characterized from abstracts [abs] — launched 4.2b full-read to de-risk (the Phase-3 Frutuoso lesson).

- `2026-11-29` CE — WP 4.3 ✅: `p4/AGENT_IDTX_CLASSES.md`, 4 classes with 3-axis cells + ordering-race threats. AC1 act-under-delegation (IMPLEMENTED off-chain decision, delegation.py:37-55; on-chain scope-bearing form SPECIFIED only — no scope field in validDelegate). AC2 reputation-gated (EXTERNAL/ERC-8004, specified not implemented). AC3 revoke-agent-mid-task (base IdtxExecutor createIntent/fulfil + Steward narrowing). AC4 bounded-disclosure-gated (off-chain decision, kernel.py:100-109 + leakage.py). **AC3 ordering race (precise, = agent analogue of AR-10):** fulfil re-check closes the TOCTOU gap (a revocation already in state is refused) but NOT the mining order — if `fulfil` is mined before the revocation tx, `holds` re-evaluates against state where the delegation is still valid, so the action admits though the principal already broadcast the revoke. **3 mechanisms the repo genuinely cannot express (flagged):** on-chain scope-bearing delegation (no registry with scope+expiry), on-chain cumulative-leakage gating (intrinsically off-chain — publishing the history IS the leak), reputation-as-state (ERC-8004). Only end-to-end on-chain agent-IDTx the repo realises = ZkVinGate.admit. **[SUPERSEDED by WP 4.6/4.7: FALSE — `ZkVinGate.admit` names the VEHICLE (knowledge-of-opening of a VIN commitment), not an agent; by the agent-IDTx definition the repo realises ZERO on-chain agent-IDTx. ZkVinGate is a vehicle IDTx an agent may relay.]**

- `2026-11-29` LS — WP 4.2b ✅ (de-risk paid off): AUTHORIZATIONBENCH + DeputyBench read IN FULL. Abstract-level characterization CONFIRMED on every load-bearing point — no Frutuoso-style reversal. **The alignment-vs-performance distinction is STRONGER at source:** both benchmarks *deliberately disable the enforcement mechanism* to isolate the LLM's behavioural choice (AUTHORIZATIONBENCH: "the sandbox does not use access controls to block the specified out-of-authorization action"; DeputyBench: "a selected enforcement check is absent"), and neither reports any latency/throughput/cost/gas (grep: zero). So they measure authorization *alignment* (object II), engineered to isolate behaviour FROM mechanism — the thesis does NOT overstate the gap. **2 corrections caught before the examiner:** (1) a FABRICATED verbatim quote ("not a prevalence estimate for deployed agents") removed — substance holds, real DeputyBench quote substituted; (2) DeputyBench A4 ◐→✗ (code "not yet publicly released"). AUTHORIZATIONBENCH A4 ◐→✓ (github.com/PEACH-Research-Lab/AuthorizationBench). Residual object-I gap SAFE. [src] 9→11.

- `2026-11-29` ED — WP 4.4 ✅: `p4/AGENT_BENCHMARK_V0.md`. Core framing = **two objects**: authz-alignment (object II, served by AUTHORIZATIONBENCH/DeputyBench) vs identity-mechanism-performance (object I, the IDTx workload). v0 is object-I; agent delta extends object I, does not redo II. Adds **W4 (agent-IDTx classes)** to v0's W1–W3, plus two taxonomy extensions: cumulative information leakage (2nd history-typed dependency, off-chain only) + delegated-authority chains with one-directional narrowing. Agent benchmark = v0 + W4 at spec level, A1/A3/A4 partial, **A2/A5 open** — not a running benchmark (Steward maturity carried: prototype, Q-learner, insecure ZK, no live LLM). "Sooner" stated narrow: object I open on BOTH human+agent sides ⇒ the IDTx workload class is the right abstraction for both; NOT "agents need identity more." Launched figures (4.5) + examiner (4.6).

- `2026-11-30` SK — WP 4.6 examiner ✅: verdict **not defensible as-is** (defects concentrated, not structural; examiner gave credit: ERC-8004 verified at source, AC2 properly externalised, IDTx def verbatim, maturity honest). **FATAL-1:** "ZkVinGate.admit = the only on-chain agent-IDTx" is self-contradictory — `admit` names the vehicle (VIN commitment), agent is only an optional relayer, no `msg.sender` check; by the thesis's own agent-IDTx definition the repo realises ZERO on-chain agent-IDTx. **MAJOR-1 (recurring under-read, milder):** object-I "only AgentDID/AIP" missed the 2026 cluster — Open Agent Passport measures enforcement latency (53ms median), ScopeGate, Authorization Drift Benchmark. MAJOR-2 "mirrors one-to-one" contradicted by own §3b (agent side is weaker). MAJOR-3 AC4 leakage not agent-specific. MAJOR-4 "LLM can never widen authority" universal claim on a 3-case test. Launched WP 4.7 revision.

- `2026-11-30` SS/ED — WP 4.7 revision ✅: **F1 relabel consistent across all 4 p4 files + the P4-1 figure** — repo realises ZERO on-chain agent-IDTx; `ZkVinGate.admit` = vehicle IDTx an agent may relay (no caller check, ZkVinGate.sol:14); AC3 = delegate-generic base executor (framing over AR-10). Figure gets a new status glyph "on-chain IDTx exists but NOT agent-specific" so the honest baseline is visible, not just in prose. **M1:** OAP/ScopeGate/ADB profiled at source and added to §2 (OAP really measures pre-action enforcement latency p50 53ms/N=1000/4437-case testbed [src]; object-I-ADJACENT not object-I). Residual narrowed to "no shared, admission-gated, independently-reproduced, cross-implementation benchmark of an identity-GATED-TRANSACTION's cost"; "only AgentDID/AIP" dropped. M2 "mirrors one-to-one"→"strictly weaker ground". M3 leakage recast as automated-SSI-general (not agent-specific). M4 "can never widen"→"monotone-narrowing check, N cases, soundness argued not tested, no live model". m1/m2/m3 fixed. All 3 figure --checks green, no overflow, links OK. Source 35→38, [src] 11→14. Launched re-exam (4.8).

## PHASE 4 COMPLETE — 2026-11-30
Re-examination verdict: **defensible at a defense.** F1 relabel confirmed in all 4 prose deliverables + the figure roll-up; all 4 MAJORs + 3 minors substantively fixed; central claim now consistent with ZkVinGate.sol. The re-exam caught the project's recurring "fix reached prose but not the figure" pattern one more time — the P4-1 **table row** for AC3 + a scaffolding phrase still read "on-chain IDTx — implemented." **Both fixed this turn** (AC3 table row → "on-chain mechanism exists, NOT agent-specific"; "only true on-chain AGENT-IDTx" scaffolding removed; the plotted glyphs for AC3 + ZkVinGate already carried the new "not agent-specific" half-filled square). All 3 figure --checks green, no overflow, links OK.
**Honest standing claim:** the repo realises ZERO on-chain agent-IDTx. The agent contribution is (off-chain Steward prototype: delegation + bounded disclosure + one-directional narrowing) + (the AC1–AC4 agent-IDTx taxonomy, mostly specified/external) + (the object-I gap for agents). Object I (identity-gated-transaction cost) is open on BOTH human and agent sides ⇒ the IDTx workload class is the right abstraction for both; authorization-alignment (object II) is served (AUTHORIZATIONBENCH/DeputyBench/ADB) and arrives sooner.
**Deliverables:** `p4/AGENT_IDENTITY_MAP.md`, `p4/AGENT_IDTX_CLASSES.md`, `p4/AGENT_BENCHMARK_SURVEY.md`, `p4/AGENT_BENCHMARK_V0.md`, `p4/EXAMINER_REVIEW_P4.md`; figures `p4_1/p4_2/p4_3` + `FIGURES_P4.md`.

**Next:** Phase 5 (the 10-substrate × function-set matrix with measured register rows) + Phase 6 (compound IDTx scenarios) remain — ready on your word.

---

## PHASE 5 — the 10-substrate x function-set MEASURED matrix (started 2026-11-30)
Home: Ch 5 (system of record) + App. G-H. Grounded in the committed run of record (2026-10-23T00-49-12Z_1f4ace0) — real CSVs, not web research. New discipline: grep the WHOLE docs/idtx_core tree for any changed claim before declaring a fix done.

| WP | Task | Agent | Status |
|---|---|---|---|
| 5.1 | Measured matrix (gas #35, state #49, reads #51) | ED/CE | ✅ done → `p5/MEASURED_MATRIX.md` |
| 5.2 | Figures (cost×coverage, footprint×read, ranking) | VA | ✅ done → `figures/p5_*.svg` |
| 5.3 | Nearest Phase-2 system per substrate | SS | ✅ done → `p5/MEASURED_MATRIX.md` §1E |
| 5.4 | Examiner pass + fixes | SK/ED | ✅ done — no FATAL; number integrity clean |

- `2026-11-30` ED — Phase 5 launched. Pure data-assembly from committed tables (run 1f4ace0): analysis_basic_set (A6 coverage — only ERC-4337 is native 12/12), lifecycle_totals, crud_gas, scale. No new runs; no web. Matrix + nearest-system links, then figures + examiner.

- `2026-11-30` ED/CE — WP 5.1 ✅: `p5/MEASURED_MATRIX.md`, all cells from run 1f4ace0, no A6-vs-FUNCTION_MAP disagreement, no cell missing (only the nearest-system column stubbed for 5.3). Headlines: **ERC-4337 is the only native 12/12 but ranks 5/10 on cost (2.11× the ERC-1056 baseline) — admission ≠ cost**. Cost ranking cheapest→dearest: ERC-1056-wrapper 1.03M, ERC-1056 1.05M, ERC-1155, LSP8, **ERC-4337 2.22M (mid)**, CVIN-Combined 2.56M, ERC-721, ERC-725xy, ERC-725, ERC-735 5.80M. ERC-1056's 8 SSTOREs bought with event-replay reads (14→32→112 calls, #51). ERC-735 worst on state+logbytes+readbytes simultaneously. ERC-1155 only O(1) read path (3 calls/908B flat). **Flagged cross-doc tension (caught pre-examiner):** SP-6 calls CVIN-Combined "Pareto-optimal" but F5 shows it full-lifecycle-dominated by ERC-4337 — reconciled in-doc (SP-6 = best 5/5 credential *backend* at 421,263 gas, a narrower candidate set; F5 = full-lifecycle over all 10 incl. the 12/12 account). Both hold; **author-check flag left** in case SP-6 intends full-lifecycle optimality (then it needs revising). Launched 5.2 + 5.3.

- `2026-11-30` SS — WP 5.3 ✅: §1E nearest-system column filled. **Strong (architecture not analogy):** ERC-1056(+wrapper)→S7 SSI (literally did:ethr); the ERC-725/735/725xy/CVIN cluster→S8 ERC-3643/ONCHAINID (ERC-725 keys + ERC-735 claims = ONCHAINID — a non-coincidental 4-substrate cluster); ERC-4337→S7 (native-executing self-sovereign account); ERC-1155→S5 mDL (soulbound issuer credential). **Forced / honest gap:** ERC-721 + LSP8 are transferable token-identities and NO Phase-2 system models a transferable identity (real IDs are never bearer instruments) — flagged as the mirror image of COMPARISON's "createPresentation has no native ERC" gap (here a native EVM primitive has no identity-world analogue). Closing note: the mapping makes each measured profile a quantitative proxy for "what this architecture would cost on-chain" (S7≈1.05M/8 SSTOREs = SSI floor; S8 ERC-735 at 5.80M/149 = contract-readable-claim premium), caveated (COMPARISON §3 T5) as marginal on-chain cost, not TCO (eIDAS/mDL/V2X run off-ledger). Figures (5.2) still running.

- `2026-11-30` VA — WP 5.2 ✅: `figures/make_p5_figures.py` + `FIGURES_P5.md`. P5-1 cost×coverage scatter (ERC-4337 top-right on coverage, dashed drop-line to "rank 5 on gas" — ADMISSION≠COST), P5-2 footprint×read paired bars (ERC-1056 8 SSTOREs/112 calls; ERC-735 worst both; ERC-1155 flat O(1)), P5-3 cost ranking (ERC-4337 marked mid-table). Every plotted number traces to a committed table of run 1f4ace0 (spot-checked 2,221,290 / 5,797,549 / 1,025,469 against lifecycle_gas). All 4 --checks green, SVGs parse, 0 viewBox overflow. Launched examiner (5.4).

## PHASE 5 COMPLETE — 2026-11-30
Examiner verdict: **defensible as-is; NO FATAL.** Number integrity clean — all ~120 matrix + ~60 figure cells match source exactly, matrix and FIGURES_P5 agree cell-for-cell (the dimension that would be fatal for a measured contribution). 2 MAJOR + 7 minor, all fixed + verified at source:
- **M1 (SP-6 reconciliation):** DEMONSTRATED with backend data — 5/5 backends = {ERC-735 885808, CVIN-Combined 423352, MOBI-VID-V2 828477}; CVIN-Combined cheapest; ERC-4337 absent from the backend axis. **[Author check] resolved — SP-6 is safe as written (backend-axis optimality, not full-lifecycle).**
- **M2:** quantitative-proxy claim restricted to S7/S8 (where the EVM substrate IS the architecture); S5/S6 off-ledger prices "an EVM re-implementation," not the architecture.
- m1 "steepest growth" → "highest absolute count, tied Δ98 with CVIN"; m2 ERC-735 12 zero→nonzero (13 opcodes); m3 ERC-1155 † = delegate-add+key-rotation; m4 coverage/17 caveat; m5 F5 dominance survives dropping the ms axis (verified: ERC-4337 better on gas/SSTOREs/h=50/core-ops, ties O(1)); m6 lead with the bulletproof "two full-lifecycle substrates cheaper than the 12/12"; m7 18-vs-17 denominator note.
grep-the-tree discipline applied: no corrected claim survives in old form (clean). All 4 figure --checks + links green.
**Headline findings (all measured, run 1f4ace0):** ADMISSION ≠ COST (ERC-4337 only native 12/12 but ≥2 full-lifecycle substrates cheaper); ERC-1056 low footprint bought with event-replay reads; ERC-735 worst on state+logbytes+reads; ERC-1155 only O(1) read path. Nearest-system cluster: ERC-725/735/725xy/CVIN → ONCHAINID; ERC-721/LSP8 transferable-identity gap has no Phase-2 analogue.
**Deliverables:** `p5/MEASURED_MATRIX.md`, figures `p5_1/p5_2/p5_3` + `FIGURES_P5.md`.

**Next:** Phase 6 (compound IDTx scenarios — C-V2X + agentic, all visualized) is the last phase. Ready on your word.

---

## PHASE 6 — compound IDTx scenarios, visualized (started 2026-12-03) — FINAL PHASE
Home: App. G-I + Ch 6 (2 figures). Grounded in the repo contracts (IdtxExecutor, ZkVinGate, CVIN_NFT_DID_ERC721 payToll, MOBI) + the Phase-1 IDTx taxonomy. Each scenario = a candidate benchmark workload (Phase-3 v0 W3 tier).

| WP | Task | Agent | Status |
|---|---|---|---|
| 6.1 | Single-IDTx sequences (6 atoms) | CE | ✅ done → `p6/SCENARIOS.md` §1 |
| 6.2 | Compound C-V2X (C1-C4) | CE | ✅ done → `p6/SCENARIOS.md` §2 |
| 6.3 | Compound agentic (A1-A3) | CE | ✅ done → `p6/SCENARIOS.md` §3 |
| 6.4 | Per-scenario 3-axis + threat rows | ED | ✅ done (synthesis table in `p6/SCENARIOS.md`) |
| 6.5 | W3 workload-candidate marking | ED | ✅ done (in `p6/SCENARIOS.md`) |
| 6.6 | Figures (atoms, C1 race, compound map) | VA | ✅ done → `figures/p6_*.svg` |
| 6.7 | Examiner pass (FINAL) | SK | ✅ done → `p6/EXAMINER_REVIEW_P6.md` (1 FATAL) |
| 6.8 | Revision: rewrite C1 (no debt), promote C3, rebuild P6-2 | CE/VA | ✅ done (C1 = AR-10 on payToll; C3 centrepiece; P6-2 rebuilt) |

- `2026-12-03` ED — Phase 6 (final) launched. 6.1 single-IDTx sequences first (grounds the compounds), then 6.2 C-V2X + 6.3 agentic compounds, synthesis 6.4/6.5, figures 6.6, examiner 6.7. Discipline carried: everything grounded in repo contracts with file:line; IDTx definition verbatim; honest about what's implemented vs scenario-only; grep-the-tree before any fix is called done.

- `2026-12-03` CE — WP 6.1-6.5 ✅ **[SUPERSEDED by WP 6.7/6.8 below — the "C1 liability-reassignment / unpaid toll debt / shed it / economic payoff / most interesting NEW race beyond atomic AR-10" claim in this line is the FABRICATED mechanism the examiner flagged FATAL; C1 is actually atomic AR-10 instantiated on the owner-gated payToll and C3 is the composition-emergent centrepiece. Retained verbatim as the historical record only.]**: `p6/SCENARIOS.md`, **13 scenarios** (6 single atoms all implemented + 4 C-V2X + 3 agentic compounds). **NO compound runs end-to-end** — all are workload definitions over implemented atoms (stated honestly per scenario). Synthesis table + W3 benchmark-workload marking included (6.4/6.5). **Most interesting NEW race (beyond atomic AR-10): C1 liability-reassignment** — a transfer sequenced before payToll moves the unpaid toll debt to the buyer (debt recorded vs the token, CVIN_NFT_DID_ERC721.sol:52/58-62, but settlement gated on current owner :72), so a seller can front-run its own sale to shed it — an *economic* payoff, not just liveness. Runner-up C3 split-brain platoon (N freshness-caches → non-uniform revocation-visibility). 4 scenarios flagged needing mechanisms the repo CANNOT express: A1 scope-bearing delegated payToll, C2 on-chain L1-recall conjunction (AR-1), C4 binding ZK-admit to owner-gated payment, A2 reputation-as-state. S2/S3 signature schemes not portable (raw digest vs EIP-191) — composition limit. Launched figures (6.6).

- `2026-12-03` SK — WP 6.7 FINAL examiner ✅: verdict **not defensible as-is** (fix contained). **FATAL: C1 liability-reassignment is a FABRICATED on-chain mechanism** — `_entryTimestamps[:52]` is a timestamp not a debt; `payToll[:71-83]` takes an arbitrary amount, never reads/clears the timestamp, reverts if non-owner. No debt survives transfer; "buyer must pay / seller sheds the toll" is false on chain. Stripped of the fiction, C1 = atomic AR-10 on payToll (M2), and C3 split-brain-platoon is the genuinely composition-novel one (wrongly made runner-up). M3 self-contradiction (asserts debt + confesses "implicit not enforced"). Examiner verified CORRECT: all 4 inexpressibility flags, S4/S5/S6 groundings, S2/S3 non-portability, agentic honesty. Launched WP 6.8: rewrite C1 as AR-10-on-payToll (no debt), promote C3 to centrepiece, rebuild P6-2 figure, fix M3+m4, grep-the-tree.

- `2026-12-03` CE/VA — WP 6.8 revision ✅ (answers the FATAL). Verified at source `CVIN_NFT_DID_ERC721.sol`: `_entryTimestamps[:52]` is a `uint256` timestamp; `recordEntry[:58-62]` writes only that stamp (no obligation); `payToll[:71-83]` requires only `ownerOf(tokenId)==msg.sender` (`:72`) + `msg.value>0` (`:73`, arbitrary amount) and never reads/requires/clears `_entryTimestamps`. **F1/M3:** rewrote C1 in `p6/SCENARIOS.md` §2 + Synthesis as the owner-gated `payToll` ordering race = **atomic AR-10 instantiated on payToll** (transfer changes `ownerOf`, seller's `payToll` reverts at `:72`, buyer becomes sole caller owing nothing); deleted all debt/unpaid-liability/buyer-must-pay/shed-the-toll/front-run/economic-payoff/beyond-AR-10/most-interesting-new-race language. **M2:** promoted **C3 split-brain platoon** (N freshness-k caches at different k-phases → non-uniform revocation-visibility; not AR-10) to the composition-emergent centrepiece; C1 labelled "AR-10 on payToll, not novel". **Rebuilt figure P6-2** as C3 (`figures/p6_2_c3_split_brain_platoon.svg`, replaces `p6_2_c1_liability_race.svg`) via `make_p6_figures.py`; regenerated `FIGURES_P6.md` + SVGs. **m4:** noted the MOBI `revokeDelegate` path (`MOBIVIDRegistry.sol:344-352`, no §1 atom) as an extra C3 companion in P6-2/P6-3. All 5 figure `--check`s green (idtx/p2/p4/p5/p6); 3 p6 SVGs parse + inside viewBox; `check_links.py` unchanged (the pre-existing `p6/PROGRESS.md` miss is this file referenced from the wrong dir — out of scope). Tree grep: zero LIVE debt/liability claims tied to C1 (remaining hits are negating statements or this superseded-annotated log line).

- `2026-12-03` CE/VA — WP 6.8 revision ✅: C1 rewritten as "owner-gated payToll ordering race (AR-10 instantiated on payToll)" with a verified-at-source bullet (payToll gates only on ownerOf/msg.value, never touches _entryTimestamps — no debt survives transfer); ALL debt/liability/shed-the-toll/beyond-AR-10 language deleted from doc + figure generator. **C3 split-brain platoon promoted to centrepiece — P6-2 figure fully rebuilt** (5 members at distinct k-phases, revocation marker, split-brain interval band); old p6_2_c1_liability_race.svg deleted, renamed p6_2_c3_split_brain_platoon.svg. m4 MOBI revokeDelegate companion added. grep-the-tree: zero live C1 debt/liability claims (surviving hits are negations, the examiner spec, or annotated-superseded PROGRESS lines). Fixed a pre-existing broken link (p6/PROGRESS.md → PROGRESS.md). All 5 figure --checks + 67-ref links green. Launched re-exam (6.9).

## PHASE 6 COMPLETE — 2026-12-03 — ALL SIX PHASES DONE
Re-examination verdict: **defensible at a defense.** The fatal C1 fabrication is fully excised across prose, synthesis, figure data table, SVG, AND generator — the recurring "fix reaches prose but not figure" failure did NOT recur. C3 split-brain platoon is the centrepiece (P6-2 rebuilt); 4 inexpressibility flags, agentic honesty, S2/S3 non-portability all intact. **Remaining weakness addressed:** C3 is scenario-only (single-verifier freshness-k is measured; the multi-cache composition is unbuilt) — added an explicit maturity caveat so it is presented as a *predicted* emergent exposure + future-work companion experiment for P5, never as a measured Ch-6 finding.
**Deliverables:** `p6/SCENARIOS.md` (13 scenarios), `p6/EXAMINER_REVIEW_P6.md`, figures `p6_1`/`p6_2_c3_split_brain_platoon`/`p6_3` + `FIGURES_P6.md`.

================================================================
## ALL SIX PHASES COMPLETE — IDTx core contribution (2026-10-24 → 2026-12-03)
Every phase passed an adversarial examiner; every examiner found a real defect; each correction made the work more defensible and the taxonomy/freshness core survived intact.
- P1 function set + IDTx + benchmark gap — narrowed from "no benchmark" to the defensible three-part form
- P2 10-system comparison — "combination, not unique"; added FIDO2 + ledgerless SSI
- P3 nearest benchmarks + v0 — retracted false "absolute absence" (ERC-3643 ships the gate); reframed as a new workload class
- P4 agent identity — repo realises ZERO on-chain agent-IDTx (ZkVinGate = vehicle IDTx relayed); object I vs II
- P5 measured matrix — no FATAL, number integrity clean; admission ≠ cost
- P6 compound scenarios — excised fabricated C1 debt; C3 split-brain platoon the one composition-novel exposure (scenario-only)
Cross-cutting discipline that held: IDTx definition verbatim throughout; [src]/[sec]/[recalled] tags; grep-the-whole-tree before any fix called done; honest maturity caveats (prototype/insecure-ZK/no-live-LLM/scenario-only) never softened.

- `2026-12-04` ED — Reviewer index `docs/idtx_core/README.md` added: reading order, honest standing claims, deliverables-by-phase table, examiner verdicts, open author items, reproduce-the-checks. Materials staged for committee/advisor review. Links green.
