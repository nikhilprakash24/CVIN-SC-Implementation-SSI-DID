"""BP-107 … BP-113 — section drawings of the remaining seven standards (Plan 2, phase P4).

Same grammar as BP-103 (ERC-1056) and BP-105 (CVIN-Combined): storage, functions
with their authorization gate, events, one detail of the mechanism that makes the
standard different, the gas of its operations (data-bound, register #25), and its
coverage of the 22 catalogue operations with the missing ones hatched.

Every storage slot, gate and digest below was read from the contract named in the
sheet's references (1_blockchain-identity/contracts/). Coverage follows
CVIN-DATA-COLLECTION-FRAMEWORK.md §2.1–§2.2c and BASIC_ID_SET_EXTENSION.md §2.2.
"""
from bplib import *  # noqa: F401,F403
from data import D, CAT  # noqa: E402

ALL_OPS = ["C1", "C2", "R1", "R2", "R3", "R4", "U1", "U2", "U3", "U4", "U5",
           "D1", "D2", "D3", "V1", "V2", "V3", "V4", "V5", "V6", "P1", "X1"]

GAS_ROWS = [("create identity", "createIdentity"), ("update attribute", "updateAttribute"),
            ("delegate / claim", "addDelegateOrClaim"), ("revoke", "revoke"),
            ("transfer control", "transferOwnership"), ("deploy (shared)", "deployRegistry")]


def gas_cell(std, op):
    k = f"gas.{std}.{op}"
    return (D(k), True) if k in CAT else ("n/a", False)


SPECS = [
    dict(
        number="BP-107", std="ERC-721", title="ERC-721 vehicle NFT — section",
        subtitle="CVINVehicleNFT: the token is the identity; rich on-chain struct, role-gated writes, transfer history",
        file="contracts/ERC721/CVINVehicleNFT.sol",
        notes=["Identity = tokenId in one shared collection; control = ownership of the token (ownerOf). DID: did:nft:<chainId>:<contract>:<tokenId>.",
               "Three AccessControl roles gate every write except transfer: MANUFACTURER mints, SERVICE_CENTER appends records, DEFAULT_ADMIN deactivates.",
               "_update() appends a TransferRecord on every owner change, so history grows on-chain without bound (O(k) reads in getOwnershipChain).",
               "No expiring delegate: U2 is approve() with no TTL (documented mismatch); attributes cannot be revoked (D2 n/a); the holder has no write path (P1 n/a)."],
        storage=[("vinToTokenId", "string → uint256"), ("tokenIdToVIN", "uint256 → string"),
                 ("vehicleMetadata", "tokenId → struct(8 fields)"), ("transferHistory", "tokenId → Record[]"),
                 ("serviceRecords", "tokenId → string[]"), ("_owners / _balances (OZ)", "ERC-721 + Enumerable")],
        functions=[("mintVehicle(to, vin, …)", "C1/C2", "MANUFACTURER_ROLE"), ("safeTransferFrom", "U1/U4", "token owner / approved"),
                   ("approve(addr)", "U2/D1", "token owner"), ("addServiceRecord", "U3/V3", "SERVICE_CENTER_ROLE"),
                   ("deactivateVehicle", "D3/V5", "DEFAULT_ADMIN_ROLE"), ("ownerOf / getTransferHistory", "R1/R3", "view")],
        events=["VehicleMinted", "VehicleTransferred", "ServiceRecordAdded", "VehicleDeactivated", "Transfer (OZ)"],
        detail=("DETAIL A — OWNER CHANGE THROUGH _update() (every transfer writes history)",
                ["transferFrom", "auth: owner or approved", "from ≠ 0 and to ≠ 0", "push TransferRecord{from,to,ts,block}", "emit VehicleTransferred", "super._update: owner slot"]),
        gate="Gate: AccessControl roles for writes · token ownership for control",
        na=["U5", "D2", "P1", "X1"],
        parts=[(7, "AccessControl roles", "MANUFACTURER / SERVICE_CENTER / INSPECTOR / ADMIN"),
               (8, "_update override", "history append on every non-mint, non-burn transfer")],
    ),
    dict(
        number="BP-108", std="ERC-725", title="ERC-725 basic proxy — section",
        subtitle="CVIN_DID_ERC725: one contract per identity; owner-gated key list; execute is a stub",
        file="contracts/ERC725/CVIN_DID_ERC725.sol",
        notes=["One contract per vehicle; deployment is the identity (create gas includes CREATE). A single _owner gates every write: there are no key purposes enforced on-chain.",
               "execute() only emits Executed and approve() is empty: this basic ERC-725 cannot act (X1 n/a). ERC-725xy (BP-109) is the full executor.",
               "Observed in source: addKey has no existence check, so re-adding a key pushes a duplicate into allKeys; removeKey deletes the mapping entry but pops only the first occurrence, leaving a stale id in getKeys().",
               "transferOwnership accepts address(0) (no zero check), which is equivalent to renounceOwnership."],
        storage=[("_owner", "address"), ("keys", "bytes32 → Key{purpose,type,key}"), ("allKeys", "bytes32[] (linear)")],
        functions=[("constructor()", "C1", "deployer = owner"), ("addKey(key, purpose, type)", "C2/U2/U3/V1/V3", "msg.sender == _owner"),
                   ("removeKey(key)", "D1/D2/V5", "msg.sender == _owner"), ("transferOwnership(new)", "U1/U4", "msg.sender == _owner"),
                   ("renounceOwnership()", "D3", "msg.sender == _owner"), ("execute(op, to, v, data)", "— stub", "_owner; emits only"),
                   ("getKey / getKeys", "R1/R3/R4/V6", "view")],
        events=["OwnershipTransferred", "KeyAdded", "KeyRemoved", "Executed"],
        detail=("DETAIL A — removeKey: O(k) SCAN OVER allKeys (cost grows with the key count)",
                ["owner gate", "delete keys[key]", "for i < allKeys.length", "swap with last, pop", "break at first match", "emit KeyRemoved"]),
        gate="Gate: msg.sender == _owner on every mutating function",
        na=["R2", "U5", "X1"],
        parts=[(4, "owner check (require)", "the only authorization barrier (G1)"),
               (5, "execute stub", "emits Executed; performs no call")],
    ),
    dict(
        number="BP-109", std="ERC-725xy", title="ERC-725 X+Y smart account — section",
        subtitle="CVINVehicleERC725XY: generic executor (X) + key/value store (Y), single owner, contract per identity",
        file="contracts/ERC725xy/CVINVehicleERC725XY.sol",
        notes=["The heaviest create in the set (contract per identity with the full executor), and the cheapest control transfer: one owner slot.",
               "ERC-725X execute supports CALL, CREATE, CREATE2, STATICCALL and DELEGATECALL; batch execution via executeBatch. The account is msg.sender to its targets (X1 gate asserts this).",
               "ERC-725Y is a flat bytes32 → bytes store; VID-I attributes are fixed keys (cvin:vin, cvin:make, …); setDataBatch writes the whole birth set in one tx (C2 = 2 tx).",
               "No LSP6 key manager: no delegates (R4/U2/D1 n/a); one owner key controls everything."],
        storage=[("_owner", "address"), ("_store", "bytes32 → bytes (ERC-725Y)"), ("VIN_KEY … YEAR_KEY", "constant data keys")],
        functions=[("constructor(owner)", "C1", "deploy"), ("setData / setDataBatch", "C2/U3/D2/V1/V3/V5/P1", "onlyOwner"),
                   ("execute(op, to, v, data)", "X1", "onlyOwner"), ("executeBatch", "X1 (batch)", "onlyOwner"),
                   ("transferOwnership", "U1/U4", "onlyOwner, ≠ 0"), ("renounceOwnership", "D3", "onlyOwner"),
                   ("getData / getDataBatch", "R1/R3/V6", "view")],
        events=["OwnershipTransferred", "Executed", "ContractCreated", "DataChanged"],
        detail=("DETAIL A — execute(): ONE ENTRY, FIVE OPERATION TYPES",
                ["onlyOwner", "op 0 CALL → target.call", "op 1/2 CREATE(2), to == 0", "op 3 STATICCALL, value 0", "op 4 DELEGATECALL, value 0", "_verifyCallResult (bubble)"]),
        gate="Gate: onlyOwner (msg.sender == _owner) on X and Y writes",
        na=["R2", "R4", "U2", "D1", "U5"],
        parts=[(4, "ERC-725X executor", "_execute dispatch over 5 operation types"),
               (5, "ERC-725Y store", "_setData emits DataChanged(key, value)")],
    ),
    dict(
        number="BP-110", std="ERC-735", title="ERC-735 claim holder — section",
        subtitle="CVINVehicleClaimHolder: one contract per vehicle; issuer-signed claims verified on add; sticky issuer revocation",
        file="contracts/ERC735/CVINVehicleClaimHolder.sol",
        notes=["One contract per vehicle (VIN and its keccak hash in storage). The owner plays the ERC-734 MANAGEMENT key; there is no key list, so no delegates (R4/U2/D1 n/a).",
               "A claim verifies only if the issuer signed EIP-191(digest), digest = keccak256(address(this), topic, data) (CVIN-Combined, BP-105, signs the raw digest instead): bound to this vehicle's contract, so it cannot be replayed onto another identity (G2, G3).",
               "Issuer revocation is sticky (REVIEW_02 K-2): keccak256(issuer, digest) is recorded on issuer removal or revokeClaimContent, and addClaim rejects that content afterwards.",
               "Claims are not enumerable on-chain beyond per-topic lists; R3 replays ClaimAdded/Changed/Removed events."],
        storage=[("vin, vinHash", "string, bytes32"), ("owner", "address (MANAGEMENT)"), ("claims", "claimId → Claim{6 fields}"),
                 ("claimIdsByTopic", "topic → bytes32[]"), ("revokedClaims", "keccak(issuer, digest) → bool")],
        functions=[("constructor(vin)", "C1", "deploy by owner"), ("addClaim(topic,…,sig,data,uri)", "C2/U3/V3/P1", "onlyOwner + issuer sig"),
                   ("removeClaim(claimId)", "D2/V5", "owner or issuer"), ("revokeClaimContent(topic, data)", "V5", "any (own sigs only)"),
                   ("transferOwnership", "U1/U4/D3", "onlyOwner, ≠ 0"), ("getClaim / claimExists", "R1/R3/V6", "view")],
        events=["ClaimAdded", "ClaimChanged", "ClaimRemoved", "ClaimRequested", "OwnershipTransferred", "VehicleIdentityCreated"],
        detail=("DETAIL A — addClaim: VERIFIED ONCE, READ IN O(1)",
                ["onlyOwner", "scheme == ECDSA", "digest = keccak(this, topic, data)", "recover(EIP-191(digest)) == issuer", "!revokedClaims[keccak(issuer,digest)]", "store; emit Added/Changed"]),
        gate="Gate: onlyOwner to anchor · issuer signature to be valid · issuer to revoke",
        na=["R2", "R4", "U2", "D1", "U5", "V1", "X1"],
        parts=[(6, "_recoverSigner", "EIP-191 over digest; v ∈ {27,28}; low-s (EIP-2)"),
               (7, "claimId", "keccak256(issuer, topic) — one claim per issuer per topic")],
    ),
    dict(
        number="BP-111", std="ERC-1155", title="ERC-1155 soulbound credentials — section",
        subtitle="CVINVehicleCredential1155: the vehicle address is the identity; balances are credentials; transfers are issuer-only",
        file="contracts/ERC1155/CVINVehicleCredential1155.sol",
        notes=["Five credential types as token ids (BIRTH_CERT, REGISTRATION, INSPECTION_CERT, INSURANCE_CERT, MAINTENANCE_BADGE). Holding a balance is holding the credential.",
               "Soulbound: _update() lets a non-mint, non-burn transfer through only if the caller holds ISSUER_ROLE. The owner of the vehicle address cannot move its own credentials (the only DEFENDED identity-theft cell, BP-403).",
               "No per-vehicle attribute store (C2 = C1; VID-I attributes stay off-chain) and no keys (R4/U2/D1 n/a). Ownership transfer re-binds BIRTH_CERT and each type held: 1 + #types transactions.",
               "REVIEW_02 K-13: an address holds at most one BIRTH_CERT; a transfer onto a registered vehicle reverts."],
        storage=[("_balances (OZ)", "id → addr → amount"), ("vehicleVIN", "address → string"), ("vinHashToVehicle", "bytes32 → address"),
                 ("_tokenURIs", "type → string"), ("roles (AccessControl)", "ISSUER_ROLE, ADMIN")],
        functions=[("registerVehicle(vehicle, vin)", "C1/C2", "ISSUER_ROLE"), ("issueCredential(v, type, n)", "U3/V3", "ISSUER_ROLE"),
                   ("revokeCredential(v, type, n)", "D2/D3/V5", "ISSUER_ROLE"), ("issuerTransferCredential", "U1/U4", "ISSUER_ROLE"),
                   ("grantRole(ISSUER_ROLE)", "V1", "DEFAULT_ADMIN"), ("hasCredential / isRegistered", "R1/R2/R3/V6", "view")],
        events=["VehicleRegistered", "CredentialIssued", "CredentialRevoked", "CredentialURIUpdated", "TransferSingle (OZ)"],
        detail=("DETAIL A — THE SOULBOUND RULE IN _update()",
                ["any balance move", "mint (from = 0): allowed", "burn (to = 0): allowed", "from ≠ 0 and to ≠ 0 ?", "require ISSUER_ROLE(caller)", "else revert: soulbound"]),
        gate="Gate: ISSUER_ROLE for every write · soulbound rule for every transfer",
        na=["R4", "U2", "D1", "U5", "P1", "X1"],
        parts=[(6, "_update override", "soulbound: issuer-mediated transfer only (G8)"),
               (7, "K-13 guard", "one BIRTH_CERT per address")],
    ),
    dict(
        number="BP-112", std="ERC-4337", title="ERC-4337 account + minimal EntryPoint — section",
        subtitle="CVINVehicleAccount: the account is the identity; UserOperation path; guardian recovery (research harness)",
        file="contracts/ERC4337/CVINVehicleAccount.sol, CVINMinimalEntryPoint.sol",
        notes=["Deliberately minimal: no bundler, paymaster, deposits or initCode; gas is a lower bound. The account address is stable while its owner key rotates.",
               "Two paths to every write: the owner calls directly, or a relayer submits a UserOperation the owner signed; both pass onlyOwnerOrEntryPoint. The routed path costs +" + D("gas.4337.indirection") + " gas per op (#25).",
               "userOpHash = keccak256(abi.encode(packedHash, entryPoint, chainid)); the account recovers EIP-191(userOpHash) and compares with owner. The EntryPoint checks and bumps nonces[sender] first (G3).",
               "Guardian: one recovery slot that can install a new owner (recoverOwner). It is a recovery key, not a signing delegate — R4/U2/D1 are realised on it as a documented stretch. The only DEFENDED recovery cell (BP-403)."],
        storage=[("owner", "address (signing key)"), ("entryPoint", "address immutable"), ("guardian", "address (recovery)"),
                 ("_attributes", "bytes32 → bytes"), ("nonces (EntryPoint)", "sender → uint256")],
        functions=[("constructor(entryPoint, owner)", "C1", "deploy"), ("setAttribute(key, value)", "C2/U3/D2/V1/V3/V5/P1", "owner | EP | self"),
                   ("execute(target, v, data)", "X1", "owner | EP | self"), ("transferOwnership", "U1/U4/D3", "owner | EP | self"),
                   ("setGuardian / recoverOwner", "U2/D1 · recovery", "owner · guardian"), ("validateUserOp", "U5", "msg.sender == entryPoint"),
                   ("EP.handleOp(userOp)", "U5", "nonce == nonces[sender]")],
        events=["VehicleAccountCreated", "OwnershipTransferred", "GuardianChanged", "OwnerRecovered", "AttributeChanged", "Executed", "UserOperationHandled (EP)"],
        detail=("DETAIL A — ONE USEROPERATION, RELAYED (U5)",
                ["owner signs EIP-191(userOpHash)", "EP: nonce check, bump", "EP → validateUserOp", "ecrecover == owner ?", "EP → account.call(callData)", "execute → target"]),
        gate="Gate: onlyOwnerOrEntryPoint (owner, EntryPoint or self) · guardian for recovery",
        na=["R2"],
        parts=[(6, "onlyOwnerOrEntryPoint", "owner | entryPoint | address(this)"),
               (7, "_validateSignature", "EIP-191 over userOpHash; ecrecover == owner")],
    ),
    dict(
        number="BP-113", std="LSP8", title="LSP8 identifiable asset (minimal) — section",
        subtitle="CVINVehicleLSP8: tokenId = keccak256(VIN); per-token data store keyed by generation; one issuing authority",
        file="contracts/LSP8/CVINVehicleLSP8.sol",
        notes=["Minimal representative: no operators, no LSP1 universal-receiver hooks, no LSP6. Gas is a lower bound. One contract owner is the issuing authority for mint and data.",
               "tokenId = keccak256(VIN) gives a native VIN → identity lookup (R2 via exists). Transfers are by the token owner; an EOA recipient needs force = true (the LSP8 safety rule).",
               "REVIEW_02 K-8: revoke bumps the token's data generation, so a re-mint of the same VIN starts with an empty store instead of inheriting the burned token's inspection data.",
               "The holder cannot write data (authority only): P1 n/a; no operators: R4/U2/D1 n/a; no issuer-key anchor: V1 n/a."],
        storage=[("owner", "address (authority)"), ("_tokens", "tokenId → {owner, uint96 generation}"), ("_ownedTokens / index", "owner → bytes32[]"),
                 ("_tokenIdData", "tokenId → gen → key → bytes"), ("_existingTokens", "uint256")],
        functions=[("mintVehicle(owner, vin)", "C1/C2", "onlyOwner (authority)"), ("transfer(from,to,id,force,data)", "U1/U4", "token owner; force for EOA"),
                   ("setDataForTokenId(Batch)", "U3/D2/V3/V5", "onlyOwner (authority)"), ("revokeVehicle(id, data)", "D3", "authority or token owner"),
                   ("tokenOwnerOf / exists", "R1/R2", "view"), ("getDataBatchForTokenIds", "R3/V6", "view")],
        events=["Transfer (LSP8 shape)", "TokenIdDataChanged", "VehicleMinted", "VehicleRevoked", "OwnershipTransferred", "DataChanged"],
        detail=("DETAIL A — REVOKE AND RE-MINT: THE GENERATION GUARD (K-8)",
                ["revokeVehicle", "authority or holder", "remove from owner list", "generation += 1", "re-mint same VIN", "reads gen+1: empty store"]),
        gate="Gate: contract owner (authority) for mint and data · token owner for transfer",
        na=["R4", "U2", "D1", "U5", "V1", "P1", "X1"],
        parts=[(6, "generation counter", "uint96 packed with owner; retires the data store"),
               (7, "force flag", "EOA recipient only with force = true")],
    ),
]


def build(spec):
    def _b():
        s = Sheet(spec["number"], spec["title"], spec["subtitle"], notes=spec["notes"], notes_width=1060, rev="A",
                  revisions=[("A", "INITIAL RELEASE (PLAN 2 P4)", "2026-11-30")],
                  refs=[f"1_blockchain-identity/{spec['file']}",
                        "docs/CVIN-DATA-COLLECTION-FRAMEWORK.md §2.2a–b (realisations) · BASIC_ID_SET_EXTENSION.md §2.2",
                        "gas: 4_comparison-framework/results/gas_benchmark.json (#25, via data.py)"],
                  parts_width=560, parts_pos=(INNER[0], 738))
        # ---- columns
        y = 246
        sx, fxx, ex = 60, 330, 840
        s.section_label(sx, y, "SECTION A-A — STORAGE")
        for i, (n, t) in enumerate(spec["storage"]):
            yy = y + 16 + i * 46
            s.rect(sx, yy, 240, 40, sw=2.0, fill=GROUND_DK)
            s.text(sx + 8, yy + 17, n, size=11, weight="bold", mono=True)
            s.text(sx + 8, yy + 33, t, size=9, mono=True, color=LINE_SOFT)
            s.balloon(i + 1, sx + 232, yy + 8, r=9)
        s.section_label(fxx, y, "FUNCTIONS  (catalogue op · gate)")
        for i, (sig, ops, gate) in enumerate(spec["functions"]):
            yy = y + 16 + i * 38
            s.rect(fxx, yy, 480, 32, sw=1.6)
            s.text(fxx + 8, yy + 14, sig, size=10.5, weight="bold", mono=True)
            s.text(fxx + 8, yy + 27, f"op {ops}", size=9, mono=True, color=ACCENT)
            s.text(fxx + 472, yy + 27, gate, size=9, mono=True, color=LINE_SOFT, anchor="end")
        s.section_label(ex, y, "EVENTS  (emitted, not stored)")
        for i, e in enumerate(spec["events"]):
            yy = y + 16 + i * 30
            s.rect(ex, yy, 260, 24, sw=1.4, dash="6,4")
            s.text(ex + 8, yy + 16, e, size=10, mono=True)
        # gate banner (right)
        gx = 1130
        s.rect(gx, y + 16, 420, 54, sw=2.0, stroke=ACCENT, fill=GROUND_DK)
        s.wrap(gx + 10, y + 36, spec["gate"], width_chars=62, size=10, lh=14, mono=True, color=ACCENT)
        # catalogue coverage chips (right, under the gate)
        cy = y + 100
        s.section_label(gx, cy, "CATALOGUE COVERAGE (hatched = no primitive)")
        cw = 36
        for i, op in enumerate(ALL_OPS):
            cxx = gx + (i % 11) * (cw + 2)
            cyy = cy + 14 + (i // 11) * 30
            if op in spec["na"]:
                s.hatch_rect(cxx, cyy, cw, 24)
                s.text(cxx + cw / 2, cyy + 16, op, size=9, anchor="middle", mono=True, color=LINE_FAINT)
            else:
                s.rect(cxx, cyy, cw, 24, sw=1.2, stroke=OK)
                s.text(cxx + cw / 2, cyy + 16, op, size=9, anchor="middle", mono=True, color=OK, weight="bold")
        s.text(gx, cy + 92, f"{len(ALL_OPS) - len(spec['na'])} of {len(ALL_OPS)} ops native", size=10, mono=True, color=LINE_SOFT)
        # gas table (right)
        ty = cy + 120
        s.section_label(gx, ty, "GAS OF RECORD (#25, receipt.gasUsed)")
        rows, cols = [], {}
        for i, (lab, op) in enumerate(GAS_ROWS):
            v, ok = gas_cell(spec["std"], op)
            if op == "deployRegistry" and not ok:
                v = "per identity (in create)"
            rows.append((lab, v))
        s.table(gx, ty + 12, [("OPERATION", 200), ("GAS", 220)], rows, size=10, lh=20,
                cell_colors=lambda ri, ci, v: (LINE_FAINT if v == "n/a" else ACCENT) if ci == 1 else None)
        # detail chain
        dy = 620
        title, steps = spec["detail"]
        s.section_label(60, dy, title)
        xx = 60
        wbox = (1050 - 14 * (len(steps) - 1)) / len(steps)
        for i, t in enumerate(steps):
            s.rect(xx, dy + 16, wbox, 46, sw=1.6, fill=GROUND_DK if i in (len(steps) // 2, len(steps) // 2 + 1) else "none")
            s.wrap(xx + wbox / 2, dy + 34, t, width_chars=int(wbox / 6.4), size=9.5, lh=12, anchor="middle", mono=True)
            if i < len(steps) - 1:
                s.arrow(xx + wbox, dy + 39, xx + wbox + 14, dy + 39, head=6)
            xx += wbox + 14
        # parts
        s.parts = [(i + 1, n, t) for i, (n, t) in enumerate(spec["storage"])][:5] + spec["parts"]
        return s
    _b.__name__ = spec["number"]
    return _b


SHEETS = [build(sp) for sp in SPECS]
