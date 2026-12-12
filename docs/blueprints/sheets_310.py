"""BP-305 … BP-314 — the ten remaining lifecycle use cases as SV-10c sequences (Plan 2, phase P5).

Each sheet is derived from the code path the use case executes in
cv2x-testbed/scripts/test_use_cases.py, not from a design document:

  * every use case runs against CentralizedVehicleRegistry (an in-memory
    baseline) and the testbed VC module, which wraps the canonical
    2_w3c-ssi-layer issuer / holder / verifier. None touches a chain. The
    on-chain realisation of the same events is MOBIVIDRegistryV2 (BP-205).
  * a green ✓ marks a check the use case makes explicitly (raise on failure);
    an amber ◆ marks the registry's implicit gates (vehicle exists, issuer
    authorized, role allowed for the event type), which raise ValueError.
  * no use case submits a forged or replayed credential; those negative
    paths are tested in the VC and MOBI suites (BP-202, BP-205).
"""
from bplib import *  # noqa: F401,F403

REG = ("REGISTRY", "Centralized (in-memory)")
GATE = "◆ gate: vehicle exists · issuer authorized · role → event type"

# message kinds: call (solid), off (dashed, off-registry), self, check (explicit, green), gate (implicit, amber), warn
SPECS = [
    dict(number="BP-305", uc=2, title="Sequence — regular maintenance (use case 2)",
         parts=[("MANUFACTURER", "setup: birth"), ("OWNER", "vehicle"), ("SERVICE CENTRE", "service_001"), REG, ("VC ISSUER", "service centre key"), ("OWNER WALLET", "HolderWallet")],
         msgs=[(0, 3, "1 authorize_issuer + register_vehicle_birth", "call", "setup, as in use case 1"),
               (1, 2, "2 owner brings vehicle in", "off", None),
               (2, 3, "3 record_lifecycle_event(MAINTENANCE)", "gate", GATE),
               (4, 4, "4 issue_credential(VehicleMaintenanceCredential)", "self", None),
               (4, 5, "5 credential delivered to owner", "off", None),
               (5, 5, "6 store_credential", "self", None)],
         checks=0, finding="No explicit outcome check: the use case passes whenever no registry gate raises. The credential is issued and stored, never verified."),
    dict(number="BP-306", uc=4, title="Sequence — insurance claim after an accident (use case 4)",
         parts=[("MANUFACTURER", "setup: birth"), ("POLICE", "police_001"), ("INSURER", "insurance_001"), ("REPAIR SHOP", "repair_001"), REG],
         msgs=[(0, 4, "1 authorize_issuer ×4 + register_vehicle_birth", "call", "setup"),
               (1, 4, "2 record_lifecycle_event(ACCIDENT)", "gate", GATE),
               (2, 4, "3 record_lifecycle_event(INSURANCE_CLAIM)", "gate", GATE),
               (2, 4, "4 get_vehicle_history(vehicle)", "call", "read: events + ownership chain"),
               (3, 4, "5 record_lifecycle_event(REPAIR)", "gate", GATE)],
         checks=0, finding="No explicit outcome check and no credential: every message is a registry write or read. The insurer reads history but the code does not assert on it."),
    dict(number="BP-307", uc=5, title="Sequence — manufacturer recall across a fleet (use case 5)",
         parts=[("MANUFACTURER", "tesla_001"), ("SERVICE CENTRE", "service_001"), REG, ("COMPLIANCE VIEW", "history reads")],
         msgs=[(0, 2, "1 register_vehicle_birth × N (affected vehicles)", "call", "loop over the affected VINs"),
               (0, 2, "2 record_lifecycle_event(RECALL) × N", "gate", GATE),
               (1, 2, "3 record_lifecycle_event(MAINTENANCE) × serviced", "gate", "subset of vehicles serviced"),
               (3, 2, "4 get_vehicle_history × N → compliance count", "call", "printed, not asserted")],
         checks=0, finding="Recall compliance is counted and printed, not asserted: a wrong count would still pass."),
    dict(number="BP-308", uc=6, title="Sequence — cross-border import with presentation (use case 6)",
         parts=[("MANUFACTURER", "Canada; VC issuer"), ("OWNER WALLET", "HolderWallet"), ("US CUSTOMS", "verifier · customs_001"), ("EPA", "epa_001"), ("US DMV", "dmv_us"), REG],
         msgs=[(0, 5, "1 register_vehicle_birth", "call", "setup"),
               (0, 1, "2 issue_credential(birth) → store_credential", "off", None),
               (2, 1, "3 challenge 'customs_verification', domain 'cbp.gov'", "off", None),
               (1, 2, "4 create_presentation([birth VC], challenge, domain)", "off", None),
               (2, 2, "5 ✓ verify_presentation (trusted-issuer allow-list)", "check", None),
               (2, 5, "6 record_lifecycle_event(INSPECTION) — customs", "gate", GATE),
               (3, 5, "7 record_lifecycle_event(INSPECTION) — emissions", "gate", GATE),
               (4, 5, "8 record_lifecycle_event(REGISTRATION)", "gate", GATE)],
         checks=1, finding="One explicit check: the customs presentation must verify (signature, challenge, domain, trusted issuer, revocation via the canonical verifier)."),
    dict(number="BP-309", uc=7, title="Sequence — fleet management (use case 7)",
         parts=[("MANUFACTURER", "setup: births"), ("FLEET OPERATOR", "UPS (owner)"), ("SERVICE CENTRE", "service_001"), REG],
         msgs=[(0, 3, "1 register_vehicle_birth × fleet (owner = fleet)", "call", "loop"),
               (1, 1, "2 assign drivers (local map, not registry)", "self", None),
               (2, 3, "3 record_lifecycle_event(MAINTENANCE) × fleet", "gate", GATE),
               (1, 3, "4 fleet analytics (local aggregation)", "off", "computed in the script"),
               (1, 3, "5 get_vehicle_history(one vehicle)", "call", None)],
         checks=0, finding="Driver assignment and analytics live in the script, not the registry; nothing is asserted."),
    dict(number="BP-310", uc=8, title="Sequence — emissions testing and registration renewal (use case 8)",
         parts=[("MANUFACTURER", "setup: birth"), ("SMOG STATION", "emissions_001"), ("EPA", "epa_001"), ("DMV", "dmv_001"), REG],
         msgs=[(0, 4, "1 register_vehicle_birth", "call", "setup"),
               (1, 4, "2 record_lifecycle_event(INSPECTION) — smog test", "gate", GATE),
               (2, 4, "3 record_lifecycle_event(INSPECTION) — station audit", "gate", GATE),
               (3, 4, "4 get_vehicle_history → passed?", "call", "read"),
               (3, 4, "5 record_lifecycle_event(REGISTRATION) if passed", "gate", GATE)],
         checks=0, finding="The renewal branch reads the test result but the use case asserts nothing about it."),
    dict(number="BP-311", uc=9, title="Sequence — theft and recovery (use case 9)",
         parts=[("MANUFACTURER", "setup: birth"), ("POLICE", "police_001"), ("INSURER", "insurance_001"), ("OWNER", "proves ownership"), REG],
         msgs=[(0, 4, "1 register_vehicle_birth", "call", "setup"),
               (1, 4, "2 record_lifecycle_event(THEFT_REPORT)", "gate", GATE),
               (2, 4, "3 record_lifecycle_event(INSURANCE_CLAIM)", "gate", GATE),
               (1, 4, "4 record_lifecycle_event(RECOVERY)", "gate", GATE),
               (3, 4, "5 get_vehicle_history → birth certificate", "call", "ownership shown, not asserted"),
               (2, 4, "6 record_lifecycle_event(INSURANCE_CLAIM) — cancel", "gate", GATE)],
         checks=0, finding="Ownership is 'verified' by reading the birth record from the registry; there is no credential and no assertion."),
    dict(number="BP-312", uc=10, title="Sequence — autonomous-vehicle data sharing (use case 10)",
         parts=[("AV OWNER", "av_fleet_owner_001"), ("VC ISSUER", "owner's issuer key"), ("OWNER WALLET", "HolderWallet"), ("AI COMPANY", "verifier"), ("INSURER", "verifier"), REG],
         msgs=[(0, 5, "1 register_vehicle_birth + MODIFICATION (data collected)", "gate", GATE),
               (1, 1, "2 issue_credential(AutonomousDrivingDataCredential)", "self", None),
               (1, 2, "3 store_credential", "off", None),
               (2, 3, "4 VP([data VC], 'ai_company_data_request', 'openai.com')", "off", "no disclose_claims passed"),
               (3, 3, "5 ✓ verify_presentation", "check", None),
               (1, 2, "6 issue + store AutonomousVehicleSafetyCredential", "off", None),
               (2, 4, "7 VP([safety VC], 'insurance_rate_calculation', 'geico.com')", "off", None),
               (4, 4, "8 ✓ verify_presentation", "check", None),
               (0, 5, "9 record_lifecycle_event(MODIFICATION) — sharing logged", "gate", GATE)],
         checks=2, finding="Two explicit checks (both presentations verify). Selective disclosure is printed but not exercised: create_presentation is called without disclose_claims, so no claim subset is chosen."),
    dict(number="BP-313", uc=11, title="Sequence — dealership trade-in and certified resale (use case 11)",
         parts=[("SELLER", "first owner"), ("DEALER", "dealer_001; VC issuer"), ("BUYER WALLET", "Alice"), ("DMV", "verifier"), REG],
         msgs=[(0, 4, "1 register_vehicle_birth", "call", "setup"),
               (1, 4, "2 transfer_ownership(→ dealer)", "warn", "no owner consent checked: vehicle-exists only"),
               (1, 4, "3 record_lifecycle_event(MAINTENANCE) — reconditioning", "gate", GATE),
               (1, 4, "4 transfer_ownership(→ Alice)", "warn", "same: any caller can transfer"),
               (1, 2, "5 issue_credential(VehicleSaleCredential) → store", "off", None),
               (3, 2, "6 challenge 'dmv_title_challenge', domain 'dmv.ca.gov'", "off", None),
               (2, 3, "7 create_presentation([sale VC])", "off", None),
               (3, 3, "8 ✓ verify_presentation", "check", None),
               (3, 4, "9 ✓ current_owners == Alice · ✓ 2 transfers in history", "check", None)],
         checks=3, finding="Three explicit checks. The centralized transfer_ownership checks only that the vehicle exists; it takes no signature from the current owner (contrast ERC-1056 changeOwner, BP-303)."),
    dict(number="BP-314", uc=12, title="Sequence — end-of-life decommission (use case 12)",
         parts=[("MANUFACTURER", "setup: birth"), ("SERVICE CENTRE", "service_001"), ("DMV", "dmv_001"), REG],
         msgs=[(0, 3, "1 register_vehicle_birth", "call", "setup"),
               (1, 3, "2 record_lifecycle_event(MAINTENANCE) — service history", "gate", GATE),
               (2, 3, "3 record_lifecycle_event(DECOMMISSION, odometer)", "gate", "role gate: MANUFACTURER or GOVERNMENT_DMV"),
               (2, 3, "4 ✓ exactly one decommission · ✓ final odometer", "check", "get_vehicle_history"),
               (1, 3, "5 record_lifecycle_event(MAINTENANCE) after decommission", "warn", "accepted: the baseline does not block it")],
         checks=2, finding="Two explicit checks. The baseline accepts events after decommission; the script reports this as a limitation instead of failing. On-chain, D3 is likewise a workaround on most substrates (BP-104)."),
]

COLOR = {"call": LINE, "off": LINE, "self": LINE, "check": OK, "gate": ACCENT, "warn": WARN}


def build(spec):
    def _b():
        s = Sheet(spec["number"], spec["title"],
                  f"SV-10c derived from test_use_cases.py use case {spec['uc']}: centralized registry baseline + canonical VC layer",
                  rev="A", revisions=[("A", "INITIAL RELEASE (PLAN 2 P5)", "2026-11-30")], notes_width=1060,
                  notes=[f"Runs as use case {spec['uc']} of cv2x-testbed/scripts/test_use_cases.py against CentralizedVehicleRegistry (in-memory) and the testbed VC module, which wraps 2_w3c-ssi-layer. No chain is involved; the on-chain form of these events is MOBIVIDRegistryV2 (BP-205).",
                         "Green ✓ = a check this use case makes explicitly (raise on failure). Amber ◆ = the registry's implicit gates (ValueError). Red = a behaviour the baseline allows that an on-chain substrate would gate. Dashed = off-registry.",
                         "No forged or replayed credential is submitted in any of the twelve use cases; those negative paths are exercised in the VC and MOBI suites (BP-202, BP-205)."],
                  refs=[f"cv2x-testbed/scripts/test_use_cases.py — use_case_{spec['uc']}_*", "cv2x-testbed/identity/centralized_vehicle_registry.py (record_lifecycle_event, transfer_ownership, _can_issue_event_type)",
                        "cv2x-testbed/identity/w3c_verifiable_credentials.py → 2_w3c-ssi-layer/verifiable-credentials/"])
        n = len(spec["parts"])
        x0, x1 = 120, 1480
        xs = [x0 + (x1 - x0) * (i + 0.5) / n for i in range(n)]
        y0, y1 = 222, 790
        for (name, sub), x in zip(spec["parts"], xs):
            s.lifeline(x, y0, y1, name, sub, w=min(200, (x1 - x0) / n - 14))
        y = y0 + 72
        step = min(52, (y1 - y0 - 100) / max(1, len(spec["msgs"])))
        for a, b, label, kind, note in spec["msgs"]:
            c = COLOR[kind]
            if a == b or kind in ("self", "check") and a == b:
                left = xs[a] > (x0 + x1) / 2
                s.msg(xs[a], xs[a], y, "", label, color=c, self_call=True, left=left)
                if note:
                    s.text(xs[a] + (-48 if left else 48), y + 36, note, size=9.5, mono=True, italic=True, color=LINE_SOFT,
                           anchor="end" if left else "start")
            else:
                s.msg(xs[a], xs[b], y, "", label, color=c, dash="6,4" if kind == "off" else None, note=note)
            y += step
        # summary strip
        sy = y1 + 26
        s.rect(60, sy, 1060, 64, sw=1.4, stroke=OK if spec["checks"] else WARN, fill=GROUND_DK)
        s.text(72, sy + 20, f"EXPLICIT CHECKS IN CODE: {spec['checks']}", size=11, weight="bold", mono=True,
               color=OK if spec["checks"] else WARN)
        s.wrap(72, sy + 38, spec["finding"], width_chars=150, size=9.5, lh=13, mono=True)
        return s
    _b.__name__ = spec["number"]
    return _b


SHEETS = [build(sp) for sp in SPECS]
