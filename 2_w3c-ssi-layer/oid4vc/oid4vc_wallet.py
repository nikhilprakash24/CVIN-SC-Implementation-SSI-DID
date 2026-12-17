"""
WP 3.4 (P10): a wallet client that runs OpenID4VCI (pre-authorized code) and
OpenID4VP (DCQL, direct_post / direct_post.jwt) end to end over HTTP.

The wallet is honest by default. Tests reach the lower-level steps
(`token`, `credential_request`, `build_response`, ...) to send malformed
or hostile messages; every step returns the raw HTTP response.
"""

from __future__ import annotations

import json
import time
import urllib.parse
from typing import Any, Dict, List, Optional

from oid4vc_common import HttpClient, HttpResponse, jwe_encrypt
from oid4vci_issuer import PRE_AUTH_GRANT, PROOF_TYP
from sd_jwt import (SdJwtHolder, SdJwtVerifier, did_ethr_address, eth_address_from_jwk,
                    parse_jws, recover_es256k_jwks, sign_jws)
from oid4vp_verifier import REQ_TYP


class WalletError(Exception):
    def __init__(self, step: str, resp: Optional[HttpResponse] = None, detail: str = ""):
        self.step, self.resp = step, resp
        self.error = None
        if resp is not None:
            try:
                self.error = resp.json().get("error")
            except Exception:
                pass
        super().__init__(f"{step}: {resp.status if resp else ''} {self.error or ''} {detail}")


class Wallet:
    def __init__(self, holder_key: Any):
        self.holder = SdJwtHolder(holder_key)
        self._key = holder_key
        self.http = HttpClient()
        self.credentials: List[Dict[str, Any]] = []

    # ================================================================ OID4VCI
    def resolve_offer(self, offer_or_uri: Any) -> Dict[str, Any]:
        if isinstance(offer_or_uri, str):  # credential_offer_uri
            r = self.http.get(offer_or_uri)
            if r.status != 200:
                raise WalletError("offer", r)
            return r.json()
        return offer_or_uri

    def fetch_metadata(self, issuer: str) -> Dict[str, Any]:
        r = self.http.get(issuer + "/.well-known/openid-credential-issuer")
        if r.status != 200:
            raise WalletError("issuer_metadata", r)
        md = r.json()
        if md.get("credential_issuer") != issuer:  # OID4VCI 12.2.2
            raise WalletError("issuer_metadata", detail="credential_issuer mismatch")
        as_url = (md.get("authorization_servers") or [issuer])[0]
        r = self.http.get(as_url + "/.well-known/oauth-authorization-server")
        if r.status != 200:
            raise WalletError("as_metadata", r)
        asm = r.json()
        if asm.get("issuer") != as_url:  # RFC 8414 §3.3
            raise WalletError("as_metadata", detail="issuer mismatch")
        return {"issuer": md, "as": asm}

    def token(self, token_endpoint: str, code: str, tx_code: Optional[str] = None) -> HttpResponse:
        form = {"grant_type": PRE_AUTH_GRANT, "pre-authorized_code": code}
        if tx_code is not None:
            form["tx_code"] = tx_code
        return self.http.post(token_endpoint, form=form)

    def nonce(self, nonce_endpoint: str) -> str:
        r = self.http.post(nonce_endpoint)
        if r.status != 200 or "no-store" not in r.headers.get("cache-control", ""):
            raise WalletError("nonce", r)
        return r.json()["c_nonce"]

    def proof_jwt(self, aud: str, nonce: Optional[str], typ: str = PROOF_TYP,
                  iat: Optional[int] = None, extra_header: Optional[Dict] = None,
                  extra_claims: Optional[Dict] = None) -> str:
        header = {"typ": typ, "jwk": self.holder.jwk, **(extra_header or {})}
        payload: Dict[str, Any] = {"aud": aud, "iat": int(time.time()) if iat is None else iat}
        if nonce is not None:
            payload["nonce"] = nonce
        payload.update(extra_claims or {})
        return sign_jws(header, payload, self._key)

    def credential_request(self, endpoint: str, access_token: str, config_id: str,
                           proofs: List[str]) -> HttpResponse:
        return self.http.post(endpoint, json_body={"credential_configuration_id": config_id,
                                                   "proofs": {"jwt": proofs}},
                              headers={"Authorization": f"Bearer {access_token}"})

    def receive(self, offer_or_uri: Any, tx_code: Optional[str] = None) -> str:
        """Run the whole pre-authorized code flow; store and return the SD-JWT VC."""
        offer = self.resolve_offer(offer_or_uri)
        issuer = offer["credential_issuer"]
        md = self.fetch_metadata(issuer)
        grant = offer["grants"][PRE_AUTH_GRANT]
        if "tx_code" in grant and tx_code is None:
            raise WalletError("token", detail="offer requires a tx_code")
        r = self.token(md["as"]["token_endpoint"], grant["pre-authorized_code"], tx_code)
        if r.status != 200:
            raise WalletError("token", r)
        at = r.json()["access_token"]
        c_nonce = self.nonce(md["issuer"]["nonce_endpoint"])
        cid = offer["credential_configuration_ids"][0]
        r = self.credential_request(md["issuer"]["credential_endpoint"], at, cid,
                                    [self.proof_jwt(issuer, c_nonce)])
        if r.status != 200:
            raise WalletError("credential", r)
        cred = r.json()["credentials"][0]["credential"]
        # Wallet-side checks: issuer signature + key bound to our key.
        payload = SdJwtVerifier(require_kb=False).verify(cred)
        if payload.get("cnf", {}).get("jwk") != self.holder.jwk:
            raise WalletError("credential", detail="credential not bound to the wallet key")
        self.credentials.append({"sd_jwt": cred, "vct": payload["vct"], "config_id": cid})
        return cred

    # ================================================================ OID4VP
    def fetch_request(self, url: str) -> Dict[str, Any]:
        """Parse an openid4vp:// invocation; fetch and verify a Request Object if by reference."""
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        if "request_uri" not in q:
            req = {k: (json.loads(v) if k in ("dcql_query", "client_metadata") else v) for k, v in q.items()}
            if not req["client_id"].startswith("redirect_uri:"):
                raise WalletError("request", detail="unsigned request needs the redirect_uri prefix")
            if req["client_id"][len("redirect_uri:"):] != req.get("response_uri"):
                raise WalletError("request", detail="client_id does not match response_uri")
            return req
        r = self.http.get(q["request_uri"])
        if r.status != 200:
            raise WalletError("request_uri", r)
        header, payload, signing_input, sig = parse_jws(r.text)
        if header.get("typ") != REQ_TYP:
            raise WalletError("request", detail="Request Object typ")
        cid = payload.get("client_id", "")
        if cid != q.get("client_id") or not cid.startswith("decentralized_identifier:"):
            raise WalletError("request", detail="client_id mismatch or unsupported prefix")
        did = cid[len("decentralized_identifier:"):]
        if not str(header.get("kid", "")).startswith(did + "#"):
            raise WalletError("request", detail="kid is not a key of the client DID")
        addr = did_ethr_address(did)  # offline did:ethr resolution (default controller key)
        if header.get("alg") != "ES256K" or addr is None or not any(
                eth_address_from_jwk(j) == addr for j in recover_es256k_jwks(signing_input, sig)):
            raise WalletError("request", detail="Request Object not signed by the client DID")
        return payload

    def match_dcql(self, dcql: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Map each credential query id to (credential, claim names to disclose)."""
        out = {}
        for q in dcql["credentials"]:
            vcts = q.get("meta", {}).get("vct_values", [])
            cand = [c for c in self.credentials if q.get("format") == "dc+sd-jwt" and c["vct"] in vcts]
            if not cand:
                raise WalletError("dcql", detail=f"no credential for {q['id']}")
            names = []
            for c in q.get("claims", []):
                if len(c["path"]) != 1:
                    raise WalletError("dcql", detail="only top-level claim paths are supported")
                names.append(c["path"][0])
            out[q["id"]] = {"sd_jwt": cand[0]["sd_jwt"], "disclose": names}
        return out

    def build_response(self, req: Dict[str, Any], disclose: Optional[Dict[str, List[str]]] = None,
                       aud: Optional[str] = None, nonce: Optional[str] = None,
                       state: Optional[str] = None) -> Dict[str, str]:
        """Form body for the Response URI. Overrides exist for negative tests only."""
        matched = self.match_dcql(req["dcql_query"])
        vp_token = {}
        for qid, m in matched.items():
            names = (disclose or {}).get(qid, m["disclose"])
            vp_token[qid] = [self.holder.present(m["sd_jwt"], names,
                                                 aud=req["client_id"] if aud is None else aud,
                                                 nonce=req["nonce"] if nonce is None else nonce)]
        st = req.get("state") if state is None else state
        if req.get("response_mode") == "direct_post.jwt":
            meta = req["client_metadata"]
            jwk = meta["jwks"]["keys"][0]
            enc = "A256GCM" if "A256GCM" in meta.get("encrypted_response_enc_values_supported", []) else "A128GCM"
            return {"response": jwe_encrypt({"vp_token": vp_token, "state": st}, jwk, enc)}
        return {"vp_token": json.dumps(vp_token), "state": st}

    def post_response(self, req: Dict[str, Any], form: Dict[str, str]) -> HttpResponse:
        return self.http.post(req["response_uri"], form=form)

    def present(self, url: str, follow_redirect: bool = True) -> Dict[str, Any]:
        """Run the whole presentation; return the verifier's result (after the redirect)."""
        req = self.fetch_request(url)
        r = self.post_response(req, self.build_response(req))
        if r.status != 200:
            raise WalletError("response", r)
        body = r.json()
        if follow_redirect and "redirect_uri" in body:
            r = self.http.get(body["redirect_uri"])
            if r.status != 200:
                raise WalletError("redirect", r)
            return r.json()
        return body


__all__ = ["Wallet", "WalletError"]
