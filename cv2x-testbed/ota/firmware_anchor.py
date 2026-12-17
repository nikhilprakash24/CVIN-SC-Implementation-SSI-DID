"""
WP 5.1 (X7): web3 client for CVINFirmwareAnchor (per-release anchor of Uptane Targets metadata).

    from ota.firmware_anchor import FirmwareAnchorClient
    fa = FirmwareAnchorClient.deploy(w3, governor)
    fa.set_publisher(governor, oem.address, True)
    fa.anchor_release(oem, release_id, hardware_id, targets_hash, root_hash, targets_version)
    assert fa.is_anchored(release_id, targets_hash, root_hash, targets_version)

Artifacts are read from 1_blockchain-identity/artifacts (run `npx hardhat compile` there);
CV2X_FIRMWAREANCHOR_ARTIFACT may point at the JSON file directly.
"""

import json
import os
from pathlib import Path

from anchoring.anchor_client import _send_raw

ROOT = Path(__file__).resolve().parents[2]


def _artifact() -> dict:
    env = os.environ.get("CV2X_FIRMWAREANCHOR_ARTIFACT")
    if env:
        return json.loads(Path(env).read_text())
    p = (ROOT / "1_blockchain-identity" / "artifacts" / "contracts" / "Scenarios" / "CVINFirmwareAnchor.sol"
         / "CVINFirmwareAnchor.json")
    if not p.exists():
        raise FileNotFoundError(f"{p} (run `npx hardhat compile` in 1_blockchain-identity)")
    return json.loads(p.read_text())


class FirmwareAnchorClient:
    def __init__(self, w3, address: str):
        self.w3 = w3
        self.address = address
        self.contract = w3.eth.contract(address=address, abi=_artifact()["abi"])

    @classmethod
    def deploy(cls, w3, governor) -> "FirmwareAnchorClient":
        art = _artifact()
        tx = w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"]).constructor().build_transaction({
            "from": governor.address, "nonce": w3.eth.get_transaction_count(governor.address),
            "gas": 2_000_000, "gasPrice": w3.eth.gas_price, "chainId": w3.eth.chain_id})
        rc = _send_raw(w3, governor, tx)
        if rc.status != 1:
            raise RuntimeError("deploy reverted")
        return cls(w3, rc.contractAddress)

    def _send(self, acct, fn, gas: int = 300_000):
        tx = fn.build_transaction({"from": acct.address, "nonce": self.w3.eth.get_transaction_count(acct.address),
                                   "gas": gas, "gasPrice": self.w3.eth.gas_price, "chainId": self.w3.eth.chain_id})
        rc = _send_raw(self.w3, acct, tx)
        if rc.status != 1:
            raise RuntimeError("tx reverted")
        return rc

    def set_publisher(self, governor, publisher: str, enabled: bool = True):
        return self._send(governor, self.contract.functions.setPublisher(publisher, enabled))

    def anchor_release(self, publisher, release_id: bytes, hardware_id: bytes, targets_hash: bytes,
                       root_hash: bytes, targets_version: int):
        return self._send(publisher, self.contract.functions.anchorRelease(
            release_id, hardware_id, targets_hash, root_hash, targets_version))

    def would_anchor(self, publisher: str, release_id: bytes, hardware_id: bytes, targets_hash: bytes,
                     root_hash: bytes, targets_version: int) -> bool:
        try:
            self.contract.functions.anchorRelease(release_id, hardware_id, targets_hash, root_hash,
                                                  targets_version).call({"from": publisher})
            return True
        except Exception:
            return False

    def revoke_release(self, publisher, release_id: bytes):
        return self._send(publisher, self.contract.functions.revokeRelease(release_id))

    def is_anchored(self, release_id: bytes, targets_hash: bytes, root_hash: bytes, targets_version: int) -> bool:
        return self.contract.functions.isAnchored(release_id, targets_hash, root_hash, targets_version).call()

    def release_of(self, release_id: bytes) -> dict:
        r = self.contract.functions.releaseOf(release_id).call()
        keys = ("hardwareId", "targetsHash", "rootHash", "targetsVersion", "anchoredAt", "publisher", "revoked")
        return dict(zip(keys, r))
