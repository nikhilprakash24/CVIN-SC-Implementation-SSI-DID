"""
WP 3.4 (P10): minimal OpenID4VP 1.0 Verifier for SD-JWT VC (dc+sd-jwt) with DCQL.

Two request styles (OID4VP 1.0 section in brackets):
  - by value, unsigned, client_id prefix `redirect_uri:` (the response_uri)  [5.9.3]
  - by reference (request_uri, GET), a Request Object signed ES256K by the
    gate's did:ethr key, client_id prefix `decentralized_identifier:`      [5.9.3, 5.10 not used]
Response modes: direct_post [8.2] and direct_post.jwt [8.3.1] (ECDH-ES P-256,
A128GCM/A256GCM, ephemeral key per request).

Endpoints:
  GET  /request?id=...   Request Object (typ oauth-authz-req+jwt)
  POST /response         Response URI
  GET  /result?response_code=...   front-end pickup after the same-device redirect

Verification of a response (8.6, B.3.6): state known and unused; response mode
as requested; vp_token keyed by the DCQL credential ids; each presentation
verified by SdJwtVerifier with aud = client_id and nonce = the request nonce;
vct in vct_values; the selectively disclosed claims must equal the claims the
DCQL query asked for (under- and over-disclosure both rejected; a local policy
that is stricter than 6.4, which only obliges the Wallet).
"""

from __future__ import annotations

import json
import secrets
import threading
import time
from urllib.parse import urlencode
from typing import Any, Dict, List, Optional

from oid4vc_common import LocalServer, OAuthError, Request, jwe_decrypt, p256_keypair
from sd_jwt import (SD_JWT_VC_TYP, SdJwtError, SdJwtVerifier, b64u_decode,
                    decode_disclosure, sign_jws, split_sd_jwt)

REQ_TYP = "oauth-authz-req+jwt"


class VpError(Exception):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail = code, detail


class Oid4vpVerifier:
    def __init__(self, trusted_issuers: List[str], verifier_key: Any = None,
                 verifier_did: Optional[str] = None, request_ttl_s: int = 300,
                 sd_verifier: Optional[SdJwtVerifier] = None):
        self.sd_verifier = sd_verifier or SdJwtVerifier(trusted_issuers=trusted_issuers)
        self.verifier_key, self.verifier_did = verifier_key, verifier_did
        self.request_ttl_s = request_ttl_s
        self._lock = threading.Lock()
        self.sessions: Dict[str, Dict[str, Any]] = {}    # by state
        self.request_objects: Dict[str, str] = {}         # by request id
        self.results: Dict[str, Dict[str, Any]] = {}      # by response_code
        self.server = LocalServer()
        self.response_uri = f"{self.server.base_url}/response"
        self.server.route("GET", "/request", self._get_request)
        self.server.route("POST", "/response", self._post_response)
        self.server.route("GET", "/result", self._get_result)

    def start(self):
        self.server.start()
        return self

    def stop(self):
        self.server.stop()

    # ------------------------------------------------------------ authorization request
    def create_request(self, dcql_query: Dict[str, Any], by_reference: bool = False,
                       response_mode: str = "direct_post") -> str:
        """Return the wallet invocation URL (openid4vp://?...)."""
        if response_mode not in ("direct_post", "direct_post.jwt"):
            raise ValueError(response_mode)
        state, nonce = secrets.token_urlsafe(16), secrets.token_urlsafe(16)
        if by_reference:
            if self.verifier_key is None:
                raise ValueError("signed requests need a verifier key and DID")
            client_id = f"decentralized_identifier:{self.verifier_did}"
        else:
            client_id = f"redirect_uri:{self.response_uri}"
        params: Dict[str, Any] = {
            "response_type": "vp_token", "response_mode": response_mode, "client_id": client_id,
            "response_uri": self.response_uri, "nonce": nonce, "state": state,
            "dcql_query": dcql_query,
        }
        meta: Dict[str, Any] = {"vp_formats_supported": {SD_JWT_VC_TYP: {
            "sd-jwt_alg_values": ["ES256K"], "kb-jwt_alg_values": ["ES256K"]}}}
        enc_key = None
        if response_mode == "direct_post.jwt":
            enc_key, jwk = p256_keypair(secrets.token_urlsafe(6))
            meta["jwks"] = {"keys": [jwk]}
            meta["encrypted_response_enc_values_supported"] = ["A128GCM", "A256GCM"]
        params["client_metadata"] = meta
        with self._lock:
            self.sessions[state] = {"nonce": nonce, "client_id": client_id, "dcql": dcql_query,
                                    "mode": response_mode, "enc_key": enc_key,
                                    "kid": enc_key and meta["jwks"]["keys"][0]["kid"],
                                    "exp": time.time() + self.request_ttl_s, "done": False}
        if by_reference:
            rid = secrets.token_urlsafe(12)
            ro = sign_jws({"typ": REQ_TYP, "kid": f"{self.verifier_did}#controller"},
                          {**params, "aud": "https://self-issued.me/v2", "iat": int(time.time())},
                          self.verifier_key)
            with self._lock:
                self.request_objects[rid] = ro
            q = {"client_id": client_id, "request_uri": f"{self.server.base_url}/request?id={rid}"}
        else:
            q = {k: (json.dumps(v) if isinstance(v, dict) else v) for k, v in params.items()}
        return "openid4vp://?" + urlencode(q)

    def _get_request(self, req: Request):
        with self._lock:
            ro = self.request_objects.pop(req.query.get("id", ""), None)  # one fetch
        if ro is None:
            raise OAuthError("not_found", "unknown request_uri", 404)
        return 200, {"Content-Type": "application/oauth-authz-req+jwt"}, ro

    # ------------------------------------------------------------ response endpoint
    def _post_response(self, req: Request):
        form = req.form()
        try:
            result = self.verify_response(form)
        except VpError as e:
            raise OAuthError("invalid_request", f"{e.code}: {e.detail}") from None
        code = secrets.token_urlsafe(16)
        with self._lock:
            self.results[code] = result
        return 200, {"Cache-Control": "no-store"}, {"redirect_uri": f"{self.server.base_url}/result?response_code={code}"}

    def _get_result(self, req: Request):
        with self._lock:
            r = self.results.pop(req.query.get("response_code", ""), None)
        if r is None:
            raise OAuthError("not_found", "unknown response_code", 404)
        return 200, {"Cache-Control": "no-store"}, r

    def _session(self, state: Optional[str]) -> Dict[str, Any]:
        with self._lock:
            s = self.sessions.get(state or "")
            if s is None:
                raise VpError("unknown_state")
            if s["done"]:
                raise VpError("state_already_used")
            s["done"] = True  # one response per request, success or failure
        if time.time() > s["exp"]:
            raise VpError("request_expired")
        return s

    def verify_response(self, form: Dict[str, str]) -> Dict[str, Any]:
        if "response" in form:  # direct_post.jwt
            # state is inside the JWE; find the session by trying the open encrypted sessions' kids
            jwe = form["response"]
            try:
                kid = json.loads(b64u_decode(jwe.split(".")[0])).get("kid")
            except Exception:
                raise VpError("bad_jwe") from None
            with self._lock:
                cand = [(st, s) for st, s in self.sessions.items() if s["kid"] == kid and kid]
            if not cand:
                raise VpError("unknown_state", "no request with this encryption key")
            st, s0 = cand[0]
            try:
                inner = jwe_decrypt(jwe, s0["enc_key"], s0["kid"])
            except Exception as e:
                raise VpError("bad_jwe", str(e)) from None
            if inner.get("state") != st:
                raise VpError("state_mismatch", "encrypted state does not match the key's request")
            s = self._session(st)
            vp_token = inner.get("vp_token")
        else:
            s = self._session(form.get("state"))
            if s["mode"] != "direct_post":
                raise VpError("response_mode_mismatch", "an encrypted response was required")
            if "error" in form:
                raise VpError("wallet_error", form["error"])
            try:
                vp_token = json.loads(form.get("vp_token", ""))
            except ValueError:
                raise VpError("bad_vp_token", "not JSON") from None
        return self._check_vp_token(vp_token, s)

    def _check_vp_token(self, vp_token: Any, s: Dict[str, Any]) -> Dict[str, Any]:
        queries = {q["id"]: q for q in s["dcql"]["credentials"]}
        if not isinstance(vp_token, dict) or set(vp_token) != set(queries):
            raise VpError("dcql_unsatisfied", "vp_token keys do not match the credential query ids")
        out: Dict[str, Any] = {}
        for qid, q in queries.items():
            pres = vp_token[qid]
            if not isinstance(pres, list) or len(pres) != 1 or not isinstance(pres[0], str):
                raise VpError("bad_vp_token", f"{qid}: exactly one presentation expected")
            if q.get("format") != SD_JWT_VC_TYP:
                raise VpError("unsupported_format", q.get("format", ""))
            try:
                payload = self.sd_verifier.verify(pres[0], aud=s["client_id"], nonce=s["nonce"])
            except SdJwtError as e:
                raise VpError(e.code, f"{qid}: {e}") from None
            vcts = q.get("meta", {}).get("vct_values")
            if vcts and payload.get("vct") not in vcts:
                raise VpError("dcql_unsatisfied", f"{qid}: vct not requested")
            disclosed = set()
            for d in split_sd_jwt(pres[0])[1]:
                arr = decode_disclosure(d)
                if len(arr) == 3:
                    disclosed.add(arr[1])
            asked = {c["path"][0] for c in q.get("claims", []) if len(c["path"]) == 1}
            if disclosed - asked:
                raise VpError("over_disclosure", f"{qid}: {sorted(disclosed - asked)}")
            if asked - disclosed:
                raise VpError("dcql_unsatisfied", f"{qid}: missing {sorted(asked - disclosed)}")
            for c in q.get("claims", []):
                if "values" in c and payload.get(c["path"][0]) not in c["values"]:
                    raise VpError("dcql_unsatisfied", f"{qid}: value of {c['path'][0]}")
            out[qid] = {"vct": payload["vct"], "iss": payload["iss"], "sub": payload.get("sub"),
                        "claims": {k: payload[k] for k in sorted(asked)}}
        return {"verified": True, "credentials": out}
