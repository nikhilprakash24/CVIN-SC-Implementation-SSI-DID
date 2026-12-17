"""
Scenario X10 (WP 6.4): the robotaxi as an economic agent, against a Hardhat node.
ERC-8004-shaped agent entry (CVINAgentRegistry) -> ModelProvenance VC + certified model hash in
CVINTrustRegistry -> operator delegation (VC + capped session key on the hardened account) ->
passenger VP hail -> fare, X1 toll, X6 charge -> passenger-signed reputation entry.

Asserts outcomes and revert reasons, never latency. All parties and data are SYNTHETIC.
"""

import os
import sys

import pytest
from eth_account import Account

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from robotaxi_agent import (CHARGE_DEPOSIT, DAY, DELEGATION_S, PAYMENT_SCHEMA, PROVENANCE_SCHEMA,  # noqa: E402
                            SPEND_CAP_PER_DAY, TOLL_FEE, RobotaxiWorld, _enc, run_story)


@pytest.fixture
def world(rpc_url):
    w = RobotaxiWorld(rpc_url).deploy()
    w.certify_model()
    return w


def test_scenario_schemas_validate_with_keyword_arguments():
    assert PROVENANCE_SCHEMA.schema_id == "cvin:x10:ModelProvenanceCredential"
    ok, _ = PROVENANCE_SCHEMA.validate({"model_hash": "0x" + "ab" * 32, "model_name": "m",
                                        "safety_case_uri": "urn:x", "ai_act_conformity": "PLACEHOLDER"})
    assert ok
    bad, errs = PROVENANCE_SCHEMA.validate({"model_hash": "not-a-hash", "model_name": "m",
                                            "safety_case_uri": "urn:x", "ai_act_conformity": "x"})
    assert not bad and errs
    assert not PAYMENT_SCHEMA.validate({"payment_ability": "yes", "age_over_18": True, "account_ref": "r"})[0]


def test_full_ride_hail_toll_charge_reputation(rpc_url):
    r = run_story(rpc_url, need_age=True)
    assert r["av_lane"]["admitted"] and r["passenger_check"]["ok"]
    assert r["hail"]["accepted"] and r["hail"]["disclosed"] == ["age_over_18", "payment_ability"]
    assert r["fare_paid"] and r["toll"]["paid"] and r["charge"]["charged"]
    assert r["remaining_today"] == SPEND_CAP_PER_DAY - TOLL_FEE - CHARGE_DEPOSIT
    assert r["reputation"] == {"ok": True, "count": 1, "sum": 5}


def test_revoked_model_hash_is_refused_at_the_av_lane(world):
    assert world.av_lane_check()["admitted"]
    world.revoke_model(world.model_hash)
    r = world.av_lane_check()
    assert not r["admitted"] and r["reason"] == "model_not_on_authority_list"


def test_uncertified_model_swap_is_refused_at_the_av_lane(world):
    world.running_model = b"\x11" * 32       # robotaxi now runs a model the VC does not name
    r = world.av_lane_check()
    assert not r["admitted"] and r["reason"] == "model_hash_mismatch"


def test_spend_over_the_daily_cap_fails(world):
    d = world.delegate()
    assert world.pay_toll(d)["paid"]
    over = SPEND_CAP_PER_DAY - TOLL_FEE + 1
    r = world.session_op(d, world.stable.address, _enc(world.stable, "approve", [world.channel.address, over]))
    assert not r.ok and "daily cap exceeded" in r.reason
    c = world.charge(d, deposit=over)
    assert not c["charged"] and "daily cap exceeded" in c["reason"]


def test_reputation_entry_from_a_non_passenger_is_rejected(world):
    p = world.new_passenger()
    rr = world.ride_receipt(p)
    outsider = Account.create()
    world._fund(outsider)
    r = world.rate(outsider, rr, value=-5, label=None)
    assert not r.ok and "NotPassenger" in r.reason
    assert world.agents.functions.getSummary(world.agent_id).call()[0] == 0
    assert world.rate(p.account, rr).ok
    again = world.rate(p.account, rr, label=None)
    assert not again.ok and "RideAlreadyRated" in again.reason


def test_operator_delegation_expired(world):
    d = world.delegate(valid_s=3600)
    assert world.passenger_checks_robotaxi()["ok"]
    world.advance(3600 + 60)
    assert world.passenger_checks_robotaxi() == {"ok": False, "reason": "delegation_expired"}
    r = world.session_op(d, world.stable.address, _enc(world.stable, "approve", [world.corridor.address, TOLL_FEE]))
    assert not r.ok and "session key expired" in r.reason


def test_out_of_zone_request_is_refused(world):
    world.delegate()
    assert world.passenger_checks_robotaxi(zone="CA-BC-WHISTLER")["reason"] == "out_of_zone"


def test_passenger_vp_replay_is_rejected(world):
    world.delegate()
    p = world.new_passenger()
    ch = world.hail_challenge()
    vp = world.present(p, ch)
    assert world.accept_hail(vp, ch)["accepted"]
    replay = world.accept_hail(vp, ch)
    assert not replay["accepted"] and replay["reason"] == "vp_invalid"


def test_age_required_but_not_disclosed_is_refused(world):
    p = world.new_passenger()
    ch = world.hail_challenge()
    r = world.accept_hail(world.present(p, ch, need_age=False), ch, need_age=True)
    assert not r["accepted"] and r["reason"] == "age_not_proven"
