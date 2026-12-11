#!/usr/bin/env python3
"""
Scenario X8: consent-scoped crash black box (docs/research-expansion/IDEAS.md §X8, WP 4.4).

  1. Two vehicles record SYNTHETIC 1 Hz EDR telemetry (t, speed, accel, brake,
     steering, quantised GPS) over ten minutes with a rear-end collision at T.
     Each sample becomes one Merkle record with a per-sample salt; the vehicle's
     EDR key anchors one root per minute on CVINAnchorLog (WP 4.2).
  2. After the crash the owner issues a consent VP to ONE named insurer
     (challenge + domain = that insurer's DID). It carries exactly the samples
     t-30..t+5 and one inclusion proof per sample. Raw telemetry never goes on
     chain (S60): only 32-byte roots do.
  3. The insurer verifies: VP (signature, challenge, domain), the consent scope
     (named verifier, window), window coverage (every second present, nothing
     outside), each proof against the on-chain root, and the BLOCK TIME of the
     Anchored event: a root counts only if it was anchored no later than
     GRACE_S after its minute closed (WP 4.2 caveat: `minute` alone is not
     evidence; a past minute can still be anchored once).
  4. Both vehicles' revealed timelines are cross-checked: the impact second
     (peak |accel|) must agree within IMPACT_TOL_S and the GPS cells must meet.
  5. An InsuranceClaim VC (registered schema) is issued and recorded as a MOBI
     INSURANCE_CLAIM event, attested by both insurers (attestEvent).

Anchoring party: the VEHICLE (its EDR key), not the RSU. Reasons: telemetry stays
in the car until the owner consents (an RSU anchoring per-vehicle roots would
have to receive at least per-vehicle roots and learn the vehicle's presence at
every gantry); crashes happen outside RSU coverage; per-vehicle roots let the
insurer check one vehicle without RSU cooperation. Cost: 60 tx per vehicle-hour
instead of a share of one RSU root. See docs/research-expansion/results/P4.4.md.

All time logic uses chain time (block timestamps), advanced with evm_* calls.

    (cd 1_blockchain-identity && npx hardhat compile && npx hardhat node --port 8548 &)
    python3 cv2x-testbed/scenarios/black_box.py --rpc http://127.0.0.1:8548
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from eth_account import Account
from eth_utils import keccak
from web3 import Web3

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "cv2x-testbed", ROOT / "2_w3c-ssi-layer" / "verifiable-credentials",
           ROOT / "2_w3c-ssi-layer" / "mobi-vid", ROOT / "2_w3c-ssi-layer" / "did-resolution"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from anchoring.anchor_client import AnchorLogClient  # noqa: E402
from anchoring.merkle import MerkleTree, proof_bytes, record_digest, verify  # noqa: E402
from vc_issuer import CredentialIssuer  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore  # noqa: E402
from mobi_vid_registry import EventType, IssuerRole, MOBIVIDRegistryClient  # noqa: E402
from birth_certificate import BirthCertificateIssuer  # noqa: E402
from lifecycle_events import LifecycleEventRecorder  # noqa: E402

DEPLOYER_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat #0 (public)

RECORD_TYPES = ["uint64", "uint32", "int32", "uint8", "int32", "int32", "int32", "bytes32"]
RECORD_FIELDS = ["t", "speed_cms", "accel_mms2", "brake_pct", "steer_cdeg", "lat_q", "lon_q", "salt"]
SAMPLE_ABI_BYTES = 32 * len(RECORD_TYPES)  # abi.encode of one revealed sample
GPS_Q = 1e-4                               # ~11 m cells
PRE_S, POST_S = 30, 5                      # consented window t-30 .. t+5
GRACE_S = 10                               # a minute's root must land <= 10 s after the minute closes
ANCHOR_DELAY_S = 2                         # the EDR anchors 2 s after a minute closes
IMPACT_TOL_S = 1
CELL_TOL = 3                               # GPS cells (~33 m) between vehicles at impact
CONSENT_TYPE = "CrashDataConsent"


# ====================================================================== telemetry

def drive(seed: int, start: int, minutes: int, crash_t: int, role: str,
          lat0: float = 49.2606, lon0: float = -123.2460) -> List[dict]:
    """SYNTHETIC 1 Hz EDR samples. role 'striker' brakes late and hits; 'struck' is hit from behind."""
    rng = random.Random(seed)
    out, v, lat = [], 20.0 if role == "striker" else 18.0, lat0
    salt_key = keccak(f"edr-salt-{seed}".encode())
    for t in range(start, start + 60 * minutes):
        dt = t - crash_t
        if role == "striker":
            a = -6.0 if -3 <= dt < 0 else (-85.0 if dt == 0 else (-4.0 if 0 < dt <= 4 else rng.uniform(-0.3, 0.3)))
            brake = 100 if -3 <= dt <= 4 else 0
        else:
            a = (55.0 if dt == 0 else (-5.0 if 0 < dt <= 4 else rng.uniform(-0.3, 0.3))) - (2.0 if -3 <= dt < 0 else 0)
            brake = 80 if 0 < dt <= 4 else 0
        v = max(0.0, v + a * 1.0) if dt >= 0 else max(0.0, v + a * 0.1)
        if dt > 4:
            v = 0.0
        lat += v / 111_320.0
        out.append({"t": t, "speed_cms": int(v * 100), "accel_mms2": int(a * 1000), "brake_pct": brake,
                    "steer_cdeg": int(rng.uniform(-150, 150)), "lat_q": round(lat / GPS_Q),
                    "lon_q": round(lon0 / GPS_Q), "salt": keccak(salt_key + t.to_bytes(8, "big"))})
    return out


def align_tracks(striker: List[dict], struck: List[dict], crash_t: int) -> None:
    """Shift the struck car's latitude so both are in the same cell at impact (synthetic geometry)."""
    i_a = next(i for i, s in enumerate(striker) if s["t"] == crash_t)
    i_b = next(i for i, s in enumerate(struck) if s["t"] == crash_t)
    d = striker[i_a]["lat_q"] - struck[i_b]["lat_q"]
    for s in struck:
        s["lat_q"] += d


def record_of(s: dict) -> bytes:
    return record_digest(RECORD_TYPES, [s[k] for k in RECORD_FIELDS])


def sample_json(s: dict) -> dict:
    return {k: ("0x" + s[k].hex() if k == "salt" else s[k]) for k in RECORD_FIELDS}


def sample_from_json(d: dict) -> dict:
    return {k: (bytes.fromhex(d[k][2:]) if k == "salt" else int(d[k])) for k in RECORD_FIELDS}


def impact_second(samples: Sequence[dict]) -> int:
    return max(samples, key=lambda s: abs(s["accel_mms2"]))["t"]


# ====================================================================== parties

@dataclass
class Vehicle:
    name: str
    edr: object                  # anchorer key (EDR module)
    owner: object                # owner key; also MOBI identity owner
    wallet: HolderWallet
    owner_issuer: CredentialIssuer
    samples: List[dict] = field(default_factory=list)
    trees: Dict[int, MerkleTree] = field(default_factory=dict)       # minute -> tree
    anchor_gas: Dict[int, int] = field(default_factory=dict)


@dataclass
class Verdict:
    ok: bool
    reason: str = ""
    detail: str = ""
    impact_t: Optional[int] = None
    anchored: Dict[int, dict] = field(default_factory=dict)   # minute -> {block_time, pre_incident, late}
    samples: List[dict] = field(default_factory=list)


class Insurer:
    def __init__(self, world: "BlackBox", name: str, acct):
        self.world, self.name, self.acct = world, name, acct
        self.recorder: Optional[LifecycleEventRecorder] = None
        self.did = f"did:ethr:{hex(world.w3.eth.chain_id)}:{acct.address}"
        self.nonces = NonceStore(ttl_s=10 ** 9)  # replay = reuse; age is not what is tested here

    def challenge(self) -> str:
        return self.nonces.issue()

    def verify_claim(self, vp: dict, challenge: str, *, vehicle: Vehicle, incident_t: int) -> Verdict:
        """Every rule computes its outcome; the first failure is the reason."""
        w = self.world
        verifier = CredentialVerifier(nonce_store=self.nonces, revocation_registry=[vehicle.owner_issuer.revocation_registry])
        ok, report = verifier.verify_presentation(vp, challenge, self.did)
        if not ok:
            return Verdict(False, "vp_invalid", json.dumps(report.get("presentation", report), default=str)[:300])
        vc = vp["verifiableCredential"][0]
        claims = vc["credentialSubject"]
        if claims.get("verifier") != self.did:
            return Verdict(False, "scope_verifier", claims.get("verifier", ""))
        want = [incident_t - PRE_S, incident_t + POST_S]
        if [claims.get("windowStart"), claims.get("windowEnd")] != want:
            return Verdict(False, "scope_window", f"{claims.get('windowStart')}..{claims.get('windowEnd')} != {want}")
        anchorer = Web3.to_checksum_address(claims["anchorer"])
        if anchorer != vehicle.edr.address:
            return Verdict(False, "wrong_anchorer", anchorer)
        revealed = [(sample_from_json(e["sample"]), [bytes.fromhex(p[2:]) for p in e["proof"]]) for e in claims["samples"]]
        ts = [s["t"] for s, _ in revealed]
        outside = [t for t in ts if not want[0] <= t <= want[1]]
        if outside:
            return Verdict(False, "outside_window", f"{len(outside)} sample(s), e.g. t={outside[0]}")
        if len(set(ts)) != len(ts):
            return Verdict(False, "duplicate_second")
        missing = sorted(set(range(want[0], want[1] + 1)) - set(ts))
        if missing:
            return Verdict(False, "gap", f"missing {len(missing)} s, first t={missing[0]}")
        anchored: Dict[int, dict] = {}
        for s, proof in revealed:
            m = s["t"] // 60
            if m not in anchored:
                root = w.log.root_of(anchorer, m)
                bt = w.anchor_block_time(anchorer, m) if root != b"\0" * 32 else None
                anchored[m] = {"root": root, "block_time": bt,
                               "late": bt is None or bt > (m + 1) * 60 + GRACE_S,
                               "pre_incident": bt is not None and bt < incident_t}
            a = anchored[m]
            if a["block_time"] is None:
                return Verdict(False, "unanchored", f"minute {m}", anchored=anchored)
            if a["late"]:
                return Verdict(False, "anchored_late",
                               f"minute {m} anchored at +{a['block_time'] - (m + 1) * 60} s after it closed "
                               f"(+{a['block_time'] - incident_t} s after the incident)", anchored=anchored)
            if not verify(proof, a["root"], record_of(s)):
                return Verdict(False, "proof_fail", f"t={s['t']}", anchored=anchored)
        samples = sorted((s for s, _ in revealed), key=lambda s: s["t"])
        return Verdict(True, "", impact_t=impact_second(samples), anchored=anchored, samples=samples)


def cross_check(a: Verdict, b: Verdict) -> Tuple[bool, str]:
    """Both verified timelines must report the impact second within IMPACT_TOL_S and meet in space."""
    if not (a.ok and b.ok):
        return False, "unverified_timeline"
    if abs(a.impact_t - b.impact_t) > IMPACT_TOL_S:
        return False, f"impact_mismatch {a.impact_t} vs {b.impact_t}"
    sa = next(s for s in a.samples if s["t"] == a.impact_t)
    sb = next(s for s in b.samples if s["t"] == b.impact_t)
    if abs(sa["lat_q"] - sb["lat_q"]) > CELL_TOL or abs(sa["lon_q"] - sb["lon_q"]) > CELL_TOL:
        return False, "location_mismatch"
    return True, "consistent"


# ====================================================================== world

class BlackBox:
    def __init__(self, rpc_url: str, seed: int = 8):
        self.rpc = rpc_url
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 60}))
        self.seed = seed
        self.deployer = Account.from_key(DEPLOYER_KEY)
        self.vehicles: Dict[str, Vehicle] = {}

    # ---------------------------------------------------------------- chain helpers
    def now(self) -> int:
        return self.w3.eth.get_block("latest")["timestamp"]

    def set_time(self, ts: int) -> None:
        """Next block at ts (chain time only moves forward)."""
        if ts > self.now():
            self.w3.provider.make_request("evm_setNextBlockTimestamp", [ts])
            self.w3.provider.make_request("evm_mine", [])

    def _key(self, label: str):
        return Account.from_key("0x" + keccak(f"x8-{self.seed}-{label}".encode()).hex())

    def _fund(self, *accts) -> None:
        for a in accts:
            tx = {"to": a.address, "value": 10 ** 19, "gas": 21_000, "gasPrice": self.w3.eth.gas_price,
                  "nonce": self.w3.eth.get_transaction_count(self.deployer.address), "chainId": self.w3.eth.chain_id}
            signed = self.deployer.sign_transaction(tx)
            raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
            self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))

    def anchor_block_time(self, anchorer: str, minute: int) -> Optional[int]:
        logs = self.log.contract.events.Anchored().get_logs(
            from_block=self.log_block, argument_filters={"anchorer": anchorer, "minute": minute})
        if not logs:
            return None
        return self.w3.eth.get_block(logs[0]["blockNumber"])["timestamp"]

    # ---------------------------------------------------------------- setup
    def deploy(self) -> "BlackBox":
        self.log = AnchorLogClient.deploy(self.w3, self.deployer)   # governor: e.g. an insurer/OEM consortium
        self.log_block = self.w3.eth.block_number
        self.mobi = MOBIVIDRegistryClient(rpc_url=self.rpc)
        self.mobi.deploy(self.deployer)
        self.oem = self._key("oem")
        self.insA, self.insB = Insurer(self, "insurer-A", self._key("insA")), Insurer(self, "insurer-B", self._key("insB"))
        self._fund(self.oem, self.insA.acct, self.insB.acct)
        self.mobi.authorize_manufacturer(self.deployer, self.oem.address)
        for ins in (self.insA, self.insB):
            self.mobi.authorize_issuer(self.deployer, ins.acct.address, IssuerRole.INSURANCE_COMPANY)
            ins.recorder = LifecycleEventRecorder(self.mobi, ins.acct, ins.name)
        self.birth = BirthCertificateIssuer(self.mobi, self.oem, "Synthetic OEM")
        return self

    def add_vehicle(self, name: str, vin: str) -> Vehicle:
        edr, owner, ident = self._key(f"{name}-edr"), self._key(f"{name}-owner"), self._key(f"{name}-vid")
        self._fund(edr, owner)
        cid = hex(self.w3.eth.chain_id)
        wallet = HolderWallet(f"did:ethr:{cid}:{owner.address}", owner.key.hex())
        v = Vehicle(name, edr, owner, wallet, CredentialIssuer(f"did:ethr:{cid}:{owner.address}", owner.key.hex()))
        v.identity = ident
        self.log.set_anchorer(self.deployer, edr.address, True)
        self.birth.issue_birth_certificate(ident.address, vin, "TOYOTA", "Corolla", 2024, "2023-10-01",
                                           first_owner=owner.address, anchor_attributes=False)
        self.vehicles[name] = v
        return v

    # ---------------------------------------------------------------- drive + anchor
    def plan(self, minutes: int = 10, crash_minute: int = 6, crash_second: int = 25) -> Tuple[int, int]:
        """Start at the next whole minute (+1) of chain time; returns (start_t, crash_t)."""
        m0 = self.now() // 60 + 2
        self.start, self.minutes = m0 * 60, minutes
        self.crash_t = self.start + crash_minute * 60 + crash_second
        return self.start, self.crash_t

    def record(self, v: Vehicle, role: str, seed: int) -> None:
        v.samples = drive(seed, self.start, self.minutes, self.crash_t, role)
        for m in range(self.start // 60, self.start // 60 + self.minutes):
            v.trees[m] = MerkleTree([record_of(s) for s in v.samples if s["t"] // 60 == m])

    def anchor_minute(self, v: Vehicle, m: int, tree: Optional[MerkleTree] = None) -> int:
        tree = tree or v.trees[m]
        rc = self.log.anchor(v.edr, tree.root, m, len(tree))
        v.anchor_gas[m] = rc.gasUsed
        return rc.gasUsed

    def run_drive(self, anchoring: Dict[str, Sequence[int]]) -> None:
        """Advance chain time minute by minute; each vehicle anchors the minute that just closed."""
        for m in range(self.start // 60, self.start // 60 + self.minutes):
            self.set_time((m + 1) * 60 + ANCHOR_DELAY_S)
            for name, mins in anchoring.items():
                if m in mins:
                    self.anchor_minute(self.vehicles[name], m)

    # ---------------------------------------------------------------- consent
    def consent_vp(self, v: Vehicle, insurer: Insurer, challenge: str, *, window: Optional[Tuple[int, int]] = None,
                   reveal: Optional[Sequence[int]] = None, verifier_did: Optional[str] = None,
                   domain: Optional[str] = None, samples: Optional[Sequence[dict]] = None,
                   trees: Optional[Dict[int, MerkleTree]] = None) -> dict:
        """The owner's consent VP: scope (verifier, window) + samples + per-sample proofs."""
        lo, hi = window or (self.crash_t - PRE_S, self.crash_t + POST_S)
        ts = list(reveal) if reveal is not None else list(range(lo, hi + 1))
        samples = samples or v.samples
        trees = trees or v.trees
        by_t = {s["t"]: s for s in samples}
        entries = []
        for t in ts:
            m = t // 60
            s = by_t[t]
            idx = [x["t"] for x in samples if x["t"] // 60 == m].index(t)
            entries.append({"sample": sample_json(s), "proof": ["0x" + p.hex() for p in trees[m].proof(idx)]})
        claims = {"verifier": verifier_did or insurer.did, "windowStart": lo, "windowEnd": hi,
                  "anchorer": v.edr.address, "anchorLog": self.log.address, "samples": entries}
        env = v.owner_issuer.issue_credential(CONSENT_TYPE, v.wallet.holder_did, claims, validity_days=30,
                                              enforce_schema=False)
        cid = v.wallet.store_credential(env)
        return v.wallet.create_presentation([cid], challenge, domain or insurer.did)

    # ---------------------------------------------------------------- claim + MOBI
    def file_claim(self, v: Vehicle, insurer: Insurer, other: Insurer, vin: str, odometer_km: int = 23_400) -> dict:
        claims = {"vin": vin, "policyNumber": f"POL-{v.name}", "insurerDid": insurer.recorder.issuer_did,
                  "incidentDate": time.strftime("%Y-%m-%d", time.gmtime(self.crash_t)),
                  "claimType": "collision", "damageDescription": "rear-end collision (synthetic, X8)",
                  "claimAmount": 4200}
        ev = insurer.recorder.record_event(v.identity.address, EventType.INSURANCE_CLAIM, odometer_km, claims)
        att = []
        for ins in (insurer, other):    # owner consent to attest: a veriKey delegation (WM-2 C2)
            self.mobi.add_delegate(v.owner, v.identity.address, ins.acct.address)
            att.append(ins.recorder.attest_event(ev["eventId"], v.identity.address))
        return {"event": ev, "attestations": att,
                "on_chain": self.mobi.get_event_attestations(ev["eventId"])}


# ====================================================================== run

VIN_A, VIN_B = "2T1BURHE0JC000801", "2T1BURHE0JC000802"


def build(rpc_url: str, seed: int = 8) -> BlackBox:
    """Honest world: A (striker) and B (struck) anchor every minute of a 10-minute drive."""
    w = BlackBox(rpc_url, seed).deploy()
    a, b = w.add_vehicle("A", VIN_A), w.add_vehicle("B", VIN_B)
    w.plan()
    w.record(a, "striker", seed * 10 + 1)
    w.record(b, "struck", seed * 10 + 2)
    align_tracks(a.samples, b.samples, w.crash_t)
    for m in list(b.trees):
        b.trees[m] = MerkleTree([record_of(s) for s in b.samples if s["t"] // 60 == m])
    mins = list(range(w.start // 60, w.start // 60 + w.minutes))
    w.run_drive({"A": mins, "B": mins})
    return w


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rpc", default="http://127.0.0.1:8548")
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    w = build(args.rpc)
    a, b = w.vehicles["A"], w.vehicles["B"]
    vA = w.insA.verify_claim(w.consent_vp(a, w.insA, ch := w.insA.challenge()), ch, vehicle=a, incident_t=w.crash_t)
    vB = w.insB.verify_claim(w.consent_vp(b, w.insB, ch := w.insB.challenge()), ch, vehicle=b, incident_t=w.crash_t)
    cc = cross_check(vA, vB)

    # proof bytes per revealed second (window t-30..t+5)
    lo, hi = w.crash_t - PRE_S, w.crash_t + POST_S
    pb = []
    for t in range(lo, hi + 1):
        m = t // 60
        idx = [x["t"] for x in a.samples if x["t"] // 60 == m].index(t)
        pb.append(proof_bytes(a.trees[m].proof(idx)))
    # verify ms for the 36-second window (VP + scope + proofs + on-chain roots + Anchored block times)
    ms = []
    for _ in range(args.n):
        ch = w.insA.challenge()
        vp = w.consent_vp(a, w.insA, ch)
        t0 = time.perf_counter()
        ok = w.insA.verify_claim(vp, ch, vehicle=a, incident_t=w.crash_t).ok
        ms.append((time.perf_counter() - t0) * 1000)
        assert ok
    # anchoring gas per vehicle-hour: one extra vehicle anchors 60 consecutive minutes
    h = w.add_vehicle("H", "2T1BURHE0JC000803")
    w.start, w.minutes = (w.now() // 60 + 2) * 60, 60
    w.crash_t = w.start + 30 * 60
    w.record(h, "striker", 99)
    w.run_drive({"H": range(w.start // 60, w.start // 60 + 60)})
    gas_h = sum(h.anchor_gas.values())

    claim = w.file_claim(a, w.insA, w.insB, VIN_A)
    out = {
        "honest": {"A": vA.ok, "B": vB.ok, "cross_check": cc,
                   "minutes_used": {str(m): {"late": d["late"], "pre_incident": d["pre_incident"],
                                             "anchored_after_minute_s": d["block_time"] - (m + 1) * 60}
                                    for m, d in vA.anchored.items()}},
        "proof_bytes_per_second": {"min": min(pb), "max": max(pb), "mean": statistics.mean(pb),
                                   "sample_abi_bytes": SAMPLE_ABI_BYTES,
                                   "total_window_bytes": sum(pb) + SAMPLE_ABI_BYTES * len(pb)},
        "anchor_gas_per_vehicle_hour": gas_h, "anchors": len(h.anchor_gas),
        "anchor_gas_min_max": [min(h.anchor_gas.values()), max(h.anchor_gas.values())],
        "verify_ms_36s_window": {"n": len(ms), "median": statistics.median(ms), "min": min(ms), "max": max(ms)},
        "claim": {"eventId": "0x" + claim["event"]["eventId"].hex(), "record_gas": claim["event"]["gasUsed"],
                  "attesters": [x["attester"] for x in claim["on_chain"]],
                  "attest_gas": [x["gasUsed"] for x in claim["attestations"]]},
        "edr_full_download": {"samples_per_vehicle_10min": len(a.samples),
                              "revealed": hi - lo + 1},
    }
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
