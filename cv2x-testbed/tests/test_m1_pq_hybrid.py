"""
M1 post-quantum hybrid BSMs (WP 6.1): ECDSA (EIP-191 secp256k1) + ML-DSA-44 over the same
payload, three receiver policies, negative tests, and the ML-DSA key published as an
ERC-1056 attribute and read back through the on-chain did:ethr resolver.

Real crypto, no live network: the on-chain test uses the local Hardhat node of
conftest.py ($CV2X_TEST_RPC_URL).
"""

import base64
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'sumo'))

import pytest  # noqa: E402
from dilithium_py.ml_dsa import ML_DSA_44 as RefMLDSA44  # noqa: E402
from eth_account import Account  # noqa: E402
from web3 import Web3  # noqa: E402

from conftest import DEPLOYER_KEY  # noqa: E402
from pq_hybrid import (  # noqa: E402
    MLDSA44_PK_BYTES, MLDSA44_SIG_BYTES, BUDGETS, HybridSSILayer, Policy,
    binary_estimates, budget_verdicts, deploy_registry, mldsa_keypair, mldsa_sign,
    mldsa_verify, publish_pq_key, resolve_pq_key,
)
from sumo_identity_integration import _ssi_payload_bytes  # noqa: E402


def _layer():
    layer = HybridSSILayer(clock=lambda: 0.0)
    layer.enroll("tx", "M1TX")
    layer.enroll("rx", "M1RX")
    return layer


def _msg(seq=1, speed=12.5):
    return {"msg_type": "BSM", "seq": seq, "sender": "tx", "timestamp": 0.0,
            "position": [10.0, 20.0], "speed": speed, "heading": 90.0, "emergency": False}


def test_sizes_match_fips204_table2_and_cross_implementation():
    pk, sk = mldsa_keypair()
    assert len(pk) == MLDSA44_PK_BYTES == 1312
    sig = mldsa_sign(sk, b"bsm")
    assert len(sig) == MLDSA44_SIG_BYTES == 2420
    # independent implementation (dilithium-py, pure Python FIPS 204) agrees both ways
    assert RefMLDSA44.verify(pk, b"bsm", sig)
    assert not RefMLDSA44.verify(pk, b"bsn", sig)
    rpk, rsk = RefMLDSA44.keygen()
    assert mldsa_verify(rpk, b"x", RefMLDSA44.sign(rsk, b"x"))
    assert not mldsa_verify(rpk, b"y", RefMLDSA44.sign(rsk, b"x"))


def test_hybrid_sign_verify_ok():
    layer = _layer()
    pkg, e_ms, q_ms = layer.sign("tx", _msg())
    assert len(base64.b64decode(pkg["pq_signature"])) == 2420
    assert e_ms > 0 and q_ms > 0
    ok, t = layer.verify("rx", pkg, Policy.HYBRID)
    assert ok and set(t) == {"mldsa", "ecdsa"}


def test_tampered_payload_fails_both_signatures_and_all_policies():
    for policy in Policy:
        layer = _layer()
        pkg, _, _ = layer.sign("tx", _msg())
        pkg["message"] = dict(pkg["message"], speed=99.0)
        assert layer._pq_ok(pkg) is False
        assert layer.ssi.verify("rx", pkg)[0] is False
        assert layer.verify("rx", pkg, policy)[0] is False, policy


def test_ecdsa_valid_but_mldsa_invalid_fails_hybrid():
    layer = _layer()
    pkg, _, _ = layer.sign("tx", _msg())
    other, _, _ = layer.sign("tx", _msg(seq=2))
    pkg["pq_signature"] = other["pq_signature"]   # valid ML-DSA sig, wrong payload
    assert layer.verify("rx", pkg, Policy.HYBRID)[0] is False
    assert layer.verify("rx", pkg, Policy.MLDSA_ONLY)[0] is False
    # the ECDSA half alone is still valid, so only the HYBRID requirement rejects it
    assert layer.verify("rx", pkg, Policy.ECDSA_ONLY)[0] is True


def test_stripped_pq_signature_fails_hybrid():
    layer = _layer()
    pkg, _, _ = layer.sign("tx", _msg())
    for k in ("pq_signature", "pq_alg"):
        pkg.pop(k)
    assert layer.verify("rx", pkg, Policy.HYBRID)[0] is False


def test_pq_signature_by_another_vehicle_key_fails():
    layer = _layer()
    pkg, _, _ = layer.sign("tx", _msg())
    forged, _, _ = layer.sign("rx", _msg())      # rx's ML-DSA key over tx's payload
    pkg["pq_signature"] = forged["pq_signature"]
    assert layer.verify("rx", pkg, Policy.HYBRID)[0] is False


def test_mldsa_only_verify_and_replay_rejected():
    layer = _layer()
    pkg, _, _ = layer.sign("tx", _msg())
    pkg["signature"] = "00" * 65                 # ECDSA gone ("deprecated")
    assert layer.verify("rx", pkg, Policy.MLDSA_ONLY)[0] is True
    assert layer.verify("rx", pkg, Policy.MLDSA_ONLY)[0] is False   # replay
    assert layer.verify("rx2", pkg, Policy.ECDSA_ONLY)[0] is False


def test_unknown_sender_pq_key_fails():
    layer = _layer()
    pkg, _, _ = layer.sign("tx", _msg())
    layer.pq_directory.clear()
    assert layer.verify("rx", pkg, Policy.MLDSA_ONLY)[0] is False


def test_budget_verdicts_computed_from_sizes():
    sizes = binary_estimates()
    assert sizes["ecdsa_digest"] == 139 and sizes["ecdsa_cert"] == 301   # S76 Tables 2-3
    assert sizes["mldsa_only_pqkey_by_reference"] == 2495                # S76 Table 3
    v = budget_verdicts(sizes)
    assert all(v["ecdsa_cert"].values())
    assert not any(v["hybrid_pqkey_by_reference"].values())
    assert sizes["hybrid_pqkey_by_reference"] > max(BUDGETS.values())


def test_pq_key_published_as_erc1056_attribute_and_resolved(rpc_url):
    w3 = Web3(Web3.HTTPProvider(rpc_url))
    deployer = Account.from_key(DEPLOYER_KEY)
    registry = deploy_registry(w3, deployer)
    layer = HybridSSILayer(clock=lambda: 0.0)
    wallet = layer.enroll("tx", "M1TX")
    owner = wallet["account"]
    tx = {"from": deployer.address, "to": owner.address, "value": 10 ** 17,
          "nonce": w3.eth.get_transaction_count(deployer.address), "gas": 21000,
          "gasPrice": w3.eth.gas_price, "chainId": w3.eth.chain_id}
    signed = deployer.sign_transaction(tx)
    raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
    w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(raw))

    did = f"did:ethr:{hex(w3.eth.chain_id)}:{owner.address}"
    assert resolve_pq_key(rpc_url, registry, did) is None     # not yet published
    info = publish_pq_key(w3, registry, owner, wallet["pq_pk"])
    assert info["gas_used"] > 21000
    got = resolve_pq_key(rpc_url, registry, did)
    assert got == wallet["pq_pk"]

    # a receiver whose key lookup is the resolver verifies the hybrid BSM end to end
    layer.pq_key_lookup = lambda _d: resolve_pq_key(rpc_url, registry, did)
    layer.enroll("rx", "M1RX")
    pkg, _, _ = layer.sign("tx", _msg())
    assert layer.verify("rx", pkg, Policy.HYBRID)[0] is True
    # a different key published for another DID does not verify tx's signature
    stranger = Account.create()
    assert resolve_pq_key(rpc_url, registry,
                          f"did:ethr:{hex(w3.eth.chain_id)}:{stranger.address}") is None
    assert mldsa_verify(mldsa_keypair()[0], _ssi_payload_bytes(pkg["message"]),
                        base64.b64decode(pkg["pq_signature"])) is False
