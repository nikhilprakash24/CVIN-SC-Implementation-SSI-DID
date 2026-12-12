#!/usr/bin/env python3
"""
X4 dual-stack intersection: PKI and SSI in the same radio range (WP 1.1).

A dual-stack vehicle signs each BSM twice: an IEEE 1609.2-style ECDSA P-256
pseudonym-certificate signature (the existing PKIIdentityLayer) and an EIP-191
did:ethr signature backed by a V2VSafetyCredential (the existing
SSIIdentityLayer). PKI-only vehicles sign once. Receivers run one of three
policies (pre-registration: docs/research-expansion/results/P1.1.md):

  ACCEPT_EITHER  actionable if either signature path verifies
  SHADOW         verify both paths, log disagreements, act on the PKI result
  CUTOVER        after date D: only an SSI-verified BSM is actionable; a
                 PKI-only BSM is ADVISORY (displayed, cannot trigger EEBL/FCW)

This module imports the existing layers and mock mobility and does not change
them (sumo_identity_integration.py and its results of record stay untouched).

What is REAL: all signing and verification (ECDSA P-256, secp256k1 recovery,
VC verification with revocation). What is MOCK: mobility and the radio
channel, as in sumo_identity_integration.py --simulate.

Every delivered dual-stack BSM is verified on both paths once; each policy's
decision and cost is derived from those two results (cost = the sum of the
verifications the policy needs). Revocation is checked by the layers on the
cold path only (first contact or a pseudonym rotation), unchanged here.
"""

import json
import math
import random
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from sumo_identity_integration import (  # noqa: E402
    MAX_NEIGHBORS,
    NEIGHBOR_RADIUS_M,
    STEP_LENGTH_S,
    MockMobility,
    PKIIdentityLayer,
    SSIIdentityLayer,
    replay_cache_size_for,
)


class Policy(str, Enum):
    ACCEPT_EITHER = "ACCEPT_EITHER"
    SHADOW = "SHADOW"
    CUTOVER = "CUTOVER"


POLICIES = (Policy.ACCEPT_EITHER, Policy.SHADOW, Policy.CUTOVER)


class Decision(str, Enum):
    ACT = "act"            # may trigger EEBL/FCW
    ADVISORY = "advisory"  # displayed only
    REJECT = "reject"


@dataclass
class PathResult:
    present: bool
    ok: bool = False
    ms: float = 0.0
    cold: bool = False


@dataclass
class PolicyOutcome:
    decision: Decision
    cost_ms: float
    disagreement: bool = False


def decide(policy: Policy, pki: PathResult, ssi: PathResult) -> PolicyOutcome:
    """Receiver decision for one delivered BSM under `policy`.

    `pki` is always present (every vehicle keeps its PKI identity during the
    migration); `ssi` is present only for a dual-stack sender."""
    if policy is Policy.ACCEPT_EITHER:
        if ssi.present:
            if ssi.ok:
                return PolicyOutcome(Decision.ACT, ssi.ms)
            return PolicyOutcome(Decision.ACT if pki.ok else Decision.REJECT,
                                 ssi.ms + pki.ms)
        return PolicyOutcome(Decision.ACT if pki.ok else Decision.REJECT, pki.ms)
    if policy is Policy.SHADOW:
        if ssi.present:
            return PolicyOutcome(Decision.ACT if pki.ok else Decision.REJECT,
                                 pki.ms + ssi.ms, disagreement=(pki.ok != ssi.ok))
        return PolicyOutcome(Decision.ACT if pki.ok else Decision.REJECT, pki.ms)
    if policy is Policy.CUTOVER:
        if ssi.present:
            return PolicyOutcome(Decision.ACT if ssi.ok else Decision.REJECT, ssi.ms)
        return PolicyOutcome(Decision.ADVISORY if pki.ok else Decision.REJECT, pki.ms)
    raise ValueError(policy)


def _compact(obj: Any) -> bytes:
    def default(o):
        if hasattr(o, "to_dict"):
            return o.to_dict()
        raise TypeError(type(o))
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      default=default).encode()


class DualStackIdentityLayer:
    """One PKI layer and one SSI layer; dual-stack vehicles enrol in both."""

    def __init__(self, clock=None, replay_cache_size: Optional[int] = None):
        kw = {} if replay_cache_size is None else {"replay_cache_size": replay_cache_size}
        self.pki = PKIIdentityLayer(clock=clock, **kw)
        self.ssi = SSIIdentityLayer(clock=clock, **kw)
        self.dual: Dict[str, bool] = {}

    def enroll(self, vehicle_id: str, dual_stack: bool, vin: str = "",
               make: str = "Tesla", model: str = "Model 3", year: int = 2024):
        self.pki.enroll(vehicle_id, {"vin": vin, "make": make})
        if dual_stack:
            self.ssi.enroll(vehicle_id, vin, make, model, year)
        self.dual[vehicle_id] = dual_stack

    # -- revocation (fault injection) ------------------------------------
    def revoke_pki(self, vehicle_id: str) -> None:
        assert self.pki.provider.revoke_credential(vehicle_id, "X4 fault F-PKI")

    def revoke_ssi(self, vehicle_id: str) -> None:
        cred = self.ssi.wallets[vehicle_id]["credential"]
        doc = cred.to_dict() if hasattr(cred, "to_dict") else cred
        self.ssi.issuer.revoke_credential(doc["id"], "X4 fault F-SSI")

    # -- send / receive ----------------------------------------------------
    def sign(self, vehicle_id: str, message: Dict) -> Dict[str, Any]:
        """Return a BSM envelope: one PKI signature, plus an SSI signature if
        the sender is dual-stack."""
        pki_pkg, _ = self.pki.sign(vehicle_id, message)
        env: Dict[str, Any] = {"message": message,
                               "pki": {k: v for k, v in pki_pkg.items() if k != "message"}}
        if self.dual.get(vehicle_id):
            ssi_pkg, _ = self.ssi.sign(vehicle_id, message)
            env["ssi"] = {k: v for k, v in ssi_pkg.items() if k != "message"}
        return env

    @staticmethod
    def envelope_bytes(env: Dict[str, Any]) -> Tuple[int, int]:
        """(serialised JSON envelope bytes, signature bytes only)."""
        sig = len(bytes.fromhex(env["pki"]["signature"]))
        if "ssi" in env:
            s = env["ssi"]["signature"]
            sig += len(bytes.fromhex(s[2:] if s.startswith("0x") else s))
        return len(_compact(env)), sig

    def verify(self, receiver_id: str, env: Dict[str, Any],
               now: Optional[float] = None) -> Tuple[PathResult, PathResult]:
        ok, ms, cold = self.pki.verify(receiver_id, {"message": env["message"], **env["pki"]}, now=now)
        pki = PathResult(True, ok, ms, cold)
        if "ssi" in env:
            ok, ms, cold = self.ssi.verify(receiver_id, {"message": env["message"], **env["ssi"]}, now=now)
            ssi = PathResult(True, ok, ms, cold)
        else:
            ssi = PathResult(False)
        return pki, ssi


# ===========================================================================
# One simulated run
# ===========================================================================

@dataclass
class RunConfig:
    adoption: float          # dual-stack share of the fleet, 0..1
    seed: int
    vehicles: int = 30
    duration_s: float = 5.0
    fault_mode: str = "pre_contact"   # or "mid_run" or "none"


@dataclass
class RunResult:
    config: Dict[str, Any]
    n_dual: int
    faults: Dict[str, List[str]]
    counts: Dict[str, Any]
    samples: Dict[str, List[float]] = field(default_factory=dict, repr=False)

    def outcome_signature(self) -> Dict[str, Any]:
        """Everything except timings: equal for equal seeds."""
        return {"config": self.config, "n_dual": self.n_dual,
                "faults": self.faults, "counts": self.counts}


def _fault_count(n_dual: int) -> int:
    if n_dual < 2:
        return 0
    return 2 if n_dual >= 10 else 1


def run_once(cfg: RunConfig) -> RunResult:
    rng = random.Random(cfg.seed)
    sim = {"now": 0.0}
    layer = DualStackIdentityLayer(clock=lambda: sim["now"],
                                   replay_cache_size=replay_cache_size_for(cfg.vehicles))
    mobility = MockMobility(cfg.vehicles, rng)
    ids = mobility.vehicle_ids()
    n_dual = int(round(cfg.adoption * cfg.vehicles))
    dual_ids = sorted(rng.sample(ids, n_dual))
    for vid in ids:
        layer.enroll(vid, vid in dual_ids, vin=f"X4VIN{vid}")

    k = _fault_count(n_dual) if cfg.fault_mode != "none" else 0
    picked = rng.sample(dual_ids, 2 * k) if k else []
    faults = {"F-PKI": sorted(picked[:k]), "F-SSI": sorted(picked[k:])}
    fault_of = {v: f for f, vs in faults.items() for v in vs}
    steps = int(round(cfg.duration_s / STEP_LENGTH_S))
    revoke_step = 0 if cfg.fault_mode == "pre_contact" else steps // 2

    def revoke_all():
        for v in faults["F-PKI"]:
            layer.revoke_pki(v)
        for v in faults["F-SSI"]:
            layer.revoke_ssi(v)

    c: Dict[str, Any] = {
        "sent": 0, "sent_dual": 0, "delivered": 0, "delivered_dual": 0,
        "clean_delivered": 0,
        "clean_decisions": {p.value: {d.value: 0 for d in Decision} for p in POLICIES},
        "fault_delivered": {"F-PKI": 0, "F-SSI": 0},
        "fault_disagreements": {"F-PKI": 0, "F-SSI": 0},
        "fault_acted": {f: {p.value: 0 for p in POLICIES} for f in ("F-PKI", "F-SSI")},
        "clean_disagreements": 0,
    }
    samples: Dict[str, List[float]] = {f"verify_{p.value}": [] for p in POLICIES}
    samples.update({"shadow_dual": [], "ssi_dual": [], "shadow_dual_clean": [],
                    "ssi_dual_clean": [], "bytes": [], "sig_bytes": []})
    seq = 0
    for step in range(steps):
        t = round(step * STEP_LENGTH_S, 3)
        sim["now"] = t
        if k and step == revoke_step:
            revoke_all()
        mobility.step(t)
        states = mobility.states
        for vid in ids:
            seq += 1
            st = states[vid]
            msg = {"msg_type": "BSM", "seq": seq, "sender": vid, "timestamp": t,
                   "position": [round(st.position[0], 2), round(st.position[1], 2)],
                   "speed": round(st.speed, 2), "heading": round(st.heading, 1)}
            env = layer.sign(vid, msg)
            nbytes, sbytes = layer.envelope_bytes(env)
            samples["bytes"].append(nbytes)
            samples["sig_bytes"].append(sbytes)
            c["sent"] += 1
            dual = "ssi" in env
            c["sent_dual"] += dual
            near = sorted((math.dist(st.position, states[o].position), o)
                          for o in ids if o != vid)
            receivers = [o for d, o in near if d <= NEIGHBOR_RADIUS_M][:MAX_NEIGHBORS]
            fault = fault_of.get(vid) if (cfg.fault_mode == "pre_contact"
                                          or step >= revoke_step) else None
            for r in receivers:
                pki, ssi = layer.verify(r, env, now=t)
                c["delivered"] += 1
                c["delivered_dual"] += dual
                outs = {p: decide(p, pki, ssi) for p in POLICIES}
                for p, o in outs.items():
                    samples[f"verify_{p.value}"].append(o.cost_ms)
                if dual:
                    samples["shadow_dual"].append(outs[Policy.SHADOW].cost_ms)
                    samples["ssi_dual"].append(ssi.ms)
                    if fault is None:
                        samples["shadow_dual_clean"].append(outs[Policy.SHADOW].cost_ms)
                        samples["ssi_dual_clean"].append(ssi.ms)
                if fault is None:
                    c["clean_delivered"] += 1
                    for p, o in outs.items():
                        c["clean_decisions"][p.value][o.decision.value] += 1
                    c["clean_disagreements"] += outs[Policy.SHADOW].disagreement
                else:
                    c["fault_delivered"][fault] += 1
                    c["fault_disagreements"][fault] += outs[Policy.SHADOW].disagreement
                    for p, o in outs.items():
                        c["fault_acted"][fault][p.value] += o.decision is Decision.ACT
    cfg_d = {"adoption": cfg.adoption, "seed": cfg.seed, "vehicles": cfg.vehicles,
             "duration_s": cfg.duration_s, "fault_mode": cfg.fault_mode}
    return RunResult(cfg_d, n_dual, faults, c, samples)
