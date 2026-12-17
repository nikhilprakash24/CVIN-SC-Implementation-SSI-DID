"""
WP 4.2 (idea P15): Merkle batch anchoring. The Python tree (cv2x-testbed/anchoring)
must match CVINAnchorLog / OZ 5.0.2 MerkleProof, including odd tree sizes.

Synthetic records only (keccak of a seeded counter); no network calls beyond the
local Hardhat node at $CV2X_TEST_RPC_URL.
"""

import math
import random

import pytest
from eth_account import Account
from eth_utils import keccak

from anchoring.merkle import (MerkleTree, hash_pair, leaf_hash, process_proof, proof_bytes, record_digest,
                              verify)
from anchoring.anchor_client import AnchorLogClient

GOVERNOR_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat account #0
RSU_KEY = "0x" + keccak(b"anchor-log-rsu-0").hex()
OUTSIDER_KEY = "0x" + keccak(b"anchor-log-outsider").hex()


def _records(seed: int, n: int):
    rng = random.Random(seed)
    return [keccak(rng.getrandbits(256).to_bytes(32, "big")) for _ in range(n)]


def test_leaf_is_double_hashed_and_pairs_are_sorted():
    r = record_digest(["uint64", "int32"], [1_700_000_000, -42])
    assert leaf_hash(r) == keccak(keccak(r))  # abi.encode(bytes32) is the 32 bytes themselves
    a, b = keccak(b"a"), keccak(b"b")
    assert hash_pair(a, b) == hash_pair(b, a) == keccak(min(a, b) + max(a, b))


@pytest.mark.parametrize("n", [1, 2, 3, 5, 7, 8, 13, 64, 100, 257])
def test_every_proof_verifies_offline_and_is_at_most_ceil_log2(n):
    t = MerkleTree(_records(n, n))
    for i in range(n):
        p = t.proof(i)
        assert verify(p, t.root, t.records[i])
        assert len(p) <= math.ceil(math.log2(n)) if n > 1 else p == []
    assert proof_bytes(t.proof(n - 1)) == 32 * len(t.proof(n - 1))


def test_tampered_proof_and_inner_node_record_fail_offline():
    t = MerkleTree(_records(1, 6))
    p = t.proof(2)
    bad = list(p)
    bad[0] = bytes(31) + b"\x01"
    assert not verify(bad, t.root, t.records[2])
    assert not verify(p, t.root, t.records[3])
    # second preimage: the inner node with its sibling reaches the root as a raw leaf,
    # but not when offered as a record (it gets double-hashed)
    inner, sib = t.levels[1][0], t.levels[1][1]
    assert process_proof(t.proof(0)[1:], inner) == t.root and sib in t.proof(0)
    assert not verify(t.proof(0)[1:], t.root, inner)


# ------------------------------------------------------------------ on-chain

@pytest.fixture()
def chain(rpc_url):
    from web3 import Web3
    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
    gov = Account.from_key(GOVERNOR_KEY)
    rsu = Account.from_key(RSU_KEY)
    for a in (rsu.address, Account.from_key(OUTSIDER_KEY).address):
        if w3.eth.get_balance(a) < 10**18:
            tx = {"from": gov.address, "to": a, "value": 10**19, "gas": 21000, "gasPrice": w3.eth.gas_price,
                  "nonce": w3.eth.get_transaction_count(gov.address), "chainId": w3.eth.chain_id}
            w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(
                getattr(gov.sign_transaction(tx), "raw_transaction", None) or gov.sign_transaction(tx).rawTransaction))
    log = AnchorLogClient.deploy(w3, gov)
    log.set_anchorer(gov, rsu.address, True)
    return w3, gov, rsu, log


def test_python_trees_match_the_contract_for_random_sets_including_odd_sizes(chain):
    _, _, rsu, log = chain
    minute = log.current_minute() - 20
    for k, n in enumerate([1, 2, 3, 9, 31, 100]):
        t = MerkleTree(_records(1000 + n, n))
        assert log.would_anchor(rsu.address, t.root, minute + k, n)
        rc = log.anchor(rsu, t.root, minute + k, n)
        assert rc.status == 1 and log.root_of(rsu.address, minute + k) == t.root
        assert log.leaf_of(t.records[0]) == t.leaves[0]
        for i in range(n):
            assert log.verify_inclusion(rsu.address, minute + k, t.records[i], t.proof(i))


def test_tampered_proof_wrong_minute_and_inner_node_fail_onchain(chain):
    _, _, rsu, log = chain
    minute = log.current_minute() - 5
    t = MerkleTree(_records(7, 11))
    log.anchor(rsu, t.root, minute, 11)
    p = t.proof(4)
    assert log.verify_inclusion(rsu.address, minute, t.records[4], p)
    tampered = [p[0][:-1] + bytes([p[0][-1] ^ 1])] + p[1:]
    assert not log.verify_inclusion(rsu.address, minute, t.records[4], tampered)
    assert not log.verify_inclusion(rsu.address, minute + 1, t.records[4], p)
    assert not log.verify_inclusion(rsu.address, minute, t.levels[1][0], t.proof(0)[1:])


def test_onchain_rejects_outsider_duplicate_and_future_minute(chain):
    _, _, rsu, log = chain
    outsider = Account.from_key(OUTSIDER_KEY)
    minute = log.current_minute() - 3
    root = MerkleTree(_records(3, 4)).root
    assert not log.is_anchorer(outsider.address)
    assert not log.would_anchor(outsider.address, root, minute, 4)
    log.anchor(rsu, root, minute, 4)
    assert not log.would_anchor(rsu.address, root, minute, 4)
    assert not log.would_anchor(rsu.address, root, log.current_minute() + 2, 4)
