window.LAB_RECORD = {
 "ssi_cold": {
  "row": "#27",
  "claim": "SSI first-contact verification, median",
  "value": "0.363 ms",
  "src": "cv2x-testbed/sumo/results/v2v_latency_stats.json"
 },
 "ssi_warm": {
  "row": "#27",
  "claim": "SSI cached verification, median",
  "value": "0.142 ms",
  "src": "cv2x-testbed/sumo/results/v2v_latency_stats.json"
 },
 "ssi_sign": {
  "row": "#27",
  "claim": "SSI signing, median",
  "value": "0.209 ms",
  "src": "cv2x-testbed/sumo/results/v2v_latency_stats.json"
 },
 "pki_cold": {
  "row": "#27",
  "claim": "PKI first-contact verification, median",
  "value": "0.21 ms",
  "src": "cv2x-testbed/sumo/results/v2v_latency_stats.json"
 },
 "pki_warm": {
  "row": "#27",
  "claim": "PKI cached verification, median",
  "value": "0.09 ms",
  "src": "cv2x-testbed/sumo/results/v2v_latency_stats.json"
 },
 "pki_sign": {
  "row": "#27",
  "claim": "PKI signing, median",
  "value": "0.081 ms",
  "src": "cv2x-testbed/sumo/results/v2v_latency_stats.json"
 },
 "i1": {
  "row": "#44",
  "claim": "Signal message against vehicle message, cached verify cost ratio",
  "value": "1.197",
  "src": "cv2x-testbed/sumo/results/infrastructure_stats.json"
 },
 "i2": {
  "row": "#45",
  "claim": "Infrastructure attack checks behaving as expected",
  "value": "15 checks, 30 of 30 runs",
  "src": "cv2x-testbed/sumo/results/infrastructure_stats.json"
 },
 "i5": {
  "row": "#48",
  "claim": "Controller to roadside unit to vehicle, cryptography cost",
  "value": "0.805 ms",
  "src": "cv2x-testbed/sumo/results/infrastructure_stats.json"
 },
 "i3_k1": {
  "row": "#46",
  "claim": "Signal messages accepted from a revoked roadside unit, re-check every 1",
  "value": "max 0, bound 0",
  "src": "cv2x-testbed/sumo/results/infrastructure_revocation.json"
 },
 "i3_k5": {
  "row": "#46",
  "claim": "Signal messages accepted from a revoked roadside unit, re-check every 5",
  "value": "max 4, bound 4",
  "src": "cv2x-testbed/sumo/results/infrastructure_revocation.json"
 },
 "i3_k25": {
  "row": "#46",
  "claim": "Signal messages accepted from a revoked roadside unit, re-check every 25",
  "value": "max 24, bound 24",
  "src": "cv2x-testbed/sumo/results/infrastructure_revocation.json"
 },
 "h4": {
  "row": "#64",
  "claim": "Attack messages refused, all scenarios",
  "value": "5,438,171 of 5,438,171",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h4_C1": {
  "row": "#64",
  "claim": "C1 attack messages refused (ghost_join_request, ghost_member_pcm)",
  "value": "21,960 of 21,960",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C1_BSM_PKI": {
  "row": "#63",
  "claim": "C1 BSM PKI: identity share of the 100 ms budget, median",
  "value": "0.32 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C1_BSM_SSI": {
  "row": "#63",
  "claim": "C1 BSM SSI: identity share of the 100 ms budget, median",
  "value": "0.67 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C1_PCM_PKI": {
  "row": "#63",
  "claim": "C1 PCM PKI: identity share of the 10 ms budget, median",
  "value": "3.18 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C1_PCM_SSI": {
  "row": "#63",
  "claim": "C1 PCM SSI: identity share of the 10 ms budget, median",
  "value": "7.29 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C1_PKI": {
  "row": "#63",
  "claim": "C1 PKI: headroom, median (threshold 10, PASS)",
  "value": "19.0",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C1_SSI": {
  "row": "#63",
  "claim": "C1 SSI: headroom, median (threshold 10, PASS)",
  "value": "10.2",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h4_C2": {
  "row": "#64",
  "claim": "C2 attack messages refused (replay_after_2s, replay_in_window, tampered_warning)",
  "value": "900 of 900",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C2_BSM_PKI": {
  "row": "#63",
  "claim": "C2 BSM PKI: identity share of the 100 ms budget, median",
  "value": "0.42 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C2_BSM_SSI": {
  "row": "#63",
  "claim": "C2 BSM SSI: identity share of the 100 ms budget, median",
  "value": "0.86 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C2_PKI": {
  "row": "#63",
  "claim": "C2 PKI: headroom, median (threshold 10, PASS)",
  "value": "76.4",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C2_SSI": {
  "row": "#63",
  "claim": "C2 SSI: headroom, median (threshold 10, PASS)",
  "value": "46.7",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h4_C3": {
  "row": "#64",
  "claim": "C3 attack messages refused (map_only_rsu, other_rsu, rogue_rsu, tampered_spat)",
  "value": "14,760 of 14,760",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C3_BSM_PKI": {
  "row": "#63",
  "claim": "C3 BSM PKI: identity share of the 100 ms budget, median",
  "value": "0.42 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C3_BSM_SSI": {
  "row": "#63",
  "claim": "C3 BSM SSI: identity share of the 100 ms budget, median",
  "value": "0.86 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C3_SPAT_PKI": {
  "row": "#63",
  "claim": "C3 SPAT PKI: identity share of the 100 ms budget, median",
  "value": "0.42 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C3_SPAT_SSI": {
  "row": "#63",
  "claim": "C3 SPAT SSI: identity share of the 100 ms budget, median",
  "value": "0.89 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C3_PKI": {
  "row": "#63",
  "claim": "C3 PKI: headroom, median (threshold 10, PASS)",
  "value": "19.9",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C3_SSI": {
  "row": "#63",
  "claim": "C3 SSI: headroom, median (threshold 10, PASS)",
  "value": "12.7",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h4_C4": {
  "row": "#64",
  "claim": "C4 attack messages refused (unauthorised_preemption)",
  "value": "11,531 of 11,531",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C4_BSM_PKI": {
  "row": "#63",
  "claim": "C4 BSM PKI: identity share of the 100 ms budget, median",
  "value": "0.30 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C4_BSM_SSI": {
  "row": "#63",
  "claim": "C4 BSM SSI: identity share of the 100 ms budget, median",
  "value": "0.61 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C4_PKI": {
  "row": "#63",
  "claim": "C4 PKI: headroom, median (threshold 10, PASS)",
  "value": "24.9",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C4_SSI": {
  "row": "#63",
  "claim": "C4 SSI: headroom, median (threshold 10, PASS)",
  "value": "16.0",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h4_C5": {
  "row": "#64",
  "claim": "C5 attack messages refused (replayed_answer, tampered_answer)",
  "value": "300 of 300",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C5_BSM_PKI": {
  "row": "#63",
  "claim": "C5 BSM PKI: identity share of the 100 ms budget, median",
  "value": "0.45 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C5_BSM_SSI": {
  "row": "#63",
  "claim": "C5 BSM SSI: identity share of the 100 ms budget, median",
  "value": "0.95 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C5_PKI": {
  "row": "#63",
  "claim": "C5 PKI: headroom, median (threshold 10, PASS)",
  "value": "33.1",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C5_SSI": {
  "row": "#63",
  "claim": "C5 SSI: headroom, median (threshold 10, PASS)",
  "value": "20.4",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h4_C6": {
  "row": "#64",
  "claim": "C6 attack messages refused (replay_flood)",
  "value": "5,388,720 of 5,388,720",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C6_BSM_PKI": {
  "row": "#63",
  "claim": "C6 BSM PKI: identity share of the 100 ms budget, median",
  "value": "0.34 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h1_C6_BSM_SSI": {
  "row": "#63",
  "claim": "C6 BSM SSI: identity share of the 100 ms budget, median",
  "value": "0.74 %",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C6_PKI": {
  "row": "#63",
  "claim": "C6 PKI: headroom, median (threshold 10, PASS)",
  "value": "13.2",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h2_C6_SSI": {
  "row": "#63",
  "claim": "C6 SSI: headroom, median (threshold 10, FAIL)",
  "value": "8.5",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h5_refresh_k30": {
  "row": "#65",
  "claim": "c1_platoon: accepted after revocation, re-check every 30",
  "value": "max 24, median 15",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h5_revocation_k5": {
  "row": "#65",
  "claim": "c4_preemption: accepted after revocation, re-check every 5",
  "value": "max 4, median 1",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h5_refresh_k1": {
  "row": "#65",
  "claim": "c1_platoon: accepted after revocation, re-check every 1",
  "value": "max 0, median 0",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h6": {
  "row": "#65",
  "claim": "No re-check: every trusting receiver still accepts the revoked identity at the end",
  "value": "FAIL",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h7_main": {
  "row": "#66",
  "claim": "Emergency vehicle travel time with verified priority, median",
  "value": "60.1 s",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h7_none": {
  "row": "#66",
  "claim": "Without priority (runs cut off at 95 s, 30 of 30 unfinished)",
  "value": "≥ 95 s",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h7_save": {
  "row": "#66",
  "claim": "Time saved by verified priority, median",
  "value": "≥ 34.9 s",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h8a": {
  "row": "#66",
  "claim": "Priority grants to an unauthorised sender",
  "value": "0",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h8c": {
  "row": "#66",
  "claim": "Extra cross-street wait if every request were accepted, median",
  "value": "1.7 s",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h9": {
  "row": "#67",
  "claim": "C6 SSI headroom kept with re-check every 10, median ratio",
  "value": "0.936",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "h10": {
  "row": "#67",
  "claim": "C6 headroom under replay flood against normal, median ratio (2,694,360 flood messages)",
  "value": "SSI 1.065, PKI 1.055",
  "src": "cv2x-testbed/cav/results/verdicts.json"
 },
 "k1": {
  "row": "#69",
  "claim": "C1 accepted after revocation, re-check every 1 (vehicle layer, worst receiver)",
  "value": "max 0",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "k1_head": {
  "row": "#69",
  "claim": "C1 SSI headroom against never re-checking, re-check every 1, median ratio",
  "value": "0.604",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "k3": {
  "row": "#69",
  "claim": "C1 accepted after revocation, re-check every 3 (vehicle layer, worst receiver)",
  "value": "max 1",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "k3_head": {
  "row": "#69",
  "claim": "C1 SSI headroom against never re-checking, re-check every 3, median ratio",
  "value": "0.792",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "k10": {
  "row": "#69",
  "claim": "C1 accepted after revocation, re-check every 10 (vehicle layer, worst receiver)",
  "value": "max 8",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "k10_head": {
  "row": "#69",
  "claim": "C1 SSI headroom against never re-checking, re-check every 10, median ratio",
  "value": "0.876",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "k30": {
  "row": "#69",
  "claim": "C1 accepted after revocation, re-check every 30 (vehicle layer, worst receiver)",
  "value": "max 25",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "k30_head": {
  "row": "#69",
  "claim": "C1 SSI headroom against never re-checking, re-check every 30, median ratio",
  "value": "0.904",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "kv_K-1": {
  "row": "#69",
  "claim": "C1, both SSI layers, every k: messages accepted after the revocation (worst receiver, largest over runs) are fewer than k",
  "value": "PASS",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "kv_K-2": {
  "row": "#69",
  "claim": "SSI: the median paired ratio of headroom to 'never' does not fall as k grows",
  "value": "PASS",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "kv_K-3": {
  "row": "#69",
  "claim": "C1, SSI: some swept k keeps at least 0.9 of platoon-control headroom and bounds exposure on both layers at 1.0 s",
  "value": "FAIL",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "kv_K-4": {
  "row": "#69",
  "claim": "C6, SSI, k = 10: the median ratio lies inside register #67's interval [0.885, 0.958]",
  "value": "FAIL",
  "src": "cv2x-testbed/cav/results_k/recheck_sweep.json"
 },
 "x4_detect": {
  "row": "X4, not in the register",
  "claim": "Dual stack: messages with one bad signature that were flagged",
  "value": "161,786 of 161,786",
  "src": "cv2x-testbed/sumo/results/dual_stack/dual_stack_sweep.json"
 },
 "x4_ratio": {
  "row": "X4, not in the register",
  "claim": "Dual stack: verify cost against the SSI path alone, by adoption level (bound 2)",
  "value": "1.65 to 1.68",
  "src": "cv2x-testbed/sumo/results/dual_stack/dual_stack_sweep.json"
 },
 "x1_ssi": {
  "row": "X1, not in the register",
  "claim": "Toll corridor BC-HWY-99-NB: credential lane admitted",
  "value": "4 of 6",
  "src": "cv2x-testbed/results/x1_toll_corridor.json"
 },
 "x1_denied": {
  "row": "X1, not in the register",
  "claim": "Credential lane denied",
  "value": "suspended-5, revoked-6",
  "src": "cv2x-testbed/results/x1_toll_corridor.json"
 },
 "x1_read": {
  "row": "X1, not in the register",
  "claim": "Gantry read, median (presentation check and one ledger read)",
  "value": "12.8 ms",
  "src": "cv2x-testbed/results/x1_toll_corridor.json"
 },
 "x1_rev": {
  "row": "X1, not in the register",
  "claim": "Revenue reconciled across both lanes",
  "value": "24.25 cUSD",
  "src": "cv2x-testbed/results/x1_toll_corridor.json"
 },
 "mobi_MOBI-VID-V2": {
  "row": "MOBI backends",
  "claim": "MOBI-VID-V2: gas for birth, lifecycle event, third-party attestation",
  "value": "299,165 / 307,254 / 222,082",
  "src": "4_comparison-framework/results/mobi_vid_backends.json"
 },
 "mobi_CVIN-Combined": {
  "row": "MOBI backends",
  "claim": "CVIN-Combined: gas for birth, lifecycle event, third-party attestation",
  "value": "51,766 / 34,690 / 336,896",
  "src": "4_comparison-framework/results/mobi_vid_backends.json"
 },
 "mobi_ERC-1056": {
  "row": "MOBI backends",
  "claim": "ERC-1056: gas for birth, lifecycle event, third-party attestation",
  "value": "51,944 / 34,928 / 61,501",
  "src": "4_comparison-framework/results/mobi_vid_backends.json"
 },
 "pseudo": {
  "row": "#38",
  "claim": "Pseudonym pool: linkability verdict, gas verdict",
  "value": "PASS, FAIL",
  "src": "4_comparison-framework/results/pseudonym_pool.json"
 }
};
