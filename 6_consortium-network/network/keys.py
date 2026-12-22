"""Deterministic TEST keys for the reference network.

Every node key is sha256(key_seed + "/" + node name). Anyone can recompute them: that is the point. A committed
genesis needs fixed validator addresses, and a private key file in the repository would look like a secret
without being one. Never reuse this scheme for a network that carries anything real.
"""
import hashlib
import json
from pathlib import Path

from eth_keys import keys

SPEC_PATH = Path(__file__).resolve().parent / "spec.json"


def load_spec() -> dict:
    return json.loads(SPEC_PATH.read_text())


def node_key(spec: dict, name: str) -> keys.PrivateKey:
    return keys.PrivateKey(hashlib.sha256(f"{spec['key_seed']}/{name}".encode()).digest())


def node_address(spec: dict, name: str) -> str:
    return node_key(spec, name).public_key.to_checksum_address()


def enode(spec: dict, node: dict) -> str:
    pub = node_key(spec, node["name"]).public_key.to_bytes().hex()
    return f"enode://{pub}@{spec['host']}:{node['p2p_port']}"


def validators(spec: dict) -> list:
    """Validator addresses, lower-case, in ascending order (the order the client's own generator uses)."""
    return sorted(node_address(spec, n["name"]).lower() for n in spec["nodes"] if n["role"] == "validator")
