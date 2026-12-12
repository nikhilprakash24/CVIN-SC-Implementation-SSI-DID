"""
Scenario X11 (parking-enforcement inversion), off-chain. Asserts outcomes, not latency.
"""

import copy
import os
import sys
import time

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from parking_inversion import (  # noqa: E402
    City, ZONE, DAY_S, PLATE_LANE_IDS, make_receipt, officer_check, demo_cars,
    retention_model, bundle_bytes,
)


@pytest.fixture
def env():
    city = City()
    cars = {c.name: c for c in demo_cars()}
    for c in cars.values():
        city.register(c)
    return city, city.issue_policy(), cars, city.verifier(), int(time.time())


def _check(city, ver, bundle, ch, now):
    return officer_check(bundle, ver, city.city.issuer_did, city.dmv.issuer_did, ch, now)


def _run(env, car, arrive_ago=1800, policy=None, now_shift=0, **kw):
    city, pol, cars, ver, now = env
    ch = city.nonces.issue()
    b = make_receipt(cars[car], policy or pol, now - arrive_ago, now, ch, **kw)
    return b, ch, now + now_shift


def test_compliant_ev_and_resident_exemption(env):
    city, _, _, ver, _ = env
    b, ch, now = _run(env, "ev-visitor", 1800)
    assert _check(city, ver, b, ch, now)[:2] == (True, "within_limit")
    b, ch, now = _run(env, "ev-resident", 5 * 3600)
    assert _check(city, ver, b, ch, now)[:2] == (True, "resident")


def test_exposure_never_plate_address_vin(env):
    city, _, _, ver, _ = env
    for name, zone_shown in (("ev-visitor", False), ("ev-resident", True)):
        b, ch, now = _run(env, name)
        ok, _, ids = _check(city, ver, b, ch, now)
        assert ok
        for hidden in ("plate", "plateNumber", "vin", "residentialAddress", "image"):
            assert hidden not in ids
        assert ("zone" in ids) is zone_shown
        disclosed = b["vp"]["verifiableCredential"][0]["disclosedClaims"]
        assert "residentialAddress" not in disclosed and "plateNumber" not in disclosed
    assert "plate" in PLATE_LANE_IDS


def test_non_ev_rejected(env):
    city, _, _, ver, _ = env
    b, ch, now = _run(env, "gas-car")
    assert _check(city, ver, b, ch, now)[1] == "not_ev"


def test_overstayed_window(env):
    city, _, _, ver, _ = env
    b, ch, now = _run(env, "ev-visitor", 3 * 3600)
    assert _check(city, ver, b, ch, now)[:2] == (False, "overstay")


def test_expired_policy(env):
    city = env[0]
    b, ch, now = _run(env, "ev-visitor", policy=city.issue_policy(validity_days=-1))
    assert _check(city, env[3], b, ch, now)[:2] == (False, "policy_invalid")


def test_policy_from_non_city_issuer(env):
    city = env[0]
    b, ch, now = _run(env, "ev-visitor", policy=city.issue_policy(issuer=city.other))
    assert _check(city, env[3], b, ch, now)[:2] == (False, "policy_not_city")


def test_receipt_for_another_car(env):
    city, _, cars, ver, _ = env
    b, ch, now = _run(env, "ev-visitor")
    b2, ch2, _ = _run(env, "ev-resident")
    swapped = dict(b2, receipt=b["receipt"], signature=b["signature"])
    assert _check(city, ver, swapped, ch2, now)[:2] == (False, "resident_proof_mismatch")
    # Re-pointed residentProof but still signed by the other car's key.
    b3, ch3, _ = _run(env, "ev-resident", signer_key=cars["ev-visitor"].account.key)
    assert _check(city, ver, b3, ch3, now)[:2] == (False, "receipt_signer_mismatch")


def test_forged_zone(env):
    city, _, _, ver, _ = env
    # A non-resident tries to claim the resident zone in its disclosure.
    _, pol, cars, _, now = env
    car = cars["ev-visitor"]
    ch = city.nonces.issue()
    b = make_receipt(car, pol, now - 5 * 3600, now, ch)
    vp = copy.deepcopy(b["vp"])
    disc = vp["verifiableCredential"][0]["disclosedClaims"]
    disc["zone"] = {"value": ZONE, "salt": "00" * 16}
    assert _check(city, ver, dict(b, vp=vp), ch, now)[:2] == (False, "vp_invalid")


def test_replayed_receipt_next_day(env):
    city, _, _, ver, _ = env
    b, ch, now = _run(env, "ev-visitor")
    assert _check(city, ver, b, ch, now)[0]
    # Same bundle shown the next day: nonce consumed and receipt stale.
    assert _check(city, ver, b, ch, now + DAY_S)[:2] == (False, "vp_invalid")
    ch2 = city.nonces.issue()
    assert _check(city, ver, b, ch2, now + DAY_S)[:2] == (False, "vp_invalid")


def test_overnight_stay_across_utc_midnight(env):
    """Regression (PR #30 CI, 2026-12-06 03:52 UTC): a stay that began before UTC midnight is judged by
    the policy, not rejected as stale. The officer's clock is fixed 30 min after a UTC midnight."""
    city, pol, cars, ver, _ = env
    now = (int(time.time()) // DAY_S) * DAY_S + 1800
    ch = city.nonces.issue()
    b = make_receipt(cars["ev-resident"], pol, now - 5 * 3600, now, ch)
    assert _check(city, ver, b, ch, now)[:2] == (True, "resident")
    ch = city.nonces.issue()
    b = make_receipt(cars["ev-visitor"], pol, now - 3600, now, ch)
    assert _check(city, ver, b, ch, now)[:2] == (True, "within_limit")
    ch = city.nonces.issue()
    b = make_receipt(cars["ev-visitor"], pol, now - 3 * 3600, now, ch)
    assert _check(city, ver, b, ch, now)[:2] == (False, "overstay")


def test_stale_receipt_with_fresh_vp(env):
    """A yesterday receipt re-signed with a fresh VP still fails on time."""
    city, pol, cars, ver, now = env
    ch = city.nonces.issue()
    b = make_receipt(cars["ev-visitor"], pol, now - DAY_S - 600, now - DAY_S, ch)
    assert _check(city, ver, b, ch, now)[:2] == (False, "stale_receipt")


def test_tampered_arrive_time(env):
    city, _, _, ver, _ = env
    b, ch, now = _run(env, "ev-visitor", 3 * 3600)
    t = dict(b, receipt=dict(b["receipt"], arrive=b["receipt"]["arrive"] + 2 * 3600))
    assert _check(city, ver, t, ch, now)[:2] == (False, "receipt_signer_mismatch")


def test_bytes_and_retention(env):
    b, _, _ = _run(env, "ev-visitor")
    by = bundle_bytes(b)
    assert by["signature"] == 65 and by["receipt_plus_vp"] > by["vp_canonical"]
    m = retention_model(1000, 2, 0.05, by["receipt_plus_vp"])
    assert m["plate_lane"]["records_per_day"] == 2000 and m["plate_lane"]["distinct_plates"] == 1000
    assert m["receipt_lane"]["records_per_day"] == 50 and m["receipt_lane"]["images"] == 0


def test_policy_schema_rejects_bad_claims():
    """Regression: the schema was built with misplaced positional arguments and validated nothing."""
    from parking_inversion import POLICY_SCHEMA, POLICY_TYPE
    assert POLICY_SCHEMA.credential_type == POLICY_TYPE
    assert len(POLICY_SCHEMA.properties) > 0
    assert not POLICY_SCHEMA.validate({})[0]
