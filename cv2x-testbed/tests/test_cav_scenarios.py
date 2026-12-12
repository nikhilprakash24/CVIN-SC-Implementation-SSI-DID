"""The CAV scenario suite on real SUMO (docs/PLAN_CAV_SCENARIOS.md, phases 1 and 2).

Each scenario runs once, in its own process (one SUMO simulation per process), for its full length or
a shortened one. A test asserts that the scenario's decision point was reached, that every injected
attack was refused for the expected reason, and, where there is one, that the counterfactual arm
without the identity check lets the attack through (so the refusal is the check's doing).
"""
import json
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from cav import requirements as R  # noqa: E402
from cav.registry import ARMS, LATENCY_ARMS, SCENARIOS  # noqa: E402


def run(scenario, arm, tmp_path, seed=1, duration=None):
    out = tmp_path / f"{scenario}_{arm}.json"
    cmd = [sys.executable, "-m", "cav.run_one", scenario, arm, str(seed), "--out", str(out)]
    if duration:
        cmd += ["--duration", str(duration)]
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-3000:]
    return json.loads(out.read_text())


def all_rejected(result, tag, reason=None):
    hits = {k: a for k, a in result["attacks"].items() if k.split("|")[0] == tag}
    assert hits, f"attack {tag} was never injected"
    for a in hits.values():
        assert a["sent"] > 0 and a["rejected"] == a["sent"], (tag, a)
        if reason:
            assert set(a["reasons"]) == {reason}, (tag, a["reasons"])


def common(result):
    assert result["sumo"]["version"].startswith("SUMO 1.28")
    assert not [w for w in result["sumo"]["first_warnings"] if w.startswith("Error")]
    assert sum(result["replay_cache_evicted_live"].values()) == 0
    bsm = result["classes"]["BSM"]["stacks"]
    for stack in ("PKI", "SSI"):
        assert bsm[stack]["deliveries"] > 0 and bsm[stack]["accepted"] == bsm[stack]["deliveries"] - sum(bsm[stack]["rejected"].values())
        assert bsm[stack]["queue"]["headroom"]["extra_0ms"] > 1.0
    assert bsm["PKI"]["deliveries"] == bsm["SSI"]["deliveries"]          # the same traffic under both stacks


# --------------------------------------------------------------------------- registry and requirements
def test_every_scenario_has_a_main_arm_and_every_critical_class_a_sourced_budget():
    assert set(ARMS) == set(SCENARIOS)
    doc = open(os.path.join(ROOT, "..", "docs", "cav-scenarios", "REQUIREMENTS.md")).read()
    for sid, cls in SCENARIOS.items():
        assert "main" in ARMS[sid] and (sid, "main") in LATENCY_ARMS
        for name, mc in cls.classes.items():
            if not mc.critical:
                continue
            assert mc.budget_source in R.BUDGETS, (sid, name)
            assert mc.budget_ms == R.BUDGETS[mc.budget_source][0]
            row = next((ln for ln in doc.splitlines() if ln.startswith(f"| **{mc.budget_source}**")), None)
            assert row is not None, f"{mc.budget_source} has no row in REQUIREMENTS.md"
            assert re.search(rf"\| {mc.budget_ms:g} ms \|", row), (mc.budget_source, row[:80])


def test_refresh_every_must_be_a_positive_integer():
    from cav.engine import Engine
    for bad in (0, -1, 1.5, True, "3"):
        with pytest.raises(ValueError):
            Engine(SCENARIOS["c2_eebl"](), 1, refresh_every=bad)


# --------------------------------------------------------------------------- scenarios
def test_c1_platoon_join_ghost_and_revocation(tmp_path):
    r = run("c1_platoon", "main", tmp_path)
    common(r)
    s = r["scenario_summary"]
    assert s["join"]["joined_t"] is not None and "joiner" in s["members_at_end"]
    assert s["unauthorised_joins"] == 0
    assert 0.5 < s["time_gap_s_median"] < 1.0                      # CACC holds a sub-second gap
    all_rejected(r, "ghost_member_pcm", "credential_invalid")
    all_rejected(r, "ghost_join_request", "credential_invalid")
    pcm = r["classes"]["PCM"]
    assert pcm["budget_ms"] == 10.0 and pcm["stacks"]["SSI"]["deliveries"] > 10_000
    # no re-check: under SSI the revoked member is still accepted by every receiver when the run ends.
    # (The PKI baseline is not asserted: a new pseudonym certificate forces a CRL check, so it refuses
    # the member at the next certificate change, until its pool of 20 certificates has been used once.)
    for layer in ("SSI-role", "SSI-vehicle"):
        e = r["revocation_exposure"][f"p3|{layer}"]
        assert e["still_accepted_at_end"] == e["receivers"] > 0
    assert "p3|PKI" in r["revocation_exposure"]


def test_c1_revocation_is_bounded_by_the_refresh_interval(tmp_path):
    r = run("c1_platoon", "refresh_k30", tmp_path, duration=52)
    for layer in ("PKI", "SSI-role", "SSI-vehicle"):
        e = r["revocation_exposure"][f"p3|{layer}"]
        assert e["still_accepted_at_end"] == 0 and e["accepted_max"] < 30
    assert r["classes"]["PCM"]["stacks"]["SSI"]["rejected"].get("revoked", 0) > 0


def test_c2_warning_reaches_the_followers_and_replays_are_refused(tmp_path):
    r = run("c2_eebl", "main", tmp_path)
    common(r)
    assert r["scenario_summary"]["braked"] and r["scenario_summary"]["receivers_warned"] > 0
    assert r["classes"]["EEBL"]["stacks"]["SSI"]["accepted"] > 0
    for tag in ("replay_in_window", "replay_after_2s", "tampered_warning"):
        all_rejected(r, tag)


def test_c3_spat_is_delivered_and_each_forgery_is_refused_for_its_own_reason(tmp_path):
    r = run("c3_intersection", "main", tmp_path, duration=40)
    common(r)
    assert r["classes"]["SPAT"]["stacks"]["SSI"]["accepted"] > 1000
    assert r["classes"]["MAP"]["stacks"]["SSI"]["accepted"] > 50
    assert r["scenario_summary"]["rsu_first_contacts"] > 0
    for tag, reason in (("rogue_rsu", "credential_invalid"), ("tampered_spat", "wrong_key"),
                        ("other_rsu", "binding"), ("map_only_rsu", "not_permitted")):
        all_rejected(r, tag, reason)


def test_c4_preemption_is_granted_to_the_emergency_vehicle_only(tmp_path):
    r = run("c4_preemption", "main", tmp_path)
    common(r)
    s = r["scenario_summary"]
    assert s["ev_finished"] and s["signals_granted_to_ev"] == 3
    assert s["grants_to_intruder"] == 0
    all_rejected(r, "unauthorised_preemption", "credential_invalid")
    assert r["classes"]["SSM"]["stacks"]["SSI"]["accepted"] > 0     # the vehicle verifies the controller's answer


def test_c4_without_the_identity_check_the_intruder_is_granted(tmp_path):
    """The counterfactual: the refusals above are the identity check's doing."""
    r = run("c4_preemption", "accept_all", tmp_path, duration=75)
    assert r["scenario_summary"]["grants_to_intruder"] > 0
    assert r["scenario_summary"]["signals_granted_to_intruder"] == 3


def test_c4_a_revoked_role_stops_being_granted(tmp_path):
    r = run("c4_preemption", "revocation_k5", tmp_path, duration=95)
    s = r["scenario_summary"]
    assert s["revoked"] and s["grants_after_revocation"]["J3"] == 0
    assert r["revocation_exposure"]["ev|SSI-role"]["accepted_max"] < 5


def test_c5_merge_is_agreed_and_forged_answers_are_refused(tmp_path):
    r = run("c5_merge", "main", tmp_path, duration=60)
    common(r)
    s = r["scenario_summary"]
    assert s["requests"] > 0 and s["agreed"] == s["requests"] and s["merged"] > 0
    all_rejected(r, "tampered_answer")
    all_rejected(r, "replayed_answer")


def test_c6_grid_load_and_replay_flood(tmp_path):
    r = run("c6_grid", "flood", tmp_path, duration=40)
    common(r)
    assert r["load"]["neighbours_in_range"]["max"] >= 40           # a dense neighbourhood
    all_rejected(r, "replay_flood")
    assert r["attacks"]["replay_flood|SSI"]["sent"] > 10_000
