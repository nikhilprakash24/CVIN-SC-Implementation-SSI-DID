#!/usr/bin/env python3
"""
WP 3.3 (P11): ISO 18013-5-shaped mdoc issue / present / verify (mdoc.py).

Positive path, the ISO 18013-5 Annex D example DeviceResponse (recorded fixture,
offline), the roadside licence check, and negative cells that must fail with a
specific code. No network, no chain, no BLE/NFC (session transcript simulated).
"""

import datetime as dt
import json
import os
import sys

import cbor2
import pytest
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import ec

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import mdoc  # noqa: E402
from mdoc import MDL_DOCTYPE, MDL_NS, MdocError, ReaderSession, tag24, untag24  # noqa: E402
import bench_mdoc  # noqa: E402
from bench_mdoc import REQUEST, Roadside  # noqa: E402

UTC = dt.timezone.utc


@pytest.fixture()
def rs():
    r = Roadside()
    r.issue()
    return r


def _stop(rs, **kw):
    session = ReaderSession(rs.holder.device_engagement())
    request = session.items_request({MDL_NS: {k: False for k in REQUEST}})
    response = rs.holder.respond(request, session.session_transcript, **kw)
    return session, request, response


def _code(fn):
    with pytest.raises(MdocError) as e:
        fn()
    return e.value.code


def _items(response):
    return response["documents"][0]["issuerSigned"]["nameSpaces"][MDL_NS]


# ------------------------------------------------------------------ positive

def test_valid_presentation_signature_and_mac(rs):
    for mode in ("signature", "mac"):
        _req, _resp, _s, out = rs.check(mode=mode)
        assert out[MDL_NS]["age_over_18"] is True
        assert out[MDL_NS]["driving_privileges"][0]["vehicle_category_code"] == "B"


def test_selective_disclosure_reveals_only_requested(rs):
    session, request, response = _stop(rs)
    shown = sorted(untag24(i)["elementIdentifier"] for i in _items(response))
    assert shown == sorted(REQUEST)
    raw = cbor2.dumps(response)
    assert bench_mdoc.synthetic_portrait()[:64] not in raw  # portrait bytes never leave the device
    assert b"family_name" not in raw and b"birth_date" not in raw
    out = rs.verifier.verify(response, request, session.session_transcript)
    assert set(out[MDL_NS]) == set(REQUEST)
    # The MSO still carries one digest per issued element (13), not the values.
    mso = untag24(cbor2.loads(response["documents"][0]["issuerSigned"]["issuerAuth"][2]))
    assert len(mso["valueDigests"][MDL_NS]) == len(bench_mdoc.licence_elements())


def test_mso_structure(rs):
    signed = rs.holder.documents[MDL_DOCTYPE]
    ia = signed["issuerAuth"]
    assert cbor2.loads(ia[0]) == {1: -7}
    assert isinstance(ia[1][33], list) and x509.load_der_x509_certificate(ia[1][33][0])
    mso = untag24(cbor2.loads(ia[2]))
    assert set(mso) == {"version", "digestAlgorithm", "valueDigests", "deviceKeyInfo", "docType", "validityInfo"}
    assert mso["docType"] == MDL_DOCTYPE and mso["digestAlgorithm"] == "SHA-256"
    item = untag24(signed["nameSpaces"][MDL_NS][0])
    assert set(item) == {"digestID", "random", "elementIdentifier", "elementValue"} and len(item["random"]) == 32


# ------------------------------------------------------------------ ISO 18013-5 Annex D vector

def test_annex_d_device_response_verifies():
    fx = json.load(open(os.path.join(HERE, "annex_d_vectors.json")))["vectors"]
    dr = cbor2.loads(bytes.fromhex(fx["ISO_18013_5_ANNEX_D_DEVICE_RESPONSE"]))
    st_bytes = bytes.fromhex(fx["ISO_18013_5_ANNEX_D_SESSION_TRANSCRIPT_BYTES"])
    st = untag24(cbor2.loads(st_bytes))
    assert cbor2.dumps(tag24(st)) == st_bytes  # re-encoding is byte-identical
    ds = x509.load_der_x509_certificate(bytes.fromhex(fx["ISO_18013_5_ANNEX_D_DS_CERT"]))
    reader = ec.derive_private_key(int(fx["ISO_18013_5_ANNEX_D_EPHEMERAL_READER_KEY_D"], 16), ec.SECP256R1())
    names = {ns: {untag24(i)["elementIdentifier"]: True for i in items}
             for ns, items in dr["documents"][0]["issuerSigned"]["nameSpaces"].items()}
    req = {"docRequests": [{"itemsRequest": tag24({"docType": MDL_DOCTYPE, "nameSpaces": names})}]}
    v = mdoc.MdocVerifier([ds])  # Annex D gives the DS certificate, not the IACA: pin it
    when = dt.datetime(2021, 1, 1, tzinfo=UTC)
    out = v.verify(dr, req, st, now=when, e_reader_key=reader)
    assert out[MDL_NS]["family_name"] == "Doe" and out[MDL_NS]["document_number"] == "123456789"
    assert [p["vehicle_category_code"] for p in out[MDL_NS]["driving_privileges"]] == ["A", "B"]
    # The device key in the MSO is the Annex D static device key.
    mso = untag24(cbor2.loads(dr["documents"][0]["issuerSigned"]["issuerAuth"][2]))
    assert mso["deviceKeyInfo"]["deviceKey"][-2].hex() == fx["ISO_18013_5_ANNEX_D_STATIC_DEVICE_KEY_X"]
    # Same vector after its MSO expired (2021-10-01) and with a wrong reader key: both refused.
    assert _code(lambda: v.verify(dr, req, st, now=dt.datetime(2021, 6, 1, tzinfo=UTC) + dt.timedelta(days=200),
                                  e_reader_key=reader)) in ("ds_cert_expired", "mso_expired")
    assert _code(lambda: v.verify(dr, req, st, now=when,
                                  e_reader_key=ec.generate_private_key(ec.SECP256R1()))) == "bad_device_mac"


# ------------------------------------------------------------------ negative cells

def test_tampered_element_value_rejected(rs):
    session, request, response = _stop(rs)
    items = _items(response)
    for i, it in enumerate(items):
        d = untag24(it)
        if d["elementIdentifier"] == "age_over_18":
            d["elementValue"] = False
            items[i] = tag24(d)
    assert _code(lambda: rs.verifier.verify(response, request, session.session_transcript)) == "digest_mismatch"


def test_element_not_in_mso_rejected(rs):
    session, request, response = _stop(rs)
    _items(response).append(tag24({"digestID": 999, "random": os.urandom(32),
                                   "elementIdentifier": "age_over_18", "elementValue": True}))
    assert _code(lambda: rs.verifier.verify(response, request, session.session_transcript)) == "element_not_in_mso"


def test_unrequested_element_rejected(rs):
    session, request, response = _stop(rs)
    portrait = [it for it in rs.holder.documents[MDL_DOCTYPE]["nameSpaces"][MDL_NS]
                if untag24(it)["elementIdentifier"] == "portrait"]
    _items(response).extend(portrait)  # genuine, MSO-covered, but not asked for
    assert _code(lambda: rs.verifier.verify(response, request, session.session_transcript)) == "unrequested_element"


def test_wrong_doctype_rejected(rs):
    session, request, response = _stop(rs)
    r1 = cbor2.loads(cbor2.dumps(response))
    r1["documents"][0]["docType"] = "org.iso.23220.photoid.1"
    assert _code(lambda: rs.verifier.verify(r1, request, session.session_transcript)) == "wrong_doctype"
    # An MSO signed for another docType but relabelled as an mDL.
    other = rs.issuer.issue({MDL_NS: {"age_over_18": True}}, rs.holder.device_key.public_key(),
                            doc_type="org.iso.23220.photoid.1")
    r2 = cbor2.loads(cbor2.dumps(response))
    r2["documents"][0]["issuerSigned"] = other
    assert _code(lambda: rs.verifier.verify(r2, request, session.session_transcript)) == "doctype_mismatch"


def test_expired_and_not_yet_valid_mso_rejected(rs):
    now = dt.datetime.now(UTC)
    for vf, vu, code in ((now - dt.timedelta(days=30), now - dt.timedelta(days=1), "mso_expired"),
                         (now + dt.timedelta(days=1), now + dt.timedelta(days=30), "mso_not_yet_valid")):
        rs.holder.store(MDL_DOCTYPE, rs.issuer.issue({MDL_NS: bench_mdoc.licence_elements()},
                                                     rs.holder.device_key.public_key(),
                                                     valid_from=vf, valid_until=vu, signed=now))
        session, request, response = _stop(rs)
        assert _code(lambda: rs.verifier.verify(response, request, session.session_transcript)) == code


def test_untrusted_iaca_rejected(rs):
    rogue_key, rogue_cert = mdoc.make_iaca(cn="CVIN test IACA")  # same name, different key
    ds_key, ds_cert = mdoc.make_document_signer(rogue_key, rogue_cert)
    rs.holder.store(MDL_DOCTYPE, mdoc.MdocIssuer(ds_key, ds_cert).issue(
        {MDL_NS: bench_mdoc.licence_elements()}, rs.holder.device_key.public_key()))
    session, request, response = _stop(rs)
    assert _code(lambda: rs.verifier.verify(response, request, session.session_transcript)) == "untrusted_iaca"
    # And a DS certificate swapped into x5chain under a genuine MSO: signature no longer matches.
    _k, own_ds = mdoc.make_document_signer(rs.iaca_key, rs.iaca_cert)
    rs.issue()
    session, request, response = _stop(rs)
    from cryptography.hazmat.primitives import serialization
    response["documents"][0]["issuerSigned"]["issuerAuth"][1][33] = [own_ds.public_bytes(serialization.Encoding.DER)]
    assert _code(lambda: rs.verifier.verify(response, request, session.session_transcript)) == "bad_issuer_signature"


def test_device_auth_replayed_to_another_reader_rejected(rs):
    session_a, request, response = _stop(rs)
    session_b = ReaderSession(rs.holder.device_engagement())  # reader B, its own ephemeral key
    assert _code(lambda: rs.verifier.verify(response, request, session_b.session_transcript)) == "bad_device_signature"
    # MAC mode: replay to reader B fails the same way.
    resp_mac = rs.holder.respond(request, session_a.session_transcript, mode="mac",
                                 e_reader_pub=session_a.e_reader_key.public_key())
    assert _code(lambda: rs.verifier.verify(resp_mac, request, session_b.session_transcript,
                                            e_reader_key=session_b.e_reader_key)) == "bad_device_mac"


def test_missing_device_signature_rejected(rs):
    session, request, response = _stop(rs, include_device_auth=False)
    assert _code(lambda: rs.verifier.verify(response, request, session.session_transcript)) == "missing_device_auth"


def test_device_signature_by_other_key_rejected(rs):
    session, request, response = _stop(rs)
    thief = mdoc.MdocHolder()  # copied IssuerSigned, but not the device key
    thief.store(MDL_DOCTYPE, rs.holder.documents[MDL_DOCTYPE])
    stolen = thief.respond(request, session.session_transcript)
    assert _code(lambda: rs.verifier.verify(stolen, request, session.session_transcript)) == "bad_device_signature"


def test_bench_comparison_small_n():
    r = bench_mdoc.run(n=3)
    assert r["mdoc"]["learned"] == sorted(REQUEST) == r["di_sd"]["learned"]
    assert r["mdoc"]["response_bytes"] < r["mdoc"]["issued_bytes"]
    for k in ("mdoc", "sd_jwt", "di_sd"):
        assert r[k]["verify_ms"] > 0 and r[k]["response_bytes"] > 0
