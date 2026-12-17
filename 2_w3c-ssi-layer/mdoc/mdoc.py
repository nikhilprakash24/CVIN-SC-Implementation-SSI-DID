#!/usr/bin/env python3
"""
WP 3.3 (P11): an ISO/IEC 18013-5-shaped mdoc (mDL) issuer, holder and reader.

Structure follows ISO/IEC 18013-5:2021 (SOURCES.md S10; the standard is paywalled,
so this follows its publicly documented data model, cross-checked against the
Annex D example values in tests/annex_d_vectors.json):

  IssuerSignedItem      {digestID, random, elementIdentifier, elementValue},
                        carried as IssuerSignedItemBytes = #6.24(bstr .cbor item)
  MobileSecurityObject  {version, digestAlgorithm, valueDigests, deviceKeyInfo,
                        docType, validityInfo}, as MobileSecurityObjectBytes
                        = #6.24(bstr .cbor MSO), the payload of a COSE_Sign1
                        (ES256) whose unprotected header carries x5chain (33)
  DeviceAuthentication  ["DeviceAuthentication", SessionTranscript, DocType,
                        DeviceNameSpacesBytes], signed (COSE_Sign1, detached
                        payload) or MACed (COSE_Mac0, HMAC 256/256, EMacKey from
                        ECDH + HKDF) by the device key named in the MSO

COSE (RFC 9052) Sig_structure / MAC_structure are built here directly with cbor2:
that is the whole of what COSE_Sign1 / COSE_Mac0 need, and it avoids pycose's
certvalidator/oscrypto dependency chain. Interop is checked against the Annex D
vector (issuer signature, digests, device MAC) in the tests.

What is simulated: device engagement and session establishment (no BLE, NFC or
Wi-Fi Aware transport, no session encryption). The SessionTranscript is built with
the ISO shape [DeviceEngagementBytes, EReaderKeyBytes, Handover=null (QR)] from
ephemeral P-256 keys generated in process.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import os
from typing import Any, Dict, Iterable, List, Optional, Tuple

import cbor2
from cbor2 import CBORTag
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.x509.oid import NameOID

MDL_DOCTYPE = "org.iso.18013.5.1.mDL"
MDL_NS = "org.iso.18013.5.1"
ALG_ES256 = -7
ALG_HMAC256 = 5
HDR_ALG = 1
HDR_X5CHAIN = 33
# Extended key usage for an mDL document signer certificate (ISO 18013-5 Annex B).
EKU_MDL_DS = x509.ObjectIdentifier("1.0.18013.5.1.2")


class MdocError(Exception):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


# --------------------------------------------------------------------------- CBOR helpers

def tag24(obj: Any) -> CBORTag:
    """#6.24(bstr .cbor obj): embedded CBOR, so the signed bytes are fixed."""
    return CBORTag(24, cbor2.dumps(obj))


def untag24(t: Any) -> Any:
    if not isinstance(t, CBORTag) or t.tag != 24 or not isinstance(t.value, bytes):
        raise MdocError("bad_encoding", "expected #6.24(bstr)")
    return cbor2.loads(t.value)


def tdate(t: dt.datetime) -> CBORTag:
    """tdate = #6.0(tstr), RFC 3339 without fractional seconds, UTC 'Z' (ISO 18013-5 9.1.2.4)."""
    return CBORTag(0, t.astimezone(dt.timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ"))


def full_date(d: dt.date) -> CBORTag:
    """full-date = #6.1004(tstr) (RFC 8943)."""
    return CBORTag(1004, d.isoformat())


def _as_dt(v: Any) -> dt.datetime:
    if isinstance(v, dt.datetime):
        return v
    if isinstance(v, CBORTag) and v.tag == 0:
        return dt.datetime.fromisoformat(v.value.replace("Z", "+00:00"))
    raise MdocError("bad_encoding", "expected tdate")


# --------------------------------------------------------------------------- keys / COSE

def cose_key(pub: ec.EllipticCurvePublicKey) -> Dict[int, Any]:
    n = pub.public_numbers()
    return {1: 2, -1: 1, -2: n.x.to_bytes(32, "big"), -3: n.y.to_bytes(32, "big")}  # EC2, P-256


def from_cose_key(k: Dict[int, Any]) -> ec.EllipticCurvePublicKey:
    if k.get(1) != 2 or k.get(-1) != 1:
        raise MdocError("bad_device_key", "only EC2 P-256 supported")
    return ec.EllipticCurvePublicNumbers(int.from_bytes(k[-2], "big"), int.from_bytes(k[-3], "big"),
                                         ec.SECP256R1()).public_key()


def _es256_sign(key: ec.EllipticCurvePrivateKey, msg: bytes) -> bytes:
    r, s = decode_dss_signature(key.sign(msg, ec.ECDSA(hashes.SHA256())))
    return r.to_bytes(32, "big") + s.to_bytes(32, "big")


def _es256_verify(pub: ec.EllipticCurvePublicKey, sig: bytes, msg: bytes) -> bool:
    if not isinstance(sig, bytes) or len(sig) != 64:
        return False
    try:
        pub.verify(encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")),
                   msg, ec.ECDSA(hashes.SHA256()))
        return True
    except InvalidSignature:
        return False


def cose_sign1(key: ec.EllipticCurvePrivateKey, payload: Optional[bytes], unprotected: Dict[int, Any],
               detached_payload: Optional[bytes] = None) -> List[Any]:
    """COSE_Sign1 (RFC 9052 4.2/4.4), ES256. Untagged array, as ISO 18013-5 carries it."""
    protected = cbor2.dumps({HDR_ALG: ALG_ES256})
    signed = payload if payload is not None else detached_payload
    sig = _es256_sign(key, cbor2.dumps(["Signature1", protected, b"", signed]))
    return [protected, unprotected, payload, sig]


def cose_sign1_verify(msg: List[Any], pub: ec.EllipticCurvePublicKey,
                      detached_payload: Optional[bytes] = None) -> bool:
    protected, _unprot, payload, sig = msg
    if cbor2.loads(protected).get(HDR_ALG) != ALG_ES256:
        raise MdocError("alg_not_accepted")
    signed = payload if payload is not None else detached_payload
    if signed is None:
        raise MdocError("bad_encoding", "no payload")
    return _es256_verify(pub, sig, cbor2.dumps(["Signature1", protected, b"", signed]))


def _mac0_tag(key: bytes, protected: bytes, payload: bytes) -> bytes:
    return hmac.new(key, cbor2.dumps(["MAC0", protected, b"", payload]), hashlib.sha256).digest()


def emac_key(priv: ec.EllipticCurvePrivateKey, peer: ec.EllipticCurvePublicKey,
             session_transcript_bytes: bytes) -> bytes:
    """EMacKey = HKDF-SHA256(ECDH(SDeviceKey, EReaderKey), salt=SHA-256(SessionTranscriptBytes), 'EMacKey')."""
    z = priv.exchange(ec.ECDH(), peer)
    return HKDF(hashes.SHA256(), 32, hashlib.sha256(session_transcript_bytes).digest(), b"EMacKey").derive(z)


# --------------------------------------------------------------------------- PKI

def _name(cn: str) -> x509.Name:
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn), x509.NameAttribute(NameOID.COUNTRY_NAME, "CA")])


def make_iaca(cn: str = "CVIN test IACA", days: int = 3650,
              now: Optional[dt.datetime] = None) -> Tuple[ec.EllipticCurvePrivateKey, x509.Certificate]:
    """IACA-like root: self-signed, CA:TRUE pathlen 0, keyCertSign + cRLSign. Test PKI only."""
    now = now or dt.datetime.now(dt.timezone.utc)
    key = ec.generate_private_key(ec.SECP256R1())
    cert = (x509.CertificateBuilder().subject_name(_name(cn)).issuer_name(_name(cn))
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - dt.timedelta(days=1)).not_valid_after(now + dt.timedelta(days=days))
            .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
            .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
            .sign(key, hashes.SHA256()))
    return key, cert


def make_document_signer(iaca_key: ec.EllipticCurvePrivateKey, iaca_cert: x509.Certificate,
                         cn: str = "CVIN test DS", days: int = 365,
                         now: Optional[dt.datetime] = None) -> Tuple[ec.EllipticCurvePrivateKey, x509.Certificate]:
    """Document signer certificate issued by the IACA: digitalSignature, EKU 1.0.18013.5.1.2."""
    now = now or dt.datetime.now(dt.timezone.utc)
    key = ec.generate_private_key(ec.SECP256R1())
    cert = (x509.CertificateBuilder().subject_name(_name(cn)).issuer_name(iaca_cert.subject)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - dt.timedelta(days=1)).not_valid_after(now + dt.timedelta(days=days))
            .add_extension(x509.KeyUsage(True, False, False, False, False, False, False, False, False), critical=True)
            .add_extension(x509.ExtendedKeyUsage([EKU_MDL_DS]), critical=True)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(iaca_key.public_key()), critical=False)
            .sign(iaca_key, hashes.SHA256()))
    return key, cert


def _cert_time(c: x509.Certificate, attr: str) -> dt.datetime:
    v = getattr(c, attr)  # cryptography 41: naive UTC
    return v if v.tzinfo else v.replace(tzinfo=dt.timezone.utc)


# --------------------------------------------------------------------------- issuer

class MdocIssuer:
    """Issuing authority: signs the MSO with the document signer key; x5chain = [DS cert]."""

    def __init__(self, ds_key: ec.EllipticCurvePrivateKey, ds_cert: x509.Certificate):
        self.ds_key, self.ds_cert = ds_key, ds_cert
        self.ds_der = ds_cert.public_bytes(serialization.Encoding.DER)

    def issue(self, elements: Dict[str, Dict[str, Any]], device_pub: ec.EllipticCurvePublicKey,
              doc_type: str = MDL_DOCTYPE, valid_from: Optional[dt.datetime] = None,
              valid_until: Optional[dt.datetime] = None, signed: Optional[dt.datetime] = None) -> Dict[str, Any]:
        """Return IssuerSigned {nameSpaces, issuerAuth}. Digest IDs are shuffled per namespace."""
        signed = signed or dt.datetime.now(dt.timezone.utc)
        valid_from = valid_from or signed
        valid_until = valid_until or signed + dt.timedelta(days=365)
        name_spaces: Dict[str, List[CBORTag]] = {}
        value_digests: Dict[str, Dict[int, bytes]] = {}
        for ns, items in elements.items():
            ids = list(range(len(items)))
            _shuffle(ids)
            name_spaces[ns], value_digests[ns] = [], {}
            for digest_id, (ident, value) in zip(ids, items.items()):
                item = tag24({"digestID": digest_id, "random": os.urandom(32),
                              "elementIdentifier": ident, "elementValue": value})
                name_spaces[ns].append(item)
                value_digests[ns][digest_id] = hashlib.sha256(cbor2.dumps(item)).digest()
        mso = {"version": "1.0", "digestAlgorithm": "SHA-256", "valueDigests": value_digests,
               "deviceKeyInfo": {"deviceKey": cose_key(device_pub)}, "docType": doc_type,
               "validityInfo": {"signed": tdate(signed), "validFrom": tdate(valid_from),
                                "validUntil": tdate(valid_until)}}
        issuer_auth = cose_sign1(self.ds_key, cbor2.dumps(tag24(mso)), {HDR_X5CHAIN: [self.ds_der]})
        return {"nameSpaces": name_spaces, "issuerAuth": issuer_auth}


def _shuffle(xs: List[int]) -> None:
    for i in range(len(xs) - 1, 0, -1):
        j = int.from_bytes(os.urandom(4), "big") % (i + 1)
        xs[i], xs[j] = xs[j], xs[i]


# --------------------------------------------------------------------------- session (simulated)

class ReaderSession:
    """The reader side of a simulated engagement: ephemeral keys -> SessionTranscript.

    ISO shape: SessionTranscript = [DeviceEngagementBytes, EReaderKeyBytes, Handover];
    Handover = null for QR engagement. No transport, no SessionEstablishment encryption.
    """

    def __init__(self, device_engagement: Dict[int, Any]):
        self.e_reader_key = ec.generate_private_key(ec.SECP256R1())
        self.session_transcript = [tag24(device_engagement), tag24(cose_key(self.e_reader_key.public_key())), None]

    @property
    def session_transcript_bytes(self) -> bytes:
        return cbor2.dumps(tag24(self.session_transcript))

    def items_request(self, wanted: Dict[str, Dict[str, bool]], doc_type: str = MDL_DOCTYPE) -> Dict[str, Any]:
        """DeviceRequest with one ItemsRequest; value = IntentToRetain."""
        return {"version": "1.0", "docRequests": [{"itemsRequest": tag24({"docType": doc_type,
                                                                          "nameSpaces": wanted})}]}


# --------------------------------------------------------------------------- holder

class MdocHolder:
    """The mdoc on the phone / in the vehicle: holds IssuerSigned and the device key."""

    def __init__(self, device_key: Optional[ec.EllipticCurvePrivateKey] = None):
        self.device_key = device_key or ec.generate_private_key(ec.SECP256R1())
        self.e_device_key = ec.generate_private_key(ec.SECP256R1())
        self.documents: Dict[str, Dict[str, Any]] = {}

    def store(self, doc_type: str, issuer_signed: Dict[str, Any]) -> None:
        self.documents[doc_type] = issuer_signed

    def device_engagement(self) -> Dict[int, Any]:
        """DeviceEngagement {0: version, 1: Security [cipher suite 1, EDeviceKeyBytes]} (QR, no retrieval methods)."""
        return {0: "1.0", 1: [1, tag24(cose_key(self.e_device_key.public_key()))]}

    def respond(self, device_request: Dict[str, Any], session_transcript: List[Any],
                mode: str = "signature", e_reader_pub: Optional[ec.EllipticCurvePublicKey] = None,
                include_device_auth: bool = True) -> Dict[str, Any]:
        docs = []
        for dr in device_request["docRequests"]:
            req = untag24(dr["itemsRequest"])
            issuer_signed = self.documents.get(req["docType"])
            if issuer_signed is None:
                continue
            disclosed = {}
            for ns, wanted in req["nameSpaces"].items():
                keep = [it for it in issuer_signed["nameSpaces"].get(ns, [])
                        if untag24(it)["elementIdentifier"] in wanted]
                if keep:
                    disclosed[ns] = keep
            dev_ns = tag24({})
            da_bytes = cbor2.dumps(tag24(["DeviceAuthentication", session_transcript, req["docType"], dev_ns]))
            device_auth: Dict[str, Any] = {}
            if include_device_auth:
                if mode == "signature":
                    device_auth["deviceSignature"] = cose_sign1(self.device_key, None, {}, detached_payload=da_bytes)
                elif mode == "mac":
                    st_bytes = cbor2.dumps(tag24(session_transcript))
                    k = emac_key(self.device_key, e_reader_pub, st_bytes)
                    prot = cbor2.dumps({HDR_ALG: ALG_HMAC256})
                    device_auth["deviceMac"] = [prot, {}, None, _mac0_tag(k, prot, da_bytes)]
                else:
                    raise ValueError(mode)
            docs.append({"docType": req["docType"],
                         "issuerSigned": {"nameSpaces": disclosed, "issuerAuth": issuer_signed["issuerAuth"]},
                         "deviceSigned": {"nameSpaces": dev_ns, "deviceAuth": device_auth}})
        return {"version": "1.0", "documents": docs, "status": 0}


# --------------------------------------------------------------------------- reader / verifier

class MdocVerifier:
    """mdoc reader: issuer data authentication + device authentication (ISO 18013-5 9.3)."""

    def __init__(self, trusted_iacas: Iterable[x509.Certificate]):
        self.trusted = list(trusted_iacas)

    def _chain(self, x5chain: Any, now: dt.datetime) -> x509.Certificate:
        ders = [x5chain] if isinstance(x5chain, bytes) else list(x5chain or [])
        if not ders:
            raise MdocError("missing_x5chain")
        ds = x509.load_der_x509_certificate(ders[0])
        if not (_cert_time(ds, "not_valid_before") <= now <= _cert_time(ds, "not_valid_after")):
            raise MdocError("ds_cert_expired")
        for ca in self.trusted:
            if ca.public_bytes(serialization.Encoding.DER) == ders[0]:
                return ds  # the DS certificate itself is pinned (used for the Annex D vector)
            if ca.subject != ds.issuer:
                continue
            try:
                ca.public_key().verify(ds.signature, ds.tbs_certificate_bytes, ec.ECDSA(ds.signature_hash_algorithm))
            except InvalidSignature:
                continue
            if not (_cert_time(ca, "not_valid_before") <= now <= _cert_time(ca, "not_valid_after")):
                raise MdocError("iaca_expired")
            try:
                eku = ds.extensions.get_extension_for_class(x509.ExtendedKeyUsage).value
                if EKU_MDL_DS not in eku:
                    raise MdocError("ds_wrong_eku")
            except x509.ExtensionNotFound:
                raise MdocError("ds_wrong_eku")
            return ds
        raise MdocError("untrusted_iaca")

    def verify(self, device_response: Dict[str, Any], device_request: Dict[str, Any],
               session_transcript: List[Any], doc_type: str = MDL_DOCTYPE,
               now: Optional[dt.datetime] = None,
               e_reader_key: Optional[ec.EllipticCurvePrivateKey] = None) -> Dict[str, Dict[str, Any]]:
        now = now or dt.datetime.now(dt.timezone.utc)
        docs = [d for d in device_response.get("documents", [])]
        if len(docs) != 1:
            raise MdocError("bad_response", "expected one document")
        doc = docs[0]
        if doc.get("docType") != doc_type:
            raise MdocError("wrong_doctype", str(doc.get("docType")))
        requested: Dict[str, Any] = {}
        for dr in device_request["docRequests"]:
            r = untag24(dr["itemsRequest"])
            if r["docType"] == doc_type:
                requested = r["nameSpaces"]

        # 1. issuer data authentication
        ia = doc["issuerSigned"]["issuerAuth"]
        ds = self._chain(ia[1].get(HDR_X5CHAIN), now)
        if not cose_sign1_verify(ia, ds.public_key()):
            raise MdocError("bad_issuer_signature")
        mso = untag24(cbor2.loads(ia[2]))
        if mso.get("docType") != doc_type:
            raise MdocError("doctype_mismatch", str(mso.get("docType")))
        if mso.get("digestAlgorithm") != "SHA-256":
            raise MdocError("unsupported_digest_alg")
        vi = mso["validityInfo"]
        signed, vfrom, vuntil = _as_dt(vi["signed"]), _as_dt(vi["validFrom"]), _as_dt(vi["validUntil"])
        if not (_cert_time(ds, "not_valid_before") <= signed <= _cert_time(ds, "not_valid_after")):
            raise MdocError("signed_outside_ds_validity")
        if now < vfrom:
            raise MdocError("mso_not_yet_valid")
        if now > vuntil:
            raise MdocError("mso_expired")

        out: Dict[str, Dict[str, Any]] = {}
        for ns, items in doc["issuerSigned"].get("nameSpaces", {}).items():
            digests = mso["valueDigests"].get(ns, {})
            seen = set()
            for it in items:
                item = untag24(it)
                did, ident = item["digestID"], item["elementIdentifier"]
                if did in seen:
                    raise MdocError("duplicate_digest_id", f"{ns}/{did}")
                seen.add(did)
                if did not in digests:
                    raise MdocError("element_not_in_mso", f"{ns}/{ident}")
                if not hmac.compare_digest(hashlib.sha256(cbor2.dumps(it)).digest(), digests[did]):
                    raise MdocError("digest_mismatch", f"{ns}/{ident}")
                if ident not in requested.get(ns, {}):
                    raise MdocError("unrequested_element", f"{ns}/{ident}")
                out.setdefault(ns, {})[ident] = item["elementValue"]

        # 2. device authentication, over the reader's own SessionTranscript
        dsig = doc.get("deviceSigned", {})
        auth = dsig.get("deviceAuth", {})
        da_bytes = cbor2.dumps(tag24(["DeviceAuthentication", session_transcript, doc_type, dsig.get("nameSpaces")]))
        device_pub = from_cose_key(mso["deviceKeyInfo"]["deviceKey"])
        if "deviceSignature" in auth:
            if auth["deviceSignature"][2] is not None:
                raise MdocError("bad_device_auth", "payload must be detached")
            if not cose_sign1_verify(auth["deviceSignature"], device_pub, detached_payload=da_bytes):
                raise MdocError("bad_device_signature")
        elif "deviceMac" in auth:
            if e_reader_key is None:
                raise MdocError("bad_device_auth", "MAC needs the reader ephemeral key")
            prot, _u, payload, tag = auth["deviceMac"]
            if cbor2.loads(prot).get(HDR_ALG) != ALG_HMAC256 or payload is not None:
                raise MdocError("bad_device_auth")
            k = emac_key(e_reader_key, device_pub, cbor2.dumps(tag24(session_transcript)))
            if not hmac.compare_digest(_mac0_tag(k, prot, da_bytes), tag):
                raise MdocError("bad_device_mac")
        else:
            raise MdocError("missing_device_auth")
        return out
