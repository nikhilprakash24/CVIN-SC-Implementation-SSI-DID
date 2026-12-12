"""Verification-queue replay (measure M2 of docs/PLAN_CAV_SCENARIOS.md).

A receiver verifies messages one at a time, in arrival order (single server, FIFO, no priority).
Arrival times come from the traffic (simulation seconds); service times are the verify times
measured on the test host (milliseconds), multiplied by a slowdown factor s. For message i:

    done_i    = max(arrival_i, done_{i-1}) + s * service_i
    sojourn_i = done_i - arrival_i          (time from arrival to verified)

The hardware headroom H of a message class with latency budget B is the largest s for which
the p99 sojourn of that class stays <= B and the server's utilisation stays < 1. H is a ratio
against the test host: an on-board unit that verifies H times slower still meets the budget.

`extra_ms` adds a fixed cost (not scaled by s) to the service time of selected messages; it
models a status check (for example a chain read) on every first-contact or refresh verify.
"""
from typing import Optional, Sequence

import numpy as np

S_MIN, S_MAX = 1e-3, 1e6
REL_TOL = 0.005


def sojourn_ms(arrival_s: np.ndarray, service_ms: np.ndarray, s: float = 1.0,
               extra_ms: Optional[np.ndarray] = None) -> np.ndarray:
    """Sojourn time (ms) of every message of one receiver. Inputs must be sorted by arrival."""
    if arrival_s.size == 0:
        return np.zeros(0)
    if np.any(np.diff(arrival_s) < 0):
        raise ValueError("arrivals must be sorted")
    svc = service_ms * float(s)
    if extra_ms is not None:
        svc = svc + extra_ms
    arr = arrival_s * 1000.0
    c = np.cumsum(svc)
    # Lindley recursion in closed form: done_i = c_i + max_{j<=i}(arr_j - c_{j-1})
    start_slack = arr - (c - svc)
    done = c + np.maximum.accumulate(start_slack)
    return done - arr


def utilisation(arrival_s: np.ndarray, service_ms: np.ndarray, s: float = 1.0,
                extra_ms: Optional[np.ndarray] = None) -> float:
    if arrival_s.size < 2:
        return 0.0
    span_ms = (arrival_s[-1] - arrival_s[0]) * 1000.0
    work = float(np.sum(service_ms)) * s + (float(np.sum(extra_ms)) if extra_ms is not None else 0.0)
    return work / span_ms if span_ms > 0 else float("inf")


def pooled_p(receivers: Sequence[dict], s: float, q: float, extra_ms_value: float = 0.0) -> float:
    """q-th percentile of the sojourn of the critical messages, pooled over receivers.

    Each receiver is {"arrival_s", "service_ms", "critical" (bool mask), "slow" (bool mask)}.
    `slow` marks the messages that pay `extra_ms_value` (first contact or refresh)."""
    parts = []
    for r in receivers:
        extra = r["slow"] * extra_ms_value if extra_ms_value else None
        soj = sojourn_ms(r["arrival_s"], r["service_ms"], s, extra)
        parts.append(soj[r["critical"]])
    pooled = np.concatenate(parts) if parts else np.zeros(0)
    return float(np.percentile(pooled, q)) if pooled.size else float("nan")


def max_utilisation(receivers: Sequence[dict], s: float, extra_ms_value: float = 0.0) -> float:
    return max((utilisation(r["arrival_s"], r["service_ms"], s,
                            r["slow"] * extra_ms_value if extra_ms_value else None)
                for r in receivers), default=0.0)


def meets(receivers: Sequence[dict], s: float, budget_ms: float, q: float = 99.0,
          extra_ms_value: float = 0.0) -> bool:
    if max_utilisation(receivers, s, extra_ms_value) >= 1.0:
        return False
    p = pooled_p(receivers, s, q, extra_ms_value)
    return bool(p == p and p <= budget_ms)


def headroom(receivers: Sequence[dict], budget_ms: float, q: float = 99.0,
             extra_ms_value: float = 0.0) -> Optional[float]:
    """Largest slowdown s (within REL_TOL) that still meets the budget; None without critical
    messages; S_MIN if even s = S_MIN fails; S_MAX if s = S_MAX still passes."""
    if not any(r["critical"].any() for r in receivers):
        return None
    if not meets(receivers, S_MIN, budget_ms, q, extra_ms_value):
        return S_MIN
    if meets(receivers, S_MAX, budget_ms, q, extra_ms_value):
        return S_MAX
    lo, hi = S_MIN, S_MAX
    while hi / lo > 1.0 + REL_TOL:
        mid = (lo * hi) ** 0.5
        if meets(receivers, mid, budget_ms, q, extra_ms_value):
            lo = mid
        else:
            hi = mid
    return lo
