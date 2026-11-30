#!/usr/bin/env python3
"""
OPTIONAL live fetch from the NHTSA vPIC API (SOURCES S49). Never imported by tests;
the oracle and its tests read only the synthetic fixtures in ../fixtures.

    python3 cv2x-testbed/oracle/scripts/live_vpic_fetch.py <VIN> [--year 2019]

Prints the DecodeVinValues JSON and the decodedHash an oracle node would attest.
Endpoint: https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/<VIN>?format=json[&modelyear=Y]
"""

import argparse
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from oracle.network import decoded_hash  # noqa: E402

BASE = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vin")
    ap.add_argument("--year")
    a = ap.parse_args()
    url = BASE + a.vin + "?format=json" + (f"&modelyear={a.year}" if a.year else "")
    with urllib.request.urlopen(url, timeout=20) as r:
        data = json.load(r)
    print(json.dumps(data, indent=1))
    res = data["Results"][0]
    print("ErrorCode:", res.get("ErrorCode"))
    print("decodedHash:", "0x" + decoded_hash(res.get("Make", ""), res.get("Model", ""), res.get("ModelYear", "")).hex())


if __name__ == "__main__":
    main()
