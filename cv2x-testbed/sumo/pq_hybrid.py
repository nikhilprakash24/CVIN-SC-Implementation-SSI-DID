#!/usr/bin/env python3
"""
M1 post-quantum hybrid BSMs (WP 6.1; results note docs/research-expansion/results/P6.1.md).

HYBRID mode signs each BSM twice over the SAME canonical payload bytes: the existing
EIP-191 secp256k1 ECDSA signature of SSIIdentityLayer, and an ML-DSA-44 signature
(FIPS 204 [S74]). Receivers run one of three policies:

  ECDSA_ONLY   today's SSI path (SSIIdentityLayer.verify), the PQ signature is ignored
  HYBRID       both signatures must verify (a stripped or bad ML-DSA signature fails)
  MLDSA_ONLY   only the ML-DSA signature, against the sender's published PQ key
               ("ECDSA deprecated"; no VC check on this path, see caveats in P6.1.md)

The ML-DSA public key is published as an ERC-1056 attribute
``did/pub/MLDSA44/veriKey/base64`` (EthereumDIDRegistry.setAttribute) and read back
through the existing on-chain did:ethr resolver (2_w3c-ssi-layer/did-resolution), which
surfaces it as a verificationMethod of type ``MLDSA44`` with publicKeyBase64.

This module imports the existing layers and does not change them (WP 1.1 pattern).
Library: ``pqcrypto`` (PQClean ML-DSA-44, binary wheel, pinned in ci/requirements-ci.txt).
``dilithium-py`` (pure Python, independent implementation) is used only as a
cross-implementation check in the tests.

Opt-in measurement (prints JSON; writes no result file of record):
    python3 cv2x-testbed/sumo/pq_hybrid.py --seeds 30 --messages 200
"""

import argparse
import base64
import json
import random
import statistics
import sys
import time
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple

from pqcrypto.sign import ml_dsa_44

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
for p in (HERE, HERE.parent):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from sumo_identity_integration import (  # noqa: E402
    SSIIdentityLayer,
    _ssi_payload_bytes,
)

# FIPS 204 Table 2 (ML-DSA-44), checked against the library constants at import.
MLDSA44_PK_BYTES = 1312
MLDSA44_SIG_BYTES = 2420
assert ml_dsa_44.PUBLIC_KEY_SIZE == MLDSA44_PK_BYTES
assert ml_dsa_44.SIGNATURE_SIZE == MLDSA44_SIG_BYTES

# ERC-1056 attribute name (32-byte ASCII, did:ethr naming did/pub/<alg>/<purpose>/<enc>)
PQ_ATTRIBUTE = "did/pub/MLDSA44/veriKey/base64"
PQ_VM_TYPE = "MLDSA44"
ERC1056_ARTIFACT = (REPO / "1_blockchain-identity" / "artifacts" / "contracts" / "ERC1056"
                    / "EthereumDIDRegistry.sol" / "EthereumDIDRegistry.json")


class Policy(str, Enum):
    ECDSA_ONLY = "ECDSA_ONLY"
    HYBRID = "HYBRID"
    MLDSA_ONLY = "MLDSA_ONLY"


def mldsa_keypair() -> Tuple[bytes, bytes]:
    return ml_dsa_44.generate_keypair()


def mldsa_sign(sk: bytes, payload: bytes) -> bytes:
    return ml_dsa_44.sign(sk, payload)


def mldsa_verify(pk: bytes, payload: bytes, sig: bytes) -> bool:
    try:
        return bool(ml_dsa_44.verify(pk, payload, sig))
    except Exception:
        return False


class HybridSSILayer:
    """SSIIdentityLayer + an ML-DSA-44 key per vehicle (composition, no edits)."""

    def __init__(self, clock=None, replay_cache_size: Optional[int] = None,
                 pq_key_lookup: Optional[Callable[[str], Optional[bytes]]] = None):
        kw = {"clock": clock}
        if replay_cache_size is not None:
            kw["replay_cache_size"] = replay_cache_size
        self.ssi = SSIIdentityLayer(**kw)
        self._pq_sk: Dict[str, bytes] = {}
        # Local key directory: did -> ML-DSA pk. Stand-in for the DID-document lookup;
        # pq_key_lookup (e.g. resolve_pq_key bound to a node) takes precedence.
        self.pq_directory: Dict[str, bytes] = {}
        self.pq_key_lookup = pq_key_lookup

    def enroll(self, vehicle_id: str, vin: str, make: str = "M", model: str = "X",
               year: int = 2026) -> Dict[str, Any]:
        wallet = self.ssi.enroll(vehicle_id, vin, make, model, year)
        pk, sk = mldsa_keypair()
        wallet["pq_pk"] = pk
        self._pq_sk[vehicle_id] = sk
        self.pq_directory[wallet["did"]] = pk
        return wallet

    def pq_key(self, did: str) -> Optional[bytes]:
        if self.pq_key_lookup is not None:
            return self.pq_key_lookup(did)
        return self.pq_directory.get(did)

    def sign(self, vehicle_id: str, message: Dict, hybrid: bool = True
             ) -> Tuple[Dict, float, float]:
        """Return (package, ecdsa_sign_ms, mldsa_sign_ms). ML-DSA signs the same bytes."""
        package, ecdsa_ms = self.ssi.sign(vehicle_id, message)
        pq_ms = 0.0
        if hybrid:
            t0 = time.perf_counter()
            sig = mldsa_sign(self._pq_sk[vehicle_id], _ssi_payload_bytes(message))
            pq_ms = (time.perf_counter() - t0) * 1000.0
            package["pq_alg"] = "ML-DSA-44"
            package["pq_signature"] = base64.b64encode(sig).decode("ascii")
        return package, ecdsa_ms, pq_ms

    def _pq_ok(self, package: Dict) -> bool:
        if package.get("pq_alg") != "ML-DSA-44" or "pq_signature" not in package:
            return False
        pk = self.pq_key(package.get("sender_did", ""))
        if pk is None:
            return False
        try:
            sig = base64.b64decode(package["pq_signature"], validate=True)
        except Exception:
            return False
        return mldsa_verify(pk, _ssi_payload_bytes(package["message"]), sig)

    def verify(self, receiver_id: str, package: Dict, policy: Policy,
               now: Optional[float] = None) -> Tuple[bool, Dict[str, float]]:
        """
        Return (ok, timings_ms). HYBRID checks ML-DSA first so a PQ failure never
        reaches the ECDSA path, whose success records the payload in the replay cache.
        """
        t: Dict[str, float] = {}
        if policy is Policy.ECDSA_ONLY:
            ok, t["ecdsa"], _ = self.ssi.verify(receiver_id, package, now=now)
            return ok, t
        t0 = time.perf_counter()
        pq_ok = self._pq_ok(package)
        t["mldsa"] = (time.perf_counter() - t0) * 1000.0
        if policy is Policy.HYBRID:
            if not pq_ok:
                return False, t
            ok, t["ecdsa"], _ = self.ssi.verify(receiver_id, package, now=now)
            return ok, t
        # MLDSA_ONLY: freshness + replay from the existing layer's policy object
        if not pq_ok:
            return False, t
        message = package["message"]
        payload = _ssi_payload_bytes(message)
        key = f"{receiver_id}|{package.get('sender_did', '')}"
        if self.ssi.freshness.check(message.get("timestamp"), key, payload, now=now) is not None:
            return False, t
        self.ssi.freshness.accept(key, payload, message.get("timestamp"), now=now)
        return True, t


# ---------------------------------------------------------------------------
# Sizes
# ---------------------------------------------------------------------------

def _jsonable(package: Dict) -> Dict:
    out = dict(package)
    cred = out.get("credential")
    if cred is not None and hasattr(cred, "to_dict"):
        out["credential"] = cred.to_dict()
    return out


def json_bytes(package: Dict, with_credential: bool) -> int:
    pkg = _jsonable(package)
    if not with_credential:
        pkg.pop("credential", None)
    return len(json.dumps(pkg, sort_keys=True, separators=(",", ":"), default=str).encode())


# Binary estimate, IEEE 1609.2 SPDU shape as in S76 (arXiv 2608.05087) eq. (1):
# header 28 B + J2735 BSM Part I 39 B + signature + signer identifier
# (8-byte HashedId8 digest, or a full certificate of 105 B + public key).
SPDU_HEADER = 28
BSM_CORE = 39
DIGEST = 8
CERT_FIXED = 105
ECDSA_P256_SIG, ECDSA_P256_PK = 64, 65   # S76 Table 1
SECP256K1_SIG = 65                        # this repo's EIP-191 r||s||v


def binary_estimates() -> Dict[str, int]:
    ecdsa_digest = SPDU_HEADER + BSM_CORE + DIGEST + ECDSA_P256_SIG
    ecdsa_cert = SPDU_HEADER + BSM_CORE + ECDSA_P256_SIG + CERT_FIXED + ECDSA_P256_PK
    # Hybrid with the PQ key by reference (resolved from the DID document): one more
    # 8-byte key reference and the 2420-byte ML-DSA-44 signature.
    hybrid_ref = ecdsa_digest + DIGEST + MLDSA44_SIG_BYTES
    # Hybrid carrying the PQ key in-band (certificate-like: 105 B + 1312 B key)
    hybrid_inband = ecdsa_digest + MLDSA44_SIG_BYTES + CERT_FIXED + MLDSA44_PK_BYTES
    mldsa_only_ref = SPDU_HEADER + BSM_CORE + DIGEST + MLDSA44_SIG_BYTES
    return {"ecdsa_digest": ecdsa_digest, "ecdsa_cert": ecdsa_cert,
            "hybrid_pqkey_by_reference": hybrid_ref,
            "hybrid_pqkey_inband": hybrid_inband,
            "mldsa_only_pqkey_by_reference": mldsa_only_ref}


# Budgets read in the primary sources (see P6.1.md for the exact passages):
BUDGETS = {
    "WSM_default_1400B_S75": 1400,   # S75 sec. 1, citing IEEE 1609.3-2020
    "J3161_TBS_2481B_S76": 2481,     # S76: MCS 11, 10 subchannels, SAE J3161
}


def budget_verdicts(sizes: Dict[str, int]) -> Dict[str, Dict[str, bool]]:
    return {name: {b: size <= lim for b, lim in BUDGETS.items()} for name, size in sizes.items()}


# ---------------------------------------------------------------------------
# ERC-1056 publication and resolution
# ---------------------------------------------------------------------------

def _b32(text: str) -> bytes:
    raw = text.encode("ascii")
    assert len(raw) <= 32
    return raw.ljust(32, b"\0")


def deploy_registry(w3, account) -> str:
    artifact = json.loads(ERC1056_ARTIFACT.read_text())
    tx = w3.eth.contract(abi=artifact["abi"], bytecode=artifact["bytecode"]).constructor(
    ).build_transaction({"from": account.address,
                         "nonce": w3.eth.get_transaction_count(account.address),
                         "gas": 6_000_000, "gasPrice": w3.eth.gas_price})
    rcpt = _send(w3, account, tx)
    return rcpt.contractAddress


def _send(w3, account, tx):
    signed = account.sign_transaction(tx)
    raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
    rcpt = w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(raw))
    if rcpt.status != 1:
        raise RuntimeError("transaction reverted")
    return rcpt


def publish_pq_key(w3, registry: str, owner_account, pq_pk: bytes,
                   validity_s: int = 365 * 86400) -> Dict[str, Any]:
    """owner_account (the DID's own key) calls setAttribute(identity, name, pk, validity)."""
    artifact = json.loads(ERC1056_ARTIFACT.read_text())
    c = w3.eth.contract(address=registry, abi=artifact["abi"])
    tx = c.functions.setAttribute(owner_account.address, _b32(PQ_ATTRIBUTE), pq_pk,
                                  validity_s).build_transaction({
                                      "from": owner_account.address,
                                      "nonce": w3.eth.get_transaction_count(owner_account.address),
                                      "gas": 500_000, "gasPrice": w3.eth.gas_price})
    rcpt = _send(w3, owner_account, tx)
    return {"gas_used": rcpt.gasUsed, "block": rcpt.blockNumber}


def resolve_pq_key(rpc_url: str, registry: str, did: str) -> Optional[bytes]:
    """Resolve ``did`` with the repo's on-chain resolver; return the MLDSA44 key or None."""
    res_dir = REPO / "2_w3c-ssi-layer" / "did-resolution"
    if str(res_dir) not in sys.path:
        sys.path.insert(0, str(res_dir))
    from did_resolver import DIDResolver  # noqa: E402
    out = DIDResolver(rpc_url=rpc_url, ethr_registry=registry).resolve(did).to_dict()
    for vm in (out.get("didDocument") or {}).get("verificationMethod", []):
        if vm.get("type") == PQ_VM_TYPE and vm.get("publicKeyBase64"):
            return base64.b64decode(vm["publicKeyBase64"])
    return None


# ---------------------------------------------------------------------------
# Opt-in measurement (N seeds; across-run median + bootstrap CI as run_v2v_stats.py)
# ---------------------------------------------------------------------------

def _one_run(seed: int, messages: int) -> Dict[str, Any]:
    rng = random.Random(seed)
    clock_t = [0.0]
    layer = HybridSSILayer(clock=lambda: clock_t[0], replay_cache_size=4 * messages + 16)
    layer.enroll("tx", "M1TX")
    layer.enroll("rx", "M1RX")
    samples = {k: [] for k in ("ecdsa_sign", "mldsa_sign", "ecdsa_verify_warm",
                               "mldsa_verify", "hybrid_verify_warm")}
    sizes = {}
    # first contact (cold) for both receivers' views is excluded from warm samples
    first, _, _ = layer.sign("tx", {"msg_type": "BSM", "seq": 0, "sender": "tx",
                                    "timestamp": 0.0, "speed": 0.0})
    layer.verify("rx", first, Policy.HYBRID, now=0.0)
    for i in range(1, messages + 1):
        ts = round(i * 0.1, 3)
        clock_t[0] = ts
        msg = {"msg_type": "BSM", "seq": i, "sender": "tx", "timestamp": ts,
               "position": [round(rng.uniform(0, 1000), 2), round(rng.uniform(0, 1000), 2)],
               "speed": round(rng.uniform(0, 30), 2), "heading": round(rng.uniform(0, 360), 1),
               "emergency": False}
        pkg, e_ms, q_ms = layer.sign("tx", msg)
        samples["ecdsa_sign"].append(e_ms)
        samples["mldsa_sign"].append(q_ms)
        ok, t = layer.verify("rx", pkg, Policy.HYBRID, now=ts)
        if not ok:
            raise RuntimeError(f"seed {seed}: hybrid verify failed at {i}")
        samples["ecdsa_verify_warm"].append(t["ecdsa"])
        samples["mldsa_verify"].append(t["mldsa"])
        samples["hybrid_verify_warm"].append(t["ecdsa"] + t["mldsa"])
        if i == 1:
            ecdsa_pkg = {k: v for k, v in pkg.items() if not k.startswith("pq_")}
            sizes = {"json_ecdsa_cold": json_bytes(ecdsa_pkg, True),
                     "json_ecdsa_warm": json_bytes(ecdsa_pkg, False),
                     "json_hybrid_cold": json_bytes(pkg, True),
                     "json_hybrid_warm": json_bytes(pkg, False)}
    return {"seed": seed, "medians": {k: statistics.median(v) for k, v in samples.items()},
            "sizes": sizes}


def measure(seeds: int, messages: int) -> Dict[str, Any]:
    from run_v2v_stats import bootstrap_ci_of_median, percentile
    runs = [_one_run(s, messages) for s in range(1, seeds + 1)]
    boot_rng = random.Random(20260719)
    metrics = {}
    for k in runs[0]["medians"]:
        vals = [r["medians"][k] for r in runs]
        metrics[k] = {"median": round(statistics.median(vals), 4),
                      "mean": round(statistics.mean(vals), 4),
                      "ci95": bootstrap_ci_of_median(vals, rng=boot_rng),
                      "p95_of_run_medians": round(percentile(sorted(vals), 95), 4)}
    json_sizes = {k: sorted({r["sizes"][k] for r in runs}) for k in runs[0]["sizes"]}
    bins = binary_estimates()
    return {"seeds": seeds, "messages_per_seed": messages,
            "library": "pqcrypto " + _version("pqcrypto"),
            "latency_ms": metrics, "json_bytes_observed": json_sizes,
            "binary_estimate_bytes": bins, "budget_fits": budget_verdicts(bins)}


def _version(dist: str) -> str:
    try:
        from importlib.metadata import version
        return version(dist)
    except Exception:
        return "unknown"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--messages", type=int, default=200)
    a = ap.parse_args()
    print(json.dumps(measure(a.seeds, a.messages), indent=2))


if __name__ == "__main__":
    main()
