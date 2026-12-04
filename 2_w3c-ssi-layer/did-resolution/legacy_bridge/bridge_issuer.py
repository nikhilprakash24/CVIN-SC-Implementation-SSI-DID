"""
X.509 -> VC bridge credential (WP 1.2, IDEAS.md P13 / X3 legacy path).

A legacy CA (the testbed VehiclePKI_CA, X.509 P-256) vouches
"certificate serial S <-> vehicle DID D". The credential is signed by a
bridge-signer key whose certificate the same CA issued; its issuer is a
did:x509 anchored on the CA fingerprint with a subject-CN policy, so any
verifier that trusts the CA fingerprint can check it through the chain
carried in the proof (``x5c``). No blockchain read is needed.

Trust path (anchor -> vehicle DID), counted as signature checks:
  CA root --sig--> bridge-signer cert --sig--> bridge VC (names D)
  [+ CA root --sig--> vehicle cert, when the legacy cert is presented]

Proof format: ``CvinX509ChainSignature2026`` is a NON-STANDARD proof type of
this repository: ES256 (ECDSA P-256 / SHA-256, DER signature, base64url)
over the canonical JSON (sorted keys, compact separators) of the credential
without ``proof``, with the proof options except ``proofValue`` included
under the key ``proof``. It is not a W3C Data Integrity cryptosuite and is
not interoperable; a production version would use a JOSE/COSE VC with
``x5c`` or did:x509 + a registered cryptosuite.

The existing CredentialVerifier (vc_verifier.py) is NOT used: it verifies
secp256k1 / address-bound issuers and has no hook for a P-256 did:x509
issuer, so wiring it in would need a code change to a stamped module.
"""

import base64
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Iterable, Optional, Tuple

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from .did_x509 import (X509DIDError, _not_after, _not_before, build_did_x509,
                       ca_fingerprint, chain_to_x5c, parse_did_x509,
                       resolve_did_x509, verify_chain, x5c_to_chain)

BRIDGE_CREDENTIAL_TYPE = "LegacyCertificateBridgeCredential"
PROOF_TYPE = "CvinX509ChainSignature2026"
VC_V2 = "https://www.w3.org/ns/credentials/v2"
DEFAULT_SIGNER_CN = "CVIN-Bridge-Issuer"


def _b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _b64u_dec(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc)


def _canonical(vc: dict, proof_opts: dict) -> bytes:
    body = {k: v for k, v in vc.items() if k != "proof"}
    body["proof"] = {k: v for k, v in proof_opts.items() if k != "proofValue"}
    return json.dumps(body, sort_keys=True, separators=(",", ":")).encode()


def cert_sha256(cert: x509.Certificate) -> str:
    return _b64u(cert.fingerprint(hashes.SHA256()))


def make_bridge_signer(ca, common_name: str = DEFAULT_SIGNER_CN
                       ) -> Tuple[ec.EllipticCurvePrivateKey, x509.Certificate]:
    """Have the legacy CA enrol a bridge-signer key (P-256).

    Uses ``ca.issue_enrollment_certificate``, so the signer certificate is
    in ``ca.issued_certificates`` and revocable with ``ca.revoke_certificate``.
    """
    key = ec.generate_private_key(ec.SECP256R1())
    csr = x509.CertificateSigningRequestBuilder().subject_name(x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "CVIN Testbed"),
    ])).sign(key, hashes.SHA256())
    return key, ca.issue_enrollment_certificate(csr)


def issue_bridge_credential(ca, cert: x509.Certificate, vehicle_did: str, *,
                            signer: Optional[tuple] = None,
                            now: Optional[datetime] = None,
                            extra_claims: Optional[dict] = None) -> dict:
    """Issue a bridge VC: ``ca`` vouches that ``cert`` belongs to ``vehicle_did``.

    Args:
        ca: a VehiclePKI_CA (needs ``ca_certificate``, ``get_crl()`` and,
            when ``signer`` is None, ``issue_enrollment_certificate``).
        cert: the vehicle's legacy X.509 certificate, issued by ``ca``.
        vehicle_did: the DID the certificate is bound to (any method).
        signer: ``(private_key, signer_cert)`` from make_bridge_signer();
            a fresh signer is enrolled when omitted.
        now: issuance time (default: current UTC time).
        extra_claims: merged into ``credentialSubject`` (e.g. VIN hash).

    Raises X509DIDError if ``cert`` was not issued by ``ca``, is revoked,
    or is outside its validity window.
    """
    now = now or datetime.now(timezone.utc)
    crl = ca.get_crl()
    verify_chain([cert, ca.ca_certificate], at=now, crl=crl)
    key, signer_cert = signer or make_bridge_signer(ca)
    chain = [signer_cert, ca.ca_certificate]
    verify_chain(chain, at=now, crl=crl)
    cn = signer_cert.subject.get_attributes_for_oid(
        NameOID.COMMON_NAME)[0].value
    issuer = build_did_x509(ca.ca_certificate, subject={"CN": cn})
    valid_until = min(_not_after(cert), _not_after(signer_cert))
    subject = {
        "id": vehicle_did,
        "legacyCertificate": {
            "serialNumber": format(cert.serial_number, "x"),
            "subject": cert.subject.rfc4514_string(),
            "issuer": cert.issuer.rfc4514_string(),
            "sha256": cert_sha256(cert),
            "notAfter": _iso(_not_after(cert)),
            "caFingerprintSha256": ca_fingerprint(ca.ca_certificate),
        },
    }
    if extra_claims:
        subject.update(extra_claims)
    vc = {
        "@context": [VC_V2],
        "id": f"urn:uuid:{uuid.uuid4()}",
        "type": ["VerifiableCredential", BRIDGE_CREDENTIAL_TYPE],
        "issuer": issuer,
        "validFrom": _iso(now),
        "validUntil": _iso(valid_until),
        "credentialSubject": subject,
    }
    proof = {"type": PROOF_TYPE, "created": _iso(now),
             "verificationMethod": f"{issuer}#key-1",
             "proofPurpose": "assertionMethod",
             "x5c": chain_to_x5c(chain)}
    sig = key.sign(_canonical(vc, proof), ec.ECDSA(hashes.SHA256()))
    proof["proofValue"] = _b64u(sig)
    vc["proof"] = proof
    return vc


@dataclass
class BridgeVerificationResult:
    valid: bool
    reason: str = "ok"                 # machine-readable failure code
    detail: str = ""
    issuer_did: Optional[str] = None
    vehicle_did: Optional[str] = None
    serial_number: Optional[int] = None
    trust_path_length: int = 0         # signature checks anchor -> DID
    checks: list = field(default_factory=list)

    def __bool__(self):
        return self.valid


def verify_bridge_credential(vc: dict, *,
                             trusted_ca_fingerprints: Iterable[str],
                             crl: Iterable[int] = (),
                             legacy_cert: Optional[x509.Certificate] = None,
                             expected_vehicle_did: Optional[str] = None,
                             at: Optional[datetime] = None
                             ) -> BridgeVerificationResult:
    """Verify a bridge VC through its did:x509 chain. Never raises.

    Args:
        trusted_ca_fingerprints: base64url SHA-256 fingerprints of legacy CA
            certificates the verifier trusts (``ca_fingerprint(ca_cert)``).
        crl: revoked serial numbers (``ca.get_crl()``). Revoking either the
            vehicle certificate or the bridge-signer certificate invalidates
            the bridge.
        legacy_cert: optional; when presented it must match the credential's
            fingerprint and chain to the same CA (one more trust-path link).
        expected_vehicle_did: optional; the subject must equal it.
        at: evaluation time (default: now).
    """
    at = at or datetime.now(timezone.utc)
    crl = set(crl)
    res = BridgeVerificationResult(valid=False)

    def fail(reason, detail=""):
        res.reason, res.detail = reason, detail
        return res

    try:
        if BRIDGE_CREDENTIAL_TYPE not in vc.get("type", []):
            return fail("wrongType")
        issuer = vc["issuer"]
        subject = vc["credentialSubject"]
        legacy = subject["legacyCertificate"]
        proof = vc["proof"]
        res.issuer_did, res.vehicle_did = issuer, subject.get("id")
        res.serial_number = int(legacy["serialNumber"], 16)
        if proof.get("type") != PROOF_TYPE or \
                proof.get("verificationMethod") != f"{issuer}#key-1":
            return fail("badProof", "proof type or verificationMethod")
        # 1. Anchor: the issuer DID's CA fingerprint must be trusted.
        if parse_did_x509(issuer)["fingerprint"] not in \
                set(trusted_ca_fingerprints):
            return fail("untrustedCa", "issuer CA fingerprint not trusted")
        if legacy.get("caFingerprintSha256") != \
                parse_did_x509(issuer)["fingerprint"]:
            return fail("caMismatch", "vehicle cert CA != issuer CA")
        # 2. Resolve did:x509 with the presented chain (chain, CRL, policy).
        chain = x5c_to_chain(proof["x5c"])
        doc = resolve_did_x509(issuer, chain, at=at, crl=crl)
        res.checks.append("did:x509 resolved")
        # 3. Signature with the leaf key from the DID document.
        sig = _b64u_dec(proof["proofValue"])
        try:
            chain[0].public_key().verify(sig, _canonical(vc, proof),
                                         ec.ECDSA(hashes.SHA256()))
        except InvalidSignature:
            return fail("badSignature", "bridge VC signature does not verify")
        if doc["verificationMethod"][0]["id"] != proof["verificationMethod"]:
            return fail("badProof", "verificationMethod not in DID document")
        res.checks.append("signature")
        # 4. Validity window of the credential itself.
        if not (_parse_iso(vc["validFrom"]) <= at <=
                _parse_iso(vc["validUntil"])):
            return fail("expired", "outside validFrom/validUntil")
        # 5. The bridged certificate must not be revoked.
        if res.serial_number in crl:
            return fail("revoked", f"serial {legacy['serialNumber']} on CRL")
        if expected_vehicle_did is not None and \
                res.vehicle_did != expected_vehicle_did:
            return fail("subjectMismatch", "vehicle DID differs")
        res.trust_path_length = len(chain)       # root->signer, signer->VC
        if legacy_cert is not None:
            if cert_sha256(legacy_cert) != legacy["sha256"]:
                return fail("certMismatch", "presented cert != bridged cert")
            verify_chain([legacy_cert, chain[-1]], at=at, crl=crl)
            res.trust_path_length += 1
            res.checks.append("legacy cert chain")
    except X509DIDError as exc:
        return fail(exc.code, str(exc))
    except (KeyError, TypeError, ValueError) as exc:
        return fail("malformed", f"{type(exc).__name__}: {exc}")
    res.valid, res.reason = True, "ok"
    return res
