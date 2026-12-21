#!/usr/bin/env python3
"""
did:ethr resolution of the keccak256-keyed names the CVIN contracts write.

CVINVehicleDIDRegistry (delegate types, service names) and the MOBI registries (the vehicle key attribute) key
ERC-1056 names by keccak256 instead of the padded ASCII the did:ethr method uses
(docs/smart-contracts/01-erc1056-did-registry.md, 02-mobi-vid.md). These tests write such names to a deployed
EthereumDIDRegistry and check both behaviours:
  - default: the resolver behaves like a stock did:ethr resolver and drops them (the interop gap, made visible);
  - decode_cvin_hashed_names=True: they resolve to the standard verification methods and services.

Runs against the Hardhat node started by conftest.py, like test_did_resolver_onchain_ethr.py.
"""

import base64
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from web3 import Web3  # noqa: E402

from did_resolver import CVIN_HASHED_NAMES_SOURCE, DIDResolver  # noqa: E402
from resolver_chain_helpers import ERC1056_ARTIFACT, deploy, node_url, send, web3_for  # noqa: E402

CHAIN = "0x7a69"


def h(text: str) -> bytes:
    """The CVIN contracts' name encoding: keccak256 of the ASCII name."""
    return bytes(Web3.keccak(text=text))


def did_of(address: str) -> str:
    return f"did:ethr:{CHAIN}:{address}"


@pytest.fixture(scope="module")
def chain():
    url = node_url()
    w3 = web3_for(url)
    registry = deploy(w3, ERC1056_ARTIFACT, w3.eth.accounts[0])
    return url, w3, registry


@pytest.fixture(scope="module")
def hashed_identity(chain):
    """One identity with a hashed sigAuth delegate, a hashed MOBI-style key and a hashed service."""
    _, w3, registry = chain
    identity, delegate = w3.eth.accounts[15], w3.eth.accounts[16]
    key = bytes.fromhex("03" + "22" * 32)
    send(w3, registry.functions.addDelegate(identity, h("sigAuth"), delegate, 3600), identity)
    send(w3, registry.functions.setAttribute(
        identity, h("did/pub/secp256k1/veriKey/base64"), key, 3600), identity)
    send(w3, registry.functions.setAttribute(
        identity, h("did/svc/MessagingService"), b"https://msg.example.com/cvin", 3600), identity)
    return identity, delegate, key


def resolve_doc(resolver, did):
    out = resolver.resolve(did).to_dict()
    assert "error" not in out["didResolutionMetadata"], out
    return out["didDocument"]


def test_mapping_covers_the_contract_names():
    # every source name fits bytes32 as ASCII, so the contracts could also write it the did:ethr way
    assert all(len(src.encode("ascii")) <= 32 for src in CVIN_HASHED_NAMES_SOURCE)
    assert CVIN_HASHED_NAMES_SOURCE["did/pub/secp256k1/veriKey/base64"] == "did/pub/Secp256k1/veriKey/base64"


def test_default_resolver_drops_hashed_names_like_a_stock_resolver(chain, hashed_identity):
    url, _, registry = chain
    identity, _, _ = hashed_identity
    doc = resolve_doc(DIDResolver(rpc_url=url, ethr_registry=registry.address), did_of(identity))
    assert [v["id"] for v in doc["verificationMethod"]] == [f"{did_of(identity)}#controller"]
    assert doc.get("service", []) == []


def test_opt_in_resolver_reads_hashed_delegate_key_and_service(chain, hashed_identity):
    url, _, registry = chain
    identity, delegate, key = hashed_identity
    did = did_of(identity)
    doc = resolve_doc(DIDResolver(rpc_url=url, ethr_registry=registry.address,
                                  decode_cvin_hashed_names=True), did)
    vms = {v["id"]: v for v in doc["verificationMethod"]}
    # sigAuth delegate: recovery method, in authentication and assertionMethod
    assert vms[f"{did}#delegate-1"]["blockchainAccountId"] == f"eip155:31337:{delegate}"
    assert f"{did}#delegate-1" in doc["authentication"]
    # MOBI-style key: lower-case algorithm normalised, so it gets the standard type
    assert vms[f"{did}#delegate-2"] == {
        "id": f"{did}#delegate-2", "type": "EcdsaSecp256k1VerificationKey2019", "controller": did,
        "publicKeyBase64": base64.b64encode(key).decode("ascii")}
    assert f"{did}#delegate-2" in doc["assertionMethod"]
    assert doc["service"] == [{"id": f"{did}#service-1", "type": "MessagingService",
                               "serviceEndpoint": "https://msg.example.com/cvin"}]


def test_ascii_names_resolve_the_same_with_the_flag(chain):
    """The flag only adds names; a spec-encoded name resolves identically either way."""
    url, w3, registry = chain
    identity = w3.eth.accounts[17]
    send(w3, registry.functions.setAttribute(
        identity, b"did/svc/HubService".ljust(32, b"\0"), b"https://hubs.example.com", 3600), identity)
    off = resolve_doc(DIDResolver(rpc_url=url, ethr_registry=registry.address), did_of(identity))
    on = resolve_doc(DIDResolver(rpc_url=url, ethr_registry=registry.address,
                                 decode_cvin_hashed_names=True), did_of(identity))
    assert off == on
