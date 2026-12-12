"""C3: a signalised intersection.

A roadside unit (RSU) at the junction broadcasts the signal phase (SPaT, 10 Hz) and the map (MAP,
1 Hz); both are role-class (an RSU credential names the intersection it may speak for). The SPaT
content is the real state of SUMO's signal. Vehicles broadcast BSMs. A sample of the vehicles (every
third departure) are the receivers.

First contact (measure M3): when a receiver first holds a verified SPaT, how far and how long it is
from the stop line; when it first trusts a vehicle on another approach, how long each has to the
junction centre.

Attacks, each of which the role layer must refuse for its own reason:
  rogue_rsu       an RSU whose credential comes from an authority nobody trusts   (credential_invalid)
  tampered_spat   a genuine SPaT with the signal state changed after signing      (wrong_key)
  other_rsu       a genuine RSU of another intersection speaking for this one     (binding)
  map_only_rsu    a genuine station permitted MAP only, sending SPaT              (not_permitted)
"""
from typing import Any, Dict, Optional

from .. import requirements as R
from ..engine import Engine, MsgClass, Scenario, traci

RSU, INTERSECTION, TLS = "rsu_J", "J", "c"
EGO_EVERY = 3
ATTACK_FROM_S = 20.0


class C3Intersection(Scenario):
    id = "c3_intersection"
    title = "Signalised intersection with SPaT and MAP"
    duration_s = 60.0
    radio_range_m = R.RADIO_RANGE_M
    classes = {
        "BSM": MsgClass("BSM", "vehicle", 1 / R.RATES_HZ["BSM"], R.budget("R-BSM"), "R-BSM", True),
        "SPAT": MsgClass("SPAT", "role", 1 / R.RATES_HZ["SPAT"], R.budget("R-SIGNAL"), "R-SIGNAL", True),
        "MAP": MsgClass("MAP", "role", 1 / R.RATES_HZ["MAP"], R.budget("R-SIGNAL"), "R-SIGNAL", False),
    }

    def setup(self, eng: Engine) -> None:
        self.order: Dict[str, int] = {}
        eng.add_role(RSU, "rsu", ["SPAT", "MAP"], position=(0.0, 0.0), extra={"intersectionId": INTERSECTION})
        eng.add_role("rsu_rogue", "rsu", ["SPAT", "MAP"], extra={"intersectionId": INTERSECTION}, rogue=True)
        eng.add_role("rsu_K", "rsu", ["SPAT", "MAP"], extra={"intersectionId": "K"})
        eng.add_role("rsu_maponly", "rsu", ["MAP"], extra={"intersectionId": INTERSECTION})
        self.lane_len = {e: traci.lane.getLength(f"{e}_0") for e in ("n2c", "s2c", "e2c", "w2c")}
        self.phase_changes, self._last_state = 0, None

    def is_ego(self, eng: Engine, vid: str) -> bool:
        if vid not in self.order:
            self.order[vid] = len(self.order)
        return self.order[vid] % EGO_EVERY == 0

    def senders(self, eng: Engine, cls: MsgClass):
        return list(eng.states) if cls.name == "BSM" else [RSU]

    def _spat(self, eng: Engine, rsu: str = RSU, intersection: str = INTERSECTION) -> Dict[str, Any]:
        return {"rsu": rsu, "intersection": intersection, "state": traci.trafficlight.getRedYellowGreenState(TLS),
                "next_switch_s": round(traci.trafficlight.getNextSwitch(TLS) - eng.t, 1)}

    def body(self, eng: Engine, sender: str, cls: MsgClass) -> Dict[str, Any]:
        if cls.name == "SPAT":
            return self._spat(eng)
        if cls.name == "MAP":
            return {"rsu": RSU, "intersection": INTERSECTION, "approaches": sorted(self.lane_len),
                    "stop_line_m": {k: round(v, 1) for k, v in sorted(self.lane_len.items())}}
        return super().body(eng, sender, cls)

    def before_messages(self, eng: Engine) -> None:
        state = traci.trafficlight.getRedYellowGreenState(TLS)
        if state != self._last_state:
            self.phase_changes += self._last_state is not None
            self._last_state = state

    def after_messages(self, eng: Engine) -> None:
        if eng.t < ATTACK_FROM_S or round(eng.t * 10) % 10 != 0:
            return
        victims = [v for v in sorted(eng.states) if self.is_ego(eng, v)][:3]
        if not victims:
            return
        spat = self.classes["SPAT"]
        genuine = eng.role.sign(RSU, eng.message(RSU, spat, self._spat(eng), eng.t))[0]
        tampered = dict(genuine)
        tampered["message"] = dict(genuine["message"], state="G" * len(genuine["message"]["state"]))
        forged = {
            "rogue_rsu": eng.role.sign("rsu_rogue", eng.message("rsu_rogue", spat, self._spat(eng, "rsu_rogue"), eng.t))[0],
            "tampered_spat": tampered,
            "other_rsu": eng.role.sign("rsu_K", eng.message("rsu_K", spat, self._spat(eng, "rsu_K"), eng.t))[0],
            "map_only_rsu": eng.role.sign("rsu_maponly", eng.message("rsu_maponly", spat,
                                                                    self._spat(eng, "rsu_maponly"), eng.t))[0],
        }
        for v in victims:
            for tag, pkg in forged.items():
                eng.inject(tag, "ROLE", v, pkg)

    def _to_centre(self, eng: Engine, vid: str) -> Optional[Dict[str, float]]:
        st = eng.states.get(vid)
        if st is None or st.road not in self.lane_len:
            return None
        d = self.lane_len[st.road] - st.lane_pos
        return {"m": d, "s": d / max(st.speed, 0.1), "road": st.road}

    def first_contact(self, eng: Engine, receiver: str, sender: str) -> Optional[Dict[str, float]]:
        rx = self._to_centre(eng, receiver)
        if rx is None:
            return None
        if sender == RSU:
            return {"kind": "rsu", "to_stop_line_m": rx["m"], "to_stop_line_s": rx["s"]}
        tx = self._to_centre(eng, sender)
        if tx is None or tx["road"] == rx["road"]:
            return None
        return {"kind": "crossing", "receiver_to_centre_s": rx["s"], "sender_to_centre_s": tx["s"]}

    def summary(self, eng: Engine) -> Dict[str, Any]:
        rsu = [f for f in eng.first_contacts if f.get("kind") == "rsu"]
        cross = [f for f in eng.first_contacts if f.get("kind") == "crossing"]
        med = lambda xs: sorted(xs)[len(xs) // 2] if xs else None  # noqa: E731
        return {"signal_phase_changes": self.phase_changes, "receivers": sum(1 for v, i in self.order.items() if i % EGO_EVERY == 0),
                "rsu_first_contacts": len(rsu),
                "to_stop_line_m_median": med([f["to_stop_line_m"] for f in rsu]),
                "to_stop_line_m_min": min((f["to_stop_line_m"] for f in rsu), default=None),
                "to_stop_line_s_min": min((f["to_stop_line_s"] for f in rsu), default=None),
                "crossing_first_contacts": len(cross),
                "crossing_min_time_to_centre_s": min((min(f["receiver_to_centre_s"], f["sender_to_centre_s"])
                                                      for f in cross), default=None)}
