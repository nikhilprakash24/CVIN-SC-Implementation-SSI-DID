"""The CAV trace export (cav/trace_export.py; docs/PLAN_CAV_TRACES.md gates G-1 and the format)."""
import gzip
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("libsumo")

TESTBED = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, PYTHONHASHSEED="0")
FORBIDDEN = ("signature", "credential", "private", "proof", "certificate", "secret")


def _counts(r):
    """Everything in a result that is a count or a decision, and nothing that is a timing."""
    return {"classes": {n: {s: (v["deliveries"], v["accepted"], v["rejected"]) for s, v in c["stacks"].items()}
                        for n, c in r["classes"].items()},
            "unsampled": {n: c["unsampled"] for n, c in r["classes"].items()},
            "attacks": r["attacks"], "exposure": r["revocation_exposure"], "summary": r["scenario_summary"],
            "vehicles": r["vehicles_seen"], "first_contacts": r["first_contact"]["pairs"], "events": r["events"]}


def _run(args, cwd=TESTBED):
    subprocess.run([sys.executable, *args], cwd=cwd, env=ENV, check=True, capture_output=True, text=True)


@pytest.fixture(scope="module")
def traced(tmp_path_factory):
    d = tmp_path_factory.mktemp("trace")
    _run(["cav/trace_export.py", "c1_platoon", "refresh_k1", "3", "--duration", "50", "--out-dir", str(d),
          "--result", str(d / "traced.json")])
    _run(["-m", "cav.run_one", "c1_platoon", "refresh_k1", "3", "--duration", "50", "--out", str(d / "plain.json")])
    events = {}
    for stack in ("pki", "ssi"):
        with gzip.open(d / f"c1_platoon__refresh_k1__seed3__{stack}.jsonl.gz", "rt") as fh:
            events[stack] = [json.loads(line) for line in fh]
    return d, events


def test_a_traced_run_takes_the_same_decisions_as_an_untraced_run(traced):
    d, _ = traced
    a, b = json.loads((d / "traced.json").read_text()), json.loads((d / "plain.json").read_text())
    assert _counts(a) == _counts(b)
    assert sum(c["stacks"]["SSI"]["deliveries"] for c in a["classes"].values()) > 1000   # the run did something


def test_each_stack_file_is_a_cvin_v2v_trace_with_the_run_in_its_header(traced):
    _, events = traced
    for stack, evs in events.items():
        h = evs[0]
        assert h["type"] == "header" and h["schema"] == "cvin-v2v-trace/1"
        assert h["stack"] == stack.upper() and h["scenario"] == "c1_platoon" and h["seed"] == 3
        assert h["environment"]["pythonhashseed"] == "0" and h["caveat"]
        assert h["edges"] and all(lane["shape"] for e in h["edges"] for lane in e["lanes"])
        assert {e["type"] for e in evs[1:]} >= {"enroll", "step", "tx", "rx", "revoke", "scenario"}


def test_the_trace_agrees_with_the_result_and_every_rx_names_a_tx(traced):
    d, events = traced
    res = json.loads((d / "traced.json").read_text())
    for stack, evs in events.items():
        tx = {e["msg"]: e for e in evs if e["type"] == "tx"}
        rx = [e for e in evs if e["type"] == "rx"]
        assert all(e["msg"] in tx for e in rx)
        for name, c in res["classes"].items():
            mine = [e for e in rx if tx[e["msg"]]["kind"] == name]
            s = c["stacks"][stack.upper()]
            assert len(mine) == s["deliveries"] and sum(e["ok"] for e in mine) == s["accepted"]
        assert all((e["reason"] is None) == e["ok"] for e in rx)


def test_the_revoked_member_is_refused_in_the_ssi_trace_after_the_revocation(traced):
    _, events = traced
    evs = events["ssi"]
    rev = next(e for e in evs if e["type"] == "revoke")
    tx = {e["msg"]: e for e in evs if e["type"] == "tx"}
    after = [e for e in evs if e["type"] == "rx" and tx[e["msg"]]["from"] == rev["station"] and e["t"] > rev["t"] + 0.5]
    assert after and not any(e["ok"] for e in after if tx[e["msg"]]["cls"] == "role")
    assert all(e["why"] for e in after if not e["ok"])          # every refusal carries the layer's reason


def test_no_key_material_signature_or_credential_is_written(traced):
    _, events = traced

    def keys(o):
        if isinstance(o, dict):
            for k, v in o.items():
                yield k
                yield from keys(v)
        elif isinstance(o, list):
            for v in o:
                yield from keys(v)

    for evs in events.values():
        seen = {k.lower() for e in evs for k in keys(e)}
        assert not [k for k in seen if any(f in k for f in FORBIDDEN)]


def test_the_engine_and_scenarios_are_not_edited_by_the_trace_module():
    src = (TESTBED / "cav" / "trace_export.py").read_text()
    assert "class TracedEngine(E.Engine)" in src
    for name in ("_process", "_flush", "_periodic", "_receivers_of", "results", "_exposure", "_first_contact"):
        assert f"def {name}(" not in src        # the decision path is inherited, never replaced
