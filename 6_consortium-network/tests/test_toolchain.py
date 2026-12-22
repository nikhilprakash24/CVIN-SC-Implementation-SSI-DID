"""S0 gate: the client is the pinned one, and the fetch script refuses a wrong checksum."""
import hashlib
import subprocess
import sys

import pytest

import fetch


def test_running_client_is_the_pinned_version():
    p = fetch.paths()
    assert f"/v{fetch.VERSIONS['besu']['version']}/" in fetch.besu_version(p)


def test_both_pins_are_full_sha256_values():
    for name in ("besu", "jre"):
        assert len(fetch.VERSIONS[name]["sha256"]) == 64
        int(fetch.VERSIONS[name]["sha256"], 16)


def test_verify_refuses_a_wrong_checksum(tmp_path):
    """The probe for the guard: a file whose hash is not the pinned one must be refused."""
    f = tmp_path / "archive.tar.gz"
    f.write_bytes(b"not the client")
    with pytest.raises(fetch.ChecksumMismatch):
        fetch.verify(f, fetch.VERSIONS["besu"]["sha256"])
    fetch.verify(f, hashlib.sha256(b"not the client").hexdigest())  # and accepts the right one


def test_obtain_deletes_a_tampered_archive(tmp_path, monkeypatch):
    """A cached archive with the right name and the wrong bytes is refused and removed, not unpacked."""
    monkeypatch.setattr(fetch, "STORE", tmp_path)
    entry = dict(fetch.VERSIONS["besu"])
    bad = tmp_path / fetch.archive_name(entry)
    bad.write_bytes(b"tampered")
    with pytest.raises(fetch.ChecksumMismatch):
        fetch.obtain(entry, download=False)
    assert not bad.exists()


def test_check_mode_passes_on_the_fetched_toolchain():
    out = subprocess.run([sys.executable, fetch.__file__, "--check"], capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, out.stdout + out.stderr
