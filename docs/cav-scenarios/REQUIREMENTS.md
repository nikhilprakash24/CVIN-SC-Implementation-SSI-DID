# CAV Scenario Suite — Application Requirements and Their Sources

**Author:** Nikhil Prakash (MASc, UBC ECE). **Written:** 2026-11-30 (plan `docs/PLAN_CAV_SCENARIOS.md`, phase 0).
**Rule:** a number is in this file only if the document that states it was opened and read on 2026-11-30. The five
budgets the suite uses (section 1) were read twice, independently. Section 4 lists what was looked for and not found.

ETSI publishes each 3GPP specification as an ETSI TS at no charge; those copies were the ones read. ETSI links share
the base `https://www.etsi.org/deliver/`.

## 1. The budgets the suite uses

| Id | Budget | Used for | Source, clause | Quote or row |
|---|---|---|---|---|
| **R-BSM** | 100 ms | Basic safety messages (BSM), every scenario | 3GPP TS 22.185 v17.0.0 (ETSI TS 122 185 V17.0.0), [R-5.2.1-001] | "with a maximum latency of 100ms" between two UEs supporting V2V/P application |
| **R-EVENT** | 50 ms | The hard-braking warning (C2) | 5GAA, *Vehicle-to-Infrastructure Communications; Day One Deployment Guide* (12 October 2023), Table 5, packet delay budget | "For event-based BSMs with the critical event flag set or for public safety vehicle BSMs when engaged in an emergency response": 50 |
| **R-PLATOON** | 10 ms | Platoon control messages (C1) | 3GPP TS 22.186 v17.0.0 (ETSI TS 122 186 V17.0.0), Table 5.2-1, [R.5.2-006] | Cooperative driving for vehicle platooning, highest degree of automation: payload 50–1200 bytes, 30 messages/s, max end-to-end latency 10 ms, reliability 99.99 %, range 80 m |
| **R-SIGNAL** | 100 ms | SPaT, MAP (C3); signal request and status (C4) | 5GAA Day One Deployment Guide, Table 5 | SPaT 100; MAP 100; SRM preemption request/response 100; SSM preemption request/response 100 |
| **R-MANOEUVRE** | 10 ms | Merge request and answer (C5) | 3GPP TS 22.186 v17.0.0, Table 5.3-1, [R.5.3-009] | Cooperative lane change, higher degree of automation: max end-to-end latency 10 ms, reliability 99.99 % |

**What a budget means here.** TS 22.186 clause 3.1 defines end-to-end latency as the "Time it takes to transfer a
given piece of information from a source to a destination, measured at the application level". It covers the radio,
the stack and the processing. The suite compares the identity cost alone with the **whole** budget. That shows how
much of the budget identity uses; the remainder is what the radio and the application have left. A 5GAA packet delay
budget is a radio-layer figure and is used the same way, as the size of the envelope.

## 2. Rates and other parameters the suite uses

| Parameter | Value | Source, clause | Quote |
|---|---|---|---|
| BSM rate | 10 messages/s | 3GPP TS 22.185 [R-5.2.3-001]; NHTSA, FMVSS No. 150 notice of proposed rulemaking, 82 FR 3854 (12 January 2017), proposed S5.3.4 | "a maximum frequency of 10 messages per second per transmitting UE"; "must transmit the BSM every 100 ms +/- a random value between 0 and 5 ms" |
| Radio range | 300 m | NHTSA NPRM, proposed S5.3.1 | "received at any point within at least 300 meters … with a Packet Error Rate (PER) of less than 10 percent" |
| Platoon control rate | 30 messages/s | TS 22.186 Table 5.2-1 [R.5.2-006] | Tx rate 30 |
| Event warning repetition | 10 messages/s | ETSI TS 101 539-2 V1.1.1, OR12 | "the DENM shall be updated at 10 Hz" |
| SPaT rate | 10 messages/s | CTI 4501 v01.01, 3.3.3.1.5.1 | "broadcast SPaT messages periodically at average rate of 10 messages per second +/- 1 message over a 10-second period" |
| MAP rate | 1 message/s | CTI 4501 v01.01, 3.3.3.1.5.3 | "average rate of 1 message per second +/- 1 message over a 10-second period" |
| CACC time gap | 0.6 s | Milanés, Shladover, Spring, Nowakowski, Kawazoe, Nakamura, "Cooperative Adaptive Cruise Control in Real Traffic Situations", IEEE Trans. ITS 15(1), 2014 (author copy read by quote extraction, not in full) | "For the CACC system, the shortest gap is set at 0.6 seconds." |

**The suite's own working figures (no source found; stated as such):** a signal request once a second (C4); a
driver reaction time of 1.0 s for the stopping margin (C2); the hold of 6 s on a granted green (C4).

## 3. Context: other requirements read, not used as budgets

| Value | What it constrains | Source |
|---|---|---|
| 25 ms / 20 ms / 20 ms | Platooning at the lowest / low / high degree of automation | TS 22.186 Table 5.2-1 [R.5.2-004], [-005], [-007] |
| 25 ms | Cooperative lane change, lower degree of automation | TS 22.186 Table 5.3-1 [R.5.3-008] |
| 10 ms, 100 messages/s | Cooperative collision avoidance | TS 22.186 Table 5.3-1 [R.5.3-001] |
| 3 ms | Emergency trajectory alignment | TS 22.186 Table 5.3-1 [R.5.3-006] |
| 5 ms | Remote driving | TS 22.186 Table 5.5-1 [R.5.5-002] |
| 20 ms | Pre-crash sensing ("should") | TS 22.185 [R-5.2.1-002] |
| 300 ms | End-to-end latency for road hazard, intersection and longitudinal collision warnings (worded as an estimate) | ETSI TS 101 539-1, -2, -3 V1.1.1, clause 4 |
| 80 ms | The receiver's share: from reception at the facilities layer to the warning (T4 to T6). Signature verification falls in this share. | ETSI TS 101 539-2 7.3.3 OR9; TS 101 539-3 7.2.3 |
| ≥ 1,000 messages/s | Receiver processing capacity ("should") | ETSI TS 101 539-2 7.3.4 OR13 |
| 100 ms to 1,000 ms | CAM generation interval | ETSI EN 302 637-2 V1.4.1, 6.1.3 |
| ≤ 300 ms | SPaT broadcast latency against the actual signal indication | CTI 4501 v01.01, 3.3.3.1.5.2 |
| 5 minutes | Pseudonym certificate change | NHTSA NPRM, preamble: "changed … every five minutes, when the BSM security certificate changes" |
| 1 s | Full certificate in a CAM, digest otherwise | ETSI TS 103 097 V2.1.1, 7.1.1 |
| 10–20 ms | A security delay called acceptable; more than 1,000 messages/s to verify | Krishnan and Weimerskirch, "Verify-on-Demand", SAE 2011-01-0584 |
| payloads "not including security-related message component" | 50–300 bytes periodic, up to 1,200 bytes event | TS 22.185 [R-5.2.2-001], [-002]; TS 22.186 Table 5.2-1 NOTE 4 |

Two of these matter for reading the results:
- The testbed's PKI baseline changes pseudonym **every 100 messages** (`identity/centralized_provider.py`), not
  every five minutes. At 30 messages a second that is a new certificate about every 3 s, so the PKI first-contact
  count in the suite is far above a deployed system's. The suite reports it and does not change the baseline.
- ETSI's 80 ms receiver share is a tighter envelope for the BSM than R-BSM's 100 ms. The atlas quotes headroom
  against 100 ms; multiplying by 0.8 gives the figure against 80 ms only approximately, so it is not quoted.

## 4. Looked for, not found in a readable source

- SAE J2945/1 itself (paywalled): its certificate interval and BSM size are known here only through the NHTSA notice
  and secondary papers.
- Per-application latency figures for EEBL, FCW, IMA and LTA on the United States side.
- A rate for signal request and status messages (SAE J2735, J2945/B).
- The pedestrian message rate (SAE J2945/9).
- The ENSEMBLE project's platoon control message rate.
