#!/usr/bin/env python3
"""
Scenario X3: the honest used-car sale (docs/research-expansion/IDEAS.md §X3, WP 1.4).

  1. The buyer's app reads the car's MOBI history from chain: birth certificate
     (MOBIVIDRegistryV2 + the VehicleBirthCertificate VC) and lifecycle events.
  2. The quorum VIN oracle (WP 1.3, cv2x-testbed/oracle) posts an m-of-n report for
     the sale's salted VIN commitment: decode hash, worst-ever title brand, highest
     odometer on record. Fixtures are SYNTHETIC and recorded; no network.
  3. A consistency engine compares three sources and returns typed warnings; every
     check reports pass, warn or unavailable, so nothing passes silently:
       - vPIC decode vs MOBI birth certificate (make / model / year), and vs the
         decode hash the oracle signed;
       - oracle odometer vs MOBI odometer history: internal rollback via
         VehicleHistoryAggregator.detect_odometer_rollback, and the cross-source
         check through the same detector over [oracle high-water, MOBI latest];
       - title brand vs on-chain THEFT_REPORT / RECOVERY / DECOMMISSION events.
  4. The DMV signs the RegistrationGrant only if the engine does not block. The sale
     then settles in ONE transaction on CVINSaleSettlement (oracle check, stablecoin
     buyer -> seller, ERC-1056 changeOwnerSigned seller -> buyer, DMV credential digest).
  5. Legacy path: a pre-MOBI car with a paper title has no birth certificate; the DMV's
     legacy CA vouches it in with an X.509 -> VC bridge credential (WP 1.2), and the
     sale goes through the same engine and the same settlement contract.

Odometer units: the oracle reports miles (NMVTIS-shaped); MOBI events store km. The
engine converts km -> miles (floor) before comparing.

Run against a Hardhat node with compiled artifacts:
    (cd 1_blockchain-identity && npx hardhat compile && npx hardhat node --port 8548 &)
    python3 cv2x-testbed/scenarios/used_car_sale.py --rpc http://127.0.0.1:8548
"""

from __future__ import annotations

import argparse
import json
import secrets
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

from eth_account import Account
from eth_utils import keccak
from web3 import Web3

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "cv2x-testbed", ROOT / "2_w3c-ssi-layer" / "mobi-vid",
           ROOT / "2_w3c-ssi-layer" / "did-resolution"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from oracle.network import (OracleNetwork, VINOracleClient, TITLE_BRAND,  # noqa: E402
                            _artifact, decoded_hash, fixture_vin, load_fixtures)
from oracle.vin import vin_commitment  # noqa: E402
from mobi_vid_registry import EventType, IssuerRole, MOBIVIDRegistryClient  # noqa: E402
from birth_certificate import BirthCertificateIssuer  # noqa: E402
from lifecycle_events import VehicleHistoryAggregator  # noqa: E402

DEPLOYER_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat #0 (public)
BRAND_NAME = {v: k for k, v in TITLE_BRAND.items()}
KM_PER_MILE = 1.609344
PRICE = 18_500_000_000  # 18,500 cUSD, 6 decimals

SALE_TYPES = {"Sale": [
    {"name": "identity", "type": "address"}, {"name": "seller", "type": "address"},
    {"name": "buyer", "type": "address"}, {"name": "price", "type": "uint256"},
    {"name": "vinCommitment", "type": "bytes32"}, {"name": "declaredOdometer", "type": "uint32"},
    {"name": "minObservedAt", "type": "uint64"}, {"name": "acceptedBrands", "type": "uint8"},
    {"name": "deadline", "type": "uint64"}, {"name": "nonce", "type": "uint256"}]}
SALE_FIELDS = [f["name"] for f in SALE_TYPES["Sale"]]
GRANT_TYPES = {"RegistrationGrant": [{"name": "saleDigest", "type": "bytes32"},
                                     {"name": "credentialHash", "type": "bytes32"}]}


def brand_mask(*names: str) -> int:
    m = 0
    for n in names:
        m |= 1 << TITLE_BRAND[n]
    return m


ONLY_CLEAN = brand_mask("CLEAN")


def km_to_miles(km: int) -> int:
    return int(km / KM_PER_MILE)


def miles_to_km(mi: int) -> int:
    return round(mi * KM_PER_MILE)


# ====================================================================== consistency engine

class Severity(str, Enum):
    BLOCK = "block"   # the DMV will not sign the registration grant
    WARN = "warn"     # shown to the buyer; the sale may proceed
    INFO = "info"


class Code(str, Enum):
    NO_ORACLE_REPORT = "NO_ORACLE_REPORT"
    DECODE_MISMATCH = "DECODE_MISMATCH"                        # vPIC vs birth certificate
    DECODE_ORACLE_MISMATCH = "DECODE_ORACLE_MISMATCH"          # vPIC vs decode hash the oracle signed
    ODOMETER_ROLLBACK_IN_HISTORY = "ODOMETER_ROLLBACK_IN_HISTORY"  # MOBI history alone
    ODOMETER_BELOW_TITLE_RECORD = "ODOMETER_BELOW_TITLE_RECORD"    # MOBI latest < oracle high-water
    DECLARED_BELOW_TITLE_RECORD = "DECLARED_BELOW_TITLE_RECORD"    # seller's declaration < oracle
    TITLE_BRANDED = "TITLE_BRANDED"                            # brand outside the buyer's terms
    TITLE_BRANDED_ACCEPTED = "TITLE_BRANDED_ACCEPTED"          # brand the buyer accepted knowingly
    TITLE_THEFT = "TITLE_THEFT"
    BRAND_NOT_ON_CHAIN = "BRAND_NOT_ON_CHAIN"                  # title brand with no matching MOBI event
    CHAIN_THEFT_NOT_IN_TITLE = "CHAIN_THEFT_NOT_IN_TITLE"      # open THEFT_REPORT, title not THEFT
    CHAIN_DECOMMISSION_NOT_IN_TITLE = "CHAIN_DECOMMISSION_NOT_IN_TITLE"  # washed title
    NO_BIRTH_CERTIFICATE = "NO_BIRTH_CERTIFICATE"              # pre-MOBI car
    BRIDGE_MISSING = "BRIDGE_MISSING"
    BRIDGE_INVALID = "BRIDGE_INVALID"


@dataclass
class Finding:
    code: Code
    severity: Severity
    detail: str = ""


@dataclass
class ConsistencyReport:
    checks: Dict[str, str] = field(default_factory=dict)  # check -> pass | warn | unavailable
    findings: List[Finding] = field(default_factory=list)

    def add(self, check: str, code: Code, severity: Severity, detail: str = "") -> None:
        self.findings.append(Finding(code, severity, detail))
        if severity == Severity.INFO:
            self.checks.setdefault(check, "pass")
        else:
            self.checks[check] = "warn"

    @property
    def blocked(self) -> bool:
        return any(f.severity == Severity.BLOCK for f in self.findings)

    @property
    def codes(self) -> List[str]:
        return [f.code.value for f in self.findings]

    def as_dict(self) -> dict:
        return {"blocked": self.blocked, "checks": self.checks,
                "findings": [{"code": f.code.value, "severity": f.severity.value, "detail": f.detail}
                             for f in self.findings]}


class _ListHistory:
    """Adapter so VehicleHistoryAggregator.detect_odometer_rollback runs over any list."""

    def __init__(self, entries: Sequence[dict]):
        self._e = list(entries)

    def get_odometer_history(self, _vehicle):
        return self._e


def rollback_anomalies(entries: Sequence[dict]) -> List[dict]:
    return VehicleHistoryAggregator(_ListHistory(entries)).detect_odometer_rollback("0x" + "00" * 20)


def check_consistency(*, vpic: Optional[dict], birth_claims: Optional[dict], oracle_report: Optional[dict],
                      mobi_odometer_km: Optional[Sequence[int]], mobi_events: Optional[Sequence[str]],
                      declared_miles: int, accepted_brands: int = ONLY_CLEAN,
                      bridge: Any = None, legacy: bool = False,
                      mobi_rollback: Optional[List[dict]] = None) -> ConsistencyReport:
    """Compare vPIC, MOBI and the oracle. Inputs that are absent make a check 'unavailable',
    never 'pass'. `mobi_rollback` is detect_odometer_rollback() on the MOBI registry itself."""
    rep = ConsistencyReport()

    # -- provenance: MOBI birth certificate, or a valid legacy bridge credential
    if birth_claims is None:
        rep.add("provenance", Code.NO_BIRTH_CERTIFICATE, Severity.INFO if legacy else Severity.BLOCK,
                "pre-MOBI car" if legacy else "MOBI car without a birth certificate")
        if legacy:
            if bridge is None:
                rep.add("provenance", Code.BRIDGE_MISSING, Severity.BLOCK, "no DMV bridge credential")
            elif not bridge.valid:
                rep.add("provenance", Code.BRIDGE_INVALID, Severity.BLOCK, bridge.reason)
            else:
                rep.checks["provenance"] = "pass"
    else:
        rep.checks["provenance"] = "pass"

    if oracle_report is None:
        rep.add("oracle", Code.NO_ORACLE_REPORT, Severity.BLOCK, "no quorum report for this commitment")
        for c in ("decode", "odometer", "title_brand"):
            rep.checks.setdefault(c, "unavailable")
        return rep
    rep.checks["oracle"] = "pass"

    # -- decode: vPIC vs birth certificate, and vs the decode hash the oracle signed
    if vpic is None:
        rep.checks["decode"] = "unavailable"
    else:
        dec = (vpic["Make"], vpic["Model"], str(vpic["ModelYear"]))
        if decoded_hash(*dec) != oracle_report["decodedHash"]:
            rep.add("decode", Code.DECODE_ORACLE_MISMATCH, Severity.BLOCK, "vPIC decode != oracle decodedHash")
        if birth_claims is not None:
            bc = (str(birth_claims["make"]), str(birth_claims["model"]), str(birth_claims["year"]))
            if tuple(s.strip().upper() for s in bc) != tuple(s.strip().upper() for s in dec):
                rep.add("decode", Code.DECODE_MISMATCH, Severity.BLOCK, f"vPIC {dec} != birth certificate {bc}")
        rep.checks.setdefault("decode", "pass")

    # -- odometer
    on_record = int(oracle_report["lastOdometer"])
    if declared_miles < on_record:
        rep.add("odometer", Code.DECLARED_BELOW_TITLE_RECORD, Severity.BLOCK,
                f"declared {declared_miles} mi < {on_record} mi on record")
    if mobi_odometer_km:
        if mobi_rollback:
            rep.add("odometer", Code.ODOMETER_ROLLBACK_IN_HISTORY, Severity.BLOCK,
                    f"{len(mobi_rollback)} MOBI reading(s) below an earlier one")
        latest = km_to_miles(mobi_odometer_km[-1])
        cross = rollback_anomalies([{"odometer": on_record, "source": "oracle"},
                                    {"odometer": latest, "source": "mobi-latest"}])
        if cross:
            rep.add("odometer", Code.ODOMETER_BELOW_TITLE_RECORD, Severity.BLOCK,
                    f"MOBI latest {latest} mi < title record {on_record} mi")
    elif not legacy:
        rep.checks.setdefault("odometer_history", "unavailable")
    rep.checks.setdefault("odometer", "pass")

    # -- title brand vs buyer terms and vs on-chain events
    brand = BRAND_NAME[int(oracle_report["titleBrand"])]
    if brand == "THEFT":
        rep.add("title_brand", Code.TITLE_THEFT, Severity.BLOCK, "active theft record")
    elif brand != "CLEAN":
        ok = (accepted_brands >> TITLE_BRAND[brand]) & 1
        rep.add("title_brand", Code.TITLE_BRANDED_ACCEPTED if ok else Code.TITLE_BRANDED,
                Severity.WARN if ok else Severity.BLOCK, brand)
    if mobi_events is None:
        rep.checks["brand_vs_chain"] = "unavailable"
    else:
        open_theft = mobi_events.count("THEFT_REPORT") > mobi_events.count("RECOVERY")
        decommissioned = "DECOMMISSION" in mobi_events
        if open_theft and brand != "THEFT":
            rep.add("brand_vs_chain", Code.CHAIN_THEFT_NOT_IN_TITLE, Severity.BLOCK, "open THEFT_REPORT on chain")
        if decommissioned and brand not in ("SALVAGE", "JUNK", "FLOOD"):
            rep.add("brand_vs_chain", Code.CHAIN_DECOMMISSION_NOT_IN_TITLE, Severity.BLOCK,
                    f"DECOMMISSION on chain, title {brand}")
        if brand == "THEFT" and not open_theft:
            rep.add("brand_vs_chain", Code.BRAND_NOT_ON_CHAIN, Severity.WARN, "theft brand, no open THEFT_REPORT")
        elif brand in ("SALVAGE", "JUNK", "FLOOD") and not decommissioned:
            rep.add("brand_vs_chain", Code.BRAND_NOT_ON_CHAIN, Severity.WARN, f"{brand} brand, no DECOMMISSION")
        rep.checks.setdefault("brand_vs_chain", "pass")
    rep.checks.setdefault("title_brand", "pass")
    return rep


# ====================================================================== chain world

def _sign_hash(key, digest: bytes):
    fn = getattr(Account, "unsafe_sign_hash", None) or getattr(Account, "signHash")
    return fn(digest, private_key=key)


@dataclass
class Car:
    name: str
    fixture: str
    vehicle: Any                       # ERC-1056 identity key (did:ethr address)
    seller: Any
    salt: bytes
    legacy: bool = False
    birth_claims: Optional[dict] = None
    bridge_vc: Optional[dict] = None
    legacy_cert: Any = None

    @property
    def vin(self) -> str:
        return fixture_vin(self.fixture)

    @property
    def commitment(self) -> bytes:
        return vin_commitment(self.vin, self.salt)


@dataclass
class SaleOutcome:
    car: str
    engine: ConsistencyReport
    chain: str                         # "settled", "not_submitted" or the revert reason
    chain_would: str                   # eth_call of settle WITH a DMV grant, whatever the engine said
    gas: Optional[int] = None

    def as_dict(self) -> dict:
        return {"car": self.car, "engine": self.engine.as_dict(), "chain": self.chain,
                "chain_would": self.chain_would, "gas": self.gas}


class UsedCarSale:
    def __init__(self, rpc_url: str, oracle_n: int = 3, oracle_m: int = 2, max_age: int = 3600):
        self.rpc = rpc_url
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
        if not self.w3.is_connected():
            raise ConnectionError(f"no node at {rpc_url}")
        self.chain_id = self.w3.eth.chain_id
        self.deployer = Account.from_key(DEPLOYER_KEY)
        new = lambda: Account.from_key("0x" + secrets.token_hex(32))  # noqa: E731
        self.dmv, self.buyer, self.relayer, self.manufacturer, self.service, self.police = (new() for _ in range(6))
        self.node_keys = ["0x" + secrets.token_hex(32) for _ in range(oracle_n)]
        self.oracle_m, self.max_age = oracle_m, max_age
        self.gas: Dict[str, int] = {}
        self._nonce = 1

    # ------------------------------------------------------------ chain I/O
    def now(self) -> int:
        return self.w3.eth.get_block("latest")["timestamp"]

    def _send(self, acct, fn, label: Optional[str] = None):
        tx = fn.build_transaction({"from": acct.address, "nonce": self.w3.eth.get_transaction_count(acct.address),
                                   "gas": 6_000_000, "gasPrice": self.w3.eth.gas_price, "chainId": self.chain_id})
        signed = acct.sign_transaction(tx)
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        rc = self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))
        if rc.status != 1:
            raise RuntimeError(f"tx reverted: {label}")
        if label:
            self.gas[label] = rc.gasUsed
        return rc

    def _fund(self, *accts, eth: int = 10**18):
        for a in accts:
            tx = {"to": a.address, "value": eth, "gas": 21_000, "gasPrice": self.w3.eth.gas_price,
                  "nonce": self.w3.eth.get_transaction_count(self.deployer.address), "chainId": self.chain_id}
            signed = self.deployer.sign_transaction(tx)
            raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
            self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))

    def _deploy(self, name: str, *args):
        art = _artifact(name)
        c = self.w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"])
        rc = self._send(self.deployer, c.constructor(*args))
        return self.w3.eth.contract(address=rc.contractAddress, abi=art["abi"])

    def deploy(self) -> "UsedCarSale":
        self._fund(self.dmv, self.buyer, self.relayer, self.manufacturer, self.service, self.police)
        self.registry = self._deploy("EthereumDIDRegistry")
        self.stable = self._deploy("CVINTestStable")
        self.net = OracleNetwork(self.node_keys, self.oracle_m)
        self.oracle = VINOracleClient.deploy(self.w3, self.deployer, self.net.addresses, self.oracle_m, self.max_age)
        self.net.bind(self.oracle.chain_id, self.oracle.address)
        self.sale = self._deploy("CVINSaleSettlement", self.stable.address, self.registry.address,
                                 self.oracle.address, self.dmv.address)
        self.domain = {"name": "CVINSaleSettlement", "version": "1", "chainId": self.chain_id,
                       "verifyingContract": self.sale.address}
        self._errors = {Web3.keccak(text=f"{e['name']}({','.join(i['type'] for i in e['inputs'])})")[:4]: e["name"]
                        for art in (_artifact("CVINSaleSettlement"), _artifact("CVINTestStable"))
                        for e in art["abi"] if e["type"] == "error"}
        self.mobi = MOBIVIDRegistryClient(rpc_url=self.rpc)
        self.mobi.deploy(self.deployer)
        self.mobi.authorize_manufacturer(self.deployer, self.manufacturer.address)
        self.mobi.authorize_issuer(self.deployer, self.service.address, IssuerRole.SERVICE_CENTER)
        self.mobi.authorize_issuer(self.deployer, self.police.address, IssuerRole.POLICE)
        self.mobi.authorize_issuer(self.deployer, self.dmv.address, IssuerRole.GOVERNMENT_DMV)
        self.birth_issuer = BirthCertificateIssuer(self.mobi, self.manufacturer, "Synthetic OEM")
        self._send(self.deployer, self.stable.functions.mint(self.buyer.address, 10**12))
        self._send(self.buyer, self.stable.functions.approve(self.sale.address, 2**256 - 1))
        return self

    # ------------------------------------------------------------ listing a car
    def list_car(self, name: str, fixture: str, *, legacy: bool = False, mobi_km: Sequence[int] = (),
                 events: Sequence[EventType] = (), birth_override: Optional[dict] = None,
                 oracle_signers: Optional[int] = None) -> Car:
        vehicle = Account.from_key("0x" + secrets.token_hex(32))
        seller = Account.from_key("0x" + secrets.token_hex(32))
        self._fund(vehicle, seller)
        car = Car(name, fixture, vehicle, seller, salt=keccak(secrets.token_bytes(32)), legacy=legacy)
        # The identity's first controller hands it to the seller (registration at the earlier purchase).
        self._send(vehicle, self.registry.functions.changeOwner(vehicle.address, seller.address))
        if not legacy:
            dec = load_fixtures()[0]["responses"][fixture]["Results"][0]
            claims = {"make": dec["Make"], "model": dec["Model"], "year": int(dec["ModelYear"]),
                      **(birth_override or {})}
            self.birth_issuer.issue_birth_certificate(
                vehicle.address, car.vin, claims["make"], claims["model"], claims["year"],
                f"{claims['year'] - 1}-11-01", first_owner=seller.address, anchor_attributes=False)
            car.birth_claims = claims
            for km in mobi_km:
                self.mobi.record_lifecycle_event(self.service, vehicle.address, EventType.MAINTENANCE, km,
                                                 keccak(b"service"), keccak(b"service-vc"), "WA-USA")
            for et in events:
                who = self.police if et in (EventType.THEFT_REPORT, EventType.RECOVERY) else self.dmv
                last = mobi_km[-1] if mobi_km else 0
                self.mobi.record_lifecycle_event(who, vehicle.address, et, last, keccak(et.name.encode()),
                                                 keccak(et.name.encode() + b"-vc"), "WA-USA")
        self.post_oracle_report(car, signers=oracle_signers)
        return car

    def post_oracle_report(self, car: Car, signers: Optional[int] = None) -> bool:
        """Every node attests; `signers` < m models a report that reached fewer nodes than the quorum."""
        report, sigs = self.net.report_for(car.vin, car.salt, car.fixture, observed_at=self.now())
        sigs = sigs[:signers] if signers is not None else sigs
        if not self.oracle.would_accept(report, sigs, self.deployer.address):
            return False
        rc = self.oracle.submit(report, sigs, self.deployer)
        self.gas["oracle_submit"] = rc.gasUsed
        return True

    # ------------------------------------------------------------ reading the car
    def oracle_report(self, car: Car) -> Optional[dict]:
        if not self.oracle.contract.functions.hasReport(car.commitment).call():
            return None
        return self.oracle.get_report(car.commitment)

    def mobi_view(self, car: Car):
        if car.legacy or not self.mobi.vehicle_exists(car.vehicle.address):
            return None, None, None
        km = [e["odometer"] for e in self.mobi.get_odometer_history(car.vehicle.address)]
        evs = [self.mobi.get_event(car.vehicle.address, i)["eventType"].name
               for i in self.mobi.get_vehicle_events(car.vehicle.address)]
        rb = VehicleHistoryAggregator(self.mobi).detect_odometer_rollback(car.vehicle.address)
        return km, evs, rb

    def evaluate(self, car: Car, declared: int, accepted: int = ONLY_CLEAN,
                 trusted_ca=(), crl=()) -> ConsistencyReport:
        vpic = load_fixtures()[0]["responses"][car.fixture]["Results"][0]
        km, evs, rb = self.mobi_view(car)
        bridge = None
        if car.legacy and car.bridge_vc is not None:
            from legacy_bridge import verify_bridge_credential
            bridge = verify_bridge_credential(car.bridge_vc, trusted_ca_fingerprints=trusted_ca, crl=crl,
                                              legacy_cert=car.legacy_cert,
                                              expected_vehicle_did=self.mobi.vehicle_did(car.vehicle.address))
        return check_consistency(vpic=vpic, birth_claims=car.birth_claims, oracle_report=self.oracle_report(car),
                                 mobi_odometer_km=km, mobi_events=evs, declared_miles=declared,
                                 accepted_brands=accepted, bridge=bridge, legacy=car.legacy, mobi_rollback=rb)

    # ------------------------------------------------------------ the sale
    def _owner_sig(self, identity: str, signer, new_owner: str):
        n = self.registry.functions.nonce(self.registry.functions.identityOwner(identity).call()).call()
        h = keccak(b"\x19\x00" + bytes.fromhex(self.registry.address[2:]) + n.to_bytes(32, "big")
                   + bytes.fromhex(identity[2:]) + b"changeOwner" + bytes.fromhex(new_owner[2:]))
        s = _sign_hash(signer.key, h)
        return (s.v, s.r.to_bytes(32, "big"), s.s.to_bytes(32, "big"))

    def build_args(self, car: Car, declared: int, accepted: int, *, price: int = PRICE,
                   deadline_s: int = 3600, nonce: Optional[int] = None, buyer_price: Optional[int] = None):
        now = self.now()
        if nonce is None:
            nonce, self._nonce = self._nonce, self._nonce + 1
        s = {"identity": car.vehicle.address, "seller": car.seller.address, "buyer": self.buyer.address,
             "price": price, "vinCommitment": car.commitment, "declaredOdometer": declared,
             "minObservedAt": now - 600, "acceptedBrands": accepted, "deadline": now + deadline_s, "nonce": nonce}
        bs = dict(s, price=buyer_price) if buyer_price is not None else s
        tup = tuple(s[k] for k in SALE_FIELDS)
        digest = self.sale.functions.hashSale(tup).call()
        cred = keccak(b"RegistrationCredential:" + digest)  # stands in for keccak(canonical VC)
        sign = lambda acct, types, msg: bytes(Account.sign_typed_data(acct.key, self.domain, types, msg).signature)  # noqa: E731
        return (tup, sign(car.seller, SALE_TYPES, s), sign(self.buyer, SALE_TYPES, bs), cred,
                sign(self.dmv, GRANT_TYPES, {"saleDigest": digest, "credentialHash": cred}),
                self._owner_sig(car.vehicle.address, car.seller, self.buyer.address))

    def _reason(self, exc: Exception) -> str:
        data = getattr(exc, "data", None)
        if isinstance(data, dict):
            data = data.get("data")
        if isinstance(data, str) and data.startswith("0x") and len(data) >= 10:
            if data[:10] == "0x08c379a0":  # Error(string)
                from eth_abi import decode
                return decode(["string"], bytes.fromhex(data[10:]))[0]
            return self._errors.get(bytes.fromhex(data[2:10]), data[:10])
        msg = str(exc)
        return "DIDRegistry: invalid signature" if "invalid signature" in msg else msg[:80]

    def would_settle(self, args) -> str:
        try:
            self.sale.functions.settle(*args).call({"from": self.relayer.address})
            return "ok"
        except Exception as exc:  # web3 raises ContractCustomError / ContractLogicError
            return self._reason(exc)

    def sell(self, car: Car, declared: int, accepted: int = ONLY_CLEAN, trusted_ca=(), crl=(), **kw) -> SaleOutcome:
        rep = self.evaluate(car, declared, accepted, trusted_ca, crl)
        args = self.build_args(car, declared, accepted, **kw)
        would = self.would_settle(args)
        if rep.blocked:   # the DMV refuses the registration grant; nothing is sent
            return SaleOutcome(car.name, rep, "not_submitted", would)
        if would != "ok":
            return SaleOutcome(car.name, rep, would, would)
        rc = self._send(self.relayer, self.sale.functions.settle(*args), "settle")
        return SaleOutcome(car.name, rep, "settled", would, rc.gasUsed)

    def identity_owner(self, car: Car) -> str:
        return self.registry.functions.identityOwner(car.vehicle.address).call()

    def balance(self, who: str) -> int:
        return self.stable.functions.balanceOf(who).call()

    # ------------------------------------------------------------ legacy bridge (WP 1.2)
    def bridge_legacy(self, car: Car, ca, revoke: bool = False):
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.x509.oid import NameOID
        from legacy_bridge import issue_bridge_credential
        key = ec.generate_private_key(ec.SECP256R1())
        csr = x509.CertificateSigningRequestBuilder().subject_name(x509.Name(
            [x509.NameAttribute(NameOID.COMMON_NAME, f"TITLE-{car.name}")])).sign(key, hashes.SHA256())
        cert = ca.issue_enrollment_certificate(csr)
        title_no = "WA-T-" + secrets.token_hex(4).upper()
        car.bridge_vc = issue_bridge_credential(
            ca, cert, self.mobi.vehicle_did(car.vehicle.address),
            extra_claims={"paperTitleNumber": title_no, "vinCommitment": "0x" + car.commitment.hex()})
        car.legacy_cert = cert
        if revoke:
            ca.revoke_certificate(cert.serial_number)
        return car.bridge_vc

    # ------------------------------------------------------------ gas: atomic vs separate
    def gas_separate_steps(self) -> Dict[str, int]:
        """The three effects as separate, unchecked transactions (fresh car and seller)."""
        v = Account.from_key("0x" + secrets.token_hex(32))
        seller = Account.from_key("0x" + secrets.token_hex(32))
        self._fund(v, seller)
        self._send(v, self.registry.functions.changeOwner(v.address, seller.address))
        g = {
            "transfer": self._send(self.buyer, self.stable.functions.transfer(seller.address, PRICE)).gasUsed,
            "changeOwner": self._send(seller, self.registry.functions.changeOwner(v.address, self.buyer.address)).gasUsed,
            "anchorRegistration": self._send(self.dmv, self.sale.functions.anchorRegistration(
                v.address, self.buyer.address, keccak(b"cred"))).gasUsed,
        }
        g["sum"] = sum(g.values())
        return g


# ====================================================================== demo run

def run(rpc_url: str) -> dict:
    from identity.standard.pki_identity import VehiclePKI_CA
    from legacy_bridge import ca_fingerprint

    w = UsedCarSale(rpc_url).deploy()
    out: Dict[str, Any] = {}
    clean = w.list_car("modern-clean", "clean", mobi_km=[miles_to_km(12), miles_to_km(24110), miles_to_km(38902)])
    out["modern_clean"] = w.sell(clean, declared=39050).as_dict()
    out["owner_is_buyer"] = w.identity_owner(clean) == w.buyer.address

    ca = VehiclePKI_CA("DMV-Legacy-Title-CA")
    legacy = w.list_car("legacy-clean", "clean", legacy=True)
    w.bridge_legacy(legacy, ca)
    out["legacy_clean"] = w.sell(legacy, declared=39050, trusted_ca={ca_fingerprint(ca.ca_certificate)},
                                 crl=ca.get_crl()).as_dict()

    rb = w.list_car("rollback", "rollback", mobi_km=[miles_to_km(41200), miles_to_km(88300), miles_to_km(52010)])
    out["rollback"] = w.sell(rb, declared=52010).as_dict()
    washed = w.list_car("washed", "washed", mobi_km=[miles_to_km(48211), miles_to_km(71030)],
                        events=[EventType.DECOMMISSION])
    out["washed"] = w.sell(washed, declared=71100).as_dict()
    cloned = w.list_car("cloned", "cloned", mobi_km=[miles_to_km(10), miles_to_km(22040)])
    out["cloned"] = w.sell(cloned, declared=22100, accepted=0xFF).as_dict()

    out["gas"] = {"atomic_settle": out["modern_clean"]["gas"], "oracle_submit": w.gas.get("oracle_submit"),
                  "separate": w.gas_separate_steps()}
    out["gas"]["atomic_over_sum"] = round(out["gas"]["atomic_settle"] / out["gas"]["separate"]["sum"], 3)
    out["condition"] = {"node": "Hardhat (in-process EVM), solc 0.8.24 optimizer 200 viaIR cancun",
                        "fixtures": "SYNTHETIC (cv2x-testbed/oracle/fixtures)",
                        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--rpc", default="http://127.0.0.1:8545")
    print(json.dumps(run(ap.parse_args().rpc), indent=2, default=str))
