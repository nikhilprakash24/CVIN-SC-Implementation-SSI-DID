"""The scenarios and their arms. An arm is (scenario keyword arguments, engine keyword arguments).

`latency` marks the arms whose latency and headroom figures are results of record; those runs are
executed one at a time. The other arms report counts and traffic outcomes only.
"""
from .scenarios.c1_platoon import C1Platoon
from .scenarios.c2_eebl import C2EEBL
from .scenarios.c3_intersection import C3Intersection
from .scenarios.c4_preemption import C4Preemption
from .scenarios.c5_merge import C5Merge
from .scenarios.c6_grid import C6Grid

SCENARIOS = {
    "c1_platoon": C1Platoon, "c2_eebl": C2EEBL, "c3_intersection": C3Intersection,
    "c4_preemption": C4Preemption, "c5_merge": C5Merge, "c6_grid": C6Grid,
}

ARMS = {
    "c1_platoon": {"main": ({}, {}), "refresh_k30": ({}, {"refresh_every": 30}), "refresh_k1": ({}, {"refresh_every": 1})},
    "c2_eebl": {"main": ({}, {})},
    "c3_intersection": {"main": ({}, {})},
    "c4_preemption": {"main": ({}, {}), "no_preemption": ({"preempt": False}, {}), "accept_all": ({}, {"accept_all": True}),
                      "revocation_kinf": ({"revoke": True}, {}), "revocation_k5": ({"revoke": True}, {"refresh_every": 5})},
    "c5_merge": {"main": ({}, {}), "no_cooperation": ({"cooperate": False}, {})},
    "c6_grid": {"main": ({}, {}), "refresh_k10": ({}, {"refresh_every": 10}), "flood": ({"flood": True}, {})},
}

LATENCY_ARMS = {("c1_platoon", "main"), ("c1_platoon", "refresh_k30"), ("c1_platoon", "refresh_k1"),
                ("c2_eebl", "main"), ("c3_intersection", "main"), ("c4_preemption", "main"), ("c5_merge", "main"),
                ("c6_grid", "main"), ("c6_grid", "refresh_k10"), ("c6_grid", "flood")}


def make(scenario_id: str, arm: str, seed: int, duration_s=None):
    from .engine import Engine
    sc_kwargs, eng_kwargs = ARMS[scenario_id][arm]
    return Engine(SCENARIOS[scenario_id](**sc_kwargs), seed, arm=arm, duration_s=duration_s, **eng_kwargs)
