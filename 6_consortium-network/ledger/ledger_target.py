"""LedgerTarget for the consortium chain: deploy, transact and read on one network, and say which network it was.

`docs/phase2/ARCHITECTURE.md` sketches the interface: "deploy, transact and read for one network, with the
condition tag ... recorded in the stamp". This is its first implementation outside the local Hardhat chain.
`describe()` returns what a result stamp must carry so that a number is never quoted without its network.

Transactions are signed here and sent raw, with a zero gas price: the network charges no fee and a node holds no
account keys.
"""
import json
from pathlib import Path

import requests
from eth_account import Account
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware

SPEC_PATH = Path(__file__).resolve().parents[1] / "network" / "spec.json"


class LedgerTarget:
    def __init__(self, rpc_url: str, spec: dict = None, timeout_s: float = 30.0):
        self.spec = spec or json.loads(SPEC_PATH.read_text())
        session = requests.Session()
        session.trust_env = False  # a local node is never reached through an outbound proxy
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": timeout_s}, session=session))
        # QBFT headers carry the validator list and seals in extraData, longer than the 32 bytes web3 expects.
        self.w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
        self.rpc_url = rpc_url
        seen = self.w3.eth.chain_id
        if seen != self.spec["chain_id"]:
            raise ValueError(f"node at {rpc_url} is chain {seen}, the spec says {self.spec['chain_id']}")

    # ---- the three operations -----------------------------------------------------------------------------
    def _send(self, signer: Account, tx: dict, timeout_s: float):
        tx = dict(tx)
        tx.setdefault("chainId", self.spec["chain_id"])
        tx.setdefault("gasPrice", 0)
        tx.setdefault("value", 0)
        tx.setdefault("nonce", self.w3.eth.get_transaction_count(signer.address, "pending"))
        if "gas" not in tx:
            tx["gas"] = self.w3.eth.estimate_gas({k: v for k, v in tx.items() if k in ("to", "data", "value")}
                                                 | {"from": signer.address})
        raw = signer.sign_transaction(tx).raw_transaction
        receipt = self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw), timeout=timeout_s)
        if receipt["status"] != 1:
            raise RuntimeError(f"transaction {receipt['transactionHash'].hex()} reverted")
        return receipt

    def deploy(self, bytecode: str, signer: Account, timeout_s: float = 60.0):
        """Deploy creation bytecode; return (address, receipt)."""
        receipt = self._send(signer, {"data": bytecode}, timeout_s)
        return receipt["contractAddress"], receipt

    def transact(self, to: str, data: str, signer: Account, timeout_s: float = 60.0):
        return self._send(signer, {"to": to, "data": data}, timeout_s)

    def read(self, to: str, data: str, block="latest") -> bytes:
        return bytes(self.w3.eth.call({"to": to, "data": data}, block))

    # ---- the stamp ----------------------------------------------------------------------------------------
    def describe(self) -> dict:
        """What a result stamp records about this network. Every field is read from the node or the spec."""
        genesis = self.w3.eth.get_block(0)
        validators = self.w3.provider.make_request("qbft_getValidatorsByBlockNumber", ["latest"]).get("result")
        return {
            "condition": self.spec["condition_tag"],
            "network": self.spec["name"],
            "chainId": self.w3.eth.chain_id,
            "genesisHash": genesis["hash"].hex(),
            "client": self.w3.client_version,
            "consensus": self.spec["consensus"],
            "validators": None if validators is None else len(validators),
            "blockPeriodSeconds": self.spec["block_period_seconds"],
            "forkAtGenesis": self.spec["fork_at_genesis"],
            "nodesOnOneHost": True,
        }
