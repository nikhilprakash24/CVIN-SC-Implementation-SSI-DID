#!/usr/bin/env python3
"""
Scenario X5: ambulance green wave with accountable anonymity
(docs/research-expansion/IDEAS.md §X5, WP 5.2).

  1. The health authority (HA) issues a DispatchAuthority VC to the dispatch centre's
     DID. The credential carries a BitstringStatusListEntry (WP 0.5) so the HA can
     revoke it; the HA publishes the signed status list credential, RSUs cache it.
     Optionally the HA, as governor of a CVINTrustRegistry framework (WP 0.6), also
     lists the dispatch key for (DISPATCH_EMS, region).
  2. The dispatch centre is a LEGACY CAD. Its event feed is a plain text line per
     incident (LegacyCAD). An adapter (CadAdapter) parses the line and holds the
     dispatch signing key inside an HSM-like object (Hsm) that signs but never exports.
  3. The ambulance makes a fresh per-incident pseudonymous did:ethr and hands it to
     the adapter. The adapter issues a 20-minute PreemptionGrant VC to that DID for
     (incident ref, route = ordered intersection ids). The grant embeds the
     DispatchAuthority VC (the delegation chain) and an escrow blob: the ambulance's
     real identifier (unit id + fleet DID) under AES-256-GCM, whose key is derived from
     a field element Shamir-split 2-of-3 to a committee (police, HA, ombudsperson).
  4. At each intersection the ambulance presents a VP (RSU challenge, domain = RSU DID).
     The RSU verifies: VP signature, challenge, domain and holder binding; the grant's
     signature; the embedded DispatchAuthority (trusted HA, signature, status list,
     subject == grant issuer, scope, expiry); optionally the trust registry; the
     intersection is on the route; the grant is live on the injected clock; and it
     consumes the nullifier H(incidentRef, intersection). The RSU sees the
     pseudonymous DID and grant id only, never the unit id.
  5. Any two committee members open the escrow; one cannot.

Relation to the CAV suite's C4 (cv2x-testbed/cav/scenarios/c4_preemption.py): C4
measures the PHYSICAL effect of an emergency-role check on SUMO (travel time, intruder
refused, revocation lag) with a flat role credential. X5 does not re-run traffic; it
adds what C4 lacks: a delegation chain rooted at a legacy CAD, per-incident route and
20-minute scope, nullifier-bounded reuse, and threshold-escrowed identity. The X5 RSU
decision is a drop-in for C4's "verifies under the role layer" step.

All time logic uses an injected clock (epoch seconds); never wall-clock day
boundaries. The VC library's own validFrom/validUntil (wall clock, days) is not used
for the 20-minute window: the grant has no validUntil and carries notBefore/notAfter
claims checked against the injected clock.

    python3 cv2x-testbed/scenarios/ambulance_green_wave.py [--rpc http://127.0.0.1:8602] [--n 30]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from eth_account import Account

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "2_w3c-ssi-layer" / "verifiable-credentials", Path(__file__).resolve().parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from vc_issuer import CredentialIssuer  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_schemas import CredentialSchema, PropertySpec  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry  # noqa: E402
from bitstring_status_list import BitstringStatusList  # noqa: E402
import shamir  # noqa: E402

AUTHORITY_TYPE = "DispatchAuthority"
GRANT_TYPE = "PreemptionGrant"
GRANT_TTL_S = 20 * 60
SCOPE = "EMS_PREEMPTION"
THRESHOLD, COMMITTEE = 2, ("police", "health-authority", "ombudsperson")
DID_CHAIN = "0x7a69"                         # 31337 (Hardhat); DIDs only, no chain needed

# docs/LATENCY_BUDGET.md: identity share f = 0.5 of the 100 ms V2V interval.
IDENTITY_BUDGET_MS = 50.0
# cav/requirements.py R-SIGNAL (C4's SRM/SSM class): 100 ms end to end.
SRM_BUDGET_MS = 100.0


def _is_str_list(v) -> bool:
    return isinstance(v, list) and bool(v) and all(isinstance(x, str) and x for x in v)


AUTHORITY_SCHEMA = CredentialSchema(
    schema_id="cvin:x5:DispatchAuthority", credential_type=AUTHORITY_TYPE,
    description="Health authority delegates EMS signal pre-emption grants to a dispatch centre.",
    properties=[PropertySpec("scope", (str,)), PropertySpec("region", (str,)),
                PropertySpec("dispatchName", (str,)), PropertySpec("notAfter", (int,))])

GRANT_SCHEMA = CredentialSchema(
    schema_id="cvin:x5:PreemptionGrant", credential_type=GRANT_TYPE,
    description="Dispatch grants one ambulance pseudonym pre-emption along one route for one incident.",
    properties=[PropertySpec("grantId", (str,)), PropertySpec("incidentRef", (str,)),
                PropertySpec("route", (list,), True, _is_str_list),
                PropertySpec("notBefore", (int,)), PropertySpec("notAfter", (int,)),
                PropertySpec("authority", (dict,)), PropertySpec("escrow", (dict,))])


def h(*parts: str) -> str:
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def did_of(acct) -> str:
    return f"did:ethr:{DID_CHAIN}:{acct.address}"


class Clock:
    """Injected clock, epoch seconds. Tests advance it; nothing reads wall-clock time."""

    def __init__(self, t: int = 1_800_000_000):
        self.t = t

    def __call__(self) -> int:
        return self.t

    def advance(self, s: int) -> None:
        self.t += s


# ====================================================================== escrow

def _key_from(s: int) -> bytes:
    return hashlib.sha256(s.to_bytes(66, "big")).digest()   # AES-256 key from the shared field element


def escrow_identity(identity: dict, grant_id: str) -> Tuple[dict, List[shamir.Share]]:
    """Encrypt the real identifier under a fresh key; split the key 2-of-3. AAD = grant id."""
    s = secrets.randbelow(shamir.PRIME)
    nonce = secrets.token_bytes(12)
    ct = AESGCM(_key_from(s)).encrypt(nonce, json.dumps(identity, sort_keys=True).encode(), grant_id.encode())
    shares = shamir.split(s, THRESHOLD, len(COMMITTEE))
    blob = {"alg": "AES-256-GCM", "kdf": "SHA-256(shamir-secret)", "threshold": THRESHOLD,
            "committee": list(COMMITTEE), "nonce": nonce.hex(), "ciphertext": ct.hex(),
            "shareCommit": [h(m, str(x), str(y)) for m, (x, y) in zip(COMMITTEE, shares)]}
    return blob, shares


class Committee:
    """Each member stores its share per grant id. Opening needs THRESHOLD members."""

    def __init__(self):
        self.store: Dict[str, Dict[str, shamir.Share]] = {m: {} for m in COMMITTEE}
        self.log: List[dict] = []                        # who opened what (accountability of the openers)

    def deposit(self, grant_id: str, shares: Sequence[shamir.Share]) -> None:
        for m, sh in zip(COMMITTEE, shares):
            self.store[m][grant_id] = sh

    def open(self, grant: dict, members: Sequence[str], shares: Optional[Sequence[shamir.Share]] = None) -> dict:
        """Decrypt the escrowed identity. Raises ValueError (too few) or InvalidTag (bad share)."""
        subj = grant["credentialSubject"]
        gid, esc = subj["grantId"], subj["escrow"]
        members = list(dict.fromkeys(members))
        pts = list(shares) if shares is not None else [self.store[m][gid] for m in members]
        if len(pts) < esc["threshold"]:
            raise ValueError(f"need {esc['threshold']} committee members, got {len(pts)}")
        key = _key_from(shamir.combine(pts, esc["threshold"]))
        pt = AESGCM(key).decrypt(bytes.fromhex(esc["nonce"]), bytes.fromhex(esc["ciphertext"]), gid.encode())
        self.log.append({"grantId": gid, "members": members})
        return json.loads(pt)


# ====================================================================== dispatch side

class Hsm:
    """HSM-like key holder: signs credentials, never exports the private key."""

    def __init__(self):
        acct = Account.create()
        self.did = did_of(acct)
        self.address = acct.address
        self.__issuer = CredentialIssuer(self.did, acct.key.hex())

    def issue(self, *a, **kw) -> dict:
        return self.__issuer.issue_credential(*a, **kw)


class LegacyCAD:
    """A legacy computer-aided-dispatch event feed: one pipe-separated text line per event.

    Format (synthetic): DISPATCH|<incident no>|<priority>|<unit>|<route J1>J2>J3>
    """

    def __init__(self):
        self.lines: List[str] = []

    def dispatch(self, incident: str, unit: str, route: Sequence[str], priority: str = "P1") -> None:
        self.lines.append(f"DISPATCH|{incident}|{priority}|{unit}|{'>'.join(route)}")

    def feed(self):
        while self.lines:
            yield self.lines.pop(0)


@dataclass
class Ambulance:
    unit: str                    # legacy CAD unit id, e.g. "M-17"
    fleet_did: str               # long-lived fleet identity: escrowed, never shown to RSUs
    acct: object = None          # per-incident pseudonym key
    wallet: HolderWallet = None
    grant_cid: Optional[str] = None
    grant: Optional[dict] = None

    def new_pseudonym(self) -> str:
        self.acct = Account.create()
        self.wallet = HolderWallet(did_of(self.acct), self.acct.key.hex())
        return self.wallet.holder_did

    def present(self, challenge: str, rsu_did: str) -> dict:
        return self.wallet.create_presentation([self.grant_cid], challenge, rsu_did)


class CadAdapter:
    """Bridges the legacy feed to SSI: parses events, issues grants with the HSM key."""

    def __init__(self, clock: Clock, committee: Committee, name: str = "Metro EMS Dispatch"):
        self.clock, self.committee, self.name = clock, committee, name
        self.hsm = Hsm()
        self.did = self.hsm.did
        self.authority_vc: Optional[dict] = None
        self.ref_salt = secrets.token_hex(16)        # incident numbers stay inside dispatch
        self.issued: Dict[str, dict] = {}

    def incident_ref(self, incident: str) -> str:
        return h("incident", self.ref_salt, incident)

    def handle(self, line: str, pseudonyms: Dict[str, str], fleet: Dict[str, "Ambulance"],
               ttl_s: int = GRANT_TTL_S) -> dict:
        kind, incident, _prio, unit, route = line.split("|")
        if kind != "DISPATCH":
            raise ValueError(f"unsupported CAD event {kind}")
        amb = fleet[unit]
        gid = "urn:x5:grant:" + secrets.token_hex(12)
        now = self.clock()
        esc, shares = escrow_identity({"unit": unit, "fleetDid": amb.fleet_did, "incident": incident}, gid)
        claims = {"grantId": gid, "incidentRef": self.incident_ref(incident), "route": route.split(">"),
                  "notBefore": now, "notAfter": now + ttl_s, "authority": self.authority_vc, "escrow": esc}
        ok, errs = GRANT_SCHEMA.validate(claims)
        if not ok:
            raise ValueError(errs)
        env = self.hsm.issue(GRANT_TYPE, pseudonyms[unit], claims, validity_days=None,
                             revocable=False, enforce_schema=False)
        self.committee.deposit(gid, shares)
        amb.grant_cid = amb.wallet.store_credential(env)
        amb.grant = env["verifiableCredential"]
        self.issued[gid] = amb.grant
        return amb.grant


class HealthAuthority:
    def __init__(self, clock: Clock, region: str = "CA-BC-VCH"):
        acct = Account.create()
        self.acct, self.clock, self.region = acct, clock, region
        self.issuer = CredentialIssuer(did_of(acct), acct.key.hex())
        self.did = self.issuer.issuer_did
        self.status = BitstringStatusList(self.issuer, "revocation")
        self.index: Dict[str, int] = {}

    def authorize(self, dispatch: CadAdapter, valid_s: int = 365 * 86400, scope: str = SCOPE) -> dict:
        claims = {"scope": scope, "region": self.region, "dispatchName": dispatch.name,
                  "notAfter": self.clock() + valid_s}
        ok, errs = AUTHORITY_SCHEMA.validate(claims)
        if not ok:
            raise ValueError(errs)
        env = self.issuer.issue_credential(AUTHORITY_TYPE, dispatch.did, claims, validity_days=None,
                                           revocable=False, enforce_schema=False, status_lists=[self.status])
        vc = env["verifiableCredential"]
        self.index[dispatch.did] = int(vc["credentialStatus"]["statusListIndex"])
        dispatch.authority_vc = vc
        return vc

    def revoke(self, dispatch_did: str) -> None:
        self.status.revoke(self.index[dispatch_did])

    def status_list_credential(self) -> dict:
        return self.status.publish()


# ====================================================================== RSU

@dataclass
class Decision:
    ok: bool
    reason: str = ""
    detail: str = ""
    grant_id: str = ""
    pseudonym: str = ""
    nullifier: str = ""


class TrustRegistryCheck:
    """Optional on-chain check: CVINTrustRegistry.isAuthorized(dispatch, DISPATCH_EMS, region, framework)."""

    ACTION = b"DISPATCH_EMS".ljust(32, b"\0")
    FRAMEWORK = b"X5-EMS-HA-2027".ljust(32, b"\0")

    def __init__(self, contract, region: str):
        self.c, self.resource = contract, region.encode().ljust(32, b"\0")[:32]
        self.calls = 0

    def __call__(self, address: str) -> bool:
        self.calls += 1
        return self.c.functions.isAuthorized(address, self.ACTION, self.resource, self.FRAMEWORK).call()


class RSU:
    def __init__(self, intersection: str, clock: Clock, ha: HealthAuthority,
                 trust_check: Optional[Callable[[str], bool]] = None):
        acct = Account.create()
        self.intersection, self.clock = intersection, clock
        self.did = did_of(acct)
        self.region = ha.region
        self.nonces = NonceStore(ttl_s=60)
        tir = TrustedIssuerRegistry()
        tir.register(ha.did, ha.issuer.address)
        self.ha_did = ha.did
        self.status_cache = ha.status_list_credential()   # refreshed by the RSU on its own cadence
        self.authority_verifier = CredentialVerifier(trusted_issuers=tir, strict_schema=False,
                                                     status_list_credentials=[self.status_cache])
        self.grant_verifier = CredentialVerifier(nonce_store=self.nonces, strict_schema=False)
        self.trust_check = trust_check
        self.nullifiers: set = set()
        self.log: List[Decision] = []

    def refresh_status(self, ha: HealthAuthority) -> None:
        self.status_cache = ha.status_list_credential()
        self.authority_verifier.add_status_list_credential(self.status_cache)

    def challenge(self) -> str:
        return self.nonces.issue()

    def nullifier(self, incident_ref: str) -> str:
        return h("x5-nullifier", incident_ref, self.intersection)

    def nullifier_digest(self) -> str:
        """Root of the RSU-local set, for periodic anchoring (e.g. CVINAnchorLog, WP 4.2). Not anchored here."""
        return h("x5-nullifier-set", *sorted(self.nullifiers))

    def decide(self, vp: dict, challenge: str) -> Decision:
        d = self._decide(vp, challenge)
        self.log.append(d)
        return d

    def _decide(self, vp: dict, challenge: str) -> Decision:
        ok, rep = self.grant_verifier.verify_presentation(vp, challenge, self.did)
        if not ok:
            errs = rep["presentation"]["errors"] + [e for c in rep["credentials"] for e in c["errors"]]
            reason = "holder_binding" if any("[holder_binding]" in e for e in errs) else "vp_invalid"
            return Decision(False, reason, "; ".join(errs)[:300])
        grant = vp["verifiableCredential"][0]
        if GRANT_TYPE not in grant.get("type", []):
            return Decision(False, "not_a_grant")
        g = grant["credentialSubject"]
        gok, gerrs = GRANT_SCHEMA.validate({k: v for k, v in g.items() if k != "id"})
        if not gok:
            return Decision(False, "grant_malformed", "; ".join(gerrs))
        base = dict(grant_id=g["grantId"], pseudonym=g["id"])
        # --- delegation chain: grant issuer must hold a live DispatchAuthority from a trusted HA
        auth = g["authority"]
        if AUTHORITY_TYPE not in auth.get("type", []) or auth.get("issuer") != self.ha_did:
            return Decision(False, "authority_untrusted", str(auth.get("issuer")), **base)
        ares = self.authority_verifier.verify_credential(auth)
        if not ares.valid:
            reason = "authority_revoked" if any("revok" in e.lower() for e in ares.errors) else "authority_invalid"
            return Decision(False, reason, "; ".join(ares.errors)[:300], **base)
        a = auth["credentialSubject"]
        if a.get("id") != grant.get("issuer"):
            return Decision(False, "authority_not_issuer", f"{a.get('id')} != {grant.get('issuer')}", **base)
        if a.get("scope") != SCOPE or a.get("region") != self.region:
            return Decision(False, "authority_scope", f"{a.get('scope')}/{a.get('region')}", **base)
        now = self.clock()
        if now > a["notAfter"]:
            return Decision(False, "authority_expired", **base)
        if self.trust_check is not None:
            from vc_verifier import address_from_did
            from eth_utils import to_checksum_address
            if not self.trust_check(to_checksum_address(address_from_did(grant["issuer"]))):
                return Decision(False, "registry_unlisted", grant["issuer"], **base)
        # --- grant scope
        if self.intersection not in g["route"]:
            return Decision(False, "off_route", f"{self.intersection} not in {g['route']}", **base)
        if now < g["notBefore"] or g["notAfter"] - g["notBefore"] > GRANT_TTL_S:
            return Decision(False, "grant_window", **base)
        if now > g["notAfter"]:
            return Decision(False, "grant_expired", f"{now - g['notAfter']} s past notAfter", **base)
        # --- nullifier: one pre-emption per (incident, intersection)
        nf = self.nullifier(g["incidentRef"])
        if nf in self.nullifiers:
            return Decision(False, "nullifier_reused", nf, nullifier=nf, **base)
        self.nullifiers.add(nf)
        return Decision(True, "granted", nullifier=nf, **base)


# ====================================================================== world

class GreenWave:
    def __init__(self, route: Sequence[str] = ("J1", "J2", "J3", "J4", "J5"),
                 extra_intersections: Sequence[str] = ("K9",), trust_check_factory=None):
        self.clock = Clock()
        self.ha = HealthAuthority(self.clock)
        self.committee = Committee()
        self.cad = LegacyCAD()
        self.dispatch = CadAdapter(self.clock, self.committee)
        self.ha.authorize(self.dispatch)
        self.route = list(route)
        self.trust_check = trust_check_factory(self) if trust_check_factory else None
        self.rsus = {j: RSU(j, self.clock, self.ha, self.trust_check) for j in self.route + list(extra_intersections)}
        self.fleet: Dict[str, Ambulance] = {}

    def add_ambulance(self, unit: str) -> Ambulance:
        a = Ambulance(unit, did_of(Account.create()))
        self.fleet[unit] = a
        return a

    def dispatch_incident(self, incident: str, unit: str, route: Optional[Sequence[str]] = None,
                          adapter: Optional[CadAdapter] = None, ttl_s: int = GRANT_TTL_S) -> dict:
        amb = self.fleet[unit]
        pseudo = amb.new_pseudonym()                 # fresh per incident
        self.cad.dispatch(incident, unit, route or self.route)
        adapter = adapter or self.dispatch
        grant = None
        for line in self.cad.feed():
            grant = adapter.handle(line, {unit: pseudo}, self.fleet, ttl_s=ttl_s)
        return grant

    def pass_intersection(self, amb: Ambulance, j: str, vp: Optional[dict] = None) -> Decision:
        rsu = self.rsus[j]
        ch = rsu.challenge()
        return rsu.decide(vp if vp is not None else amb.present(ch, rsu.did), ch)

    def refresh_all(self) -> None:
        for r in self.rsus.values():
            r.refresh_status(self.ha)


def chain_trust_factory(rpc_url: str):
    """Deploy CVINTrustRegistry, make the HA governor of the EMS framework, list the dispatch key."""
    from web3 import Web3
    from toll_corridor import _artifact  # X1 helper, reused unchanged
    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 60}))
    deployer = Account.from_key("0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")  # Hardhat #0

    def send(acct, fn_or_ctor):
        tx = fn_or_ctor.build_transaction({"from": acct.address, "nonce": w3.eth.get_transaction_count(acct.address),
                                           "gas": 6_000_000, "gasPrice": w3.eth.gas_price, "chainId": w3.eth.chain_id})
        signed = acct.sign_transaction(tx)
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        rc = w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(raw))
        if rc.status != 1:
            raise RuntimeError("tx reverted")
        return rc

    def factory(world: GreenWave) -> TrustRegistryCheck:
        art = _artifact("CVINTrustRegistry")
        rc = send(deployer, w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"]).constructor())
        c = w3.eth.contract(address=rc.contractAddress, abi=art["abi"])
        ha = world.ha.acct
        tx = {"to": ha.address, "value": 10 ** 18, "gas": 21_000, "gasPrice": w3.eth.gas_price,
              "nonce": w3.eth.get_transaction_count(deployer.address), "chainId": w3.eth.chain_id}
        s = deployer.sign_transaction(tx)
        w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(getattr(s, "raw_transaction", None) or s.rawTransaction))
        chk = TrustRegistryCheck(c, world.ha.region)
        send(deployer, c.functions.setGovernor(chk.FRAMEWORK, ha.address, True))
        until = w3.eth.get_block("latest")["timestamp"] + 365 * 86400
        send(ha, c.functions.grant(world.dispatch.hsm.address, chk.ACTION, chk.resource, chk.FRAMEWORK, until))
        chk.delist = lambda: send(ha, c.functions.revoke(world.dispatch.hsm.address, chk.ACTION,
                                                         chk.resource, chk.FRAMEWORK))
        return chk

    return factory


# ====================================================================== measurement

def _pctl(xs: Sequence[float], q: float) -> float:
    s = sorted(xs)
    return s[min(len(s) - 1, int(round(q * (len(s) - 1))))]


def measure(n: int = 30, rpc: Optional[str] = None) -> dict:
    """Per-intersection decision latency (one decision per incident per RSU) and audit-open cost."""
    w = GreenWave(trust_check_factory=chain_trust_factory(rpc) if rpc else None)
    amb = w.add_ambulance("M-17")
    decide_ms, present_ms, vp_bytes = [], [], []
    for i in range(n):
        w.dispatch_incident(f"INC-{i:05d}", "M-17")
        for j in w.route:
            rsu = w.rsus[j]
            ch = rsu.challenge()
            t0 = time.perf_counter()
            vp = amb.present(ch, rsu.did)
            t1 = time.perf_counter()
            d = rsu.decide(vp, ch)
            t2 = time.perf_counter()
            assert d.ok, d
            present_ms.append((t1 - t0) * 1000)
            decide_ms.append((t2 - t1) * 1000)
            vp_bytes.append(len(json.dumps(vp, separators=(",", ":"))))
        w.clock.advance(60)
    grant = amb.grant
    open_ms, split_ms = [], []
    pairs = [("police", "health-authority"), ("police", "ombudsperson"), ("health-authority", "ombudsperson")]
    for i in range(n):
        t0 = time.perf_counter()
        ident = w.committee.open(grant, pairs[i % 3])
        open_ms.append((time.perf_counter() - t0) * 1000)
        assert ident["unit"] == "M-17"
        t0 = time.perf_counter()
        escrow_identity({"unit": "M-17", "fleetDid": amb.fleet_did, "incident": "x"}, "urn:x5:grant:bench")
        split_ms.append((time.perf_counter() - t0) * 1000)

    def stats(xs):
        return {"n": len(xs), "median": statistics.median(xs), "p95": _pctl(xs, 0.95),
                "min": min(xs), "max": max(xs)}

    dm = statistics.median(decide_ms)
    return {
        "trust_registry_check": bool(rpc),
        "decision_ms": stats(decide_ms),
        "present_ms": stats(present_ms),
        "vp_bytes": {"median": statistics.median(vp_bytes), "max": max(vp_bytes)},
        "budget": {"identity_ms": IDENTITY_BUDGET_MS, "srm_r_signal_ms": SRM_BUDGET_MS,
                   "decision_median_within_identity_budget": dm <= IDENTITY_BUDGET_MS,
                   "share_of_identity_budget": dm / IDENTITY_BUDGET_MS,
                   "present_plus_decide_median_ms": dm + statistics.median(present_ms)},
        "audit_open_ms": stats(open_ms),
        "escrow_create_ms": stats(split_ms),
        "escrow_blob_bytes": len(json.dumps(grant["credentialSubject"]["escrow"], separators=(",", ":"))),
        "grant_vc_bytes": len(json.dumps(grant, separators=(",", ":"))),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rpc", default=None, help="Hardhat RPC; enables the CVINTrustRegistry check")
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    print(json.dumps(measure(args.n, args.rpc), indent=2))


if __name__ == "__main__":
    main()
