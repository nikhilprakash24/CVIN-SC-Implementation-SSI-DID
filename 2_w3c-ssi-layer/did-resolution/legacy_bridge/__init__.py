"""
Legacy bridge (WP 1.2, IDEAS.md P13): did:web, did:x509 and an X.509 -> VC
bridge credential. New modules only; did_resolver.py and the vc_*.py layer
are not edited (their results of record stay stamped).

Public API (for WP 1.4, the used-car sale):

    from legacy_bridge import (issue_bridge_credential,
                               verify_bridge_credential, LegacyBridgeResolver)

Scope note: the testbed PKI (cv2x-testbed/identity/standard/pki_identity.py)
issues X.509 P-256 certificates, which is what this bridges. Real V2X
certificates follow IEEE 1609.2, which is NOT X.509; a production bridge
needs a 1609.2 adaptation of the chain parser (draft-birkholz-did-x509-03
is defined over X.509 only).
"""

from .did_web import WebDIDError, WebDIDRegistry, web_did_to_url
from .did_x509 import (X509DIDError, build_did_x509, ca_fingerprint,
                       resolve_did_x509, verify_chain)
from .bridge_issuer import (BRIDGE_CREDENTIAL_TYPE, BridgeVerificationResult,
                            issue_bridge_credential, make_bridge_signer,
                            verify_bridge_credential)
from .resolver import LegacyBridgeResolver

__all__ = [
    "WebDIDError", "WebDIDRegistry", "web_did_to_url", "X509DIDError",
    "build_did_x509", "ca_fingerprint", "resolve_did_x509", "verify_chain",
    "BRIDGE_CREDENTIAL_TYPE", "BridgeVerificationResult",
    "issue_bridge_credential", "make_bridge_signer",
    "verify_bridge_credential", "LegacyBridgeResolver",
]
