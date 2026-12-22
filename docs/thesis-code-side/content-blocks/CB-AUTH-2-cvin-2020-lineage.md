---
id: CB-AUTH-2-cvin-2020-lineage
kind: author-input
extends: Ch. 1 §1.1, Ch. 2 §2.3
sources: [the 2020 CVIN paper [@prakash2020cvin]; cvin-sc U1 §1.2]
status: open
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 2
---

# The 2020 CVIN architecture and what it assumed about identity

⟦AUTHOR: from the paper, in your words: the network-level architecture, the Hyperledger Indy/Aries framing, the MOBI
VID alignment, the AURORA testbed, and the sentence that identity was assumed as given. Cite figure and section
numbers of the paper so the hub's [VERIFY-AT-SOURCE] markers can be closed.⟧

⟦AUTHOR: what has changed since 2020 that you want stated (W3C recommendations, ERC-4337, ERC-8004, Indy-on-Besu,
agents), with dates you have checked.⟧

## Starting point taken from the hub's U1 draft (v2.0), for you to confirm or replace

The hub's unified introduction already carries the lineage statement in its words; the sentences below are quoted so
the two repositories do not drift, and every claim about the 2020 paper still carries the hub's own [VERIFY-AT-SOURCE]
marker until you confirm it against the paper.

> CVIN was introduced by the present author and his supervisors in 2020 as an architecture for managing vehicular
> information exchange [@prakash2020cvin]. It established the network-level architecture within which vehicles,
> infrastructure and back-office services exchange information; it did not specify the identity layer.

> The 2020 architecture was framed around the Hyperledger Indy and Aries stack, aligned with the MOBI Vehicle Identity
> standard [@mobi2021vid], and identified the AURORA connected-vehicle testbed at the University of British Columbia as
> its intended evaluation environment [@prakash2020cvin] [VERIFY-AT-SOURCE].

> The present work departs from the 2020 work in three respects, stated in order of weight. It produces a formal
> specification rather than an architecture proposal […]

What the implementation side adds to that statement, and which only you can confirm: that the ERC-721 lineage in this
repository (`CVIN_NFT_DID_ERC721.sol`, its monolithic variant) is the 2020 design's identity sketch carried forward and
kept out of the comparison as lineage (Ch. 4 §4.2.2, CB-04-1); and that the move from an Indy/Aries framing to
Ethereum standards is the decision Chapter 2 §2.3 should state with its date.

Placement: a new §1.2 in 01_introduction.md (the draft has none) and a sentence in 02_background.md §2.3. The hub's
Figure 1.2 (lineage and extension boundary) would be shared, not redrawn.
