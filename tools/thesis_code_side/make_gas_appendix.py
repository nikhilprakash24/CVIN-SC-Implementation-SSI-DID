#!/usr/bin/env python3
"""Generate docs/thesis-code-side/content-blocks/CB-APP-C-gas-tables.md from the result files.

Sources (never hand-typed):
  4_comparison-framework/results/gas_comparison.csv            point benchmark (M1, N=30 determinism)
  1_blockchain-identity/results/metrics/latest/crud.json       harness L1 (M1-H): mode, range, flags
  1_blockchain-identity/results/metrics/latest/lifecycle.json  harness L2: 17-event MOBI VID lifecycle
  1_blockchain-identity/results/metrics/latest/meta.json       run id, toolchain
  cv2x-testbed/results/pki_vs_erc1056.md                       testbed ERC1056Registry receipt gas

  python3 tools/thesis_code_side/make_gas_appendix.py          write the block
  python3 tools/thesis_code_side/make_gas_appendix.py --check  exit 1 if the committed block differs
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/thesis-code-side/content-blocks/CB-APP-C-gas-tables.md"
CSV = ROOT / "4_comparison-framework/results/gas_comparison.csv"
MET = ROOT / "1_blockchain-identity/results/metrics/latest"
PKI = ROOT / "cv2x-testbed/results/pki_vs_erc1056.md"

ADAPTERS = [("erc1056", "ERC-1056"), ("erc1056w", "ERC-1056 (wrapper)"), ("erc721", "ERC-721"), ("erc725", "ERC-725"),
            ("erc735", "ERC-735"), ("erc1155", "ERC-1155"), ("erc725xy", "ERC-725xy"), ("lsp8", "LSP8"),
            ("erc4337", "ERC-4337"), ("cvin", "CVIN-Combined")]

def g(n):
    return f"{int(n):,}" if n not in (None, "", "—", "-") and str(n).lstrip("-").isdigit() else "—"

def point_table():
    rows = list(csv.DictReader(CSV.open()))
    cond = [r for r in rows if r["standard"] == "Conditions"][0]
    rows = [r for r in rows if r["standard"] != "Conditions"]
    cols = [("Deploy registry gasUsed", "Deploy"), ("Create identity gasUsed", "Create identity"),
            ("Update key/attribute gasUsed", "Update attribute"), ("Update via 4337 EntryPoint gasUsed", "Update via EntryPoint"),
            ("Add delegate/claim gasUsed", "Add delegate / claim"), ("Revoke gasUsed", "Revoke"), ("Transfer ownership gasUsed", "Transfer")]
    out = ["## C.1 Point benchmark (M1, N = 30, σ = 0)", "",
           f"Source: `4_comparison-framework/results/gas_comparison.csv` ({cond['Deploy registry gasUsed']}; {cond['Deploy registry rel. cost (x cheapest)']}; "
           f"{cond['Create identity gasUsed']}; {cond['Create identity rel. cost (x cheapest)']}). Register #25. Each cell is exact `receipt.gasUsed`, "
           "byte-identical across 30 fresh-network runs. Relative cost is against the cheapest standard for that operation. "
           "† ERC-1056 and CVIN-Combined identities exist without a transaction; the create cell is the first key publication.", "",
           "| Standard | " + " | ".join(f"{c} (rel.)" for _, c in cols) + " |", "|---|" + "---:|" * len(cols)]
    for r in rows:
        cells = []
        for k, _ in cols:
            v = r[k]; rel = r[k.replace(" gasUsed", " rel. cost (x cheapest)")]
            cells.append("—" if v in ("—", "") else f"{g(v)} ({rel}×)")
        name = r["standard"] + ("†" if r["standard"] in ("ERC-1056", "CVIN-Combined") else "")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    return out

def harness_tables():
    meta = json.load((MET / "meta.json").open())
    crud = json.load((MET / "crud.json").open())
    life = json.load((MET / "lifecycle.json").open())
    ops = []
    for r in crud:
        if r["kind"] == "tx" and r["op"] not in ops: ops.append(r["op"])
    idx = {(r["adapter"], r["op"]): r for r in crud if r["kind"] == "tx"}
    out = ["## C.2 Metrics harness L1 (M1-H): per-operation gas, mode and range", "",
           f"Source: `1_blockchain-identity/results/metrics/latest/crud.json`, run `{meta['runId']}`, Hardhat {meta['hardhat']}, Node {meta['node']}, "
           f"measured-code hashes benchmarks `{meta['measured']['benchmarksTree'][:7]}`, contracts `{meta['measured']['contractsTree'][:7]}`. Register #34, #50, #54. "
           "A cell is the mode of `receipt.gasUsed` over 1 + 5 + 30 iterations; a cell marked ‡ varied between iterations and its range follows in brackets "
           "(cause per cell: `docs/testing/GAS_CHARTER.md`, almost always calldata zero bytes, 12 gas per byte). n/a: the standard has no such operation.", "",
           "| Operation | " + " | ".join(n for _, n in ADAPTERS) + " |", "|---|" + "---:|" * len(ADAPTERS)]
    flagged = 0
    for op in ops:
        cells = []
        for a, _ in ADAPTERS:
            r = idx.get((a, op))
            if not r or not r.get("supported", True): cells.append("n/a"); continue
            lo, hi = r.get("gasUsedRange") or (r["gasUsed"], r["gasUsed"])
            if lo != hi: flagged += 1; cells.append(f"{g(r['gasUsed'])}‡ [{g(lo)}–{g(hi)}]")
            else: cells.append(g(r["gasUsed"]))
        out.append(f"| {op} | " + " | ".join(cells) + " |")
    out += ["", f"{flagged} cells vary between iterations; every other cell is identical across all 36.", ""]
    deps = [r for r in crud if r["kind"] == "deploy"]
    out += ["### C.2.1 Deployments measured by the harness", "", "| Contract | Adapter | gasUsed |", "|---|---|---:|"]
    for r in deps: out.append(f"| {r['op'].replace('DEPLOY_', '')} | {dict(ADAPTERS).get(r['adapter'], r['adapter'])} | {g(r['gasUsed'])} |")
    out += ["", "## C.3 Metrics harness L2: the 17-event MOBI VID lifecycle", "",
            "Source: `1_blockchain-identity/results/metrics/latest/lifecycle.json`, same run. Register #30, #35. Total is Σ gasUsed over supported events; "
            "zero→non-zero SSTOREs count writes, not net state.", "",
            "| Standard | Lifetime gas (17 events) | Events skipped (n/a) | Transactions | Zero→non-zero SSTOREs | Log bytes |", "|---|---:|---:|---:|---:|---:|"]
    byad = {a["adapter"]: a for a in life}
    for a, n in ADAPTERS:
        x = byad[a]
        out.append(f"| {n} | {g(x['lifetimeGas'])} | {len(x.get('skippedEvents') or [])} | {x['lifetimeTxCount']} | {x['lifetimeZeroToNonzeroSstores']} | {g(x['lifetimeLogBytes'])} |")
    out += ["", "### C.3.1 Per-event gas", "", "| # | Event | " + " | ".join(n for _, n in ADAPTERS) + " |", "|---|---|" + "---:|" * len(ADAPTERS)]
    base = byad["erc1056"]["events"]
    for i, e in enumerate(base):
        cells = []
        for a, _ in ADAPTERS:
            ev = byad[a]["events"][i]
            cells.append(g(ev["gasUsed"]) if ev.get("supported", True) else "n/a")
        out.append(f"| {e['eventNo']} | {e['event']} | " + " | ".join(cells) + " |")
    return out

def testbed_table():
    txt = PKI.read_text()
    env = dict(re.findall(r"^\| (\w+) \| (.+?) \|$", txt, re.M))
    out = ["## C.4 Testbed registry (`cv2x-testbed/contracts/ERC1056Registry.sol`), receipt gas", "",
           f"Source: `cv2x-testbed/results/pki_vs_erc1056.md` (commit `{env.get('git_commit')}`, dirty {env.get('git_dirty')}, solc {env.get('solc_version', '').split('+')[0]}). Register #22. "
           "This is the vehicle-profile registry, not `EthereumDIDRegistry`; its figures are not interchangeable with C.1 or C.2. The range is calldata zero bytes of random keys over n = 50.", "",
           f"| Operation | gas (receipt) | range |", "|---|---:|---|", f"| deploy | {g(env.get('contract_deploy_gas'))} | — |"]
    for m in re.finditer(r"^\| erc1056_did \| (\w+) \|.*?\| (\d+) \((\d+)\.\.(\d+)\) \|", txt, re.M):
        out.append(f"| {m.group(1)} | {g(m.group(2))} | {g(m.group(3))}–{g(m.group(4))} |")
    return out

def build():
    head = ["---", "id: CB-APP-C-gas-tables", "kind: appendix", "extends: App. A",
            "sources: [4_comparison-framework/results/gas_comparison.csv, 1_blockchain-identity/results/metrics/latest/{crud,lifecycle,meta}.json, cv2x-testbed/results/pki_vs_erc1056.md, register #22 #25 #30 #34 #35 #50 #54]",
            "status: drafted", "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 0",
            "generated_by: tools/thesis_code_side/make_gas_appendix.py (do not edit; run the script)", "---", "",
            "# Appendix C — Gas tables, all three fixtures", "",
            "Three fixtures, three tables, never mixed: the point benchmark prices one identical operation set on fixed inputs; the harness uses fresh "
            "accounts and the seeded 1,100-VIN dataset and widens the set; the testbed measures its own vehicle-profile registry through the Python provider. "
            "The same name (\"create\", \"ERC-1056\") therefore carries a different figure in each, and Chapter 3 §3.11 says why. Gas is in gas units, never currency.", ""]
    return "\n".join(head + point_table() + [""] + harness_tables() + [""] + testbed_table() + [""])

if __name__ == "__main__":
    text = build()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text() != text:
            print(f"STALE: {OUT.relative_to(ROOT)} differs from its sources; run {Path(__file__).relative_to(ROOT)}"); sys.exit(1)
        print("gas appendix up to date"); sys.exit(0)
    OUT.write_text(text); print(f"wrote {OUT.relative_to(ROOT)} ({len(text.splitlines())} lines)")
