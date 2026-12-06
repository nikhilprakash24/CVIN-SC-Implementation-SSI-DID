#!/usr/bin/env python3
"""
WP 3.4 (P10): round trips and end-to-end latency of the OpenID4VCI and OpenID4VP
flows over loopback HTTP (127.0.0.1, plain HTTP, one process, server threads).
Prints JSON; writes no file.

  python3 2_w3c-ssi-layer/oid4vc/bench_oid4vc.py --n 50
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from eth_account import Account  # noqa: E402

import oid4vc_scenario as S  # noqa: E402
from oid4vc_wallet import Wallet  # noqa: E402


def _stats(xs):
    xs = sorted(xs)
    return {"median_ms": round(statistics.median(xs), 2),
            "p10_ms": round(xs[int(0.1 * (len(xs) - 1))], 2),
            "p90_ms": round(xs[int(0.9 * (len(xs) - 1))], 2), "n": len(xs)}


def run(n: int = 50, warmup: int = 3):
    issuer, gate = S.make_issuer().start(), S.make_gate().start()
    out = {"condition": {"n": n, "warmup": warmup, "transport": "HTTP/1.1 over 127.0.0.1, no TLS",
                         "python": platform.python_version(), "machine": platform.machine(),
                         "sig": "ES256K (libsecp256k1 via coincurve)"}}
    try:
        cases = {}
        # ---- OID4VCI: offer by value (5 RT) and by reference + tx_code (6 RT)
        for name, by_ref, tx in (("vci_offer_by_value", False, None), ("vci_offer_by_ref_tx_code", True, "4821")):
            times, rts, size = [], set(), 0
            for i in range(n + warmup):
                w = Wallet(Account.create().key)
                offer = issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims(), tx_code=tx)
                arg = issuer.offer_uri(offer) if by_ref else offer
                t0 = time.perf_counter()
                cred = w.receive(arg, tx_code=tx)
                dt = (time.perf_counter() - t0) * 1000
                if i >= warmup:
                    times.append(dt)
                    rts.add(w.http.round_trips)
                    size = len(cred)
            cases[name] = {**_stats(times), "round_trips": sorted(rts), "credential_bytes": size}
        # ---- OID4VP: 2 request styles x 2 response modes; same holder, fresh request each run
        w = Wallet(Account.create().key)
        w.receive(issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims()))
        w.receive(issuer.create_offer(S.LICENCE_CFG, S.licence_claims()))
        for by_ref in (False, True):
            for mode in ("direct_post", "direct_post.jwt"):
                for lic in (False, True):
                    times, rts = [], set()
                    for i in range(n + warmup):
                        url = gate.create_request(S.gate_dcql(lic), by_reference=by_ref, response_mode=mode)
                        w.http.round_trips = 0
                        t0 = time.perf_counter()
                        res = w.present(url)
                        dt = (time.perf_counter() - t0) * 1000
                        assert res["verified"] is True
                        if i >= warmup:
                            times.append(dt)
                            rts.add(w.http.round_trips)
                    key = f"vp_{'request_uri_signed' if by_ref else 'by_value'}_{mode}" + ("_2creds" if lic else "")
                    cases[key] = {**_stats(times), "round_trips": sorted(rts),
                                  "url_bytes": len(url)}
        out["cases"] = cases
    finally:
        issuer.stop()
        gate.stop()
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.n), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
