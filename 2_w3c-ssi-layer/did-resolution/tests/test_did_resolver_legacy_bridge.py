#!/usr/bin/env python3
"""
WP 1.2 (IDEAS.md P13): legacy bridge. did:web over an in-memory web map,
did:x509 (draft-birkholz-did-x509-03 shape) anchored on the testbed
VehiclePKI_CA, and the X.509 -> VC bridge credential.

Every negative cell asserts a computed verdict and its failure code.

Run:  python3 -m pytest 2_w3c-ssi-layer/did-resolution/tests/test_did_resolver_legacy_bridge.py -q
"""

import copy
import os
import sys
from datetime import datetime, timedelta, timezone

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

_DR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ROOT = os.path.dirname(os.path.dirname(_DR))
sys.path.insert(0, _DR)
sys.path.insert(0, os.path.join(_ROOT, "cv2x-testbed"))

from identity.standard.pki_identity import VehiclePKI_CA  # noqa: E402
from legacy_bridge import (LegacyBridgeResolver, WebDIDRegistry,  # noqa: E402
                           X509DIDError, build_did_x509, ca_fingerprint,
                           issue_bridge_credential, make_bridge_signer,
                           resolve_did_x509, verify_bridge_credential,
                           web_did_to_url)

VEHICLE_DID = "did:ethr:0x7a69:0x1234567890abcdef1234567890abcdef12345678"


def _csr(cn, key, san_dns=None):
    b = x509.CertificateSigningRequestBuilder().subject_name(
        x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)]))
    return b.sign(key, hashes.SHA256())


def _cert_with_san(ca, cn, dns, not_after=None):
    key = ec.generate_private_key(ec.SECP256R1())
    now = datetime.now(timezone.utc)
    return x509.CertificateBuilder().subject_name(
        x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    ).issuer_name(ca.ca_certificate.subject).public_key(key.public_key()
    ).serial_number(x509.random_serial_number()
    ).not_valid_before(now - timedelta(minutes=5)
    ).not_valid_after(not_after or now + timedelta(days=30)
    ).add_extension(x509.SubjectAlternativeName([x509.DNSName(dns)]),
                    critical=False
    ).sign(ca.ca_private_key, hashes.SHA256())


@pytest.fixture
def ca():
    return VehiclePKI_CA("CVIN-Legacy-CA")


@pytest.fixture
def vehicle_cert(ca):
    key = ec.generate_private_key(ec.SECP256R1())
    return ca.issue_enrollment_certificate(_csr("VIN-1HGCM82633A004352", key))


@pytest.fixture
def signer(ca):
    return make_bridge_signer(ca)


@pytest.fixture
def anchors(ca):
    return {ca_fingerprint(ca.ca_certificate)}


# -- bridge credential -------------------------------------------------------

def test_valid_bridge_verifies_through_did_x509_chain(ca, vehicle_cert, signer,
                                                      anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                   crl=ca.get_crl(), legacy_cert=vehicle_cert,
                                   expected_vehicle_did=VEHICLE_DID)
    assert res.valid, res
    assert res.serial_number == vehicle_cert.serial_number
    assert vc["issuer"].startswith("did:x509:0:sha256:")
    assert res.trust_path_length == 3


def test_revoked_vehicle_cert_crl_invalidates_bridge(ca, vehicle_cert, signer,
                                                     anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    ca.revoke_certificate(vehicle_cert.serial_number)
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                   crl=ca.get_crl())
    assert not res.valid and res.reason == "revoked"


def test_revoked_bridge_signer_crl_invalidates_bridge(ca, vehicle_cert, signer,
                                                      anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    ca.revoke_certificate(signer[1].serial_number)
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                   crl=ca.get_crl())
    assert not res.valid and res.reason == "revoked"


def test_issuing_for_revoked_cert_is_refused(ca, vehicle_cert, signer):
    ca.revoke_certificate(vehicle_cert.serial_number)
    with pytest.raises(X509DIDError) as exc:
        issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    assert exc.value.code == "revoked"


def test_wrong_ca_fingerprint_untrusted(ca, vehicle_cert, signer):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    other = VehiclePKI_CA("Other-CA")
    res = verify_bridge_credential(
        vc, trusted_ca_fingerprints={ca_fingerprint(other.ca_certificate)})
    assert not res.valid and res.reason == "untrustedCa"


def test_wrong_ca_fingerprint_in_did_fails_resolution(ca, signer):
    other = VehiclePKI_CA("Other-CA")
    did = build_did_x509(other.ca_certificate,
                         subject={"CN": "CVIN-Bridge-Issuer"})
    with pytest.raises(X509DIDError) as exc:
        resolve_did_x509(did, [signer[1], ca.ca_certificate])
    assert exc.value.code == "caFingerprintMismatch"


def test_rogue_ca_chain_with_swapped_issuer_did_rejected(ca, vehicle_cert,
                                                         anchors):
    # Attack: a rogue CA signs a bridge VC but claims the trusted CA's DID.
    rogue = VehiclePKI_CA("CVIN-Legacy-CA")      # same name, other key
    rogue_vehicle = rogue.issue_enrollment_certificate(
        _csr("VIN-X", ec.generate_private_key(ec.SECP256R1())))
    vc = issue_bridge_credential(rogue, rogue_vehicle, VEHICLE_DID)
    good_fp = next(iter(anchors))
    vc["issuer"] = vc["issuer"].replace(
        vc["issuer"].split(":")[4].split("::")[0], good_fp)
    vc["credentialSubject"]["legacyCertificate"]["caFingerprintSha256"] = good_fp
    vc["proof"]["verificationMethod"] = vc["issuer"] + "#key-1"
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors)
    assert not res.valid and res.reason == "caFingerprintMismatch"


def test_leaf_subject_predicate_mismatch(ca, signer):
    did = build_did_x509(ca.ca_certificate, subject={"CN": "Someone-Else"})
    with pytest.raises(X509DIDError) as exc:
        resolve_did_x509(did, [signer[1], ca.ca_certificate])
    assert exc.value.code == "policyMismatch"


def test_bridge_vc_with_mismatched_subject_policy_rejected(ca, vehicle_cert,
                                                           signer, anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    vc["issuer"] = vc["issuer"].replace("CVIN-Bridge-Issuer", "DMV-Signer")
    vc["proof"]["verificationMethod"] = vc["issuer"] + "#key-1"
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors)
    assert not res.valid and res.reason == "policyMismatch"


def test_leaf_san_predicate_match_and_mismatch(ca):
    leaf = _cert_with_san(ca, "dmv-signer", "dmv.example")
    ok = build_did_x509(ca.ca_certificate, san=("dns", "dmv.example"))
    doc = resolve_did_x509(ok, [leaf, ca.ca_certificate])
    assert doc["verificationMethod"][0]["publicKeyJwk"]["crv"] == "P-256"
    bad = build_did_x509(ca.ca_certificate, san=("dns", "evil.example"))
    with pytest.raises(X509DIDError) as exc:
        resolve_did_x509(bad, [leaf, ca.ca_certificate])
    assert exc.value.code == "policyMismatch"


def test_expired_vehicle_cert_bridge_rejected(ca, vehicle_cert, signer,
                                              anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    later = datetime.now(timezone.utc) + timedelta(days=400)
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                   at=later)
    assert not res.valid and res.reason == "expired"


def test_issuing_for_expired_cert_is_refused(ca, signer):
    old = _cert_with_san(ca, "VIN-OLD", "old.example",
                         not_after=datetime.now(timezone.utc) -
                         timedelta(seconds=1))
    with pytest.raises(X509DIDError) as exc:
        issue_bridge_credential(ca, old, VEHICLE_DID, signer=signer)
    assert exc.value.code == "expired"


def test_tampered_bridge_vc_subject_did_rejected(ca, vehicle_cert, signer,
                                                 anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    forged = copy.deepcopy(vc)
    forged["credentialSubject"]["id"] = "did:ethr:0x7a69:0x" + "ab" * 20
    res = verify_bridge_credential(forged, trusted_ca_fingerprints=anchors)
    assert not res.valid and res.reason == "badSignature"


def test_tampered_bridge_vc_serial_rejected(ca, vehicle_cert, signer, anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    vc["credentialSubject"]["legacyCertificate"]["serialNumber"] = "1"
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors)
    assert not res.valid and res.reason == "badSignature"


def test_presented_cert_not_the_bridged_one_rejected(ca, vehicle_cert, signer,
                                                     anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    other = ca.issue_enrollment_certificate(
        _csr("VIN-2", ec.generate_private_key(ec.SECP256R1())))
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                   legacy_cert=other)
    assert not res.valid and res.reason == "certMismatch"


def test_expected_vehicle_did_mismatch_rejected(ca, vehicle_cert, signer,
                                                anchors):
    vc = issue_bridge_credential(ca, vehicle_cert, VEHICLE_DID, signer=signer)
    res = verify_bridge_credential(vc, trusted_ca_fingerprints=anchors,
                                   expected_vehicle_did="did:web:other.example")
    assert not res.valid and res.reason == "subjectMismatch"


def test_cert_from_foreign_ca_cannot_be_bridged(ca, signer):
    other = VehiclePKI_CA("Other-CA")
    foreign = other.issue_enrollment_certificate(
        _csr("VIN-F", ec.generate_private_key(ec.SECP256R1())))
    with pytest.raises(X509DIDError) as exc:
        issue_bridge_credential(ca, foreign, VEHICLE_DID, signer=signer)
    assert exc.value.code == "invalidChain"


# -- did:web -----------------------------------------------------------------

def test_did_web_url_transform():
    assert web_did_to_url("did:web:dmv.example") == \
        "https://dmv.example/.well-known/did.json"
    assert web_did_to_url("did:web:dmv.example%3A8443:issuers:bc") == \
        "https://dmv.example:8443/issuers/bc/did.json"


def test_did_web_resolution_from_in_memory_map():
    web = WebDIDRegistry()
    did = "did:web:dmv.example:issuers:bc"
    web.publish(did, {"@context": ["https://www.w3.org/ns/did/v1"], "id": did,
                      "verificationMethod": [{
                          "id": did + "#k1", "type": "JsonWebKey2020",
                          "controller": did,
                          "publicKeyJwk": {"kty": "EC", "crv": "P-256",
                                           "x": "AA", "y": "AA"}}],
                      "assertionMethod": [did + "#k1"]})
    res = LegacyBridgeResolver(web=web).resolve(did)
    assert res.didResolutionMetadata.error is None
    assert res.didDocument.id == did
    assert res.didResolutionMetadata.cvinResolutionMode == "in-memory-web"


def test_did_web_not_found_returns_notFound():
    res = LegacyBridgeResolver().resolve("did:web:nowhere.example")
    assert res.didDocument is None
    assert res.didResolutionMetadata.error == "notFound"


def test_did_web_document_id_mismatch_rejected():
    web = WebDIDRegistry()
    web.publish("did:web:a.example", {"id": "did:web:b.example"})
    res = LegacyBridgeResolver(web=web).resolve("did:web:a.example")
    assert res.didResolutionMetadata.error == "invalidDidDocument"


def test_did_web_malformed_is_invalidDid():
    res = LegacyBridgeResolver().resolve("did:web:a.example::x")
    assert res.didResolutionMetadata.error == "invalidDid"


# -- resolver wrapper --------------------------------------------------------

def test_wrapper_resolves_did_x509_and_reports_revoked_as_notFound(ca, signer):
    did = build_did_x509(ca.ca_certificate,
                         subject={"CN": "CVIN-Bridge-Issuer"})
    r = LegacyBridgeResolver(crl=ca.get_crl())
    ok = r.resolve(did, x509chain=[signer[1], ca.ca_certificate])
    assert ok.didResolutionMetadata.cvinResolutionMode == "x509-chain"
    assert ok.didDocument.verificationMethod[0].type == "JsonWebKey2020"
    ca.revoke_certificate(signer[1].serial_number)
    bad = LegacyBridgeResolver(crl=ca.get_crl()).resolve(
        did, x509chain=[signer[1], ca.ca_certificate])
    assert bad.didResolutionMetadata.error == "notFound"
    assert bad.didResolutionMetadata.errorMessage.startswith("revoked")


def test_wrapper_delegates_other_methods_to_base_resolver():
    res = LegacyBridgeResolver().resolve(VEHICLE_DID)
    assert res.didResolutionMetadata.error is None
    assert res.didDocument.id == VEHICLE_DID
