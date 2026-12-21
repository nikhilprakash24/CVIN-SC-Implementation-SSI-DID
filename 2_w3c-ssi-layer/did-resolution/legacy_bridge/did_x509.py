"""
did:x509, shaped after draft-birkholz-did-x509-03 (SOURCES.md S66).

    did:x509:0:sha256:<base64url(sha256(DER of a CA cert in the chain))>
            ::subject:CN:<pct-encoded>[:O:<v>...]
            ::san:<email|dns|uri>:<pct-encoded>
            ::eku:<oid>

Resolution takes the presented certificate chain (leaf first) as a
resolution option, the way the draft's ``x509chain`` option does. The DID
resolves only if (1) the chain verifies signature by signature and is
inside its validity window, (2) one CA certificate in the chain (not the
leaf) has the fingerprint in the DID, and (3) the leaf satisfies every
policy. The DID document carries the LEAF public key as a JsonWebKey2020.

Implemented subset (stated, not hidden): version 0; sha256/384/512
fingerprints; policies subject, san (email, dns, uri) and eku; ECDSA
P-256/P-384 chains (the testbed PKI is P-256). Revocation is an EXTRA
check this module adds through a caller-supplied CRL (set of serials or a
callable); the draft leaves revocation to the relying party.

IEEE 1609.2 certificates are not X.509: this parser does not accept them.
"""

import base64
import hashlib
from datetime import datetime, timezone
from typing import Callable, Iterable, List, Optional, Sequence, Union
from urllib.parse import quote, unquote

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

_HASHES = {"sha256": hashlib.sha256, "sha384": hashlib.sha384,
           "sha512": hashlib.sha512}
_SUBJECT_KEYS = {"CN": NameOID.COMMON_NAME, "L": NameOID.LOCALITY_NAME,
                 "ST": NameOID.STATE_OR_PROVINCE_NAME,
                 "O": NameOID.ORGANIZATION_NAME,
                 "OU": NameOID.ORGANIZATIONAL_UNIT_NAME,
                 "C": NameOID.COUNTRY_NAME, "STREET": NameOID.STREET_ADDRESS}
_SAN_TYPES = {"email": x509.RFC822Name, "dns": x509.DNSName,
              "uri": x509.UniformResourceIdentifier}
_CURVES = {"secp256r1": ("P-256", 32), "secp384r1": ("P-384", 48)}

Crl = Union[None, Iterable[int], Callable[[x509.Certificate], bool]]


class X509DIDError(ValueError):
    """Resolution / verification failure with a DID Core style code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _pct(value: str) -> str:
    # draft: values are percent-encoded; ':' must be, so it cannot split.
    return quote(value, safe="-._~")


def ca_fingerprint(cert: x509.Certificate, alg: str = "sha256") -> str:
    der = cert.public_bytes(serialization.Encoding.DER)
    return _b64u(_HASHES[alg](der).digest())


def build_did_x509(ca_cert: x509.Certificate, *, subject: Optional[dict] = None,
                   san: Optional[tuple] = None, eku: Optional[str] = None,
                   alg: str = "sha256") -> str:
    """Compose a did:x509 anchored on ``ca_cert`` with the given policies."""
    if not (subject or san or eku):
        raise ValueError("did:x509 needs at least one policy")
    did = f"did:x509:0:{alg}:{ca_fingerprint(ca_cert, alg)}"
    if subject:
        did += "::subject:" + ":".join(f"{k}:{_pct(v)}"
                                       for k, v in subject.items())
    if san:
        did += f"::san:{san[0]}:{_pct(san[1])}"
    if eku:
        did += f"::eku:{eku}"
    return did


def parse_did_x509(did: str) -> dict:
    if not isinstance(did, str) or not did.startswith("did:x509:"):
        raise X509DIDError("invalidDid", f"not a did:x509: {did!r}")
    head, *policies = did[len("did:x509:"):].split("::")
    parts = head.split(":")
    if len(parts) != 3 or parts[0] != "0":
        raise X509DIDError("invalidDid", "expected 0:<alg>:<fingerprint>")
    alg, fp = parts[1], parts[2]
    if alg not in _HASHES or not fp:
        raise X509DIDError("invalidDid", f"unsupported fingerprint alg {alg}")
    if not policies:
        raise X509DIDError("invalidDid", "did:x509 needs at least one policy")
    parsed = []
    for pol in policies:
        name, _, value = pol.partition(":")
        if not value:
            raise X509DIDError("invalidDid", f"empty policy {name!r}")
        if name == "subject":
            items = value.split(":")
            if len(items) % 2:
                raise X509DIDError("invalidDid", "subject needs key:value pairs")
            pairs = {}
            for k, v in zip(items[::2], items[1::2]):
                if k not in _SUBJECT_KEYS or k in pairs:
                    raise X509DIDError("invalidDid", f"bad subject key {k}")
                pairs[k] = unquote(v)
            parsed.append(("subject", pairs))
        elif name == "san":
            typ, _, v = value.partition(":")
            if typ not in _SAN_TYPES or not v:
                raise X509DIDError("invalidDid", f"bad san policy {value}")
            parsed.append(("san", (typ, unquote(v))))
        elif name == "eku":
            parsed.append(("eku", value))
        else:
            raise X509DIDError("invalidDid", f"unknown policy {name}")
    return {"alg": alg, "fingerprint": fp, "policies": parsed}


def _not_before(c):
    return getattr(c, "not_valid_before_utc", None) or \
        c.not_valid_before.replace(tzinfo=timezone.utc)


def _not_after(c):
    return getattr(c, "not_valid_after_utc", None) or \
        c.not_valid_after.replace(tzinfo=timezone.utc)


def _is_ca(c: x509.Certificate) -> bool:
    try:
        return c.extensions.get_extension_for_class(
            x509.BasicConstraints).value.ca
    except x509.ExtensionNotFound:
        return False


def _revoked(c: x509.Certificate, crl: Crl) -> bool:
    if crl is None:
        return False
    if callable(crl):
        return bool(crl(c))
    return c.serial_number in set(crl)


def verify_chain(chain: Sequence[x509.Certificate], *,
                 at: Optional[datetime] = None, crl: Crl = None) -> None:
    """Leaf-first chain: each cert signed by the next; the last self-signed.

    Raises X509DIDError on any failure; returns None when the chain holds.
    """
    if not chain:
        raise X509DIDError("invalidChain", "empty certificate chain")
    at = at or datetime.now(timezone.utc)
    for i, cert in enumerate(chain):
        if not (_not_before(cert) <= at <= _not_after(cert)):
            raise X509DIDError("expired",
                               f"certificate {i} outside validity at {at}")
        if _revoked(cert, crl):
            raise X509DIDError("revoked",
                               f"certificate {i} serial {cert.serial_number} "
                               "is on the CRL")
        issuer = chain[i + 1] if i + 1 < len(chain) else cert
        if i + 1 < len(chain) and not _is_ca(issuer):
            raise X509DIDError("invalidChain", f"issuer of {i} is not a CA")
        if cert.issuer != issuer.subject:
            raise X509DIDError("invalidChain", f"issuer name mismatch at {i}")
        try:
            issuer.public_key().verify(
                cert.signature, cert.tbs_certificate_bytes,
                ec.ECDSA(cert.signature_hash_algorithm))
        except (InvalidSignature, TypeError, AttributeError) as exc:
            raise X509DIDError("invalidChain",
                               f"bad signature on certificate {i}") from exc
    if _is_ca(chain[0]) and len(chain) > 1:
        raise X509DIDError("invalidChain", "leaf must not be a CA")


def _check_policies(leaf: x509.Certificate, policies) -> None:
    for name, value in policies:
        if name == "subject":
            for k, v in value.items():
                got = [a.value for a in
                       leaf.subject.get_attributes_for_oid(_SUBJECT_KEYS[k])]
                if got != [v]:
                    raise X509DIDError("policyMismatch",
                                       f"subject {k}={got} != {v!r}")
        elif name == "san":
            typ, v = value
            try:
                sans = leaf.extensions.get_extension_for_class(
                    x509.SubjectAlternativeName).value
            except x509.ExtensionNotFound:
                raise X509DIDError("policyMismatch", "leaf has no SAN") from None
            if v not in sans.get_values_for_type(_SAN_TYPES[typ]):
                raise X509DIDError("policyMismatch", f"san {typ}:{v} absent")
        elif name == "eku":
            try:
                ekus = leaf.extensions.get_extension_for_class(
                    x509.ExtendedKeyUsage).value
            except x509.ExtensionNotFound:
                raise X509DIDError("policyMismatch", "leaf has no EKU") from None
            if value not in [o.dotted_string for o in ekus]:
                raise X509DIDError("policyMismatch", f"eku {value} absent")


def leaf_jwk(cert: x509.Certificate) -> dict:
    pub = cert.public_key()
    if not isinstance(pub, ec.EllipticCurvePublicKey) or \
            pub.curve.name not in _CURVES:
        raise X509DIDError("invalidChain", "leaf key is not P-256/P-384")
    crv, size = _CURVES[pub.curve.name]
    nums = pub.public_numbers()
    return {"kty": "EC", "crv": crv,
            "x": _b64u(nums.x.to_bytes(size, "big")),
            "y": _b64u(nums.y.to_bytes(size, "big"))}


def resolve_did_x509(did: str, chain: Sequence[x509.Certificate], *,
                     at: Optional[datetime] = None, crl: Crl = None) -> dict:
    """Return the DID document dict, or raise X509DIDError."""
    parsed = parse_did_x509(did)
    if not chain:
        raise X509DIDError("invalidChain", "did:x509 needs the x509chain option")
    verify_chain(chain, at=at, crl=crl)
    cas = chain[1:] if len(chain) > 1 else chain
    if parsed["fingerprint"] not in {ca_fingerprint(c, parsed["alg"])
                                     for c in cas}:
        raise X509DIDError("caFingerprintMismatch",
                           "no CA certificate in the chain has the DID's "
                           "fingerprint")
    _check_policies(chain[0], parsed["policies"])
    vm_id = f"{did}#key-1"
    return {
        "@context": ["https://www.w3.org/ns/did/v1",
                     "https://w3id.org/security/suites/jws-2020/v1"],
        "id": did,
        "verificationMethod": [{"id": vm_id, "type": "JsonWebKey2020",
                                "controller": did,
                                "publicKeyJwk": leaf_jwk(chain[0])}],
        "assertionMethod": [vm_id],
        "authentication": [vm_id],
    }


def chain_to_x5c(chain: Sequence[x509.Certificate]) -> List[str]:
    return [base64.b64encode(c.public_bytes(serialization.Encoding.DER))
            .decode() for c in chain]


def x5c_to_chain(x5c: Sequence[str]) -> List[x509.Certificate]:
    try:
        return [x509.load_der_x509_certificate(base64.b64decode(s))
                for s in x5c]
    except Exception as exc:
        raise X509DIDError("invalidChain", "undecodable x5c entry") from exc


# Exported for tests that want an EKU constant.
EKU_CLIENT_AUTH = ExtendedKeyUsageOID.CLIENT_AUTH.dotted_string
