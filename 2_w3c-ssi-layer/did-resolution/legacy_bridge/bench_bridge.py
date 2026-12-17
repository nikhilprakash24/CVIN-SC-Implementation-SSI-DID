#!/usr/bin/env python3
"""
Micro-benchmark for WP 1.2 (proposed register #69): bridge-credential issue
and verify time, trust-path length and VC size. Prints JSON to stdout; it
writes no result file (numbers are quoted in
docs/research-expansion/results/P1.2.md with their condition).

Run:  python3 2_w3c-ssi-layer/did-resolution/legacy_bridge/bench_bridge.py [N]
"""

import json
import os
import platform
import statistics
import sys
import time

_DR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _DR)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(_DR)),
                                "cv2x-testbed"))

from cryptography import x509  # noqa: E402
from cryptography.hazmat.primitives import hashes  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import ec  # noqa: E402
from cryptography.x509.oid import NameOID  # noqa: E402

from identity.standard.pki_identity import VehiclePKI_CA  # noqa: E402
from legacy_bridge import (ca_fingerprint, issue_bridge_credential,  # noqa
                           make_bridge_signer, verify_bridge_credential)


def main(n: int = 30) -> dict:
    ca = VehiclePKI_CA("CVIN-Legacy-CA")
    key = ec.generate_private_key(ec.SECP256R1())
    csr = x509.CertificateSigningRequestBuilder().subject_name(x509.Name(
        [x509.NameAttribute(NameOID.COMMON_NAME, "VIN-BENCH")])
    ).sign(key, hashes.SHA256())
    cert = ca.issue_enrollment_certificate(csr)
    signer = make_bridge_signer(ca)
    anchors = {ca_fingerprint(ca.ca_certificate)}
    did = "did:ethr:0x7a69:0x" + "12" * 20
    issue_ms, verify_ms, verify_cert_ms = [], [], []
    for _ in range(3):                                   # warm-up
        verify_bridge_credential(issue_bridge_credential(
            ca, cert, did, signer=signer), trusted_ca_fingerprints=anchors)
    for _ in range(n):
        t = time.perf_counter()
        vc = issue_bridge_credential(ca, cert, did, signer=signer)
        issue_ms.append((time.perf_counter() - t) * 1e3)
        t = time.perf_counter()
        r = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                     crl=ca.get_crl())
        verify_ms.append((time.perf_counter() - t) * 1e3)
        assert r.valid
        t = time.perf_counter()
        r2 = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                      crl=ca.get_crl(), legacy_cert=cert)
        verify_cert_ms.append((time.perf_counter() - t) * 1e3)
        assert r2.valid
    return {
        "n": n,
        "issue_ms_median": round(statistics.median(issue_ms), 3),
        "verify_ms_median": round(statistics.median(verify_ms), 3),
        "verify_with_cert_ms_median": round(statistics.median(verify_cert_ms), 3),
        "trust_path_length": r.trust_path_length,
        "trust_path_length_with_cert": r2.trust_path_length,
        "vc_bytes_compact_json": len(json.dumps(vc, separators=(",", ":"))),
        "python": platform.python_version(),
        "machine": platform.machine(),
    }


if __name__ == "__main__":
    print(json.dumps(main(int(sys.argv[1]) if len(sys.argv) > 1 else 30),
                     indent=2))
