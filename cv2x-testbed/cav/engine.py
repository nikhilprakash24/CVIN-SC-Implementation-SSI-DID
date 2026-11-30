"""CAV scenario engine (docs/PLAN_CAV_SCENARIOS.md section 3.1).

Runs one scenario on real SUMO and puts every message through the testbed's real identity layers:

  vehicle-class messages (BSM, event warnings, manoeuvre messages)
      signed and verified under BOTH stacks, PKI (IEEE 1609.2-style pseudonym certificates,
      ECDSA P-256) and SSI (did:ethr + V2VSafetyCredential, EIP-191), on the same traffic;
  role-class messages (platoon control, signal request, SPaT/MAP)
      SSI: the role-credential layer (a credential that lists the message types its holder may
      sign, with an optional revocation re-check every k-th message);
      PKI: authentication only, because the PKI baseline in this repository has no permission
      model (plan default CAV-c).

The identity layers are imported from cv2x-testbed/sumo unchanged (plan default CAV-b).

What is real: SUMO mobility, key generation, signing, verification, credential checks, and the
measured times (time.perf_counter). What is not: the radio. Every receiver inside the scenario's
range gets every message, in process, with no loss and no channel delay (plan default CAV-e), so
latencies here are the identity cost alone.
"""
import hashlib
import math
import os
import random
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import numpy as np

HERE = Path(__file__).resolve().parent
TESTBED = HERE.parent
for _p in (str(TESTBED), str(TESTBED / "sumo")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

if os.environ.get("CAV_USE_TRACI") == "1":
    import traci  # noqa: E402
    BACKEND = "traci"
else:
    try:
        import libsumo as traci  # noqa: E402  (same API, in process)
        BACKEND = "libsumo"
    except ImportError:  # pragma: no cover - libsumo is pinned in ci/requirements-ci.txt
        import traci  # noqa: E402
        BACKEND = "traci"

from identity.freshness import FreshnessPolicy  # noqa: E402
from infrastructure_layer import InfrastructureLayer, _doc  # noqa: E402
from sumo_identity_integration import PKIIdentityLayer, SSIIdentityLayer  # noqa: E402

from . import vqueue  # noqa: E402

STACKS = ("PKI", "SSI")
GATE_STACK = "SSI"            # the stack whose verdict gates an action (it has the permission check)
REPLAY_CACHE_SIZE = 4_000_000  # holds every live (receiver, message) entry of the densest scenario
EXTRA_MS_SWEEP = (0.0, 1.0, 10.0, 100.0)   # status-check cost added to each first-contact or refresh verify


@dataclass(frozen=True)
class MsgClass:
    name: str
    kind: str                         # "vehicle" or "role"
    period_s: Optional[float]         # None = event-driven
    budget_ms: Optional[float]        # the application's latency budget for this class
    budget_source: str                # requirement id in docs/cav-scenarios/REQUIREMENTS.md
    critical: bool = False            # counts towards the scenario's headroom


@dataclass
class State:
    x: float
    y: float
    speed: float
    angle: float
    road: str
    lane_pos: float
    lane: int
    odometer: float


class RefreshablePKI(PKIIdentityLayer):
    """The PKI layer checks the CRL on first contact only. `forget` drops one cached certificate,
    so the next message from it takes the first-contact path again (the layer's only revocation check)."""

    def forget(self, receiver_id: str, package: Dict[str, Any]) -> None:
        fp = hashlib.sha256(package["certificate"].encode()).hexdigest()
        self._cert_cache.get(receiver_id, {}).pop(fp, None)


class RefreshableSSI(SSIIdentityLayer):
    """As RefreshablePKI: the SSI vehicle layer checks revocation on first contact only."""

    def forget(self, receiver_id: str, package: Dict[str, Any]) -> None:
        self._peer_cache.get(receiver_id, {}).pop(package.get("sender_did", ""), None)


def summarise(values: Iterable[float]) -> Optional[Dict[str, float]]:
    a = np.asarray(list(values), dtype=float)
    if a.size == 0:
        return None
    return {"n": int(a.size), "median": float(np.median(a)), "mean": float(a.mean()),
            "p95": float(np.percentile(a, 95)), "p99": float(np.percentile(a, 99)), "max": float(a.max())}


class Scenario:
    """Base class. A scenario supplies a SUMO network and demand, its message classes with their
    budgets, and the application logic that sends event messages and acts on verified ones."""

    id = ""
    title = ""
    step_length = 0.1
    duration_s = 60.0
    radio_range_m = 300.0
    messages_from_s = 0.0             # traffic builds up before this time; no message is sent earlier
    capture = 0                       # keep the last N signed packages per receiver (for replay attacks)
    classes: Dict[str, MsgClass] = {}

    # ---- files
    def source_dir(self) -> Path:
        return HERE / "networks" / self.id

    def build_net(self) -> Path:
        """netconvert the committed plain-XML sources into build/<id>/net.net.xml."""
        src, out_dir = self.source_dir(), HERE / "build" / self.id
        out_dir.mkdir(parents=True, exist_ok=True)
        net = out_dir / "net.net.xml"
        cmd = [shutil.which("netconvert") or "netconvert", "--node-files", str(src / "nodes.nod.xml"),
               "--edge-files", str(src / "edges.edg.xml"), "--output-file", str(net),
               "--no-warnings", "true", "--no-turnarounds", "true",
               "--offset.disable-normalization", "true"]   # positions stay as written in the sources
        for flag, name in (("--connection-files", "connections.con.xml"), ("--tllogic-files", "tls.tll.xml"),
                           ("--type-files", "types.typ.xml")):
            if (src / name).exists():
                cmd += [flag, str(src / name)]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return net

    def route_files(self) -> List[Path]:
        return [self.source_dir() / "routes.rou.xml"]

    def additional_files(self) -> List[Path]:
        return []

    def sumo_options(self) -> List[str]:
        return []

    # ---- hooks
    def setup(self, eng: "Engine") -> None: ...
    def is_ego(self, eng: "Engine", vid: str) -> bool:
        return True

    def senders(self, eng: "Engine", cls: MsgClass) -> Iterable[str]:
        """Who sends a periodic class this step. Default: every vehicle sends vehicle-class messages."""
        return list(eng.states) if cls.kind == "vehicle" else []

    def body(self, eng: "Engine", sender: str, cls: MsgClass) -> Dict[str, Any]:
        st = eng.states.get(sender)
        if st is None:
            return {}
        return {"position": [round(st.x, 2), round(st.y, 2)], "speed": round(st.speed, 2),
                "heading": round(st.angle, 1)}

    def before_messages(self, eng: "Engine") -> None: ...
    def on_message(self, eng: "Engine", receiver: str, cls: MsgClass, message: Dict[str, Any],
                   verdict: Dict[str, bool]) -> None: ...
    def after_messages(self, eng: "Engine") -> None: ...
    def first_contact(self, eng: "Engine", receiver: str, sender: str) -> Optional[Dict[str, float]]:
        return None

    def receivers(self, eng: "Engine", sender: str, cls: MsgClass) -> Optional[List[str]]:
        """Receivers of a message; None = every ego inside radio range."""
        return None

    def summary(self, eng: "Engine") -> Dict[str, Any]:
        return {}


class Engine:
    def __init__(self, scenario: Scenario, seed: int, *, refresh_every: Optional[int] = None,
                 accept_all: bool = False, arm: str = "main", duration_s: Optional[float] = None):
        if refresh_every is not None and (isinstance(refresh_every, bool) or not isinstance(refresh_every, int)
                                          or refresh_every < 1):
            raise ValueError(f"refresh_every must be an integer >= 1 or None, not {refresh_every!r}")
        self.scenario, self.seed, self.arm = scenario, int(seed), arm
        self.refresh_every, self.accept_all = refresh_every, bool(accept_all)
        self.duration_s = float(duration_s if duration_s is not None else scenario.duration_s)
        self.rng = random.Random(self.seed)
        self.t = 0.0
        self.now = 0.0
        clock = lambda: self.now  # noqa: E731  (the time of the message being verified)
        self.pki = RefreshablePKI(clock=clock, replay_cache_size=REPLAY_CACHE_SIZE)
        self.ssi = RefreshableSSI(clock=clock, replay_cache_size=REPLAY_CACHE_SIZE)
        self.role = InfrastructureLayer(clock=clock, refresh_every=refresh_every)
        self.role.freshness = FreshnessPolicy(replay_cache=True, replay_cache_size=REPLAY_CACHE_SIZE, clock=clock)

        self.states: Dict[str, State] = {}
        self.stations: Dict[str, Tuple[float, float]] = {}      # fixed stations: id -> position
        self.station_receivers: set = set()                      # fixed stations that also receive
        self.role_ids: set = set()
        self._phase: Dict[Tuple[str, str], float] = {}
        self._outbox: List[Tuple[float, int, str, MsgClass, Dict[str, Any], Optional[List[str]]]] = []
        self._n_out = 0
        self._seq = 0
        self._index: Dict[str, int] = {}
        self._names: List[str] = []
        self._cls_index = {name: i for i, name in enumerate(scenario.classes)}
        self._seen: Dict[Tuple[str, str, str], int] = defaultdict(int)
        # deliveries: (arrival_s, receiver, sender, class, stack, verify_ms, cold, ok, in_stats, slow)
        # cold = the layer took its first-contact path; slow = cold, or a role-layer revocation re-check:
        # the verifications that would pay for a status check (the extra-cost sweep)
        self.deliv: List[Tuple[float, int, int, int, int, float, bool, bool, bool, bool]] = []
        self.sign_ms: Dict[Tuple[str, str], List[float]] = defaultdict(list)
        self.auth_ms: Dict[Tuple[str, str], List[float]] = defaultdict(list)   # sign + verify, per delivery
        self.unsampled: Dict[str, int] = defaultdict(int)
        self.rejected: Dict[Tuple[str, str], Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.trusted: Dict[Tuple[str, str], float] = {}
        self.first_contacts: List[Dict[str, Any]] = []
        self.load_counts: List[int] = []
        self.attacks: Dict[str, Dict[str, Any]] = {}
        self.revoked_at: Dict[str, float] = {}
        self.exposure: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
        self.events: List[Dict[str, Any]] = []
        self.packages: Dict[str, Any] = defaultdict(lambda: __import__("collections").deque(maxlen=scenario.capture))
        self.net_sha256 = None
        self.sumo_version = None
        self.wall_s = None

    # ------------------------------------------------------------------ ids and geometry
    def _idx(self, name: str) -> int:
        i = self._index.get(name)
        if i is None:
            i = self._index[name] = len(self._names)
            self._names.append(name)
        return i

    def pos(self, ident: str) -> Optional[Tuple[float, float]]:
        st = self.states.get(ident)
        if st is not None:
            return (st.x, st.y)
        return self.stations.get(ident)

    def dist(self, a: str, b: str) -> Optional[float]:
        pa, pb = self.pos(a), self.pos(b)
        return None if pa is None or pb is None else math.dist(pa, pb)

    def log(self, kind: str, **fields: Any) -> None:
        self.events.append({"t": round(self.t, 3), "event": kind, **fields})

    # ------------------------------------------------------------------ enrolment
    def _enrol_vehicle(self, vid: str) -> None:
        self.pki.enroll(vid, {"source": "cav"})
        vin = hashlib.sha256(f"{self.seed}:{vid}".encode()).hexdigest()[:17].upper()
        self.ssi.enroll(vid, vin, "CAV", "Sim", 2026)

    def add_role(self, ident: str, kind: str, permitted: List[str], *, position: Optional[Tuple[float, float]] = None,
                 extra: Optional[Dict[str, Any]] = None, rogue: bool = False, receives: bool = False) -> None:
        """Issue a role credential (SSI). A fixed station also gets a PKI certificate so that its
        messages can be authenticated under PKI; a vehicle already has one."""
        self.role.enroll(ident, kind, permitted, position=position, extra=extra,
                         issuer=self.role.rogue_authority if rogue else None)
        self.role_ids.add(ident)
        if position is not None:
            self.stations[ident] = position
            self.pki.enroll(ident, {"source": "cav-station"})
            if receives:
                self.station_receivers.add(ident)

    def revoke(self, ident: str, reason: str = "compromised") -> None:
        """Revoke an identity in every layer it holds a credential in."""
        if ident in self.pki.provider.vehicles:
            self.pki.provider.revoke_credential(ident, reason)
        wallet = self.ssi.wallets.get(ident)
        if wallet is not None:
            self.ssi.issuer.revoke_credential(_doc(wallet["credential"])["id"], reason=reason)
        if ident in self.role_ids:
            self.role.revoke(ident, reason)
        self.revoked_at[ident] = self.t
        self.log("revoked", who=ident)

    # ------------------------------------------------------------------ sending
    def send(self, sender: str, cls_name: str, body: Optional[Dict[str, Any]] = None,
             receivers: Optional[List[str]] = None, at: Optional[float] = None) -> None:
        cls = self.scenario.classes[cls_name]
        self._n_out += 1
        self._outbox.append((self.t if at is None else at, self._n_out, sender, cls, dict(body or {}), receivers))

    def _periodic(self) -> None:
        dt = self.scenario.step_length
        for cls in self.scenario.classes.values():
            if cls.period_s is None:
                continue
            for s in self.scenario.senders(self, cls):
                key = (s, cls.name)
                phase = self._phase.get(key)
                if phase is None:
                    phase = self._phase[key] = self.rng.random() * cls.period_s
                # send times phase + n * period that fall in (t - dt, t]
                n = math.floor((self.t - phase) / cls.period_s + 1e-9)
                tau = phase + n * cls.period_s
                while tau > self.t - dt + 1e-9:
                    if tau >= 0:
                        self.send(s, cls.name, self.scenario.body(self, s, cls), at=tau)
                    tau -= cls.period_s

    def _receivers_of(self, sender: str) -> List[str]:
        p = self.pos(sender)
        if p is None:
            return []
        r2 = self.scenario.radio_range_m ** 2
        out = []
        for vid, st in self.states.items():
            if vid != sender and (st.x - p[0]) ** 2 + (st.y - p[1]) ** 2 <= r2 and self.scenario.is_ego(self, vid):
                out.append(vid)
        for sid in self.station_receivers:
            q = self.stations[sid]
            if sid != sender and (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 <= r2:
                out.append(sid)
        return out

    def _verify(self, stack: str, cls: MsgClass, receiver: str, package: Dict[str, Any],
                sender: str, tau: float) -> Tuple[bool, float, bool, Optional[str], bool]:
        """Returns (ok, verify_ms, cold, reason, slow)."""
        k = self.refresh_every
        if stack == "PKI":
            if k is not None:
                self._seen[("PKI", receiver, sender)] += 1
                if self._seen[("PKI", receiver, sender)] % k == 0:
                    self.pki.forget(receiver, package)
            ok, ms, cold = self.pki.verify(receiver, package, now=tau)
            return ok, ms, cold, None if ok else "rejected", cold
        if cls.kind == "role":
            # the layer re-checks its revocation registry on every k-th message from a cached signer
            entry = self.role._cache.get(receiver, {}).get(package.get("sender_did"))
            recheck = k is not None and entry is not None and (entry["seen"] + 1) % k == 0
            ok, ms, cold, reason = self.role.verify(receiver, package, now=tau)
            return ok, ms, cold, reason, cold or recheck
        if k is not None:
            self._seen[("SSI", receiver, sender)] += 1
            if self._seen[("SSI", receiver, sender)] % k == 0:
                self.ssi.forget(receiver, package)
        ok, ms, cold = self.ssi.verify(receiver, package, now=tau)
        return ok, ms, cold, None if ok else "rejected", cold

    def sign(self, sender: str, cls: MsgClass, message: Dict[str, Any]) -> Dict[str, Tuple[Dict[str, Any], float]]:
        out = {"PKI": self.pki.sign(sender, message)}
        out["SSI"] = self.role.sign(sender, message) if cls.kind == "role" else self.ssi.sign(sender, message)
        return out

    def message(self, sender: str, cls: MsgClass, body: Dict[str, Any], tau: float) -> Dict[str, Any]:
        self._seq += 1
        return {"msg_type": cls.name, "seq": self._seq, "sender": sender, "timestamp": round(tau, 4), **body}

    def _process(self, tau: float, sender: str, cls: MsgClass, body: Dict[str, Any],
                 receivers: Optional[List[str]]) -> None:
        if self.pos(sender) is None:
            return                      # the sender left the simulation
        if receivers is None:
            receivers = self.scenario.receivers(self, sender, cls)
        rx = [r for r in (receivers if receivers is not None else self._receivers_of(sender))
              if r != sender and self.pos(r) is not None]
        if not rx:
            self.unsampled[cls.name] += 1
            return
        self.now = tau
        msg = self.message(sender, cls, body, tau)
        signed = self.sign(sender, cls, msg)
        for stack in STACKS:
            self.sign_ms[(cls.name, stack)].append(signed[stack][1])
        order = STACKS if self._seq % 2 else STACKS[::-1]      # alternate, so neither stack always runs first
        ci, txi = self._cls_index[cls.name], self._idx(sender)
        for r in rx:
            verdict, cold_ms = {}, {}
            for stack in order:
                ok, ms, cold, reason, slow = self._verify(stack, cls, r, signed[stack][0], sender, tau)
                self.deliv.append((tau, self._idx(r), txi, ci, STACKS.index(stack), ms, cold, ok, True, slow))
                self.auth_ms[(cls.name, stack)].append(signed[stack][1] + ms)
                verdict[stack] = ok
                cold_ms[stack] = ms if cold else None
                if not ok:
                    self.rejected[(cls.name, stack)][reason or "rejected"] += 1
                self._exposure(sender, stack, cls, r, ok, tau)
            if self.scenario.capture and all(verdict.values()):
                self.packages[r].append({st: signed[st][0] for st in STACKS})
            if verdict[GATE_STACK] and (r, sender) not in self.trusted:
                self._first_contact(r, sender, tau, cold_ms)
            self.scenario.on_message(self, r, cls, msg, verdict)

    def _flush(self) -> None:
        box, self._outbox = sorted(self._outbox, key=lambda m: (m[0], m[1])), []
        for tau, _n, sender, cls, body, receivers in box:
            self._process(tau, sender, cls, body, receivers)
        if self._outbox:                # replies queued while processing go out in this step too
            self._flush()

    # ------------------------------------------------------------------ measures
    def _first_contact(self, receiver: str, sender: str, tau: float, cold_ms: Dict[str, Optional[float]]) -> None:
        self.trusted[(receiver, sender)] = tau
        rec: Dict[str, Any] = {"t": round(tau, 3), "receiver": receiver, "sender": sender,
                               "distance_m": self.dist(receiver, sender),
                               "cold_ms": {k: v for k, v in cold_ms.items() if v is not None}}
        extra = self.scenario.first_contact(self, receiver, sender)
        if extra:
            rec.update(extra)
        self.first_contacts.append(rec)

    def _exposure(self, sender: str, stack: str, cls: MsgClass, receiver: str, ok: bool, tau: float) -> None:
        t_rev = self.revoked_at.get(sender)
        if t_rev is None or tau < t_rev:
            return
        layer = "PKI" if stack == "PKI" else ("SSI-role" if cls.kind == "role" else "SSI-vehicle")
        e = self.exposure.setdefault((sender, layer, receiver),
                                     {"accepted": 0, "first_reject_t": None, "last_accept_t": None})
        if e["first_reject_t"] is not None:
            return
        if ok:
            e["accepted"] += 1
            e["last_accept_t"] = tau
        else:
            e["first_reject_t"] = tau

    def inject(self, tag: str, layer: str, receiver: str, package: Dict[str, Any], *, tau: Optional[float] = None,
               in_queue: bool = False, cls_name: Optional[str] = None) -> bool:
        """Present a forged or replayed package to a receiver. Returns True if it was REJECTED.
        `layer` is "PKI", "SSI" (vehicle layer) or "ROLE"."""
        tau = self.t if tau is None else tau
        self.now = tau
        if layer == "PKI":
            ok, ms, _cold = self.pki.verify(receiver, package, now=tau)
            reason = None if ok else "rejected"
        elif layer == "SSI":
            ok, ms, _cold = self.ssi.verify(receiver, package, now=tau)
            reason = None if ok else "rejected"
        elif layer == "ROLE":
            ok, ms, _cold, reason = self.role.verify(receiver, package, now=tau)
        else:
            raise ValueError(layer)
        a = self.attacks.setdefault(f"{tag}|{layer}", {"layer": layer, "sent": 0, "rejected": 0, "reasons": defaultdict(int)})
        a["sent"] += 1
        a["rejected"] += 0 if ok else 1
        a["reasons"][reason or "accepted"] += 1
        if in_queue:
            ci = self._cls_index[cls_name]
            self.deliv.append((tau, self._idx(receiver), self._idx("attacker"), ci,
                               0 if layer == "PKI" else 1, ms, False, ok, False, False))
        return not ok

    def _sample_load(self) -> None:
        r2 = self.scenario.radio_range_m ** 2
        items = list(self.states.items())
        for vid, st in items:
            if self.scenario.is_ego(self, vid):
                self.load_counts.append(sum(1 for o, s in items if o != vid
                                            and (s.x - st.x) ** 2 + (s.y - st.y) ** 2 <= r2))

    # ------------------------------------------------------------------ SUMO
    def _read_states(self) -> None:
        for vid in traci.simulation.getDepartedIDList():
            self._enrol_vehicle(vid)
        present = set(traci.vehicle.getIDList())
        for vid in list(self.states):
            if vid not in present:
                del self.states[vid]
        for vid in present:
            x, y = traci.vehicle.getPosition(vid)
            self.states[vid] = State(x, y, traci.vehicle.getSpeed(vid), traci.vehicle.getAngle(vid),
                                     traci.vehicle.getRoadID(vid), traci.vehicle.getLanePosition(vid),
                                     traci.vehicle.getLaneIndex(vid), traci.vehicle.getDistance(vid))

    def run(self) -> Dict[str, Any]:
        sc = self.scenario
        net = sc.build_net()
        self._sumo_log = net.parent / f"sumo_{self.arm}_{self.seed}.log"
        self._sumo_log.unlink(missing_ok=True)
        self.net_sha256 = hashlib.sha256(net.read_bytes()).hexdigest()
        cmd = [shutil.which("sumo") or "sumo", "-n", str(net), "-r", ",".join(str(p) for p in sc.route_files()),
               "--step-length", str(sc.step_length), "--seed", str(self.seed), "--no-step-log", "true",
               "--time-to-teleport", "-1", "--collision.action", "warn",
               "--default.action-step-length", str(sc.step_length), "--log", str(self._sumo_log), "--error-log",
               str(self._sumo_log)]
        if sc.additional_files():
            cmd += ["-a", ",".join(str(p) for p in sc.additional_files())]
        cmd += sc.sumo_options()
        t_wall = time.perf_counter()
        traci.start(cmd)
        try:
            self.sumo_version = traci.getVersion()[1]
            sc.setup(self)
            for _ in range(int(round(self.duration_s / sc.step_length))):
                traci.simulationStep()
                self.t = float(traci.simulation.getTime())
                self._read_states()
                if self.t < sc.messages_from_s:
                    continue
                sc.before_messages(self)
                self._periodic()
                self._flush()
                sc.after_messages(self)
                self._flush()
                self._sample_load()
        finally:
            traci.close()
        self.wall_s = time.perf_counter() - t_wall
        lines = self._sumo_log.read_text(errors="replace").splitlines() if self._sumo_log.exists() else []
        self.sumo_messages = [ln for ln in lines if ln.startswith(("Warning", "Error"))]
        return self.results()

    # ------------------------------------------------------------------ results
    def _queue_inputs(self, stack_i: int, class_i: Optional[int]) -> List[Dict[str, np.ndarray]]:
        by_rx: Dict[int, List[Tuple[float, float, bool, bool]]] = defaultdict(list)
        for tau, rxi, _tx, ci, si, ms, _cold, _ok, _stats, slow in self.deliv:
            if si == stack_i:
                by_rx[rxi].append((tau, ms, slow, class_i is None or ci == class_i))
        out = []
        for rows in by_rx.values():
            rows.sort(key=lambda r: r[0])
            a = np.array(rows, dtype=float)
            out.append({"arrival_s": a[:, 0], "service_ms": a[:, 1], "slow": a[:, 2].astype(bool),
                        "critical": a[:, 3].astype(bool)})
        return out

    def results(self) -> Dict[str, Any]:
        sc = self.scenario
        classes: Dict[str, Any] = {}
        for name, cls in sc.classes.items():
            ci = self._cls_index[name]
            entry: Dict[str, Any] = {"kind": cls.kind, "period_s": cls.period_s, "budget_ms": cls.budget_ms,
                                     "budget_source": cls.budget_source, "critical": cls.critical,
                                     "unsampled": self.unsampled.get(name, 0), "stacks": {}}
            for si, stack in enumerate(STACKS):
                rows = [d for d in self.deliv if d[3] == ci and d[4] == si and d[8]]
                warm = [d[5] for d in rows if not d[6] and d[7]]
                cold = [d[5] for d in rows if d[6] and d[7]]
                s: Dict[str, Any] = {
                    "deliveries": len(rows), "accepted": sum(1 for d in rows if d[7]),
                    "rejected": dict(self.rejected.get((name, stack), {})),
                    "sign_ms": summarise(self.sign_ms.get((name, stack), [])),
                    "verify_warm_ms": summarise(warm), "verify_cold_ms": summarise(cold),
                    "sign_plus_verify_ms": summarise(self.auth_ms.get((name, stack), [])),
                }
                q = self._queue_inputs(si, ci)
                auth = s["sign_plus_verify_ms"]
                if auth and cls.budget_ms is not None:
                    s["share_of_budget"] = {k: auth[k] / cls.budget_ms for k in ("median", "p95", "p99")}
                if q and cls.budget_ms is not None and cls.critical:
                    s["queue"] = {
                        "sojourn_ms_at_s1": {"p50": vqueue.pooled_p(q, 1.0, 50), "p95": vqueue.pooled_p(q, 1.0, 95),
                                             "p99": vqueue.pooled_p(q, 1.0, 99)},
                        "utilisation_at_s1": vqueue.max_utilisation(q, 1.0),
                        "headroom": {f"extra_{e:g}ms": vqueue.headroom(q, cls.budget_ms, 99.0, e)
                                     for e in EXTRA_MS_SWEEP},
                    }
                entry["stacks"][stack] = s
            classes[name] = entry
        load = np.asarray(self.load_counts, dtype=float)
        fc_dist = [f["distance_m"] for f in self.first_contacts if f.get("distance_m") is not None]
        exposure: Dict[str, Any] = {}
        for (who, layer, _rx), e in self.exposure.items():
            g = exposure.setdefault(f"{who}|{layer}", {"receivers": 0, "accepted": [], "still_accepted_at_end": 0,
                                                       "seconds": []})
            g["receivers"] += 1
            g["accepted"].append(e["accepted"])
            if e["first_reject_t"] is None:
                g["still_accepted_at_end"] += 1
            if e["last_accept_t"] is not None:
                g["seconds"].append(e["last_accept_t"] - self.revoked_at[who])
        for g in exposure.values():
            g["accepted_max"] = max(g["accepted"]) if g["accepted"] else 0
            g["accepted_median"] = float(np.median(g["accepted"])) if g["accepted"] else 0.0
            g["seconds_max"] = max(g["seconds"]) if g["seconds"] else 0.0
            del g["accepted"], g["seconds"]
        return {
            "scenario": sc.id, "title": sc.title, "arm": self.arm, "seed": self.seed,
            "config": {"duration_s": self.duration_s, "step_length_s": sc.step_length,
                       "radio_range_m": sc.radio_range_m, "refresh_every": self.refresh_every,
                       "accept_all": self.accept_all, "gate_stack": GATE_STACK, "backend": BACKEND,
                       "replay_cache_size": REPLAY_CACHE_SIZE},
            "sumo": {"version": self.sumo_version, "net_sha256": self.net_sha256,
                     "warnings": len(self.sumo_messages), "first_warnings": self.sumo_messages[:5]},
            "wall_s": self.wall_s,
            "vehicles_seen": len([n for n in self.pki.provider.vehicles if n not in self.stations]),
            "classes": classes,
            "load": {"neighbours_in_range": summarise(load) if load.size else None},
            "first_contact": {"pairs": len(self.first_contacts), "distance_m": summarise(fc_dist),
                              "cold_ms": {st: summarise([f["cold_ms"][st] for f in self.first_contacts
                                                         if st in f["cold_ms"]]) for st in STACKS},
                              "records": self.first_contacts if len(self.first_contacts) <= 400 else None},
            "attacks": {tag: {"layer": a["layer"], "sent": a["sent"], "rejected": a["rejected"],
                              "reasons": dict(a["reasons"])} for tag, a in self.attacks.items()},
            "revocation_exposure": exposure,
            "replay_cache_evicted_live": {"PKI": self.pki.freshness.evicted_live,
                                          "SSI": self.ssi.freshness.evicted_live,
                                          "ROLE": self.role.freshness.evicted_live},
            "scenario_summary": sc.summary(self),
            "events": self.events,
        }
