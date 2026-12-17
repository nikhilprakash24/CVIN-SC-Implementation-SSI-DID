"""
did:web (W3C CCG did-method-web, SOURCES.md S67) over an IN-MEMORY web map.

No network: a WebDIDRegistry maps the HTTPS URL a did:web transforms to
(e.g. https://dmv.example/.well-known/did.json) onto a DID document dict.
"""

from typing import Dict, Optional
from urllib.parse import unquote


class WebDIDError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def web_did_to_url(did: str) -> str:
    """Method-specific id -> URL, per the did:web read algorithm."""
    if not isinstance(did, str) or not did.startswith("did:web:"):
        raise WebDIDError("invalidDid", f"not a did:web: {did!r}")
    parts = did[len("did:web:"):].split(":")
    if any(p == "" for p in parts):
        raise WebDIDError("invalidDid", f"empty did:web segment: {did}")
    host = unquote(parts[0])            # %3A encodes a port
    if "/" in host:
        raise WebDIDError("invalidDid", f"bad host in {did}")
    path = "/".join(unquote(p) for p in parts[1:])
    if path:
        return f"https://{host}/{path}/did.json"
    return f"https://{host}/.well-known/did.json"


class WebDIDRegistry:
    """The in-memory 'web': URL -> DID document dict."""

    def __init__(self):
        self._docs: Dict[str, dict] = {}

    def publish(self, did: str, document: dict) -> str:
        url = web_did_to_url(did)
        self._docs[url] = dict(document)
        return url

    def unpublish(self, did: str) -> None:
        self._docs.pop(web_did_to_url(did), None)

    def fetch(self, did: str) -> Optional[dict]:
        return self._docs.get(web_did_to_url(did))

    def resolve_document(self, did: str) -> dict:
        doc = self.fetch(did)
        if doc is None:
            raise WebDIDError("notFound",
                              f"no document at {web_did_to_url(did)}")
        if doc.get("id") != did:
            # did:web: the document id MUST match the DID.
            raise WebDIDError("invalidDidDocument",
                              f"document id {doc.get('id')!r} != {did}")
        return doc
