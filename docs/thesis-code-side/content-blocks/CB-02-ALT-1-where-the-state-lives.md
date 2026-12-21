---
id: CB-02-ALT-1-where-the-state-lives
kind: alternate
extends: Ch. 2 §2.2, Ch. 4 §4.2, Ch. 6 §6.1
sources: [02_background.md §2.2, 04_implementation.md §4.2.1–4.2.7, docs/MEASUREMENT_CONDITIONS.md rows #25 #26 #35 #49, 1_blockchain-identity/contracts/**]
status: drafted
generated_by: hand
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
---

# The nine substrates, sorted by one question: where does the identity state live?

§2.2 introduces the nine standards by their design and what "create an identity" means in each. This alternate
asks one question of each standard, where the state that a verifier must trust actually sits, and lets that
question order the chapter. The order it produces is the cost order Chapter 5 measures, and the feature order
Chapter 6 argues from, which is the reason to try it.

## 2A.1 The question

A verifier that receives a vehicle's signed message must decide whether the signing key belongs to the claimed
identity now. Whatever the standard, that decision reads some state. The state can be:

1. **in the log** (events emitted by a registry; nothing in contract storage names the identity);
2. **in a token's storage slot** (a mapping keyed by token id or by a `bytes32` derived from the VIN);
3. **in a contract that is the identity** (one deployed account per vehicle, with its own key set);
4. **in a smart account validated by a third party** (an EntryPoint that runs the account's validation code);
5. **split** (keys in the log, claims in storage, under one owner gate).

Each placement fixes what a write costs before any measurement, because each fixes how many storage slots change,
and fixes what a verifier must do to read, because each fixes how many calls or log scans rebuild the identity.

## 2A.2 The five placements and the nine standards

| Placement | Standards | A write touches | A verifier reads | Measured in |
|---|---|---|---|---|
| Log | ERC-1056 | zero or one slot (the `changed` pointer) plus an event | the event history, or a resolver's cache of it | #25 create and update columns; #26 lifetime |
| Token storage | ERC-721, LSP8, ERC-1155 | the owner slot, a balance slot, and for LSP8 a data slot keyed by the VIN hash | one or two `view` calls | #25 mint rows; #49 footprint |
| Identity-as-contract | ERC-725, ERC-725xy, ERC-735 | a new contract at creation, then key or claim slots in it | a call to the vehicle's own contract | #25 deploy column; #35 lifetime (ERC-735 highest) |
| Smart account | ERC-4337 | a new account plus EntryPoint bookkeeping per UserOperation | the account's validation path, through the EntryPoint | #25, #35 |
| Split | CVIN-Combined | as the log for keys; as storage for claims | the log for keys, storage for claims | #25, #35 |

Two consequences follow without a measurement. Creation is cheapest where it writes least, so the log placement
creates for the cost of an event and the identity-as-contract placement creates for the cost of a deployment, and
nothing in between can change that order. Lifetime cost depends on the mix of operations, because a placement that
is cheap to create can be expensive to read back if the verifier must scan a log, which is why Chapter 5 measures a
17-event lifecycle (#35) and a 15-year projection (#26) rather than a single operation.

## 2A.3 What the placement decides besides cost

- **Revocation.** In the log placement, revoking is another event; a verifier that cached the log is stale until
  it re-reads (§2.4.3, §6.4, register #32 and #37). In token and contract placements, revocation is a slot write
  that the next `view` call sees.
- **Portability.** A token moves by `transferFrom`; an identity-as-contract moves by changing its key set; a log
  identity moves by `changeOwner`. The MOBI VID profile (§2.3, §4.2.7) needs the second: a vehicle changes owner
  without changing VIN.
- **Claims and attestations.** Only the contract and split placements hold third-party claims on-chain (ERC-735,
  CVIN-Combined). The others carry claims off-chain as verifiable credentials (§2.1.2) and anchor at most a hash.
- **Delegation.** The log and smart-account placements have delegation in the standard (`addDelegate`, session
  keys); the token placements add it as an approval; the contract placements add it as a key purpose.

These four rows are the feature-asymmetry matrix of §6.3 read along one axis.

## 2A.4 Why this ordering is not the one the draft uses

§2.2 orders by standard number because readers arrive knowing the standards by name. The placement ordering is
better for a reader who wants to predict Chapter 5 from Chapter 2, and worse for a reader looking up ERC-735. The
two can coexist: §2.2's table stays, and this block's table 2A.2 becomes a second table or a figure beside it, with
the column "Measured in" as the chapter's forward reference. No new number is introduced; every cell points at a
register row the draft already cites.
