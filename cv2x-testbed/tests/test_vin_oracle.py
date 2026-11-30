"""
WP 1.3 (idea P9): quorum VIN oracle. Synthetic fixtures, the Python node simulator
(EIP-712 sign_typed_data), on-chain submission to CVINVINOracle on the Hardhat node,
and the salted vs unsalted VIN-hash brute-force cell (defect D64).

No network calls: nodes read cv2x-testbed/oracle/fixtures only.
"""

import os
import time

import pytest
from eth_account import Account
from eth_utils import keccak

from oracle import vin as V
from oracle.network import (OracleNetwork, OracleNode, VINOracleClient, TITLE_BRAND, build_report,
                            decoded_hash, fixture_ids, fixture_vin, load_fixtures)

GOVERNOR_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat account #0
NODE_KEYS = ["0x" + keccak(f"vin-oracle-node-{i}".encode()).hex() for i in range(5)]
SALT = keccak(b"pytest P1.3 salt")


def test_fixtures_are_labelled_synthetic_and_shaped_like_vpic():
    vpic, nm = load_fixtures()
    assert "SYNTHETIC" in vpic["_synthetic"] and "SYNTHETIC" in nm["_synthetic"]
    assert fixture_ids() == ["clean", "cloned", "rollback", "washed"]
    for fid in fixture_ids():
        resp = vpic["responses"][fid]
        assert set(resp) == {"Count", "Message", "SearchCriteria", "Results"}
        res = resp["Results"][0]
        assert {"Make", "Model", "ModelYear", "ErrorCode", "VIN"} <= set(res)
        assert V.is_valid(res["VIN"]) and nm["records"][fid]["vin"] == res["VIN"]


def test_honest_reports_encode_each_fraud_pattern():
    r = {fid: build_report(fixture_vin(fid), SALT, fid, observed_at=1) for fid in fixture_ids()}
    assert r["clean"]["titleBrand"] == TITLE_BRAND["CLEAN"]
    # rolled-back odometer: the oracle reports the highest reading ever recorded (88,300),
    # above the latest (52,010); WP 1.4 compares it with the odometer the seller claims
    assert r["rollback"]["lastOdometer"] == 88300
    # washed title: the WA title is clean, but a TX salvage brand is in the history
    assert r["washed"]["titleBrand"] == TITLE_BRAND["SALVAGE"]
    # cloned VIN: two concurrently active titles and an active theft record
    assert r["cloned"]["titleBrand"] == TITLE_BRAND["THEFT"]
    assert r["clean"]["decodedHash"] == decoded_hash("Honda", "accord", "2023")
    assert all(x["vinCommitment"] != V.unsalted_vin_hash(fixture_vin(f)) for f, x in r.items())


def test_node_refuses_a_vin_the_fixture_does_not_describe():
    with pytest.raises(ValueError):
        build_report(fixture_vin("clean"), SALT, "washed", observed_at=1)


def test_python_signatures_recover_to_the_node_addresses():
    from eth_account.messages import encode_typed_data
    from oracle.network import REPORT_TYPES, REPORT_FIELDS
    net = OracleNetwork(NODE_KEYS, 3)
    rep, sigs = net.report_for(fixture_vin("clean"), SALT, "clean", observed_at=1000)
    assert len(sigs) == 5
    msg = encode_typed_data(net.domain, REPORT_TYPES, {k: rep[k] for k in REPORT_FIELDS})
    assert [Account.recover_message(msg, signature=s) for s in sigs] == net.addresses


def test_minority_liars_cannot_steer_the_offchain_report():
    net = OracleNetwork(NODE_KEYS, 3)
    for i in (0, 1):
        net.nodes[i].lie = lambda r: dict(r, titleBrand=TITLE_BRAND["CLEAN"])
    rep, sigs = net.report_for(fixture_vin("washed"), SALT, "washed", observed_at=1000)
    assert rep["titleBrand"] == TITLE_BRAND["SALVAGE"] and len(sigs) == 3


def test_attack_unsalted_vin_hash_is_brute_forced_salted_commitment_is_not():
    """D64 cell, bounded to 10^5 serials: the attacker knows positions 1-11 (WMI, model, year,
    plant), as a listing photo or a decoded make/model/year gives away."""
    vin = fixture_vin("washed")  # serial 077777
    prefix = vin[:11]
    t0 = time.perf_counter()
    found = V.brute_force_serial(V.unsalted_vin_hash(vin), prefix, range(10**5))
    unsalted_s = time.perf_counter() - t0
    assert found == vin
    # Same search against the salted commitment; the attacker does not hold the salt.
    assert V.brute_force_serial(V.vin_commitment(vin, SALT), prefix, range(10**5)) is None
    # A wrong salt guess does not help either.
    assert V.brute_force_serial(V.vin_commitment(vin, SALT), prefix, range(10**5), salt=os.urandom(32)) is None
    # With the salt, the owner can still open the commitment (binding).
    assert V.brute_force_serial(V.vin_commitment(vin, SALT), prefix, [77777], salt=SALT) == vin
    assert unsalted_s < 60  # the full 10^6 serial space is ~10x this on the same host


# ------------------------------------------------------------------ on-chain

@pytest.fixture()
def chain(rpc_url):
    from web3 import Web3
    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
    gov = Account.from_key(GOVERNOR_KEY)
    net = OracleNetwork(NODE_KEYS, 3)
    client = VINOracleClient.deploy(w3, gov, net.addresses, 3, 3600)
    net.bind(client.chain_id, client.address)
    return w3, gov, net, client


def test_onchain_quorum_report_is_stored(chain):
    _, gov, net, client = chain
    vin = fixture_vin("rollback")
    rep, sigs = net.report_for(vin, SALT, "rollback", observed_at=client.chain_now())
    rc = client.submit(rep, sigs[:3], gov)
    assert rc.gasUsed > 0
    got = client.get_report(V.vin_commitment(vin, SALT))
    assert got == rep


def test_onchain_quorum_minus_one_duplicate_and_outsider_rejected(chain):
    _, gov, net, client = chain
    rep, sigs = net.report_for(fixture_vin("clean"), SALT, "clean", observed_at=client.chain_now())
    outsider = OracleNode("0x" + keccak(b"not-an-oracle").hex()).sign(rep, net.domain)
    assert client.count_valid(rep, sigs[:2]) == 2
    assert client.count_valid(rep, [sigs[0], sigs[0], sigs[1], outsider]) == 2
    assert not client.would_accept(rep, sigs[:2], gov.address)
    assert not client.would_accept(rep, [sigs[0], sigs[0], sigs[1], outsider], gov.address)
    assert client.would_accept(rep, sigs[:3], gov.address)


def test_onchain_stale_and_replayed_reports_rejected(chain):
    _, gov, net, client = chain
    vin = fixture_vin("clean")
    stale, ssigs = net.report_for(vin, SALT, "clean", observed_at=client.chain_now() - 7200)
    assert not client.would_accept(stale, ssigs, gov.address)
    rep, sigs = net.report_for(vin, SALT, "clean", observed_at=client.chain_now())
    client.submit(rep, sigs, gov)
    assert not client.would_accept(rep, sigs, gov.address)


def test_onchain_collusion_k_minus_one_fails_k_passes(chain):
    _, gov, net, client = chain
    lie = dict(build_report(fixture_vin("washed"), SALT, "washed", client.chain_now()), titleBrand=TITLE_BRAND["CLEAN"])
    accepted = {k: client.would_accept(lie, net.sign(lie, range(k)), gov.address) for k in range(6)}
    assert accepted == {0: False, 1: False, 2: False, 3: True, 4: True, 5: True}
