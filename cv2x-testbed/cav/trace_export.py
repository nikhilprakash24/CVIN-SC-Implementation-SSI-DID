#!/usr/bin/env python3
"""Event traces of the CAV scenarios, in the visual layer's format (docs/PLAN_CAV_TRACES.md).

The engine (cav/engine.py) is not edited. `TracedEngine` is a subclass that calls the unchanged
methods and records what passes through them, so a traced run takes the same decisions as an
untraced run of the same seed (tests/test_cav_trace.py checks the counts).

Format: cvin-v2v-trace/1 (docs/visual/TRACE_SCHEMA.md), additive fields only. The suite verifies
every message under both stacks and the format carries one verdict per delivery, so a run writes
two files, one per stack:

    python3 cav/trace_export.py c1_platoon main 1 --out-dir cav/traces
        -> cav/traces/c1_platoon__main__seed1__pki.jsonl.gz and ...__ssi.jsonl.gz
    python3 cav/trace_export.py --all --out-dir cav/traces      # the main arm of every scenario, seed 1

Python's string-hash seed. The unchanged engine iterates a set of vehicle ids when it reads the
simulation state, so the order in which senders draw their send phases, and with it the message
counts of a run, depends on PYTHONHASHSEED as well as on the seed. This script therefore re-starts
itself with PYTHONHASHSEED=0 and writes that value in the header; a traced and an untraced run
agree in every count only when both use the same hash seed.

A trace is an illustration of one run. Its timings are those of one run on a shared host; they
are not results of record and no number is to be quoted from them. A trace holds no key material,
no signature and no credential.
"""
import argparse
import os
import gzip
import json
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
TESTBED = HERE.parent
ROOT = TESTBED.parent
for _p in (str(TESTBED), str(TESTBED / "sumo")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from cav import engine as E  # noqa: E402
from cav.registry import ARMS, SCENARIOS  # noqa: E402

SCHEMA = "cvin-v2v-trace/1"
HASH_SEED = "0"
STACK_FILE = {"PKI": "pki", "SSI": "ssi"}
CAVEAT = ("no radio channel, no MAC: in-process delivery to every receiver in range; timings are one run on a "
          "shared host and are not results of record")


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True).stdout.strip()


def environment() -> Dict[str, Any]:
    scope = ["cv2x-testbed/cav", "cv2x-testbed/sumo"]
    return {"git_commit": _git("rev-parse", "--short", "HEAD"),
            "code_dirty": bool(_git("status", "--porcelain", "--", *scope, ":(exclude)cv2x-testbed/cav/traces")),
            "scope": " ".join(scope), "pythonhashseed": os.environ.get("PYTHONHASHSEED"), "python": platform.python_version(), "platform": platform.platform()}


def network_shapes(net_path: Path) -> List[Dict[str, Any]]:
    """Lane centre lines of the built network, so a reader can draw the road without SUMO."""
    import sumolib
    out = []
    for edge in sumolib.net.readNet(str(net_path)).getEdges():
        out.append({"id": edge.getID(), "lanes": [
            {"id": lane.getID(), "width": lane.getWidth(),
             "shape": [[round(x, 2), round(y, 2)] for x, y in lane.getShape()]} for lane in edge.getLanes()]})
    return out


class TracedEngine(E.Engine):
    """The engine, with a recorder on the methods a message passes through. No method changes a decision."""

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self.trace: Dict[str, List[Dict[str, Any]]] = {s: [] for s in E.STACKS}
        self._pending_tx: Dict[str, Optional[Dict[str, Any]]] = {s: None for s in E.STACKS}
        self._net_path: Optional[Path] = None

    def _both(self, event: Dict[str, Any]) -> None:
        for s in E.STACKS:
            self.trace[s].append(dict(event, pop=STACK_FILE[s]) if event["type"] == "enroll" else event)

    # ---- identities
    def _enrol_vehicle(self, vid: str) -> None:
        super()._enrol_vehicle(vid)
        self._both({"type": "enroll", "t": round(self.t, 3), "id": vid, "vtype": "vehicle"})

    def add_role(self, ident: str, kind: str, permitted: List[str], *, position=None, extra=None,
                 rogue: bool = False, receives: bool = False) -> None:
        super().add_role(ident, kind, permitted, position=position, extra=extra, rogue=rogue, receives=receives)
        self._both({"type": "enroll", "t": round(self.t, 3), "id": ident, "vtype": f"role:{kind}",
                    "role": kind, "permitted": list(permitted), "rogue_issuer": bool(rogue),
                    "x": None if position is None else position[0], "y": None if position is None else position[1]})

    def revoke(self, ident: str, reason: str = "compromised") -> None:
        super().revoke(ident, reason)
        self._both({"type": "revoke", "t": round(self.t, 3), "station": ident, "why": reason})

    def log(self, kind: str, **fields: Any) -> None:
        super().log(kind, **fields)
        if kind != "revoked":            # already written as a `revoke` event
            self._both({"type": "scenario", "t": round(self.t, 3), "event": kind, **fields})

    # ---- positions
    def _read_states(self) -> None:
        super()._read_states()
        base = [(vid, round(st.x, 2), round(st.y, 2), round(st.speed, 2), round(st.angle, 1), f"{st.road}_{st.lane}")
                for vid, st in self.states.items()]
        signals = {tl: E.traci.trafficlight.getRedYellowGreenState(tl) for tl in E.traci.trafficlight.getIDList()}
        for s in E.STACKS:
            ev: Dict[str, Any] = {"type": "step", "t": round(self.t, 3), "vehicles": [
                {"id": v, "x": x, "y": y, "speed": sp, "heading": hd, "pop": STACK_FILE[s], "lane": ln}
                for v, x, y, sp, hd, ln in base]}
            if signals:
                ev["signals"] = signals
            self.trace[s].append(ev)

    # ---- messages
    def sign(self, sender: str, cls: E.MsgClass, message: Dict[str, Any]):
        out = super().sign(sender, cls, message)
        # A scenario also calls sign() to build a package that it then forges or replays. Only a
        # message that reaches a receiver is a `tx`, so the event waits for its first verification.
        self._pending_tx = {s: {"type": "tx", "t": message["timestamp"], "msg": f"m{message['seq']}",
                                "from": sender, "kind": cls.name, "cls": cls.kind, "attack": None,
                                "sign_ms": round(out[s][1], 4)} for s in E.STACKS}
        return out

    def _verify(self, stack: str, cls: E.MsgClass, receiver: str, package: Dict[str, Any], sender: str,
                tau: float) -> Tuple[bool, float, bool, Optional[str], bool]:
        ok, ms, cold, reason, slow = super()._verify(stack, cls, receiver, package, sender, tau)
        pending = self._pending_tx.get(stack)
        if pending is not None and pending["msg"] == f"m{self._seq}":
            self.trace[stack].append(pending)
            self._pending_tx[stack] = None
        self.trace[stack].append({"type": "rx", "t": round(tau, 4), "msg": f"m{self._seq}", "to": receiver,
                                  "path": "cold" if cold else "warm", "ok": bool(ok),
                                  "reason": None if ok else "rejected", "why": None if ok else reason,
                                  "slow": bool(slow), "verify_ms": round(ms, 4)})
        return ok, ms, cold, reason, slow

    def inject(self, tag: str, layer: str, receiver: str, package: Dict[str, Any], *, tau: Optional[float] = None,
               in_queue: bool = False, cls_name: Optional[str] = None) -> bool:
        before = dict(self.attacks.get(f"{tag}|{layer}", {}).get("reasons", {}))
        rejected = super().inject(tag, layer, receiver, package, tau=tau, in_queue=in_queue, cls_name=cls_name)
        after = self.attacks[f"{tag}|{layer}"]["reasons"]
        why = next((r for r, n in after.items() if n != before.get(r, 0)), None)
        self.trace["PKI" if layer == "PKI" else "SSI"].append(
            {"type": "attack", "t": round(self.t if tau is None else tau, 4), "id": tag, "rejected": bool(rejected),
             "reason": None if why == "accepted" else why, "expected": None, "cold": None,
             "layer": layer, "to": receiver})
        return rejected

    # ---- run and write
    def run(self) -> Dict[str, Any]:
        self._net_path = self.scenario.build_net()
        return super().run()

    def header(self, stack: str) -> Dict[str, Any]:
        sc = self.scenario
        return {"type": "header", "schema": SCHEMA, "mobility": "traci", "backend": E.BACKEND, "seed": self.seed,
                "step_ms": round(sc.step_length * 1000), "vehicles": len(self.pki.provider.vehicles) - len(self.stations),
                "radius_m": sc.radio_range_m, "max_receivers": None, "rsu": bool(self.stations),
                "rsus": [{"id": i, "x": p[0], "y": p[1]} for i, p in sorted(self.stations.items())],
                "refresh_k": self.refresh_every, "revoke_rsu_at": None,
                "net": f"cv2x-testbed/cav/networks/{sc.id} (SUMO {self.sumo_version}, sha256 {self.net_sha256[:12]})",
                "environment": environment(), "caveat": CAVEAT,
                # additive (docs/cav-scenarios/HANDOFF_VISUAL.md)
                "scenario": sc.id, "title": sc.title, "arm": self.arm, "stack": stack,
                "duration_s": self.duration_s, "messages_from_s": sc.messages_from_s,
                "classes": {n: {"kind": c.kind, "period_s": c.period_s, "budget_ms": c.budget_ms,
                                "critical": c.critical} for n, c in sc.classes.items()},
                "edges": network_shapes(self._net_path)}

    def write(self, out_dir: Path) -> List[Path]:
        out_dir.mkdir(parents=True, exist_ok=True)
        paths = []
        for stack in E.STACKS:
            p = out_dir / f"{self.scenario.id}__{self.arm}__seed{self.seed}__{STACK_FILE[stack]}.jsonl.gz"
            with gzip.GzipFile(p, "wb", mtime=0) as raw:      # mtime 0: the same run gives the same bytes
                raw.write((json.dumps(self.header(stack), default=float) + "\n").encode())
                for ev in self.trace[stack]:
                    raw.write((json.dumps(ev, default=float) + "\n").encode())
            paths.append(p)
        return paths


def make(scenario_id: str, arm: str, seed: int, duration_s: Optional[float] = None,
         refresh_every: Optional[int] = None) -> TracedEngine:
    """An arm of the registry, or, with `refresh_every`, the main arm with a re-check every k messages
    (named k<k>; the registry has no such arm for every scenario and is not edited)."""
    sc_kwargs, eng_kwargs = ARMS[scenario_id][arm]
    if refresh_every is not None:
        arm, eng_kwargs = f"k{refresh_every}", dict(eng_kwargs, refresh_every=refresh_every)
    return TracedEngine(SCENARIOS[scenario_id](**sc_kwargs), seed, arm=arm, duration_s=duration_s, **eng_kwargs)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("scenario", nargs="?"); ap.add_argument("arm", nargs="?", default="main")
    ap.add_argument("seed", nargs="?", type=int, default=1)
    ap.add_argument("--all", action="store_true", help="the main arm of every scenario")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--refresh", type=int, default=None, help="re-check every K messages (arm name becomes kK)")
    ap.add_argument("--result", help="also write the run's result JSON here (single run only)")
    a = ap.parse_args()
    if os.environ.get("PYTHONHASHSEED") is None:     # see the module docstring
        return subprocess.run([sys.executable, *sys.argv], env=dict(os.environ, PYTHONHASHSEED=HASH_SEED)).returncode
    jobs = [(s, "main", a.seed) for s in SCENARIOS] if a.all else [(a.scenario, a.arm, a.seed)]
    for scenario, arm, seed in jobs:
        if a.all:        # one SUMO simulation per process
            subprocess.run([sys.executable, __file__, scenario, arm, str(seed), "--out-dir", a.out_dir], check=True)
            continue
        eng = make(scenario, arm, seed, a.duration, a.refresh)
        result = eng.run()
        for p in eng.write(Path(a.out_dir)):
            print("->", p, f"{p.stat().st_size / 1e6:.2f} MB")
        if a.result:
            Path(a.result).write_text(json.dumps(result, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
