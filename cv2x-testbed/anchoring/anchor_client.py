"""
WP 4.2 (idea P15): web3 client for CVINAnchorLog.

    from anchoring.anchor_client import AnchorLogClient
    from anchoring.merkle import MerkleTree, record_digest

    log = AnchorLogClient.deploy(w3, governor)            # or AnchorLogClient(w3, address)
    log.set_anchorer(governor, rsu.address, True)
    tree = MerkleTree([record_digest(["uint64", "int32"], [t, v]) for t, v in samples])
    rc = log.anchor(rsu, tree.root, minute, len(tree))     # one tx per (rsu, minute)
    assert log.verify_inclusion(rsu.address, minute, tree.records[i], tree.proof(i))

`minute` is a Unix minute: chain timestamp // 60. log.current_minute() reads it.
Artifacts are read from 1_blockchain-identity/artifacts (run `npx hardhat compile`
there); the env var CV2X_ANCHORLOG_ARTIFACT may point at the JSON file directly.
"""

import json
import os
from pathlib import Path
from typing import Optional, Sequence

ROOT = Path(__file__).resolve().parents[2]
ZERO = "0x" + "00" * 20


def _artifact() -> dict:
    env = os.environ.get("CV2X_ANCHORLOG_ARTIFACT")
    if env:
        return json.loads(Path(env).read_text())
    p = ROOT / "1_blockchain-identity" / "artifacts" / "contracts" / "Scenarios" / "CVINAnchorLog.sol" / "CVINAnchorLog.json"
    if not p.exists():
        raise FileNotFoundError(f"{p} (run `npx hardhat compile` in 1_blockchain-identity)")
    return json.loads(p.read_text())


def _send_raw(w3, acct, tx) -> dict:
    signed = acct.sign_transaction(tx)
    raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
    return w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(raw))


class AnchorLogClient:
    def __init__(self, w3, address: str):
        self.w3 = w3
        self.address = address
        self.contract = w3.eth.contract(address=address, abi=_artifact()["abi"])

    def _tx(self, acct, gas: int) -> dict:
        return {"from": acct.address, "nonce": self.w3.eth.get_transaction_count(acct.address),
                "gas": gas, "gasPrice": self.w3.eth.gas_price, "chainId": self.w3.eth.chain_id}

    def _send(self, acct, fn, gas: int = 300_000):
        rc = _send_raw(self.w3, acct, fn.build_transaction(self._tx(acct, gas)))
        if rc.status != 1:
            raise RuntimeError("tx reverted")
        return rc

    @classmethod
    def deploy(cls, w3, governor, trust_registry: Optional[str] = None, action: bytes = b"\0" * 32,
               resource: bytes = b"\0" * 32, framework: bytes = b"\0" * 32) -> "AnchorLogClient":
        art = _artifact()
        c = w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"])
        tx = c.constructor(trust_registry or ZERO, action, resource, framework).build_transaction({
            "from": governor.address, "nonce": w3.eth.get_transaction_count(governor.address),
            "gas": 2_000_000, "gasPrice": w3.eth.gas_price, "chainId": w3.eth.chain_id})
        rc = _send_raw(w3, governor, tx)
        if rc.status != 1:
            raise RuntimeError("deploy reverted")
        return cls(w3, rc.contractAddress)

    # ---------------------------------------------------------------- writes
    def set_anchorer(self, governor, anchorer: str, enabled: bool = True):
        return self._send(governor, self.contract.functions.setAnchorer(anchorer, enabled))

    def anchor(self, anchorer, root: bytes, minute: int, count: int):
        return self._send(anchorer, self.contract.functions.anchor(root, minute, count))

    def would_anchor(self, anchorer: str, root: bytes, minute: int, count: int) -> bool:
        try:
            self.contract.functions.anchor(root, minute, count).call({"from": anchorer})
            return True
        except Exception:
            return False

    # ----------------------------------------------------------------- reads
    def current_minute(self) -> int:
        return self.contract.functions.currentMinute().call()

    def is_anchorer(self, who: str) -> bool:
        return self.contract.functions.isAnchorer(who).call()

    def root_of(self, anchorer: str, minute: int) -> bytes:
        return bytes(self.contract.functions.rootOf(anchorer, minute).call())

    def leaf_of(self, record: bytes) -> bytes:
        return bytes(self.contract.functions.leafOf(record).call())

    def verify_inclusion(self, anchorer: str, minute: int, record: bytes, proof: Sequence[bytes]) -> bool:
        return self.contract.functions.verifyInclusion(anchorer, minute, record, list(proof)).call()
