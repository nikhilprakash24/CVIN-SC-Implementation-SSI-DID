#!/usr/bin/env python3
"""
WP 2.2 (P3): SD-JWT (RFC 9901) + KB and SD-JWT VC over ES256K (sd_jwt.py).

Positive path, RFC 9901 test vectors (recorded from the RFC text, offline),
and negative cells that must fail with a specific code. No network, no chain.
"""

import os
import sys
import time

import pytest
from eth_account import Account

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import sd_jwt  # noqa: E402
from sd_jwt import (SdJwtError, SdJwtHolder, SdJwtIssuer, SdJwtVerifier,  # noqa: E402
                    hash_b64u, make_disclosure, sign_jws, split_sd_jwt)
import bench_sd_jwt  # noqa: E402

CHAIN = "0x7a69"
AUD, NONCE = "BC-HWY-99-NB", "n-0001"
VCT = bench_sd_jwt.VCT

# RFC 9901 §5.2 SD-JWT+KB presentation, copied from the RFC text (ES256 / P-256).
RFC_PRESENTATION = (
    "eyJhbGciOiAiRVMyNTYiLCAidHlwIjogImV4YW1wbGUrc2Qtand0In0.eyJfc2QiOiBbIkNyUWU3"
    "UzVrcUJBSHQtbk1ZWGdjNmJkdDJTSDVhVFkxc1VfTS1QZ2tqUEkiLCAiSnpZakg0c3ZsaUgwUjNQ"
    "eUVNZmVadTZKdDY5dTVxZWhabzdGN0VQWWxTRSIsICJQb3JGYnBLdVZ1Nnh5bUphZ3ZrRnNGWEFi"
    "Um9jMkpHbEFVQTJCQTRvN2NJIiwgIlRHZjRvTGJnd2Q1SlFhSHlLVlFaVTlVZEdFMHc1cnREc3Ja"
    "emZVYW9tTG8iLCAiWFFfM2tQS3QxWHlYN0tBTmtxVlI2eVoyVmE1TnJQSXZQWWJ5TXZSS0JNTSIs"
    "ICJYekZyendzY002R242Q0pEYzZ2Vks4QmtNbmZHOHZPU0tmcFBJWmRBZmRFIiwgImdiT3NJNEVk"
    "cTJ4Mkt3LXc1d1BFemFrb2I5aFYxY1JEMEFUTjNvUUw5Sk0iLCAianN1OXlWdWx3UVFsaEZsTV8z"
    "Smx6TWFTRnpnbGhRRzBEcGZheVF3TFVLNCJdLCAiaXNzIjogImh0dHBzOi8vaXNzdWVyLmV4YW1w"
    "bGUuY29tIiwgImlhdCI6IDE2ODMwMDAwMDAsICJleHAiOiAxODgzMDAwMDAwLCAic3ViIjogInVz"
    "ZXJfNDIiLCAibmF0aW9uYWxpdGllcyI6IFt7Ii4uLiI6ICJwRm5kamtaX1ZDem15VGE2VWpsWm8z"
    "ZGgta284YUlLUWM5RGxHemhhVllvIn0sIHsiLi4uIjogIjdDZjZKa1B1ZHJ5M2xjYndIZ2VaOGto"
    "QXYxVTFPU2xlclAwVmtCSnJXWjAifV0sICJfc2RfYWxnIjogInNoYS0yNTYiLCAiY25mIjogeyJq"
    "d2siOiB7Imt0eSI6ICJFQyIsICJjcnYiOiAiUC0yNTYiLCAieCI6ICJUQ0FFUjE5WnZ1M09IRjRq"
    "NFc0dmZTVm9ISVAxSUxpbERsczd2Q2VHZW1jIiwgInkiOiAiWnhqaVdXYlpNUUdIVldLVlE0aGJT"
    "SWlyc1ZmdWVjQ0U2dDRqVDlGMkhaUSJ9fX0.MczwjBFGtzf-6WMT-hIvYbkb11NrV1WMO-jTijpM"
    "PNbswNzZ87wY2uHz-CXo6R04b7jYrpj9mNRAvVssXou1iw~WyJlbHVWNU9nM2dTTklJOEVZbnN4Q"
    "V9BIiwgImZhbWlseV9uYW1lIiwgIkRvZSJd~WyJBSngtMDk1VlBycFR0TjRRTU9xUk9BIiwgImFk"
    "ZHJlc3MiLCB7InN0cmVldF9hZGRyZXNzIjogIjEyMyBNYWluIFN0IiwgImxvY2FsaXR5IjogIkFu"
    "eXRvd24iLCAicmVnaW9uIjogIkFueXN0YXRlIiwgImNvdW50cnkiOiAiVVMifV0~WyIyR0xDNDJz"
    "S1F2ZUNmR2ZyeU5STjl3IiwgImdpdmVuX25hbWUiLCAiSm9obiJd~WyJsa2x4RjVqTVlsR1RQVW9"
    "2TU5JdkNBIiwgIlVTIl0~eyJhbGciOiAiRVMyNTYiLCAidHlwIjogImtiK2p3dCJ9.eyJub25jZS"
    "I6ICIxMjM0NTY3ODkwIiwgImF1ZCI6ICJodHRwczovL3ZlcmlmaWVyLmV4YW1wbGUub3JnIiwgIm"
    "lhdCI6IDE3NDg1MzcyNDQsICJzZF9oYXNoIjogIjBfQWYtMkItRWhMV1g1eWRoX3cyeHp3bU82aU"
    "02NkJfMlFDRWFuSTRmVVkifQ.T3SIus2OidNl41nmVkTZVCKKhOAX97aOldMyHFiYjHm261eLiJ1"
    "YiuONFiMN8QlCmYzDlBLAdPvrXh52KaLgUQ"
)
RFC_ISSUER_JWK = {"kty": "EC", "crv": "P-256",  # RFC 9901 Appendix A.5
                  "x": "b28d4MwZMjw8-00CG4xfnn9SLMVMM19SlqZpVb_uNtQ",
                  "y": "Xv5zWwuoaTgdS6hV43yI6gBwTnjukmFQQnJ_kCxzqk8"}


def _did(acct):
    return f"did:ethr:{CHAIN}:{acct.address}"


@pytest.fixture
def parties():
    ministry, vehicle = Account.create(), Account.create()
    iss = SdJwtIssuer(ministry.key, _did(ministry))
    holder = SdJwtHolder(vehicle.key)
    return ministry, vehicle, iss, holder


def _issue(iss, holder, vehicle, **kw):
    claims = kw.pop("claims", {"vehicleClass": "ev", "corridorId": AUD,
                               "sponsorDid": "did:ethr:0x7a69:0x00000000000000000000000000000000000000d1"})
    return iss.issue(VCT, claims, sd_claims=kw.pop("sd_claims", list(claims)),
                     holder_jwk=holder.jwk, sub=_did(vehicle), **kw)


def _verifier(iss, **kw):
    return SdJwtVerifier(trusted_issuers=[iss.issuer_did], **kw)


def _code(fn):
    with pytest.raises(SdJwtError) as ei:
        fn()
    return ei.value.code


def _signed(key, iss_did, extra):
    now = int(time.time())
    payload = {"iss": iss_did, "iat": now, "exp": now + 60, "vct": VCT, "_sd_alg": "sha-256", **extra}
    return sign_jws({"typ": "dc+sd-jwt"}, payload, key)


# ------------------------------------------------------------ RFC vectors
def test_rfc_disclosure_digest_vector():
    d = "WyJfMjZiYzRMVC1hYzZxMktJNmNCVzVlcyIsICJmYW1pbHlfbmFtZSIsICJNw7ZiaXVzIl0"
    assert hash_b64u(d) == "X9yH0Ajrdm1Oij4tWso9UzzKJvPoDxwmuEcO3XAdRC0"  # RFC 9901 §4.2.3
    assert sd_jwt.decode_disclosure(d) == ["_26bc4LT-ac6q2KI6cBW5es", "family_name", "Möbius"]
    # §4.2.2 array-element disclosure string, from its JSON as printed in the RFC.
    assert sd_jwt.b64u(b'["lklxF5jMYlGTPUovMNIvCA", "FR"]') == "WyJsa2x4RjVqTVlsR1RQVW92TU5JdkNBIiwgIkZSIl0"


def test_rfc_sd_hash_vector():
    jwt, discs, kb = split_sd_jwt(RFC_PRESENTATION)
    assert len(discs) == 4 and kb is not None
    assert hash_b64u(jwt + "~" + "".join(d + "~" for d in discs)) == \
        "0_Af-2B-EhLWX5ydh_w2xzwmO6iM66B_2QCEanI4fUY"


def test_rfc_presentation_verifies_end_to_end_es256():
    v = SdJwtVerifier(issuer_keys={"https://issuer.example.com": RFC_ISSUER_JWK},
                      expected_typ="example+sd-jwt", accepted_algs=("ES256",),
                      now=lambda: 1748537244)
    out = v.verify(RFC_PRESENTATION, aud="https://verifier.example.org", nonce="1234567890")
    assert out["given_name"] == "John" and out["family_name"] == "Doe"
    assert out["address"]["locality"] == "Anytown"
    assert out["nationalities"] == ["US"]  # one of two array elements disclosed
    assert "email" not in out and "_sd" not in out and "_sd_alg" not in out
    assert _code(lambda: v.verify(RFC_PRESENTATION, aud="https://verifier.example.org",
                                  nonce="other")) == "kb_wrong_nonce"
    # ES256K-only policy refuses the ES256 example.
    k = SdJwtVerifier(issuer_keys={"https://issuer.example.com": RFC_ISSUER_JWK},
                      expected_typ="example+sd-jwt", now=lambda: 1748537244)
    assert _code(lambda: k.verify(RFC_PRESENTATION, aud="https://verifier.example.org",
                                  nonce="1234567890")) == "alg_not_accepted"


# ------------------------------------------------------------ happy path
def test_happy_path_corridor_endorsement(parties):
    _, vehicle, iss, holder = parties
    cred = _issue(iss, holder, vehicle)
    pres = holder.present(cred, ["vehicleClass", "corridorId"], aud=AUD, nonce=NONCE)
    out = _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)
    assert out["vehicleClass"] == "ev" and out["corridorId"] == AUD
    assert "sponsorDid" not in out and out["vct"] == VCT and out["sub"] == _did(vehicle)
    assert out["cnf"]["jwk"] == holder.jwk
    header = sd_jwt.parse_jws(split_sd_jwt(cred)[0])[0]
    assert header == {"alg": "ES256K", "typ": "dc+sd-jwt"}


def test_signature_is_raw_64_byte_low_s(parties):
    _, vehicle, iss, holder = parties
    for _ in range(20):
        sig = sd_jwt.parse_jws(split_sd_jwt(_issue(iss, holder, vehicle))[0])[3]
        assert len(sig) == 64 and int.from_bytes(sig[32:], "big") <= sd_jwt.SECP256K1_N // 2


def test_high_s_twin_rejected(parties):
    _, vehicle, iss, holder = parties
    jwt = split_sd_jwt(_issue(iss, holder, vehicle, sd_claims=[]))[0]
    _, _, si, sig = sd_jwt.parse_jws(jwt)
    s = int.from_bytes(sig[32:], "big")
    twin = si + "." + sd_jwt.b64u(sig[:32] + (sd_jwt.SECP256K1_N - s).to_bytes(32, "big"))
    v = SdJwtVerifier(issuer_keys={iss.issuer_did: iss.jwk}, require_kb=False)
    assert v.verify(jwt + "~")["vehicleClass"] == "ev"
    assert _code(lambda: v.verify(twin + "~")) == "bad_signature"


def test_header_jwk_issuer_resolution(parties):
    ministry, vehicle, _, holder = parties
    iss = SdJwtIssuer(ministry.key, _did(ministry), header_jwk=True)
    pres = holder.present(_issue(iss, holder, vehicle), ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)["vehicleClass"] == "ev"
    other = SdJwtIssuer(Account.create().key, _did(ministry), header_jwk=True)  # claims ministry DID
    pres2 = holder.present(_issue(other, holder, vehicle), ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres2, aud=AUD, nonce=NONCE)) == "issuer_key_mismatch"


# ------------------------------------------------------------ negative cells
def test_tampered_disclosure_rejected(parties):
    _, vehicle, iss, holder = parties
    jwt, discs, _ = split_sd_jwt(_issue(iss, holder, vehicle))
    forged = []
    for d in discs:
        salt, name, value = sd_jwt.decode_disclosure(d)
        forged.append(make_disclosure(name, "emergency" if name == "vehicleClass" else value, salt))
    tampered = jwt + "~" + "".join(x + "~" for x in forged)
    pres = holder.present(tampered, ["vehicleClass"], aud=AUD, nonce=NONCE)  # holder re-signs KB
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "unreferenced_disclosure"


def test_disclosure_for_undeclared_claim_rejected(parties):
    _, vehicle, iss, holder = parties
    cred = _issue(iss, holder, vehicle, claims={"vehicleClass": "car", "corridorId": AUD},
                  sd_claims=["vehicleClass"])
    injected = cred + make_disclosure("exemptFromToll", True) + "~"
    pres = holder.present(injected, ["vehicleClass", "exemptFromToll"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "unreferenced_disclosure"


def test_missing_kb_rejected_when_required(parties):
    _, vehicle, iss, holder = parties
    sd_only = holder.present(_issue(iss, holder, vehicle), ["vehicleClass"], aud=AUD, nonce=NONCE,
                             key_binding=False)
    assert sd_only.endswith("~")
    assert _code(lambda: _verifier(iss).verify(sd_only, aud=AUD, nonce=NONCE)) == "missing_kb"
    # Policy, not presence, decides: a verifier that does not require KB accepts it.
    assert _verifier(iss, require_kb=False).verify(sd_only)["vehicleClass"] == "ev"


def test_wrong_audience_rejected(parties):
    _, vehicle, iss, holder = parties
    pres = holder.present(_issue(iss, holder, vehicle), ["vehicleClass"], aud="OTHER-GANTRY", nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "kb_wrong_aud"


def test_wrong_nonce_rejected(parties):
    _, vehicle, iss, holder = parties
    pres = holder.present(_issue(iss, holder, vehicle), ["vehicleClass"], aud=AUD, nonce="old")
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "kb_wrong_nonce"


def test_stale_and_future_kb_iat_rejected(parties):
    _, vehicle, iss, holder = parties
    cred = _issue(iss, holder, vehicle)
    v = _verifier(iss, kb_max_age_s=300)
    stale = holder.present(cred, ["vehicleClass"], aud=AUD, nonce=NONCE, iat=int(time.time()) - 400)
    assert _code(lambda: v.verify(stale, aud=AUD, nonce=NONCE)) == "kb_iat_out_of_window"
    future = holder.present(cred, ["vehicleClass"], aud=AUD, nonce=NONCE, iat=int(time.time()) + 120)
    assert _code(lambda: v.verify(future, aud=AUD, nonce=NONCE)) == "kb_iat_out_of_window"


def test_expired_and_not_yet_valid_rejected(parties):
    _, vehicle, iss, holder = parties
    now = int(time.time())
    old = _issue(iss, holder, vehicle, iat=now - 3600, validity_s=60)
    pres = holder.present(old, ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "expired"
    early = _issue(iss, holder, vehicle, nbf=now + 3600)
    pres = holder.present(early, ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "not_yet_valid"
    no_exp = _issue(iss, holder, vehicle, validity_s=None)
    pres = holder.present(no_exp, ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "missing_exp"


def test_signature_by_wrong_key_rejected(parties):
    _, vehicle, iss, holder = parties
    impostor = SdJwtIssuer(Account.create().key, iss.issuer_did)  # same iss, other key
    pres = holder.present(_issue(impostor, holder, vehicle), ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "issuer_key_mismatch"
    pinned = SdJwtVerifier(issuer_keys={iss.issuer_did: iss.jwk})
    assert _code(lambda: pinned.verify(pres, aud=AUD, nonce=NONCE)) == "bad_signature"
    # KB-JWT signed by a key other than cnf.jwk (stolen credential).
    thief = SdJwtHolder(Account.create().key)
    stolen = thief.present(_issue(iss, holder, vehicle), ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(stolen, aud=AUD, nonce=NONCE)) == "bad_signature"


def test_untrusted_issuer_rejected(parties):
    _, vehicle, iss, holder = parties
    rogue = SdJwtIssuer(Account.create().key, _did(Account.create()))
    pres = holder.present(_issue(rogue, holder, vehicle), ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "untrusted_issuer"


def test_duplicate_disclosure_rejected(parties):
    _, vehicle, iss, holder = parties
    sd_only = holder.present(_issue(iss, holder, vehicle), ["vehicleClass"], aud=AUD, nonce=NONCE,
                             key_binding=False)
    d = split_sd_jwt(sd_only)[1][0]
    v = _verifier(iss, require_kb=False)
    assert _code(lambda: v.verify(sd_only + d + "~")) == "duplicate_disclosure"


def test_duplicate_digest_in_signed_payload_rejected(parties):
    ministry, _, iss, _ = parties
    d = make_disclosure("vehicleClass", "ev")
    jwt = _signed(ministry.key, iss.issuer_did, {"_sd": [hash_b64u(d), hash_b64u(d)]})
    assert _code(lambda: _verifier(iss, require_kb=False).verify(jwt + "~" + d + "~")) == "duplicate_digest"


def test_disclosed_name_colliding_with_plain_claim_rejected(parties):
    ministry, _, iss, _ = parties
    d = make_disclosure("corridorId", "OTHER")
    jwt = _signed(ministry.key, iss.issuer_did, {"corridorId": AUD, "_sd": [hash_b64u(d)]})
    assert _code(lambda: _verifier(iss, require_kb=False).verify(jwt + "~" + d + "~")) == "duplicate_claim"


def test_reserved_claim_name_in_disclosure_rejected(parties):
    ministry, _, iss, _ = parties
    d = sd_jwt._json_b64u(["salt", "_sd", 1])
    jwt = _signed(ministry.key, iss.issuer_did, {"_sd": [hash_b64u(d)]})
    assert _code(lambda: _verifier(iss, require_kb=False).verify(jwt + "~" + d + "~")) == "bad_disclosure"


def test_wrong_typ_alg_none_and_sd_alg_rejected(parties):
    ministry, vehicle, iss, holder = parties
    pres = holder.present(_issue(iss, holder, vehicle, typ="JWT"), ["vehicleClass"], aud=AUD, nonce=NONCE)
    assert _code(lambda: _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)) == "bad_typ"
    jwt = split_sd_jwt(_issue(iss, holder, vehicle))[0]
    h, p, _, _ = sd_jwt.parse_jws(jwt)
    none_jwt = sd_jwt._json_b64u({**h, "alg": "none"}) + "." + jwt.split(".")[1] + "."
    pinned = SdJwtVerifier(issuer_keys={iss.issuer_did: iss.jwk}, require_kb=False)
    assert _code(lambda: pinned.verify(none_jwt + "~")) == "alg_not_accepted"
    assert _code(lambda: _verifier(iss, require_kb=False).verify(none_jwt + "~")) == "unknown_issuer_key"
    bad_alg = sign_jws({"typ": "dc+sd-jwt"}, {**p, "_sd_alg": "md5"}, ministry.key)
    assert _code(lambda: pinned.verify(bad_alg + "~")) == "unsupported_sd_alg"


def test_kb_sd_hash_mismatch_rejected(parties):
    _, vehicle, iss, holder = parties
    pres = holder.present(_issue(iss, holder, vehicle), ["vehicleClass", "corridorId"], aud=AUD, nonce=NONCE)
    jwt, discs, kb = split_sd_jwt(pres)
    dropped = jwt + "~" + discs[0] + "~" + kb  # verifier sees one disclosure, KB covered two
    assert _code(lambda: _verifier(iss).verify(dropped, aud=AUD, nonce=NONCE)) == "kb_bad_sd_hash"


def test_decoy_digests_ignored(parties):
    _, vehicle, iss, holder = parties
    cred = _issue(iss, holder, vehicle, decoys=5)
    payload = sd_jwt.parse_jws(split_sd_jwt(cred)[0])[1]
    assert len(payload["_sd"]) == 3 + 5 and payload["_sd"] == sorted(payload["_sd"])
    assert len(split_sd_jwt(cred)[1]) == 3  # decoys have no disclosure
    pres = holder.present(cred, ["vehicleClass"], aud=AUD, nonce=NONCE)
    out = _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)
    assert out["vehicleClass"] == "ev" and "corridorId" not in out and "sponsorDid" not in out


def test_array_element_disclosure(parties):
    _, vehicle, iss, holder = parties
    claims = {"vehicleClass": "car", "permittedLanes": ["L1", "L2", "HOV"]}
    cred = iss.issue(VCT, claims, sd_claims=["vehicleClass"], sd_array_elements={"permittedLanes": [0, 2]},
                     holder_jwk=holder.jwk)
    signed = sd_jwt.parse_jws(split_sd_jwt(cred)[0])[1]
    assert set(signed["permittedLanes"][0]) == {"..."} and signed["permittedLanes"][1] == "L2"
    pres = holder.present(cred, ["vehicleClass"], aud=AUD, nonce=NONCE, disclose_values=["HOV"])
    out = _verifier(iss).verify(pres, aud=AUD, nonce=NONCE)
    assert out["permittedLanes"] == ["L2", "HOV"]  # L1 hidden, L2 always disclosed


# ------------------------------------------------------------ X1 gate + comparison
def test_x1_gate_admits_and_learns_only_disclosed():
    ministry = Account.from_key(bench_sd_jwt.MINISTRY_KEY)
    mdid = f"did:ethr:{CHAIN}:{ministry.address}"
    vehicle = Account.create()
    hdid = _did(vehicle)
    iss, holder = SdJwtIssuer(ministry.key, mdid), SdJwtHolder(vehicle.key)
    claims = bench_sd_jwt.corridor_claims("truck", mdid)
    cred = iss.issue(VCT, claims, sd_claims=list(claims), holder_jwk=holder.jwk, sub=hdid)
    gate = bench_sd_jwt.SdJwtGate(mdid)
    n = gate.challenge()
    pres = holder.present(cred, bench_sd_jwt.DISCLOSE, aud=bench_sd_jwt.CORRIDOR_ID, nonce=n)
    d = gate.admit(pres, n, hdid)
    assert d["admitted"] and d["vehicleClass"] == "truck"
    assert d["learned"] == ["corridorId", "vehicleClass"]
    assert gate.admit(pres, n, hdid) == {"admitted": False, "reason": "unknown_or_used_nonce"}


def test_comparison_same_disclosures_both_paths():
    r = bench_sd_jwt.run(n=3)
    assert r["gate_learned_sd_jwt"] == r["gate_learned_di"] == sorted(bench_sd_jwt.DISCLOSE)
    for k in ("sd_jwt", "di_sd"):
        assert r[k]["disclosures_issued"] == 3 and r[k]["disclosures_presented"] == 2
    assert r["sd_jwt"]["presentation_bytes"] < r["di_sd"]["presentation_bytes"]
