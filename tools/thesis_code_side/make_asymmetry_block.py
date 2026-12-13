#!/usr/bin/env python3
"""Generate docs/thesis-code-side/content-blocks/CB-06-1-asymmetry-tables.md.

Reproduces, verbatim, the three generated asymmetry tables (the declared union from the manifests, the observed L1
mechanism table with gas and its N/A reasons, the compiled-ABI surface and family counts) and the demos totals, then
adds one typed paragraph per capability family (marked). Sources: sandbox/grand/report/asymmetry.md,
sandbox/grand/report/L1-asymmetry.md, docs/FEATURE_ASYMMETRY_MATRIX.md §1–§2, sandbox/grand/report/demos.md.

Usage: python3 tools/thesis_code_side/make_asymmetry_block.py [--check]
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/thesis-code-side/content-blocks/CB-06-1-asymmetry-tables.md")
UNION = os.path.join(ROOT, "sandbox/grand/report/asymmetry.md")
L1 = os.path.join(ROOT, "sandbox/grand/report/L1-asymmetry.md")
FAM = os.path.join(ROOT, "docs/FEATURE_ASYMMETRY_MATRIX.md")
DEMOS = os.path.join(ROOT, "sandbox/grand/report/demos.md")

READINGS = [
    ("Identity creation", "Explicit creation is measured on the token and registry options and is implicit (free, so not a transaction) on ERC-1056 and the hybrid; that difference, not cryptography, is the 33.7× creation spread of #25 (Table 5.1). The L1 table's `create` row prices it: 0 for the hybrid, 54,655–77,836 for the ERC-1056 registries, a deployment of 519,384–1,757,893 for the per-identity contracts."),
    ("Ownership and controller change", "Every option has it; it is the one family with eleven of eleven observed. The token options price it as a transfer (179,562 / 80,568), the account options as an owner swap (about 28,400), the registries as a `changeOwner` event (53,882–68,842). Identity theft in §5.6 is this family read as an attack surface."),
    ("Keys and delegates", "Five options declare it, six were observed (ERC-4337's guardian counts as a delegate). The token standards' `approve` is an operator approval for token moves, not a verification key, and the manifests say so; the N/A reasons are listed verbatim below because the thesis's claim that this family is where the stacks differ most rests on them."),
    ("Attributes and data store", "Declared on ten options, measured only on ERC-725xy in the comparison, observed on nine in L1. The spread (37,180 on the vehicle registry to 120,137 on ERC-721) is the cost of storage against the cost of an event, which is §6.3's main asymmetry."),
    ("Claims and credentials", "Measured on the four options that hold claims on chain (hybrid, ERC-1155, ERC-735, MOBI). The six N/A reasons all say the same thing in different words: credentials live off chain as W3C VCs. That is where Layer 2 of the stack begins, and why the claim family cannot be compared across all nine standards on gas alone."),
    ("Revocation and status", "Ten of eleven observed; ERC-4337 has no identity-level revocation and its row explains what was done instead (the guardian cleared, 25,429 gas). Prices range from 27,677 (ERC-721 deactivate) to 78,143 (ERC-735), and the revocation that matters for the vehicle, a revoked key no longer resolving, is a resolver property tested in §5.4, not a contract one."),
    ("Delegated and signed execution", "Four observed: the uPort registry's signed meta-transactions, ERC-4337's UserOperation, the two 725 executors (one of them a stub, D23). The seven N/A reasons are the clearest statement in the repository of which standards have no off-chain-authorised path at all; §6.3 reads them as the difference between an identity that can be operated by a relayer and one that cannot."),
    ("Lifecycle events and history", "Declared by twelve of thirteen options and measured on three (the centralized baseline, the vehicle registry, MOBI). MOBI's 25 matching names in the ABI count are the typed event model; ERC-1056's four are the `changed` pointer and the three events a resolver walks."),
    ("Authorisation and roles, token economics, VIN linkage, resolution helpers", "The remaining families are where the manifests disagree most with the thesis's purpose: ERC-721 declares fifteen role-related and ten token-economics names that a vehicle identity does not use, and that unused surface is what the exercised-surface count (92 demos, 1,758 steps) was built to make visible. VIN linkage is declared on nine of the thirteen options; the four without it (the PKI baseline, the vehicle-profile registry, ERC-725 basic and ERC-4337) identify a vehicle by its key or address alone."),
]


def read(p):
    return open(p, encoding="utf-8").read()


def section(text, start_pat, end_pat=None):
    s = re.search(start_pat, text, flags=re.M)
    if not s:
        return ""
    rest = text[s.start():]
    if end_pat:
        e = re.search(end_pat, rest[1:], flags=re.M)
        if e:
            rest = rest[:e.start() + 1]
    return rest.rstrip("\n")


def demote(md, by=1):
    return re.sub(r"^(#{1,5}) ", lambda m: "#" * (len(m.group(1)) + by) + " ", md, flags=re.M)


def build():
    union = read(UNION)
    l1 = read(L1)
    fam = read(FAM)
    demos = read(DEMOS)
    totals = re.search(r"^Totals: .*$", demos, flags=re.M).group(0)
    gen = re.search(r"^Generated (\S+)", l1, flags=re.M)
    out = ["---", "id: CB-06-1-asymmetry-tables", "kind: continued", "extends: Ch. 6 §6.3",
           "sources: [sandbox/grand/report/asymmetry.md, sandbox/grand/report/L1-asymmetry.md, docs/FEATURE_ASYMMETRY_MATRIX.md, sandbox/grand/report/demos.md]",
           "status: drafted", "generated_by: tools/thesis_code_side/make_asymmetry_block.py (tables verbatim from the generated reports; the paragraphs under 'Reading by family' are typed in the script)",
           "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 0", "---", "",
           "# Feature asymmetry: the tables (continued from Ch. 6 §6.3)", "",
           "Three tables say what the nine standards, the two baselines and the application profile declare, what the L1",
           "mechanism tests observed with its gas, and what the compiled ABIs count. They are reproduced from the generated",
           "reports without change (headings demoted one level). Gas here is the L1 fixture's (a fresh deploy and create per",
           "record) and is not the point benchmark's; compare within the table only. The exercised surface is the demos report's",
           f"total line: *{totals}*", "",
           "## 1. Declared: the union table from the per-option manifests", "",
           f"From `sandbox/grand/report/asymmetry.md`.", "",
           demote(union.split("\n", 1)[1].strip()), "",
           "## 2. Observed: the L1 mechanism table, with the N/A reasons", "",
           f"From `sandbox/grand/report/L1-asymmetry.md` ({'generated ' + gen.group(1) if gen else ''}).", "",
           demote(l1.split("\n", 1)[1].strip()), "",
           "## 3. Counted: the compiled-ABI surface and family matches", "",
           "From `docs/FEATURE_ASYMMETRY_MATRIX.md` §1–§2 (the name heuristics are listed in that file's §2 and the matching names in its §3).", "",
           demote(section(fam, r"^## 1\. Surface size", r"^## 3\.")), "",
           "## 4. Reading by family *(typed)*", ""]
    for name, para in READINGS:
        out.append(f"**{name}.** {para}")
        out.append("")
    return "\n".join(out) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        cur = read(OUT) if os.path.exists(OUT) else ""
        if cur != text:
            print(f"STALE: {os.path.relpath(OUT, ROOT)}; run tools/thesis_code_side/make_asymmetry_block.py")
            sys.exit(1)
        print("asymmetry block up to date")
        return
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
