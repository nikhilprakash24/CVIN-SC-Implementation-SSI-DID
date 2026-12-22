#!/usr/bin/env python3
"""Fetch the pinned Besu client and Java runtime, and refuse anything whose checksum differs.

    python3 6_consortium-network/toolchain/fetch.py            # download (if absent), verify, unpack
    python3 6_consortium-network/toolchain/fetch.py --check    # verify what is already there; download nothing
    python3 6_consortium-network/toolchain/fetch.py --paths    # print BESU=... and JAVA_HOME=... lines

Archives and unpacked trees live in 6_consortium-network/.toolchain/, which is not tracked. The versions and
their SHA-256 values are in versions.json beside this file. Only linux-x64 is pinned for the runtime; on another
platform, install Java of the major version versions.json names and set CVIN_JAVA_HOME.

An archive already on disk can be supplied with CVIN_TOOLCHAIN_CACHE=<dir> (file names as in the URLs); it is
verified exactly like a download.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STORE = ROOT / ".toolchain"
VERSIONS = json.loads((HERE / "versions.json").read_text())


class ChecksumMismatch(Exception):
    pass


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify(path: Path, expected: str) -> None:
    """Raise ChecksumMismatch unless the file's SHA-256 is the pinned one."""
    actual = sha256_of(path)
    if actual != expected.lower():
        raise ChecksumMismatch(f"{path.name}: sha256 {actual} is not the pinned {expected}")


def archive_name(entry: dict) -> str:
    return urllib.parse.unquote(entry["url"].rsplit("/", 1)[1])


def obtain(entry: dict, download: bool = True) -> Path:
    """Return the verified archive for one versions.json entry, downloading it if allowed and absent."""
    STORE.mkdir(exist_ok=True)
    target = STORE / archive_name(entry)
    if not target.exists():
        cache = os.environ.get("CVIN_TOOLCHAIN_CACHE")
        cached = Path(cache) / target.name if cache else None
        if cached and cached.exists():
            shutil.copyfile(cached, target)
        elif download:
            tmp = target.with_suffix(target.suffix + ".part")
            with urllib.request.urlopen(entry["url"], timeout=600) as r, open(tmp, "wb") as f:
                shutil.copyfileobj(r, f)
            tmp.replace(target)
        else:
            raise FileNotFoundError(f"{target} is absent and --check downloads nothing")
    try:
        verify(target, entry["sha256"])
    except ChecksumMismatch:
        target.unlink()  # never leave an unverified archive where a later run would trust it
        raise
    return target


def unpack(entry: dict, archive: Path) -> Path:
    out = STORE / entry["unpacks_to"]
    if not out.exists():
        with tarfile.open(archive) as t:
            t.extractall(STORE, filter="data")
    if not out.exists():
        raise RuntimeError(f"{archive.name} did not unpack to {entry['unpacks_to']}")
    return out


def paths(download: bool = True) -> dict:
    """Return {'besu': <bin/besu>, 'java_home': <dir>}, fetching and verifying as needed."""
    besu = unpack(VERSIONS["besu"], obtain(VERSIONS["besu"], download)) / "bin" / "besu"
    java_home = os.environ.get("CVIN_JAVA_HOME")
    if not java_home:
        java_home = str(unpack(VERSIONS["jre"], obtain(VERSIONS["jre"], download)))
    return {"besu": str(besu), "java_home": java_home}


def besu_env(p: dict) -> dict:
    env = dict(os.environ)
    env["JAVA_HOME"] = p["java_home"]
    return env


def besu_version(p: dict) -> str:
    out = subprocess.run([p["besu"], "--version"], env=besu_env(p), capture_output=True, text=True, timeout=120)
    lines = [l for l in out.stdout.splitlines() if l.startswith("besu/")]
    if not lines:
        raise RuntimeError(f"besu --version gave no version line: {out.stdout[-300:]} {out.stderr[-300:]}")
    return lines[0]


def main(argv):
    download = "--check" not in argv
    try:
        p = paths(download)
    except ChecksumMismatch as e:
        print(f"TOOLCHAIN FAIL: {e}")
        return 1
    if "--paths" in argv:
        print(f"BESU={p['besu']}\nJAVA_HOME={p['java_home']}")
        return 0
    v = besu_version(p)
    want = VERSIONS["besu"]["version"]
    if f"/v{want}/" not in v:
        print(f"TOOLCHAIN FAIL: running client reports {v}, pinned is {want}")
        return 1
    print(f"toolchain ok: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
