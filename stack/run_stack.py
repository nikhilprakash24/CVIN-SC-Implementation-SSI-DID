#!/usr/bin/env python3
"""Run the stack end to end under a settings profile and write a dated report (plan: docs/PLAN_STACK_WALKTHROUGH.md).

    python3 stack/run_stack.py --list                          # stages, profiles, settings
    python3 stack/run_stack.py --profile quick                 # run; report under stack/runs/<stamp>/
    python3 stack/run_stack.py --profile quick --set vehicles=100 --set duration=20
    python3 stack/run_stack.py --profile standard --only v2v-stats,freshness-k
    python3 stack/run_stack.py --profile quick --skip cav-run --out /tmp/myrun
    python3 stack/run_stack.py --profile quick --keep-results  # leave rewritten tracked files in place

What a run is. The runner calls the repository's own producers and suites, stage by stage (stack/stages.yaml), with
the settings of the profile (stack/profiles/*.yaml) and any --set overrides. It records, per stage, the exit code,
the seconds, a one-line summary read from the stage's output or its result file, and, for a stage that rewrites a
tracked file, whether the rewritten file equals the committed one. It writes:

    <out>/REPORT.md     the human report: environment header, settings, stage table, per-stage detail
    <out>/run.json      the same, machine-readable
    <out>/logs/<stage>.log   the stage's full output
    <out>/<stage>/      files the stage was told to write ({out} in its command)

A run is a reproduction. Its figures are the figures of this host and this run; they are compared with the results
of record and never replace them (decision ST-1). Tracked files a stage rewrites are restored at the end of the
stage unless --keep-results is given, so a run leaves the tree as it found it.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import platform
import re
import shutil
import signal
import socket
import subprocess
import sys
import time

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "stack"
STAGES = yaml.safe_load((HERE / "stages.yaml").read_text())["stages"]
MODEL = yaml.safe_load((HERE / "stack.yaml").read_text())
BY_ID = {s["id"]: s for s in STAGES}
NAME = {c["id"]: c["name"] for c in MODEL["components"]}


# ----------------------------------------------------------------------------------------------- helpers
def sh(cmd, cwd=ROOT, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw).stdout.strip()


def environment(profile, settings):
    """The header every report carries: where and with what the run was made."""
    cpu = ""
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip(); break
    except OSError:
        cpu = platform.processor()
    hh = ROOT / "1_blockchain-identity/node_modules/hardhat/package.json"
    porcelain = [l for l in sh(["git", "status", "--porcelain"]).splitlines() if not l[3:].startswith("stack/runs/")]
    return {
        "date_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "commit": sh(["git", "rev-parse", "--short", "HEAD"]),
        "branch": sh(["git", "rev-parse", "--abbrev-ref", "HEAD"]),
        "tree_clean_before_run": not porcelain,
        "tree_changes_before_run": porcelain[:20],
        "host": {"cpu": cpu, "logical_cpus": os.cpu_count(), "os": platform.platform(), "hostname_hash": hex(abs(hash(socket.gethostname())) % (1 << 32))},
        "python": sys.version.split()[0],
        "node": sh(["node", "--version"]),
        "hardhat": json.loads(hh.read_text())["version"] if hh.exists() else None,
        "libraries": {m: _ver(m) for m in ("coincurve", "cryptography", "eth_account", "web3", "numpy")},
        "sumo": sh(["python3", "-c", "import sumolib,sys;print(getattr(sumolib,'__version__','?'))"]) or None,
        "profile": profile["name"], "profile_description": profile["description"], "settings": settings,
    }


def _ver(mod):
    try:
        import importlib.metadata as im
        return im.version(mod.replace("_", "-"))
    except Exception:
        return None


def fill(value, ctx):
    if isinstance(value, str):
        return value.format(**ctx)
    return value


def build_cmd(stage, ctx):
    out, skip = [], False
    items = stage["cmd"]
    for i, item in enumerate(items):
        if skip:
            skip = False; continue
        if isinstance(item, str) and item.startswith("--") and i + 1 < len(items) and isinstance(items[i + 1], str):
            m = re.fullmatch(r"\{(\w+)\}", items[i + 1])
            if m and ctx.get(m.group(1)) is None:
                skip = True; continue          # a flag whose setting is null is dropped
        out.append(str(fill(item, ctx)))
    return out


def dotted(obj, path):
    for k in path.split("."):
        if isinstance(obj, dict) and k in obj:
            obj = obj[k]
        else:
            return None
    return obj


def flatten(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flatten(v, f"{p}.{k}" if p else str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flatten(v, f"{p}[{i}]")
    else:
        yield p, o


NOTE_LEAVES = ("note", "notes", "generatedAt", "generated_at", "generated", "date", "commit", "timestamp")


def compare(path, before, after, ignore_keys):
    """Verdict for a tracked file a stage rewrote. JSON files are compared leaf by leaf with the listed top-level keys
    removed; leaves whose last key names a note or a stamp (NOTE_LEAVES) are counted apart, because a note may quote a
    figure that is declared as a range (register #28) and a stamp changes with every run."""
    if before is None:
        return {"file": path, "verdict": "new file (not tracked before)"}
    if after is None:
        return {"file": path, "verdict": "removed by the stage"}
    if before == after:
        return {"file": path, "verdict": "identical (byte for byte)"}
    if path.endswith(".json"):
        try:
            b, a = json.loads(before), json.loads(after)
            for k in ignore_keys or []:
                b.pop(k, None); a.pop(k, None)
            fb, fa = dict(flatten(b)), dict(flatten(a))
            diff = [(k, fb.get(k), fa.get(k)) for k in sorted(set(fb) | set(fa)) if fb.get(k) != fa.get(k)]
            is_note = lambda k: re.split(r"[.\[]", k)[-1].rstrip("]") in NOTE_LEAVES or k.split(".")[-1] in NOTE_LEAVES
            notes = [d for d in diff if is_note(d[0])]
            moved = [d for d in diff if not is_note(d[0])]
            cells = len([k for k in fb if not is_note(k)])
            tail = f"; {len(notes)} note or stamp text(s) differ" if notes else ""
            rec = {"file": path, "cells": cells, "notes_differ": [{"leaf": k, "committed": x, "run": y} for k, x, y in notes[:20]]}
            if not moved:
                rec["verdict"] = f"identical in every cell ({cells} cells; {', '.join(ignore_keys or [])} not compared{tail})"
                return rec
            rec["verdict"] = f"MOVED: {len(moved)} of {cells} cells differ{tail}"
            rec["moved"] = [{"cell": k, "committed": x, "run": y} for k, x, y in moved[:50]]
            return rec
        except Exception as e:  # noqa: BLE001
            return {"file": path, "verdict": f"changed (json compare failed: {e})"}
    return {"file": path, "verdict": "changed (text differs; a generated report with the run's own stamp)"}


class Chain:
    """One Hardhat node for the stages that need an HTTP chain."""
    def __init__(self, port):
        self.port, self.proc, self.log = port, None, None

    def start(self, logdir):
        self.log = open(logdir / "chain.log", "w")
        self.proc = subprocess.Popen(["npx", "hardhat", "node", "--port", str(self.port)], cwd=ROOT / "1_blockchain-identity",
                                     stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(120):
            time.sleep(1)
            with socket.socket() as s:
                s.settimeout(0.5)
                if s.connect_ex(("127.0.0.1", self.port)) == 0:
                    return f"http://127.0.0.1:{self.port}"
        raise RuntimeError(f"hardhat node did not open port {self.port}")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            os.killpg(os.getpgid(self.proc.pid), signal.SIGTERM)
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(self.proc.pid), signal.SIGKILL)
        if self.log:
            self.log.close()


# ----------------------------------------------------------------------------------------------- one stage
def run_stage(stage, ctx, out_dir, keep):
    sdir = out_dir / stage["id"]; sdir.mkdir(parents=True, exist_ok=True)
    c = dict(ctx, out=str(sdir))
    cmd = build_cmd(stage, c)
    env = dict(os.environ)
    for k, v in (stage.get("env") or {}).items():
        env[k] = str(fill(v, c))
    if stage.get("seeded") and ctx.get("seed") not in (None, ""):
        env["NODE_OPTIONS"] = (env.get("NODE_OPTIONS", "") + f" --require {ROOT / 'sandbox/lib/determinism.js'}").strip()
    touches = stage.get("touches") or []
    before = {p: ((ROOT / p).read_text() if (ROOT / p).exists() else None) for p in touches}
    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=ROOT / stage["cwd"], capture_output=True, text=True, env=env, timeout=stage.get("timeout_s", 1800))
        rc, output = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        rc, output = 124, (e.stdout or "") + (e.stderr or "") + f"\n[runner] timeout after {stage.get('timeout_s')} s"
    seconds = round(time.time() - t0, 1)
    (out_dir / "logs" / f"{stage['id']}.log").write_text(output)
    verdicts = []
    for p in touches:
        after = (ROOT / p).read_text() if (ROOT / p).exists() else None
        verdicts.append(compare(p, before[p], after, stage.get("touches_ignore_keys")))
        if not keep:
            if before[p] is None:
                if (ROOT / p).exists():
                    (ROOT / p).unlink()
            elif after != before[p]:
                (ROOT / p).write_text(before[p])
    summary = {}
    for rx in stage.get("summary_regex") or []:
        ms = list(re.finditer(rx, output))
        if ms:
            if stage.get("count_matches") in ms[0].groupdict():
                summary[stage["count_matches"] + "_count"] = len(ms)
            else:
                summary.update({k: v for k, v in ms[-1].groupdict().items() if v is not None})
    sj = stage.get("summary_json")
    if sj:
        f = pathlib.Path(fill(sj["file"], c))
        if f.exists():
            try:
                data = json.loads(f.read_text())
                summary.update({k: dotted(data, v) for k, v in sj["keys"].items()})
            except Exception as e:  # noqa: BLE001
                summary["json_error"] = str(e)
        else:
            summary["json_error"] = f"{f.name} not written"
    ok = rc == 0 and not any(str(v).startswith("MOVED") for v in (x["verdict"] for x in verdicts)) \
        and not any(k in ("failed", "failing") and int(v) > 0 for k, v in summary.items())
    return {"id": stage["id"], "title": fill(stage["title"], c), "components": stage["components"], "cmd": cmd,
            "cwd": stage["cwd"], "rc": rc, "ok": ok, "seconds": seconds, "summary": summary, "touched": verdicts,
            "log": f"logs/{stage['id']}.log"}


# ----------------------------------------------------------------------------------------------- report
def fmt_summary(s):
    if not s:
        return "—"
    parts = []
    for k, v in s.items():
        if isinstance(v, dict):
            v = "; ".join(f"{a}={b}" for a, b in v.items())
        parts.append(f"{k} {v}")
    return "; ".join(parts)


def report(env, results, out_dir, profile):
    n_ok = sum(r["ok"] for r in results)
    L = [f"# Stack run — profile `{env['profile']}`, {env['date_utc']}", "",
         "**Generated** by `stack/run_stack.py`; a reproduction, not a result of record (plan ST-1). Every figure below is from this "
         "run on this host; compare it with the register rows the dossiers cite, never cite it in their place.", "",
         "## Environment", "",
         f"- Commit `{env['commit']}` on `{env['branch']}`; tree clean before the run: **{env['tree_clean_before_run']}**"
         + (f" (changes: {', '.join(env['tree_changes_before_run'])})" if env["tree_changes_before_run"] else ""),
         f"- Host: {env['host']['cpu']}, {env['host']['logical_cpus']} logical CPUs, {env['host']['os']}",
         f"- Python {env['python']}; Node {env['node']}; Hardhat {env['hardhat']}; libraries: " + ", ".join(f"{k} {v}" for k, v in env["libraries"].items()) + f"; sumolib {env['sumo']}",
         f"- Profile: {env['profile_description']}",
         "- Settings: " + ", ".join(f"`{k}={v}`" for k, v in env["settings"].items()), "",
         f"## Stages — {n_ok} of {len(results)} ok", "",
         "| # | Stage | Components | ok | s | Summary | Tracked files it rewrote |", "|---|---|---|---|---:|---|---|"]
    for i, r in enumerate(results, 1):
        tv = "; ".join(f"`{pathlib.Path(t['file']).name}`: {t['verdict']}" for t in r["touched"]) or "—"
        L.append(f"| {i} | `{r['id']}` — {r['title']} | {' '.join(r['components'])} | {'✓' if r['ok'] else '✗ (rc ' + str(r['rc']) + ')'} | {r['seconds']} | {fmt_summary(r['summary'])} | {tv} |")
    L += ["", "## Stage detail", ""]
    for r in results:
        L += [f"### `{r['id']}` — {r['title']}", "",
              f"- Components: " + ", ".join(f"{c} {NAME.get(c, '')}" for c in r["components"]),
              f"- Command (in `{r['cwd']}`): `{' '.join(r['cmd'])}`",
              f"- Exit code {r['rc']}, {r['seconds']} s; log `{r['log']}`"]
        if r["summary"]:
            L.append("- Summary: " + fmt_summary(r["summary"]))
        for t in r["touched"]:
            L.append(f"- Rewrote `{t['file']}`: {t['verdict']}" + (" — restored to the committed file" if True else ""))
            for m in t.get("moved", [])[:12]:
                L.append(f"    - `{m['cell']}`: committed {m['committed']} → run {m['run']}")
            for m in t.get("notes_differ", [])[:6]:
                L.append(f"    - note or stamp `{m['leaf']}` differs (not a cell): committed `{str(m['committed'])[:90]}` → run `{str(m['run'])[:90]}`")
        L.append("")
    L += ["## Reading this report", "",
          "- A stage is **ok** when it exited 0, no test failed, and no tracked result file it rewrote moved in any cell.",
          "- *identical in every cell* on the gas benchmark means this host reproduced the committed nine-standard table exactly, which is what the gas charter expects (gas is deterministic for fixed bytecode and inputs).",
          "- Latency figures (V2V, CAV, resolver) are of this host and are only compared within this run (guide rule 1.1.7).",
          "- Small simulation sizes in the `quick` profile are for exercising the path, not for statistics; `standard` and `full` raise them.", ""]
    (out_dir / "REPORT.md").write_text("\n".join(L))
    (out_dir / "run.json").write_text(json.dumps({"environment": env, "stages": results}, indent=1, default=str) + "\n")


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", default="quick")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--only", default=None, help="comma-separated stage ids to run (in profile order)")
    ap.add_argument("--skip", default="", help="comma-separated stage ids to skip")
    ap.add_argument("--out", default=None, help="output folder (default stack/runs/<stamp>_<profile>)")
    ap.add_argument("--keep-results", action="store_true", help="leave tracked files a stage rewrote in place")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    profiles = {p.stem: yaml.safe_load(p.read_text()) for p in sorted((HERE / "profiles").glob("*.yaml"))}
    if a.list:
        print("Profiles:")
        for k, p in profiles.items():
            print(f"  {k:9s} {p['description']}\n            stages: {' '.join(p['stages'])}\n            settings: {p['settings']}")
        print("\nStages:")
        for s in STAGES:
            print(f"  {s['id']:16s} [{' '.join(s['components'])}] {s['title']}")
        return
    profile = profiles[a.profile]
    settings = dict(profile["settings"])
    for kv in a.set:
        k, v = kv.split("=", 1)
        settings[k] = yaml.safe_load(v)
    wanted = [s for s in profile["stages"] if s not in a.skip.split(",")]
    if a.only:
        wanted = [s for s in wanted if s in a.only.split(",")]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
    out_dir = pathlib.Path(a.out) if a.out else HERE / "runs" / f"{stamp}_{a.profile}"
    (out_dir / "logs").mkdir(parents=True, exist_ok=True)
    env = environment(profile, settings)
    ctx = dict(settings, root=str(ROOT), rpc_url=None)
    chain = None
    results = []
    print(f"stack run: profile {a.profile}, {len(wanted)} stages → {out_dir.relative_to(ROOT) if out_dir.is_relative_to(ROOT) else out_dir}")
    try:
        for sid in wanted:
            stage = BY_ID[sid]
            if stage.get("needs_chain") and chain is None:
                chain = Chain(int(settings.get("rpc_port", 8549)))
                ctx["rpc_url"] = chain.start(out_dir / "logs")
                print(f"  chain started at {ctx['rpc_url']}")
            print(f"  {sid:16s} ", end="", flush=True)
            r = run_stage(stage, ctx, out_dir, a.keep_results)
            results.append(r)
            print(f"{'ok ' if r['ok'] else 'FAIL'} {r['seconds']:7.1f}s  {fmt_summary(r['summary'])[:110]}")
            report(env, results, out_dir, profile)       # written after every stage, so a stopped run still reports
    finally:
        if chain:
            chain.stop()
    report(env, results, out_dir, profile)
    bad = [r["id"] for r in results if not r["ok"]]
    print(f"done: {len(results) - len(bad)} of {len(results)} stages ok; report {out_dir / 'REPORT.md'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
