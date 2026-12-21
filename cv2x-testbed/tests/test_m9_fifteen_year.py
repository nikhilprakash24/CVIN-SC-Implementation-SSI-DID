"""
Moonshot M9 (WP 6.3): fifteen-year identity, crypto-agility of a vehicle DID.

What still verifies, and what breaks, when a verifier deprecates secp256k1 at cut-over T
and trusts only the post-rotation DID state (an ML-DSA-44 key pinned before T), with and
without the two mitigations: (a) a PQ-signed history snapshot, (b) anchored-before-T.
Every expectation is derived from the items' own properties (kind, anchor time,
genuineness), never from a hardcoded list of outcomes.
"""

import json
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from fifteen_year_identity import (BINDING_ATTR, PQ_ATTR, POLICIES, DeprecationPolicy,  # noqa: E402
                                   FifteenYearIdentity, PQKey, binding_message, canonicalize, h,
                                   pq_verify, table)

T = 1_000_000


# ------------------------------------------------------------------ chain-free policy checks

def test_policy_boundary_is_strict_at_T():
    snap = {"0xaa"}
    pol = DeprecationPolicy(cutover=T, now=T - 1)
    assert not pol.deprecated and pol.judge_ecdsa(True, "0xbb", None, set()).ok
    pol = DeprecationPolicy(cutover=T, now=T)
    assert pol.deprecated and not pol.judge_ecdsa(True, "0xbb", T - 1, set()).ok
    pol_b = DeprecationPolicy(cutover=T, now=T, mitigations={"b"})
    assert pol_b.judge_ecdsa(True, "0xbb", T - 1, set()).ok
    assert not pol_b.judge_ecdsa(True, "0xbb", T, set()).ok          # anchored AT T is too late
    assert not pol_b.judge_ecdsa(True, "0xbb", None, set()).ok
    pol_a = DeprecationPolicy(cutover=T, now=T, mitigations={"a"})
    assert pol_a.judge_ecdsa(True, "0xaa", None, snap).ok
    assert not pol_a.judge_ecdsa(True, "0xbb", T - 1, snap).ok       # (a) alone ignores anchors


def test_policy_never_rescues_a_bad_signature():
    for m in ({"a"}, {"b"}, {"a", "b"}):
        pol = DeprecationPolicy(cutover=T, now=T + 1, mitigations=m)
        assert not pol.judge_ecdsa(False, "0xaa", 1, {"0xaa"}).ok
    assert not DeprecationPolicy(T, 0, enforce=False).judge_ecdsa(False, "0xaa", 1, set()).ok


def test_mldsa_signature_is_bound_to_key_and_message():
    k, other = PQKey(), PQKey()
    sig = k.sign(b"m")
    assert pq_verify(k.pk, b"m", sig)
    assert not pq_verify(other.pk, b"m", sig)
    assert not pq_verify(k.pk, b"m2", sig)
    assert not pq_verify(k.pk, b"m", sig[:-1] + bytes([sig[-1] ^ 1]))
    assert (len(k.pk), len(sig)) == (1312, 2420)                     # FIPS 204 ML-DSA-44 sizes


# ------------------------------------------------------------------ the fifteen-year life on chain

@pytest.fixture(scope="module")
def world(rpc_url):
    w = FifteenYearIdentity(rpc_url).deploy().live().rotate()
    w.items_before = {it.name: it for it in w.collect()}
    w.tab_before = table(w)
    w.honest_post_t_transfer()
    w.attack()
    w.items_final = {it.name: it for it in w.collect()}
    w.tab_final = table(w)
    return w


def _ecdsa(items, genuine=True):
    return {n for n, it in items.items() if it.kind == "ecdsa" and it.genuine == genuine}


def test_history_shape(world):
    w = world
    assert [r["authority"] for r in w.ownership()][:3] == ["WA DMV", "BC ICBC", "KEY_ROTATION"]
    assert w.ownership()[2]["from"] == w.o3.address and w.ownership()[2]["to"] == w.o3n.address
    kinds = {it.kind for it in w.items_before.values()}
    assert kinds == {"ecdsa", "hash", "pq"}
    assert all(it.crypto_ok for it in w.items_final.values())       # every signature is mathematically valid


def test_before_cutover_everything_genuine_verifies(world):
    for row, verdicts in world.tab_before.items():
        assert verdicts["legacy"].ok, row


def test_no_mitigation_every_secp256k1_item_breaks_hash_and_pq_survive(world):
    w = world
    broken = {r for r, v in w.tab_before.items() if not v["post_T"].ok}
    expected = _ecdsa(w.items_before) | {"did.controller (who can change the DID after T)"}
    assert broken == expected
    survivors = {n for n, it in w.items_before.items() if it.kind in ("hash", "pq")}
    assert survivors and all(w.tab_before[n]["post_T"].ok for n in survivors)


def test_mitigation_a_snapshot_restores_every_genuine_pre_T_item(world):
    w = world
    snap_names = {n for n, _ in w.snapshot_vc["credentialSubject"]["items"]}
    assert snap_names == _ecdsa(w.items_before)
    for n in _ecdsa(w.items_before):
        assert w.tab_before[n]["post_T_a"].ok, n


def test_mitigation_b_restores_exactly_the_items_anchored_before_T(world):
    w = world
    for n in _ecdsa(w.items_before):
        it = w.items_before[n]
        anchored = it.anchor_ts is not None and it.anchor_ts < w.cutover
        assert w.tab_before[n]["post_T_b"].ok == anchored, n
    unanchored = {n for n in _ecdsa(w.items_before) if w.items_before[n].anchor_ts is None}
    assert unanchored == {"offchain_registration_vc.proof (EIP-191, never anchored)"}
    assert all(w.tab_before[n]["post_T_ab"].ok for n in unanchored)  # (a) covers what (b) cannot


def test_controller_semantics_break_under_every_mitigation(world):
    row = world.tab_final["did.controller (who can change the DID after T)"]
    assert row["legacy"].ok
    assert not any(row[p].ok for p in POLICIES if p != "legacy")


def test_post_T_forgeries_are_accepted_by_chain_and_legacy_but_refused_by_policy(world):
    w = world
    forged = _ecdsa(w.items_final, genuine=False)
    assert forged == {"forged_service_vc.proof (EIP-191 VC)", "ownership[4] ATTACKER"}
    assert w.attacks["forged_event_accepted_by_chain"] and w.attacks["attacker_owner_on_chain"]
    for n in forged:
        assert w.items_final[n].anchor_ts >= w.cutover
        assert w.tab_final[n]["legacy"].ok, n                        # the threat: today's verifier accepts
        assert not any(w.tab_final[n][p].ok for p in POLICIES if p != "legacy"), n


def test_genuine_history_still_verifies_after_the_attack(world):
    w = world
    for n in _ecdsa(w.items_before):
        assert w.tab_final[n]["post_T_ab"].ok == w.tab_before[n]["post_T_ab"].ok, n


def test_pq_cosigned_post_T_transfer_accepted_and_wrong_key_refused(world):
    w = world
    idx = next(i for i, r in enumerate(w.ownership()) if "PQ co-signed" in r["authority"])
    pol = w.policy("post_T")
    assert w.pq_transfer_auth_ok(idx, w.pinned_pq_key(pol))
    assert not w.pq_transfer_auth_ok(idx, PQKey().pk)
    assert not w.pq_transfer_auth_ok(idx, None)
    attacker_idx = next(i for i, r in enumerate(w.ownership()) if r["authority"] == "ATTACKER")
    assert not w.pq_transfer_auth_ok(attacker_idx, w.pinned_pq_key(pol))


def test_substitute_pq_key_published_after_T_is_not_trusted(world):
    w = world
    logs = w.attr_logs(PQ_ATTR)
    assert len(logs) == 2 and logs[0]["ts"] < w.cutover <= logs[1]["ts"]
    assert set(w.pq_keys_in_document()) == {r["value"] for r in logs}  # the resolver shows both
    for p in POLICIES[1:]:
        assert w.pinned_pq_key(w.policy(p)) == w.pq.pk


def test_forged_snapshot_under_substitute_key_is_rejected(world):
    w = world
    pol = w.policy("post_T_a")
    pinned = w.pinned_pq_key(pol)
    assert w.snapshot_digests(pol, pinned, [w.forged_snapshot]) == set()
    evil = w.attr_logs(PQ_ATTR)[1]["value"]
    assert w.snapshot_digests(pol, evil, [w.forged_snapshot])        # it does verify under the attacker's key


def test_tampered_or_unanchored_snapshot_is_rejected(world):
    w = world
    pol = w.policy("post_T_a")
    pinned = w.pinned_pq_key(pol)
    good = w.snapshot_digests(pol, pinned, [w.snapshot_vc])
    assert good
    tampered = json.loads(json.dumps(w.snapshot_vc))
    tampered["credentialSubject"]["items"].append(["extra", "0x" + "11" * 32])
    assert w.snapshot_digests(pol, pinned, [tampered]) == set()
    assert h(canonicalize(tampered)) != h(canonicalize(w.snapshot_vc))


def test_rotation_binding_cross_signatures(world):
    w = world
    doc = w.resolve()["didDocument"]
    assert any(vm["type"] == "MLDSA44" for vm in doc["verificationMethod"])
    assert any(s["type"] == BINDING_ATTR.split("/")[-1] for s in doc.get("service", []))
    b = json.loads(w.attr_logs(BINDING_ATTR)[0]["value"])
    msg = binding_message(w.mobi.address, w.chain_id, w.vehicle.address, b["oldOwner"], b["newOwner"], w.pq.pk)
    assert pq_verify(w.pq.pk, msg, bytes.fromhex(b["sigPQ"][2:]))
    other = binding_message(w.mobi.address, w.chain_id, w.vehicle.address, b["oldOwner"], w.attacker.address,
                            w.pq.pk)
    assert not pq_verify(w.pq.pk, other, bytes.fromhex(b["sigPQ"][2:]))
    assert b["pqKeyHash"] == h(w.pq.pk)
