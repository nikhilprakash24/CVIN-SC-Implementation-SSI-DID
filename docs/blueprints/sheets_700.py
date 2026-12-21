"""BP-701 … BP-703 — the decks below the waterline (Plan 2, phase P6).

BP-001 draws L0–L2 as an assumed trust base (THREAT_MODEL T1). These sheets open
those decks up. They are CONTEXT: nothing on them is implemented or measured in
this repository, and every sheet says so in a band across the drawing.

Sources are primary or first-party only, and volatile figures (client shares,
total stake, validator counts) are deliberately not drawn:
  * Ethereum consensus specs, phase0 beacon-chain (SECONDS_PER_SLOT = 12,
    SLOTS_PER_EPOCH = 32) — github.com/ethereum/consensus-specs
  * ethereum.org — Gasper; client diversity; proof-of-stake attacks and defence
  * SEC 1 / SEC 2 (secp256k1); FIPS 180-4 / FIPS 202 (SHA-2 / SHA-3 family)
  * NIST FIPS 203 / 204 / 205 (2024); NIST IR 8547 final (2026-10-27)
"""
from bplib import *  # noqa: F401,F403

BANNER = "CONTEXT — NOT IMPLEMENTED OR MEASURED IN THIS REPOSITORY (trust base T1, THREAT_MODEL §3)"
REV = dict(rev="A", revisions=[("A", "INITIAL RELEASE (PLAN 2 P6)", "2026-12-12")], notes_width=1060)


def banner(s, y=222):
    s.hatch_rect(60, y, 1490, 30)
    s.rect(60, y, 1490, 30, sw=1.6, stroke=WARN)
    s.text(805, y + 20, BANNER, size=12, anchor="middle", weight="bold", color=WARN, spacing=1)


def bp701():
    s = Sheet("BP-701", "Consensus and finality — deck L2", "What 'T1 chain integrity' means on a proof-of-stake EVM chain, and what the testbed actually ran",
              notes=["Gasper = LMD-GHOST fork choice + Casper FFG finality. Only epoch-boundary blocks (checkpoints) are justified and finalized; each step needs attestations from validators holding ≥ 2/3 of total stake.",
                     "Reverting a finalized block requires validators holding ≥ 1/3 of stake to sign conflicting votes, which slashing destroys: finality is economic, not probabilistic. If more than 1/3 stays offline, finality stalls and the inactivity leak drains the absent stake until 2/3 is restored.",
                     "Every M1 number in this repository comes from Hardhat in-process automine: one node, one block per transaction, no fork choice, no finality gadget, no reorgs. T1 holds there trivially. The public-testnet run (M2, Sepolia) that would exercise real consensus is authored but not executed."],
              refs=["github.com/ethereum/consensus-specs — specs/phase0/beacon-chain.md (SECONDS_PER_SLOT, SLOTS_PER_EPOCH)",
                    "ethereum.org/developers/docs/consensus-mechanisms/pos/gasper/ · …/pos/attack-and-defense/",
                    "1_blockchain-identity/SEPOLIA_VALIDATION.md (M2, unrun) · docs/MEASUREMENT_CONDITIONS.md (M1 = Hardhat local)"], **REV)
    banner(s)
    # timeline of slots / epochs / checkpoints
    x0, y0 = 80, 300
    s.section_label(x0, y0, "DETAIL A — SLOTS, EPOCHS AND THE TWO-STEP FINALITY OF A CHECKPOINT")
    ew = 440
    for e in range(3):
        ex = x0 + e * ew
        s.rect(ex, y0 + 30, ew - 10, 60, sw=1.6)
        s.text(ex + 8, y0 + 48, f"epoch N{'+' + str(e) if e else ''}", size=11, weight="bold", mono=True)
        for k in range(32):
            sx = ex + 8 + k * ((ew - 26) / 32)
            s.rect(sx, y0 + 58, (ew - 26) / 32 - 2, 22, sw=0.6, stroke=LINE_SOFT)
        s.rect(ex + 6, y0 + 55, 14, 28, sw=2.2, stroke=ACCENT)  # checkpoint = first slot
        s.text(ex + 13, y0 + 108, "checkpoint", size=9, anchor="middle", mono=True, color=ACCENT)
    s.text(x0 + 3 * ew - 6, y0 + 48, "32 slots × 12 s = 6.4 min per epoch", size=10, anchor="end", mono=True, color=LINE_SOFT)
    lab = [("justified", "≥ 2/3 stake attests to it"), ("finalized", "the next checkpoint is justified on top of it"), ("", "")]
    s.arrow(x0 + 13, y0 + 120, x0 + ew + 13, y0 + 120, stroke=OK, label="supermajority link ≥ 2/3", lsize=10, loff=14)
    s.arrow(x0 + ew + 13, y0 + 150, x0 + 2 * ew + 13, y0 + 150, stroke=OK, label="supermajority link ≥ 2/3", lsize=10, loff=14)
    s.text(x0 + 13, y0 + 190, "checkpoint N: justified, then finalized when N+1 is justified on it — ≈ 2 epochs ≈ 12.8 min after its slot under normal participation", size=10.5, mono=True, color=OK)

    # what each step gives the identity system
    y1 = y0 + 230
    s.section_label(x0, y1, "DETAIL B — WHAT AN IDENTITY OPERATION HAS AT EACH STAGE (same as a value transfer, BP-402)")
    rows = [("in mempool", "nothing: can be dropped, replaced or reordered", "A1 can front-run or censor; never trust"),
            ("in a block (head)", "included, but the fork choice can still reorg it", "resolver reads here are tentative"),
            ("justified", "≥ 2/3 stake has attested", "a revert now needs ≥ 1/3 stake to equivocate"),
            ("finalized", "irreversible without destroying ≥ 1/3 of stake", "the inherited guarantee T1 (BP-402)")]
    s.table(x0, y1 + 14, [("STAGE", 190), ("STATUS OF THE TRANSACTION", 470), ("MEANING FOR A VEHICLE IDENTITY RECORD", 540)], rows, size=10, lh=22,
            cell_colors=lambda ri, ci, v: (OK if ri == 3 else (WARN if ri == 0 else None)) if ci == 0 else None)
    s.rect(x0, y1 + 150, 1200, 50, sw=1.4, stroke=ACCENT, fill=GROUND_DK)
    s.text(x0 + 10, y1 + 170, "Design consequence: a verifier that must not be reorged reads at the finalized block, ≈ 13 min behind the head. That is", size=10.5, mono=True, color=ACCENT)
    s.text(x0 + 10, y1 + 187, "another reason the V2V path verifies off-chain from a cache (BP-302): the safety budget is 100 ms, finality is minutes.", size=10.5, mono=True, color=ACCENT)
    return s


def bp702():
    s = Sheet("BP-702", "Network and people — deck L1", "Who runs the chain the identities live on, who could halt or censor it, and what protects against them",
              notes=["Each node runs two clients: an execution client (EVM, state, mempool; devp2p) and a consensus client (beacon chain, attestations; libp2p gossip). Validators are keys with stake, run by operators, attached to a consensus client.",
                     "Client diversity is a safety property: a bug in a client used by ≥ 2/3 of validators could finalize an invalid chain, and validators stuck on it face slashing to leave. ethereum.org recommends no client above 1/3. Live shares change and are not drawn here.",
                     "Changes to the rules (hard forks) are adopted by node operators running new client releases after the EIP process; no single party can change the EVM a registry runs on, and none can rewrite finalized history without the stake cost on BP-701."],
              refs=["ethereum.org/developers/docs/nodes-and-clients/ · …/nodes-and-clients/client-diversity/",
                    "ethereum.org/developers/docs/networking-layer/ (devp2p, libp2p, gossip) · eips.ethereum.org/EIPS/eip-1 (EIP process)",
                    "docs/THREAT_MODEL.md §6 (consensus-level and governance attacks out of scope)"], **REV)
    banner(s)
    x0, y0 = 80, 300
    s.section_label(x0, y0, "DETAIL A — ONE NODE, TWO CLIENTS, ONE OR MORE VALIDATOR KEYS")
    s.box(x0, y0 + 20, 330, 130, "EXECUTION CLIENT", ["EVM: runs the identity registries", "state trie, mempool", "devp2p: tx + block gossip", "Engine API ↕"], bsize=10)
    s.box(x0 + 360, y0 + 20, 330, 130, "CONSENSUS CLIENT", ["beacon chain, fork choice", "attestations, finality", "libp2p gossipsub", "Engine API ↕"], bsize=10)
    s.box(x0 + 720, y0 + 20, 260, 130, "VALIDATOR KEYS", ["stake-bearing keys", "propose / attest", "slashable if they", "double-vote"], bsize=10, stroke=ACCENT)
    s.arrow(x0 + 330, y0 + 85, x0 + 360, y0 + 85, both=True, head=7)
    s.arrow(x0 + 690, y0 + 85, x0 + 720, y0 + 85, both=True, head=7)
    s.box(x0 + 1010, y0 + 20, 400, 130, "OPERATORS (people and organisations)", ["home stakers, staking services, exchanges,", "institutions; each chooses client software,", "hosting, and when to upgrade", "→ concentration here is the L1 risk"], bsize=10, stroke=LINE_SOFT)
    # who could do what
    y1 = y0 + 190
    s.section_label(x0, y1, "DETAIL B — WHO CAN AFFECT A VEHICLE IDENTITY RECORD, AND THE BOUND ON IT")
    rows = [("block proposer (one slot)", "exclude or reorder a tx for that slot", "next proposer includes it; 12 s delay per censoring slot"),
            ("operators with > 1/3 stake", "stall finality (stay offline)", "inactivity leak drains them until 2/3 online again"),
            ("operators with ≥ 1/3 stake", "conflicting finality", "requires equivocation: ≥ 1/3 stake slashed"),
            ("operators with ≥ 2/3 stake", "finalize their chosen valid history (e.g. censor)", "full nodes still reject invalid blocks; recourse is the social layer"),
            ("buggy client with ≥ 2/3 share", "finalize an invalid chain by accident", "client diversity below 1/3 keeps this impossible"),
            ("rule change (hard fork)", "change EVM semantics or gas", "EIP process + operators choose to upgrade; not unilateral")]
    s.table(x0, y1 + 14, [("ACTOR", 300), ("WHAT THEY COULD DO", 380), ("WHAT BOUNDS IT", 720)], rows, size=10, lh=22,
            cell_colors=lambda ri, ci, v: WARN if ci == 1 else None)
    s.text(x0, y1 + 190, "None of these rows is specific to identity: a $2B transfer and a changeOwner face the same actors and the same bounds (BP-402). The thesis scope stops above this deck.", size=10, mono=True, color=ACCENT)
    return s


def bp703():
    s = Sheet("BP-703", "Compute, keys and energy — deck L0", "The computational-boundedness assumption under every signature in the set, and the dated change coming to it",
              notes=["Every guarantee on BP-101 assumes an adversary who cannot solve the elliptic-curve discrete logarithm on secp256k1 (≈ 128-bit classical security, SEC 2) or find preimages of keccak256 / SHA-256. THREAT_MODEL §2 states this; the thesis does not test it.",
                     "A cryptographically relevant quantum computer running Shor's algorithm would break ECDSA / secp256k1 (key recovery from a public key). Hash preimage resistance degrades only quadratically (Grover): keccak256 / SHA-256 keep ≈ 128-bit preimage security.",
                     "NIST published ML-KEM, ML-DSA and SLH-DSA (FIPS 203 / 204 / 205, 2024). NIST IR 8547 (final, 2026-10-27) deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035. A vehicle built in 2027 is on the road past 2035."],
              refs=["SEC 2 v2 (secp256k1 parameters) · FIPS 180-4 (SHA-2) · FIPS 202 (SHA-3 / Keccak family)",
                    "NIST FIPS 203, 204, 205 (Aug 2024) · NIST IR 8547 final (csrc.nist.gov/pubs/ir/8547/final)",
                    "docs/THREAT_MODEL.md §2 (bounded adversary), §6 (HSM / side channels out of scope)"], **REV)
    banner(s)
    x0, y0 = 80, 300
    s.section_label(x0, y0, "DETAIL A — WHERE KEYS LIVE AND WHAT EACH ONE CONTROLS (key custody T3 is out of scope)")
    keys = [("vehicle / owner key", "controls the DID (changeOwner, delegates)", "HSM / secure element in the vehicle (assumed)"),
            ("delegate (session) key", "signs BSMs at 10 Hz (BP-302)", "rotated via addDelegate TTL"),
            ("issuer key", "signs VCs; manufacturer / DMV / insurer", "organisational HSM (assumed)"),
            ("validator key (L1)", "secures the chain itself", "operator infrastructure (BP-702)")]
    s.table(x0, y0 + 14, [("KEY", 230), ("WHAT IT CONTROLS", 420), ("WHERE IT SHOULD LIVE", 450)], keys, size=10, lh=22)
    # quantum table
    y1 = y0 + 150
    s.section_label(x0, y1, "DETAIL B — EACH PRIMITIVE ON BP-101 AGAINST A CRYPTOGRAPHICALLY RELEVANT QUANTUM COMPUTER")
    rows = [("secp256k1 ECDSA sign / ecrecover", "BP-101 ②③④", "broken (Shor: private key from public key)", "replace: ML-DSA (FIPS 204) or SLH-DSA (FIPS 205)"),
            ("EIP-191 / EIP-155 envelope", "BP-101 ⑤", "unaffected (a format), but wraps an ECDSA signature", "follows the signature scheme"),
            ("keccak256, SHA-256", "BP-101 ①⑦", "weakened only quadratically (Grover)", "keep 256-bit outputs"),
            ("HKDF-SHA256, AES-256-GCM", "BP-101 ⑧⑨", "symmetric: ≈ 128-bit remains", "keep 256-bit keys"),
            ("canonical JSON, nonce, time", "BP-101 ⑥⑩⑪", "not cryptographic", "no change")]
    s.table(x0, y1 + 14, [("PRIMITIVE", 300), ("SHEET", 120), ("QUANTUM IMPACT", 400), ("REPLACEMENT PATH", 470)], rows, size=10, lh=22,
            cell_colors=lambda ri, ci, v: (WARN if ri == 0 else (OK if ri in (2, 3) else None)) if ci == 2 else None)
    # timeline
    y2 = y1 + 175
    s.section_label(x0, y2, "DETAIL C — THE DATED HORIZON (NIST IR 8547 final)")
    tx0, tx1 = x0 + 20, x0 + 1250
    yrs = list(range(2024, 2041))
    px = lambda yv: tx0 + (tx1 - tx0) * (yv - 2024) / (2040 - 2024)
    s.line(tx0, y2 + 50, tx1, y2 + 50, sw=1.4)
    for yv in yrs:
        s.line(px(yv), y2 + 44, px(yv), y2 + 56, sw=0.8, stroke=LINE_SOFT)
        if yv % 2 == 0:
            s.text(px(yv), y2 + 72, str(yv), size=9, anchor="middle", mono=True, color=LINE_SOFT)
    for yv, lab, c in ((2024, "FIPS 203/204/205", OK), (2026.8, "IR 8547 final", LINE), (2030, "ECDSA deprecated", ACCENT), (2035, "ECDSA disallowed", WARN)):
        s.circle(px(yv), y2 + 50, 6, stroke=c, fill=c)
        s.text(px(yv), y2 + 32, lab, size=10, anchor="middle", mono=True, color=c, weight="bold")
    s.rect(px(2027), y2 + 84, px(2042) - px(2027) if px(2042) < 1560 else 1540 - px(2027), 22, sw=1.2, stroke=ACCENT)
    s.text(px(2027) + 8, y2 + 99, "a vehicle registered in 2027 with a 15-year life (BP-304) is on the road through 2042 →", size=9.5, mono=True, color=ACCENT)
    s.text(x0, y2 + 130, "Consequence: the identity layer needs a signature-scheme migration path (a delegate or controller key of a new type), not only key rotation.", size=10, mono=True, color=ACCENT)
    return s


SHEETS = [bp701, bp702, bp703]
