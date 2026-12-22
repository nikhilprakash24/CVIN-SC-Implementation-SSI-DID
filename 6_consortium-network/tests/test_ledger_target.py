"""The LedgerTarget deploys, transacts and reads on the consortium chain, and its stamp names the network."""
import pytest
from eth_account import Account

from ledger_target import LedgerTarget

# Creation code that returns the 10-byte runtime `PUSH1 42, PUSH1 0, MSTORE, PUSH1 32, PUSH1 0, RETURN`.
# Hand-assembled so that this stage needs no compiler; the identity contracts arrive in stage S2.
RETURNS_42 = "0x600a600c600039600a6000f3" + "602a60005260206000f3"


def test_deploy_then_read(net):
    target = LedgerTarget(net.url("member-1"))
    address, receipt = target.deploy(RETURNS_42, Account.create())
    assert receipt["status"] == 1
    assert int.from_bytes(target.read(address, "0x"), "big") == 42
    # A second node answers the same read: the state is the network's, not one node's.
    assert int.from_bytes(LedgerTarget(net.url("gateway")).read(address, "0x"), "big") == 42


def test_stamp_names_the_network(net):
    d = LedgerTarget(net.url("validator-1")).describe()
    assert d["condition"] == "MC-L" and d["chainId"] == net.spec["chain_id"]
    assert d["validators"] == 4 and d["consensus"] == "qbft" and d["nodesOnOneHost"] is True
    assert d["client"].startswith("besu/") and len(d["genesisHash"]) == 64


def test_refuses_a_node_on_another_chain(net):
    wrong = dict(net.spec, chain_id=net.spec["chain_id"] + 1)
    with pytest.raises(ValueError):
        LedgerTarget(net.url("member-1"), spec=wrong)
