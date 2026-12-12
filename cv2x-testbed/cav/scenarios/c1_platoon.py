"""C1: a truck platoon under cooperative adaptive cruise control (CACC), with a join.

Six trucks hold a 0.6 s time gap under SUMO's CACC model. Each member broadcasts a platoon control
message (PCM) 30 times a second to the other members; the budget is 10 ms (3GPP TS 22.186, platooning,
highest degree of automation). PCMs are role-class: a member holds a platoon credential that lists
the message types it may sign. A seventh truck with the credential asks to join at the tail; the
leader answers only a verified, permitted request, and the joiner switches to CACC only on a
verified answer (a gated action).

Attacks: a passenger car with a platoon credential from an authority nobody trusts sends PCMs and a
join request (must be refused: no join). At REVOKE_AT_S the credential of member p3 is revoked; the
members' acceptance of its PCMs afterwards is the revocation exposure (measure M5).
"""
from typing import Any, Dict, List, Optional

from .. import requirements as R
from ..engine import Engine, MsgClass, Scenario, traci

MEMBERS = ["p0", "p1", "p2", "p3", "p4", "p5"]
PERMITTED = ["PCM", "PJOIN", "PJOIN_ACK"]
JOIN_WITHIN_M = 80.0
REVOKE_AT_S = 45.0
REVOKED = "p3"
GHOST_FROM_S = 30.0


class C1Platoon(Scenario):
    id = "c1_platoon"
    title = "Truck platoon (CACC) with a join"
    duration_s = 60.0
    radio_range_m = R.RADIO_RANGE_M
    classes = {
        "BSM": MsgClass("BSM", "vehicle", 1 / R.RATES_HZ["BSM"], R.budget("R-BSM"), "R-BSM", True),
        "PCM": MsgClass("PCM", "role", 1 / R.RATES_HZ["PLATOON"], R.budget("R-PLATOON"), "R-PLATOON", True),
        "PJOIN": MsgClass("PJOIN", "role", None, R.budget("R-PLATOON"), "R-PLATOON", False),
        "PJOIN_ACK": MsgClass("PJOIN_ACK", "role", None, R.budget("R-PLATOON"), "R-PLATOON", False),
    }

    def setup(self, eng: Engine) -> None:
        self.members: List[str] = []
        self.enrolled: set = set()
        self.join = {"requested_t": None, "granted_t": None, "joined_t": None, "requests": 0}
        self.ghost: Optional[str] = None
        self.ghost_joins = 0
        self.gaps: List[float] = []
        self.revoked = False

    def is_ego(self, eng: Engine, vid: str) -> bool:
        return vid in MEMBERS or vid == "joiner"

    def senders(self, eng: Engine, cls: MsgClass):
        if cls.name == "BSM":
            return list(eng.states)
        if cls.name == "PCM":
            return [m for m in self.members if m in eng.states]
        return []

    def receivers(self, eng: Engine, sender: str, cls: MsgClass) -> Optional[List[str]]:
        if cls.name == "PCM":
            return [m for m in self.members if m in eng.states and (eng.dist(m, sender) or 1e9) <= self.radio_range_m]
        return None

    def body(self, eng: Engine, sender: str, cls: MsgClass) -> Dict[str, Any]:
        b = super().body(eng, sender, cls)
        if cls.name == "PCM":
            b.update({"platoon": "PL1", "index": self.members.index(sender), "accel": round(traci.vehicle.getAcceleration(sender), 2)})
        return b

    def before_messages(self, eng: Engine) -> None:
        for v in MEMBERS + ["joiner"]:
            if v in eng.states and v not in self.enrolled:
                eng.add_role(v, "platoon", PERMITTED, extra={"platoon": "PL1"})
                self.enrolled.add(v)
                if v in MEMBERS:
                    self.members.append(v)
        # time gaps actually held (front bumper to rear bumper, over the follower's speed)
        for a, b in zip(MEMBERS, MEMBERS[1:]):
            if a in eng.states and b in eng.states and eng.states[b].speed > 5 and eng.t > 30:
                self.gaps.append((eng.states[a].lane_pos - eng.states[b].lane_pos - 12.0) / eng.states[b].speed)
        # the join request, once the joiner is close behind the tail
        tail = self.members[-1] if self.members else None
        if ("joiner" in eng.states and tail in eng.states and "joiner" not in self.members
                and self.join["granted_t"] is None and "joiner" in self.enrolled):
            if eng.states[tail].lane_pos - eng.states["joiner"].lane_pos <= JOIN_WITHIN_M and round(eng.t * 10) % 10 == 0:
                if self.join["requested_t"] is None:
                    self.join["requested_t"] = eng.t
                self.join["requests"] += 1
                eng.send("joiner", "PJOIN", {"platoon": "PL1", "behind": tail}, receivers=["p0"])
        # the ghost: the first passenger car near the platoon, from GHOST_FROM_S
        if self.ghost is None and eng.t >= GHOST_FROM_S and "p0" in eng.states:
            near = [v for v in eng.states if v.startswith("cars") and (eng.dist(v, "p0") or 1e9) < 200]
            if near:
                self.ghost = sorted(near)[0]
                eng.add_role(self.ghost, "platoon", PERMITTED, extra={"platoon": "PL1"}, rogue=True)
                eng.log("ghost_chosen", who=self.ghost)
        if not self.revoked and eng.t >= REVOKE_AT_S and REVOKED in eng.states:
            self.revoked = True
            eng.revoke(REVOKED)

    def on_message(self, eng: Engine, receiver: str, cls: MsgClass, message: Dict[str, Any],
                   verdict: Dict[str, bool]) -> None:
        ok = verdict["SSI"] or eng.accept_all
        if cls.name == "PJOIN" and receiver == "p0" and ok and self.join["granted_t"] is None:
            self.join["granted_t"] = eng.t
            eng.send("p0", "PJOIN_ACK", {"platoon": "PL1", "to": message["sender"], "index": len(self.members)},
                     receivers=[message["sender"]])
        elif cls.name == "PJOIN_ACK" and receiver == "joiner" and ok and "joiner" not in self.members:
            self.join["joined_t"] = eng.t
            self.members.append("joiner")
            traci.vehicle.setType("joiner", "platoon_truck")      # the gated action: close up under CACC
            eng.log("joined", who="joiner")

    def after_messages(self, eng: Engine) -> None:
        g = self.ghost
        if g is None or g not in eng.states or round(eng.t * 10) % 5 != 0:
            return
        cls = self.classes
        st = eng.states[g]
        body = {"position": [round(st.x, 2), round(st.y, 2)], "speed": round(st.speed, 2), "platoon": "PL1", "index": 2}
        pcm = eng.role.sign(g, eng.message(g, cls["PCM"], body, eng.t))[0]
        for m in [m for m in self.members if m in eng.states and m != "joiner"][:3]:
            eng.inject("ghost_member_pcm", "ROLE", m, pcm)
        if "p0" in eng.states:
            req = eng.role.sign(g, eng.message(g, cls["PJOIN"], {"platoon": "PL1", "behind": "p5"}, eng.t))[0]
            if not eng.inject("ghost_join_request", "ROLE", "p0", req) or eng.accept_all:
                self.ghost_joins += 1

    def first_contact(self, eng: Engine, receiver: str, sender: str) -> Optional[Dict[str, float]]:
        rx, tx = eng.states.get(receiver), eng.states.get(sender)
        if rx is None or tx is None or rx.lane != tx.lane or rx.speed <= 1:
            return None
        return {"time_gap_s": abs(tx.lane_pos - rx.lane_pos) / rx.speed}

    def summary(self, eng: Engine) -> Dict[str, Any]:
        gaps = sorted(self.gaps)
        return {"members_at_end": list(self.members), "join": self.join, "ghost": self.ghost,
                "unauthorised_joins": self.ghost_joins,
                "time_gap_s_median": gaps[len(gaps) // 2] if gaps else None,
                "time_gap_s_p05": gaps[int(len(gaps) * 0.05)] if gaps else None,
                "revoked": REVOKED if self.revoked else None, "revoke_at_s": REVOKE_AT_S}
