#!/usr/bin/env python3
"""Generate docs/thesis-code-side/content-blocks/CB-APP-D-security-and-v2v.md from committed result files.

Sources (all read-only):
  1_blockchain-identity/test/L2-identity-system/security/securityScenarios.test.js   (D.1 scenario list)
  4_comparison-framework/security-analysis/results/security_matrix.json              (D.2 threat matrix)
  cv2x-testbed/sumo/results/v2v_latency_stats.json                                   (D.3 V2V per-run medians)
  cv2x-testbed/cav/results/verdicts.json, cv2x-testbed/cav/results/*__*.json,
  cv2x-testbed/cav/results_h6/h6_retest.json                                         (D.4 CAV suite)

Usage:  python3 tools/thesis_code_side/make_security_v2v_appendix.py [--check]
--check exits 1 if the committed block differs from what the sources produce.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/thesis-code-side/content-blocks/CB-APP-D-security-and-v2v.md")
TEST = os.path.join(ROOT, "1_blockchain-identity/test/L2-identity-system/security/securityScenarios.test.js")
MATRIX = os.path.join(ROOT, "4_comparison-framework/security-analysis/results/security_matrix.json")
V2V = os.path.join(ROOT, "cv2x-testbed/sumo/results/v2v_latency_stats.json")
CAV_DIR = os.path.join(ROOT, "cv2x-testbed/cav/results")
H6B = os.path.join(ROOT, "cv2x-testbed/cav/results_h6/h6_retest.json")


def rel(p):
    return os.path.relpath(p, ROOT)


def f(x, nd=3):
    return f"{x:.{nd}f}"


def ci(c, nd=3):
    return f"[{f(c[0], nd)}, {f(c[1], nd)}]"


def section_d1():
    src = open(TEST, encoding="utf-8").read()
    out = ["## D.1 The executed attack scenarios (strict harness)", "",
           f"Read from `{rel(TEST)}`: every `describe` block and the `it` cases inside it. The harness classifies an",
           "attempt as DEFENDED only when the transaction reverted with the named reason from the named contract; a",
           "TypeError, an ABI error, a different reason or a revert bubbled up from another contract is not a defence",
           "(the self-check block proves the classifier does this). Cases marked N/A are listed because the matrix cell",
           "exists; the attack has no surface on that contract and no transaction is sent.", ""]
    blocks = re.split(r'^describe\("', src, flags=re.M)[1:]
    total = 0
    na = 0
    for b in blocks:
        title = b.split('"', 1)[0]
        its = re.findall(r'^\s*it\("([^"]+)"', b, flags=re.M)
        out.append(f"### {title}")
        out.append("")
        out.append("| Case | Attack | Expectation as named in the test |")
        out.append("|---|---|---|")
        for i, name in enumerate(its, 1):
            if ":" in name:
                attack, rest = name.split(":", 1)
            else:
                attack, rest = "—", name
            rest = rest.strip()
            if rest.startswith("N/A"):
                na += 1
            out.append(f"| {i} | `{attack.strip()}` | {rest} |")
            total += 1
        out.append("")
    selfchk = len(re.findall(r'^\s*it\("', blocks[0], flags=re.M))
    sc = total - selfchk
    out.insert(2, f"**{total} cases in {len(blocks)} blocks**: {selfchk} harness self-checks, then {sc} scenario cells (9 standards × 6 attacks), "
                  f"of which {na} are N/A and {sc - na} are executed attacks. Register #28 reports {sc - na}/{sc - na} defended.")
    out.insert(3, "")
    return out


def section_d2():
    m = json.load(open(MATRIX))
    md = m["metadata"]
    cats = md["categories"]
    labels = md["category_labels"]
    layer = md["layers"]["on-chain"]
    run = m["run"]
    rows = list(m["standards"].items()) + list(m["offchain_ssi"].items())
    out = ["## D.2 The threat matrix", "",
           f"Read from `{rel(MATRIX)}` (generated {md['generated']}; on-chain layer commit `{layer['commit']}`, solc",
           f"{layer['solcVersion']}, Hardhat {layer['hardhat']}, OpenZeppelin {layer['ozVersion']}, chainId {layer['chainId']};",
           f"off-chain scope `{run['scope']}`, Python {run['python_version']}; code clean = {run['code_dirty'] is False},",
           f"tree clean = {run['tree_dirty'] is False}). Outcome legend: " +
           "; ".join(f"**{k}** = {v}" for k, v in md["outcome_legend"].items()) + ".",
           "Method legend: " + "; ".join(f"*{k}* = {v}" for k, v in md["method_legend"].items()) + ".", ""]
    # summary table
    out.append("| Standard | " + " | ".join(labels[c] for c in cats) + " |")
    out.append("|---|" + "---|" * len(cats))
    counts = {}
    for std, cells in rows:
        line = [std]
        for c in cats:
            cell = cells.get(c)
            if cell is None:
                line.append("—")
                continue
            o = cell["outcome"]
            counts[o] = counts.get(o, 0) + 1
            mark = "" if cell.get("method") == "executed" else "\\*"
            gas = f" ({cell['cost_proxy_gas']:,} gas)" if "cost_proxy_gas" in cell else ""
            line.append(f"{o}{mark}{gas}")
        out.append("| " + " | ".join(line) + " |")
    out.append("")
    out.append("\\* reasoned from verified source, no transaction sent. Totals: " +
               ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + f"; {sum(counts.values())} cells.")
    out.append("")
    out.append("### D.2.1 The note behind every cell")
    out.append("")
    out.append("Mechanism and evidence as recorded by the attack suite, verbatim. Addresses and revert strings are the run's own.")
    out.append("")
    for std, cells in rows:
        out.append(f"**{std}**")
        out.append("")
        for c in cats:
            cell = cells.get(c)
            if cell is None:
                continue
            ev = cell["evidence"].replace("|", "\\|")
            mech = cell["mechanism"].replace("|", "\\|")
            out.append(f"- *{labels[c]}* — **{cell['outcome']}** ({cell.get('method', '?')}). Mechanism: {mech} Evidence: {ev}")
        out.append("")
    return out


def section_d3():
    s = json.load(open(V2V))
    env = s["environment"]
    out = ["## D.3 V2V identity-verification latency: per-run medians", "",
           f"Read from `{rel(V2V)}` (commit `{env['commit'][:7]}`, {env['date_utc']}, code clean = {env['code_clean']},",
           f"tree clean = {env['tree_clean']}; {env['cpu']} × {env['logical_cpus']}, Python {env['python']},",
           "libraries " + ", ".join(f"{k} {v}" for k, v in env["libraries"].items()) + ").",
           f"{s['n_runs']} of {s['runs_requested']} runs, failed {len(s['failed_runs'])}; {s['vehicles_per_run']} vehicles per run,",
           f"{s['sim_duration_s_per_run']} s at {s['step_length_ms']} ms steps. Totals: {s['totals']['messages_sent']:,} messages",
           f"sent, {s['totals']['messages_verified']:,} verified, {s['totals']['verification_failures']:,} failures.", "",
           "**Method as recorded.** " + s["method"], "", "**Caveats as recorded.**"]
    for c in s["caveats"]:
        out.append(f"- {c}")
    out.append("")
    pops = s["per_population"]
    series = [(p, k) for p in pops for k in pops[p]]
    out.append("### D.3.1 Summary across the 30 run-medians (ms)")
    out.append("")
    out.append("| Population | Metric | Median of run-medians | 95 % CI (bootstrap) | Mean | p95 |")
    out.append("|---|---|---|---|---|---|")
    for p, k in series:
        x = pops[p][k]
        out.append(f"| {p.upper()} | {k} | **{f(x['median'], 4)}** | {ci(x['ci95'], 4)} | {f(x['mean'], 4)} | {f(x['p95'], 4)} |")
    out.append("")
    out.append("### D.3.2 Every run-median (ms), seeds 1–30")
    out.append("")
    out.append("| Seed | " + " | ".join(f"{p.upper()} {k}" for p, k in series) + " |")
    out.append("|---|" + "---|" * len(series))
    for i, seed in enumerate(s["seeds"]):
        out.append(f"| {seed} | " + " | ".join(f(pops[p][k]["run_medians"][i], 4) for p, k in series) + " |")
    out.append("")
    return out


def section_d4():
    v = json.load(open(os.path.join(CAV_DIR, "verdicts.json")))
    out = ["## D.4 The CAV scenario suite: verdicts and runs of record", "",
           f"Read from `{rel(os.path.join(CAV_DIR, 'verdicts.json'))}` ({v['_about']}) and the arm files beside it. Thresholds",
           "are those of `docs/cav-scenarios/PREREGISTRATION.md` §3; the atlas `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md` is",
           "the full report and is not repeated here.", "",
           "### D.4.1 Hypotheses", "",
           "| Id | Threshold as stored | Passed / of | Verdict |", "|---|---|---|---|"]
    hyp = v["hypotheses"]

    def key(h):
        return int(h.split("-")[1])
    for h in sorted(hyp, key=key):
        x = hyp[h]
        po = f"{x['passed']} / {x['of']}" if "of" in x else "—"
        out.append(f"| {h} | {x['threshold']} | {po} | **{x['verdict']}** |")
    out.append("")
    # per-row detail for H-1, H-2, H-3, H-5
    out.append("### D.4.2 Row detail")
    out.append("")
    out.append("**H-1 identity share of budget (median of 30 runs, 95 % CI).**")
    out.append("")
    out.append("| Scenario | Class | Stack | Budget ms | Share median | CI | Verdict |")
    out.append("|---|---|---|---|---|---|---|")
    for r in hyp["H-1"]["rows"]:
        out.append(f"| {r['scenario']} | {r['class']} | {r['stack']} | {r['budget_ms']:g} | {f(r['share_median'], 4)} | {ci(r['ci95'], 4)} | {r['verdict']} |")
    out.append("")
    out.append("**H-2 scenario headroom (median of 30 runs; min–max).**")
    out.append("")
    out.append("| Scenario | Stack | Headroom median | CI | min | max | Verdict |")
    out.append("|---|---|---|---|---|---|---|")
    for r in hyp["H-2"]["rows"]:
        out.append(f"| {r['scenario']} | {r['stack']} | **{f(r['headroom_median'], 2)}** | {ci(r['ci95'], 2)} | {f(r['min'], 2)} | {f(r['max'], 2)} | {r['verdict']} |")
    out.append("")
    out.append("**H-3 PKI ÷ SSI headroom.**")
    out.append("")
    out.append("| Scenario | Ratio median | CI | Verdict |")
    out.append("|---|---|---|---|")
    for r in hyp["H-3"]["rows"]:
        out.append(f"| {r['scenario']} | {f(r['ratio_median'], 3)} | {ci(r['ci95'], 3)} | {r['verdict']} |")
    out.append("")
    out.append(f"**H-4 attacks** ({hyp['H-4']['rejected_total']:,} rejected of {hyp['H-4']['sent_total']:,} sent).")
    out.append("")
    out.append("| Scenario | Arm | Layer | Attack | Sent | Rejected | Runs with attack | Reasons | Verdict |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for r in hyp["H-4"]["rows"]:
        rs = r["reasons"]
        reasons = ", ".join(f"{k} {v:,}" for k, v in rs.items()) if isinstance(rs, dict) else (", ".join(map(str, rs)) if isinstance(rs, list) else str(rs))
        out.append(f"| {r['scenario']} | {r['arm']} | {r['layer']} | {r['attack']} | {r['sent']:,} | {r['rejected']:,} | {r['runs_with_attack']} | {reasons} | {r['verdict']} |")
    out.append("")
    out.append("**H-5 revocation with re-check every k.**")
    out.append("")
    out.append("| Scenario | Arm | k | Accepted after revocation, max over runs | median | Seconds, max | Verdict |")
    out.append("|---|---|---|---|---|---|---|")
    for r in hyp["H-5"]["rows"]:
        out.append(f"| {r['scenario']} | {r['arm']} | {r['k']} | {r['accepted_max_over_runs']} | {r['accepted_median']} | {f(r['seconds_max_over_runs'], 2)} | {r['verdict']} |")
    out.append("")
    h6 = hyp["H-6"]
    out.append("**H-6 revocation with no re-check** (post-hoc breakdown, amendment A2: " +
               ", ".join(f"{k} = {v}" for k, v in h6["post_hoc"].items()) + ").")
    out.append("")
    out.append("| Layer | Runs | Runs where every receiver still accepts | Seconds accepted, median | Verdict |")
    out.append("|---|---|---|---|---|")
    for r in h6["rows"]:
        out.append(f"| {r['layer']} | {r['runs']} | {r['runs_all_receivers_still_accept']} | {f(r['seconds_accepted_median'], 2)} | {r['verdict']} |")
    out.append("")
    if os.path.exists(H6B):
        b = json.load(open(H6B))
        out.append(f"**H-6b (amendment A3), `{rel(H6B)}`** — commit `{b['environment']['commit'][:7]}`, {b['environment']['date_utc']}, "
                   f"code clean = {b['environment']['code_clean']}, tree clean = {b['environment']['tree_clean']}; verdict **{b['verdict']}**.")
        out.append("")
        out.append("| Layer | Runs | Runs holding | Trusting receivers | Trusting that refused after | Trusting silent in last window | Late receivers | Late refusing first message | Late accepting any |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for layer, s in b["summary"].items():
            out.append(f"| {layer} | {s['runs']} | {s['runs_holding']} | {s['trusting_receivers_total']} | {s['trusting_refusing_after_total']} | "
                       f"{s['trusting_not_accepting_in_last_window_total']} | {s['late_receivers_total']} | {s['late_refusing_first_total']} | {s['late_accepting_any_total']} |")
        out.append("")
    for h in ("H-7", "H-8", "H-9", "H-10"):
        x = hyp[h]
        out.append(f"**{h}** — stored quantities:")
        out.append("")
        for k, val in x.items():
            if k in ("threshold", "verdict", "rows"):
                continue
            if isinstance(val, dict) and "median" in val:
                extra = f", CI {ci(val['ci95'], 3)}" if "ci95" in val else ""
                out.append(f"- `{k}`: median {f(val['median'], 3)}{extra}, min {f(val['min'], 3)}, max {f(val['max'], 3)}, n = {val['n']}")
            elif isinstance(val, dict):
                out.append(f"- `{k}`: " + "; ".join(
                    f"{kk} median {f(vv['median'], 3)} CI {ci(vv['ci95'], 3)}" if isinstance(vv, dict) and "median" in vv else f"{kk} = {vv}"
                    for kk, vv in val.items()))
            else:
                out.append(f"- `{k}`: {val}")
        out.append("")
    # provenance of arms
    out.append("### D.4.3 Runs of record, per arm")
    out.append("")
    out.append("| File | Scenario | Arm | Runs | Commit | Date (UTC) | Code clean | Tree clean | SUMO | Backend | Duration s | Gate stack | Of record |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for p in sorted(glob.glob(os.path.join(CAV_DIR, "*__*.json"))):
        d = json.load(open(p))
        e, c = d["environment"], d["config"]
        out.append(f"| `{os.path.basename(p)}` | {d['scenario']} | {d['arm']} | {d['runs']} | `{e['commit'][:7]}` | {e['date_utc']} | {e['code_clean']} | {e['tree_clean']} | "
                   f"{d.get('sumo_version', '')} | {c.get('backend', '')} | {c.get('duration_s', '')} | {c.get('gate_stack', '')} | {d.get('latency_of_record', '')} |")
    s1 = sorted(glob.glob(os.path.join(CAV_DIR, "session1", "*.json")))
    if s1:
        out.append("")
        out.append("First-session files kept beside the runs of record (amendment A1, not of record for latency): " +
                   ", ".join(f"`session1/{os.path.basename(p)}`" for p in s1) + ".")
    out.append("")
    return out


def build():
    head = ["---", "id: CB-APP-D-security-and-v2v", "kind: appendix", "extends: Ch. 5 §5.4, §5.6",
            "sources: [1_blockchain-identity/test/L2-identity-system/security/securityScenarios.test.js, 4_comparison-framework/security-analysis/results/security_matrix.json, cv2x-testbed/sumo/results/v2v_latency_stats.json, cv2x-testbed/cav/results/, cv2x-testbed/cav/results_h6/h6_retest.json, register #27 #28 #63–#68]",
            "status: drafted", "generated_by: tools/thesis_code_side/make_security_v2v_appendix.py (do not edit; run the script)",
            "opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md", "author_slots: 0", "---", "",
            "# Appendix D — Security scenarios, V2V statistics and the CAV suite", "",
            "Generated from the committed result files; nothing here is typed. Register rows: #28 (security), #27 (V2V), #63–#68 (CAV).",
            "Latencies are host-dependent and comparable only within one run; gas is in gas units.", ""]
    return "\n".join(head + section_d1() + section_d2() + section_d3() + section_d4()) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print(f"STALE: {rel(OUT)} differs from its sources; run {rel(__file__)}")
            sys.exit(1)
        print("security/V2V appendix up to date")
        return
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {rel(OUT)} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
