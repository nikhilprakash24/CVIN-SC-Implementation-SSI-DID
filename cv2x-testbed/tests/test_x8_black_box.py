"""
Scenario X8 (WP 4.4): consent-scoped crash black box. Per-minute Merkle roots of 1 Hz
EDR telemetry on CVINAnchorLog; a consent VP to one insurer reveals t-30..t+5 with
inclusion proofs; the insurer checks proofs AND the block time of each root.

Staged-crash matrix: every case must be rejected with a computed reason.
Telemetry is SYNTHETIC; no network calls beyond the local Hardhat node.
"""

import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from black_box import (GRACE_S, POST_S, PRE_S, VIN_A, MerkleTree, Verdict, build,  # noqa: E402
                       cross_check, drive, record_of)
from anchoring.merkle import verify  # noqa: E402
from mobi_vid_registry import IssuerRole  # noqa: E402


@pytest.fixture(scope='module')
def world(rpc_url):
    return build(rpc_url)


def _check(w, name, insurer, vp, ch):
    return insurer.verify_claim(vp, ch, vehicle=w.vehicles[name], incident_t=w.crash_t)


def _honest(w, name, insurer, **kw):
    ch = insurer.challenge()
    return _check(w, name, insurer, w.consent_vp(w.vehicles[name], insurer, ch, **kw), ch)


# ------------------------------------------------------------------ honest path

def test_honest_claims_verify_and_timelines_agree(world):
    va, vb = _honest(world, "A", world.insA), _honest(world, "B", world.insB)
    assert va.ok and vb.ok, (va.reason, vb.reason)
    assert len(va.samples) == PRE_S + POST_S + 1
    assert [s["t"] for s in va.samples] == list(range(world.crash_t - PRE_S, world.crash_t + POST_S + 1))
    assert va.impact_t == vb.impact_t == world.crash_t
    assert cross_check(va, vb) == (True, "consistent")
    # the window spans two minutes; the earlier root predates the incident, none is late
    assert len(va.anchored) == 2
    first = min(va.anchored)
    assert va.anchored[first]["pre_incident"] and not any(d["late"] for d in va.anchored.values())


def test_every_minute_anchored_once_with_60_leaves(world):
    a = world.vehicles["A"]
    assert len(a.anchor_gas) == world.minutes == 10
    for m, tree in a.trees.items():
        assert len(tree) == 60
        assert world.log.root_of(a.edr.address, m) == tree.root
        assert world.log.verify_inclusion(a.edr.address, m, tree.records[17], tree.proof(17))
        assert len(tree.proof(0)) <= 6
    assert not world.log.would_anchor(a.edr.address, b"\x11" * 32, min(a.trees), 60)  # AlreadyAnchored


# ------------------------------------------------------------------ staged crash (a): post-hoc anchoring

def test_a_fabricated_telemetry_anchored_after_incident_is_rejected_on_block_time(world):
    w = world
    c = w.add_vehicle("C", "2T1BURHE0JC000809")
    # C's EDR anchored nothing during the drive; after the incident C fabricates a calm timeline
    c.samples = drive(4242, w.start, w.minutes, w.crash_t + 10_000, "struck")   # no impact inside the drive
    crash_m = w.crash_t // 60
    for m in (crash_m - 1, crash_m):
        c.trees[m] = MerkleTree([record_of(s) for s in c.samples if s["t"] // 60 == m])
        w.anchor_minute(c, m)                         # past minutes: the contract accepts them once
    assert w.now() > w.crash_t + GRACE_S
    v = _honest(w, "C", w.insA)
    assert not v.ok and v.reason == "anchored_late"
    # detection comes from block time alone: the proofs themselves are valid against the late roots
    s = c.samples[[x["t"] for x in c.samples].index(w.crash_t)]
    idx = [x["t"] for x in c.samples if x["t"] // 60 == crash_m].index(w.crash_t)
    assert verify(c.trees[crash_m].proof(idx), w.log.root_of(c.edr.address, crash_m), record_of(s))
    assert all(not d["pre_incident"] for d in v.anchored.values())


def test_a_unanchored_minute_is_rejected(world):
    w = world
    d = w.add_vehicle("D", "2T1BURHE0JC000810")
    d.samples = drive(77, w.start, w.minutes, w.crash_t, "struck")
    for m in range(w.start // 60, w.start // 60 + w.minutes):
        d.trees[m] = MerkleTree([record_of(s) for s in d.samples if s["t"] // 60 == m])
    v = _honest(w, "D", w.insA)
    assert not v.ok and v.reason == "unanchored"


# ------------------------------------------------------------------ (b) samples not in the anchored tree

def test_b_altered_sample_fails_proof(world):
    w, a = world, world.vehicles["A"]
    fake = [dict(s) for s in a.samples]
    for s in fake:                       # "I was not speeding and I braked earlier"
        if w.crash_t - 10 <= s["t"] < w.crash_t:
            s["speed_cms"], s["brake_pct"] = 900, 100
    ch = w.insA.challenge()
    v = _check(w, "A", w.insA, w.consent_vp(a, w.insA, ch, samples=fake), ch)
    assert not v.ok and v.reason == "proof_fail"


def test_b_proofs_from_a_rebuilt_tree_fail(world):
    w, a = world, world.vehicles["A"]
    fake = [dict(s) for s in a.samples]
    for s in fake:
        s["accel_mms2"] = 0 if s["t"] == w.crash_t else s["accel_mms2"]
    trees = {m: MerkleTree([record_of(s) for s in fake if s["t"] // 60 == m]) for m in a.trees}
    ch = w.insA.challenge()
    v = _check(w, "A", w.insA, w.consent_vp(a, w.insA, ch, samples=fake, trees=trees), ch)
    assert not v.ok and v.reason == "proof_fail"


# ------------------------------------------------------------------ (c) withheld / duplicated seconds

@pytest.mark.parametrize("drop", [[0], [PRE_S], [PRE_S + POST_S], list(range(PRE_S - 3, PRE_S + 1))])
def test_c_withheld_seconds_are_detected(world, drop):
    w = world
    window = list(range(w.crash_t - PRE_S, w.crash_t + POST_S + 1))
    reveal = [t for i, t in enumerate(window) if i not in drop]
    v = _honest(w, "A", w.insA, reveal=reveal)
    assert not v.ok and v.reason == "gap"


def test_c_duplicated_second_is_detected(world):
    w = world
    window = list(range(w.crash_t - PRE_S, w.crash_t + POST_S + 1))
    v = _honest(w, "A", w.insA, reveal=window + [w.crash_t])
    assert not v.ok and v.reason == "duplicate_second"


# ------------------------------------------------------------------ (d) replay to another insurer

def test_d_vp_for_insurer_a_replayed_to_insurer_b_is_rejected(world):
    w = world
    ch_b = w.insB.challenge()
    vp = w.consent_vp(w.vehicles["A"], w.insA, ch_b)          # domain = insurer A, B's challenge
    v = _check(w, "A", w.insB, vp, ch_b)
    assert not v.ok and v.reason == "vp_invalid"


def test_d_consent_naming_another_verifier_is_rejected(world):
    w = world
    ch = w.insB.challenge()
    vp = w.consent_vp(w.vehicles["A"], w.insB, ch, verifier_did=w.insA.did)   # domain B, scope names A
    v = _check(w, "A", w.insB, vp, ch)
    assert not v.ok and v.reason == "scope_verifier"


def test_d_same_vp_presented_twice_is_rejected(world):
    w = world
    ch = w.insA.challenge()
    vp = w.consent_vp(w.vehicles["A"], w.insA, ch)
    assert _check(w, "A", w.insA, vp, ch).ok
    v = _check(w, "A", w.insA, vp, ch)
    assert not v.ok and v.reason == "vp_invalid"


# ------------------------------------------------------------------ (e) outside the consented window

def test_e_sample_outside_window_is_rejected(world):
    w = world
    window = list(range(w.crash_t - PRE_S, w.crash_t + POST_S + 1))
    v = _honest(w, "A", w.insA, reveal=[w.crash_t - PRE_S - 1] + window)
    assert not v.ok and v.reason == "outside_window"


def test_e_consent_wider_than_requested_window_is_rejected(world):
    w = world
    v = _honest(w, "A", w.insA, window=(w.crash_t - 120, w.crash_t + POST_S))
    assert not v.ok and v.reason == "scope_window"


# ------------------------------------------------------------------ cross-check

def test_cross_check_flags_disagreeing_impact_and_unverified_timeline(world):
    va = _honest(world, "A", world.insA)
    assert va.ok
    shifted = Verdict(True, impact_t=va.impact_t + 2,
                      samples=[dict(s, t=s["t"] + 2) for s in va.samples])
    ok, why = cross_check(va, shifted)
    assert not ok and why.startswith("impact_mismatch")
    moved = Verdict(True, impact_t=va.impact_t, samples=[dict(s, lat_q=s["lat_q"] + 50) for s in va.samples])
    assert cross_check(va, moved) == (False, "location_mismatch")
    assert cross_check(va, Verdict(False, "proof_fail")) == (False, "unverified_timeline")


# ------------------------------------------------------------------ claim VC + MOBI attestation

def test_insurance_claim_vc_and_mobi_event_attested_by_both_insurers(world):
    w = world
    r = w.file_claim(w.vehicles["A"], w.insA, w.insB, VIN_A)
    vc = r["event"]["verifiableCredential"]
    assert "InsuranceClaim" in vc["type"] and vc["credentialSubject"]["claimType"] == "collision"
    att = r["on_chain"]
    assert {a["attester"] for a in att} == {w.insA.acct.address, w.insB.acct.address}
    assert all(a["role"] == IssuerRole.INSURANCE_COMPANY for a in att)
    with pytest.raises(Exception):     # an insurer attests once
        w.insB.recorder.attest_event(r["event"]["eventId"], w.vehicles["A"].identity.address)
