"""
WP 3.4 (P10): shared pieces for the OpenID4VCI / OpenID4VP prototype.

- a tiny stdlib HTTP server (ThreadingHTTPServer on 127.0.0.1, ephemeral port)
  with a route table, JSON and form bodies;
- an HTTP client (urllib) that counts round trips;
- compact JWE with ECDH-ES (direct key agreement) on P-256 and A128GCM / A256GCM
  (RFC 7516, RFC 7518 §4.6, §5.3), used for OpenID4VP direct_post.jwt (§8.3).

Plain HTTP on loopback only: the specs require TLS (OID4VP §14.6); this is a
local prototype, not a deployment.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Dict, Optional, Tuple

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HERE = os.path.dirname(os.path.abspath(__file__))
VC_DIR = os.path.join(os.path.dirname(HERE), "verifiable-credentials")
if VC_DIR not in sys.path:
    sys.path.insert(0, VC_DIR)

from sd_jwt import b64u, b64u_decode  # noqa: E402


class OAuthError(Exception):
    """An OAuth-style error: HTTP status + error code (+ description)."""

    def __init__(self, error: str, description: str = "", status: int = 400):
        super().__init__(f"{error}: {description}")
        self.error, self.description, self.status = error, description, status

    def body(self) -> Dict[str, str]:
        out = {"error": self.error}
        if self.description:
            # RFC 6749 §5.2 character set: printable ASCII minus '"' and '\'
            out["error_description"] = "".join(
                c for c in self.description if 0x20 <= ord(c) <= 0x7E and c not in '"\\')
        return out


class Request:
    def __init__(self, method: str, path: str, query: Dict[str, str],
                 headers: Dict[str, str], body: bytes):
        self.method, self.path, self.query, self.headers, self.body = method, path, query, headers, body

    def form(self) -> Dict[str, str]:
        ctype = self.headers.get("content-type", "")
        if not ctype.startswith("application/x-www-form-urlencoded"):
            raise OAuthError("invalid_request", "content type must be application/x-www-form-urlencoded")
        pairs = urllib.parse.parse_qsl(self.body.decode("utf-8"), keep_blank_values=True)
        out: Dict[str, str] = {}
        for k, v in pairs:
            if k in out:
                raise OAuthError("invalid_request", f"repeated parameter {k}")
            out[k] = v
        return out

    def json(self) -> Any:
        if not self.headers.get("content-type", "").startswith("application/json"):
            raise OAuthError("invalid_request", "content type must be application/json")
        try:
            return json.loads(self.body.decode("utf-8"))
        except ValueError:
            raise OAuthError("invalid_request", "body is not JSON") from None


# A handler returns (status, headers, body) where body is a dict (JSON) or str/bytes.
Handler = Callable[[Request], Tuple[int, Dict[str, str], Any]]


class LocalServer:
    """Route table over ThreadingHTTPServer, bound to 127.0.0.1 on an ephemeral port."""

    def __init__(self):
        self.routes: Dict[Tuple[str, str], Handler] = {}
        routes = self.routes

        class _H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):  # quiet
                pass

            def _dispatch(self, method):
                url = urllib.parse.urlsplit(self.path)
                n = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(n) if n else b""
                req = Request(method, url.path, dict(urllib.parse.parse_qsl(url.query)),
                              {k.lower(): v for k, v in self.headers.items()}, body)
                h = routes.get((method, url.path))
                try:
                    if h is None:
                        raise OAuthError("not_found", url.path, 404)
                    status, headers, payload = h(req)
                except OAuthError as e:
                    status, headers, payload = e.status, {"Cache-Control": "no-store"}, e.body()
                if isinstance(payload, (dict, list)):
                    data = json.dumps(payload).encode()
                    headers = {"Content-Type": "application/json", **headers}
                elif isinstance(payload, str):
                    data = payload.encode()
                else:
                    data = payload or b""
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                self._dispatch("GET")

            def do_POST(self):
                self._dispatch("POST")

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), _H)
        self.httpd.daemon_threads = True
        self.base_url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self._thread: Optional[threading.Thread] = None

    def route(self, method: str, path: str, handler: Handler) -> None:
        self.routes[(method, path)] = handler

    def start(self):
        self._thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()


class HttpResponse:
    def __init__(self, status: int, headers: Dict[str, str], body: bytes):
        self.status, self.headers, self.body = status, headers, body

    def json(self) -> Any:
        return json.loads(self.body.decode("utf-8"))

    @property
    def text(self) -> str:
        return self.body.decode("utf-8")


class HttpClient:
    """urllib client that counts HTTP round trips (one per request)."""

    def __init__(self):
        self.round_trips = 0
        self.log: list = []

    def request(self, method: str, url: str, form: Optional[Dict[str, str]] = None,
                json_body: Any = None, headers: Optional[Dict[str, str]] = None) -> HttpResponse:
        hdrs = dict(headers or {})
        data = None
        if form is not None:
            data = urllib.parse.urlencode(form).encode("utf-8")
            hdrs["Content-Type"] = "application/x-www-form-urlencoded"
        elif json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            hdrs["Content-Type"] = "application/json"
        elif method == "POST":
            data = b""
        req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
        self.round_trips += 1
        self.log.append(f"{method} {urllib.parse.urlsplit(url).path}")
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return HttpResponse(r.status, {k.lower(): v for k, v in r.headers.items()}, r.read())
        except urllib.error.HTTPError as e:
            return HttpResponse(e.code, {k.lower(): v for k, v in e.headers.items()}, e.read())

    def get(self, url, **kw):
        return self.request("GET", url, **kw)

    def post(self, url, **kw):
        return self.request("POST", url, **kw)


def now() -> int:
    return int(time.time())


# ------------------------------------------------------------------ JWE (ECDH-ES, P-256)
_ENC_BITS = {"A128GCM": 128, "A256GCM": 256}


def p256_keypair(kid: str) -> Tuple[ec.EllipticCurvePrivateKey, Dict[str, str]]:
    key = ec.generate_private_key(ec.SECP256R1())
    nums = key.public_key().public_numbers()
    jwk = {"kty": "EC", "crv": "P-256", "use": "enc", "alg": "ECDH-ES", "kid": kid,
           "x": b64u(nums.x.to_bytes(32, "big")), "y": b64u(nums.y.to_bytes(32, "big"))}
    return key, jwk


def _p256_pub(jwk: Dict[str, str]) -> ec.EllipticCurvePublicKey:
    if jwk.get("kty") != "EC" or jwk.get("crv") != "P-256":
        raise ValueError("P-256 EC JWK required")
    return ec.EllipticCurvePublicNumbers(int.from_bytes(b64u_decode(jwk["x"]), "big"),
                                         int.from_bytes(b64u_decode(jwk["y"]), "big"),
                                         ec.SECP256R1()).public_key()


def _concat_kdf(z: bytes, enc: str, apu: bytes, apv: bytes) -> bytes:
    """RFC 7518 §4.6.2: Concat KDF, SHA-256, AlgorithmID = enc (direct key agreement)."""
    bits = _ENC_BITS[enc]

    def lp(b: bytes) -> bytes:
        return len(b).to_bytes(4, "big") + b
    other = lp(enc.encode()) + lp(apu) + lp(apv) + bits.to_bytes(4, "big")
    return hashlib.sha256((1).to_bytes(4, "big") + z + other).digest()[: bits // 8]


def jwe_encrypt(payload: Dict[str, Any], recipient_jwk: Dict[str, str], enc: str = "A128GCM") -> str:
    if recipient_jwk.get("alg") != "ECDH-ES":
        raise ValueError("JWK alg must be ECDH-ES")
    eph = ec.generate_private_key(ec.SECP256R1())
    z = eph.exchange(ec.ECDH(), _p256_pub(recipient_jwk))
    en = eph.public_key().public_numbers()
    header = {"alg": "ECDH-ES", "enc": enc,
              "epk": {"kty": "EC", "crv": "P-256", "x": b64u(en.x.to_bytes(32, "big")),
                      "y": b64u(en.y.to_bytes(32, "big"))}}
    if "kid" in recipient_jwk:
        header["kid"] = recipient_jwk["kid"]
    protected = b64u(json.dumps(header, separators=(",", ":")).encode())
    cek = _concat_kdf(z, enc, b"", b"")
    iv = os.urandom(12)
    ct_tag = AESGCM(cek).encrypt(iv, json.dumps(payload).encode(), protected.encode("ascii"))
    return ".".join([protected, "", b64u(iv), b64u(ct_tag[:-16]), b64u(ct_tag[-16:])])


def jwe_decrypt(compact: str, key: ec.EllipticCurvePrivateKey, kid: str,
                accepted_enc=("A128GCM", "A256GCM")) -> Dict[str, Any]:
    parts = compact.split(".")
    if len(parts) != 5 or parts[1] != "":
        raise ValueError("not a compact ECDH-ES JWE")
    header = json.loads(b64u_decode(parts[0]))
    if header.get("alg") != "ECDH-ES" or header.get("enc") not in accepted_enc:
        raise ValueError("unsupported alg/enc")
    if header.get("kid") != kid:
        raise ValueError("kid does not match the request's key")
    z = key.exchange(ec.ECDH(), _p256_pub(header["epk"]))
    cek = _concat_kdf(z, header["enc"], b64u_decode(header.get("apu", "")),
                      b64u_decode(header.get("apv", "")))
    pt = AESGCM(cek).decrypt(b64u_decode(parts[2]), b64u_decode(parts[3]) + b64u_decode(parts[4]),
                             parts[0].encode("ascii"))
    return json.loads(pt)
