#!/usr/bin/env python3
"""
Scenario X11: the parking-enforcement inversion (docs/research-expansion/IDEAS.md).

Parking enforcement today photographs plates. Here the car carries its own evidence:

  1. The city (a DID) signs a CurbPolicy VC: "2 h max, EV-only, residents of
     zone Z exempt from the time limit". policyHash = keccak(canonical VC).
  2. On an officer's request the vehicle emits an EIP-712 ParkingReceipt
     {policyHash, vehicle, arrive, leave, residentProof}. residentProof is
     keccak(canonical VP); the VP selectively discloses the DMV
     RegistrationCredential's vehicleClass and (only when it matches the
     policy zone) its zone. The address, plate and VIN stay hidden.
  3. The officer's phone (officer_check) verifies everything offline.

Receipt key binding (design choice): the receipt is signed by the VC HOLDER key,
i.e. the did:ethr controller key that also signs the VP. The phone checks
recover(receipt) == address of vp.holder, and the VC layer checks
vp.holder == credentialSubject.id. No chain read is needed at the curb. The
ERC-1056 veriKey-delegate alternative (X1) would need a registry read or a
cached delegate list on the phone, and buys signing-key rotation, not
unlinkability (X1 finding 2): the DID address still travels in the receipt.

Off-chain only. No contract, no node. Times are passed in as `now` (unix s).

    python3 cv2x-testbed/scenarios/parking_inversion.py            # phone demo
    python3 cv2x-testbed/scenarios/parking_inversion.py --bench 30 # verify ms
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from eth_account import Account
from eth_account.messages import encode_typed_data
from eth_utils import keccak

ROOT = Path(__file__).resolve().parents[2]
VC_DIR = ROOT / "2_w3c-ssi-layer" / "verifiable-credentials"
if str(VC_DIR) not in sys.path:
    sys.path.insert(0, str(VC_DIR))

from vc_issuer import CredentialIssuer, canonicalize  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_schemas import PropertySpec, CredentialSchema  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry  # noqa: E402

POLICY_TYPE = "CurbPolicyCredential"
CURB_ID = "VAN-CURB-0042"
ZONE = "Z-7"
DAY_S = 86400
FRESH_S = 120  # receipt.leave must be within this of the officer's clock

# Scenario-local schema; not added to the core schema registry.
POLICY_SCHEMA = CredentialSchema(
    schema_id="cvin:x11:CurbPolicyCredential", credential_type=POLICY_TYPE,
    description="City curb policy: maximum stay, EV-only, resident-zone exemption.",
    properties=[
        PropertySpec("curbId", (str,), True),
        PropertySpec("zone", (str,), True),
        PropertySpec("maxStaySeconds", (int,), True, lambda v: v > 0),
        PropertySpec("evOnly", (bool,), True),
        PropertySpec("residentZoneExempt", (str,), True),
    ],
)

RECEIPT_DOMAIN = {"name": "CVINCurbReceipt", "version": "1", "chainId": 31337}
RECEIPT_TYPES = {
    "ParkingReceipt": [
        {"name": "policyHash", "type": "bytes32"},
        {"name": "vehicle", "type": "address"},
        {"name": "arrive", "type": "uint64"},
        {"name": "leave", "type": "uint64"},
        {"name": "residentProof", "type": "bytes32"},
    ]
}

# X1 exposure format: identifiers the roadside (here: the officer) collects per check.
PLATE_LANE_IDS = ["plate", "image", "timestamp+location", "vehicleClass(camera)"]


@dataclass
class Car:
    name: str
    vehicle_class: str
    zone: str
    plate: str
    vin: str
    address: str
    account: Any = None
    wallet: Optional[HolderWallet] = None
    reg_cid: Optional[str] = None


class City:
    """Issuers (city, DMV, an untrusted-for-policy third party) and the officer's trust store."""

    def __init__(self):
        self.city = CredentialIssuer.with_ethr_did()
        self.dmv = CredentialIssuer.with_ethr_did()
        self.other = CredentialIssuer.with_ethr_did()  # trusted for something, but not the city
        self.tir = TrustedIssuerRegistry()
        for iss in (self.city, self.dmv, self.other):
            self.tir.register(iss.issuer_did, iss.address)
        self.nonces = NonceStore(ttl_s=60)

    def verifier(self) -> CredentialVerifier:
        return CredentialVerifier(
            revocation_registry=[self.city.revocation_registry, self.dmv.revocation_registry,
                                 self.other.revocation_registry],
            trusted_issuers=self.tir, nonce_store=self.nonces)

    def issue_policy(self, issuer: Optional[CredentialIssuer] = None, validity_days: int = 365) -> dict:
        claims = {"curbId": CURB_ID, "zone": ZONE, "maxStaySeconds": 7200,
                  "evOnly": True, "residentZoneExempt": ZONE}
        ok, errs = POLICY_SCHEMA.validate(claims)
        assert ok, errs
        return (issuer or self.city).issue_credential(
            POLICY_TYPE, (issuer or self.city).issuer_did, claims,
            validity_days=validity_days, enforce_schema=False)["verifiableCredential"]

    def register(self, car: Car) -> None:
        car.account = Account.create()
        did = f"did:ethr:0x7a69:{car.account.address}"
        car.wallet = HolderWallet(did, private_key=car.account.key)
        reg = self.dmv.issue_credential("RegistrationCredential", did, {
            "vin": car.vin, "registrationAuthorityDid": self.dmv.issuer_did, "ownerDid": did,
            "jurisdiction": "BC-CAN", "plateNumber": car.plate, "registrationDate": "2026-01-15",
            # Open-world extras for X11: class, zone, and the address the zone is derived from.
            "vehicleClass": car.vehicle_class, "zone": car.zone, "residentialAddress": car.address,
        }, selective_disclosure=True)
        car.reg_cid = car.wallet.store_credential(reg)


def policy_hash(policy_vc: dict) -> bytes:
    return keccak(canonicalize(policy_vc))


def make_receipt(car: Car, policy_vc: dict, arrive: int, leave: int, challenge: str,
                 signer_key=None) -> dict:
    """Vehicle side: VP (SD of class, and zone only if it is the policy's resident zone) + EIP-712 receipt."""
    disclose = ["vehicleClass"]
    if car.zone == policy_vc["credentialSubject"]["residentZoneExempt"]:
        disclose.append("zone")
    vp = car.wallet.create_presentation([car.reg_cid], challenge, CURB_ID,
                                        disclose_claims={car.reg_cid: disclose})
    receipt = {"policyHash": policy_hash(policy_vc), "vehicle": car.account.address,
               "arrive": arrive, "leave": leave, "residentProof": keccak(canonicalize(vp))}
    sig = Account.sign_typed_data(signer_key or car.account.key, RECEIPT_DOMAIN,
                                  RECEIPT_TYPES, receipt).signature
    return {"receipt": receipt, "signature": bytes(sig), "vp": vp, "policy": policy_vc}


def _recover(receipt: dict, sig: bytes) -> str:
    msg = encode_typed_data(RECEIPT_DOMAIN, RECEIPT_TYPES, receipt)
    return Account.recover_message(msg, signature=sig)


def officer_check(bundle: dict, verifier: CredentialVerifier, city_did: str, dmv_did: str,
                  challenge: str, now: int) -> Tuple[bool, str, List[str]]:
    """The officer's phone. Returns (compliant, reason, identifiers_exposed)."""
    pol, r, vp = bundle["policy"], bundle["receipt"], bundle["vp"]
    exposed: List[str] = []
    # 1. Policy VC: valid, and issued by the city DID (not merely by a trusted issuer).
    if not verifier.verify_credential(pol).valid:
        return False, "policy_invalid", exposed
    if pol.get("issuer") != city_did:
        return False, "policy_not_city", exposed
    if r["policyHash"] != policy_hash(pol):
        return False, "policy_hash_mismatch", exposed
    # 2. VP (challenge, holder binding, SD digests) and its issuer.
    ok, _ = verifier.verify_presentation(vp, challenge, CURB_ID)
    if not ok:
        return False, "vp_invalid", exposed
    reg = vp["verifiableCredential"][0]
    if reg.get("issuer") != dmv_did or "RegistrationCredential" not in reg.get("type", []):
        return False, "registration_not_dmv", exposed
    if r["residentProof"] != keccak(canonicalize(vp)):
        return False, "resident_proof_mismatch", exposed
    # 3. Receipt signed by the key that controls vp.holder (did:ethr controller address).
    holder_addr = vp["holder"].rsplit(":", 1)[-1]
    try:
        signer = _recover(r, bundle["signature"])
    except Exception:
        return False, "receipt_signature_invalid", exposed
    if signer.lower() != holder_addr.lower() or r["vehicle"].lower() != holder_addr.lower():
        return False, "receipt_signer_mismatch", exposed
    disclosed = {k: v["value"] for k, v in reg.get("disclosedClaims", {}).items()}
    exposed = ["did_address(linkable)", "arrive", "leave"] + sorted(disclosed)
    # 4. Times against the policy, on the officer's clock.
    if not (r["arrive"] <= r["leave"] and abs(now - r["leave"]) <= FRESH_S):
        return False, "stale_receipt", exposed
    # No calendar-day rule: a stay may cross midnight (UTC or local). An old receipt is caught by the
    # freshness bound on `leave` above; a long stay by the policy's maximum below.
    p = pol["credentialSubject"]
    if p["evOnly"] and disclosed.get("vehicleClass") != "ev":
        return False, "not_ev", exposed
    resident = disclosed.get("zone") == p["residentZoneExempt"]
    if not resident and r["leave"] - r["arrive"] > p["maxStaySeconds"]:
        return False, "overstay", exposed
    return True, "resident" if resident else "within_limit", exposed


def bundle_bytes(bundle: dict) -> Dict[str, int]:
    vp_b = len(canonicalize(bundle["vp"]))
    return {"receipt_eip712_struct": 5 * 32, "signature": len(bundle["signature"]),
            "vp_canonical": vp_b, "receipt_plus_vp": 5 * 32 + len(bundle["signature"]) + vp_b,
            "policy_vc_canonical": len(canonicalize(bundle["policy"]))}


def retention_model(n_cars: int = 1000, checks_per_car: int = 2, violation_rate: float = 0.05,
                    receipt_bytes: Optional[int] = None) -> Dict[str, Any]:
    """What a city accumulates per day. Parameters are assumptions, stated in the output."""
    checks = n_cars * checks_per_car
    violators = round(n_cars * violation_rate)
    return {
        "assumptions": {"cars": n_cars, "checks_per_car_per_day": checks_per_car,
                        "violation_rate": violation_rate,
                        "plate_lane": "every chalk/recheck photo kept until the window closes; "
                                      "retention beyond that is a policy choice",
                        "receipt_lane": "phone discards compliant receipts; keeps citation bundles only"},
        "plate_lane": {"records_per_day": checks, "distinct_plates": n_cars,
                       "images": checks, "image_bytes": "camera-dependent, not measured",
                       "cross_day_linkable": True},
        "receipt_lane": {"records_per_day": violators, "distinct_did_addresses": violators,
                         "images": 0,
                         "bytes_per_day": violators * receipt_bytes if receipt_bytes else None,
                         "cross_day_linkable": "only for cited cars (stable DID address)"},
    }


def demo_cars() -> List[Car]:
    return [
        Car("ev-visitor", "ev", "Z-2", "BC-EV-101", "5YJ3E1EA0PF000101", "12 Synthetic St"),
        Car("ev-resident", "ev", ZONE, "BC-EV-102", "5YJ3E1EA0PF000102", "34 Synthetic Ave"),
        Car("gas-car", "car", "Z-2", "BC-CAR-103", "1HGCM82633A000103", "56 Synthetic Rd"),
    ]


def bench(n: int = 30) -> Dict[str, Any]:
    city = City()
    pol = city.issue_policy()
    car = demo_cars()[0]
    city.register(car)
    now = int(time.time())
    ver = city.verifier()
    ms, last = [], None
    for _ in range(n):
        ch = city.nonces.issue()
        b = make_receipt(car, pol, now - 1800, now, ch)
        t0 = time.perf_counter()
        ok, why, _ = officer_check(b, ver, city.city.issuer_did, city.dmv.issuer_did, ch, now)
        ms.append((time.perf_counter() - t0) * 1000)
        assert ok, why
        last = b
    return {"n": n, "verify_ms_median": round(statistics.median(ms), 3),
            "verify_ms_p95": round(sorted(ms)[int(0.95 * (n - 1))], 3),
            "bytes": bundle_bytes(last),
            "condition": "off-chain, one host, Python VC layer; includes policy VC + VP verify + ecrecover"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="X11 parking-enforcement inversion (officer phone demo)")
    ap.add_argument("--bench", type=int, default=0)
    args = ap.parse_args(argv)
    if args.bench:
        out = bench(args.bench)
        out["retention"] = retention_model(receipt_bytes=out["bytes"]["receipt_plus_vp"])
        print(json.dumps(out, indent=2))
        return 0
    city = City()
    pol = city.issue_policy()
    now = int(time.time())
    ver = city.verifier()
    for car in demo_cars():
        city.register(car)
        ch = city.nonces.issue()
        b = make_receipt(car, pol, now - 3 * 3600, now, ch)
        ok, why, ids = officer_check(b, ver, city.city.issuer_did, city.dmv.issuer_did, ch, now)
        print(f"{car.name:12s} compliant={ok!s:5s} reason={why:14s} exposed={ids}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
