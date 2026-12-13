---
id: CB-07-ALT-1-decision-guide
kind: alternate
extends: Ch. 6 §6.2, Ch. 7 §7.2 (an alternate closing: the same evidence as a decision guide for a practitioner)
sources: [this draft Ch. 5–7, register #25 #28 #30 #31 #33 #38 #44–#48 #54 #58 #63–#69]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 2
---

# If you are building this: the thesis as a decision guide (alternate to Ch. 7)

Chapter 7 closes the thesis as a thesis: research questions answered, hypotheses as they fell, contributions
restated. This block closes the same evidence the other way round, as the questions an engineer standing up a vehicle
identity system would ask, each answered with the measured figure and its register row. Nothing here is new; it is
Chapters 5 and 6 re-ordered by decision. It is an *alternate* block: a committee may prefer one or the other as §7.2,
or this may become a two-page insert in Chapter 6.

## Q1. Should the identity be a token, an account, or an event log?

Decide by what the workload is and who must read it.

| If the workload is… | Choose | Because (figure, row) | And accept |
|---|---|---|---|
| mostly history: attributes, endpoints, key rotation, ownership changes, read by an off-chain resolver | an event-log registry (ERC-1056) | cheapest to create (first key write 52,216 gas, #25) and cheapest over a 17-event lifetime by 2.6× to 8× (#30, Table 5.8) | Sybil resistance from admission control, not gas; attestations off chain; a read path that grows with history (112 RPC calls at 50 entries, #31), so verifiers cache, and the cache is Q4 |
| an identity that must not move, with issuers able to re-bind it | a soulbound credential token (ERC-1155) | second cheapest over a lifetime; holder transfers closed by an `_update` override; issuer-mediated recovery demonstrated (#28) | no delegate primitive; VIN in plaintext as built |
| recovery after key loss matters more than per-operation cost | a smart account (ERC-4337) | the only on-chain key recovery in the set; every mapped operation native (#54) | +46,830 gas on every write for the EntryPoint indirection (#25); the guardian stays after recovery (D15, open) |
| a contract, not a verifier, must read the attestation inside the EVM | a claim holder (ERC-735) or the MOBI profile | native multi-party attestation; constant-time on-chain reads | the highest cost on every axis: a per-vehicle deployment of 1,757,893 gas, and the claim price on every lifecycle event |
| none of the above | not a transferable NFT for the identity itself (ERC-721, LSP8) | the token moves the identity and the VIN with it (identity theft, §5.6); transfer 174,670 gas; twenty of the first twenty-six latent defects sat in the marketplace features (§6.3) | — |

The hybrid (CVIN-Combined) is the first row with the fourth row's claim store bolted on under one owner gate; its
creation is implicit and its claim write costs 316,465 gas in the L1 fixture (Appendix D of the asymmetry block). It is
the thesis's own proposal and it is priced, not recommended, here.

## Q2. Is the stack secure enough to deploy?

Against the threat model as exercised: 43 of 43 applicable attacks are defended on every standard that can express the
operation (#28), and the one real vulnerability found, an authorisation gate where an authentication gate was needed in
the MOBI attestation path, was fixed at a cost of 77,584 execution gas (121,110 → 198,694, #28). What separates the
standards is not whether they defend but what they cannot express: recovery (ERC-4337 only), identity theft (the
transferable tokens), Sybil cost (zero on implicit creation) and VIN leakage (plaintext on four). Read the 60-cell
matrix in Appendix D before choosing; the N/A cells are the decision.

## Q3. Will it keep up with the traffic?

Yes, for the cached path, by a wide margin on this host. Verifying a pre-issued credential against cached state costs
0.142 ms per warm message [0.141, 0.143], 1.6× the PKI baseline (#27). On real SUMO traffic the identity cost is at most
7.3 % of any application's latency budget (C1 platoon control, 10 ms) and the hardware headroom runs from 8.5 (a
congested grid) to 46.7 (a highway warning) (#63). The headroom is a property of the application's load, not of the
cryptography: warm verify is 0.139–0.180 ms everywhere. What does not keep up is a design that reads the chain per
message: forty times the cached path (#37, §6.4).

## Q4. How stale may the cache be?

Exactly as stale as you let it. With a re-check every k messages a revoked identity is accepted for at most k − 1
further messages, measured at k = 1, 5, 25 (I3, #46), k = 1, 5, 30 (H-5, #66) and k = 1, 3, 10, 30 (K-1, #69). The
price list (CB-05-2): a re-check every message keeps 0.604 of platoon-control headroom and 0.381 of the grid's; every
tenth message keeps 0.876 and 0.789; every thirtieth 0.904 and 0.858. In seconds the exposure is set by the slowest
layer a receiver trusts (25 messages is 0.80 s at 30 Hz and 2.43 s at 10 Hz). There is no interval that keeps 0.90 of
the platoon's headroom and bounds exposure to one second on both layers (K-3 FAIL); choose which to give up. With no
re-check, a revoked platoon member is trusted to the end of the run (450 messages, 15 s) by every receiver that already
trusted it (H-6b), and a controller that does not check grants an intruder 55 greens a run and adds 1.70 s of waiting on
the cross streets (H-8, #67).

## Q5. What about the VIN?

Do not put it on chain in plaintext (four standards do as built) and do not hash it unsalted: a SHA-256 of a VIN with
a known manufacturer and model year is reversed in 3.58 s on one core (Z-E7, #62). A Groth16 proof that a VIN belongs to
a committed set costs 301,660 gas to verify on chain at admission (#58) and 18.42 ms off chain, so it belongs at
registration or session start, not per message (Z-E1, Z-E2). If verifiers may ask range questions about the VIN's
attributes, a custodian is needed: the undefended narrowing attack recovers the model year in five queries (Z-E5), the
custodian built here holds leakage to 3.0 bits and serves too few honest requests (70 % at worst; Z-E6 FAIL). That
trade is open.

## Q6. Will it interoperate?

Structurally, yes: 94.3 % on the W3C self-score and 335 of 336 external DID tests through one resolver and one issuer
(#4). The remaining mismatches are not fixable in the contracts: RDF canonicalisation and a registered cryptosuite have
no natural EVM-key form, and a resolver that does not read chain state cannot be scored on rotation or deactivation.

## Q7. How much of this transfers off this laptop?

Gas figures transfer exactly, under the conditions of §3.4 (same compiler, optimiser, inputs; 33 harness cells vary by
12-gas calldata steps and are flagged in Appendix C). Latency figures do not transfer as absolutes: the same arm run in
two sessions on the same host model gave SSI headroom 7.3 and 10.2 (amendment A1), and the same grid re-check gave 0.936
and 0.789 (K-4). Ratios paired within a session are what travel. The radio is ideal throughout; every latency is a lower
bound on the total.

⟦AUTHOR: whether this block replaces §7.2 or sits in Chapter 6; and the one recommendation you are willing to sign,
if any: the draft prices the hybrid and does not recommend it.⟧

⟦AUTHOR: for Q1's last row, the sentence on the 2020 CVIN NFT design in your words, since the ERC-721 lineage is yours.⟧
