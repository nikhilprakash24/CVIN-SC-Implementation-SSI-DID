#!/usr/bin/env python3
"""Generate docs/thesis-code-side/content-blocks/CB-04-1-contracts-walkthrough.md.

One section per contract in the order of Ch. 4 §4.2. For each: the header's @title/@notice from the source; surface
counts from docs/FEATURE_ASYMMETRY_MATRIX.md §1; the public functions and events with their NatSpec one-liners from
docs/smart-contracts/api/*.md (generated from the same sources by tools/make_contract_api_docs.js); the demos that
exercised the option (sandbox/grand/report/demos.md); the defects whose "Where" column names the contract
(docs/DEFECT_LOG.md). The short reading under each contract is the only typed text and is marked as such.

Usage: python3 tools/thesis_code_side/make_contracts_walkthrough.py [--check]
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/thesis-code-side/content-blocks/CB-04-1-contracts-walkthrough.md")
API = os.path.join(ROOT, "docs/smart-contracts/api")
FAM = os.path.join(ROOT, "docs/FEATURE_ASYMMETRY_MATRIX.md")
DEMOS = os.path.join(ROOT, "sandbox/grand/report/demos.md")
DEFECTS = os.path.join(ROOT, "docs/DEFECT_LOG.md")
SRC = os.path.join(ROOT, "1_blockchain-identity/contracts")

# (section, standard, [ (source path under contracts/, api file stem, demo option) ], reading)
GROUPS = [
    ("4.2.1", "ERC-1056: identity as an event log", [
        ("ERC1056/EthereumDIDRegistry.sol", "ERC1056__EthereumDIDRegistry", "erc-1056-uport"),
        ("ERC1056/CVINVehicleDIDRegistry.sol", "ERC1056__CVINVehicleDIDRegistry", "erc-1056-vehicle"),
        ("MOBI/ERC1056Registry.sol", "MOBI__ERC1056Registry", None)],
     "The reference registry is the smallest surface in the suite that still carries a full identity model: three events and one block pointer per identity do the work that other options do with storage. The wrapper around it is where most of the found defects sit (D18–D20), because it turns an address-is-an-identity model into a VIN-keyed one, and that mapping is where the two models disagree. The MOBI-side `ERC1056Registry` is the same idea re-implemented for the application profile, and D21 shows what happens when one event (`DIDRevoked`) forgets the `previousChange` pointer every other event carries."),
    ("4.2.2", "ERC-721 and LSP8: identity as a token", [
        ("ERC721/CVINVehicleNFT.sol", "ERC721__CVINVehicleNFT", "erc-721"),
        ("ERC721/CVIN_NFT_DID_ERC721.sol", "ERC721__CVIN_NFT_DID_ERC721", None),
        ("ERC721/CVIN_NFT_DID_ERC721_Monolithic.sol", "ERC721__CVIN_NFT_DID_ERC721_Monolithic", None),
        ("LSP8/CVINVehicleLSP8.sol", "LSP8__CVINVehicleLSP8", "lsp8")],
     "The token contracts have the widest surfaces because they inherit a marketplace (approvals, royalties, enumeration, a toll hook) that a vehicle identity does not need; Chapter 6 §6.3 counts that as declared but unmeasured capability. The two older ERC-721 variants are kept as the lineage of the 2020 design and are not in the comparison. LSP8's VIN-as-tokenId makes the VIN the primary key, which is why D12 (VIN data key overwritable, revoked VIN re-mintable) matters more here than the same slip would elsewhere."),
    ("4.2.3", "ERC-1155: a soulbound birth credential", [
        ("ERC1155/CVINVehicleCredential1155.sol", "ERC1155__CVINVehicleCredential1155", "erc-1155")],
     "One contract, many credential types, and the only option whose recovery is issuer-mediated rather than key-mediated. D7 and D8 are the price of building that on a standard whose transfer surface was designed for fungible tokens: every path a standard transfer could take had to be closed one by one."),
    ("4.2.4", "ERC-725, ERC-725xy and ERC-735: identity as an account", [
        ("ERC725/CVIN_DID_ERC725.sol", "ERC725__CVIN_DID_ERC725", "erc-725"),
        ("ERC725xy/CVINVehicleERC725XY.sol", "ERC725xy__CVINVehicleERC725XY", "erc-725xy"),
        ("ERC725xy/CVINExecuteTarget.sol", "ERC725xy__CVINExecuteTarget", None),
        ("ERC735/CVINVehicleClaimHolder.sol", "ERC735__CVINVehicleClaimHolder", "erc-735")],
     "Account-style identities pay a deployment per vehicle, which is what Table 5.1's creation column shows. The basic 725's `execute` stub (D23) is the reason the signed-op cell for that option is the cost of an event; the 725xy executor is complete and carries the DELEGATECALL hazard the standard itself carries (D24). The claim holder is the one place a signature is verified at write time and read in O(1) afterwards, which is the design the hybrid borrows; D25 is the issuer whitelist it lacked."),
    ("4.2.5", "ERC-4337: identity as a smart account", [
        ("ERC4337/CVINVehicleAccount.sol", "ERC4337__CVINVehicleAccount", "erc-4337"),
        ("ERC4337/CVINMinimalEntryPoint.sol", "ERC4337__CVINMinimalEntryPoint", None)],
     "The account is small; the indirection is the point. The minimal EntryPoint exists to measure what a UserOperation costs over a direct call (+46,830 gas, #25) with nothing else in the way: no bundler, paymaster, aggregation or `initCode`, as the header says. Guardian recovery is demonstrated and its open property, D15, is that the guardian stays."),
    ("4.2.6", "CVIN-Combined: the hybrid", [
        ("CVINCombined/CVINCombinedIdentity.sol", "CVINCombined__CVINCombinedIdentity", "cvin-combined")],
     "The header's design rationale is the thesis's own hypothesis in the contract's words: events for the common path, claims for the subset a contract must read inside the EVM. D22 is the hybrid's one correctness defect, a severed resolver walk, fixed by one event. The raw-digest signature scheme it inherits from the ERC-1056 reference is why it and the claim holder do not accept each other's claims (D25b, decision D25c open)."),
    ("4.2.7", "MOBI VID: the application profile", [
        ("MOBI/MOBIVIDRegistry.sol", "MOBI__MOBIVIDRegistry", None),
        ("MOBI/MOBIVIDRegistryV2.sol", "MOBI__MOBIVIDRegistryV2", "mobi-vid")],
     "The profile is the largest surface in the suite and the only one whose attestation path was found broken and fixed (D54; #28's 121,110 → 192,718 → 198,694 gas). D10 (a `did:ethr` without `0x`) and D16 (repeatable revocation, ownership history bypass) were conformance and state-machine slips rather than cryptographic ones; D11/D11b, found in the Python provider rather than the contract, are the ones that bore on a security claim."),
]


def read(p):
    return open(p, encoding="utf-8").read()


def header_notice(src):
    t = read(os.path.join(SRC, src))
    m = re.search(r"/\*\*(.*?)\*/", t, flags=re.S)
    if not m:
        return "", ""
    block = m.group(1)
    title = re.search(r"@title\s+(.+)", block)
    notice = re.search(r"@notice\s+(.*?)(?=\n\s*\*\s*\n|\n\s*\*\s*@|\Z)", block, flags=re.S)
    clean = lambda s: re.sub(r"\s+", " ", re.sub(r"^\s*\*\s?", "", s, flags=re.M)).strip()
    return (clean(title.group(1)) if title else ""), (clean(notice.group(1)) if notice else "")


def fam_rows():
    rows = {}
    for line in read(FAM).splitlines():
        m = re.match(r"\| ([^|]+) \| `([^`]+)` \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", line)
        if m:
            rows[m.group(2)] = tuple(int(x) for x in m.groups()[2:])
    return rows


def api_items(stem):
    path = os.path.join(API, f"1_blockchain-identity__contracts__{stem}.md")
    t = read(path)
    # Split into contract/interface chunks; take the chunk whose heading is a contract (not an interface)
    chunks = re.split(r"^## ", t, flags=re.M)[1:]
    chosen = [c for c in chunks if c.startswith("contract ")] or chunks
    out = {}
    for c in chosen:
        name = re.match(r"(?:contract|interface) `([^`]+)`", c).group(1)
        secs = re.split(r"^### ", c, flags=re.M)
        funcs, events = [], []
        for s in secs[1:]:
            title, body = s.split("\n", 1)
            items = re.findall(r"^#### `([^`]+)`\n\n```solidity\n(.*?)\n```\n\n(.*?)(?=\n\n|\Z)", body, flags=re.S | re.M)
            for nm, sig, desc in items:
                desc = desc.strip().splitlines()[0] if desc.strip() else ""
                if desc.startswith("*Dev:*") or desc.startswith("|"):
                    desc = ""
                vis = "view" if " view " in sig or sig.endswith(" view") else ("pure" if " pure" in sig else "write")
                if title.strip() == "Functions":
                    funcs.append((nm, vis, desc))
                elif title.strip() == "Events":
                    events.append((nm, desc))
        out[name] = (funcs, events)
    return out


def demos_rows():
    rows = {}
    for line in read(DEMOS).splitlines():
        m = re.match(r"\| ([a-z0-9-]+) \| ([a-z-]+) \| (.) \| (\d+) \| ([\d,]+) \| (\d+) \| ([\d.]+) \|", line)
        if m:
            rows.setdefault(m.group(1), []).append(m.groups()[1:])
    return rows


def defect_rows(names):
    rows = []
    for line in read(DEFECTS).splitlines():
        m = re.match(r"\| (D\d+[a-z]?) \| ([^|]+) \| (.+?) \| (\*\*?[HML]\*\*?|[HML]|design) \| (.+?) \|$", line)
        if m and any(n in m.group(2) for n in names):
            rows.append(m.groups())
    return rows


def build():
    fam = fam_rows()
    demos = demos_rows()
    out = ["---", "id: CB-04-1-contracts-walkthrough", "kind: continued", "extends: Ch. 4 §4.2",
           "sources: [1_blockchain-identity/contracts/**, docs/smart-contracts/api/*.md, docs/FEATURE_ASYMMETRY_MATRIX.md, sandbox/grand/report/demos.md, docs/DEFECT_LOG.md]",
           "status: drafted", "generated_by: tools/thesis_code_side/make_contracts_walkthrough.py (tables and lists generated; the paragraph marked *Reading* is typed in the script)",
           "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 1", "---", "",
           "# Contract-by-contract walkthrough (continued from Ch. 4 §4.2)", "",
           "For every contract of Table 4.1, in the order of §4.2: what its header says it is; its surface as the compiled ABI",
           "counts it (`docs/FEATURE_ASYMMETRY_MATRIX.md` §1: functions, writes, reads, events); every public function and",
           "event with the first line of its NatSpec (from the generated API reference `docs/smart-contracts/api/`); the demos",
           "that exercised the option in the grand report (steps, gas sum of the on-chain steps, steps flagged as a potential",
           "defect or observation); and the defect-log rows whose *Where* names the contract. No gas figure here is a result;",
           "the results are Ch. 5 Tables 5.1–5.2 and Appendix C. The *Reading* paragraph under each group is the only typed text.", ""]
    total_f = total_e = 0
    for sec, std, contracts, reading in GROUPS:
        out.append(f"## {sec} {std}")
        out.append("")
        for src, stem, demo in contracts:
            title, notice = header_notice(src)
            items = api_items(stem)
            for cname, (funcs, events) in items.items():
                counts = fam.get(cname)
                out.append(f"### `{cname}` — `1_blockchain-identity/contracts/{src}`")
                out.append("")
                if title:
                    out.append(f"**Header.** *{title}.* {notice}")
                    out.append("")
                if counts:
                    out.append(f"**Surface (compiled ABI).** {counts[0]} functions ({counts[1]} writes, {counts[2]} reads), {counts[3]} events.")
                else:
                    out.append(f"**Surface.** {len(funcs)} documented functions, {len(events)} events (not in the feature matrix's §1).")
                out.append("")
                total_f += len(funcs); total_e += len(events)
                out.append("| Function | Kind | NatSpec |")
                out.append("|---|---|---|")
                for nm, vis, desc in funcs:
                    out.append(f"| `{nm}` | {vis} | {desc.replace('|', '\\|')} |")
                out.append("")
                if events:
                    out.append("| Event | NatSpec |")
                    out.append("|---|---|")
                    for nm, desc in events:
                        out.append(f"| `{nm}` | {desc.replace('|', '\\|')} |")
                    out.append("")
                if demo and demo in demos:
                    rows = demos[demo]
                    out.append(f"**Demos (option `{demo}`, {len(rows)} families, {sum(int(r[2]) for r in rows)} steps, {sum(int(r[4]) for r in rows)} flagged).**")
                    out.append("")
                    out.append("| Family | ok | Steps | Gas (sum) | Flagged |")
                    out.append("|---|---|---|---|---|")
                    for fam_, ok, steps, gas, flagged, _s in rows:
                        out.append(f"| {fam_} | {ok} | {steps} | {gas} | {flagged} |")
                    out.append("")
                elif demo is None:
                    out.append("*Not a demo option of the grand report (kept as lineage or as a helper).*")
                    out.append("")
                drows = defect_rows([cname])
                if drows:
                    out.append(f"**Defect log ({len(drows)} row{'s' if len(drows) != 1 else ''} naming this contract).**")
                    out.append("")
                    out.append("| Id | Defect | Sev | Status |")
                    out.append("|---|---|---|---|")
                    for did, where, defect, sev, status in drows:
                        out.append(f"| {did} | {defect[:260]} | {sev} | {status[:200]} |")
                    out.append("")
        out.append(f"**Reading** *(typed).* {reading}")
        out.append("")
    out.insert(19, f"Across the {sum(len(c) for _, _, c, _ in GROUPS)} source files: {total_f} documented functions and {total_e} events.")
    out.insert(20, "")
    out.append("⟦AUTHOR: for CVIN-Combined, the design rationale paragraph in your words: why events for the identity path and claims")
    out.append("for the safety-critical subset, and which subset. The header's own rationale is reproduced above as a starting point.⟧")
    out.append("")
    return "\n".join(out) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        cur = read(OUT) if os.path.exists(OUT) else ""
        if cur != text:
            print(f"STALE: {os.path.relpath(OUT, ROOT)}; run tools/thesis_code_side/make_contracts_walkthrough.py")
            sys.exit(1)
        print("contracts walkthrough up to date")
        return
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
