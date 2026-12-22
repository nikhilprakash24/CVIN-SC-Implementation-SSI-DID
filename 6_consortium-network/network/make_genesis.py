#!/usr/bin/env python3
"""Generate network/genesis.json from network/spec.json, or check that the committed file is current.

    python3 6_consortium-network/network/make_genesis.py           # write genesis.json
    python3 6_consortium-network/network/make_genesis.py --check   # exit 1 if the committed file is stale

The file needs no client to build: the QBFT extra data is RLP of
[32 zero bytes, [validator addresses], [] (no vote), "" (round 0), [] (no seals)].
tests/test_genesis.py checks that encoding against the client's own encoder.
"""
import json
import sys
from pathlib import Path

import rlp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from keys import load_spec, validators  # noqa: E402

OUT = Path(__file__).resolve().parent / "genesis.json"

# The fixed mix hash the QBFT and IBFT specifications require in every block header.
BFT_MIX_HASH = "0x63746963616c2062797a616e74696e65206661756c7420746f6c6572616e6365"

# Forks enabled at genesis, oldest first. The identity contracts are compiled for cancun, so cancun is the least
# this list may reach; spec.json names the last one enabled.
FORKS = [("berlinBlock", "berlin"), ("londonBlock", "london"), ("shanghaiTime", "shanghai"),
         ("cancunTime", "cancun"), ("pragueTime", "prague"), ("osakaTime", "osaka")]


def extra_data(addresses: list) -> str:
    vals = [bytes.fromhex(a[2:]) for a in addresses]
    return "0x" + rlp.encode([b"\x00" * 32, vals, [], b"", []]).hex()


def build(spec: dict) -> dict:
    names = [n for _, n in FORKS]
    if spec["fork_at_genesis"] not in names or names.index(spec["fork_at_genesis"]) < names.index("cancun"):
        raise ValueError("fork_at_genesis must be cancun or later: the identity bytecode targets cancun")
    config = {"chainId": spec["chain_id"]}
    for key, name in FORKS:
        config[key] = 0
        if name == spec["fork_at_genesis"]:
            break
    config["zeroBaseFee"] = True
    config["qbft"] = {
        "blockperiodseconds": spec["block_period_seconds"],
        "epochlength": spec["epoch_length"],
        "requesttimeoutseconds": spec["request_timeout_seconds"],
    }
    return {
        "config": config,
        "nonce": "0x0",
        "timestamp": spec["genesis_timestamp"],
        "gasLimit": spec["gas_limit"],
        "difficulty": "0x1",
        "mixHash": BFT_MIX_HASH,
        "coinbase": "0x0000000000000000000000000000000000000000",
        "extraData": extra_data(validators(spec)),
        "alloc": {},
    }


def render(spec: dict) -> str:
    return json.dumps(build(spec), indent=2) + "\n"


def main(argv):
    text = render(load_spec())
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text() != text:
            print("GENESIS STALE: network/genesis.json does not match network/spec.json; run make_genesis.py")
            return 1
        print("genesis current")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
