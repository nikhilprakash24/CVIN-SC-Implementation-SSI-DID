"""S1 gate, second half: one validator may stop, two may not, and the network resumes when they return.

Runs last (the file name sorts last) because it stops nodes. Every assertion is a count of blocks, not a time:
the waits are generous upper limits for a shared host, and nothing here is a latency result.
"""
import time

import pytest

STALL_WINDOW_S = 30.0


@pytest.fixture()
def restore(net):
    yield
    net.up(net.names("validator"))
    net.wait_advance("validator-1", 2, 240.0)


def test_one_validator_stopped_and_blocks_continue(net, restore):
    net.stop("validator-4")
    assert net.pid("validator-4") is None
    # Twelve more blocks: three full rotations, so the stopped validator's turn is passed over three times.
    net.wait_advance("validator-1", 12, 240.0)
    net.wait_advance("member-1", 1, 60.0)


def test_two_validators_stopped_and_blocks_stop_then_resume(net, restore):
    net.stop("validator-4")
    net.stop("validator-3")
    time.sleep(net.spec["block_period_seconds"] * 2)  # let a block already in flight land
    before = net.height("validator-1")
    time.sleep(STALL_WINDOW_S)
    assert net.height("validator-1") == before, "blocks were produced with only two of four validators"
    assert net.height("validator-2") == before
    # The two remaining validators are alive and answering; the chain is stalled, not down.
    assert net.alive("validator-1") and net.alive("validator-2")

    net.up(["validator-3", "validator-4"])
    resumed = net.wait_height("validator-1", before + 3, 300.0)
    # The returning validators catch up to the same chain.
    for name in ("validator-3", "validator-4"):
        net.wait_height(name, resumed, 120.0)
        assert (net.rpc(name, "eth_getBlockByNumber", [hex(resumed), False])["hash"]
                == net.rpc("validator-1", "eth_getBlockByNumber", [hex(resumed), False])["hash"])
