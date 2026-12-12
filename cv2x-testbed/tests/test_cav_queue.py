"""The verification-queue replay (cav/vqueue.py; docs/PLAN_CAV_SCENARIOS.md measure M2)."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cav import vqueue  # noqa: E402


def _rx(arrival_s, service_ms, critical=None, slow=None):
    n = len(arrival_s)
    return {"arrival_s": np.array(arrival_s, float), "service_ms": np.array(service_ms, float),
            "critical": np.array(critical if critical is not None else [True] * n, bool),
            "slow": np.array(slow if slow is not None else [False] * n, bool)}


def test_sojourn_matches_a_hand_computed_queue():
    # arrivals at 0, 1, 2 ms; each takes 2 ms: done at 2, 4, 6 ms -> sojourns 2, 3, 4 ms
    soj = vqueue.sojourn_ms(np.array([0.000, 0.001, 0.002]), np.array([2.0, 2.0, 2.0]))
    assert soj == pytest.approx([2.0, 3.0, 4.0])


def test_an_idle_server_adds_no_wait():
    soj = vqueue.sojourn_ms(np.array([0.0, 1.0, 2.0]), np.array([5.0, 7.0, 9.0]))
    assert soj == pytest.approx([5.0, 7.0, 9.0])


def test_slowdown_scales_service_and_extra_is_not_scaled():
    arr, svc = np.array([0.0, 1.0]), np.array([2.0, 2.0])
    assert vqueue.sojourn_ms(arr, svc, s=3.0) == pytest.approx([6.0, 6.0])
    assert vqueue.sojourn_ms(arr, svc, s=3.0, extra_ms=np.array([10.0, 0.0])) == pytest.approx([16.0, 6.0])


def test_unsorted_arrivals_are_refused():
    with pytest.raises(ValueError):
        vqueue.sojourn_ms(np.array([1.0, 0.0]), np.array([1.0, 1.0]))


def test_headroom_of_a_periodic_stream_is_the_analytic_value():
    # one message every 10 ms, 1 ms each: no queueing below s = 10, so sojourn = s ms; budget 5 ms -> H = 5
    arr = np.arange(2000) * 0.010
    rx = [_rx(arr, np.ones(2000))]
    assert vqueue.headroom(rx, budget_ms=5.0) == pytest.approx(5.0, rel=0.01)


def test_headroom_is_capped_by_utilisation():
    # budget far above the service time: the limit is the server filling up (s -> 10), not the budget
    arr = np.arange(2000) * 0.010
    h = vqueue.headroom([_rx(arr, np.ones(2000))], budget_ms=1e9)
    assert 9.9 <= h < 10.0
    assert not vqueue.meets([_rx(arr, np.ones(2000))], 10.5, 1e9)


def test_headroom_falls_when_first_contacts_carry_an_extra_cost():
    arr = np.arange(2000) * 0.010
    slow = [i % 20 == 0 for i in range(2000)]
    plain = vqueue.headroom([_rx(arr, np.ones(2000), slow=slow)], 5.0)
    costly = vqueue.headroom([_rx(arr, np.ones(2000), slow=slow)], 5.0, extra_ms_value=3.0)
    assert costly < plain


def test_a_budget_that_cannot_be_met_returns_the_floor_and_no_critical_messages_returns_none():
    arr = np.arange(100) * 0.010
    assert vqueue.headroom([_rx(arr, np.ones(100) * 50.0)], budget_ms=0.01) == vqueue.S_MIN
    assert vqueue.headroom([_rx(arr, np.ones(100), critical=[False] * 100)], budget_ms=5.0) is None


def test_meets_is_monotone_in_the_slowdown():
    rng = np.random.default_rng(7)
    arr = np.sort(rng.uniform(0, 10, 5000))
    rx = [_rx(arr, rng.uniform(0.1, 0.5, 5000))]
    verdicts = [vqueue.meets(rx, s, 20.0) for s in (0.5, 1, 2, 4, 8, 16, 32, 64)]
    assert verdicts == sorted(verdicts, reverse=True)       # once it fails it keeps failing


def test_h6b_analysis_separates_trusting_from_late_receivers_and_fires_on_a_refusal():
    """The H-6b per-receiver reading (amendment A3): a late receiver's refusal does not fail the
    hypothesis; a trusting receiver's refusal, or its silence at the end, does."""
    from cav.h6_retest import analyse
    t_rev, t_end = 45.0, 60.0
    base = [(40.0, "a", "SSI-role", True), (50.0, "a", "SSI-role", True), (59.5, "a", "SSI-role", True),
            (46.0, "late", "SSI-role", False), (47.0, "late", "SSI-role", False),
            (40.0, "a", "SSI-vehicle", True), (59.9, "a", "SSI-vehicle", True)]
    r = analyse(base, t_rev, t_end)
    assert r["SSI-role"]["holds"] and r["SSI-role"]["trusting"] == 1
    assert r["SSI-role"]["late"] == 1 and r["SSI-role"]["late_refusing_first"] == 1
    assert r["SSI-vehicle"]["holds"]
    refused = analyse(base + [(55.0, "a", "SSI-role", False)], t_rev, t_end)
    assert not refused["SSI-role"]["holds"] and refused["SSI-role"]["trusting_refusing_after"] == 1
    silent = analyse([d for d in base if not (d[1] == "a" and d[2] == "SSI-role" and d[0] > 58)], t_rev, t_end)
    assert not silent["SSI-role"]["holds"]
    assert not analyse([d for d in base if d[1] != "a"], t_rev, t_end)["SSI-role"]["holds"]   # no trusting receiver
