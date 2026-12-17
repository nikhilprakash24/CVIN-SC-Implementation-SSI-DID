"""BP-100 — Primitive and function atlas (Plan 2, phase P3).

One sheet, three tiers, every edge drawn:
  top     catalogue operations (CVIN-DATA-COLLECTION-FRAMEWORK §2, §2.2c)
  middle  the twelve basic-set functions F1–F12 (IMinimalSSI; BP-104)
  bottom  the primitives they are built from (BP-101 crypto, BP-102 EVM)

op → function edges come from the basic-set mapping (BASIC_ID_SET_EXTENSION §2.1,
the same FSET table BP-104 draws). function → primitive edges are the primitives
each function's realisation executes, read from the code:
  * ERC-1056 EthereumDIDRegistry and CVINCombinedIdentity for F1–F4, F7, F9, F11, F12
  * CVINVehicleAccount (ERC-4337) / CVINVehicleERC725XY for F10 execute
  * vc_issuer.py / vc_holder.py / vc_verifier.py for F5, F6, F8: proofs are
    EIP-191 over sha256(canonical JSON); selective-disclosure digests are
    sha256(salt || name || canonical(value)) — SHA-256, not keccak256
  * birth_certificate.py for the MOBI VIN-privacy parts of F5 (SHA-256, HKDF, AES-GCM)
The incidence matrix in the lower left carries the same edges as a table, so the
sheet stays readable when printed small.
"""
from bplib import *  # noqa: F401,F403

# ---------------------------------------------------------------- primitives
# (id, two-line label, source sheet/balloon, family)
PRIMS = [
    ("k1", "keccak256", "", "101/1", "crypto"),
    ("k2", "secp256k1", "keypair", "101/2", "crypto"),
    ("k3", "ECDSA", "sign", "101/3", "crypto"),
    ("k4", "ecrecover", "(= 102/8)", "101/4", "crypto"),
    ("k5", "EIP-191", "+ EIP-155", "101/5", "crypto"),
    ("k6", "canonical", "JSON", "101/6", "crypto"),
    ("k7", "SHA-256", "", "101/7", "crypto"),
    ("k8", "HKDF", "SHA-256", "101/8", "crypto"),
    ("k9", "AES-256", "GCM", "101/9", "crypto"),
    ("k10", "nonce /", "challenge", "101/10", "crypto"),
    ("k11", "time /", "TTL", "101/11", "crypto"),
    ("e1", "SSTORE", "0 → x", "102/1", "evm"),
    ("e2", "SSTORE", "x → y", "102/2", "evm"),
    ("e3", "LOG", "(event)", "102/3", "evm"),
    ("e4", "calldata", "", "102/4", "evm"),
    ("e5", "SLOAD", "", "102/5", "evm"),
    ("e6", "CREATE", "(deploy)", "102/6", "evm"),
    ("e7", "CALL", "", "102/7", "evm"),
    ("e9", "msg.sender", "", "102/9", "evm"),
    ("e10", "tx", "intrinsic", "102/10", "evm"),
]

# ---------------------------------------------------------------- functions
# (F, set, short name, primitives executed, why — one phrase per edge group)
FUNCS = [
    ("F1", "A", "createDID", ["k2", "k1", "e1", "e3", "e6", "e10"], "address = keccak(pk); VIN binding / per-identity deploy"),
    ("F2", "A", "resolve", ["e5", "e3", "k11"], "owner/changed reads; getLogs walk; validTo filter"),
    ("F3", "A", "changeOwner", ["e9", "e1", "e3", "k4", "k5", "k10"], "owner gate; owners map; signed variant"),
    ("F4", "A", "delegates", ["e9", "e1", "e3", "k11"], "delegates[id][type][addr] = expiry"),
    ("F9", "A", "attributes", ["e9", "e3", "e2", "e4"], "event-only value; changed pointer"),
    ("F10", "A", "execute", ["e7", "e9", "k4", "k10"], "account CALL; userOp sig + nonce"),
    ("F11", "A", "deactivate", ["e9", "e3", "e2"], "attribute flag / owner change"),
    ("F12", "A", "relay (U5)", ["k3", "k5", "k4", "k10", "k1"], "owner signs, relayer submits"),
    ("F5", "B", "issueCredential", ["k6", "k7", "k5", "k3", "e3", "k8", "k9"], "EIP-191(sha256(canonical)); MOBI VIN privacy"),
    ("F6", "B", "verifyCredential", ["k6", "k7", "k5", "k4", "k11", "e5"], "offline recovery; status read"),
    ("F7", "B", "revokeCredential", ["e9", "e3", "e1"], "event revoke; sticky revoke slot (CVIN)"),
    ("F8", "B", "createPresentation", ["k3", "k10", "k7", "k5", "e3", "k11"], "challenge+domain; P1 anchor 300 s"),
]

# ---------------------------------------------------------------- operations
# (op, function it realises, extra functions it also serves)
OPS = [
    ("C1", "F1", []), ("C2", "F1", []),
    ("R1", "F2", []), ("R2", "F2", []), ("R3", "F2", []),
    ("U1", "F3", []), ("U4", "F3", []),
    ("U2", "F4", []), ("D1", "F4", []), ("R4", "F4", ["F6"]),
    ("U3", "F9", []), ("D2", "F9", []),
    ("X1", "F10", []), ("D3", "F11", []), ("U5", "F12", []),
    ("V1", "F5", []), ("V2", "F5", []), ("V3", "F5", []),
    ("V4", "F6", []), ("V6", "F6", []), ("V5", "F7", []), ("P1", "F8", []),
]
OP_NAMES = {"C1": "create", "C2": "create+attrs", "R1": "owner", "R2": "by VIN", "R3": "document", "R4": "verify key",
            "U1": "rotate", "U4": "transfer", "U2": "add deleg.", "D1": "revoke del.", "U3": "set attr", "D2": "revoke attr",
            "X1": "execute", "D3": "deactivate", "U5": "meta-tx", "V1": "issuer key", "V2": "sign VC", "V3": "anchor",
            "V4": "verify", "V6": "status", "V5": "revoke", "P1": "present"}


def bp100():
    WID, HEI = 2400, 1500
    s = Sheet("BP-100", "Primitive and function atlas",
              "Every catalogue op → the basic-set function it realises → the primitives that function executes",
              width=WID, height=HEI, notes_width=980, rev="A",
              revisions=[("A", "INITIAL RELEASE (PLAN 2 P3)", "2026-11-29")],
              notes=["Read bottom-up: about twenty primitives (BP-101 crypto, BP-102 EVM) compose twelve functions (BP-104), which twenty-two catalogue operations realise and measure.",
                     "op → function edges: BASIC_ID_SET_EXTENSION §2.1. function → primitive edges: the code path of the realisation (ERC-1056 / CVIN registries, ERC-4337 account, the Python VC layer, MOBI VID birth certificate). Edges are structural; no measured value is drawn.",
                     "VC proofs and disclosure digests use SHA-256 (vc_issuer.py), not keccak256. ecrecover is one primitive whether run on-chain (precompile 102/8) or off-chain (coincurve).",
                     "White edges: Set A (identity and keys). Amber edges: Set B (credentials). The matrix (lower left) carries the same edges as a table; the 'used by' count under each primitive is its fan-in."],
              refs=["docs/BASIC_ID_SET_EXTENSION.md §2.1 · docs/CVIN-DATA-COLLECTION-FRAMEWORK.md §2, §2.2c",
                    "contracts/ERC1056/EthereumDIDRegistry.sol · CVINCombined/CVINCombinedIdentity.sol · ERC4337/CVINVehicleAccount.sol",
                    "2_w3c-ssi-layer/verifiable-credentials/vc_issuer.py, vc_verifier.py · mobi-vid/birth_certificate.py"])
    x0, x1 = 230, WID - 70

    # ---- tier labels
    for y, t, sub in ((268, "OPERATIONS", "catalogue ops"), (575, "FUNCTIONS", "IMinimalSSI F1–F12"),
                      (868, "PRIMITIVES", "BP-101 · BP-102")):
        s.text(70, y, t, size=15, weight="bold", spacing=2)
        s.text(70, y + 18, sub, size=9, mono=True, color=LINE_SOFT)

    # ---- positions
    def spread(n, a, b):
        step = (b - a) / n
        return [a + step * (i + 0.5) for i in range(n)]

    fx = dict(zip([f[0] for f in FUNCS], spread(len(FUNCS), x0, x1)))
    px = dict(zip([p[0] for p in PRIMS], spread(len(PRIMS), x0, x1)))
    # ops sit above their function, spread within the function's column
    groups = {}
    for op, f, _ in OPS:
        groups.setdefault(f, []).append(op)
    colw = (x1 - x0) / len(FUNCS)
    ox, ow = {}, {}
    for f, ops in groups.items():
        xs = spread(len(ops), fx[f] - colw / 2 + 4, fx[f] + colw / 2 - 4)
        ox.update(zip(ops, xs))
        for o in ops:
            ow[o] = min(74, (colw - 8) / len(ops) - 6)

    OY, OH, OW = 240, 46, 74
    FY, FH, FW = 540, 74, 168
    PY, PH, PW = 840, 66, 100
    setof = {f[0]: f[1] for f in FUNCS}
    col = lambda st: ACCENT if st == "B" else LINE_SOFT

    # ---- edges first (under the nodes)
    for op, f, extra in OPS:
        for ff in [f] + extra:
            s.line(ox[op], OY + OH, fx[ff], FY, stroke=col(setof[ff]), sw=1.3 if ff == f else 1.0,
                   dash=None if ff == f else "5,4", opacity=0.85)
    fan = {p[0]: 0 for p in PRIMS}
    for F, st, _, prims, _ in FUNCS:
        for k in prims:
            fan[k] += 1
            xa, ya, xb, yb = fx[F], FY + FH, px[k], PY
            s.add(f'<path d="M {xa:.1f} {ya} C {xa:.1f} {ya + 110} {xb:.1f} {yb - 110} {xb:.1f} {yb}" fill="none" '
                  f'stroke="{col(st)}" stroke-width="1.1" opacity="0.55"/>')

    # ---- set brackets
    split = (fx["F12"] + fx["F5"]) / 2
    s.line(split, 205, split, PY - 30, stroke=LINE_FAINT, sw=1.0, dash="10,6")
    s.text((x0 + split) / 2, 222, "SET A — IDENTITY AND KEYS (ISetA)", size=11, anchor="middle", weight="bold", spacing=2, color=LINE_SOFT)
    s.text((split + x1) / 2, 222, "SET B — CREDENTIALS (ISetB)", size=11, anchor="middle", weight="bold", spacing=2, color=ACCENT)

    # ---- op nodes
    for op, f, _ in OPS:
        c = col(setof[f])
        w = ow[op]
        s.rect(ox[op] - w / 2, OY, w, OH, stroke=c, sw=1.6, fill=GROUND_DK)
        s.text(ox[op], OY + 19, op, size=13, anchor="middle", weight="bold", mono=True, color=c)
        s.text(ox[op], OY + 36, OP_NAMES[op][: int(w / 5.4)], size=8.5, anchor="middle", mono=True, color=LINE_SOFT)

    # ---- function nodes
    for F, st, name, prims, why in FUNCS:
        c = col(st)
        s.rect(fx[F] - FW / 2, FY, FW, FH, stroke=c, sw=2.4, fill=GROUND_DK)
        s.text(fx[F] - FW / 2 + 8, FY + 22, F, size=15, weight="bold", mono=True, color=c)
        s.text(fx[F] - FW / 2 + (46 if len(F) == 2 else 52), FY + 22, name, size=10.5 if len(name) > 15 else 11, weight="bold")
        s.wrap(fx[F] - FW / 2 + 8, FY + 40, why, width_chars=31, size=8.5, lh=10.5, mono=True, color=LINE_SOFT)

    # ---- primitive nodes
    sep = (px["k11"] + px["e1"]) / 2
    s.text((x0 + sep) / 2, PY + PH + 58, "CRYPTOGRAPHIC (BP-101) — off-chain and on-chain", size=10, anchor="middle", color=LINE_SOFT, spacing=1)
    s.text((sep + x1) / 2, PY + PH + 58, "EVM (BP-102) — on-chain only, metered in gas", size=10, anchor="middle", color=LINE_SOFT, spacing=1)
    s.line(sep, PY - 10, sep, PY + PH + 64, stroke=LINE_FAINT, sw=1.0, dash="10,6")
    top = max(fan.values())
    for pid, a, b, ref, fam in PRIMS:
        hot = fan[pid] == top
        s.rect(px[pid] - PW / 2, PY, PW, PH, stroke=ACCENT if hot else LINE, sw=2.6 if hot else 1.8,
               fill=GROUND_DK if fam == "crypto" else "none")
        s.text(px[pid], PY + 20, a, size=11, anchor="middle", weight="bold", mono=True)
        if b:
            s.text(px[pid], PY + 35, b, size=9.5, anchor="middle", mono=True, color=LINE_SOFT)
        s.text(px[pid], PY + 56, f"BP-{ref}", size=8.5, anchor="middle", mono=True, color=LINE_FAINT)
        s.text(px[pid], PY + PH + 18, f"used by {fan[pid]}", size=9, anchor="middle", mono=True,
               color=ACCENT if hot else LINE_SOFT)

    # ---- incidence matrix (lower left)
    mx, my = 70, 1000
    cw, rh, lw = 44, 24, 230
    s.section_label(mx, my - 12, "INCIDENCE MATRIX — FUNCTION × PRIMITIVE (same edges as above)")
    s.rect(mx, my, lw + cw * len(PRIMS), 46, sw=1.0, fill=GROUND_DK, stroke=LINE_SOFT)
    for j, (pid, a, b, ref, fam) in enumerate(PRIMS):
        cx = mx + lw + j * cw + cw / 2
        s.text(cx, my + 18, a[:9], size=8, anchor="middle", mono=True, color=ACCENT)
        s.text(cx, my + 32, (b or "")[:9], size=7.5, anchor="middle", mono=True, color=LINE_SOFT)
        s.text(cx, my + 43, ref, size=7, anchor="middle", mono=True, color=LINE_FAINT)
    for i, (F, st, name, prims, _) in enumerate(FUNCS):
        ry = my + 46 + i * rh
        s.rect(mx, ry, lw + cw * len(PRIMS), rh, sw=0.6, stroke=LINE_FAINT)
        s.text(mx + 6, ry + 16, f"{F}  {name}", size=10, mono=True, color=col(st))
        for j, (pid, *_r) in enumerate(PRIMS):
            if pid in prims:
                s.circle(mx + lw + j * cw + cw / 2, ry + rh / 2, 5.5, stroke=col(st), fill=col(st))
    ry = my + 46 + len(FUNCS) * rh
    s.rect(mx, ry, lw + cw * len(PRIMS), rh, sw=1.0, fill=GROUND_DK, stroke=LINE_SOFT)
    s.text(mx + 6, ry + 16, "fan-in (functions using it)", size=9.5, mono=True)
    for j, (pid, *_r) in enumerate(PRIMS):
        s.text(mx + lw + j * cw + cw / 2, ry + 16, str(fan[pid]), size=10, anchor="middle", mono=True,
               color=ACCENT if fan[pid] == top else LINE, weight="bold")
    for j in range(len(PRIMS) + 1):
        s.line(mx + lw + j * cw, my, mx + lw + j * cw, ry + rh, stroke=LINE_FAINT, sw=0.5)

    # ---- reading panel (lower middle-right)
    rx, ry0 = 1250, 1000
    s.section_label(rx, ry0 - 12, "HOW TO READ THE ATLAS")
    keystones = [p for p in PRIMS if fan[p[0]] == top]
    ks = " and ".join(f"{p[1]} {p[2]}".strip() for p in keystones)
    lines = [
        "Pick an operation at the top. Its solid line names the function",
        "it realises; a dashed line, a second function it also serves",
        "(R4 verifies a delegate key and is reused by verifyCredential).",
        "Follow the function down: the curves end at the primitives its",
        "realisation executes. Nothing else is needed to build it.",
        "",
        f"Keystone: {ks} (used by {top} of 12).",
        "A break in a keystone breaks every function above it; that is the",
        "assumption BP-401 states and BP-402 inherits from the ledger.",
        "",
        "Set B leans on the crypto half (sign, hash, recover, canonical form);",
        "Set A leans on the EVM half (storage, events, the caller gate).",
        "That split is the hybrid design: credentials verify offline,",
        "identity state lives on-chain (BP-105, BP-302).",
    ]
    s.lines(rx, ry0 + 14, lines, size=10.5, lh=16, mono=True)
    return s


SHEETS = [bp100]
