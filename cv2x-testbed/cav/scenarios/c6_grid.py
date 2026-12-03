"""C6: a congested urban grid, the load case.

A 5 x 5 grid of signals, 150 m apart, filled for 30 s before any message is sent. Radio range covers
most of the grid, so a receiver hears most of the vehicles. Ten vehicles are the receivers. This
scenario gives the peak verification load (measure M4) and the headroom under it (M2).

Arm `flood`: an attacker re-sends, to every receiver, FLOOD_PER_STEP packages that the receiver has
already accepted. Each must be refused by the replay check; the refusals still occupy the verifier,
so the arm reports the headroom that is left under the flood.
"""
from typing import Any, Dict

from .. import requirements as R
from ..engine import Engine, MsgClass, Scenario

RECEIVERS = 10
EGO_EVERY = 6
FLOOD_PER_STEP = 30


class C6Grid(Scenario):
    id = "c6_grid"
    title = "Congested urban grid (load case)"
    duration_s = 60.0
    messages_from_s = 30.0
    radio_range_m = R.RADIO_RANGE_M
    classes = {
        "BSM": MsgClass("BSM", "vehicle", 1 / R.RATES_HZ["BSM"], R.budget("R-BSM"), "R-BSM", True),
        "FLOOD": MsgClass("FLOOD", "vehicle", None, None, "-", False),
    }

    def __init__(self, flood: bool = False):
        self.flood = flood
        self.capture = 64 if flood else 0

    def setup(self, eng: Engine) -> None:
        self.order: Dict[str, int] = {}
        self.egos: set = set()

    def is_ego(self, eng: Engine, vid: str) -> bool:
        if vid not in self.order:
            self.order[vid] = len(self.order)
            if self.order[vid] % EGO_EVERY == 0 and len(self.egos) < RECEIVERS:
                self.egos.add(vid)
        return vid in self.egos

    def after_messages(self, eng: Engine) -> None:
        if not self.flood:
            return
        dt = self.step_length
        for ego in sorted(self.egos):
            held = eng.packages.get(ego)
            if ego not in eng.states or not held:
                continue
            for _ in range(FLOOD_PER_STEP):
                pkg = held[eng.rng.randrange(len(held))]
                tau = eng.t - dt * eng.rng.random()
                eng.inject("replay_flood", "PKI", ego, pkg["PKI"], tau=tau, in_queue=True, cls_name="FLOOD")
                eng.inject("replay_flood", "SSI", ego, pkg["SSI"], tau=tau, in_queue=True, cls_name="FLOOD")

    def summary(self, eng: Engine) -> Dict[str, Any]:
        return {"flood": self.flood, "receivers": len(self.egos), "vehicles_at_end": len(eng.states),
                "flood_per_receiver_per_s": FLOOD_PER_STEP / self.step_length if self.flood else 0}
