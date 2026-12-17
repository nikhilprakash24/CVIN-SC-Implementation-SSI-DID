#!/usr/bin/env python3
"""
Scenario X6: sovereign Plug & Charge (docs/research-expansion/IDEAS.md §X6).

One EV, one charger, one charge-point operator (CPO), one battery maker, one
grid operator, against a Hardhat node:

  Trust set-up (CVINTrustRegistry, WP 0.6)
    The e-mobility authority governs framework PNC and grants each accredited
    CPO OPERATE_CPO for a region. It appoints each CPO governor of its own
    framework, under which the CPO lists its chargers (CHARGE_POINT, resource =
    hash of the EVSE id). The battery authority grants manufacturers
    ISSUE_BATTERY_PASSPORT under framework BATT.

  Mutual authentication
    1. Charger -> EV challenge. The EV presents a VP with its BatteryPassport
       VC (selective disclosure: chemistry, rated capacity, state of health,
       passport expiry; the battery id hash and carbon class stay hidden). The
       charger accepts the issuer only if the registry authorises it, and the
       expiry is checked against chain time.
    2. EV -> charger challenge. The charger presents a VP with its
       ChargePointCredential (issued by its CPO). The EV checks the VP, then
       the registry: charger listed by that CPO for that EVSE, CPO accredited.

  Payment (CVINPaymentChannel)
    The charger relays the EV's OpenChannel request and EIP-2612 permit (the
    EV holds no ETH). The EV signs a cumulative EIP-712 voucher every 0.1 kWh;
    the charger verifies each off-chain and closes with the last one.

  V2G
    The EV discharges to the grid and ISSUES an EnergyReceipt VC (car as
    issuer) to the grid operator, who verifies it with the EV DID as the only
    trusted issuer for that receipt.

  Break-even
    On-chain gas per kWh against session length: channel (open + close) vs
    X1-style per-event settlement, one payToll per 0.1 kWh, unbatched and
    batched (X1 register row #63).

Run:
    (cd 1_blockchain-identity && npx hardhat compile && npx hardhat node --port 8548 &)
    python3 cv2x-testbed/scenarios/plug_and_charge.py --rpc http://127.0.0.1:8548
The script prints JSON; it writes a file only with --out.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from eth_account import Account
from eth_account.messages import encode_typed_data
from eth_utils import keccak
from web3 import Web3

ROOT = Path(__file__).resolve().parents[2]
VC_DIR = ROOT / "2_w3c-ssi-layer" / "verifiable-credentials"
for p in (VC_DIR, Path(__file__).resolve().parent):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from vc_issuer import CredentialIssuer  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_schemas import PropertySpec, CredentialSchema  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry  # noqa: E402
from toll_corridor import HARDHAT_KEYS, _artifact  # noqa: E402  (X1 helpers, reused unchanged)


def b32(s: str) -> bytes:
    return s.encode().ljust(32, b"\0")


# Synthetic identifiers; no real registry, operator or battery is referenced.
FW_PNC = b32("PNC-EU-2027")            # e-mobility authority framework
FW_BATT = b32("BATT-2023-1542")        # battery passport issuer framework
OPERATE_CPO = b32("OPERATE_CPO")
CHARGE_POINT = b32("CHARGE_POINT")
ISSUE_PASSPORT = b32("ISSUE_BATTERY_PASSPORT")
REGION = b32("CA-BC")
PASSPORT_SCOPE = b32("EV-TRACTION")

STEP_WH = 100                          # one voucher per 0.1 kWh
PRICE_PER_KWH = 350_000                # 0.35 cUSD per kWh (6 decimals), synthetic
PRICE_PER_STEP = PRICE_PER_KWH * STEP_WH // 1000
CHALLENGE_PERIOD = 3600

# X1 settlement gas, register row #63 (results/X1.md, results/P0.2.md).
X1_PAYTOLL = 110_560                   # one payToll (upper end of 110,548-110,560)
X1_BATCH10 = 58_480                    # settleBatch, per ticket, batch of 10
X1_BATCH25 = 56_164                    # settleBatch, per ticket, batch of 25

PASSPORT_TYPE = "BatteryPassportCredential"
CHARGEPOINT_TYPE = "ChargePointCredential"
RECEIPT_TYPE = "EnergyReceiptCredential"

CHEMISTRIES = {"NMC", "NCA", "LFP", "LMFP", "Na-ion"}

# Scenario-local schemas (not added to the core registry). Fields follow EU
# 2023/1542 Annex XIII (S52) and the MOBI Battery Birth Certificate (S53) in
# spirit; they are not a normative mapping.
PASSPORT_SCHEMA = CredentialSchema(
    schema_id="cvin:x6:BatteryPassportCredential", credential_type=PASSPORT_TYPE,
    description="EV traction battery passport (subset inspired by EU 2023/1542 Annex XIII, MOBI BBC).",
    properties=[
        PropertySpec("batteryIdHash", (str,), True, lambda v: v.startswith("0x") and len(v) == 66),
        PropertySpec("manufacturerDid", (str,), True, lambda v: v.startswith("did:")),
        PropertySpec("chemistry", (str,), True, lambda v: v in CHEMISTRIES),
        PropertySpec("ratedCapacityKwh", (int, float), True, lambda v: 0 < v <= 300),
        PropertySpec("stateOfHealthPct", (int, float), True, lambda v: 0 <= v <= 100),
        PropertySpec("carbonFootprintClass", (str,), True, lambda v: v in {"A", "B", "C", "D", "E"}),
        PropertySpec("passportValidUntil", (int,), True, lambda v: v > 0),
    ])
CHARGEPOINT_SCHEMA = CredentialSchema(
    schema_id="cvin:x6:ChargePointCredential", credential_type=CHARGEPOINT_TYPE,
    description="CPO statement that a charger DID operates one EVSE.",
    properties=[
        PropertySpec("evseId", (str,), True),
        PropertySpec("cpoDid", (str,), True, lambda v: v.startswith("did:")),
        PropertySpec("maxPowerKw", (int, float), True, lambda v: v > 0),
        PropertySpec("tariffMicroUsdPerKwh", (int,), True, lambda v: v >= 0),
        PropertySpec("v2gCapable", (bool,), True),
    ])
RECEIPT_SCHEMA = CredentialSchema(
    schema_id="cvin:x6:EnergyReceiptCredential", credential_type=RECEIPT_TYPE,
    description="Vehicle-issued receipt for energy exported to the grid (V2G).",
    properties=[
        PropertySpec("gridOperatorDid", (str,), True, lambda v: v.startswith("did:")),
        PropertySpec("chargerDid", (str,), True, lambda v: v.startswith("did:")),
        PropertySpec("exportedWh", (int,), True, lambda v: v > 0),
        PropertySpec("startChainTime", (int,), True),
        PropertySpec("endChainTime", (int,), True),
        PropertySpec("meterLogHash", (str,), True, lambda v: v.startswith("0x")),
    ])

VOUCHER_TYPES = {"Voucher": [
    {"name": "channelId", "type": "bytes32"},
    {"name": "cumulativeAmount", "type": "uint128"},
    {"name": "sequence", "type": "uint64"},
]}
OPEN_TYPES = {"OpenChannel": [
    {"name": "payer", "type": "address"}, {"name": "identity", "type": "address"},
    {"name": "payee", "type": "address"}, {"name": "signer", "type": "address"},
    {"name": "amount", "type": "uint128"}, {"name": "challengePeriod", "type": "uint64"},
    {"name": "salt", "type": "bytes32"}, {"name": "deadline", "type": "uint64"},
]}
PERMIT_TYPES = {"Permit": [
    {"name": "owner", "type": "address"}, {"name": "spender", "type": "address"},
    {"name": "value", "type": "uint256"}, {"name": "nonce", "type": "uint256"},
    {"name": "deadline", "type": "uint256"},
]}


class AuthFailure(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


@dataclass
class EV:
    account: Any
    did: str
    wallet: HolderWallet
    passport_cid: Optional[str] = None


@dataclass
class Charger:
    account: Any
    did: str
    evse_id: str
    wallet: HolderWallet
    cpo: Any = None
    cpo_framework: bytes = b""
    chargepoint_cid: Optional[str] = None


@dataclass
class Session:
    channel_id: bytes
    deposit: int
    signer: str
    best: Optional[dict] = None
    sign_ms: List[float] = field(default_factory=list)
    verify_ms: List[float] = field(default_factory=list)


def break_even(lifecycle_gas: int, sessions_kwh=(0.1, 0.2, 0.3, 0.5, 1, 2, 5, 10, 20, 50, 75)) -> Dict[str, Any]:
    """Gas per kWh: channel (open+close, constant) vs per-event writes (one per 0.1 kWh)."""
    rows = []
    for kwh in sessions_kwh:
        n = round(kwh * 1000 / STEP_WH)
        rows.append({
            "kwh": kwh, "events": n,
            "channel_gas_per_kwh": round(lifecycle_gas / kwh),
            "payToll_gas_per_kwh": round(X1_PAYTOLL * n / kwh),
            "batch10_gas_per_kwh": round(X1_BATCH10 * n / kwh),
            "batch25_gas_per_kwh": round(X1_BATCH25 * n / kwh),
        })
    cross = {name: {"events": math.ceil(lifecycle_gas / g), "kwh": math.ceil(lifecycle_gas / g) * STEP_WH / 1000}
             for name, g in (("payToll", X1_PAYTOLL), ("batch10", X1_BATCH10), ("batch25", X1_BATCH25))}
    return {"lifecycle_gas": lifecycle_gas, "rows": rows, "crossover": cross}


class PlugAndChargeScenario:
    def __init__(self, rpc_url: str):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
        if not self.w3.is_connected():
            raise ConnectionError(f"no node at {rpc_url}")
        self.authority, self.cpo_key, self.maker_key, self.charger_key = (
            Account.from_key(k) for k in HARDHAT_KEYS[:4])
        self.chain_id = self.w3.eth.chain_id
        self.did_chain = hex(self.chain_id)
        self.gas: Dict[str, int] = {}

    # ------------------------------------------------------------ chain I/O
    def chain_now(self) -> int:
        # Chain time, never wall-clock: a shared node may have been fast-forwarded.
        return self.w3.eth.get_block("latest")["timestamp"]

    def _send(self, acct, fn, label: Optional[str] = None):
        tx = fn.build_transaction({
            "from": acct.address, "nonce": self.w3.eth.get_transaction_count(acct.address),
            "gas": 8_000_000, "gasPrice": self.w3.eth.gas_price, "chainId": self.chain_id})
        signed = acct.sign_transaction(tx)
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        rc = self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))
        if rc.status != 1:
            raise RuntimeError(f"tx reverted: {label}")
        if label:
            self.gas[label] = rc.gasUsed
        return rc

    def _deploy(self, name: str, *args):
        art = _artifact(name)
        c = self.w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"])
        rc = self._send(self.authority, c.constructor(*args))
        return self.w3.eth.contract(address=rc.contractAddress, abi=art["abi"])

    def did_of(self, address: str) -> str:
        return f"did:ethr:{self.did_chain}:{address}"

    def deploy(self):
        self.registry = self._deploy("EthereumDIDRegistry")
        self.stable = self._deploy("CVINTestStable")
        self.trust = self._deploy("CVINTrustRegistry")
        self.channel = self._deploy("CVINPaymentChannel", self.stable.address, self.registry.address)
        self.domain = {"name": "CVINPaymentChannel", "version": "1",
                       "chainId": self.chain_id, "verifyingContract": self.channel.address}
        t = self.trust.functions
        self._send(self.authority, t.setGovernor(FW_PNC, self.authority.address, True))
        self._send(self.authority, t.setGovernor(FW_BATT, self.authority.address, True))
        self.cpo_framework = b32(f"CPO:{self.cpo_key.address[2:10]}")
        self._send(self.authority, t.setGovernor(self.cpo_framework, self.cpo_key.address, True))
        until = self.chain_now() + 365 * 86400
        self._send(self.authority, t.grant(self.cpo_key.address, OPERATE_CPO, REGION, FW_PNC, until))
        self._send(self.authority, t.grant(self.maker_key.address, ISSUE_PASSPORT, PASSPORT_SCOPE, FW_BATT, until))
        self.cpo = CredentialIssuer.with_ethr_did(private_key=self.cpo_key.key, chain_id=self.did_chain)
        self.maker = CredentialIssuer.with_ethr_did(private_key=self.maker_key.key, chain_id=self.did_chain)

    # ------------------------------------------------------------ onboarding
    def make_ev(self, maker: Optional[CredentialIssuer] = None, passport_valid_s: int = 365 * 86400,
                funds: int = 100_000_000) -> EV:
        acct = Account.create()
        did = self.did_of(acct.address)
        ev = EV(acct, did, HolderWallet(did, private_key=acct.key))
        maker = maker or self.maker
        claims = {
            "batteryIdHash": "0x" + keccak(text=f"battery:{acct.address}").hex().removeprefix("0x"),
            "manufacturerDid": maker.issuer_did, "chemistry": "NMC", "ratedCapacityKwh": 77.0,
            "stateOfHealthPct": 94.5, "carbonFootprintClass": "B",
            "passportValidUntil": self.chain_now() + passport_valid_s,
        }
        ok, errs = PASSPORT_SCHEMA.validate(claims)
        assert ok, errs
        vc = maker.issue_credential(PASSPORT_TYPE, did, claims, validity_days=3650,
                                    selective_disclosure=True, enforce_schema=False)
        ev.passport_cid = ev.wallet.store_credential(vc)
        self._send(self.authority, self.stable.functions.mint(acct.address, funds))
        return ev

    def make_charger(self, listed: bool = True, evse_id: str = "CA*CVN*E0001") -> Charger:
        # The first charger uses the funded Hardhat key (it relays and closes); others are fresh keys.
        acct = self.charger_key if listed else Account.create()
        did = self.did_of(acct.address)
        ch = Charger(acct, did, evse_id, HolderWallet(did, private_key=acct.key),
                     cpo=self.cpo, cpo_framework=self.cpo_framework)
        claims = {"evseId": evse_id, "cpoDid": self.cpo.issuer_did, "maxPowerKw": 150,
                  "tariffMicroUsdPerKwh": PRICE_PER_KWH, "v2gCapable": True}
        ok, errs = CHARGEPOINT_SCHEMA.validate(claims)
        assert ok, errs
        vc = self.cpo.issue_credential(CHARGEPOINT_TYPE, did, claims, validity_days=365, enforce_schema=False)
        ch.chargepoint_cid = ch.wallet.store_credential(vc)
        if listed:
            self._send(self.cpo_key, self.trust.functions.grant(
                acct.address, CHARGE_POINT, keccak(text=evse_id), self.cpo_framework, self.chain_now() + 365 * 86400))
        return ch

    # ------------------------------------------------------------ mutual auth
    def _verifier(self, issuers: List[CredentialIssuer], nonces: NonceStore) -> CredentialVerifier:
        tir = TrustedIssuerRegistry()
        for iss in issuers:
            tir.register(iss.issuer_did, iss.address)
        return CredentialVerifier(revocation_registry=[i.revocation_registry for i in issuers],
                                  trusted_issuers=tir, nonce_store=nonces)

    def charger_verifies_ev(self, ch: Charger, ev: EV, maker: Optional[CredentialIssuer] = None) -> Dict[str, Any]:
        """The charger's half: passport VP, registry-backed issuer trust, chain-time expiry."""
        maker = maker or self.maker
        nonces = NonceStore(ttl_s=60)
        challenge = nonces.issue()
        disclose = ["chemistry", "ratedCapacityKwh", "stateOfHealthPct", "passportValidUntil", "manufacturerDid"]
        vp = ev.wallet.create_presentation([ev.passport_cid], challenge, ch.did,
                                           disclose_claims={ev.passport_cid: disclose})
        cred = vp["verifiableCredential"][0]
        issuer_addr = Web3.to_checksum_address(cred["issuer"].split(":")[-1])
        if not self.trust.functions.isAuthorized(issuer_addr, ISSUE_PASSPORT, PASSPORT_SCOPE, FW_BATT).call():
            raise AuthFailure("passport_untrusted_issuer")
        ok, report = self._verifier([maker], nonces).verify_presentation(vp, challenge, ch.did)
        if not ok:
            raise AuthFailure("passport_vp_invalid")
        disclosed = {k: v["value"] for k, v in cred["disclosedClaims"].items()}
        if "carbonFootprintClass" in disclosed or "batteryIdHash" in disclosed:
            raise AuthFailure("over_disclosure")
        if disclosed["passportValidUntil"] < self.chain_now():
            raise AuthFailure("passport_expired")
        return disclosed

    def ev_verifies_charger(self, ev: EV, ch: Charger) -> None:
        """The EV's half: ChargePointCredential VP, then the registry (charger under CPO, CPO accredited)."""
        nonces = NonceStore(ttl_s=60)
        challenge = nonces.issue()
        vp = ch.wallet.create_presentation([ch.chargepoint_cid], challenge, ev.did)
        ok, _ = self._verifier([ch.cpo], nonces).verify_presentation(vp, challenge, ev.did)
        if not ok:
            raise AuthFailure("chargepoint_vp_invalid")
        subj = vp["verifiableCredential"][0]["credentialSubject"]
        cpo_addr = Web3.to_checksum_address(subj["cpoDid"].split(":")[-1])
        t = self.trust.functions
        if not t.isAuthorized(ch.account.address, CHARGE_POINT, keccak(text=subj["evseId"]), ch.cpo_framework).call():
            raise AuthFailure("charger_not_authorised")
        if not t.isAuthorized(cpo_addr, OPERATE_CPO, REGION, FW_PNC).call():
            raise AuthFailure("cpo_not_accredited")

    def mutual_auth(self, ev: EV, ch: Charger, maker: Optional[CredentialIssuer] = None):
        t0 = time.perf_counter()
        passport = self.charger_verifies_ev(ch, ev, maker)
        t1 = time.perf_counter()
        self.ev_verifies_charger(ev, ch)
        t2 = time.perf_counter()
        return passport, {"charger_side_ms": (t1 - t0) * 1000, "ev_side_ms": (t2 - t1) * 1000}

    # ------------------------------------------------------------ channel
    def open_channel(self, ev: EV, ch: Charger, deposit: int, salt: bytes) -> Session:
        deadline = self.chain_now() + 600
        req = {"payer": ev.account.address, "identity": ev.account.address, "payee": ch.account.address,
               "signer": ev.account.address, "amount": deposit, "challengePeriod": CHALLENGE_PERIOD,
               "salt": salt, "deadline": deadline}
        req_sig = Account.sign_typed_data(ev.account.key, self.domain, OPEN_TYPES, req).signature
        pdomain = {"name": "CVIN Test Stable", "version": "1", "chainId": self.chain_id,
                   "verifyingContract": self.stable.address}
        permit = Account.sign_typed_data(ev.account.key, pdomain, PERMIT_TYPES, {
            "owner": ev.account.address, "spender": self.channel.address, "value": deposit,
            "nonce": self.stable.functions.nonces(ev.account.address).call(), "deadline": deadline})
        r_tuple = tuple(req[f["name"]] for f in OPEN_TYPES["OpenChannel"])
        self._send(ch.account, self.channel.functions.openWithPermit(
            r_tuple, req_sig, deadline, permit.v, permit.r.to_bytes(32, "big"), permit.s.to_bytes(32, "big")),
            "openWithPermit")
        cid = self.channel.functions.channelIdOf(ev.account.address, ch.account.address, salt).call()
        return Session(cid, deposit, ev.account.address)

    def sign_voucher(self, ev: EV, s: Session, seq: int, key=None) -> dict:
        v = {"channelId": s.channel_id, "cumulativeAmount": PRICE_PER_STEP * seq, "sequence": seq}
        t0 = time.perf_counter()
        sig = Account.sign_typed_data(key or ev.account.key, self.domain, VOUCHER_TYPES, v).signature
        s.sign_ms.append((time.perf_counter() - t0) * 1000)
        return {**v, "sig": bytes(sig)}

    def charger_accepts(self, s: Session, v: dict) -> bool:
        """Off-chain voucher check at the charger: pinned signer, monotone, within deposit."""
        t0 = time.perf_counter()
        msg = encode_typed_data(self.domain, VOUCHER_TYPES,
                                {k: v[k] for k in ("channelId", "cumulativeAmount", "sequence")})
        ok = (v["channelId"] == s.channel_id and v["cumulativeAmount"] <= s.deposit
              and (s.best is None or v["cumulativeAmount"] > s.best["cumulativeAmount"])
              and Account.recover_message(msg, signature=v["sig"]) == s.signer)
        s.verify_ms.append((time.perf_counter() - t0) * 1000)
        if ok:
            s.best = v
        return ok

    def charge(self, ev: EV, s: Session, kwh: float) -> int:
        steps = round(kwh * 1000 / STEP_WH)
        for seq in range(1, steps + 1):
            if not self.charger_accepts(s, self.sign_voucher(ev, s, seq)):
                raise RuntimeError(f"voucher {seq} rejected")
        return steps

    def close(self, ch: Charger, s: Session, v: Optional[dict] = None):
        v = v or s.best
        return self._send(ch.account, self.channel.functions.close(
            s.channel_id, v["cumulativeAmount"], v["sequence"], v["sig"]), "close")

    # ------------------------------------------------------------ V2G
    def v2g_receipt(self, ev: EV, ch: Charger, grid_did: str, exported_wh: int) -> dict:
        """The EV is the issuer: it signs an EnergyReceipt VC to the grid operator."""
        ev_issuer = CredentialIssuer.with_ethr_did(private_key=ev.account.key, chain_id=self.did_chain)
        start = self.chain_now()
        claims = {"gridOperatorDid": grid_did, "chargerDid": ch.did, "exportedWh": exported_wh,
                  "startChainTime": start, "endChainTime": start + 1800,
                  "meterLogHash": "0x" + keccak(text=f"meter:{ch.evse_id}:{start}:{exported_wh}").hex().removeprefix("0x")}
        ok, errs = RECEIPT_SCHEMA.validate(claims)
        assert ok, errs
        self._ev_issuer = ev_issuer
        return ev_issuer.issue_credential(RECEIPT_TYPE, grid_did, claims, validity_days=None,
                                          revocable=False, enforce_schema=False)["verifiableCredential"]

    def grid_accepts_receipt(self, ev: EV, receipt: dict) -> bool:
        tir = TrustedIssuerRegistry()
        tir.register(ev.did, ev.account.address)  # the EV DID is the only trusted receipt issuer
        res = CredentialVerifier(trusted_issuers=tir).verify_credential(receipt)
        return res.valid and RECEIPT_TYPE in receipt.get("type", [])

    # ------------------------------------------------------------ run
    def run(self, session_kwh: float = 20.0, v2g_wh: int = 5_000) -> Dict[str, Any]:
        ev = self.make_ev()
        ch = self.make_charger()
        passport, auth_ms = self.mutual_auth(ev, ch)
        deposit = 30_000_000
        s = self.open_channel(ev, ch, deposit, keccak(text=f"session:{ev.account.address}"))
        steps = self.charge(ev, s, session_kwh)
        ev_before = self.stable.functions.balanceOf(ev.account.address).call()
        self.close(ch, s)
        paid = self.stable.functions.balanceOf(ch.account.address).call()
        refund = self.stable.functions.balanceOf(ev.account.address).call() - ev_before
        assert refund == deposit - s.best["cumulativeAmount"]

        grid = Account.create()
        receipt = self.v2g_receipt(ev, ch, self.did_of(grid.address), v2g_wh)
        receipt_ok = self.grid_accepts_receipt(ev, receipt)

        lifecycle = self.gas["openWithPermit"] + self.gas["close"]
        # No run stamp: this script is not a producer of record (it writes no result file by default).
        import platform
        import datetime as _dt
        return {
            "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
            "python_version": platform.python_version(),
            "scenario": "X6 sovereign Plug & Charge",
            "condition": "M1 Hardhat node over HTTP; ms are host-dependent; one run",
            "passport_disclosed": sorted(passport),
            "mutual_auth_ms": {k: round(v, 3) for k, v in auth_ms.items()},
            "session": {"kwh": session_kwh, "vouchers": steps,
                        "paid_cusd": paid / 1e6, "refund_cusd": refund / 1e6, "deposit_cusd": deposit / 1e6},
            "voucher_ms": {"sign_median": round(statistics.median(s.sign_ms), 3),
                           "verify_median": round(statistics.median(s.verify_ms), 3)},
            "gas": {"openWithPermit": self.gas["openWithPermit"], "close": self.gas["close"],
                    "lifecycle": lifecycle},
            "break_even": break_even(lifecycle),
            "v2g": {"exported_wh": v2g_wh, "receipt_accepted": receipt_ok,
                    "receipt_bytes": len(json.dumps(receipt, separators=(",", ":")))},
            # Distinct roots the EV and charger must trust in this run (S41 contrast is qualitative).
            "trust_anchors": {"registry_contracts": 1,
                              "frameworks": len({FW_PNC, FW_BATT, self.cpo_framework})},
        }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--rpc", default=os.environ.get("CV2X_TEST_RPC_URL", "http://127.0.0.1:8545"))
    ap.add_argument("--kwh", type=float, default=20.0)
    ap.add_argument("--out", default=None, help="optional JSON output path (none by default)")
    args = ap.parse_args(argv)
    sc = PlugAndChargeScenario(args.rpc)
    sc.deploy()
    result = sc.run(session_kwh=args.kwh)
    text = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
