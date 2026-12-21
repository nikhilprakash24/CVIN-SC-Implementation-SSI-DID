"""
Scenario X4 (dual-stack intersection, WP 1.1): policy semantics, fault
detection, cut-over advisory behaviour and determinism by seed.

Real crypto, mock mobility, no chain. Asserts outcomes, not latency.
"""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'sumo'))

import pytest  # noqa: E402

from dual_stack import (  # noqa: E402
    Decision, DualStackIdentityLayer, PathResult, Policy, RunConfig, decide, run_once,
)
from run_dual_stack_sweep import h7_verdict  # noqa: E402

OK, BAD, ABSENT = PathResult(True, True, 1.0), PathResult(True, False, 2.0), PathResult(False)


@pytest.mark.parametrize("pki,ssi,policy,expected", [
    (OK, OK, Policy.ACCEPT_EITHER, Decision.ACT),
    (BAD, OK, Policy.ACCEPT_EITHER, Decision.ACT),
    (OK, BAD, Policy.ACCEPT_EITHER, Decision.ACT),
    (BAD, BAD, Policy.ACCEPT_EITHER, Decision.REJECT),
    (BAD, ABSENT, Policy.ACCEPT_EITHER, Decision.REJECT),
    (OK, BAD, Policy.SHADOW, Decision.ACT),       # acts on PKI
    (BAD, OK, Policy.SHADOW, Decision.REJECT),
    (OK, ABSENT, Policy.SHADOW, Decision.ACT),
    (OK, ABSENT, Policy.CUTOVER, Decision.ADVISORY),   # PKI-only after D
    (BAD, ABSENT, Policy.CUTOVER, Decision.REJECT),
    (OK, BAD, Policy.CUTOVER, Decision.REJECT),
    (BAD, OK, Policy.CUTOVER, Decision.ACT),
])
def test_policy_decisions(pki, ssi, policy, expected):
    assert decide(policy, pki, ssi).decision is expected


def test_shadow_logs_disagreement_only_when_paths_differ_and_costs_both():
    assert decide(Policy.SHADOW, OK, BAD).disagreement
    assert decide(Policy.SHADOW, BAD, OK).disagreement
    assert not decide(Policy.SHADOW, OK, OK).disagreement
    assert not decide(Policy.SHADOW, OK, ABSENT).disagreement
    assert decide(Policy.SHADOW, OK, OK).cost_ms == 2.0
    # accept-either stops after the SSI path verifies
    assert decide(Policy.ACCEPT_EITHER, OK, OK).cost_ms == 1.0
    assert decide(Policy.ACCEPT_EITHER, OK, BAD).cost_ms == 3.0


def _layer_with(dual=True):
    layer = DualStackIdentityLayer(clock=lambda: 0.0)
    layer.enroll("tx", dual, vin="X4TX")
    layer.enroll("rx", dual, vin="X4RX")
    msg = {"msg_type": "BSM", "seq": 1, "sender": "tx", "timestamp": 0.0}
    return layer, msg


def test_dual_envelope_carries_both_signatures_and_verifies():
    layer, msg = _layer_with()
    env = layer.sign("tx", msg)
    pki, ssi = layer.verify("rx", env, now=0.0)
    assert pki.ok and ssi.ok
    single = DualStackIdentityLayer(clock=lambda: 0.0)
    single.enroll("tx", False)
    env1 = single.sign("tx", msg)
    assert "ssi" not in env1
    assert layer.envelope_bytes(env)[0] > single.envelope_bytes(env1)[0]
    assert layer.envelope_bytes(env)[1] > single.envelope_bytes(env1)[1]


def test_tampered_ssi_signature_is_flagged_and_not_acted_on_after_cutover():
    layer, msg = _layer_with()
    env = layer.sign("tx", msg)
    sig = env["ssi"]["signature"]
    env["ssi"]["signature"] = sig[:-4] + ("0000" if not sig.endswith("0000") else "1111")
    pki, ssi = layer.verify("rx", env, now=0.0)
    assert pki.ok and not ssi.ok
    assert decide(Policy.SHADOW, pki, ssi).disagreement
    assert decide(Policy.CUTOVER, pki, ssi).decision is Decision.REJECT


@pytest.mark.parametrize("which", ["pki", "ssi"])
def test_revoked_path_fails_before_first_contact(which):
    layer, msg = _layer_with()
    (layer.revoke_pki if which == "pki" else layer.revoke_ssi)("tx")
    pki, ssi = layer.verify("rx", layer.sign("tx", msg), now=0.0)
    assert (pki.ok, ssi.ok) == ((False, True) if which == "pki" else (True, False))


FULL = RunConfig(adoption=1.0, seed=3, vehicles=12, duration_s=1.0)


def test_shadow_detects_every_injected_revocation_disagreement():
    r = run_once(FULL)
    assert r.n_dual == 12 and len(r.faults["F-PKI"]) == 2 and len(r.faults["F-SSI"]) == 2
    for f in ("F-PKI", "F-SSI"):
        assert r.counts["fault_delivered"][f] > 0
        assert r.counts["fault_disagreements"][f] == r.counts["fault_delivered"][f]
    assert r.counts["clean_disagreements"] == 0
    acted = r.counts["fault_acted"]
    # each policy acts on the side it trusts; only shadow+cutover together cover both
    assert acted["F-PKI"]["SHADOW"] == 0 and acted["F-PKI"]["CUTOVER"] == acted["F-PKI"]["ACCEPT_EITHER"] > 0
    assert acted["F-SSI"]["CUTOVER"] == 0 and acted["F-SSI"]["SHADOW"] == acted["F-SSI"]["ACCEPT_EITHER"] > 0


def test_cutover_makes_pki_only_fleet_advisory():
    r = run_once(RunConfig(adoption=0.0, seed=3, vehicles=12, duration_s=1.0))
    dec = r.counts["clean_decisions"]
    assert r.counts["clean_delivered"] > 0
    assert dec["CUTOVER"]["act"] == 0
    assert dec["CUTOVER"]["advisory"] == r.counts["clean_delivered"]
    assert dec["ACCEPT_EITHER"]["act"] == dec["SHADOW"]["act"] == r.counts["clean_delivered"]
    assert r.faults == {"F-PKI": [], "F-SSI": []}


def test_outcomes_are_deterministic_by_seed():
    a, b = run_once(FULL), run_once(FULL)
    assert a.outcome_signature() == b.outcome_signature()
    c = run_once(RunConfig(adoption=1.0, seed=4, vehicles=12, duration_s=1.0))
    assert c.outcome_signature() != a.outcome_signature()


def test_h7_verdict_rule_is_computed():
    def row(flagged, ratio):
        return {"adoption_pct": 50, "h7_cost_ratio_all_dual": ratio,
                "shadow_detection": {"F-PKI": {"flagged": flagged, "delivered": 10},
                                     "F-SSI": {"flagged": 10, "delivered": 10}}}
    assert h7_verdict([row(10, 1.5)])["verdict"] == "PASS"
    assert h7_verdict([row(9, 1.5)])["verdict"] == "FAIL"
    assert h7_verdict([row(10, 2.0)])["verdict"] == "FAIL"
