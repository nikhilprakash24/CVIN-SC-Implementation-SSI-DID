"""
Scenario X5 (WP 5.2): ambulance green wave with accountable anonymity.

Delegation chain (health authority -> legacy CAD dispatch -> ambulance pseudonym),
20-minute route-scoped PreemptionGrant, RSU nullifier H(incident, intersection), and the
ambulance identifier escrowed 2-of-3 (Shamir) to a committee. Every outcome is computed
by the RSU or the committee and asserted here. Injected clock; synthetic identities.
Only test_trust_registry_delisting_refuses needs the local Hardhat node.
"""

import os
import sys

import pytest
from cryptography.exceptions import InvalidTag

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from ambulance_green_wave import (COMMITTEE, GRANT_TTL_S, IDENTITY_BUDGET_MS, CadAdapter,  # noqa: E402
                                  GreenWave, chain_trust_factory, measure)
import shamir  # noqa: E402


@pytest.fixture
def world():
    w = GreenWave()
    w.add_ambulance("M-17")
    w.dispatch_incident("INC-00042", "M-17")
    return w


def test_happy_path_green_wave_along_route(world):
    amb = world.fleet["M-17"]
    for j in world.route:
        d = world.pass_intersection(amb, j)
        assert d.ok and d.reason == "granted", d
        world.clock.advance(45)
    # the RSUs saw a pseudonym and a grant id, never the unit or fleet DID
    for j in world.route:
        d = world.rsus[j].log[-1]
        assert d.pseudonym == amb.wallet.holder_did != amb.fleet_did
        assert "M-17" not in repr(amb.grant) and amb.fleet_did not in repr(amb.grant)
    # a new incident gives a new pseudonym and fresh nullifiers
    first = amb.wallet.holder_did
    world.dispatch_incident("INC-00043", "M-17")
    assert amb.wallet.holder_did != first
    assert world.pass_intersection(amb, world.route[0]).ok


def test_expired_grant_is_refused(world):
    amb = world.fleet["M-17"]
    assert world.pass_intersection(amb, "J1").ok
    world.clock.advance(GRANT_TTL_S + 1)
    d = world.pass_intersection(amb, "J2")
    assert not d.ok and d.reason == "grant_expired"


def test_overlong_grant_window_is_refused(world):
    world.dispatch_incident("INC-00044", "M-17", ttl_s=GRANT_TTL_S * 6)
    d = world.pass_intersection(world.fleet["M-17"], "J1")
    assert not d.ok and d.reason == "grant_window"


def test_off_route_intersection_is_refused(world):
    d = world.pass_intersection(world.fleet["M-17"], "K9")
    assert not d.ok and d.reason == "off_route"


def test_nullifier_reuse_at_same_intersection_is_refused(world):
    amb = world.fleet["M-17"]
    first = world.pass_intersection(amb, "J3")
    again = world.pass_intersection(amb, "J3")      # fresh challenge, valid VP: only the nullifier stops it
    assert first.ok and not again.ok and again.reason == "nullifier_reused"
    assert again.nullifier == first.nullifier
    assert world.pass_intersection(amb, "J4").ok    # other intersections unaffected
    assert len(world.rsus["J3"].nullifier_digest()) == 64


def test_dispatch_without_authority_is_refused(world):
    rogue = CadAdapter(world.clock, world.committee, name="Rogue CAD")
    rogue.authority_vc = world.dispatch.authority_vc   # copies the real dispatch's authority VC
    world.dispatch_incident("INC-00045", "M-17", adapter=rogue)
    d = world.pass_intersection(world.fleet["M-17"], "J1")
    assert not d.ok and d.reason == "authority_not_issuer"


def test_authority_from_untrusted_issuer_is_refused(world):
    from ambulance_green_wave import HealthAuthority
    fake_ha = HealthAuthority(world.clock)
    rogue = CadAdapter(world.clock, world.committee, name="Self-made CAD")
    fake_ha.authorize(rogue)
    world.dispatch_incident("INC-00046", "M-17", adapter=rogue)
    d = world.pass_intersection(world.fleet["M-17"], "J1")
    assert not d.ok and d.reason == "authority_untrusted"


def test_revoked_dispatch_authority_is_refused(world):
    amb = world.fleet["M-17"]
    assert world.pass_intersection(amb, "J1").ok
    world.ha.revoke(world.dispatch.did)
    world.refresh_all()                             # RSUs pick up the republished status list
    d = world.pass_intersection(amb, "J2")
    assert not d.ok and d.reason == "authority_revoked"


def test_stolen_grant_replayed_by_another_vehicle_is_refused(world):
    from eth_account import Account
    from vc_holder import HolderWallet
    amb = world.fleet["M-17"]
    thief_acct = Account.create()
    thief = HolderWallet(f"did:ethr:0x7a69:{thief_acct.address}", thief_acct.key.hex())
    cid = thief.store_credential({"verifiableCredential": amb.grant, "disclosures": None})
    rsu = world.rsus["J1"]
    ch = rsu.challenge()
    d = rsu.decide(thief.create_presentation([cid], ch, rsu.did), ch)
    assert not d.ok and d.reason == "holder_binding"
    assert world.pass_intersection(amb, "J1").ok    # nullifier not burned by the thief


def test_replayed_presentation_is_refused(world):
    amb = world.fleet["M-17"]
    rsu = world.rsus["J1"]
    ch = rsu.challenge()
    vp = amb.present(ch, rsu.did)
    assert rsu.decide(vp, ch).ok
    d = world.rsus["J2"].decide(vp, ch)             # wrong domain and unknown challenge
    assert not d.ok and d.reason == "vp_invalid"


def test_single_committee_member_cannot_open(world):
    grant = world.fleet["M-17"].grant
    for m in COMMITTEE:
        with pytest.raises(ValueError):
            world.committee.open(grant, [m])
        # interpolating one share as if it were enough gives a wrong key: GCM rejects it
        with pytest.raises(InvalidTag):
            _open_with_k1(world, grant, m)
    assert world.committee.log == []


def _open_with_k1(world, grant, member):
    import json
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from ambulance_green_wave import _key_from
    esc, gid = grant["credentialSubject"]["escrow"], grant["credentialSubject"]["grantId"]
    s = shamir.combine([world.committee.store[member][gid]], 1)
    return json.loads(AESGCM(_key_from(s)).decrypt(bytes.fromhex(esc["nonce"]),
                                                   bytes.fromhex(esc["ciphertext"]), gid.encode()))


@pytest.mark.parametrize("pair", [(0, 1), (0, 2), (1, 2)])
def test_any_two_committee_members_open(world, pair):
    amb = world.fleet["M-17"]
    members = [COMMITTEE[i] for i in pair]
    ident = world.committee.open(amb.grant, members)
    assert ident == {"unit": "M-17", "fleetDid": amb.fleet_did, "incident": "INC-00042"}
    assert world.committee.log[-1]["members"] == members


def test_tampered_share_fails_on_gcm_tag(world):
    grant = world.fleet["M-17"].grant
    gid = grant["credentialSubject"]["grantId"]
    (x1, y1), good2 = world.committee.store["police"][gid], world.committee.store["ombudsperson"][gid]
    with pytest.raises(InvalidTag):
        world.committee.open(grant, ["police", "ombudsperson"], shares=[(x1, (y1 + 1) % shamir.PRIME), good2])


def test_escrow_is_bound_to_its_grant(world):
    amb = world.fleet["M-17"]
    g1 = amb.grant
    shares1 = [world.committee.store[m][g1["credentialSubject"]["grantId"]] for m in COMMITTEE[:2]]
    world.dispatch_incident("INC-00047", "M-17")
    g2 = dict(amb.grant)
    g2["credentialSubject"] = dict(g2["credentialSubject"], escrow=g1["credentialSubject"]["escrow"])
    with pytest.raises(InvalidTag):                  # AAD = grant id
        world.committee.open(g2, COMMITTEE[:2], shares=shares1)


def test_shamir_threshold_properties():
    secret = 0xC0FFEE
    shares = shamir.split(secret, 2, 3)
    assert all(shamir.combine([a, b], 2) == secret for a in shares for b in shares if a != b)
    with pytest.raises(ValueError):
        shamir.combine(shares[:1], 2)
    with pytest.raises(ValueError):
        shamir.combine([shares[0], shares[0]], 2)
    assert shamir.combine_bytes(shamir.split_bytes(b"\x01" * 32, 3, 5)[1:4], 3) == b"\x01" * 32


def test_decision_latency_within_budget():
    m = measure(n=30)
    assert m["decision_ms"]["n"] >= 30
    assert m["decision_ms"]["median"] < IDENTITY_BUDGET_MS
    assert m["audit_open_ms"]["n"] == 30


def test_trust_registry_delisting_refuses(rpc_url):
    w = GreenWave(trust_check_factory=chain_trust_factory(rpc_url))
    amb = w.add_ambulance("M-17")
    w.dispatch_incident("INC-00050", "M-17")
    assert w.pass_intersection(amb, "J1").ok
    assert w.trust_check.calls == 1
    w.trust_check.delist()
    d = w.pass_intersection(amb, "J2")
    assert not d.ok and d.reason == "registry_unlisted"
