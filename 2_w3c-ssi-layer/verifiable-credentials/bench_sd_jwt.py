#!/usr/bin/env python3
"""
WP 2.2 (P3): the X1 CorridorAccessEndorsement as an SD-JWT VC beside the
Data Integrity selective-disclosure path, verified at a simulated gate.

Offline (no chain). Same ministry key (Hardhat #1, public test key), same
claims, same disclosures {vehicleClass, corridorId}. Prints a JSON summary to
stdout; writes no result file (numbers go to docs/research-expansion/results/
P2.2.md as a proposed register row).

    python3 2_w3c-ssi-layer/verifiable-credentials/bench_sd_jwt.py --n 50
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import secrets
import statistics
import sys
import time
from typing import Any, Dict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eth_account import Account  # noqa: E402

from sd_jwt import SdJwtHolder, SdJwtIssuer, SdJwtVerifier, split_sd_jwt  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_issuer import CredentialIssuer  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry  # noqa: E402

# Mirrors cv2x-testbed/scenarios/toll_corridor.py (not imported: that module needs web3 + a node).
MINISTRY_KEY = "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d"  # Hardhat #1
CORRIDOR_ID = "BC-HWY-99-NB"
ENDORSEMENT_TYPE = "CorridorAccessEndorsement"
VCT = "urn:cvin:vct:CorridorAccessEndorsement:1"
DISCLOSE = ["vehicleClass", "corridorId"]
CHAIN = "0x7a69"


def corridor_claims(vehicle_class: str, sponsor_did: str) -> Dict[str, Any]:
    return {"vehicleClass": vehicle_class, "corridorId": CORRIDOR_ID, "sponsorDid": sponsor_did}


class SdJwtGate:
    """Simulated RSU gate: fresh nonce, verify SD-JWT+KB, admit on corridor + class."""

    def __init__(self, ministry_did: str):
        self.verifier = SdJwtVerifier(trusted_issuers=[ministry_did])
        self.nonces: Dict[str, float] = {}

    def challenge(self) -> str:
        n = secrets.token_urlsafe(16)
        self.nonces[n] = time.time() + 60
        return n

    def admit(self, presentation: str, nonce: str, holder_did: str) -> Dict[str, Any]:
        if self.nonces.pop(nonce, 0) < time.time():
            return {"admitted": False, "reason": "unknown_or_used_nonce"}
        payload = self.verifier.verify(presentation, aud=CORRIDOR_ID, nonce=nonce)
        if payload.get("vct") != VCT or payload.get("corridorId") != CORRIDOR_ID \
                or payload.get("sub") != holder_did:
            return {"admitted": False, "reason": "wrong_credential"}
        return {"admitted": True, "vehicleClass": payload["vehicleClass"],
                "learned": sorted(k for k in payload if k not in ("iss", "iat", "exp", "vct", "cnf", "sub"))}


def _setup():
    ministry_acct = Account.from_key(MINISTRY_KEY)
    ministry_did = f"did:ethr:{CHAIN}:{ministry_acct.address}"
    vehicle = Account.create()
    holder_did = f"did:ethr:{CHAIN}:{vehicle.address}"
    return ministry_acct, ministry_did, vehicle, holder_did


def run(n: int = 50) -> Dict[str, Any]:
    ministry_acct, ministry_did, vehicle, holder_did = _setup()
    claims = corridor_claims("ev", ministry_did)

    # ---- SD-JWT VC
    sj_issuer = SdJwtIssuer(ministry_acct.key, ministry_did)
    sj_holder = SdJwtHolder(vehicle.key)
    gate = SdJwtGate(ministry_did)
    sj = {"issue": [], "present": [], "verify": []}
    for _ in range(n):
        t = time.perf_counter()
        cred = sj_issuer.issue(VCT, claims, sd_claims=list(claims), holder_jwk=sj_holder.jwk,
                               sub=holder_did)
        sj["issue"].append((time.perf_counter() - t) * 1e3)
        nonce = gate.challenge()
        t = time.perf_counter()
        pres = sj_holder.present(cred, DISCLOSE, aud=CORRIDOR_ID, nonce=nonce)
        sj["present"].append((time.perf_counter() - t) * 1e3)
        t = time.perf_counter()
        decision = gate.admit(pres, nonce, holder_did)
        sj["verify"].append((time.perf_counter() - t) * 1e3)
        assert decision["admitted"], decision
    # Same check with the issuer JWK pinned (no ES256K key recovery).
    pinned = SdJwtVerifier(issuer_keys={ministry_did: sj_issuer.jwk}, trusted_issuers=[ministry_did])
    sj["verify_pinned"] = []
    for _ in range(n):
        nonce = secrets.token_urlsafe(16)
        p2 = sj_holder.present(cred, DISCLOSE, aud=CORRIDOR_ID, nonce=nonce)
        t = time.perf_counter()
        pinned.verify(p2, aud=CORRIDOR_ID, nonce=nonce)
        sj["verify_pinned"].append((time.perf_counter() - t) * 1e3)
    _, disc_all, _ = split_sd_jwt(cred)
    _, disc_shown, _ = split_sd_jwt(pres)

    # ---- Data Integrity SD (existing path, unchanged)
    di_issuer = CredentialIssuer.with_ethr_did(private_key=ministry_acct.key, chain_id=CHAIN)
    wallet = HolderWallet(holder_did, private_key=vehicle.key)
    tir = TrustedIssuerRegistry()
    tir.register(di_issuer.issuer_did, di_issuer.address)
    nonces = NonceStore(ttl_s=60)
    di_verifier = CredentialVerifier(revocation_registry=[di_issuer.revocation_registry],
                                     trusted_issuers=tir, nonce_store=nonces)
    di = {"issue": [], "present": [], "verify": []}
    for _ in range(n):
        t = time.perf_counter()
        env = di_issuer.issue_credential(ENDORSEMENT_TYPE, holder_did, claims, validity_days=30,
                                         selective_disclosure=True, enforce_schema=False)
        di["issue"].append((time.perf_counter() - t) * 1e3)
        cid = wallet.store_credential(env)
        ch = nonces.issue()
        t = time.perf_counter()
        vp = wallet.create_presentation([cid], ch, CORRIDOR_ID, disclose_claims={cid: DISCLOSE})
        di["present"].append((time.perf_counter() - t) * 1e3)
        t = time.perf_counter()
        ok, report = di_verifier.verify_presentation(vp, ch, CORRIDOR_ID)
        di["verify"].append((time.perf_counter() - t) * 1e3)
        assert ok, report
    compact = lambda o: len(json.dumps(o, separators=(",", ":")).encode())  # noqa: E731

    def med(xs):
        return round(statistics.median(xs), 3)

    return {
        "condition": f"offline, single process, {platform.python_implementation()} "
                     f"{platform.python_version()}, {platform.machine()}; median of n={n}; host-dependent",
        "claims": list(claims), "disclosed": DISCLOSE,
        "sd_jwt": {
            "issued_bytes": len(cred.encode()), "presentation_bytes": len(pres.encode()),
            "disclosures_issued": len(disc_all), "disclosures_presented": len(disc_shown),
            "issue_ms": med(sj["issue"]), "present_ms": med(sj["present"]), "verify_ms": med(sj["verify"]),
            "verify_ms_pinned_issuer_key": med(sj["verify_pinned"]),
        },
        "di_sd": {
            "issued_bytes": compact(env), "presentation_bytes": compact(vp),
            "disclosures_issued": len(env["disclosures"]),
            "disclosures_presented": len(vp["verifiableCredential"][0]["disclosedClaims"]),
            "issue_ms": med(di["issue"]), "present_ms": med(di["present"]), "verify_ms": med(di["verify"]),
        },
        "gate_learned_sd_jwt": decision["learned"],
        "gate_learned_di": sorted(vp["verifiableCredential"][0]["disclosedClaims"]),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50)
    print(json.dumps(run(ap.parse_args(argv).n), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
