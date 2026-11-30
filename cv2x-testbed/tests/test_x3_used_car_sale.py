"""
Scenario X3 (WP 1.4): honest used-car sale. Consistency engine (vPIC vs MOBI birth
certificate, oracle odometer vs MOBI history, title brand vs on-chain events), the
legacy bridge path, and the atomic CVINSaleSettlement on the Hardhat node.

Fraud matrix: every case must be blocked (engine and/or contract) with a named reason.
Fixtures are SYNTHETIC (cv2x-testbed/oracle/fixtures); no network calls.
"""

import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from used_car_sale import (Code, Severity, UsedCarSale, check_consistency, brand_mask,  # noqa: E402
                           miles_to_km, ONLY_CLEAN, PRICE, _sign_hash)
from oracle.network import TITLE_BRAND, decoded_hash, load_fixtures  # noqa: E402
from mobi_vid_registry import EventType  # noqa: E402

CLEAN_KM = [miles_to_km(12), miles_to_km(24110), miles_to_km(38902)]


def _vpic(fid):
    return load_fixtures()[0]["responses"][fid]["Results"][0]


def _report(fid="clean", brand="CLEAN", odo=38902):
    d = _vpic(fid)
    return {"decodedHash": decoded_hash(d["Make"], d["Model"], d["ModelYear"]),
            "titleBrand": TITLE_BRAND[brand], "lastOdometer": odo}


BIRTH = {"make": "HONDA", "model": "Accord", "year": 2023}


# ------------------------------------------------------------------ chain-free engine checks

def test_engine_clean_inputs_pass_every_check():
    rep = check_consistency(vpic=_vpic("clean"), birth_claims=BIRTH, oracle_report=_report(),
                            mobi_odometer_km=CLEAN_KM, mobi_events=["MAINTENANCE"], declared_miles=39000,
                            mobi_rollback=[])
    assert not rep.blocked and rep.findings == []
    assert set(rep.checks.values()) == {"pass"}


def test_engine_decode_mismatch_birth_certificate_vs_vpic():
    rep = check_consistency(vpic=_vpic("clean"), birth_claims=dict(BIRTH, model="Civic"), oracle_report=_report(),
                            mobi_odometer_km=CLEAN_KM, mobi_events=[], declared_miles=39000, mobi_rollback=[])
    assert rep.blocked and Code.DECODE_MISMATCH.value in rep.codes


def test_engine_decode_oracle_mismatch():
    rep = check_consistency(vpic=_vpic("clean"), birth_claims=BIRTH, oracle_report=_report(fid="washed"),
                            mobi_odometer_km=CLEAN_KM, mobi_events=[], declared_miles=39000, mobi_rollback=[])
    assert Code.DECODE_ORACLE_MISMATCH.value in rep.codes


def test_engine_missing_sources_are_unavailable_never_pass():
    rep = check_consistency(vpic=None, birth_claims=BIRTH, oracle_report=None, mobi_odometer_km=None,
                            mobi_events=None, declared_miles=1)
    assert rep.blocked and rep.codes == [Code.NO_ORACLE_REPORT.value]
    assert rep.checks["decode"] == rep.checks["odometer"] == rep.checks["title_brand"] == "unavailable"
    rep2 = check_consistency(vpic=None, birth_claims=BIRTH, oracle_report=_report(), mobi_odometer_km=None,
                             mobi_events=None, declared_miles=39000)
    assert rep2.checks["decode"] == rep2.checks["brand_vs_chain"] == "unavailable"


def test_engine_washed_title_chain_decommission_vs_clean_title():
    """A DECOMMISSION on chain with a CLEAN title: the title was washed out of the oracle's sources."""
    rep = check_consistency(vpic=_vpic("clean"), birth_claims=BIRTH, oracle_report=_report(),
                            mobi_odometer_km=CLEAN_KM, mobi_events=["MAINTENANCE", "DECOMMISSION"],
                            declared_miles=39000, mobi_rollback=[])
    assert rep.blocked and Code.CHAIN_DECOMMISSION_NOT_IN_TITLE.value in rep.codes


def test_engine_open_theft_report_vs_clean_title_and_recovery_closes_it():
    kw = dict(vpic=_vpic("clean"), birth_claims=BIRTH, oracle_report=_report(), mobi_odometer_km=CLEAN_KM,
              declared_miles=39000, mobi_rollback=[])
    assert Code.CHAIN_THEFT_NOT_IN_TITLE.value in check_consistency(mobi_events=["THEFT_REPORT"], **kw).codes
    assert not check_consistency(mobi_events=["THEFT_REPORT", "RECOVERY"], **kw).blocked


def test_engine_rollback_detector_is_reused_across_sources():
    rep = check_consistency(vpic=_vpic("rollback"), birth_claims={"make": "TOYOTA", "model": "Corolla", "year": 2018},
                            oracle_report=_report("rollback", odo=88300), mobi_odometer_km=[miles_to_km(52010)],
                            mobi_events=[], declared_miles=90000, mobi_rollback=[])
    assert rep.codes == [Code.ODOMETER_BELOW_TITLE_RECORD.value]


def test_engine_accepted_brand_is_a_warning_not_a_silent_pass():
    rep = check_consistency(vpic=_vpic("washed"), birth_claims={"make": "FORD", "model": "F-150", "year": 2020},
                            oracle_report=_report("washed", "SALVAGE", 71030), mobi_odometer_km=[miles_to_km(71030)],
                            mobi_events=["DECOMMISSION"], declared_miles=71100,
                            accepted_brands=brand_mask("CLEAN", "SALVAGE"), mobi_rollback=[])
    assert not rep.blocked
    assert [(f.code, f.severity) for f in rep.findings] == [(Code.TITLE_BRANDED_ACCEPTED, Severity.WARN)]


def test_engine_legacy_without_bridge_is_blocked():
    rep = check_consistency(vpic=_vpic("clean"), birth_claims=None, oracle_report=_report(), mobi_odometer_km=None,
                            mobi_events=None, declared_miles=39000, legacy=True)
    assert rep.blocked and Code.BRIDGE_MISSING.value in rep.codes


# ------------------------------------------------------------------ on-chain world

@pytest.fixture(scope="module")
def world(rpc_url):
    return UsedCarSale(rpc_url).deploy()


def _state(w, car):
    return (w.balance(w.buyer.address), w.balance(car.seller.address), w.identity_owner(car))


def test_happy_modern_clean_car_settles_atomically(world):
    w = world
    car = w.list_car("modern", "clean", mobi_km=CLEAN_KM)
    b0, s0, owner0 = _state(w, car)
    assert owner0 == car.seller.address
    out = w.sell(car, declared=39050)
    assert out.chain == "settled" and not out.engine.blocked and out.gas > 0
    assert _state(w, car) == (b0 - PRICE, s0 + PRICE, w.buyer.address)


def test_happy_legacy_car_via_bridge_credential(world):
    from identity.standard.pki_identity import VehiclePKI_CA
    from legacy_bridge import ca_fingerprint
    w = world
    ca = VehiclePKI_CA("DMV-Legacy-Title-CA")
    car = w.list_car("legacy", "clean", legacy=True)
    vc = w.bridge_legacy(car, ca)
    assert vc["credentialSubject"]["paperTitleNumber"].startswith("WA-T-")
    out = w.sell(car, declared=39050, trusted_ca={ca_fingerprint(ca.ca_certificate)}, crl=ca.get_crl())
    assert out.chain == "settled"
    assert out.engine.codes == [Code.NO_BIRTH_CERTIFICATE.value] and out.engine.checks["provenance"] == "pass"
    assert out.engine.checks["brand_vs_chain"] == "unavailable"
    assert w.identity_owner(car) == w.buyer.address


def test_fraud_legacy_car_with_revoked_bridge_cert(world):
    from identity.standard.pki_identity import VehiclePKI_CA
    from legacy_bridge import ca_fingerprint
    w = world
    ca = VehiclePKI_CA("DMV-Legacy-Title-CA")
    car = w.list_car("legacy-revoked", "clean", legacy=True)
    w.bridge_legacy(car, ca, revoke=True)
    before = _state(w, car)
    out = w.sell(car, declared=39050, trusted_ca={ca_fingerprint(ca.ca_certificate)}, crl=ca.get_crl())
    assert out.chain == "not_submitted" and out.engine.blocked
    bridge = [f for f in out.engine.findings if f.code == Code.BRIDGE_INVALID]
    assert bridge and bridge[0].detail == "revoked"
    assert _state(w, car) == before


def test_fraud_odometer_rollback(world):
    w = world
    car = w.list_car("rollback", "rollback", mobi_km=[miles_to_km(41200), miles_to_km(88300), miles_to_km(52010)])
    before = _state(w, car)
    out = w.sell(car, declared=52010)
    assert {Code.ODOMETER_ROLLBACK_IN_HISTORY.value, Code.ODOMETER_BELOW_TITLE_RECORD.value,
            Code.DECLARED_BELOW_TITLE_RECORD.value} <= set(out.engine.codes)
    assert out.chain == "not_submitted" and out.chain_would == "OdometerBelowRecord"
    assert _state(w, car) == before


def test_fraud_washed_title(world):
    w = world
    car = w.list_car("washed", "washed", mobi_km=[miles_to_km(48211), miles_to_km(71030)],
                     events=[EventType.DECOMMISSION])
    out = w.sell(car, declared=71100)
    assert Code.TITLE_BRANDED.value in out.engine.codes
    assert out.chain == "not_submitted" and out.chain_would == "BrandNotAccepted"


def test_fraud_cloned_vin(world):
    w = world
    car = w.list_car("cloned", "cloned", mobi_km=[miles_to_km(10), miles_to_km(22040)])
    out = w.sell(car, declared=22100, accepted=0xFF)  # THEFT refused even when every brand is accepted
    assert {Code.TITLE_THEFT.value, Code.ODOMETER_BELOW_TITLE_RECORD.value} <= set(out.engine.codes)
    assert out.chain == "not_submitted" and out.chain_would == "BrandNotAccepted"


def test_fraud_oracle_quorum_minus_one(world):
    w = world
    car = w.list_car("quorum-1", "clean", mobi_km=CLEAN_KM, oracle_signers=w.oracle_m - 1)
    assert w.oracle_report(car) is None
    out = w.sell(car, declared=39050)
    assert out.engine.codes == [Code.NO_ORACLE_REPORT.value]
    assert out.chain == "not_submitted" and out.chain_would == "NoOracleReport"


def test_fraud_buyer_underpays(world):
    w = world
    car = w.list_car("underpay", "clean", mobi_km=CLEAN_KM)
    # (a) buyer signs a lower price than the seller
    assert w.would_settle(w.build_args(car, 39050, ONLY_CLEAN, buyer_price=PRICE // 2)) == "BadBuyerSignature"
    # (b) allowance below price
    w._send(w.buyer, w.stable.functions.approve(w.sale.address, PRICE - 1))
    try:
        assert w.would_settle(w.build_args(car, 39050, ONLY_CLEAN)) == "ERC20InsufficientAllowance"
    finally:
        w._send(w.buyer, w.stable.functions.approve(w.sale.address, 2**256 - 1))


def test_fraud_deadline_passed(world):
    w = world
    car = w.list_car("late", "clean", mobi_km=CLEAN_KM)
    assert w.would_settle(w.build_args(car, 39050, ONLY_CLEAN, deadline_s=-1)) == "DeadlinePassed"


def test_fraud_replayed_sale(world):
    w = world
    car = w.list_car("replay", "clean", mobi_km=CLEAN_KM)
    args = w.build_args(car, 39050, ONLY_CLEAN)
    w._send(w.relayer, w.sale.functions.settle(*args))
    w._send(w.buyer, w.registry.functions.changeOwner(car.vehicle.address, car.seller.address))  # car comes back
    assert w.would_settle(args) == "SaleReplayed"


def test_fraud_seller_not_identity_owner(world):
    from eth_account import Account
    w = world
    car = w.list_car("impostor", "clean", mobi_km=CLEAN_KM)
    real = car.seller
    car.seller = Account.create()
    try:
        assert w.would_settle(w.build_args(car, 39050, ONLY_CLEAN)) == "SellerNotIdentityOwner"
    finally:
        car.seller = real


def test_fraud_partial_failure_is_atomic(world):
    """Payment succeeds inside the tx, then the DID transfer fails: nothing may persist."""
    from eth_utils import keccak
    w = world
    car = w.list_car("atomic", "clean", mobi_km=CLEAN_KM)
    args = w.build_args(car, 39050, ONLY_CLEAN)
    # The seller signs an unrelated ERC-1056 operation; the registry nonce moves, the owner signature goes stale.
    reg, ident, s = w.registry, car.vehicle.address, car.seller
    n = reg.functions.nonce(s.address).call()
    h = keccak(b"\x19\x00" + bytes.fromhex(reg.address[2:]) + n.to_bytes(32, "big") + bytes.fromhex(ident[2:])
               + b"changeOwner" + bytes.fromhex(s.address[2:]))
    sig = _sign_hash(s.key, h)
    w._send(w.relayer, reg.functions.changeOwnerSigned(ident, sig.v, sig.r.to_bytes(32, "big"),
                                                       sig.s.to_bytes(32, "big"), s.address))
    before = _state(w, car)
    assert w.would_settle(args) == "DIDRegistry: invalid signature"
    with pytest.raises(Exception, match="invalid signature|reverted"):  # Hardhat reports the revert at send time
        w._send(w.relayer, w.sale.functions.settle(*args), "settle-stale")
    assert _state(w, car) == before
    assert w.sale.functions.nonceUsed(s.address, args[0][-1]).call() is False


def test_gas_atomic_vs_separate_steps(world):
    w = world
    car = w.list_car("gas", "clean", mobi_km=CLEAN_KM)
    atomic = w.sell(car, declared=39050).gas
    sep = w.gas_separate_steps()
    assert atomic > 0 and sep["sum"] == sep["transfer"] + sep["changeOwner"] + sep["anchorRegistration"] > 0
    print(f"X3 gas: atomic {atomic}, separate {sep}, ratio {atomic / sep['sum']:.3f}")
