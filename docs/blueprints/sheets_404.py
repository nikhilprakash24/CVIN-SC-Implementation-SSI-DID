"""BP-404 One guarantee, many assets · BP-405 Where the inheritance stops (Plan 2, phase P7).

BP-404 draws four kinds of transaction going through the same ledger machinery
(L1–L3) and the application barriers each adds on top. The value a chain
secures is a dated PARAMETER read from params.json, never a thesis result.

BP-405 lists the obligations the ledger does not discharge, what in this
repository discharges each, the evidence (data-bound), and the honest status,
including the gaps found in P5 (REPORT_P5_USE_CASES.md).
"""
import json
import pathlib

from bplib import *  # noqa: F401,F403
from data import D  # noqa: E402

PARAMS = json.loads((pathlib.Path(__file__).resolve().parent / "params.json").read_text())
REV = dict(rev="A", revisions=[("A", "INITIAL RELEASE (PLAN 2 P7)", "2026-12-12")], notes_width=1060)

STAGES = ["sign (secp256k1)", "chainId + nonce", "mempool / gossip", "ordered (L2)", "executed (EVM)", "finalized"]
ASSETS = [
    ("ETH TRANSFER", "value, native", "balance ≥ amount + gas · account nonce", "protocol rule, no contract"),
    ("STABLECOIN (ERC-20)", "value, contract", "token contract: balance / allowance / pause / blocklist", "the issuer's contract code"),
    ("GOVERNANCE VOTE", "control, contract", "proposal state · quorum · voting power snapshot · timelock", "the DAO's contract code"),
    ("VEHICLE IDENTITY OP", "identity, contract", "onlyOwner / role gate · claim digest · sticky revoke · VP challenge", "this thesis (BP-403, BP-405)"),
]


def p(key):
    v = PARAMS[key]
    return v["value"], v["as_of"], v["source"]


def bp404():
    s = Sheet("BP-404", "One guarantee, many assets",
              "A value transfer, a stablecoin transfer, a governance vote and a vehicle identity operation through identical ledger machinery",
              notes=["The middle block is shared, not copied: the same keys, mempool, validators, EVM and finality carry all four rows. The ledger cannot tell an identity operation from a payment (BP-402).",
                     "The right-hand column is NOT shared. Every contract-borne asset adds its own barriers in its own code, and a bug there is executed faithfully by the most secure ledger. For identity, that column is what this thesis measures.",
                     "Dollar figures are dated PARAMETERS from public aggregators (params.json), shown to size the claim 'the same machinery already secures this much'. They are not results, they move daily, and they do not mean any one record is protected by that sum (SECURITY_GUARANTEE_INHERITANCE §4)."],
              refs=["docs/blueprints/SECURITY_GUARANTEE_INHERITANCE.md · BP-402 (inheritance ladder) · BP-701/702 (what T1 rests on)",
                    "docs/blueprints/params.json — dated parameters and their sources",
                    "ethereum.org/developers/docs/transactions/ · eips.ethereum.org/EIPS/eip-155 · eip-1559"], **REV)
    x0, y0 = 70, 236
    rh = 92
    # shared machinery block
    mx0, mx1 = 400, 1020
    s.rect(mx0 - 10, y0 - 14, mx1 - mx0 + 20, rh * 4 + 20, sw=2.6, stroke=ACCENT, fill=GROUND_DK)
    s.text((mx0 + mx1) / 2, y0 - 22, "SHARED LEDGER MACHINERY — L1 · L2 · L3 (inherited, T1)", size=12, anchor="middle", weight="bold", color=ACCENT, spacing=1)
    sw_ = (mx1 - mx0) / len(STAGES)
    for j, st in enumerate(STAGES):
        cx = mx0 + j * sw_
        s.line(cx + sw_, y0 - 6, cx + sw_, y0 + rh * 4 - 4, stroke=LINE_FAINT, sw=0.8, dash="4,4") if j < len(STAGES) - 1 else None
        s.wrap(cx + sw_ / 2, y0 + rh * 4 + 22, st, width_chars=13, size=9.5, lh=11, anchor="middle", mono=True, color=ACCENT)
    for i, (name, kind, barrier, owner) in enumerate(ASSETS):
        yy = y0 + i * rh
        hot = i == 3
        c = OK if hot else LINE
        s.rect(x0, yy, 300, rh - 16, sw=2.2 if hot else 1.6, stroke=c)
        s.text(x0 + 10, yy + 24, name, size=12, weight="bold", color=c)
        s.text(x0 + 10, yy + 44, kind, size=10, mono=True, color=LINE_SOFT)
        s.arrow(x0 + 300, yy + (rh - 16) / 2, mx0 - 10, yy + (rh - 16) / 2, stroke=c, head=8)
        # lane through the shared block
        for j in range(len(STAGES)):
            cx = mx0 + j * sw_ + sw_ / 2
            s.circle(cx, yy + (rh - 16) / 2, 5, stroke=c, fill=c if hot else GROUND_DK)
        s.line(mx0 + sw_ / 2, yy + (rh - 16) / 2, mx1 - sw_ / 2, yy + (rh - 16) / 2, stroke=c, sw=1.2)
        s.arrow(mx1 + 10, yy + (rh - 16) / 2, 1060, yy + (rh - 16) / 2, stroke=c, head=8)
        s.rect(1060, yy, 490, rh - 16, sw=1.8, stroke=WARN if not hot else OK, dash="6,4")
        s.text(1070, yy + 20, "APPLICATION BARRIERS (not inherited)", size=9, mono=True, color=LINE_SOFT)
        s.wrap(1070, yy + 38, barrier, width_chars=66, size=10, lh=13, mono=True, color=c)
        s.text(1540, yy + rh - 24, f"owned by: {owner}", size=9, anchor="end", mono=True, color=LINE_SOFT)
    # parameter panel
    py = y0 + rh * 4 + 50
    s.section_label(x0, py, "PARAMETERS — WHAT THIS MACHINERY ALREADY CARRIES ON ETHEREUM L1 (dated, not results)", color=ACCENT)
    rows = []
    for key, lab in (("eth_stablecoins_usd_bn", "stablecoins issued on Ethereum"), ("eth_defi_tvl_usd_bn", "DeFi total value locked on Ethereum"),
                     ("eth_market_cap_usd_bn", "ETH market capitalisation")):
        v, d, src = p(key)
        rows.append((lab, f"≈ ${v:,.1f} B" if v < 100 else f"≈ ${v:,.0f} B", d, src.split(";")[0][:64]))
    s.table(x0, py + 14, [("QUANTITY", 290), ("VALUE (param)", 150), ("AS OF", 110), ("SOURCE", 460)], rows, size=10, lh=21,
            cell_colors=lambda ri, ci, v: ACCENT if ci == 1 else None)
    s.lines(x0, py + 116, ["Read as: assets valued in the hundreds of billions of dollars already pass through these six stages (the figures overlap:",
                           "TVL includes some stablecoins, so do not add them). A vehicle identity op takes the same six; only the right-hand column differs."], size=10, lh=15, mono=True, color=OK)
    return s


def bp405():
    rows = [
        ("authorization logic", "G1 G4", "onlyOwner / role gates per substrate", f"{D('sec.total')} applicable defended, {D('sec.cells')} cells (#28)", "MEASURED", "BP-403"),
        ("claim signature binding", "G2", "digest binds registry · identity · topic · data", f"attestEvent fixed {D('attest.before')} → {D('attest.now')} gas (#28)", "MEASURED", "BP-205, BP-110"),
        ("payload replay", "G3", "registry nonce · VP challenge + domain · P1 key", f"signature-replay column {D('sec.col5.total')} (#28); VC negatives (28 tests)", "MEASURED", "BP-203"),
        ("  … in the use-case suite", "G3", "same, in end-to-end flows", "no forged or replayed credential submitted in UC 1–12", "GAP", "BP-305…314"),
        ("cache freshness", "—", "freshness-k refresh, staleness ≤ k − 1 msgs", f"knee k ≈ {D('fk.knee')}: revocation lag ≤ {D('fk.knee.stale_s')} (#32)", "MEASURED", "BP-302, BP-502"),
        ("verifier correctness", "T4", "conformance to DID Core / VC DM", f"internal {D('w3c.score')} (#4) · external {D('w3c.ext')} (#24)", "PARTIAL", "BP-202"),
        ("key recovery", "G6", "guardian slot (ERC-4337 only)", "recovery cell DEFENDED on ERC-4337 only (matrix)", "PARTIAL", "BP-112"),
        ("key custody (HSM)", "T3", "—", "out of scope; assumed", "ASSUMED", "BP-703"),
        ("issuer honesty at t = 0", "T2", "—", "not detectable by any substrate; assumed", "ASSUMED", "BP-401"),
        ("owner consent on transfer (baseline)", "G1", "centralized registry", "transfer_ownership checks vehicle exists only", "GAP", "BP-313"),
        ("signature-scheme migration", "—", "—", "ECDSA deprecated after 2030, disallowed after 2035 (IR 8547)", "OPEN", "BP-703"),
    ]
    s = Sheet("BP-405", "Where the inheritance stops",
              "Every obligation the ledger does not discharge, what in this repository discharges it, the evidence, and its honest status",
              notes=["Above the waterline (BP-001) the guarantee is the application's own. Each row is one obligation; 'discharged by' names the mechanism, 'evidence' the result of record (data-bound through data.py), 'status' how far the evidence actually reaches.",
                     "MEASURED = an executed test or experiment shows it. PARTIAL = shown for some substrates or some of the property. ASSUMED = stated in THREAT_MODEL §3 and not tested. GAP = a place where the repository claims more than its code shows (REPORT_P5_USE_CASES.md). OPEN = a known future obligation.",
                     "The defensible sentence is BP-402's: the same guarantee as a $2B transfer up to the waterline; above it, the rows on this sheet, with their status as drawn."],
              refs=["docs/THREAT_MODEL.md §3–§6 · docs/blueprints/SECURITY_GUARANTEE_INHERITANCE.md §3",
                    "docs/blueprints/REPORT_P5_USE_CASES.md (the two GAP rows) · AUDIT_REV_B.md / AUDIT_REV_C.md",
                    "evidence values: docs/blueprints/data.py → results of record (#4, #24, #28, #32)"], **REV)
    x0, y0 = 70, 236
    col = {"MEASURED": OK, "PARTIAL": ACCENT, "ASSUMED": LINE_SOFT, "GAP": WARN, "OPEN": WARN}
    s.table(x0, y0, [("OBLIGATION", 270), ("GOAL", 70), ("DISCHARGED BY", 330), ("EVIDENCE (result of record)", 470), ("STATUS", 110), ("SHEET", 130)],
            rows, size=10, lh=30, cell_colors=lambda ri, ci, v: col.get(v) if ci == 4 else (WARN if rows[ri][4] == "GAP" and ci == 0 else None))
    # tally
    ty = y0 + 30 * (len(rows) + 1) + 30
    counts = {k: sum(1 for r in rows if r[4] == k) for k in col}
    xx = x0
    for k, n in counts.items():
        s.rect(xx, ty, 180, 46, sw=1.8, stroke=col[k], fill=GROUND_DK)
        s.text(xx + 90, ty + 22, str(n), size=18, anchor="middle", weight="bold", mono=True, color=col[k])
        s.text(xx + 90, ty + 39, k, size=9, anchor="middle", mono=True, color=col[k])
        xx += 196
    s.text(x0, ty + 74, "Inherited from the ledger: ordering, finality, immutable history, deterministic execution, tx-level replay protection, liveness (BP-402 detail B). Everything else is a row here.", size=10, mono=True, color=LINE_SOFT)
    return s


SHEETS = [bp404, bp405]
