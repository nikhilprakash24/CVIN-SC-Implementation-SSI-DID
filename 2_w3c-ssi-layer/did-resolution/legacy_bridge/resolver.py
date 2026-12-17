"""
LegacyBridgeResolver: did:web and did:x509 in front of the existing
DIDResolver, which it delegates to for every other method (ethr, nft, key,
mobi). did_resolver.py is not modified; DIDMethod.WEB there still answers
methodNotSupported when called directly.

Results are did_resolver.DIDResolutionResult objects, so callers see one
shape. ``cvinResolutionMode`` (a non-standard metadata property, see
did_resolver.py) is ``in-memory-web`` or ``x509-chain``.
"""

import os
import sys
from datetime import datetime
from typing import Optional, Sequence

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from did_resolver import (DIDDocument, DIDDocumentMetadata,  # noqa: E402
                          DIDResolutionMetadata, DIDResolutionResult,
                          DIDResolver, VerificationMethod, xml_datetime)

from .did_web import WebDIDError, WebDIDRegistry  # noqa: E402
from .did_x509 import X509DIDError, resolve_did_x509  # noqa: E402

MODE_WEB = "in-memory-web"
MODE_X509 = "x509-chain"
_VM_FIELDS = set(VerificationMethod.__dataclass_fields__)


def document_from_dict(d: dict) -> DIDDocument:
    vms = [VerificationMethod(**{k: v for k, v in vm.items()
                                 if k in _VM_FIELDS})
           for vm in d.get("verificationMethod", [])]
    return DIDDocument(
        context=list(d.get("@context", ["https://www.w3.org/ns/did/v1"])),
        id=d["id"], controller=d.get("controller"), verificationMethod=vms,
        authentication=list(d.get("authentication", [])),
        assertionMethod=list(d.get("assertionMethod", [])),
        alsoKnownAs=list(d.get("alsoKnownAs", [])))


def _error(code: str, msg: str) -> DIDResolutionResult:
    return DIDResolutionResult(
        didResolutionMetadata=DIDResolutionMetadata(
            retrieved=xml_datetime(), error=code, errorMessage=msg),
        didDocument=None, didDocumentMetadata=DIDDocumentMetadata())


class LegacyBridgeResolver:
    """Resolve did:web / did:x509 here; delegate other DIDs to ``base``."""

    def __init__(self, base: Optional[DIDResolver] = None,
                 web: Optional[WebDIDRegistry] = None, crl=None):
        self.base = base if base is not None else DIDResolver()
        self.web = web if web is not None else WebDIDRegistry()
        self.crl = crl

    def resolve(self, did: str, *, x509chain: Optional[Sequence] = None,
                at: Optional[datetime] = None) -> DIDResolutionResult:
        if isinstance(did, str) and did.startswith("did:web:"):
            try:
                doc = self.web.resolve_document(did)
            except WebDIDError as exc:
                return _error(exc.code, str(exc))
            mode = MODE_WEB
        elif isinstance(did, str) and did.startswith("did:x509:"):
            try:
                doc = resolve_did_x509(did, x509chain or [], at=at,
                                       crl=self.crl)
            except X509DIDError as exc:
                # Non-standard codes (revoked, expired, policyMismatch, ...)
                # are kept verbatim in errorMessage; error is invalidDid
                # for syntax and notFound for every chain/policy failure.
                code = "invalidDid" if exc.code == "invalidDid" else "notFound"
                return _error(code, f"{exc.code}: {exc}")
            mode = MODE_X509
        else:
            return self.base.resolve(did)
        return DIDResolutionResult(
            didResolutionMetadata=DIDResolutionMetadata(
                retrieved=xml_datetime(), cvinResolutionMode=mode),
            didDocument=document_from_dict(doc),
            didDocumentMetadata=DIDDocumentMetadata())
