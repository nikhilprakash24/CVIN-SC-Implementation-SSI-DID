"""
Scenario X6 (sovereign Plug & Charge) end to end against a Hardhat node.

Mutual DID authentication with a BatteryPassport VC and a ChargePointCredential,
charger listing in CVINTrustRegistry, a CVINPaymentChannel session with a
voucher every 0.1 kWh, and a vehicle-issued V2G EnergyReceipt VC.
Asserts outcomes, not latency. Chain time only; no time travel on the shared node.
"""

import copy
import os
import sys

import pytest
from eth_account import Account
from eth_utils import keccak

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from plug_and_charge import (  # noqa: E402
    AuthFailure, CredentialIssuer, PlugAndChargeScenario, PASSPORT_SCHEMA, PRICE_PER_STEP,
    X1_BATCH25, X1_PAYTOLL, break_even,
)

DEPOSIT = 30_000_000


@pytest.fixture
def sc(rpc_url):
    s = PlugAndChargeScenario(rpc_url)
    s.deploy()
    return s


def _session(sc, kwh=1.0, salt=b"s"):
    ev, ch = sc.make_ev(), sc.make_charger()
    sc.mutual_auth(ev, ch)
    s = sc.open_channel(ev, ch, DEPOSIT, keccak(salt))
    sc.charge(ev, s, kwh)
    return ev, ch, s


def _reverts(sc, acct, fn):
    with pytest.raises(Exception):
        sc._send(acct, fn)


# ------------------------------------------------------------------ happy path

def test_full_session_pays_charger_and_refunds_ev(sc):
    r = sc.run(session_kwh=5.0)
    assert r["session"]["vouchers"] == 50
    assert r["session"]["paid_cusd"] == 50 * PRICE_PER_STEP / 1e6
    assert r["session"]["paid_cusd"] + r["session"]["refund_cusd"] == r["session"]["deposit_cusd"]
    assert r["v2g"]["receipt_accepted"] is True
    assert r["gas"]["lifecycle"] == r["gas"]["openWithPermit"] + r["gas"]["close"]


def test_passport_discloses_only_what_the_charger_needs(sc):
    ev, ch = sc.make_ev(), sc.make_charger()
    disclosed, _ = sc.mutual_auth(ev, ch)
    assert set(disclosed) == {"chemistry", "ratedCapacityKwh", "stateOfHealthPct",
                              "passportValidUntil", "manufacturerDid"}
    assert "batteryIdHash" not in disclosed and "carbonFootprintClass" not in disclosed


def test_passport_schema_rejects_bad_fields():
    good = {"batteryIdHash": "0x" + "11" * 32, "manufacturerDid": "did:ethr:0x1:0xabc", "chemistry": "LFP",
            "ratedCapacityKwh": 60, "stateOfHealthPct": 90, "carbonFootprintClass": "A", "passportValidUntil": 1}
    assert PASSPORT_SCHEMA.validate(good)[0]
    for k, bad in (("chemistry", "Unobtainium"), ("stateOfHealthPct", 140), ("carbonFootprintClass", "Z")):
        assert not PASSPORT_SCHEMA.validate({**good, k: bad})[0]


def test_break_even_crossover_is_computed_from_gas():
    be = break_even(320_000)
    assert be["crossover"]["payToll"]["events"] == -(-320_000 // X1_PAYTOLL)
    assert be["crossover"]["batch25"]["events"] == -(-320_000 // X1_BATCH25)
    for row in be["rows"]:
        channel_cheaper = row["channel_gas_per_kwh"] < row["payToll_gas_per_kwh"]
        assert channel_cheaper == (row["events"] * X1_PAYTOLL > 320_000)


# ------------------------------------------------------------------ negative: auth

def test_charger_not_listed_by_any_operator_is_refused(sc):
    ev, rogue = sc.make_ev(), sc.make_charger(listed=False, evse_id="CA*CVN*E0666")
    with pytest.raises(AuthFailure) as e:
        sc.mutual_auth(ev, rogue)
    assert e.value.reason == "charger_not_authorised"


def test_charger_revoked_by_its_operator_is_refused(sc):
    ev, ch = sc.make_ev(), sc.make_charger()
    sc.mutual_auth(ev, ch)
    sc._send(sc.cpo_key, sc.trust.functions.revoke(
        ch.account.address, b"CHARGE_POINT".ljust(32, b"\0"), keccak(text=ch.evse_id), ch.cpo_framework))
    with pytest.raises(AuthFailure) as e:
        sc.ev_verifies_charger(ev, ch)
    assert e.value.reason == "charger_not_authorised"


def test_passport_from_untrusted_issuer_is_refused(sc):
    rogue = CredentialIssuer.with_ethr_did(private_key=Account.create().key, chain_id=sc.did_chain)
    ev, ch = sc.make_ev(maker=rogue), sc.make_charger()
    with pytest.raises(AuthFailure) as e:
        sc.charger_verifies_ev(ch, ev, maker=rogue)
    assert e.value.reason == "passport_untrusted_issuer"


def test_expired_passport_is_refused_by_chain_time(sc):
    ev, ch = sc.make_ev(passport_valid_s=-1), sc.make_charger()
    with pytest.raises(AuthFailure) as e:
        sc.charger_verifies_ev(ch, ev)
    assert e.value.reason == "passport_expired"


def test_tampered_passport_disclosure_fails_vp_verification(sc):
    ev, ch = sc.make_ev(), sc.make_charger()
    stored = ev.wallet._store[ev.passport_cid]
    stored["disclosures"]["stateOfHealthPct"]["value"] = 100.0  # inflate SoH after issuance
    with pytest.raises(AuthFailure) as e:
        sc.charger_verifies_ev(ch, ev)
    assert e.value.reason == "passport_vp_invalid"


# ------------------------------------------------------------------ negative: channel

def test_old_voucher_close_underpays_charger_never_overcharges_ev(sc):
    ev, ch, s = _session(sc, kwh=2.0)
    old = sc.sign_voucher(ev, s, 5)
    ev_before = sc.stable.functions.balanceOf(ev.account.address).call()
    sc.close(ch, s, old)
    assert sc.stable.functions.balanceOf(ch.account.address).call() == old["cumulativeAmount"]
    assert sc.stable.functions.balanceOf(ev.account.address).call() - ev_before == DEPOSIT - old["cumulativeAmount"]
    assert old["cumulativeAmount"] < s.best["cumulativeAmount"]


def test_voucher_over_deposit_is_rejected_off_and_on_chain(sc):
    ev, ch, s = _session(sc, kwh=0.5)
    over = sc.sign_voucher(ev, s, DEPOSIT // PRICE_PER_STEP + 1)
    assert sc.charger_accepts(s, over) is False
    f = sc.channel.functions
    assert f.checkVoucher(s.channel_id, over["cumulativeAmount"], over["sequence"], over["sig"]).call() == 3
    _reverts(sc, ch.account, f.close(s.channel_id, over["cumulativeAmount"], over["sequence"], over["sig"]))


def test_voucher_for_another_channel_is_rejected(sc):
    ev, ch, s1 = _session(sc, kwh=0.5, salt=b"a")
    s2 = sc.open_channel(ev, ch, DEPOSIT, keccak(b"b"))
    v1 = sc.sign_voucher(ev, s1, 3)
    f = sc.channel.functions
    assert f.checkVoucher(s2.channel_id, v1["cumulativeAmount"], v1["sequence"], v1["sig"]).call() == 4
    assert sc.charger_accepts(s2, {**v1}) is False
    _reverts(sc, ch.account, f.close(s2.channel_id, v1["cumulativeAmount"], v1["sequence"], v1["sig"]))


def test_forged_payer_signature_is_rejected(sc):
    ev, ch, s = _session(sc, kwh=0.5)
    forged = sc.sign_voucher(ev, s, 4, key=Account.create().key)
    assert sc.charger_accepts(s, forged) is False
    f = sc.channel.functions
    assert f.checkVoucher(s.channel_id, forged["cumulativeAmount"], forged["sequence"], forged["sig"]).call() == 4
    _reverts(sc, ch.account, f.close(s.channel_id, forged["cumulativeAmount"], forged["sequence"], forged["sig"]))


def test_non_monotone_voucher_is_not_accepted_by_charger(sc):
    ev, ch, s = _session(sc, kwh=1.0)
    assert sc.charger_accepts(s, sc.sign_voucher(ev, s, 3)) is False
    assert s.best["sequence"] == 10


def test_timeout_reclaim_before_expiry_reverts(sc):
    ev, ch, s = _session(sc, kwh=0.3)
    f = sc.channel.functions
    funder = sc.authority
    # The EV holds no ETH in the happy path; give it gas so it can act as payer on-chain here.
    tx = {"to": ev.account.address, "value": 10**17, "gas": 21000, "gasPrice": sc.w3.eth.gas_price,
          "nonce": sc.w3.eth.get_transaction_count(funder.address), "chainId": sc.chain_id}
    signed = funder.sign_transaction(tx)
    sc.w3.eth.wait_for_transaction_receipt(sc.w3.eth.send_raw_transaction(
        getattr(signed, "raw_transaction", None) or signed.rawTransaction))
    _reverts(sc, ev.account, f.reclaim(s.channel_id))          # no timeout started
    sc._send(ev.account, f.startTimeout(s.channel_id))
    _reverts(sc, ev.account, f.reclaim(s.channel_id))          # challenge period not over (chain time)
    sc.close(ch, s)                                            # charger still closes inside the window
    _reverts(sc, ev.account, f.reclaim(s.channel_id))          # and the channel is gone


def test_double_close_reverts(sc):
    ev, ch, s = _session(sc, kwh=0.3)
    sc.close(ch, s)
    v, f = s.best, sc.channel.functions
    assert f.checkVoucher(s.channel_id, v["cumulativeAmount"], v["sequence"], v["sig"]).call() == 2
    _reverts(sc, ch.account, f.close(s.channel_id, v["cumulativeAmount"], v["sequence"], v["sig"]))


# ------------------------------------------------------------------ negative: V2G

def test_v2g_receipt_forged_amount_is_rejected(sc):
    ev, ch = sc.make_ev(), sc.make_charger()
    grid_did = sc.did_of(Account.create().address)
    receipt = sc.v2g_receipt(ev, ch, grid_did, 4_000)
    assert sc.grid_accepts_receipt(ev, receipt) is True
    forged = copy.deepcopy(receipt)
    forged["credentialSubject"]["exportedWh"] = 40_000
    assert sc.grid_accepts_receipt(ev, forged) is False


def test_v2g_receipt_signed_by_another_key_is_rejected(sc):
    ev, ch = sc.make_ev(), sc.make_charger()
    impostor = sc.make_ev()
    grid_did = sc.did_of(Account.create().address)
    receipt = sc.v2g_receipt(impostor, ch, grid_did, 4_000)
    assert sc.grid_accepts_receipt(ev, receipt) is False
