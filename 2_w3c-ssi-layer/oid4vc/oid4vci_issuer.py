"""
WP 3.4 (P10): minimal OpenID4VCI 1.0 Credential Issuer + Authorization Server,
pre-authorized code flow only, issuing SD-JWT VCs (format dc+sd-jwt) via
verifiable-credentials/sd_jwt.py.

Endpoints (OID4VCI 1.0 section in brackets):
  GET  /.well-known/openid-credential-issuer    issuer metadata        [12.2]
  GET  /.well-known/oauth-authorization-server  AS metadata (RFC 8414) [12.3]
  GET  /offer?id=...                            credential_offer_uri   [4.1.3]
  POST /token                                   pre-authorized_code    [6]
  POST /nonce                                   c_nonce                [7]
  POST /credential                              jwt proof              [8, F.1]

The issuer and the AS share one origin; `authorization_servers` is therefore
omitted from the metadata (12.2.4: then the issuer is its own AS).
"""

from __future__ import annotations

import secrets
import threading
import time
from typing import Any, Dict, Iterable, Optional

from oid4vc_common import LocalServer, OAuthError, Request, now
from sd_jwt import (SD_JWT_VC_TYP, SdJwtError, SdJwtIssuer, did_ethr_address,
                    eth_address_from_jwk, parse_jws, verify_jws_signature)

PRE_AUTH_GRANT = "urn:ietf:params:oauth:grant-type:pre-authorized_code"
PROOF_TYP = "openid4vci-proof+jwt"
NO_STORE = {"Cache-Control": "no-store"}


class CredentialConfig:
    def __init__(self, config_id: str, vct: str, sd_claims: Iterable[str], scope: str,
                 validity_s: int = 30 * 86400):
        self.config_id, self.vct, self.scope = config_id, vct, scope
        self.sd_claims = list(sd_claims)
        self.validity_s = validity_s

    def metadata(self) -> Dict[str, Any]:
        return {
            "format": SD_JWT_VC_TYP,
            "scope": self.scope,
            "vct": self.vct,
            "cryptographic_binding_methods_supported": ["jwk"],
            "credential_signing_alg_values_supported": ["ES256K"],
            "proof_types_supported": {"jwt": {"proof_signing_alg_values_supported": ["ES256K"]}},
            "credential_metadata": {"claims": [{"path": [c]} for c in self.sd_claims]},
        }


class Oid4vciIssuer:
    """Credential Issuer + AS. All state is in memory and guarded by one lock."""

    def __init__(self, issuer_key: Any, issuer_did: str, configs: Iterable[CredentialConfig],
                 code_ttl_s: int = 300, token_ttl_s: int = 300, nonce_ttl_s: int = 300,
                 proof_max_age_s: int = 300, clock_skew_s: int = 30, max_tx_code_tries: int = 3):
        self.sd_issuer = SdJwtIssuer(issuer_key, issuer_did)
        self.configs = {c.config_id: c for c in configs}
        self.code_ttl_s, self.token_ttl_s, self.nonce_ttl_s = code_ttl_s, token_ttl_s, nonce_ttl_s
        self.proof_max_age_s, self.clock_skew_s = proof_max_age_s, clock_skew_s
        self.max_tx_code_tries = max_tx_code_tries
        self._lock = threading.Lock()
        self.codes: Dict[str, Dict[str, Any]] = {}
        self.tokens: Dict[str, Dict[str, Any]] = {}
        self.nonces: Dict[str, float] = {}
        self.offers: Dict[str, Dict[str, Any]] = {}
        self.server = LocalServer()
        self.id = self.server.base_url  # Credential Issuer Identifier
        s = self.server
        s.route("GET", "/.well-known/openid-credential-issuer", self._issuer_metadata)
        s.route("GET", "/.well-known/oauth-authorization-server", self._as_metadata)
        s.route("GET", "/offer", self._offer_by_ref)
        s.route("POST", "/token", self._token)
        s.route("POST", "/nonce", self._nonce)
        s.route("POST", "/credential", self._credential)

    # ------------------------------------------------------------ lifecycle
    def start(self):
        self.server.start()
        return self

    def stop(self):
        self.server.stop()

    # ------------------------------------------------------------ offers (issuer back office)
    def create_offer(self, config_id: str, claims: Dict[str, Any], tx_code: Optional[str] = None,
                     ttl_s: Optional[int] = None) -> Dict[str, Any]:
        """Register a pre-authorized code for `claims` and return the Credential Offer object."""
        if config_id not in self.configs:
            raise KeyError(config_id)
        code = secrets.token_urlsafe(24)
        with self._lock:
            self.codes[code] = {"config_id": config_id, "claims": dict(claims), "tx_code": tx_code,
                                "exp": time.time() + (self.code_ttl_s if ttl_s is None else ttl_s),
                                "used": False, "tries": 0}
        grant: Dict[str, Any] = {"pre-authorized_code": code}
        if tx_code is not None:
            grant["tx_code"] = {"length": len(tx_code), "input_mode": "numeric" if tx_code.isdigit() else "text",
                                "description": "Code sent to the registered owner by a separate channel"}
        return {"credential_issuer": self.id, "credential_configuration_ids": [config_id],
                "grants": {PRE_AUTH_GRANT: grant}}

    def offer_uri(self, offer: Dict[str, Any]) -> str:
        oid = secrets.token_urlsafe(12)
        with self._lock:
            self.offers[oid] = offer
        return f"{self.id}/offer?id={oid}"

    # ------------------------------------------------------------ metadata
    def _issuer_metadata(self, req: Request):
        return 200, {}, {
            "credential_issuer": self.id,
            "credential_endpoint": f"{self.id}/credential",
            "nonce_endpoint": f"{self.id}/nonce",
            "credential_configurations_supported": {k: c.metadata() for k, c in self.configs.items()},
        }

    def _as_metadata(self, req: Request):
        return 200, {}, {
            "issuer": self.id,
            "token_endpoint": f"{self.id}/token",
            "grant_types_supported": [PRE_AUTH_GRANT],
            "pre-authorized_grant_anonymous_access_supported": True,
            "token_endpoint_auth_methods_supported": ["none"],
            "scopes_supported": sorted(c.scope for c in self.configs.values()),
        }

    def _offer_by_ref(self, req: Request):
        with self._lock:
            offer = self.offers.pop(req.query.get("id", ""), None)
        if offer is None:
            raise OAuthError("not_found", "unknown offer", 404)
        return 200, NO_STORE, offer

    # ------------------------------------------------------------ token endpoint (section 6)
    def _token(self, req: Request):
        f = req.form()
        if f.get("grant_type") != PRE_AUTH_GRANT:
            raise OAuthError("unsupported_grant_type", f.get("grant_type", ""))
        code = f.get("pre-authorized_code")
        if not code:
            raise OAuthError("invalid_request", "pre-authorized_code missing")
        with self._lock:
            entry = self.codes.get(code)
            if entry is None:
                raise OAuthError("invalid_grant", "unknown pre-authorized_code")
            if entry["used"]:
                raise OAuthError("invalid_grant", "pre-authorized_code already used")
            if time.time() > entry["exp"]:
                raise OAuthError("invalid_grant", "pre-authorized_code expired")
            expected = entry["tx_code"]
            if expected is None and "tx_code" in f:
                raise OAuthError("invalid_request", "tx_code not expected")
            if expected is not None:
                if "tx_code" not in f:
                    raise OAuthError("invalid_request", "tx_code required")
                if not secrets.compare_digest(f["tx_code"], expected):
                    entry["tries"] += 1
                    if entry["tries"] >= self.max_tx_code_tries:
                        entry["used"] = True  # burn the code after repeated guesses
                    raise OAuthError("invalid_grant", "wrong tx_code")
            entry["used"] = True  # single use (4.1.1)
            token = secrets.token_urlsafe(32)
            self.tokens[token] = {"config_id": entry["config_id"], "claims": entry["claims"],
                                  "exp": time.time() + self.token_ttl_s, "used": False}
        return 200, NO_STORE, {"access_token": token, "token_type": "Bearer",
                               "expires_in": self.token_ttl_s}

    # ------------------------------------------------------------ nonce endpoint (section 7)
    def _nonce(self, req: Request):
        n = secrets.token_urlsafe(24)
        with self._lock:
            self.nonces[n] = time.time() + self.nonce_ttl_s
        return 200, NO_STORE, {"c_nonce": n}

    # ------------------------------------------------------------ credential endpoint (section 8)
    def _credential(self, req: Request):
        auth = req.headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            raise OAuthError("invalid_token", "bearer token required", 401)
        token = auth[7:]
        with self._lock:
            t = self.tokens.get(token)
            if t is None or t["used"] or time.time() > t["exp"]:
                raise OAuthError("invalid_token", "unknown, used or expired access token", 401)
        body = req.json()
        if not isinstance(body, dict):
            raise OAuthError("invalid_credential_request", "body must be an object")
        cid = body.get("credential_configuration_id")
        if "credential_identifier" in body or not isinstance(cid, str):
            raise OAuthError("invalid_credential_request", "credential_configuration_id required")
        if cid not in self.configs:
            raise OAuthError("unknown_credential_configuration", cid)
        if cid != t["config_id"]:
            raise OAuthError("invalid_credential_request", "token not valid for this configuration")
        proofs = body.get("proofs")
        if not isinstance(proofs, dict) or list(proofs) != ["jwt"] \
                or not isinstance(proofs["jwt"], list) or len(proofs["jwt"]) != 1:
            raise OAuthError("invalid_proof", "exactly one jwt proof required (no batch issuance)")
        holder_jwk = self._check_proof(proofs["jwt"][0])
        with self._lock:
            if t["used"]:
                raise OAuthError("invalid_token", "access token already used", 401)
            t["used"] = True
        cfg = self.configs[cid]
        holder_did = f"did:ethr:{_chain_of(self.sd_issuer.issuer_did)}{eth_address_from_jwk(holder_jwk)}"
        cred = self.sd_issuer.issue(cfg.vct, t["claims"], sd_claims=cfg.sd_claims,
                                    holder_jwk=holder_jwk, sub=holder_did, validity_s=cfg.validity_s)
        return 200, NO_STORE, {"credentials": [{"credential": cred}]}

    def _check_proof(self, proof: Any) -> Dict[str, Any]:
        """OID4VCI Appendix F.1 / F.4. Returns the JWK the credential is bound to."""
        try:
            header, payload, signing_input, sig = parse_jws(proof)
        except (SdJwtError, ValueError, TypeError) as e:
            raise OAuthError("invalid_proof", f"malformed proof: {e}") from None
        if header.get("typ") != PROOF_TYP:
            raise OAuthError("invalid_proof", f"typ must be {PROOF_TYP}")
        if sum(k in header for k in ("jwk", "kid", "x5c")) != 1 or "jwk" not in header:
            raise OAuthError("invalid_proof", "exactly one key reference; only jwk is supported")
        try:
            verify_jws_signature(header, signing_input, sig, header["jwk"], ("ES256K",))
        except SdJwtError as e:
            raise OAuthError("invalid_proof", f"signature: {e.code}") from None
        if payload.get("aud") != self.id:
            raise OAuthError("invalid_proof", "aud is not the Credential Issuer Identifier")
        if "iss" in payload:  # F.1: omitted for anonymous pre-authorized access
            raise OAuthError("invalid_proof", "iss must be omitted for anonymous pre-authorized access")
        iat = payload.get("iat")
        t = time.time()
        if not isinstance(iat, (int, float)) or iat > t + self.clock_skew_s or iat < t - self.proof_max_age_s:
            raise OAuthError("invalid_proof", "iat missing or out of window")
        nonce = payload.get("nonce")
        if not isinstance(nonce, str):
            raise OAuthError("invalid_proof", "nonce missing")
        with self._lock:
            exp = self.nonces.pop(nonce, None)  # single use
        if exp is None or t > exp:
            raise OAuthError("invalid_nonce", "unknown, used or expired c_nonce")
        return header["jwk"]


def _chain_of(issuer_did: str) -> str:
    """'did:ethr:0x7a69:0xabc' -> '0x7a69:'; 'did:ethr:0xabc' -> ''."""
    parts = issuer_did.split(":")
    return parts[2] + ":" if len(parts) == 4 and did_ethr_address(issuer_did) else ""


__all__ = ["Oid4vciIssuer", "CredentialConfig", "PRE_AUTH_GRANT", "PROOF_TYP", "now"]
