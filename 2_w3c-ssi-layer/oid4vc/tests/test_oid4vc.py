#!/usr/bin/env python3
"""
WP 3.4 (P10): OpenID4VCI (pre-authorized code) and OpenID4VP (DCQL, direct_post,
direct_post.jwt) over stdlib HTTP on 127.0.0.1. Happy paths and negative cells;
every negative asserts the specific status and error code. No external network.
"""

import json
import os
import sys
import time

import pytest
from eth_account import Account

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import oid4vc_scenario as S  # noqa: E402
from oid4vc_common import jwe_encrypt  # noqa: E402
from oid4vci_issuer import PRE_AUTH_GRANT  # noqa: E402
from oid4vc_wallet import Wallet, WalletError  # noqa: E402


@pytest.fixture(scope="module")
def issuer():
    i = S.make_issuer().start()
    yield i
    i.stop()


@pytest.fixture(scope="module")
def gate():
    g = S.make_gate().start()
    yield g
    g.stop()


@pytest.fixture
def wallet():
    return Wallet(Account.create().key)


def _md(wallet, issuer):
    return wallet.fetch_metadata(issuer.id)


def _token(wallet, issuer, tx_code=None, claims=None):
    offer = issuer.create_offer(S.ENDORSEMENT_CFG, claims or S.endorsement_claims(), tx_code=tx_code)
    md = _md(wallet, issuer)
    r = wallet.token(md["as"]["token_endpoint"], offer["grants"][PRE_AUTH_GRANT]["pre-authorized_code"], tx_code)
    assert r.status == 200, r.text
    return md, r.json()["access_token"]


def _cred_err(r):
    return r.status, r.json().get("error")


@pytest.fixture
def holder(issuer, wallet):
    """A wallet holding the X1 endorsement and the licence."""
    wallet.receive(issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims()))
    wallet.receive(issuer.create_offer(S.LICENCE_CFG, S.licence_claims()))
    return wallet


# ============================================================ OID4VCI happy paths
def test_metadata_documents(issuer, wallet):
    md = _md(wallet, issuer)
    i, a = md["issuer"], md["as"]
    assert i["credential_issuer"] == issuer.id and i["nonce_endpoint"].endswith("/nonce")
    cfg = i["credential_configurations_supported"][S.ENDORSEMENT_CFG]
    assert cfg["format"] == "dc+sd-jwt" and cfg["vct"] == S.ENDORSEMENT_VCT and cfg["scope"]
    assert cfg["proof_types_supported"]["jwt"]["proof_signing_alg_values_supported"] == ["ES256K"]
    assert a["issuer"] == issuer.id and PRE_AUTH_GRANT in a["grant_types_supported"]
    assert a["pre-authorized_grant_anonymous_access_supported"] is True


def test_vci_happy_path_by_reference_with_tx_code(issuer, wallet):
    offer = issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims("truck"), tx_code="4821")
    cred = wallet.receive(issuer.offer_uri(offer), tx_code="4821")
    assert cred.count("~") == 4  # JWT + 3 disclosures, no KB
    assert wallet.http.log == ["GET /offer", "GET /.well-known/openid-credential-issuer",
                               "GET /.well-known/oauth-authorization-server", "POST /token",
                               "POST /nonce", "POST /credential"]
    from sd_jwt import SdJwtVerifier
    p = SdJwtVerifier(trusted_issuers=[S.did_of(S.MINISTRY_KEY)], require_kb=False).verify(cred)
    assert p["vehicleClass"] == "truck" and p["cnf"]["jwk"] == wallet.holder.jwk
    assert p["sub"].lower().endswith(Account.from_key(wallet._key).address.lower()[2:])


def test_vci_happy_path_by_value_no_tx_code(issuer, wallet):
    wallet.receive(issuer.create_offer(S.LICENCE_CFG, S.licence_claims()))
    assert wallet.http.round_trips == 5 and wallet.credentials[0]["vct"] == S.LICENCE_VCT


def test_nonce_response_is_no_store(issuer, wallet):
    r = wallet.http.post(issuer.id + "/nonce")
    assert r.status == 200 and "no-store" in r.headers["cache-control"] and r.json()["c_nonce"]


# ============================================================ token endpoint negatives
def test_unknown_pre_authorized_code_rejected(issuer, wallet):
    r = wallet.token(issuer.id + "/token", "not-a-code")
    assert _cred_err(r) == (400, "invalid_grant")


def test_expired_pre_authorized_code_rejected(issuer, wallet):
    offer = issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims(), ttl_s=-1)
    r = wallet.token(issuer.id + "/token", offer["grants"][PRE_AUTH_GRANT]["pre-authorized_code"])
    assert _cred_err(r) == (400, "invalid_grant") and "expired" in r.json()["error_description"]


def test_reused_pre_authorized_code_rejected(issuer, wallet):
    offer = issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims())
    code = offer["grants"][PRE_AUTH_GRANT]["pre-authorized_code"]
    assert wallet.token(issuer.id + "/token", code).status == 200
    r = wallet.token(issuer.id + "/token", code)
    assert _cred_err(r) == (400, "invalid_grant") and "already used" in r.json()["error_description"]


def test_tx_code_mismatch_missing_and_unexpected(issuer, wallet):
    offer = issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims(), tx_code="4821")
    code = offer["grants"][PRE_AUTH_GRANT]["pre-authorized_code"]
    assert _cred_err(wallet.token(issuer.id + "/token", code, "0000")) == (400, "invalid_grant")
    assert _cred_err(wallet.token(issuer.id + "/token", code)) == (400, "invalid_request")
    # the right code still works after one wrong guess (below the burn limit)
    assert wallet.token(issuer.id + "/token", code, "4821").status == 200
    plain = issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims())
    r = wallet.token(issuer.id + "/token", plain["grants"][PRE_AUTH_GRANT]["pre-authorized_code"], "1234")
    assert _cred_err(r) == (400, "invalid_request")


def test_tx_code_guessing_burns_the_code(issuer, wallet):
    offer = issuer.create_offer(S.ENDORSEMENT_CFG, S.endorsement_claims(), tx_code="4821")
    code = offer["grants"][PRE_AUTH_GRANT]["pre-authorized_code"]
    for guess in ("0000", "1111", "2222"):
        assert _cred_err(wallet.token(issuer.id + "/token", code, guess)) == (400, "invalid_grant")
    r = wallet.token(issuer.id + "/token", code, "4821")
    assert _cred_err(r) == (400, "invalid_grant") and "already used" in r.json()["error_description"]


def test_wrong_grant_type_rejected(issuer, wallet):
    r = wallet.http.post(issuer.id + "/token", form={"grant_type": "authorization_code", "code": "x"})
    assert _cred_err(r) == (400, "unsupported_grant_type")


# ============================================================ credential endpoint negatives
def _proof_case(issuer, wallet, **proof_kw):
    md, at = _token(wallet, issuer)
    nonce = proof_kw.pop("nonce", None) or wallet.nonce(md["issuer"]["nonce_endpoint"])
    aud = proof_kw.pop("aud", issuer.id)
    proof = wallet.proof_jwt(aud, nonce, **proof_kw)
    return wallet.credential_request(md["issuer"]["credential_endpoint"], at, S.ENDORSEMENT_CFG, [proof])


def test_proof_wrong_aud_rejected(issuer, wallet):
    assert _cred_err(_proof_case(issuer, wallet, aud="http://127.0.0.1:1")) == (400, "invalid_proof")


def test_proof_wrong_typ_rejected(issuer, wallet):
    assert _cred_err(_proof_case(issuer, wallet, typ="JWT")) == (400, "invalid_proof")


def test_proof_unknown_nonce_rejected(issuer, wallet):
    assert _cred_err(_proof_case(issuer, wallet, nonce="made-up-nonce")) == (400, "invalid_nonce")


def test_proof_without_nonce_rejected(issuer, wallet):
    md, at = _token(wallet, issuer)
    r = wallet.credential_request(md["issuer"]["credential_endpoint"], at, S.ENDORSEMENT_CFG,
                                  [wallet.proof_jwt(issuer.id, None)])
    assert _cred_err(r) == (400, "invalid_proof")


def test_proof_stale_iat_rejected(issuer, wallet):
    assert _cred_err(_proof_case(issuer, wallet, iat=int(time.time()) - 3600)) == (400, "invalid_proof")


def test_proof_with_iss_under_anonymous_access_rejected(issuer, wallet):
    r = _proof_case(issuer, wallet, extra_claims={"iss": "some-client"})
    assert _cred_err(r) == (400, "invalid_proof")


def test_proof_alg_none_and_kid_plus_jwk_rejected(issuer, wallet):
    assert _cred_err(_proof_case(issuer, wallet, extra_header={"alg": "none"})) == (400, "invalid_proof")
    r = _proof_case(issuer, wallet, extra_header={"kid": "did:ethr:0x1#k"})
    assert _cred_err(r) == (400, "invalid_proof")


def test_proof_signed_by_other_key_rejected(issuer, wallet):
    md, at = _token(wallet, issuer)
    n = wallet.nonce(md["issuer"]["nonce_endpoint"])
    other = Wallet(Account.create().key)
    forged = other.proof_jwt(issuer.id, n, extra_header={"jwk": wallet.holder.jwk})  # claims wallet's key
    r = wallet.credential_request(md["issuer"]["credential_endpoint"], at, S.ENDORSEMENT_CFG, [forged])
    assert _cred_err(r) == (400, "invalid_proof")


def test_replayed_c_nonce_rejected(issuer, wallet):
    md, at1 = _token(wallet, issuer)
    n = wallet.nonce(md["issuer"]["nonce_endpoint"])
    r1 = wallet.credential_request(md["issuer"]["credential_endpoint"], at1, S.ENDORSEMENT_CFG,
                                   [wallet.proof_jwt(issuer.id, n)])
    assert r1.status == 200
    _, at2 = _token(wallet, issuer)
    r2 = wallet.credential_request(md["issuer"]["credential_endpoint"], at2, S.ENDORSEMENT_CFG,
                                   [wallet.proof_jwt(issuer.id, n)])  # same c_nonce, fresh proof
    assert _cred_err(r2) == (400, "invalid_nonce")


def test_access_token_checks(issuer, wallet):
    md, at = _token(wallet, issuer)
    ep = md["issuer"]["credential_endpoint"]
    n = wallet.nonce(md["issuer"]["nonce_endpoint"])
    assert _cred_err(wallet.credential_request(ep, "bogus", S.ENDORSEMENT_CFG,
                                               [wallet.proof_jwt(issuer.id, n)])) == (401, "invalid_token")
    r = wallet.credential_request(ep, at, S.LICENCE_CFG, [wallet.proof_jwt(issuer.id, n)])
    assert _cred_err(r) == (400, "invalid_credential_request")  # token was for the endorsement
    r = wallet.credential_request(ep, at, "NoSuchConfig", [wallet.proof_jwt(issuer.id, n)])
    assert _cred_err(r) == (400, "unknown_credential_configuration")
    n2 = wallet.nonce(md["issuer"]["nonce_endpoint"])
    assert wallet.credential_request(ep, at, S.ENDORSEMENT_CFG, [wallet.proof_jwt(issuer.id, n2)]).status == 200
    n3 = wallet.nonce(md["issuer"]["nonce_endpoint"])
    r = wallet.credential_request(ep, at, S.ENDORSEMENT_CFG, [wallet.proof_jwt(issuer.id, n3)])
    assert _cred_err(r) == (401, "invalid_token")  # one credential per token


# ============================================================ OID4VP happy paths
@pytest.mark.parametrize("by_reference", [False, True])
@pytest.mark.parametrize("mode", ["direct_post", "direct_post.jwt"])
def test_vp_gate_happy_path(gate, holder, by_reference, mode):
    url = gate.create_request(S.gate_dcql(), by_reference=by_reference, response_mode=mode)
    holder.http.log = []
    res = holder.present(url)
    assert res["verified"] is True
    assert res["credentials"]["corridor"]["claims"] == {"vehicleClass": "car", "corridorId": S.CORRIDOR_ID}
    assert "sponsorDid" not in json.dumps(res)
    expected = (["GET /request"] if by_reference else []) + ["POST /response", "GET /result"]
    assert holder.http.log == expected


def test_vp_two_credentials_endorsement_and_licence(gate, holder):
    res = holder.present(gate.create_request(S.gate_dcql(with_licence=True)))
    assert res["credentials"]["licence"]["claims"] == {"licenceClass": "5", "jurisdiction": "CA-BC"}
    assert "birthDate" not in json.dumps(res)


def test_signed_request_object_checked_by_wallet(gate, holder):
    url = gate.create_request(S.gate_dcql(), by_reference=True)
    req = holder.fetch_request(url)
    assert req["client_id"] == f"decentralized_identifier:{S.did_of(S.GATE_KEY)}"
    with pytest.raises(WalletError):  # request_uri is single fetch
        holder.fetch_request(url)
    # a request "by reference" that claims the gate's DID but is signed by another key
    from sd_jwt import sign_jws
    forged = sign_jws({"typ": "oauth-authz-req+jwt", "kid": f"{S.did_of(S.GATE_KEY)}#controller"},
                      req, Account.create().key)
    rid = "forged"
    gate.request_objects[rid] = forged
    with pytest.raises(WalletError, match="not signed by the client DID"):
        holder.fetch_request(f"openid4vp://?client_id={req['client_id']}&request_uri={gate.server.base_url}/request?id={rid}")


# ============================================================ OID4VP negatives
def _post(gate, holder, mode="direct_post", by_reference=False, **kw):
    req = holder.fetch_request(gate.create_request(S.gate_dcql(), by_reference=by_reference, response_mode=mode))
    return req, holder.post_response(req, holder.build_response(req, **kw))


def _vp_err(r):
    body = r.json()
    return r.status, body.get("error"), body.get("error_description", "").split(":")[0]


def test_vp_wrong_nonce_rejected(gate, holder):
    _, r = _post(gate, holder, nonce="stale-nonce")
    assert _vp_err(r) == (400, "invalid_request", "kb_wrong_nonce")


def test_vp_wrong_aud_rejected(gate, holder):
    _, r = _post(gate, holder, aud="redirect_uri:http://127.0.0.1:1/response")
    assert _vp_err(r) == (400, "invalid_request", "kb_wrong_aud")


def test_vp_aud_without_client_id_prefix_rejected(gate, holder):
    # OID4VP 14.8: the full Client Identifier, prefix included
    _, r = _post(gate, holder, by_reference=True, aud=S.did_of(S.GATE_KEY))
    assert _vp_err(r) == (400, "invalid_request", "kb_wrong_aud")


def test_vp_presented_to_another_verifier_replayed_here(gate, holder):
    other = S.make_gate().start()
    try:
        req_other = holder.fetch_request(other.create_request(S.gate_dcql()))
        form = holder.build_response(req_other)
        req_here = holder.fetch_request(gate.create_request(S.gate_dcql()))
        replay = {"vp_token": form["vp_token"], "state": req_here["state"]}
        r = holder.post_response(req_here, replay)
        assert _vp_err(r)[0:2] == (400, "invalid_request")
        assert _vp_err(r)[2] in ("kb_wrong_aud", "kb_wrong_nonce")
    finally:
        other.stop()


def test_vp_unknown_state_rejected(gate, holder):
    _, r = _post(gate, holder, state="no-such-state")
    assert _vp_err(r) == (400, "invalid_request", "unknown_state")


def test_vp_state_single_use(gate, holder):
    req = holder.fetch_request(gate.create_request(S.gate_dcql()))
    form = holder.build_response(req)
    assert holder.post_response(req, form).status == 200
    assert _vp_err(holder.post_response(req, form)) == (400, "invalid_request", "state_already_used")


def test_vp_expired_request_rejected(holder):
    g = S.make_gate(request_ttl_s=-1).start()
    try:
        _, r = _post(g, holder)
        assert _vp_err(r) == (400, "invalid_request", "request_expired")
    finally:
        g.stop()


def test_vp_under_disclosure_rejected(gate, holder):
    _, r = _post(gate, holder, disclose={"corridor": ["vehicleClass"]})
    assert _vp_err(r) == (400, "invalid_request", "dcql_unsatisfied")


def test_vp_over_disclosure_rejected(gate, holder):
    _, r = _post(gate, holder, disclose={"corridor": ["vehicleClass", "corridorId", "sponsorDid"]})
    assert _vp_err(r) == (400, "invalid_request", "over_disclosure")


def test_vp_missing_credential_query_rejected(gate, holder):
    req = holder.fetch_request(gate.create_request(S.gate_dcql(with_licence=True)))
    form = holder.build_response(req)
    vp = json.loads(form["vp_token"])
    del vp["licence"]
    r = holder.post_response(req, {"vp_token": json.dumps(vp), "state": req["state"]})
    assert _vp_err(r) == (400, "invalid_request", "dcql_unsatisfied")


def test_vp_wrong_credential_type_rejected(gate, holder):
    """The licence presented under the corridor query id: vct not requested."""
    req = holder.fetch_request(gate.create_request(S.gate_dcql()))
    lic = [c for c in holder.credentials if c["vct"] == S.LICENCE_VCT][0]["sd_jwt"]
    pres = holder.holder.present(lic, [], aud=req["client_id"], nonce=req["nonce"])
    r = holder.post_response(req, {"vp_token": json.dumps({"corridor": [pres]}), "state": req["state"]})
    assert _vp_err(r) == (400, "invalid_request", "dcql_unsatisfied")


def test_vp_without_key_binding_rejected(gate, holder):
    req = holder.fetch_request(gate.create_request(S.gate_dcql()))
    sd = holder.credentials[0]["sd_jwt"]
    pres = holder.holder.present(sd, ["vehicleClass", "corridorId"], aud=req["client_id"],
                                 nonce=req["nonce"], key_binding=False)
    r = holder.post_response(req, {"vp_token": json.dumps({"corridor": [pres]}), "state": req["state"]})
    assert _vp_err(r) == (400, "invalid_request", "missing_kb")


def test_vp_stolen_credential_rejected(gate, holder):
    """Another wallet presents the holder's SD-JWT with its own KB key."""
    thief = Wallet(Account.create().key)
    thief.credentials = list(holder.credentials)
    _, r = _post(gate, thief)
    assert _vp_err(r) == (400, "invalid_request", "bad_signature")


def test_vp_plaintext_when_encryption_required_rejected(gate, holder):
    req = holder.fetch_request(gate.create_request(S.gate_dcql(), response_mode="direct_post.jwt"))
    plain = dict(req, response_mode="direct_post")
    r = holder.post_response(req, holder.build_response(plain))
    assert _vp_err(r) == (400, "invalid_request", "response_mode_mismatch")


def test_vp_jwe_to_wrong_key_rejected(gate, holder):
    req = holder.fetch_request(gate.create_request(S.gate_dcql(), response_mode="direct_post.jwt"))
    from oid4vc_common import p256_keypair
    _, attacker_jwk = p256_keypair(req["client_metadata"]["jwks"]["keys"][0]["kid"])  # same kid, other key
    inner = json.loads(holder.build_response(dict(req, response_mode="direct_post"))["vp_token"])
    r = holder.post_response(req, {"response": jwe_encrypt({"vp_token": inner, "state": req["state"]}, attacker_jwk)})
    assert _vp_err(r) == (400, "invalid_request", "bad_jwe")


def test_vp_jwe_state_swap_rejected(gate, holder):
    req = holder.fetch_request(gate.create_request(S.gate_dcql(), response_mode="direct_post.jwt"))
    r = holder.post_response(req, holder.build_response(req, state="other-state"))
    assert _vp_err(r) == (400, "invalid_request", "state_mismatch")


def test_unsigned_request_client_id_must_match_response_uri(gate, holder):
    url = gate.create_request(S.gate_dcql())
    tampered = url.replace("client_id=redirect_uri%3A", "client_id=redirect_uri%3Ahttp%3A%2F%2Fevil")
    with pytest.raises(WalletError, match="client_id does not match"):
        holder.fetch_request(tampered)


def test_bench_runs_and_counts_round_trips():
    import bench_oid4vc
    out = bench_oid4vc.run(n=2, warmup=0)["cases"]
    assert out["vci_offer_by_value"]["round_trips"] == [5]
    assert out["vci_offer_by_ref_tx_code"]["round_trips"] == [6]
    assert out["vp_by_value_direct_post"]["round_trips"] == [2]
    assert out["vp_request_uri_signed_direct_post.jwt"]["round_trips"] == [3]
