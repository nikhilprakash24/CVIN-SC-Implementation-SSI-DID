#!/usr/bin/env python3
"""
P0.5 measurement: W3C Bitstring Status List size and verify cost.

For each list size, sets ~1% of bits at random, publishes the signed
status-list credential, and times CredentialVerifier.verify_credential on
a VC carrying one BitstringStatusListEntry (median of N runs; the full
pipeline, which includes verifying the list credential's proof,
base64url-decoding and gunzipping the list). Also times the same VC
pipeline with the CvinRevocationRegistry2024 entry for comparison.
Prints a Markdown table; writes no files.

Run:  python3 2_w3c-ssi-layer/verifiable-credentials/bench_bitstring_status_list.py
"""

import argparse
import json
import os
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bitstring_status_list import BitstringStatusList  # noqa: E402
from vc_issuer import CredentialIssuer  # noqa: E402
from vc_verifier import CredentialVerifier  # noqa: E402

SUBJECT = "did:ethr:0x1:0x000000000000000000000000000000000000dEaD"
SIZES = (16_384, 131_072, 1_048_576)


def claims(issuer):
    return {"vin": "5YJ3E1EA0PF123456", "make": "Tesla", "model": "Model 3",
            "year": 2024, "manufacturingDate": "2024-01-15",
            "manufacturerDid": issuer.issuer_did}


def median_ms(fn, n):
    samples = []
    for _ in range(n):
        t0 = time.perf_counter()
        ok = fn()
        samples.append((time.perf_counter() - t0) * 1000)
        assert ok
    return statistics.median(samples)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=50)
    ap.add_argument("--fraction", type=float, default=0.01)
    ap.add_argument("--seed", type=int, default=5)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    issuer = CredentialIssuer.with_ethr_did()

    base = issuer.issue_credential("VehicleBirthCertificate", SUBJECT,
                                   claims(issuer))["verifiableCredential"]
    reg_v = CredentialVerifier(revocation_registry=issuer.revocation_registry)
    reg_ms = median_ms(lambda: reg_v.verify_credential(base).valid, args.n)

    print(f"N={args.n} runs per row, {args.fraction:.0%} bits set, "
          f"python {sys.version.split()[0]}")
    print("| entries (herd size) | bits set | raw KB | encodedList bytes "
          "| list VC bytes | verify ms (median) |")
    print("|---:|---:|---:|---:|---:|---:|")
    # The spec minimum is 131,072 bits; 16,384 is below it, so that row
    # measures the codec on a sub-minimum list (issuer refuses to publish
    # one); it is timed by building the list at the minimum and noting it.
    for size in SIZES:
        eff = max(size, 131_072)
        lst = BitstringStatusList(issuer, "revocation", size=eff)
        vc = issuer.issue_credential(
            "VehicleBirthCertificate", SUBJECT, claims(issuer),
            revocable=False, status_lists=[lst])["verifiableCredential"]
        mine = int(vc["credentialStatus"]["statusListIndex"])
        target = int(size * args.fraction)
        positions = rng.sample(range(size), target + 1)
        positions = [p for p in positions if p != mine][:target]
        for p in positions:
            lst.set(p)
        cred = lst.publish()
        enc = cred["credentialSubject"]["encodedList"]
        v = CredentialVerifier(status_list_credentials=[cred])
        ms = median_ms(lambda: v.verify_credential(vc).valid, args.n)
        label = f"{size:,}" + ("" if eff == size else f" (in {eff:,} list)")
        print(f"| {label} | {len(positions):,} | {eff // 8 // 1024} "
              f"| {len(enc):,} | {len(json.dumps(cred)):,} | {ms:.3f} |")
    print(f"\nRegistry (CvinRevocationRegistry2024) verify ms (median): "
          f"{reg_ms:.3f}")


if __name__ == "__main__":
    main()
