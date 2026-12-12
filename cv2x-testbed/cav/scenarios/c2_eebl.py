"""C2: emergency electronic brake light on a highway.

A vehicle brakes hard and repeats an event warning at 10 Hz while it decelerates. Every vehicle in
range verifies the warning. SUMO's followers brake by their own car-following model whether or not a
warning arrives, so this scenario gates no action: it measures where the warning lands (distance and
stopping margin of each receiver when it first holds a verified warning) and what identity adds.

Attacks: (a) the warning replayed 2 s later; (b) the same warning replayed inside the freshness
window; (c) a warning whose payload was changed after signing.
"""
from typing import Any, Dict, Optional

from .. import requirements as R
from ..engine import Engine, MsgClass, Scenario, traci

BRAKE_AT_S = 30.0
BRAKE_FOR_S = 6.0
REACTION_S = 1.0        # driver reaction time used for the stopping margin (stated assumption)
COMFORT_DECEL = 4.5     # m/s^2, the vType's decel


class C2EEBL(Scenario):
    id = "c2_eebl"
    title = "Emergency electronic brake light on a highway"
    duration_s = 45.0
    radio_range_m = R.RADIO_RANGE_M
    classes = {
        "BSM": MsgClass("BSM", "vehicle", 1 / R.RATES_HZ["BSM"], R.budget("R-BSM"), "R-BSM", True),
        "EEBL": MsgClass("EEBL", "vehicle", None, R.budget("R-EVENT"), "R-EVENT", True),
    }

    def setup(self, eng: Engine) -> None:
        self.braking = False
        self.captured = None
        self.warned: Dict[str, Dict[str, float]] = {}
        self.replayed = False

    def before_messages(self, eng: Engine) -> None:
        if "lead" not in eng.states:
            return
        if not self.braking and eng.t >= BRAKE_AT_S:
            self.braking = True
            traci.vehicle.setSpeedMode("lead", 0)          # ignore safe-speed checks: this is the hazard
            traci.vehicle.slowDown("lead", 0.0, 4.2)        # about 8 m/s^2 from 33 m/s
            eng.log("hard_braking", who="lead", speed=eng.states["lead"].speed)
        if self.braking and eng.t < BRAKE_AT_S + BRAKE_FOR_S:
            st = eng.states["lead"]
            eng.send("lead", "EEBL", {"position": [round(st.x, 2), round(st.y, 2)], "speed": round(st.speed, 2),
                                      "event": "hard_braking", "lane": st.lane})

    def on_message(self, eng: Engine, receiver: str, cls: MsgClass, message: Dict[str, Any],
                   verdict: Dict[str, bool]) -> None:
        if cls.name != "EEBL" or not verdict["SSI"] or receiver in self.warned:
            return
        rx, tx = eng.states[receiver], eng.states.get("lead")
        if tx is None:
            return
        behind = tx.lane_pos - rx.lane_pos
        stop = rx.speed * REACTION_S + rx.speed ** 2 / (2 * COMFORT_DECEL)
        self.warned[receiver] = {"t": eng.t, "behind_m": behind, "speed": rx.speed,
                                 "stopping_distance_m": stop, "margin_m": behind - stop}

    def after_messages(self, eng: Engine) -> None:
        # capture one genuine warning, then attack with it
        if self.braking and self.captured is None and "lead" in eng.states and eng.t >= BRAKE_AT_S + 1.0:
            cls = self.classes["EEBL"]
            st = eng.states["lead"]
            msg = eng.message("lead", cls, {"position": [round(st.x, 2), round(st.y, 2)],
                                            "speed": round(st.speed, 2), "event": "hard_braking", "lane": st.lane}, eng.t)
            signed = eng.sign("lead", cls, msg)
            self.captured = (eng.t, {k: v[0] for k, v in signed.items()})
            victims = [v for v in eng.states if v != "lead"][:5]
            for v in victims:                      # genuine delivery first, then (b) an immediate replay
                eng.pki.verify(v, self.captured[1]["PKI"], now=eng.t)
                eng.ssi.verify(v, self.captured[1]["SSI"], now=eng.t)
                eng.inject("replay_in_window", "PKI", v, self.captured[1]["PKI"])
                eng.inject("replay_in_window", "SSI", v, self.captured[1]["SSI"])
                for layer in ("PKI", "SSI"):       # (c) payload changed after signing
                    forged = dict(self.captured[1][layer])
                    forged["message"] = dict(forged["message"], seq=forged["message"]["seq"] + 10_000, speed=0.0,
                                             event="hard_braking_forged")
                    eng.inject("tampered_warning", layer, v, forged)
            self.victims = victims
        if self.captured is not None and not self.replayed and eng.t >= self.captured[0] + 2.0:
            self.replayed = True
            for v in [v for v in self.victims if v in eng.states]:      # (a) stale replay, to fresh receivers too
                eng.inject("replay_after_2s", "PKI", v, self.captured[1]["PKI"])
                eng.inject("replay_after_2s", "SSI", v, self.captured[1]["SSI"])

    def first_contact(self, eng: Engine, receiver: str, sender: str) -> Optional[Dict[str, float]]:
        return None

    def summary(self, eng: Engine) -> Dict[str, Any]:
        w = list(self.warned.values())
        following = [x for x in w if x["behind_m"] > 0]
        return {"braked": self.braking, "receivers_warned": len(w), "following_receivers": len(following),
                "following_with_positive_margin": sum(1 for x in following if x["margin_m"] > 0),
                "min_margin_m": min((x["margin_m"] for x in following), default=None),
                "reaction_s": REACTION_S, "comfort_decel": COMFORT_DECEL}
