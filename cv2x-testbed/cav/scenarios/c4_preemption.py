"""C4: emergency-vehicle signal preemption on an arterial with three signals.

The emergency vehicle (EV) obeys the signals, so any time it gains comes from preemption. Within range
of the next signal it sends a signal request (SRM) once a second. The signal controller grants green
on the EV's approach only for a request that verifies under the role layer (an emergency-role
credential that permits SRM), and answers with a signal status message (SSM).

An ordinary car, the intruder, sends the same requests with an emergency credential from an authority
nobody trusts.

Arms (measure M7, the physical effect of the identity check):
  main            the controller verifies; the EV is granted, the intruder refused
  no_preemption   the EV sends nothing (baseline travel time); the intruder is still refused
  accept_all      the controller acts on every request (no identity check): the counterfactual
  revocation      as main, and the EV's role is revoked once it is REVOKE_BEFORE_M from the second
                  signal (measure M5: how long that controller keeps accepting it)
"""
from typing import Any, Dict, Optional

from .. import requirements as R
from ..engine import Engine, MsgClass, Scenario, traci

SIGNALS = {"J1": 400.0, "J2": 800.0, "J3": 1200.0}
REQUEST_RANGE_M = 300.0
HOLD_GREEN_S = 6.0
REVOKE_BEFORE_M = 200.0
EGO_EVERY = 12
END_X = 1500.0


class C4Preemption(Scenario):
    id = "c4_preemption"
    title = "Emergency-vehicle signal preemption"
    duration_s = 120.0
    radio_range_m = R.RADIO_RANGE_M
    classes = {
        "BSM": MsgClass("BSM", "vehicle", 1 / R.RATES_HZ["BSM"], R.budget("R-BSM"), "R-BSM", True),
        "SRM": MsgClass("SRM", "role", None, R.budget("R-SIGNAL"), "R-SIGNAL", True),
        "SSM": MsgClass("SSM", "role", None, R.budget("R-SIGNAL"), "R-SIGNAL", True),
    }

    def __init__(self, preempt: bool = True, revoke: bool = False):
        self.preempt, self.do_revoke = preempt, revoke

    def setup(self, eng: Engine) -> None:
        self.order: Dict[str, int] = {}
        self.green: Dict[str, int] = {}
        for j, x in SIGNALS.items():
            eng.add_role(f"ctl_{j}", "controller", ["SSM"], position=(x, 0.0), extra={"intersectionId": j}, receives=True)
            self.green[j] = self._arterial_green(j)
        self.roles_done: set = set()
        self.grants = {j: {"ev": 0, "intruder": 0, "first_ev_t": None, "ev_after_revocation": 0} for j in SIGNALS}
        self.ev = {"depart_t": None, "end_t": None, "waiting_s": 0.0}
        self.wait: Dict[str, float] = {}
        self.revoked = False

    @staticmethod
    def _arterial_green(j: str) -> int:
        """The phase that gives the west-to-east arterial movement green."""
        links = traci.trafficlight.getControlledLinks(j)
        idx = [i for i, ln in enumerate(links) if ln and ln[0][0].startswith(("W_", "J1_J2", "J2_J3"))
               and ln[0][1].split("_")[0] != ln[0][0].split("_")[0]]
        idx = [i for i in idx if links[i][0][0].split("_")[1] == j and links[i][0][1].split("_")[0] == j]
        phases = traci.trafficlight.getAllProgramLogics(j)[0].phases
        best = max(range(len(phases)), key=lambda p: sum(phases[p].state[i] in "Gg" for i in idx) * 10
                   + sum(phases[p].state[i] == "G" for i in idx))
        return best

    def is_ego(self, eng: Engine, vid: str) -> bool:
        if vid == "ev":
            return True
        if vid not in self.order:
            self.order[vid] = len(self.order)
        return self.order[vid] % EGO_EVERY == 0

    def _next_signal(self, x: float) -> Optional[str]:
        ahead = [(sx - x, j) for j, sx in SIGNALS.items() if 0 < sx - x <= REQUEST_RANGE_M]
        return min(ahead)[1] if ahead else None

    def _grant(self, eng: Engine, j: str, who: str) -> None:
        traci.trafficlight.setPhase(j, self.green[j])
        traci.trafficlight.setPhaseDuration(j, HOLD_GREEN_S)
        g = self.grants[j]
        g[who] += 1
        if who == "ev" and self.revoked:
            g["ev_after_revocation"] += 1
        if who == "ev" and g["first_ev_t"] is None:
            g["first_ev_t"] = eng.t
            eng.log("preemption_granted", signal=j, to=who)

    def before_messages(self, eng: Engine) -> None:
        for v, kwargs in (("ev", {}), ("intruder", {"rogue": True})):
            if v in eng.states and v not in self.roles_done:
                eng.add_role(v, "emergency", ["SRM"], **kwargs)
                self.roles_done.add(v)
        for v, st in eng.states.items():
            self.wait[v] = traci.vehicle.getAccumulatedWaitingTime(v)
        if "ev" in eng.states:
            st = eng.states["ev"]
            if self.ev["depart_t"] is None:
                self.ev["depart_t"] = eng.t
            self.ev["waiting_s"] = max(self.ev["waiting_s"], self.wait["ev"])
            if self.ev["end_t"] is None and st.x >= END_X:
                self.ev["end_t"] = eng.t
            if self.do_revoke and not self.revoked and 0 < SIGNALS["J2"] - st.x <= REVOKE_BEFORE_M:
                self.revoked = True
                eng.revoke("ev")
        if round(eng.t * 10) % 10 != 0:
            return
        if self.preempt and "ev" in eng.states:
            st = eng.states["ev"]
            j = self._next_signal(st.x)
            if j is not None:
                eng.send("ev", "SRM", {"intersection": j, "approach": "W", "eta_s": round((SIGNALS[j] - st.x) / max(st.speed, 1.0), 1)},
                         receivers=[f"ctl_{j}"])

    def on_message(self, eng: Engine, receiver: str, cls: MsgClass, message: Dict[str, Any],
                   verdict: Dict[str, bool]) -> None:
        if cls.name == "SRM" and receiver.startswith("ctl_") and (verdict["SSI"] or eng.accept_all):
            j = receiver[4:]
            self._grant(eng, j, "ev")
            eng.send(receiver, "SSM", {"intersection": j, "granted": True, "to": message["sender"]},
                     receivers=[message["sender"]])

    def after_messages(self, eng: Engine) -> None:
        if "intruder" not in eng.states or "intruder" not in self.roles_done or round(eng.t * 10) % 10 != 0:
            return
        st = eng.states["intruder"]
        j = self._next_signal(st.x)
        if j is None:
            return
        msg = eng.message("intruder", self.classes["SRM"], {"intersection": j, "approach": "W", "eta_s": 5.0}, eng.t)
        rejected = eng.inject("unauthorised_preemption", "ROLE", f"ctl_{j}", eng.role.sign("intruder", msg)[0])
        if not rejected or eng.accept_all:
            self._grant(eng, j, "intruder")

    def first_contact(self, eng: Engine, receiver: str, sender: str) -> Optional[Dict[str, float]]:
        if receiver.startswith("ctl_") and sender == "ev" and "ev" in eng.states:
            st = eng.states["ev"]
            d = SIGNALS[receiver[4:]] - st.x
            return {"kind": "request", "to_stop_line_m": d, "to_stop_line_s": d / max(st.speed, 0.1)}
        return None

    def summary(self, eng: Engine) -> Dict[str, Any]:
        cross = [w for v, w in self.wait.items() if v.startswith("cross")]
        art = [w for v, w in self.wait.items() if v.startswith("art")]
        mean = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731
        tt = None if self.ev["end_t"] is None or self.ev["depart_t"] is None else self.ev["end_t"] - self.ev["depart_t"]
        return {"preempt": self.preempt, "ev_travel_time_s": tt, "ev_waiting_s": self.ev["waiting_s"],
                "ev_finished": self.ev["end_t"] is not None,
                "signals_granted_to_ev": sum(1 for g in self.grants.values() if g["ev"] > 0),
                "grants_to_intruder": sum(g["intruder"] for g in self.grants.values()),
                "signals_granted_to_intruder": sum(1 for g in self.grants.values() if g["intruder"] > 0),
                "cross_street_mean_waiting_s": mean(cross), "cross_street_vehicles": len(cross),
                "arterial_mean_waiting_s": mean(art), "revoked": self.revoked,
                "grants_after_revocation": None if not self.revoked else {
                    j: g["ev_after_revocation"] for j, g in self.grants.items()}}
