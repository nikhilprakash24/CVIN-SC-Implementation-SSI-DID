#!/usr/bin/env python3
"""
W3C Bitstring Status List v1.0 — issuer side and codec
=====================================================

Implements https://www.w3.org/TR/vc-bitstring-status-list/ BESIDE the
thesis-defined ``CvinRevocationRegistry2024`` (vc_issuer.RevocationRegistry),
whose behaviour is unchanged.

- ``BitstringStatusList`` holds one bitstring for one ``statusPurpose``
  (``revocation`` = permanent, ``suspension`` = reversible) and one issuer.
- Indices are allocated uniformly at random from the unused positions, so a
  credential's index says nothing about its issuance order (herd privacy:
  a verifier fetching the list learns only that the holder is one of the
  list's entries).
- ``publish()`` returns a ``BitstringStatusListCredential`` signed with the
  issuer's existing DataIntegrity EIP-191 proof (vc_issuer._create_proof).
- ``encodedList`` = multibase base64url (prefix ``u``, no padding) of the
  GZIP-compressed bitstring. Bit order: index 0 is the left-most (most
  significant) bit of the first byte. Minimum length 131,072 bits (16 KB).

Verification lives in vc_verifier.CredentialVerifier (status type
``BitstringStatusListEntry``). Status-list credentials are resolved from an
in-memory map; there is no network fetch.

Author: Nikhil Prakash
Thesis: MASc, UBC ECE
"""

import base64
import gzip
import secrets
import uuid
from typing import Any, Dict, Optional

from vc_issuer import CVIN_CONTEXT, VC_CONTEXT_V2, utc_now_iso

ENTRY_TYPE = "BitstringStatusListEntry"
LIST_CREDENTIAL_TYPE = "BitstringStatusListCredential"
LIST_SUBJECT_TYPE = "BitstringStatusList"
MIN_BITS = 131_072  # spec: at least 16 KB uncompressed
SUPPORTED_PURPOSES = ("revocation", "suspension")


def encode_bitstring(bits: bytes) -> str:
    """GZIP then multibase base64url (no padding, prefix 'u')."""
    # mtime=0 makes the encoding deterministic for a given bitstring.
    compressed = gzip.compress(bits, mtime=0)
    return "u" + base64.urlsafe_b64encode(compressed).decode().rstrip("=")


def decode_bitstring(encoded: str) -> bytes:
    """Inverse of encode_bitstring. Raises ValueError on bad input."""
    if not isinstance(encoded, str) or not encoded.startswith("u"):
        raise ValueError("encodedList must be multibase base64url ('u')")
    body = encoded[1:]
    body += "=" * (-len(body) % 4)
    try:
        compressed = base64.urlsafe_b64decode(body)
        return gzip.decompress(compressed)
    except Exception as exc:  # binascii.Error, OSError, EOFError
        raise ValueError(f"encodedList does not decode: "
                         f"{type(exc).__name__}: {exc}") from None


def get_bit(bits: bytes, index: int) -> int:
    """Bit ``index``; index 0 is the left-most bit of the first byte."""
    return (bits[index // 8] >> (7 - index % 8)) & 1


class BitstringStatusList:
    """One issuer-held status bitstring for one statusPurpose."""

    def __init__(self, issuer, status_purpose: str = "revocation",
                 size: int = MIN_BITS, list_id: Optional[str] = None):
        if status_purpose not in SUPPORTED_PURPOSES:
            raise ValueError(f"unsupported statusPurpose {status_purpose!r}")
        if size < MIN_BITS or size % 8:
            raise ValueError(f"size must be a multiple of 8 and >= "
                             f"{MIN_BITS}, got {size}")
        self.issuer = issuer
        self.status_purpose = status_purpose
        self.size = size
        self.list_id = list_id or \
            f"{CVIN_CONTEXT}/status-list/{uuid.uuid4()}"
        self._bits = bytearray(size // 8)
        self._allocated: set = set()

    # -- allocation -----------------------------------------------------

    @property
    def herd_size(self) -> int:
        """Entries a fetch of this list hides one credential among."""
        return self.size

    @property
    def allocated(self) -> int:
        return len(self._allocated)

    def allocate(self) -> int:
        """A fresh uniformly random unused index."""
        if len(self._allocated) >= self.size:
            raise RuntimeError("status list is full")
        while True:
            index = secrets.randbelow(self.size)
            if index not in self._allocated:
                self._allocated.add(index)
                return index

    def entry(self, index: Optional[int] = None) -> Dict[str, Any]:
        """A BitstringStatusListEntry for credentialStatus."""
        if index is None:
            index = self.allocate()
        self._check_index(index)
        return {
            "id": f"{self.list_id}#{index}",
            "type": ENTRY_TYPE,
            "statusPurpose": self.status_purpose,
            "statusListIndex": str(index),
            "statusListCredential": self.list_id,
        }

    # -- bit operations -------------------------------------------------

    def _check_index(self, index: int) -> None:
        if not isinstance(index, int) or not 0 <= index < self.size:
            raise IndexError(f"index {index} outside 0..{self.size - 1}")

    def set(self, index: int) -> None:
        self._check_index(index)
        self._bits[index // 8] |= 1 << (7 - index % 8)

    def clear(self, index: int) -> None:
        """Clear a bit. Revocation is permanent, so only suspension clears."""
        if self.status_purpose == "revocation":
            raise ValueError("revocation is permanent; cannot clear")
        self._check_index(index)
        self._bits[index // 8] &= ~(1 << (7 - index % 8)) & 0xFF

    def get(self, index: int) -> int:
        self._check_index(index)
        return get_bit(self._bits, index)

    # Readable aliases
    def revoke(self, index: int) -> None:
        if self.status_purpose != "revocation":
            raise ValueError("not a revocation list")
        self.set(index)

    def suspend(self, index: int) -> None:
        if self.status_purpose != "suspension":
            raise ValueError("not a suspension list")
        self.set(index)

    def unsuspend(self, index: int) -> None:
        if self.status_purpose != "suspension":
            raise ValueError("not a suspension list")
        self.clear(index)

    @property
    def bits(self) -> bytes:
        return bytes(self._bits)

    # -- publication ----------------------------------------------------

    def publish(self) -> Dict[str, Any]:
        """The signed BitstringStatusListCredential for the current bits."""
        credential: Dict[str, Any] = {
            "@context": [VC_CONTEXT_V2],
            "id": self.list_id,
            "type": ["VerifiableCredential", LIST_CREDENTIAL_TYPE],
            "issuer": self.issuer.issuer_did,
            "validFrom": utc_now_iso(),
            "credentialSubject": {
                "id": f"{self.list_id}#list",
                "type": LIST_SUBJECT_TYPE,
                "statusPurpose": self.status_purpose,
                "encodedList": encode_bitstring(self.bits),
            },
        }
        credential["proof"] = self.issuer._create_proof(
            credential, proof_purpose="assertionMethod")
        return credential
