#!/usr/bin/env python3
"""Generate docs/thesis-code-side/content-blocks/CB-APP-F-preregistrations.md.

F.1–F.5 reproduce the pre-registration documents byte-for-byte (headings demoted by two levels so the appendix keeps
one outline; nothing else changed). F.0 is the verdict table, read from the committed verdict files where one exists
(CAV: verdicts.json, h6_retest.json; ZK: zkvin_bench.json) and from the thesis register rows otherwise (I1–I5 #44–#48,
M4 #33, M5 #38, Z-E3 #58, Z-E5–Z-E7 #60–#62). The register-sourced cells are typed here and carry the row they come from.

Usage:  python3 tools/thesis_code_side/make_prereg_appendix.py [--check]
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/thesis-code-side/content-blocks/CB-APP-F-preregistrations.md")
DOCS = [
    ("F.1", "Infrastructure messaging I1–I5", "docs/design/INFRASTRUCTURE_PREREG.md"),
    ("F.2", "MOBI VID and SUMO plan (pre-registration of M4 and M5 in §A.2)", "docs/PLAN_MOBI_SUMO.md"),
    ("F.3", "Zero-knowledge proofs and the agent wrapper (expectations Z-E1–Z-E7)", "docs/zkp/PLAN_1_ZKP_AND_AGENT_IDENTITY.md"),
    ("F.4", "The CAV scenario suite H-1–H-10", "docs/cav-scenarios/PREREGISTRATION.md"),
    ("F.5", "The gas charter (class G rules every gas figure obeys)", "docs/testing/GAS_CHARTER.md"),
]
CAV = os.path.join(ROOT, "cv2x-testbed/cav/results/verdicts.json")
H6B = os.path.join(ROOT, "cv2x-testbed/cav/results_h6/h6_retest.json")
ZK = os.path.join(ROOT, "5_zkp-agent-identity/results/zkvin_bench.json")

# Register-sourced verdicts (docs/MEASUREMENT_CONDITIONS.md). Each tuple: item, threshold, observed, verdict, marker, row.
REGISTER_ROWS = [
    ("I1 SPaT ÷ BSM warm verify", "median ratio in [0.80, 1.20]; falsified > 2.0", "1.197 [1.193, 1.201]", "at the edge of the band, not falsified", "", "#44"),
    ("I2 forged / out-of-scope infrastructure messages rejected", "every injected attack rejected for its reason", "15 of 15 checks, 30 of 30 runs; no legitimate SPaT rejected", "PASS", "", "#45"),
    ("I3 trust in a revoked RSU, re-check every k", "max accepted after revocation ≤ k − 1 for every finite k", "0 / 4 / 24 for k = 1 / 5 / 25; k = ∞ never refuses", "PASS", "", "#46"),
    ("I4 on-chain cost of an RSU identity", "reported", "key anchor 52,582–52,606 gas over seeds (seed 1: 52,606); endpoint 34,050; hand-over 51,754; rotate 35,510; revoke 35,062", "reported", "A4 fixed the key seed before the registered re-run", "#47"),
    ("I5 I2I back-haul cryptographic cost", "reported", "0.805 ms [0.800, 0.810], sum of four per-run medians", "reported", "", "#48"),
    ("M4 centralized registry ≥ 10× faster for writes", "≥ 10× on birth, lifecycle event, transfer (median, n = 50)", "≈1,850–5,930× (birth 0.0028 vs 14.13 ms; event 0.0064 vs 11.86; transfer 0.0019 vs 11.51)", "PASS ×3", "", "#33"),
    ("M4 history query equal once cached", "equal", "0.240 vs 0.017 ms cached (ratio 0.072, set by the baseline's serialisation)", "FAIL", "", "#33"),
    ("M5 pseudonym pool gas", "≈ 1.44 M gas per epoch ± 10 %", "1,113,456 first epoch, then 1,096,368 (0.76×)", "FAIL", "", "#38"),
    ("M5 pseudonym pool linkability", "fully linkable from chain data (yes/no, query shown)", "one eth_getLogs on DIDDelegateChanged returns 60/60", "PASS (fully linkable)", "", "#38"),
    ("Z-E3 on-chain Groth16 verification", "exact gasUsed < 350,000", "ZkVinGate.admit 301,660 gas (run 2026-11-30)", "PASS", "", "#58"),
    ("Z-E5 undefended narrowing attack", "model year recovered exactly within ⌈log2 32⌉ = 5 queries on every seed", "exact on 30 of 30 seeds within 5 queries", "PASS", "A1 fixed the parameters before the first run", "#60"),
    ("Z-E6 Steward: leakage ≤ 3.0 bits and honest service ≥ 90 %, every seed, both variants", "both conditions on all 30 seeds", "leakage ≤ 3.0 bits on all 60 runs (and 30 post-hoc insider runs); service < 90 % on 25 of 60 (min 70.0 %)", "FAIL", "A2 insider variant is post hoc and reported separately", "#61"),
    ("Z-E7 unsalted VIN hash reversed", "< 1 hour on this host", "3.58 s (10⁶ candidates, one core)", "PASS", "", "#62"),
]


def rel(p):
    return os.path.relpath(p, ROOT)


def f(x, nd=3):
    return f"{x:.{nd}f}"


def verdict_rows():
    rows = []
    # ZK bench file
    if os.path.exists(ZK):
        z = json.load(open(ZK))
        for label, v in z["expectations"].items():
            if label.startswith("Z-E1"):
                obs = f"{f(z['verify_ms']['median'], 2)} ms (N = {z['verify_ms']['n']}; {f(z['verify_ms']['min'], 2)}–{f(z['verify_ms']['max'], 2)})"
            elif label.startswith("Z-E2"):
                obs = f"{f(z['prove_ms']['median'], 1)} ms (N = {z['prove_ms']['n']}; {f(z['prove_ms']['min'], 1)}–{f(z['prove_ms']['max'], 1)})"
            else:
                obs = f"{z['proof_calldata_bytes']} B calldata ({z['proof_json_bytes']} B JSON), {z['public_signals']} public signals"
            rows.append((label.split(" ", 1)[0], label.split(" ", 1)[1], obs, v, "", f"`{rel(ZK)}` (commit `{z['run']['commit']}`)"))
    # CAV verdict file
    if os.path.exists(CAV):
        v = json.load(open(CAV))["hypotheses"]
        for h in sorted(v, key=lambda k: int(k.split("-")[1])):
            x = v[h]
            if "of" in x:
                obs = f"{x['passed']} of {x['of']} rows"
                if h == "H-2":
                    worst = min(x["rows"], key=lambda r: r["headroom_median"])
                    obs += f"; lowest {worst['scenario']} {worst['stack']} {f(worst['headroom_median'], 2)}"
                if h == "H-1":
                    worst = max(x["rows"], key=lambda r: r["share_median"])
                    obs += f"; largest share {f(worst['share_median'], 4)} ({worst['scenario']} {worst['class']} {worst['stack']})"
                if h == "H-4":
                    obs += f"; {x['rejected_total']:,} of {x['sent_total']:,} rejected"
            elif h == "H-5":
                obs = "; ".join(f"k = {r['k']}: max {r['accepted_max_over_runs']}" for r in x["rows"])
            elif h == "H-6":
                obs = "; ".join(f"{r['layer']}: {r['runs_all_receivers_still_accept']} of {r['runs']} runs" for r in x["rows"])
            elif h == "H-7":
                obs = f"saving median {f(x['saving_s']['median'], 1)} s [{f(x['saving_s']['ci95'][0], 1)}, {f(x['saving_s']['ci95'][1], 1)}]; {x['no_preemption_unfinished_runs']} of 30 unfinished without preemption"
            elif h == "H-8":
                obs = f"(a) {x['a_grants_to_intruder_main_total']} grants; (b) grants median {x['b_grants_median']:g}, {x['b_runs_with_grant']} of {x['b_runs']} runs; (c) +{f(x['c_difference_s']['median'], 2)} s [{f(x['c_difference_s']['ci95'][0], 2)}, {f(x['c_difference_s']['ci95'][1], 2)}]"
            elif h == "H-9":
                obs = f"SSI {f(x['ratio_SSI']['median'], 3)} [{f(x['ratio_SSI']['ci95'][0], 3)}, {f(x['ratio_SSI']['ci95'][1], 3)}]"
            elif h == "H-10":
                obs = "; ".join(f"{k} {f(r['median'], 3)}" for k, r in x["ratio"].items())
            else:
                obs = ""
            marker = "A2 post-hoc breakdown; test design fault, verdict kept" if h == "H-6" else ""
            rows.append((h, x["threshold"], obs, x["verdict"], marker, f"`{rel(CAV)}`"))
    if os.path.exists(H6B):
        b = json.load(open(H6B))
        s = b["summary"]
        obs = "; ".join(f"{k}: {v['trusting_receivers_total']} trusting, {v['trusting_refusing_after_total']} refused; {v['late_receivers_total']} late, {v['late_refusing_first_total']} refused first" for k, v in s.items())
        rows.append(("H-6b", b["threshold"] if isinstance(b["threshold"], str) else json.dumps(b["threshold"]), obs, b["verdict"], "A3: written after the H-6 data; not a blind prediction", f"`{rel(H6B)}`"))
    for item, thr, obs, ver, marker, row in REGISTER_ROWS:
        rows.append((item, thr, obs, ver, marker, f"register {row}"))
    return rows


def demote(md):
    return re.sub(r"^(#{1,4}) ", lambda m: "#" * (len(m.group(1)) + 2) + " ", md, flags=re.M)


def build():
    out = ["---", "id: CB-APP-F-preregistrations", "kind: appendix", "extends: Ch. 3 §3.9",
           "sources: [" + ", ".join(p for _, _, p in DOCS) + ", cv2x-testbed/cav/results/verdicts.json, cv2x-testbed/cav/results_h6/h6_retest.json, 5_zkp-agent-identity/results/zkvin_bench.json, register #33 #38 #44–#48 #58 #60–#62]",
           "status: drafted", "generated_by: tools/thesis_code_side/make_prereg_appendix.py (do not edit; run the script)",
           "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 0", "---", "",
           "# Appendix F — The pre-registrations, verbatim, with verdicts", "",
           "F.0 is the verdict table. F.1 to F.5 reproduce the pre-registration documents as committed, with headings demoted",
           "two levels and nothing else changed; the SHA-256 of each source file is given so the copy can be checked against",
           "the repository. Amendments are inside the documents, each dated and marked post hoc or not by its author.", "",
           "## F.0 Verdicts", "",
           "Observed values come from the committed verdict file named in the last column, or from the thesis register row",
           "(`docs/MEASUREMENT_CONDITIONS.md`) where the verdict was recorded there. A marker names the amendment that bears on the item.", "",
           "| Item | Threshold | Observed | Verdict | Amendment / post-hoc marker | Source |", "|---|---|---|---|---|---|"]
    for r in verdict_rows():
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    out.append("")
    for sec, title, path in DOCS:
        full = os.path.join(ROOT, path)
        raw = open(full, "rb").read()
        sha = hashlib.sha256(raw).hexdigest()
        text = raw.decode("utf-8")
        out.append(f"## {sec} {title}")
        out.append("")
        out.append(f"Source `{path}`, {len(text.splitlines())} lines, SHA-256 `{sha}`.")
        out.append("")
        out.append(demote(text).rstrip("\n"))
        out.append("")
    return "\n".join(out) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print(f"STALE: {rel(OUT)} differs from its sources; run {rel(__file__)}")
            sys.exit(1)
        print("pre-registration appendix up to date")
        return
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {rel(OUT)} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
