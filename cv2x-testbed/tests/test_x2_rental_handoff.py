"""
Scenario X2 (WP 3.2): the rental handoff against a Hardhat node. A DMV-issued
DriverLicenceCredential (ISO 18013-5-shaped claims, selective disclosure, a
suspension Bitstring Status List entry) is verified by the car; the car's hardened
4337 account installs a capped renter session key; a mid-rental suspension is caught
at the next ignition; a co-attested return inspection drives a 2-of-3 deposit escrow.

Asserts outcomes and revert reasons, never latency. Licence data is SYNTHETIC.
"""

import os
import sys

import pytest
from eth_account import Account
from eth_account.messages import encode_defunct

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from rental_handoff import (CUSD, DAY, DEPOSIT, DMV, REQUEST, SPEND_CAP_PER_DAY, TOLL_FEE,  # noqa: E402
                            RentalHandoff, _enc, cadence_table, disclosure_bytes, licence_claims,
                            present, refusal_latency, run_story, run_suspension)


@pytest.fixture
def world(rpc_url):
    return RentalHandoff(rpc_url).deploy()


def _rented(world, **kw):
    r = world.new_renter("Alex", **kw)
    h = world.handoff(r)
    assert h["accepted"] and h["unlocked"], h
    return r, h


# ------------------------------------------------------------------ chain-free checks

def test_licence_claims_follow_the_scenario_schema_and_age_predicates():
    c = licence_claims("Doe", "Jane", "1990-06-15", ["A", "B"])
    assert c["age_over_18"] and c["age_over_21"] and c["age_over_25"]
    assert c["driving_privileges_B"]["vehicle_category_code"] == "B"
    young = licence_claims("Doe", "Kim", "2004-01-01", ["B"])
    assert young["age_over_18"] and not young["age_over_25"]
    with pytest.raises(ValueError):
        licence_claims("Doe", "Bad", "not-a-date", ["B"])


def test_selective_disclosure_sends_fewer_bytes_than_the_full_licence():
    d = disclosure_bytes(DMV(31337), 31337)
    assert d["claims_disclosed"] == len(REQUEST) < d["claims_in_licence"]
    assert d["di_sd"]["vp_requested_bytes"] < d["di_sd"]["vp_full_bytes"]
    assert d["sd_jwt"]["presentation_requested_bytes"] < d["sd_jwt"]["presentation_full_bytes"]
    # Stated leak of the DI-SD format: every claim NAME is visible in claimDigests; SD-JWT hides them.
    assert "document_number" in d["di_sd"]["claim_names_visible_to_car"]
    assert d["sd_jwt"]["claim_names_visible_to_car"] == sorted(REQUEST)


def test_refusal_latency_model_ignition_vs_periodic_checks():
    trips = [(0.0, 60.0), (600.0, 630.0)]
    assert refusal_latency(trips, 10.0, None) == 590.0          # next ignition
    assert refusal_latency(trips, 10.0, 15) == 5.0              # next check while driving
    assert refusal_latency(trips, 640.0, None) is None          # after the last ignition: never caught
    rows = {r["cadence"]: r for r in cadence_table(trials=300)}
    assert rows["ignition + every 5 min"]["driven_suspended_max_min"] <= 5.0
    assert rows["ignition only"]["driven_suspended_mean_min"] > rows["ignition + every 5 min"]["driven_suspended_mean_min"]


# ------------------------------------------------------------------ end to end

def test_happy_rental_toll_and_deposit_to_renter_without_damage(rpc_url):
    r = run_story(rpc_url, damage=False)
    assert r["handoff"]["accepted"] and r["handoff"]["unlocked"]
    assert r["handoff"]["disclosed"] == sorted(REQUEST)               # the car learns only these two
    assert r["toll"]["paid"] and r["toll"]["remaining_today"] == SPEND_CAP_PER_DAY - TOLL_FEE
    assert r["ignition"]["granted"] and r["lock"]
    assert r["approvals"] == [True, True] and r["release"] and r["deposit_to"] == "renter"


def test_damage_attested_releases_deposit_to_owner(rpc_url):
    r = run_story(rpc_url, damage=True)
    assert r["release"] and r["deposit_to"] == "owner"


def test_suspension_mid_rental_refused_at_next_ignition_and_key_revoked(rpc_url):
    r = run_suspension(rpc_url)
    assert r["first_ignition"]["granted"]
    assert r["second_ignition"]["granted"] is False and r["second_ignition"]["reason"] == "suspended"
    assert r["second_ignition"]["mobi_event"].startswith("0x")
    assert r["drive_after_revoke"]["ok"] is False and "unknown session key" in r["drive_after_revoke"]["reason"]


def test_suspension_lifecycle_event_is_on_chain(world):
    r, _ = _rented(world)
    world.dmv.suspend(r.licence_vc)
    out = world.ignition(r)
    ev = world.mobi.get_event(world.car.address, bytes.fromhex(out["mobi_event"][2:]))
    assert ev["issuer"] == world.car.address
    assert world.account.functions.sessionPolicy(r.session_key.address).call()[3] == 0  # validUntil cleared


# ------------------------------------------------------------------ negative paths (presentation)

def test_under_25_licence_is_refused(world):
    r = world.new_renter("Kim", birth_date="2004-01-01")
    h = world.handoff(r)
    assert h["accepted"] is False and h["reason"] == "under_25"
    assert world.account.functions.sessionPolicy(r.session_key.address).call()[3] == 0


def test_wrong_category_licence_is_refused(world):
    r = world.new_renter("Moto", categories=("A",))
    h = world.handoff(r, disclose=("age_over_25",))   # the wallet holds no category B to disclose
    assert h["accepted"] is False and h["reason"] == "category_B_not_disclosed"


def test_suspended_licence_is_refused_at_unlock(world):
    r = world.new_renter("Sus")
    world.dmv.suspend(r.licence_vc)
    h = world.handoff(r)
    assert h["accepted"] is False and h["reason"] == "suspended"
    world.dmv.unsuspend(r.licence_vc)                  # suspension is reversible
    assert world.handoff(r)["accepted"]


def test_session_key_proof_of_possession_must_match(world):
    r = world.new_renter("Pop")
    vp, ch, _ = present(r, world.car_verifier)
    msg = encode_defunct(world.car_verifier.pop_message(ch, world.car_verifier.domain))
    forged = Account.create().sign_message(msg).signature
    pol = world.car_verifier.check_presentation(vp, ch, r.session_key.address, forged)
    assert pol.ok is False and pol.reason == "session_key_pop_invalid"


# ------------------------------------------------------------------ negative paths (session key)

def test_session_key_used_after_return_time_is_expired(world):
    r, _ = _rented(world)
    world.advance(world.return_time - world.now() + 1)
    out = world.session_op(r, world.control.address, world.car_call("unlock"))
    assert out.ok is False and "session key expired" in out.reason


def test_session_key_spend_over_daily_cap_is_rejected(world):
    r, _ = _rented(world)
    left = DAY - world.now() % DAY
    if left < 600:                                     # keep both ops on one UTC day
        world.advance(left + 1)
    ok = world.session_op(r, world.stable.address, _enc(world.stable, "approve", [world.corridor.address, 15 * CUSD]))
    assert ok.ok
    over = world.session_op(r, world.stable.address, _enc(world.stable, "approve", [world.corridor.address, 6 * CUSD]))
    assert over.ok is False and "daily cap exceeded" in over.reason
    toll = world.pay_toll(r, fee=6 * CUSD)
    assert toll["paid"] is False and "daily cap exceeded" in toll["reason"]


def test_session_key_calling_a_non_allowed_target_is_rejected(world):
    r, _ = _rented(world)
    out = world.session_op(r, world.paymaster.address, b"")
    assert out.ok is False and "target not allowed" in out.reason
    out = world.session_op(r, world.corridor.address,
                           _enc(world.corridor, "withdraw", [world.car.address, 1, r.account.address]))
    assert out.ok is False and "selector not allowed" in out.reason


# ------------------------------------------------------------------ negative paths (escrow)

def _returned(world, damage):
    r, _ = _rented(world)
    ev, rh = world.return_inspection(r, damage)
    return r, ev, rh


def test_escrow_release_with_only_one_signature_is_refused(world):
    r, ev, rh = _returned(world, damage=False)
    assert world.approve(r.account, ev, False, rh).ok
    out = world.release(r.account, ev, False, rh)
    assert out.ok is False and "need 2 of 3" in out.reason
    assert world.balance(world.escrow.address) == DEPOSIT


def test_escrow_double_release_is_refused(world):
    r, ev, rh = _returned(world, damage=False)
    assert world.approve(r.account, ev, False, rh).ok and world.approve(world.insurer, ev, False, rh).ok
    assert world.release(world.bundler, ev, False, rh).ok
    again = world.release(world.bundler, ev, False, rh)
    assert again.ok is False and "already released" in again.reason
    dup = world.approve(world.fleet, ev, False, rh)
    assert dup.ok is False and "already released" in dup.reason


def test_renter_cannot_release_to_self_after_damage_attested(world):
    r, ev, rh = _returned(world, damage=True)
    for party in (r.account, world.insurer):           # even with a colluding insurer
        out = world.approve(party, ev, False, rh)
        assert out.ok is False and "decision does not match inspection" in out.reason
    out = world.release(r.account, ev, False, rh)
    assert out.ok is False and "need 2 of 3" in out.reason
    assert world.balance(world.escrow.address) == DEPOSIT


def test_escrow_needs_renter_coattestation_and_a_party(world):
    r, _ = _rented(world)
    ev, rh = world.return_inspection(r, damage=False, coattest_renter=False)
    out = world.approve(world.fleet, ev, False, rh)
    assert out.ok is False and "inspection not co-attested" in out.reason
    out = world.approve(world.inspector, ev, False, rh)
    assert out.ok is False and "not a party" in out.reason
