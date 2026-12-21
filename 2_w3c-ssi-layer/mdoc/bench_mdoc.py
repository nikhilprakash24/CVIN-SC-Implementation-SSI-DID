#!/usr/bin/env python3
"""
WP 3.3 (P11): roadside licence check with an ISO 18013-5-shaped mDL, beside the
SD-JWT VC (WP 2.2) and Data Integrity selective-disclosure (DI-SD) paths.

The officer's reader requests {age_over_18, driving_privileges}; portrait is
not requested and must not be released. The same synthetic licence (same
claims, same disclosed pair) is issued in all three formats. Offline, single
process; engagement and transport are simulated (no BLE/NFC). Prints JSON to
stdout; writes no result file (numbers go to
docs/research-expansion/results/P3.3.md as proposed register #84).

    python3 2_w3c-ssi-layer/mdoc/bench_mdoc.py --n 100
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import statistics
import sys
import time
from typing import Any, Dict

HERE = os.path.dirname(os.path.abspath(__file__))
VC_DIR = os.path.join(os.path.dirname(HERE), "verifiable-credentials")
sys.path.insert(0, HERE)
sys.path.insert(0, VC_DIR)

import cbor2  # noqa: E402

import mdoc  # noqa: E402
from mdoc import MDL_DOCTYPE, MDL_NS, MdocHolder, MdocIssuer, MdocVerifier, ReaderSession, full_date  # noqa: E402

REQUEST = ["age_over_18", "driving_privileges"]
PORTRAIT_BYTES = 4096  # synthetic placeholder size; a real mDL portrait JPEG is typically several kB


def synthetic_portrait() -> bytes:
    """Deterministic, clearly synthetic bytes standing in for a JPEG portrait."""
    out, seed = b"", b"SYNTHETIC-PORTRAIT"
    while len(out) < PORTRAIT_BYTES:
        seed = hashlib.sha256(seed).digest()
        out += seed
    return out[:PORTRAIT_BYTES]


def licence_elements() -> Dict[str, Any]:
    """Synthetic BC-style licence, mDL data elements (ISO 18013-5 7.2.1; age_over_NN per AAMVA S13)."""
    return {
        "family_name": "Example", "given_name": "Alex",
        "birth_date": full_date(dt.date(1995, 6, 1)),
        "issue_date": full_date(dt.date(2025, 1, 15)), "expiry_date": full_date(dt.date(2030, 1, 15)),
        "issuing_country": "CA", "issuing_authority": "CVIN test licensing authority",
        "document_number": "TEST-0000001",
        "portrait": synthetic_portrait(),
        "driving_privileges": [{"vehicle_category_code": "B",
                                "issue_date": full_date(dt.date(2025, 1, 15)),
                                "expiry_date": full_date(dt.date(2030, 1, 15))}],
        "un_distinguishing_sign": "CDN",
        "age_over_18": True, "age_over_21": True,
    }


def _json_value(v: Any) -> Any:
    """The same claim set for the JSON formats: dates as ISO strings, bytes as base64url."""
    import base64
    if isinstance(v, cbor2.CBORTag) and v.tag == 1004:
        return v.value
    if isinstance(v, bytes):
        return base64.urlsafe_b64encode(v).rstrip(b"=").decode()
    if isinstance(v, list):
        return [_json_value(x) for x in v]
    if isinstance(v, dict):
        return {k: _json_value(x) for k, x in v.items()}
    return v


class Roadside:
    """IACA + document signer + issuer; one holder; one officer's reader."""

    def __init__(self):
        self.iaca_key, self.iaca_cert = mdoc.make_iaca()
        self.ds_key, self.ds_cert = mdoc.make_document_signer(self.iaca_key, self.iaca_cert)
        self.issuer = MdocIssuer(self.ds_key, self.ds_cert)
        self.holder = MdocHolder()
        self.verifier = MdocVerifier([self.iaca_cert])

    def issue(self) -> Dict[str, Any]:
        signed = self.issuer.issue({MDL_NS: licence_elements()}, self.holder.device_key.public_key())
        self.holder.store(MDL_DOCTYPE, signed)
        return signed

    def check(self, mode: str = "signature"):
        """One stop: engagement (QR) -> request -> response -> verify. Returns (request, response, session, result)."""
        session = ReaderSession(self.holder.device_engagement())
        request = session.items_request({MDL_NS: {k: False for k in REQUEST}})
        response = self.holder.respond(request, session.session_transcript, mode=mode,
                                       e_reader_pub=session.e_reader_key.public_key())
        result = self.verifier.verify(response, request, session.session_transcript,
                                      e_reader_key=session.e_reader_key)
        return request, response, session, result


def run(n: int = 100) -> Dict[str, Any]:
    from eth_account import Account
    from sd_jwt import SdJwtHolder, SdJwtIssuer, SdJwtVerifier
    from vc_holder import HolderWallet
    from vc_issuer import CredentialIssuer
    from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry

    def med(xs):
        return round(statistics.median(xs), 3)

    # ---- mdoc
    rs = Roadside()
    md = {"issue": [], "present": [], "verify": [], "verify_mac": []}
    for _ in range(n):
        t = time.perf_counter()
        issued = rs.issue()
        md["issue"].append((time.perf_counter() - t) * 1e3)
        session = ReaderSession(rs.holder.device_engagement())
        request = session.items_request({MDL_NS: {k: False for k in REQUEST}})
        t = time.perf_counter()
        response = rs.holder.respond(request, session.session_transcript)
        md["present"].append((time.perf_counter() - t) * 1e3)
        t = time.perf_counter()
        result = rs.verifier.verify(response, request, session.session_transcript)
        md["verify"].append((time.perf_counter() - t) * 1e3)
        assert sorted(result[MDL_NS]) == sorted(REQUEST)
        resp_mac = rs.holder.respond(request, session.session_transcript, mode="mac",
                                     e_reader_pub=session.e_reader_key.public_key())
        t = time.perf_counter()
        rs.verifier.verify(resp_mac, request, session.session_transcript, e_reader_key=session.e_reader_key)
        md["verify_mac"].append((time.perf_counter() - t) * 1e3)
    ds_der_len = len(rs.issuer.ds_der)

    # ---- the same licence as JSON claims for the VC paths
    claims = {k: _json_value(v) for k, v in licence_elements().items()}
    chain = "0x7a69"
    dmv = Account.create()
    dmv_did = f"did:ethr:{chain}:{dmv.address}"
    driver = Account.create()
    driver_did = f"did:ethr:{chain}:{driver.address}"
    aud = "officer-reader-001"

    # SD-JWT VC (ES256K, did:ethr issuer)
    sj_issuer = SdJwtIssuer(dmv.key, dmv_did)
    sj_holder = SdJwtHolder(driver.key)
    sj_verifier = SdJwtVerifier(trusted_issuers=[dmv_did])
    sj = {"issue": [], "present": [], "verify": []}
    for i in range(n):
        t = time.perf_counter()
        cred = sj_issuer.issue("urn:cvin:vct:DriverLicence:1", claims, sd_claims=list(claims),
                               holder_jwk=sj_holder.jwk, sub=driver_did)
        sj["issue"].append((time.perf_counter() - t) * 1e3)
        nonce = f"n-{i}-{os.urandom(8).hex()}"
        t = time.perf_counter()
        pres = sj_holder.present(cred, REQUEST, aud=aud, nonce=nonce)
        sj["present"].append((time.perf_counter() - t) * 1e3)
        t = time.perf_counter()
        payload = sj_verifier.verify(pres, aud=aud, nonce=nonce)
        sj["verify"].append((time.perf_counter() - t) * 1e3)
        assert payload["age_over_18"] is True and "portrait" not in payload

    # DI-SD (existing path, unchanged)
    di_issuer = CredentialIssuer.with_ethr_did(private_key=dmv.key, chain_id=chain)
    wallet = HolderWallet(driver_did, private_key=driver.key)
    tir = TrustedIssuerRegistry()
    tir.register(di_issuer.issuer_did, di_issuer.address)
    nonces = NonceStore(ttl_s=60)
    di_verifier = CredentialVerifier(revocation_registry=[di_issuer.revocation_registry],
                                     trusted_issuers=tir, nonce_store=nonces)
    di = {"issue": [], "present": [], "verify": []}
    for _ in range(n):
        t = time.perf_counter()
        env = di_issuer.issue_credential("DriverLicenceCredential", driver_did, claims, validity_days=365,
                                         selective_disclosure=True, enforce_schema=False)
        di["issue"].append((time.perf_counter() - t) * 1e3)
        cid = wallet.store_credential(env)
        ch = nonces.issue()
        t = time.perf_counter()
        vp = wallet.create_presentation([cid], ch, aud, disclose_claims={cid: REQUEST})
        di["present"].append((time.perf_counter() - t) * 1e3)
        t = time.perf_counter()
        ok, report = di_verifier.verify_presentation(vp, ch, aud)
        di["verify"].append((time.perf_counter() - t) * 1e3)
        assert ok, report
    compact = lambda o: len(json.dumps(o, separators=(",", ":")).encode())  # noqa: E731

    return {
        "condition": f"offline, single process, {platform.python_implementation()} {platform.python_version()}, "
                     f"{platform.machine()}; median of n={n}; host-dependent; transport simulated (no BLE/NFC)",
        "request": REQUEST, "elements_issued": len(licence_elements()),
        "portrait_bytes": PORTRAIT_BYTES,
        "mdoc": {
            "issued_bytes": len(cbor2.dumps(issued)), "ds_cert_bytes_in_x5chain": ds_der_len,
            "request_bytes": len(cbor2.dumps(request)),
            "response_bytes": len(cbor2.dumps(response)),
            "response_bytes_mac": len(cbor2.dumps(resp_mac)),
            "issue_ms": med(md["issue"]), "present_ms": med(md["present"]),
            "verify_ms": med(md["verify"]), "verify_ms_mac": med(md["verify_mac"]),
            "learned": sorted(result[MDL_NS]),
        },
        "sd_jwt": {"issued_bytes": len(cred.encode()), "response_bytes": len(pres.encode()),
                   "issue_ms": med(sj["issue"]), "present_ms": med(sj["present"]), "verify_ms": med(sj["verify"])},
        "di_sd": {"issued_bytes": compact(env), "response_bytes": compact(vp),
                  "issue_ms": med(di["issue"]), "present_ms": med(di["present"]), "verify_ms": med(di["verify"]),
                  "learned": sorted(vp["verifiableCredential"][0]["disclosedClaims"])},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    print(json.dumps(run(ap.parse_args(argv).n), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
