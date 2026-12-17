#!/usr/bin/env python3
"""
Collusion matrix and gas per submitReport vs threshold m (WP 1.3, idea P9).

For n = 5 nodes and each m in 1..5, deploy CVINVINOracle, let k colluding nodes sign a
false report (the washed-salvage fixture attested as CLEAN), and record whether the chain
accepts it (computed from the transaction outcome, not asserted). Gas is the receipt
gasUsed of an accepted honest report signed by exactly m nodes.

    (cd 1_blockchain-identity && npx hardhat compile && npx hardhat node --port 8563 &)
    python3 cv2x-testbed/oracle/collusion_matrix.py --rpc http://127.0.0.1:8563
Prints JSON; writes nothing.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eth_account import Account  # noqa: E402
from eth_utils import keccak  # noqa: E402
from web3 import Web3  # noqa: E402

from oracle.network import OracleNetwork, VINOracleClient, TITLE_BRAND, build_report, fixture_vin  # noqa: E402

GOVERNOR_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat account #0
ORACLE_KEYS = [  # oracle nodes only sign; they need no ETH (Hardhat default keys #10..#15)
    "0xf214f2b2cd398c806f84e317254e0f0b801d0643303237d97a22a48e01628897",
    "0x701b615bbdfb9de65240bc28bd21bbc0d996645a3dd57e7b12bc2bdf6f192c82",
    "0xa267530f49f8280200edf313ee7af6b827f2a8bce2897751d06a843f644967b1",
    "0x47c99abed3324a2707c28affff1267e45918ec8c3f20b8aa892e8b065d2942dd",
    "0xc526ee95bf44d8fc405a158bb884d9d1238d99f0612e9f33d006bb0789009aaa",
    "0x8166f546bab6da521a8369cab06c5d2b9e46670292d85c875ee9ec20e84ffb61",
]


def run(rpc: str, n: int = 5):
    w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={"timeout": 30}))
    gov = Account.from_key(GOVERNOR_KEY)
    keys = ORACLE_KEYS[:n]
    vin = fixture_vin("washed")
    salt = keccak(b"P1.3 collusion-matrix salt")  # fixed: calldata zero bytes move gas
    matrix, gas = {}, {}
    for m in range(1, n + 1):
        net = OracleNetwork(keys, m)
        client = VINOracleClient.deploy(w3, gov, net.addresses, m, 3600)
        net.bind(client.chain_id, client.address)
        now = client.chain_now()
        lie = dict(build_report(vin, salt, "washed", now), titleBrand=TITLE_BRAND["CLEAN"])
        row = {}
        for k in range(0, n + 1):
            row[k] = client.would_accept(lie, net.sign(lie, range(k)), gov.address)
        matrix[m] = row
        honest = build_report(vin, salt, "washed", now)
        rc = client.submit(honest, net.sign(honest, range(m)), gov)
        gas[m] = rc.gasUsed
    return {"n": n, "lie": "washed salvage attested as CLEAN", "accepted[m][k]": matrix, "gas_submitReport[m]": gas}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rpc", default="http://127.0.0.1:8563")
    print(json.dumps(run(ap.parse_args().rpc), indent=1))
