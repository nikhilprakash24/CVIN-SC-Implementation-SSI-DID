#!/usr/bin/env python3
"""
W3C Bitstring Status List v1.0 (work package P0.5 / idea P2).

Structure per spec, revocation and suspension, and the fail-closed
negative paths: tampered list, foreign issuer, out-of-range index, wrong
purpose, missing list. The CvinRevocationRegistry2024 path is re-checked
alongside, and a credential carrying BOTH status entry types.
"""

import copy
import gzip
import base64
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bitstring_status_list import (  # noqa: E402
    MIN_BITS, BitstringStatusList, decode_bitstring, encode_bitstring,
    get_bit,
)
from vc_issuer import CredentialIssuer, VC_CONTEXT_V2  # noqa: E402
from vc_verifier import CredentialVerifier  # noqa: E402

SUBJECT = "did:ethr:0x1:0x000000000000000000000000000000000000dEaD"


def claims(issuer):
    return {"vin": "5YJ3E1EA0PF123456", "make": "Tesla", "model": "Model 3",
            "year": 2024, "manufacturingDate": "2024-01-15",
            "manufacturerDid": issuer.issuer_did}


def issue(issuer, lists, revocable=False):
    return issuer.issue_credential(
        "VehicleBirthCertificate", SUBJECT, claims(issuer),
        revocable=revocable, status_lists=lists)["verifiableCredential"]


def statuses(vc):
    s = vc["credentialStatus"]
    return s if isinstance(s, list) else [s]


def bsl_entry(vc, purpose):
    return next(s for s in statuses(vc)
                if s["type"] == "BitstringStatusListEntry"
                and s["statusPurpose"] == purpose)


@pytest.fixture
def issuer():
    return CredentialIssuer.with_ethr_did()


@pytest.fixture
def rev(issuer):
    return BitstringStatusList(issuer, "revocation")


@pytest.fixture
def sus(issuer):
    return BitstringStatusList(issuer, "suspension")


def verifier_for(*lists, issuer=None):
    return CredentialVerifier(
        revocation_registry=issuer.revocation_registry if issuer else None,
        status_list_credentials=[lst.publish() for lst in lists])


def revocation_errors(result):
    return [e for e in result.errors if e.startswith("[revocation]")]


# -- structure ----------------------------------------------------------

def test_list_credential_structure(rev, issuer):
    cred = rev.publish()
    assert cred["@context"][0] == VC_CONTEXT_V2
    assert cred["type"] == ["VerifiableCredential",
                            "BitstringStatusListCredential"]
    assert cred["issuer"] == issuer.issuer_did
    subj = cred["credentialSubject"]
    assert subj["type"] == "BitstringStatusList"
    assert subj["statusPurpose"] == "revocation"
    assert subj["encodedList"].startswith("u")
    assert "=" not in subj["encodedList"]
    bits = decode_bitstring(subj["encodedList"])
    assert len(bits) * 8 == MIN_BITS == 131_072
    assert cred["proof"]["type"] == "DataIntegrityProof"
    assert cred["proof"]["proofPurpose"] == "assertionMethod"
    # The list credential itself verifies as a VC of its issuer.
    assert CredentialVerifier().verify_credential(cred).valid


def test_entry_structure(rev, issuer):
    vc = issue(issuer, [rev])
    entry = vc["credentialStatus"]
    assert entry["type"] == "BitstringStatusListEntry"
    assert entry["statusPurpose"] == "revocation"
    assert entry["statusListCredential"] == rev.list_id
    assert entry["statusListIndex"].isdigit()
    assert 0 <= int(entry["statusListIndex"]) < MIN_BITS
    assert entry["id"] == f"{rev.list_id}#{entry['statusListIndex']}"


def test_encoding_bit_order_and_gzip():
    bits = bytearray(MIN_BITS // 8)
    bits[0] = 0b1000_0000          # index 0 = left-most bit of byte 0
    bits[1] = 0b0000_0001          # index 15
    enc = encode_bitstring(bytes(bits))
    raw = base64.urlsafe_b64decode(enc[1:] + "=" * (-len(enc[1:]) % 4))
    assert gzip.decompress(raw) == bytes(bits)
    dec = decode_bitstring(enc)
    assert get_bit(dec, 0) == 1 and get_bit(dec, 1) == 0
    assert get_bit(dec, 15) == 1 and get_bit(dec, 14) == 0


def test_minimum_size_enforced(issuer):
    with pytest.raises(ValueError):
        BitstringStatusList(issuer, size=MIN_BITS - 8)
    with pytest.raises(ValueError):
        BitstringStatusList(issuer, status_purpose="message")


def test_random_indices_are_distinct(rev):
    indices = [rev.allocate() for _ in range(500)]
    assert len(set(indices)) == 500
    assert rev.herd_size == MIN_BITS
    # Not sequential issuance order.
    assert indices != sorted(indices)


# -- revocation and suspension -----------------------------------------

def test_unrevoked_passes(rev, issuer):
    vc = issue(issuer, [rev])
    assert verifier_for(rev).verify_credential(vc).valid


def test_revoke_then_verify_fails(rev, issuer):
    vc = issue(issuer, [rev])
    rev.revoke(int(vc["credentialStatus"]["statusListIndex"]))
    result = verifier_for(rev).verify_credential(vc)
    assert not result.valid
    assert any("revoked" in e for e in revocation_errors(result))


def test_revocation_is_permanent(rev, issuer):
    vc = issue(issuer, [rev])
    index = int(vc["credentialStatus"]["statusListIndex"])
    rev.revoke(index)
    with pytest.raises(ValueError):
        rev.clear(index)
    assert not verifier_for(rev).verify_credential(vc).valid


def test_suspend_then_unsuspend(sus, issuer):
    vc = issue(issuer, [sus])
    index = int(vc["credentialStatus"]["statusListIndex"])
    sus.suspend(index)
    result = verifier_for(sus).verify_credential(vc)
    assert not result.valid
    assert any("suspended" in e for e in revocation_errors(result))
    sus.unsuspend(index)
    assert verifier_for(sus).verify_credential(vc).valid


def test_other_bits_do_not_affect(rev, issuer):
    vc = issue(issuer, [rev])
    other = rev.allocate()
    rev.revoke(other)
    assert verifier_for(rev).verify_credential(vc).valid


# -- fail closed --------------------------------------------------------

def test_tampered_list_fails(rev, issuer):
    vc = issue(issuer, [rev])
    cred = rev.publish()
    forged = copy.deepcopy(cred)
    # Attacker replaces the list with an all-zero list of a different
    # size (so the encoding differs) keeping the old proof.
    forged["credentialSubject"]["encodedList"] = \
        encode_bitstring(bytes(MIN_BITS // 4))
    v = CredentialVerifier(status_list_credentials={rev.list_id: forged})
    result = v.verify_credential(vc)
    assert not result.valid
    assert any("does not verify" in e for e in revocation_errors(result))


def test_tampered_list_hides_revocation(rev, issuer):
    vc = issue(issuer, [rev])
    index = int(vc["credentialStatus"]["statusListIndex"])
    rev.revoke(index)
    cred = rev.publish()
    forged = copy.deepcopy(cred)
    forged["credentialSubject"]["encodedList"] = \
        encode_bitstring(bytes(MIN_BITS // 8))
    v = CredentialVerifier(status_list_credentials={rev.list_id: forged})
    assert not v.verify_credential(vc).valid


def test_list_from_another_issuer_fails(rev, issuer):
    vc = issue(issuer, [rev])
    mallory = CredentialIssuer.with_ethr_did()
    fake = BitstringStatusList(mallory, "revocation", list_id=rev.list_id)
    result = verifier_for(fake).verify_credential(vc)
    assert not result.valid
    assert any("not the credential issuer" in e
               for e in revocation_errors(result))


def test_list_signed_by_other_key_claiming_issuer_fails(rev, issuer):
    vc = issue(issuer, [rev])
    mallory = CredentialIssuer.with_ethr_did()
    fake = BitstringStatusList(mallory, "revocation", list_id=rev.list_id)
    cred = fake.publish()
    cred["issuer"] = issuer.issuer_did       # claim the real issuer
    v = CredentialVerifier(status_list_credentials=[cred])
    result = v.verify_credential(vc)
    assert not result.valid
    assert any("does not verify" in e for e in revocation_errors(result))


def test_out_of_range_index_fails(issuer):
    # Issuer allocates within a larger list, but the published list the
    # verifier holds is the minimum size.
    big = BitstringStatusList(issuer, "revocation", size=MIN_BITS * 2)
    vc = issuer.issue_credential(
        "VehicleBirthCertificate", SUBJECT, claims(issuer),
        revocable=False, status_lists=None)["verifiableCredential"]
    # Build a credential whose entry index is beyond the small list.
    small = BitstringStatusList(issuer, "revocation", list_id=big.list_id)
    entry = big.entry(MIN_BITS + 5)
    vc = {k: v for k, v in vc.items() if k != "proof"}
    vc["credentialStatus"] = entry
    vc["proof"] = issuer._create_proof(vc, proof_purpose="assertionMethod")
    result = verifier_for(small).verify_credential(vc)
    assert not result.valid
    assert any("out of range" in e for e in revocation_errors(result))
    # The same credential passes against the correct (large) list.
    assert verifier_for(big).verify_credential(vc).valid


def test_wrong_purpose_fails(issuer):
    sus = BitstringStatusList(issuer, "suspension")
    vc = issue(issuer, [sus])
    # A revocation list published under the suspension list's URL.
    rev = BitstringStatusList(issuer, "revocation", list_id=sus.list_id)
    result = verifier_for(rev).verify_credential(vc)
    assert not result.valid
    assert any("purpose mismatch" in e for e in revocation_errors(result))


def test_unsupported_purpose_entry_fails(rev, issuer):
    vc = issue(issuer, [rev])
    vc = {k: v for k, v in vc.items() if k != "proof"}
    vc["credentialStatus"] = dict(vc["credentialStatus"],
                                  statusPurpose="message")
    vc["proof"] = issuer._create_proof(vc, proof_purpose="assertionMethod")
    assert not verifier_for(rev).verify_credential(vc).valid


def test_missing_list_fails_closed(rev, issuer):
    vc = issue(issuer, [rev])
    result = CredentialVerifier().verify_credential(vc)
    assert not result.valid
    assert any("fail closed" in e for e in revocation_errors(result))


def test_malformed_encoded_list_fails(rev, issuer):
    vc = issue(issuer, [rev])
    cred = rev.publish()
    cred = {k: v for k, v in cred.items() if k != "proof"}
    cred["credentialSubject"]["encodedList"] = "unot-gzip"
    cred["proof"] = issuer._create_proof(cred, proof_purpose="assertionMethod")
    v = CredentialVerifier(status_list_credentials=[cred])
    result = v.verify_credential(vc)
    assert not result.valid
    assert any("does not decode" in e for e in revocation_errors(result))


def test_undersized_signed_list_fails(rev, issuer):
    vc = issue(issuer, [rev])
    cred = rev.publish()
    cred = {k: v for k, v in cred.items() if k != "proof"}
    cred["credentialSubject"]["encodedList"] = \
        encode_bitstring(bytes(MIN_BITS // 8 - 1))
    cred["proof"] = issuer._create_proof(cred, proof_purpose="assertionMethod")
    v = CredentialVerifier(status_list_credentials=[cred])
    result = v.verify_credential(vc)
    assert not result.valid
    assert any("minimum" in e for e in revocation_errors(result))


# -- coexistence with CvinRevocationRegistry2024 -----------------------

def test_existing_registry_path_unchanged(issuer):
    vc = issuer.issue_credential(
        "VehicleBirthCertificate", SUBJECT,
        claims(issuer))["verifiableCredential"]
    assert vc["credentialStatus"]["type"] == "CvinRevocationRegistry2024"
    v = CredentialVerifier(revocation_registry=issuer.revocation_registry)
    assert v.verify_credential(vc).valid
    issuer.revoke_credential(vc["id"])
    assert not v.verify_credential(vc).valid


def test_both_entry_types(rev, sus, issuer):
    vc = issue(issuer, [rev, sus], revocable=True)
    types = [s["type"] for s in statuses(vc)]
    assert types == ["CvinRevocationRegistry2024",
                     "BitstringStatusListEntry", "BitstringStatusListEntry"]
    assert verifier_for(rev, sus, issuer=issuer).verify_credential(vc).valid

    # Each mechanism alone is enough to fail the credential.
    issuer.revoke_credential(vc["id"])
    assert not verifier_for(rev, sus, issuer=issuer).verify_credential(vc).valid

    other = issue(issuer, [rev, sus], revocable=True)
    sus.suspend(int(bsl_entry(other, "suspension")["statusListIndex"]))
    assert not verifier_for(rev, sus, issuer=issuer).verify_credential(other).valid
    sus.unsuspend(int(bsl_entry(other, "suspension")["statusListIndex"]))
    assert verifier_for(rev, sus, issuer=issuer).verify_credential(other).valid

    # Registry configured but status list missing: still fails closed.
    v = CredentialVerifier(revocation_registry=issuer.revocation_registry)
    assert not v.verify_credential(other).valid
