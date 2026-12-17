"""
Quorum VIN oracle, off-chain side (WP 1.3, idea P9).

Each OracleNode reads the SYNTHETIC recorded fixtures (fixtures/*.json; never the network),
builds the same VINReport and signs it as EIP-712 typed data for CVINVINOracle.
OracleNetwork collects m of n signatures.

Public API (WP 1.4 imports this):

    from oracle.network import OracleNetwork, VINOracleClient, build_report, TITLE_BRAND
    net = OracleNetwork(keys, threshold, chain_id=..., verifying_contract=...)
    report, sigs = net.report_for(vin, salt, fixture_id, observed_at=chain_now)
    client = VINOracleClient.deploy(w3, governor_acct, net.addresses, threshold, max_age)
    net.bind(client.chain_id, client.address)
    client.submit(report, sigs, sender)            # receipt; raises on revert
    client.get_report(vin_commitment(vin, salt))   # dict, same keys as `report`

`report` is a dict with keys vinCommitment, decodedHash, titleBrand, lastOdometer,
observedAt, sourceId (bytes32 values as bytes); `sigs` is a list of 65-byte signatures.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from eth_account import Account
from eth_utils import keccak

from .vin import normalise, vin_commitment

FIXTURES = Path(__file__).resolve().parent / "fixtures"
ROOT = Path(__file__).resolve().parents[2]

TITLE_BRAND = {"CLEAN": 0, "SALVAGE": 1, "REBUILT": 2, "FLOOD": 3, "JUNK": 4, "THEFT": 5}
# Worst brand wins: a brand ever recorded in any state is not erased by a later clean title.
_SEVERITY = ["CLEAN", "REBUILT", "SALVAGE", "FLOOD", "JUNK", "THEFT"]
SOURCE_ID = keccak(b"fixtures:vpic-DecodeVinValues+nmvtis-synthetic:v1")

REPORT_TYPES = {
    "VINReport": [
        {"name": "vinCommitment", "type": "bytes32"},
        {"name": "decodedHash", "type": "bytes32"},
        {"name": "titleBrand", "type": "uint8"},
        {"name": "lastOdometer", "type": "uint32"},
        {"name": "observedAt", "type": "uint64"},
        {"name": "sourceId", "type": "bytes32"},
    ]
}
REPORT_FIELDS = [f["name"] for f in REPORT_TYPES["VINReport"]]


# ------------------------------------------------------------------ fixtures

def load_fixtures() -> Tuple[dict, dict]:
    vpic = json.loads((FIXTURES / "vpic_decode.json").read_text())
    nmvtis = json.loads((FIXTURES / "nmvtis_records.json").read_text())
    return vpic, nmvtis


def fixture_ids() -> List[str]:
    return sorted(load_fixtures()[0]["responses"])


def fixture_vin(fixture_id: str) -> str:
    return load_fixtures()[0]["responses"][fixture_id]["Results"][0]["VIN"]


def decoded_hash(make: str, model: str, year: str) -> bytes:
    """keccak256("MAKE|MODEL|YEAR"), upper-cased and trimmed."""
    return keccak("|".join(s.strip().upper() for s in (make, model, str(year))).encode())


def worst_brand(nm: dict) -> str:
    brands = {"CLEAN"}
    for t in nm.get("titleRecords", []):
        brands.update(b.upper() for b in t.get("brands", []))
    if nm.get("junkSalvageInsurance"):
        brands.add("SALVAGE")
    if any(r.get("status") == "active" for r in nm.get("theftRecords", [])):
        brands.add("THEFT")
    return max(brands, key=_SEVERITY.index)


def build_report(vin: str, salt: bytes, fixture_id: str, observed_at: Optional[int] = None) -> dict:
    """What an honest node attests for `vin`, from the recorded fixture `fixture_id`."""
    v = normalise(vin)
    vpic, nmvtis = load_fixtures()
    resp = vpic["responses"][fixture_id]
    dec = resp["Results"][0]
    if resp["Count"] < 1 or dec["ErrorCode"] != "0" or dec["VIN"] != v:
        raise ValueError(f"decode failed or VIN mismatch for fixture {fixture_id}")
    nm = nmvtis["records"][fixture_id]
    if nm["vin"] != v:
        raise ValueError(f"title record VIN mismatch for fixture {fixture_id}")
    return {
        "vinCommitment": vin_commitment(v, salt),
        "decodedHash": decoded_hash(dec["Make"], dec["Model"], dec["ModelYear"]),
        "titleBrand": TITLE_BRAND[worst_brand(nm)],
        "lastOdometer": max(r["miles"] for r in nm["odometerReadings"]),
        "observedAt": int(observed_at if observed_at is not None else time.time()),
        "sourceId": SOURCE_ID,
    }


# ------------------------------------------------------------------ signing

def domain(chain_id: int, verifying_contract: str) -> dict:
    return {"name": "CVINVINOracle", "version": "1", "chainId": chain_id, "verifyingContract": verifying_contract}


@dataclass
class OracleNode:
    key: str
    lie: Optional[Callable[[dict], dict]] = None  # a colluding node rewrites the report

    @property
    def address(self) -> str:
        return Account.from_key(self.key).address

    def attest(self, vin: str, salt: bytes, fixture_id: str, observed_at: Optional[int] = None) -> dict:
        r = build_report(vin, salt, fixture_id, observed_at)
        return self.lie(dict(r)) if self.lie else r

    def sign(self, report: dict, dom: dict) -> bytes:
        msg = {k: report[k] for k in REPORT_FIELDS}
        return bytes(Account.sign_typed_data(self.key, dom, REPORT_TYPES, msg).signature)


class OracleNetwork:
    def __init__(self, keys: Sequence[str], threshold: int, chain_id: int = 31337,
                 verifying_contract: str = "0x" + "00" * 20):
        if not 1 <= threshold <= len(keys):
            raise ValueError("threshold must be in 1..n")
        self.nodes = [OracleNode(k) for k in keys]
        self.threshold = threshold
        self.bind(chain_id, verifying_contract)

    def bind(self, chain_id: int, verifying_contract: str) -> None:
        self.domain = domain(chain_id, verifying_contract)

    @property
    def addresses(self) -> List[str]:
        return [n.address for n in self.nodes]

    def sign(self, report: dict, signers: Optional[Sequence[int]] = None) -> List[bytes]:
        idx = range(len(self.nodes)) if signers is None else signers
        return [self.nodes[i].sign(report, self.domain) for i in idx]

    def report_for(self, vin: str, salt: bytes, fixture_id: str,
                   observed_at: Optional[int] = None) -> Tuple[dict, List[bytes]]:
        """Every node attests independently; the report signed is the one at least
        `threshold` nodes agree on. Returns (report, sigs of the agreeing nodes)."""
        if observed_at is None:
            observed_at = int(time.time())
        groups: Dict[bytes, Tuple[dict, List[int]]] = {}
        for i, n in enumerate(self.nodes):
            r = n.attest(vin, salt, fixture_id, observed_at)
            k = keccak(json.dumps({f: (r[f].hex() if isinstance(r[f], bytes) else r[f]) for f in REPORT_FIELDS},
                                  sort_keys=True).encode())
            groups.setdefault(k, (r, []))[1].append(i)
        report, who = max(groups.values(), key=lambda g: len(g[1]))
        if len(who) < self.threshold:
            raise RuntimeError(f"no quorum: largest agreeing group {len(who)} < {self.threshold}")
        return report, self.sign(report, who)


# ------------------------------------------------------------------ chain client

def _artifact(name: str) -> dict:
    base = ROOT / "1_blockchain-identity" / "artifacts" / "contracts"
    for p in base.rglob(f"{name}.json"):
        if not p.name.endswith(".dbg.json"):
            return json.loads(p.read_text())
    raise FileNotFoundError(f"{name}.json under {base} (run `npx hardhat compile` in 1_blockchain-identity)")


def report_tuple(report: dict) -> tuple:
    return tuple(report[k] for k in REPORT_FIELDS)


class VINOracleClient:
    def __init__(self, w3, address: str):
        self.w3 = w3
        self.address = address
        self.contract = w3.eth.contract(address=address, abi=_artifact("CVINVINOracle")["abi"])
        self.chain_id = w3.eth.chain_id

    def _send(self, acct, fn):
        tx = fn.build_transaction({"from": acct.address, "nonce": self.w3.eth.get_transaction_count(acct.address),
                                   "gas": 3_000_000, "gasPrice": self.w3.eth.gas_price, "chainId": self.w3.eth.chain_id})
        signed = acct.sign_transaction(tx)
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        rc = self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))
        if rc.status != 1:
            raise RuntimeError("tx reverted")
        return rc

    @classmethod
    def deploy(cls, w3, governor, signers: Sequence[str], threshold: int, max_age: int) -> "VINOracleClient":
        art = _artifact("CVINVINOracle")
        c = w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"])
        tx = c.constructor(list(signers), threshold, max_age).build_transaction({
            "from": governor.address, "nonce": w3.eth.get_transaction_count(governor.address),
            "gas": 5_000_000, "gasPrice": w3.eth.gas_price, "chainId": w3.eth.chain_id})
        signed = governor.sign_transaction(tx)
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        rc = w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(raw))
        if rc.status != 1:
            raise RuntimeError("deploy reverted")
        return cls(w3, rc.contractAddress)

    def chain_now(self) -> int:
        return self.w3.eth.get_block("latest")["timestamp"]

    def count_valid(self, report: dict, sigs: Sequence[bytes]) -> int:
        return self.contract.functions.countValid(report_tuple(report), list(sigs)).call()

    def would_accept(self, report: dict, sigs: Sequence[bytes], sender: str) -> bool:
        try:
            self.contract.functions.submitReport(report_tuple(report), list(sigs)).call({"from": sender})
            return True
        except Exception:
            return False

    def submit(self, report: dict, sigs: Sequence[bytes], sender):
        return self._send(sender, self.contract.functions.submitReport(report_tuple(report), list(sigs)))

    def get_report(self, commitment: bytes) -> dict:
        return dict(zip(REPORT_FIELDS, self.contract.functions.getReport(commitment).call()))
