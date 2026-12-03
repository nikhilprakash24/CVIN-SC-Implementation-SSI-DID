"""Latency budgets used by the CAV scenarios. Every value is quoted, with its document and clause,
in docs/cav-scenarios/REQUIREMENTS.md under the id given here. Budgets are end-to-end application
latencies; the suite charges the whole budget to identity, which overstates identity's share of a
real system's budget and is stated so in the pre-registration."""

BUDGETS = {
    # id: (ms, short source)
    "R-BSM": (100.0, "3GPP TS 22.185 v17.0.0 R-5.2.1-001: V2V maximum latency 100 ms"),
    "R-EVENT": (50.0, "5GAA US V2I Day One Deployment Guide (2023) Table 5: 50 ms for critical-event BSMs"),
    "R-PLATOON": (10.0, "3GPP TS 22.186 v17.0.0 Table 5.2-1 [R.5.2-006]: platooning, highest automation, 10 ms"),
    "R-SIGNAL": (100.0, "5GAA US V2I Day One Deployment Guide (2023) Table 5: 100 ms for SPaT, MAP, SRM, SSM"),
    "R-MANOEUVRE": (10.0, "3GPP TS 22.186 v17.0.0 Table 5.3-1 [R.5.3-009]: cooperative lane change, higher automation, 10 ms"),
}

RATES_HZ = {
    "BSM": 10.0,        # 3GPP TS 22.185 R-5.2.3-001; NHTSA FMVSS 150 NPRM S5.3.4
    "PLATOON": 30.0,    # 3GPP TS 22.186 Table 5.2-1 [R.5.2-006]
    "EVENT": 10.0,      # ETSI TS 101 539-2 OR12: the DENM is updated at 10 Hz
    "SPAT": 10.0,       # CTI 4501 v01.01 3.3.3.1.5.1
    "MAP": 1.0,         # CTI 4501 v01.01 3.3.3.1.5.3
}

RADIO_RANGE_M = 300.0   # NHTSA FMVSS 150 NPRM S5.3.1: at least 300 m
CACC_TIME_GAP_S = 0.6   # Milanes et al., IEEE T-ITS 15(1), 2014: the shortest CACC gap tested


def budget(req_id):
    return BUDGETS[req_id][0]
