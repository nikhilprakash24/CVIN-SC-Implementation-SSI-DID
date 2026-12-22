"""S1 gate, first half: the network forms, every validator signs, and it charges no fee."""
import time

import pytest
from eth_account import Account

from keys import validators
from ledger_target import LedgerTarget
from netctl import RpcError


def test_every_node_is_on_the_spec_chain(net):
    for name in net.names():
        assert int(net.rpc(name, "eth_chainId"), 16) == net.spec["chain_id"]


def test_every_node_has_the_same_genesis(net):
    hashes = {net.rpc(name, "eth_getBlockByNumber", ["0x0", False])["hash"] for name in net.names()}
    assert len(hashes) == 1


def test_validator_set_is_the_four_in_the_spec(net):
    got = sorted(a.lower() for a in net.rpc("validator-1", "qbft_getValidatorsByBlockNumber", ["latest"]))
    assert got == validators(net.spec)


def test_blocks_advance_on_every_node(net):
    start = net.height("validator-1")
    for name in net.names():
        net.wait_height(name, start + 3, 60.0)


def test_all_four_validators_propose(net):
    """Proposers rotate: over eight consecutive blocks each of the four validators proposes at least once."""
    head = net.wait_advance("validator-1", 8, 90.0)
    proposers = {net.rpc("validator-1", "eth_getBlockByNumber", [hex(h), False])["miner"].lower()
                 for h in range(head - 7, head + 1)}
    assert proposers == set(validators(net.spec))


def test_block_timestamps_are_at_least_one_period_apart(net):
    head = net.wait_advance("validator-1", 4, 60.0)
    ts = [int(net.rpc("validator-1", "eth_getBlockByNumber", [hex(h), False])["timestamp"], 16)
          for h in range(head - 3, head + 1)]
    assert all(b - a >= net.spec["block_period_seconds"] for a, b in zip(ts, ts[1:]))


def test_base_fee_is_zero(net):
    assert int(net.rpc("validator-1", "eth_getBlockByNumber", ["latest", False])["baseFeePerGas"], 16) == 0


def test_an_unfunded_account_can_transact_and_every_node_sees_it(net):
    """No fee: an account with a zero balance sends a transaction through the member node."""
    target = LedgerTarget(net.url("member-1"))
    signer = Account.create()
    assert target.w3.eth.get_balance(signer.address) == 0
    receipt = target.transact(signer.address, "0x", signer)
    for name in net.names():
        net.wait_height(name, receipt["blockNumber"], 30.0)
        seen = net.rpc(name, "eth_getTransactionReceipt", [receipt["transactionHash"].to_0x_hex()])
        assert seen is not None and seen["blockHash"] == receipt["blockHash"].to_0x_hex()


def test_gateway_refuses_a_submitted_transaction(net):
    """The gateway's empty account allowlist: it reads, and it does not accept writes."""
    signer = Account.create()
    raw = signer.sign_transaction({"to": signer.address, "value": 0, "gas": 21000, "gasPrice": 0, "nonce": 0,
                                   "chainId": net.spec["chain_id"]}).raw_transaction.to_0x_hex()
    with pytest.raises(RpcError) as e:
        net.rpc("gateway", "eth_sendRawTransaction", [raw])
    assert "not authorized" in e.value.message.lower() or "permission" in e.value.message.lower()
    # The same transaction is accepted by the member node: the rule is the gateway's own, not the chain's.
    assert net.rpc("member-1", "eth_sendRawTransaction", [raw]).startswith("0x")


@pytest.mark.parametrize("method", ["admin_peers", "qbft_getValidatorsByBlockNumber", "txpool_besuTransactions",
                                    "debug_traceTransaction"])
def test_gateway_serves_no_administrative_method(net, method):
    with pytest.raises(RpcError) as e:
        net.rpc("gateway", method, ["latest"] if method.startswith("qbft") else [])
    assert e.value.code == -32604 or "not enabled" in e.value.message.lower()


def test_validators_hold_peers_with_every_other_node(net):
    """Peers are static, so a dropped connection is redialled: each validator reaches all five others."""
    want = len(net.names()) - 1
    for name in net.names("validator"):
        end = time.time() + 90.0
        while int(net.rpc(name, "net_peerCount"), 16) != want:
            assert time.time() < end, f"{name} holds {int(net.rpc(name, 'net_peerCount'), 16)} peers, not {want}"
            time.sleep(1.0)
