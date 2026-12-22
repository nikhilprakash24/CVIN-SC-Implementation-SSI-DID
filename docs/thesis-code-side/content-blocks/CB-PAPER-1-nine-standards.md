---
id: CB-PAPER-1-nine-standards
kind: paper-cut
extends: Ch. 5 §5.2 §5.6.5 §5.7, Ch. 6 §6.1–6.3
sources: [this draft; register #25 #28 #30 #34 #35 #36 #49 #50]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 2
---

# Paper cut 1 — Nine Blockchain Identity Standards on One Vehicular Operation Set: Exact Gas, Lifetime Reversal, and the Price of the Unused Surface

*Shape: 8 pages, two-column. Register rows in footnote form `[#n]`. No number here is new; every one is in Chapter 5
or 6 with its row. Section word budgets are given in brackets as a cutting guide. Figures and tables are named by their
thesis numbers; the paper renumbers them.*

## Abstract [150 words]

We implement nine Ethereum identity standards (ERC-1056, ERC-721, ERC-725, ERC-725xy, ERC-735, ERC-1155, ERC-4337,
LSP8, a MOBI VID V2 application profile) and one hybrid as vehicle identities under one compiler, one optimiser setting
and one identical six-operation set, and measure exact gas on a local chain (N = 30, σ = 0 for fixed inputs). Creating
an identity spans 33.7×, in three cost classes fixed by the design (implicit, minted, deployed), while updating spans
3.4–3.9×. Account abstraction adds a fixed 46,830 gas per operation. Over a modelled fifteen-year lifetime the order
reverses: the event-log standard is cheapest by 2.6–8×, and claim-storing standards pay the claim price per event. A
six-criterion dominance analysis places the hybrid off the frontier, dominated by ERC-4337. A feature-asymmetry audit
of the declared union (13 options × 14 families) against the exercised surface (92 demos, 1,758 steps) finds twenty of
the first twenty-six latent defects in features outside the measured intersection. We state when each standard fits
and release the harness.

## 1. Problem [½ page]

Vehicles need an identity that a verifier can check on the road and a regulator can trace over fifteen years. The
Ethereum ecosystem offers at least nine standards that could carry it, and the literature compares them by feature
tables, not by measurement on one workload. The question this paper answers is narrow and reproducible: for the same
six operations a vehicle identity must support, what does each standard cost in gas, exactly, and does the answer change
when the workload is a lifetime rather than a birth? A second question follows from doing the first honestly: what
does each standard carry that the operation set never touches, and what does that surface cost?

Contributions: (i) nine standards plus a hybrid implemented to one operation set under one toolchain, with the
condition under which every figure is exact [#25, Ch. 3 §3.4]; (ii) a creation/update/lifetime cost structure with
three classes and a reversal [#25, #30, #35]; (iii) a six-criterion dominance analysis [#36]; (iv) the feature-asymmetry
method and its defect yield [§6.3]; (v) a decision procedure [§6.2].

## 2. The nine contracts and the operation set [1 page]

One paragraph per standard from Ch. 4 §4.2.1–4.2.7, cut to two sentences each: what the identity *is* (an address with
an event log; a token; a per-vehicle contract; a smart account; a hybrid; a profile) and what creation means for it.
Table 4.1 (file, standard, lines, what it adds) as the paper's Table 1.

The operation set: create identity, update attribute, add delegate or claim, revoke, transfer, resolve. Each standard
maps the six to its own primitives; "—" where no primitive exists is a finding, not a gap in the method (Ch. 3 §3.3,
and the N/A reasons of the asymmetry block). Resolve is a read and costs no gas; it is measured in time in the thesis
and omitted here.

## 3. Method [1 page]

**Exactness.** solc 0.8.24, optimiser 200 runs with viaIR, cancun, OpenZeppelin 5.0.2, Hardhat 2.28.6, chainId 31337.
Thirty runs per cell, σ = 0 for fixed inputs; inputs include the keys, so random keys move calldata by multiples of 12
gas (the zero-byte rule) and are fixed by seed (Ch. 3 §3.4, CB-MN-1). The ordering is stable under optimiser runs of 1,
200 and 10,000 and under an HTTP-RPC node (491 of 491 common cells identical [#39]).

**Two fixtures, never mixed.** The point benchmark (Table 5.1) deploys once and measures each operation on a prepared
identity; the metrics harness (Table 5.2) uses fresh accounts and a fixed dataset and so sees cold-slot effects and a
different notion of "create" for the deployed class. Every number says which fixture it comes from.

**Lifetime.** A modelled profile (1 birth, 35 appends, 3 transfers, ±50 % band on the recurring load) priced from the
point benchmark [#30], and a measured 17-event lifecycle on the harness [#35]. Both are reported; they agree on the
order.

**Dominance.** Six declared criteria: lifetime gas, fresh storage writes, read-path RPC calls at history 50, read-path
time after the lifecycle, core operations supported, constant-time on-chain credential check [#36].

**Asymmetry.** Per-option manifests declare 14 capability families (M measured / I implemented / — not applicable); an
L1 test matrix observes 9 mechanisms on 11 options with gas; 92 demos exercise every public function (Ch. 6 §6.3, CB-06-1).

## 4. Results [3 pages]

**4.1 Creation spans 33.7×; update does not.** Table 5.1 as the paper's Table 2. Create: 52,216 (hybrid, first key
write on an implicit identity) to 1,757,893 (ERC-735, a per-vehicle deployment) [#25]. The three classes appear in order:
implicit (52k), minted (108k–545k), deployed (519k–1.76 M). Update: 35,116–137,096, with ERC-721 and ERC-725 at 3.4× and
3.9× of ERC-1056, not 10×; the half of H1 that fails. Transfer is cheapest where it is an owner-key write (28k) and dearest
where a record moves with the owner (174,670 ERC-721; 200,155 MOBI).

**4.2 Account abstraction costs a fixed 46,830 gas per operation.** 49,343 direct against 96,173 through the EntryPoint
[#25]; the harness measures +47,116 on its own fixture [#34, #50]; bundler and paymaster costs excluded, so a lower
bound. The only other relayed write path, ERC-1056's signed attribute, costs +27,622 [#50].

**4.3 A verifiable claim on chain costs several event writes.** 291,977 (hybrid) and 298,358 (ERC-735) for a claim with a
recovered issuer signature against 54,831 for an ERC-1056 delegate [#25].

**4.4 Footprint.** For the same attribute write: ERC-1056 1 SSTORE, 0 fresh slots, 288 bytes of log; ERC-721 4/4;
ERC-725 5/4; ERC-735 13/12 [#49]. Over the 17-event lifecycle, fresh-slot writes run from 8 (ERC-1056) to 149 (ERC-735)
[#35]. Figure: fresh slots per lifecycle, one bar per standard.

**4.5 The lifetime reversal.** Table 5.8 as the paper's Table 3: ERC-1056 1,450,146; ERC-1155 1,865,183; hybrid
9,831,477; MOBI 9,858,020; ERC-735 11,692,104 [#30]. Measured 17-event totals agree on the order and give ERC-1056
cheapest by 2.58× over ERC-721 and 3.00× over ERC-725 [#35]. Marginal cost is constant from the second append
(slope 0; a one-time 17,100-gas cold-slot penalty) [#26]. Which standard is economical depends on whether the workload is
a birth or a history, and a point benchmark cannot see that.

**4.6 Dominance.** On cost alone the frontier is {ERC-1056, its wrapper}; adding the read path adds ERC-1155 and
ERC-725xy; on all six criteria it is {ERC-1056, wrapper, ERC-721, ERC-1155, ERC-725xy, ERC-4337}. The hybrid is dominated
by ERC-4337 on all six and by five substrates on cost alone; ERC-725 and ERC-735 on every set [#36]. On the two-axis
fidelity-against-gas plane of the MOBI backend sweep the hybrid is the cheapest backend to reach full fidelity (Table
5.3); the paper reports both planes and says why the six-criterion one is the stronger.

## 5. Asymmetry and defects [1 page]

The comparison measures an intersection of six; the sandbox makes the union explicit: 13 options × 14 families declared,
92 demos over every public function. MOBI VID V2 exposes 54 public functions, ERC-721 52, ERC-1056 16, bringing an
identity into existence with none. Three axes organise the asymmetry: creation (implicit, minted, deployed are three
trust models as well as three cost classes); veracity (five options hold claims a contract can read; four rely on a
verifier running); cryptography as a design surface (three incompatible signing conventions on four options, so the
two claim contracts cannot accept each other's claims, D25b). The budget: of the first 26 latent defects found, 20
lived outside the measured intersection; six were rated high because they touched a thesis claim. The one real
vulnerability, an authorisation gate where authentication was needed in the MOBI attestation path, cost 77,584
execution gas to fix [#28]. Table: the union table of CB-06-1 §1, compressed to M/I/— counts per option.

## 6. Related work and limits [½ page]

Related work: the feature-table comparisons of DID methods and the gas studies of single standards (to be cited from
`SOURCES.md`; the thesis's Chapter 2 §2.4). Limits: one local chain, one compiler setting (ordering shown stable under
three optimiser settings); gas, not currency; the lifetime is a model over an assumed profile, with a measured 17-event
lifecycle beside it; the operation set is an intersection by construction; the hybrid is the authors' own and is priced,
not recommended.

## 7. Which standard, when [½ page]

Ch. 6 §6.2's five bullets as a table (CB-07-ALT-1, Q1): an event-log registry when the workload is history; a soulbound
credential when the identity must not move and issuers must re-bind it; a smart account when recovery matters more than
per-operation cost; a claim holder or the profile when a contract must read the attestation; not a transferable NFT for
the identity itself. The corollary for infrastructure: a roadside-unit identity on ERC-1056 costs 0 to create, 52,606 to
anchor a key, 35,062 to revoke [#47].

---

**Cutting notes.** The thesis text to lift, in order: §5.2.1 findings 1–5 (verbatim, trimmed), §5.2.3, §5.7 RQ-S1 and
RQ-S2, §5.6.5, §6.1 paragraph 2, §6.3 paragraphs 1–3, §6.2 bullets. Tables: 5.1, 5.8, and the M/I/— count lines of the
asymmetry union. One figure to draw: fresh-slot writes per lifecycle (data in #35). Everything else is cut.

⟦AUTHOR: target venue and page limit (the shape assumes 8 pages two-column; a 6-page venue loses §4.4 and §5's table).⟧

⟦AUTHOR: author list and the priority sentence, if any, in your words and bounded by the search in SOURCES.md §8.⟧
