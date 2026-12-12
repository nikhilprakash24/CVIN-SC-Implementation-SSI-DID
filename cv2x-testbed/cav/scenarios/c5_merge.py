"""C5: a cooperative on-ramp merge.

A vehicle on the ramp, REQUEST_BEFORE_M short of the merge point, asks the mainline vehicle that will
arrive just behind it to open a gap (a manoeuvre request). That vehicle eases off only for a request that verifies, and answers; the merger
records the agreement only for an answer that verifies. Both messages are vehicle-class, so both
stacks verify them. Budget: 10 ms (3GPP TS 22.186, cooperative lane change, higher automation).

Arms: main (cooperation on), no_cooperation (no manoeuvre messages; the merge is SUMO's own).
Attacks: a genuine answer replayed 2 s later to the next merger, and an answer changed after signing.
Not covered: an answer that verifies but comes from the wrong vehicle. Matching the answering identity
to the vehicle addressed is an application check outside the identity layers, and is stated as such.
"""
from typing import Any, Dict, Optional

from .. import requirements as R
from ..engine import Engine, MsgClass, Scenario, traci

EGO_EVERY = 6
REQUEST_BEFORE_M = 120.0
LOOK_BEHIND_M = 80.0
EASE_OFF_MS, EASE_FOR_S = 4.0, 3.0


class C5Merge(Scenario):
    id = "c5_merge"
    title = "Cooperative on-ramp merge"
    duration_s = 90.0
    radio_range_m = R.RADIO_RANGE_M
    classes = {
        "BSM": MsgClass("BSM", "vehicle", 1 / R.RATES_HZ["BSM"], R.budget("R-BSM"), "R-BSM", True),
        "MCM_REQ": MsgClass("MCM_REQ", "vehicle", None, R.budget("R-MANOEUVRE"), "R-MANOEUVRE", True),
        "MCM_ACK": MsgClass("MCM_ACK", "vehicle", None, R.budget("R-MANOEUVRE"), "R-MANOEUVRE", True),
    }

    def __init__(self, cooperate: bool = True):
        self.cooperate = cooperate

    def setup(self, eng: Engine) -> None:
        self.order: Dict[str, int] = {}
        self.merges: Dict[str, Dict[str, Any]] = {}
        self.captured = None
        self.ramp_len = traci.lane.getLength("ramp_0")
        self.hw1_len = traci.lane.getLength("hw1_0")

    def is_ego(self, eng: Engine, vid: str) -> bool:
        if vid.startswith("ramp"):
            return True
        if vid not in self.order:
            self.order[vid] = len(self.order)
        return self.order[vid] % EGO_EVERY == 0

    def before_messages(self, eng: Engine) -> None:
        for v, st in eng.states.items():
            if not v.startswith("ramp"):
                continue
            m = self.merges.get(v)
            to_merge = self.ramp_len - st.lane_pos
            if m is None and st.road == "ramp" and to_merge <= REQUEST_BEFORE_M:
                m = self.merges[v] = {"request_t": eng.t, "target": None, "agreed_t": None, "merged_t": None,
                                      "min_speed": st.speed}
                if self.cooperate:
                    # the mainline vehicle in the right lane that reaches the merge point just after this one
                    behind = [((self.hw1_len - o.lane_pos) - to_merge, oid) for oid, o in eng.states.items()
                              if o.road == "hw1" and o.lane == 0 and -5.0 < (self.hw1_len - o.lane_pos) - to_merge <= LOOK_BEHIND_M]
                    if behind:
                        m["target"] = min(behind)[1]
                        eng.send(v, "MCM_REQ", {"to": m["target"], "lane": 1, "merge_in_m": round(to_merge, 1)},
                                 receivers=[m["target"]])
            if m is not None and m["merged_t"] is None:
                m["min_speed"] = min(m["min_speed"], st.speed)
                if st.road == "hw3" or (st.road == "hw2" and st.lane != 0):
                    m["merged_t"] = eng.t

    def on_message(self, eng: Engine, receiver: str, cls: MsgClass, message: Dict[str, Any],
                   verdict: Dict[str, bool]) -> None:
        ok = verdict["SSI"] or eng.accept_all
        if cls.name == "MCM_REQ" and ok and message.get("to") == receiver and receiver in eng.states:
            traci.vehicle.slowDown(receiver, max(eng.states[receiver].speed - EASE_OFF_MS, 8.0), EASE_FOR_S)   # gated
            eng.send(receiver, "MCM_ACK", {"to": message["sender"], "request": message["seq"]}, receivers=[message["sender"]])
        elif cls.name == "MCM_ACK" and ok and message.get("to") == receiver:
            m = self.merges.get(receiver)
            if m is not None and m["agreed_t"] is None:
                m["agreed_t"] = eng.t

    def after_messages(self, eng: Engine) -> None:
        agreed = [(v, m) for v, m in self.merges.items() if m["agreed_t"] is not None and m["target"] in eng.states]
        if self.captured is None and agreed:
            v, m = agreed[0]
            cls = self.classes["MCM_ACK"]
            msg = eng.message(m["target"], cls, {"to": v, "request": 0}, eng.t)
            self.captured = {"t": eng.t, "pkg": {k: p[0] for k, p in eng.sign(m["target"], cls, msg).items()}, "done": False}
            for layer in ("PKI", "SSI"):
                forged = dict(self.captured["pkg"][layer])
                forged["message"] = dict(forged["message"], to="someone_else")
                eng.inject("tampered_answer", layer, v, forged)
        c = self.captured
        if c is not None and not c["done"] and eng.t >= c["t"] + 2.0:
            later = [v for v in eng.states if v.startswith("ramp")]
            if later:
                c["done"] = True
                for v in later[:4]:
                    for layer in ("PKI", "SSI"):
                        eng.inject("replayed_answer", layer, v, c["pkg"][layer])

    def summary(self, eng: Engine) -> Dict[str, Any]:
        done = [m for m in self.merges.values() if m["merged_t"] is not None]
        on_lane = sorted(m["merged_t"] - m["request_t"] for m in done)
        speeds = sorted(m["min_speed"] for m in done)
        return {"cooperate": self.cooperate, "ramp_vehicles": len(self.merges), "merged": len(done),
                "merger_min_speed_median": speeds[len(speeds) // 2] if speeds else None,
                "requests": sum(1 for m in self.merges.values() if m["target"]),
                "agreed": sum(1 for m in self.merges.values() if m["agreed_t"] is not None),
                "request_point_to_merged_s_median": on_lane[len(on_lane) // 2] if on_lane else None,
                "request_point_to_merged_s_max": on_lane[-1] if on_lane else None}
