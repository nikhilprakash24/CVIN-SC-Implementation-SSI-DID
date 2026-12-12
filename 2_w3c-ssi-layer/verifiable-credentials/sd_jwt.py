#!/usr/bin/env python3
"""
SD-JWT (RFC 9901) with Key Binding, and SD-JWT VC, over secp256k1 (ES256K).

Work package 2.2 (idea P3). A second selective-disclosure format beside the
Data Integrity path in vc_issuer.py / vc_holder.py / vc_verifier.py, which is
left untouched. Sources: RFC 9901 (SOURCES.md S3); typ ``dc+sd-jwt`` and the
``vct`` claim follow the IETF SD-JWT VC draft; ES256K is RFC 8812.

Wire format (RFC 9901 §4, §5):

    SD-JWT     = <issuer JWT> "~" *(<disclosure> "~")
    SD-JWT+KB  = <issuer JWT> "~" *(<disclosure> "~") <KB-JWT>

Disclosure = base64url(UTF-8 JSON [salt, name, value]) for an object property
or [salt, value] for an array element. Digest = base64url(SHA-256(ASCII of
the disclosure string)). Digests live in ``_sd`` arrays or in
``{"...": digest}`` array elements; ``_sd_alg`` names the hash.

Signatures: ES256K = ECDSA over secp256k1 with SHA-256, JWS signature is the
raw 64-byte r||s. Signing uses libsecp256k1 (coincurve: RFC 6979, low-s);
verification uses ``cryptography`` and additionally rejects high-s (policy,
mirrors vc_issuer.check_signature_encoding; RFC 8812 does not require it).
ES256 (P-256) is accepted on verification only, so the RFC 9901 §5 example
verifies end to end (see tests/test_sd_jwt.py).

Issuer key resolution (RFC 9901 §7.1 step 2c): for an ``iss`` of the form
``did:ethr:[network:]0x<address>`` the key is either a ``jwk`` in the JOSE
header (its Ethereum address must equal the DID address) or recovered from the
ES256K signature (both recovery ids are tried; one must give the DID address).
Any other ``iss`` must have a JWK configured in ``issuer_keys``. This is the
offline, non-rotating did:ethr default, the same as the DI verifier's; key
rotation needs a resolver (not wired here).
"""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import coincurve
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from eth_utils import keccak

SD_JWT_VC_TYP = "dc+sd-jwt"
KB_JWT_TYP = "kb+jwt"
SD_ALG = "sha-256"
SECP256K1_N = int(
    "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16)
_CURVES = {"ES256K": ("secp256k1", ec.SECP256K1()), "ES256": ("P-256", ec.SECP256R1())}
_HASHES = {"sha-256": hashlib.sha256}


class SdJwtError(ValueError):
    """Verification failure; ``code`` is a stable machine-readable reason."""

    def __init__(self, code: str, message: str = ""):
        super().__init__(f"{code}: {message}" if message else code)
        self.code = code


# --------------------------------------------------------------- encoding
def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64u_decode(text: str) -> bytes:
    if not isinstance(text, str) or any(c in text for c in "=+/"):
        raise SdJwtError("bad_encoding", "not unpadded base64url")
    try:
        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    except Exception as exc:  # binascii.Error
        raise SdJwtError("bad_encoding", str(exc)) from None


def _json_b64u(obj: Any) -> str:
    return b64u(json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def _json_from_b64u(text: str) -> Any:
    try:
        return json.loads(b64u_decode(text).decode("utf-8"))
    except SdJwtError:
        raise
    except Exception as exc:
        raise SdJwtError("bad_json", str(exc)) from None


def hash_b64u(text: str, alg: str = SD_ALG) -> str:
    """base64url(H(US-ASCII bytes of text)) — disclosure digests and sd_hash."""
    if alg not in _HASHES:
        raise SdJwtError("unsupported_sd_alg", alg)
    return b64u(_HASHES[alg](text.encode("ascii")).digest())


def make_disclosure(name: Optional[str], value: Any, salt: Optional[str] = None) -> str:
    """Object-property disclosure if ``name`` is given, else array-element disclosure."""
    salt = salt if salt is not None else b64u(secrets.token_bytes(16))
    arr = [salt, value] if name is None else [salt, name, value]
    return _json_b64u(arr)


# --------------------------------------------------------------- keys / JWS
def _priv(private_key: Any) -> coincurve.PrivateKey:
    if isinstance(private_key, coincurve.PrivateKey):
        return private_key
    if isinstance(private_key, str):
        private_key = bytes.fromhex(private_key[2:] if private_key.startswith("0x") else private_key)
    return coincurve.PrivateKey(bytes(private_key))


def secp256k1_jwk(private_key: Any) -> Dict[str, str]:
    """Public JWK (RFC 8812) for a secp256k1 private key."""
    pub = _priv(private_key).public_key.format(compressed=False)
    return {"kty": "EC", "crv": "secp256k1", "x": b64u(pub[1:33]), "y": b64u(pub[33:65])}


def jwk_to_public(jwk: Dict[str, Any]) -> Tuple[str, ec.EllipticCurvePublicKey]:
    """Return (alg, public key) for an EC JWK on secp256k1 or P-256."""
    if not isinstance(jwk, dict) or jwk.get("kty") != "EC":
        raise SdJwtError("bad_jwk", "kty must be EC")
    for alg, (crv, curve) in _CURVES.items():
        if jwk.get("crv") == crv:
            x, y = b64u_decode(jwk.get("x", "")), b64u_decode(jwk.get("y", ""))
            if len(x) != 32 or len(y) != 32:
                raise SdJwtError("bad_jwk", "coordinate length")
            try:
                pub = ec.EllipticCurvePublicNumbers(
                    int.from_bytes(x, "big"), int.from_bytes(y, "big"), curve).public_key()
            except ValueError as exc:
                raise SdJwtError("bad_jwk", str(exc)) from None
            return alg, pub
    raise SdJwtError("bad_jwk", f"unsupported crv {jwk.get('crv')!r}")


def eth_address_from_jwk(jwk: Dict[str, Any]) -> str:
    alg, _ = jwk_to_public(jwk)
    if alg != "ES256K":
        raise SdJwtError("bad_jwk", "Ethereum address needs a secp256k1 key")
    return "0x" + keccak(b64u_decode(jwk["x"]) + b64u_decode(jwk["y"]))[-20:].hex()


def sign_jws(header: Dict[str, Any], payload: Dict[str, Any], private_key: Any) -> str:
    """Compact JWS, ES256K, raw r||s signature (low-s via libsecp256k1)."""
    header = {"alg": "ES256K", **header}
    signing_input = _json_b64u(header) + "." + _json_b64u(payload)
    sig = _priv(private_key).sign_recoverable(signing_input.encode("ascii"), hasher=_sha256)
    return signing_input + "." + b64u(sig[:64])


def _sha256(msg: bytes) -> bytes:
    return hashlib.sha256(msg).digest()


def parse_jws(compact: str) -> Tuple[Dict[str, Any], Dict[str, Any], str, bytes]:
    parts = compact.split(".") if isinstance(compact, str) else []
    if len(parts) != 3:
        raise SdJwtError("bad_jws", "expected three segments")
    header, payload = _json_from_b64u(parts[0]), _json_from_b64u(parts[1])
    if not isinstance(header, dict) or not isinstance(payload, dict):
        raise SdJwtError("bad_jws", "header and payload must be JSON objects")
    return header, payload, parts[0] + "." + parts[1], b64u_decode(parts[2])


def verify_jws_signature(header: Dict[str, Any], signing_input: str, sig: bytes,
                         jwk: Dict[str, Any], accepted_algs: Sequence[str]) -> None:
    alg = header.get("alg")
    if alg not in accepted_algs:  # "none" is never in the list
        raise SdJwtError("alg_not_accepted", repr(alg))
    key_alg, pub = jwk_to_public(jwk)
    if key_alg != alg:
        raise SdJwtError("alg_key_mismatch", f"{alg} header, {key_alg} key")
    if len(sig) != 64:
        raise SdJwtError("bad_signature", "signature must be 64 bytes r||s")
    r, s = int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")
    if alg == "ES256K" and not 1 <= s <= SECP256K1_N // 2:
        raise SdJwtError("bad_signature", "high-s signature (policy)")
    der = encode_dss_signature(r, s)
    if alg == "ES256K":  # libsecp256k1 (coincurve): faster than OpenSSL on this curve
        raw = b"\x04" + b64u_decode(jwk["x"]) + b64u_decode(jwk["y"])
        try:
            ok = coincurve.PublicKey(raw).verify(der, signing_input.encode("ascii"), hasher=_sha256)
        except Exception:
            ok = False
        if not ok:
            raise SdJwtError("bad_signature", "signature does not verify")
        return
    try:
        pub.verify(der, signing_input.encode("ascii"), ec.ECDSA(hashes.SHA256()))
    except InvalidSignature:
        raise SdJwtError("bad_signature", "signature does not verify") from None


def recover_es256k_jwks(signing_input: str, sig: bytes) -> List[Dict[str, str]]:
    """Both candidate public keys for an ES256K signature (recovery ids 0 and 1)."""
    out = []
    for rec in (0, 1):
        try:
            pub = coincurve.PublicKey.from_signature_and_message(
                sig + bytes([rec]), signing_input.encode("ascii"), hasher=_sha256)
        except Exception:
            continue
        raw = pub.format(compressed=False)
        out.append({"kty": "EC", "crv": "secp256k1", "x": b64u(raw[1:33]), "y": b64u(raw[33:65])})
    return out


def did_ethr_address(did: str) -> Optional[str]:
    if not isinstance(did, str) or not did.startswith("did:ethr:"):
        return None
    tail = did.split(":")[-1]
    if not (tail.startswith("0x") and len(tail) == 42):
        return None
    return tail.lower()


# --------------------------------------------------------------- issuer
class SdJwtIssuer:
    """Issues SD-JWT VCs (typ dc+sd-jwt) signed ES256K with a did:ethr key."""

    def __init__(self, private_key: Any, issuer_did: str, header_jwk: bool = False):
        self._key = _priv(private_key)
        self.issuer_did = issuer_did
        self.jwk = secp256k1_jwk(self._key)
        self.header_jwk = header_jwk

    def issue(self, vct: str, claims: Dict[str, Any], sd_claims: Iterable[str] = (),
              sd_array_elements: Optional[Dict[str, Iterable[int]]] = None,
              holder_jwk: Optional[Dict[str, Any]] = None, sub: Optional[str] = None,
              validity_s: Optional[int] = 30 * 86400, nbf: Optional[int] = None,
              iat: Optional[int] = None, decoys: int = 0,
              typ: str = SD_JWT_VC_TYP, salts: Optional[Dict[str, str]] = None) -> str:
        """
        Return ``<jwt>~<d1>~...~<dn>~``.

        sd_claims: top-level claim names made selectively disclosable.
        sd_array_elements: {array claim name: element indexes} made disclosable.
        decoys: number of decoy digests added to the top-level ``_sd``.
        """
        iat = int(time.time()) if iat is None else iat
        payload: Dict[str, Any] = {"iss": self.issuer_did, "iat": iat, "vct": vct}
        if sub is not None:
            payload["sub"] = sub
        if validity_s is not None:
            payload["exp"] = iat + validity_s
        if nbf is not None:
            payload["nbf"] = nbf
        if holder_jwk is not None:
            payload["cnf"] = {"jwk": holder_jwk}
        sd_claims = list(sd_claims)
        disclosures: List[str] = []
        digests: List[str] = []
        salts = salts or {}
        for name, value in claims.items():
            if name in ("_sd", "...", "_sd_alg") or name in payload:
                raise ValueError(f"reserved or registered claim name: {name}")
            idx = set((sd_array_elements or {}).get(name, ()))
            if idx:
                if not isinstance(value, list):
                    raise ValueError(f"{name} is not an array")
                arr = []
                for i, el in enumerate(value):
                    if i in idx:
                        d = make_disclosure(None, el)
                        disclosures.append(d)
                        arr.append({"...": hash_b64u(d)})
                    else:
                        arr.append(el)
                value = arr
            if name in sd_claims:
                d = make_disclosure(name, value, salts.get(name))
                disclosures.append(d)
                digests.append(hash_b64u(d))
            else:
                payload[name] = value
        digests += [hash_b64u(b64u(secrets.token_bytes(16))) for _ in range(decoys)]
        if digests:
            payload["_sd"] = sorted(digests)  # hides claim order (RFC 9901 §4.2.4.1)
        payload["_sd_alg"] = SD_ALG
        header: Dict[str, Any] = {"typ": typ}
        if self.header_jwk:
            header["jwk"] = self.jwk
        jwt = sign_jws(header, payload, self._key)
        return jwt + "~" + "".join(d + "~" for d in disclosures)


# --------------------------------------------------------------- holder
def split_sd_jwt(text: str) -> Tuple[str, List[str], Optional[str]]:
    """Split SD-JWT or SD-JWT+KB into (issuer JWT, disclosures, KB-JWT or None)."""
    if not isinstance(text, str) or "~" not in text:
        raise SdJwtError("bad_format", "no '~' separator")
    parts = text.split("~")
    jwt, kb = parts[0], parts[-1] or None
    return jwt, parts[1:-1], kb


def decode_disclosure(d: str) -> list:
    arr = _json_from_b64u(d)
    if not isinstance(arr, list) or len(arr) not in (2, 3) or not isinstance(arr[0], str):
        raise SdJwtError("bad_disclosure", "must be [salt, value] or [salt, name, value]")
    if len(arr) == 3 and not isinstance(arr[1], str):
        raise SdJwtError("bad_disclosure", "claim name must be a string")
    return arr


class SdJwtHolder:
    """Holds SD-JWTs and builds SD-JWT+KB presentations with an ES256K key."""

    def __init__(self, private_key: Any):
        self._key = _priv(private_key)
        self.jwk = secp256k1_jwk(self._key)

    def present(self, sd_jwt: str, disclose: Iterable[str], aud: str, nonce: str,
                disclose_values: Iterable[Any] = (), iat: Optional[int] = None,
                key_binding: bool = True) -> str:
        """
        Keep the disclosures whose claim name is in ``disclose`` (object
        properties) or whose value is in ``disclose_values`` (array elements),
        then append a KB-JWT over sd_hash, aud, nonce, iat.
        """
        jwt, all_disc, _ = split_sd_jwt(sd_jwt)
        names, values = set(disclose), list(disclose_values)
        keep = []
        for d in all_disc:
            arr = decode_disclosure(d)
            if (len(arr) == 3 and arr[1] in names) or (len(arr) == 2 and arr[1] in values):
                keep.append(d)
        sd = jwt + "~" + "".join(d + "~" for d in keep)
        if not key_binding:
            return sd
        alg = _json_from_b64u(jwt.split(".")[1]).get("_sd_alg", SD_ALG)
        kb_payload = {"iat": int(time.time()) if iat is None else iat, "aud": aud,
                      "nonce": nonce, "sd_hash": hash_b64u(sd, alg)}
        return sd + sign_jws({"typ": KB_JWT_TYP}, kb_payload, self._key)


# --------------------------------------------------------------- verifier
def _process(node: Any, digest_map: Dict[str, str], seen: set, used: set) -> Any:
    """RFC 9901 §7.1 step 3: replace digests with disclosed values, recursively."""
    if isinstance(node, dict):
        out: Dict[str, Any] = {}
        sd = node.get("_sd", [])
        if "_sd" in node and (not isinstance(sd, list) or not all(isinstance(x, str) for x in sd)):
            raise SdJwtError("bad_sd", "_sd must be an array of strings")
        for k, v in node.items():
            if k in ("_sd", "_sd_alg"):
                continue
            out[k] = _process(v, digest_map, seen, used)
        for dg in sd:
            if dg in seen:
                raise SdJwtError("duplicate_digest", dg)
            seen.add(dg)
            disc = digest_map.get(dg)
            if disc is None:
                continue  # undisclosed claim or decoy: ignored
            arr = decode_disclosure(disc)
            if len(arr) != 3:
                raise SdJwtError("bad_disclosure", "array-element disclosure under _sd")
            _, name, value = arr
            if name in ("_sd", "..."):
                raise SdJwtError("bad_disclosure", f"reserved claim name {name}")
            if name in out:
                raise SdJwtError("duplicate_claim", name)
            used.add(dg)
            out[name] = _process(value, digest_map, seen, used)
        return out
    if isinstance(node, list):
        out_list = []
        for el in node:
            if isinstance(el, dict) and len(el) == 1 and "..." in el and isinstance(el["..."], str):
                dg = el["..."]
                if dg in seen:
                    raise SdJwtError("duplicate_digest", dg)
                seen.add(dg)
                disc = digest_map.get(dg)
                if disc is None:
                    continue  # undisclosed element or decoy: removed
                arr = decode_disclosure(disc)
                if len(arr) != 2:
                    raise SdJwtError("bad_disclosure", "object disclosure in array position")
                used.add(dg)
                out_list.append(_process(arr[1], digest_map, seen, used))
            else:
                out_list.append(_process(el, digest_map, seen, used))
        return out_list
    return node


class SdJwtVerifier:
    """
    Verifies SD-JWT (+KB) presentations per RFC 9901 §7.1 and §7.3.

    issuer_keys: {iss: JWK} for issuers that are not did:ethr, or to pin a key.
    trusted_issuers: optional allow-list of ``iss`` values.
    """

    def __init__(self, issuer_keys: Optional[Dict[str, Dict[str, Any]]] = None,
                 trusted_issuers: Optional[Iterable[str]] = None,
                 expected_typ: Optional[str] = SD_JWT_VC_TYP,
                 accepted_algs: Sequence[str] = ("ES256K",),
                 require_kb: bool = True, kb_max_age_s: int = 300,
                 clock_skew_s: int = 30, require_exp: bool = True,
                 now: Optional[Callable[[], float]] = None):
        self.issuer_keys = dict(issuer_keys or {})
        self.trusted_issuers = set(trusted_issuers) if trusted_issuers is not None else None
        self.expected_typ = expected_typ
        self.accepted_algs = tuple(a for a in accepted_algs if a != "none")
        self.require_kb = require_kb
        self.kb_max_age_s = kb_max_age_s
        self.clock_skew_s = clock_skew_s
        self.require_exp = require_exp
        self._now = now or time.time

    def _issuer_jwk(self, header, payload, signing_input, sig) -> Dict[str, Any]:
        iss = payload.get("iss")
        if not isinstance(iss, str):
            raise SdJwtError("missing_iss")
        if self.trusted_issuers is not None and iss not in self.trusted_issuers:
            raise SdJwtError("untrusted_issuer", iss)
        if iss in self.issuer_keys:
            return self.issuer_keys[iss]
        addr = did_ethr_address(iss)
        if addr is None:
            raise SdJwtError("unknown_issuer_key", iss)
        if "jwk" in header:
            if eth_address_from_jwk(header["jwk"]) != addr:
                raise SdJwtError("issuer_key_mismatch", "header jwk is not the DID address")
            return header["jwk"]
        if header.get("alg") != "ES256K" or len(sig) != 64:
            raise SdJwtError("unknown_issuer_key", "no key to recover")
        for jwk in recover_es256k_jwks(signing_input, sig):
            if eth_address_from_jwk(jwk) == addr:
                return jwk
        raise SdJwtError("issuer_key_mismatch", "signature does not recover to the DID address")

    def verify(self, presentation: str, aud: Optional[str] = None,
               nonce: Optional[str] = None) -> Dict[str, Any]:
        """Return the Processed SD-JWT Payload; raise SdJwtError on any failure."""
        jwt, disclosures, kb = split_sd_jwt(presentation)
        header, payload, signing_input, sig = parse_jws(jwt)
        # §7.1 step 2: signature, issuer key, typ, _sd_alg
        verify_jws_signature(header, signing_input, sig,
                             self._issuer_jwk(header, payload, signing_input, sig),
                             self.accepted_algs)
        if self.expected_typ is not None and header.get("typ") != self.expected_typ:
            raise SdJwtError("bad_typ", repr(header.get("typ")))
        alg = payload.get("_sd_alg", SD_ALG)
        if alg not in _HASHES:
            raise SdJwtError("unsupported_sd_alg", repr(alg))
        # §7.1 step 3-5: disclosures
        digest_map: Dict[str, str] = {}
        for d in disclosures:
            dg = hash_b64u(d, alg)
            if dg in digest_map:
                raise SdJwtError("duplicate_disclosure", d[:16])
            digest_map[dg] = d
        used: set = set()
        processed = _process(payload, digest_map, set(), used)
        if set(digest_map) - used:
            raise SdJwtError("unreferenced_disclosure",
                             f"{len(set(digest_map) - used)} disclosure(s) not in the JWT")
        # §7.1 step 6: validity window
        now = self._now()
        if "exp" in processed:
            if not isinstance(processed["exp"], (int, float)) or now > processed["exp"] + self.clock_skew_s:
                raise SdJwtError("expired")
        elif self.require_exp:
            raise SdJwtError("missing_exp")
        if "nbf" in processed and now + self.clock_skew_s < processed["nbf"]:
            raise SdJwtError("not_yet_valid")
        if self.expected_typ == SD_JWT_VC_TYP and not isinstance(processed.get("vct"), str):
            raise SdJwtError("missing_vct")
        # §7.3: key binding (required by policy, not by presence)
        if kb is None:
            if self.require_kb:
                raise SdJwtError("missing_kb")
            return processed
        self._verify_kb(kb, jwt + "~" + "".join(d + "~" for d in disclosures),
                        processed, alg, aud, nonce, now)
        return processed

    def _verify_kb(self, kb, sd_part, processed, alg, aud, nonce, now) -> None:
        cnf = processed.get("cnf")
        if not isinstance(cnf, dict) or "jwk" not in cnf:
            raise SdJwtError("missing_cnf")
        kh, kp, k_input, k_sig = parse_jws(kb)
        verify_jws_signature(kh, k_input, k_sig, cnf["jwk"], self.accepted_algs)
        if kh.get("typ") != KB_JWT_TYP:
            raise SdJwtError("bad_kb_typ", repr(kh.get("typ")))
        iat = kp.get("iat")
        if not isinstance(iat, (int, float)):
            raise SdJwtError("kb_missing_iat")
        if iat > now + self.clock_skew_s or iat < now - self.kb_max_age_s:
            raise SdJwtError("kb_iat_out_of_window", f"iat={iat} now={int(now)}")
        if aud is None or kp.get("aud") != aud:
            raise SdJwtError("kb_wrong_aud", repr(kp.get("aud")))
        if nonce is None or kp.get("nonce") != nonce:
            raise SdJwtError("kb_wrong_nonce")
        if kp.get("sd_hash") != hash_b64u(sd_part, alg):
            raise SdJwtError("kb_bad_sd_hash")
