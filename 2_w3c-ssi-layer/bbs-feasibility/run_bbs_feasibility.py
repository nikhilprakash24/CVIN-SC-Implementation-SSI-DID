#!/usr/bin/env python3
"""WP 2.3 (P4) BBS feasibility: Python side of the subprocess bridge.

Builds a VehicleBirthCertificate claim set, validates it with the existing schema
module (imported, not modified), and hands it to bbs_feasibility.mjs (Node,
@digitalbazaar/bbs-signatures, BLS12-381-SHA-256). Prints the JSON report.
Exit code is the driver's: 0 only if every computed check holds.

Manual run only (needs `npm ci` in this directory); not part of the default CI path:
    (cd 2_w3c-ssi-layer/bbs-feasibility && npm ci)
    python3 2_w3c-ssi-layer/bbs-feasibility/run_bbs_feasibility.py --n 30
"""
import argparse
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "verifiable-credentials"))
from vc_schemas import validate_claims  # noqa: E402

CLAIMS = {  # synthetic; same example as vc_schemas.py demo plus the optional fields
    "vin": "5YJ3E1EA0PF123456",
    "make": "Tesla",
    "model": "Model 3",
    "year": 2024,
    "manufacturingDate": "2024-01-15",
    "manufacturerDid": "did:mobi:manufacturer:tesla",
    "plantCode": "FRE",
    "engineType": "BEV",
    "bodyType": "sedan",
    "color": "white",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    ok, errs = validate_claims("VehicleBirthCertificate", CLAIMS)
    if not ok:
        print("claims invalid:", errs, file=sys.stderr)
        return 3
    proc = subprocess.run(
        ["node", str(HERE / "bbs_feasibility.mjs")],
        input=json.dumps({"claims": CLAIMS, "n": args.n}),
        capture_output=True, text=True, cwd=HERE,
    )
    sys.stdout.write(proc.stdout)
    sys.stderr.write(proc.stderr)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
