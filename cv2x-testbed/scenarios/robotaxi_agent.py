#!/usr/bin/env python3
"""
Scenario X10: the robotaxi as an economic agent (docs/research-expansion/IDEAS.md §X10, WP 6.4).

Three identities, composed:
  1. Agent identity. The fleet operator registers the robotaxi in an ERC-8004-SHAPED registry
     (CVINAgentRegistry, new; SOURCES S83). agentURI = the robotaxi's did:ethr; the agent wallet is
     bound only with the robotaxi key's own signature.
  2. Model identity. The type-approval authority issues a ModelProvenanceCredential (model hash,
     safety-case URI, AI Act conformity statement PLACEHOLDER) and lists the certified model hash in
     CVINTrustRegistry (WP 0.6). An AV-only lane admits the robotaxi only if the model hash it reports
     is on the authority's current list.
  3. Operator identity. The operator owns the CVINVehicleAccountHardened (WP 3.1) and delegates
     "carry passengers in zone Z" to the robotaxi: an OperatorDelegationCredential (zone, validUntil
     in chain time) plus a session key on the account with a daily spend cap.

Story: hail (passenger VP: payment ability, optionally age) -> ride -> fare to the operator's
account -> X1 toll via the session key (as WP 3.2) -> X6 charge (channel opened by the session
key, vouchers signed by the robotaxi key) -> agent-signed RideReceipt -> passenger-signed
reputation entry. Everything is SYNTHETIC; no real authority, operator or model is referenced.

Time: chain time (block timestamp) for every validity check; the node may be fast-forwarded.

Run against a Hardhat node with compiled artifacts:
    (cd 1_blockchain-identity && npx hardhat compile && npx hardhat node --port 8548 &)
    python3 cv2x-testbed/scenarios/robotaxi_agent.py --rpc http://127.0.0.1:8548
Prints JSON; writes no file.
"""

from __future__ import annotations

import argparse
import json
import secrets
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from eth_account import Account
from eth_account.messages import encode_defunct
from eth_utils import keccak
from web3 import Web3

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

# WP 3.2 world (hardened account, session-key UserOps, X1 toll leg) reused unchanged.
from rental_handoff import (CUSD, DAY, TOLL_CLASS, TOLL_FEE, OpResult, RentalHandoff,  # noqa: E402
                            _enc, _nbytes)
from vc_issuer import CredentialIssuer  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_schemas import CredentialSchema, PropertySpec  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry  # noqa: E402


def b32(s: str) -> bytes:
    return s.encode().ljust(32, b"\0")


FW_TYPE_APPROVAL = b32("TA-ADS-2027")       # synthetic type-approval framework
CERTIFIED_MODEL = b32("CERTIFIED_ADS_MODEL")
AV_LANE = b32("AV_ONLY_LANE")
ZONE = "CA-BC-VAN-DOWNTOWN"                  # zone Z (synthetic)

SPEND_CAP_PER_DAY = 20 * CUSD
CHARGE_DEPOSIT = 10 * CUSD
PRICE_PER_STEP = 35_000                      # 0.035 cUSD per 0.1 kWh (X6 price)
CHALLENGE_PERIOD = 3600
FARE = 12 * CUSD
DELEGATION_S = DAY

PROVENANCE_TYPE = "ModelProvenanceCredential"
DELEGATION_TYPE = "OperatorDelegationCredential"
PAYMENT_TYPE = "PaymentAbilityCredential"
AI_ACT_PLACEHOLDER = ("PLACEHOLDER: conformity statement under Regulation (EU) 2024/1689 (AI Act) "
                      "not drafted; see SOURCES S59. No legal claim is made.")

VOUCHER_TYPES = {"Voucher": [{"name": "channelId", "type": "bytes32"},
                             {"name": "cumulativeAmount", "type": "uint128"},
                             {"name": "sequence", "type": "uint64"}]}
RECEIPT_TYPES = {"RideReceipt": [{"name": "agentId", "type": "uint256"}, {"name": "passenger", "type": "address"},
                                 {"name": "rideId", "type": "bytes32"}, {"name": "fare", "type": "uint128"},
                                 {"name": "endedAt", "type": "uint64"}]}
WALLET_TYPES = {"WalletBinding": [{"name": "agentId", "type": "uint256"}, {"name": "wallet", "type": "address"},
                                  {"name": "deadline", "type": "uint64"}]}


def _hex32(v: Any) -> bool:
    return isinstance(v, str) and v.startswith("0x") and len(v) == 66


def _addr(v: Any) -> bool:
    return isinstance(v, str) and v.startswith("0x") and len(v) == 42


# Scenario-local schemas (keyword arguments; not added to the core registry).
PROVENANCE_SCHEMA = CredentialSchema(
    schema_id="cvin:x10:ModelProvenanceCredential", credential_type=PROVENANCE_TYPE,
    description="Driving-policy model provenance from a type-approval authority (synthetic).",
    properties=[PropertySpec("model_hash", (str,), True, _hex32), PropertySpec("model_name", (str,)),
                PropertySpec("safety_case_uri", (str,)), PropertySpec("ai_act_conformity", (str,))])
DELEGATION_SCHEMA = CredentialSchema(
    schema_id="cvin:x10:OperatorDelegationCredential", credential_type=DELEGATION_TYPE,
    description="Fleet operator delegates 'carry passengers in zone Z' to the robotaxi.",
    properties=[PropertySpec("capability", (str,)), PropertySpec("zone", (str,)),
                PropertySpec("agent_id", (int,)), PropertySpec("session_key", (str,), True, _addr),
                PropertySpec("account", (str,), True, _addr),
                PropertySpec("valid_until", (int,)), PropertySpec("spend_cap_per_day", (int,))])
PAYMENT_SCHEMA = CredentialSchema(
    schema_id="cvin:x10:PaymentAbilityCredential", credential_type=PAYMENT_TYPE,
    description="A payment provider attests the holder can pay (synthetic); optional age predicate.",
    properties=[PropertySpec("payment_ability", (bool,)), PropertySpec("age_over_18", (bool,)),
                PropertySpec("account_ref", (str,))])


def _check(schema: CredentialSchema, claims: Dict[str, Any]) -> Dict[str, Any]:
    ok, errs = schema.validate(claims)
    if not ok:
        raise ValueError(f"{schema.credential_type}: {errs}")
    return claims


def model_entity(model_hash: bytes) -> str:
    """TrustRegistry is keyed by address: a certified model is the address derived from its hash."""
    return Web3.to_checksum_address(keccak(b"x10-model" + model_hash)[-20:])


@dataclass
class Delegate:
    """What session_op / pay_toll need: the robotaxi-held session key."""
    session_key: Any


@dataclass
class Passenger:
    account: Any
    wallet: HolderWallet
    cid: str


class RobotaxiWorld(RentalHandoff):
    """The WP 3.2 world re-wired: owner = fleet operator, `car` = the robotaxi key."""

    def deploy(self) -> "RobotaxiWorld":
        self.operator, self.robotaxi = self.fleet, self.car
        self.authority, self.psp, self.charger = (Account.create() for _ in range(3))
        self._fund(self.car, self.fleet, self.ministry, self.gantry, self.bundler, self.authority, self.charger)
        cid = hex(self.chain_id)
        self.did = f"did:ethr:{cid}:{self.robotaxi.address}"
        self.ta_issuer = CredentialIssuer.with_ethr_did(private_key=self.authority.key.hex(), chain_id=cid)
        self.op_issuer = CredentialIssuer.with_ethr_did(private_key=self.operator.key.hex(), chain_id=cid)
        self.psp_issuer = CredentialIssuer.with_ethr_did(private_key=self.psp.key.hex(), chain_id=cid)
        # 4337 stack (WP 3.1): the OPERATOR owns the account; the paymaster sponsors it.
        self.ep = self._deploy("CVINMinimalEntryPointPM")
        self.account = self._deploy("CVINVehicleAccountHardened", self.ep.address, self.operator.address,
                                    [self.ministry.address, self.gantry.address, self.bundler.address],
                                    2, 2 * DAY, 7 * DAY)
        self.paymaster = self._deploy("CVINSponsorPaymaster", self.ep.address, self.operator.address)
        self._send(self.operator, self.paymaster.functions.setSponsorship(self.account.address, True, 20_000_000))
        self.stable = self._deploy("CVINTestStable")
        self._send(self.deployer, self.stable.functions.mint(self.account.address, 100 * CUSD))
        # X1 corridor (unchanged contract) and X6 channel (unchanged contract)
        self.did_registry = self._deploy("EthereumDIDRegistry")
        self.corridor = self._deploy("CVINTollCorridor", self.stable.address, self.did_registry.address)
        f = self.corridor.functions
        self._send(self.deployer, f.setIssuer(self.ministry.address, True))
        self._send(self.deployer, f.setGantry(self.gantry.address, True))
        self._send(self.deployer, f.setFee(TOLL_CLASS, TOLL_FEE))
        self.toll_domain = {"name": "CVINTollCorridor", "version": "1", "chainId": self.chain_id,
                            "verifyingContract": self.corridor.address}
        self.channel = self._deploy("CVINPaymentChannel", self.stable.address, self.did_registry.address)
        self.channel_domain = {"name": "CVINPaymentChannel", "version": "1", "chainId": self.chain_id,
                               "verifyingContract": self.channel.address}
        # Trust registry (WP 0.6): the authority governs the type-approval framework.
        self.tr = self._deploy("CVINTrustRegistry")
        self._send(self.deployer, self.tr.functions.setGovernor(FW_TYPE_APPROVAL, self.authority.address, True))
        # Agent registry (new): operator registers, robotaxi key proves the wallet binding.
        self.agents = self._deploy("CVINAgentRegistry", label="deploy:CVINAgentRegistry")
        self.agent_domain = {"name": "CVINAgentRegistry", "version": "1", "chainId": self.chain_id,
                             "verifyingContract": self.agents.address}
        rc = self._send(self.operator, self.agents.functions.register(self.did), "agent_register")
        self.agent_id = self.agents.events.Registered().process_receipt(rc)[0]["args"]["agentId"]
        deadline = self.now() + 600
        sig = Account.sign_typed_data(self.robotaxi.key, self.agent_domain, WALLET_TYPES,
                                      {"agentId": self.agent_id, "wallet": self.robotaxi.address,
                                       "deadline": deadline}).signature
        self._send(self.operator, self.agents.functions.setAgentWallet(self.agent_id, self.robotaxi.address,
                                                                        deadline, sig), "agent_set_wallet")
        self.rider_nonces = NonceStore()
        self.domain = f"x10-hail:{self.did}"
        self.ride_gas: Dict[str, int] = {}
        return self

    # ------------------------------------------------------------ model provenance + AV lane
    def certify_model(self, name: str = "drive-policy-v4.2") -> bytes:
        weights = secrets.token_bytes(64)                       # stands in for the model file
        self.model_hash = keccak(weights)
        claims = _check(PROVENANCE_SCHEMA, {
            "model_hash": "0x" + self.model_hash.hex(), "model_name": name,
            "safety_case_uri": f"urn:x10:safety-case:{name}", "ai_act_conformity": AI_ACT_PLACEHOLDER})
        self.provenance_vc = self.ta_issuer.issue_credential(PROVENANCE_TYPE, self.did, claims, validity_days=365,
                                                            revocable=False, enforce_schema=False)["verifiableCredential"]
        self._send(self.authority, self.tr.functions.grant(model_entity(self.model_hash), CERTIFIED_MODEL, AV_LANE,
                                                           FW_TYPE_APPROVAL, self.now() + 365 * DAY), "tr_grant_model")
        self.running_model = self.model_hash
        return self.model_hash

    def revoke_model(self, model_hash: bytes) -> None:
        self._send(self.authority, self.tr.functions.revoke(model_entity(model_hash), CERTIFIED_MODEL, AV_LANE,
                                                            FW_TYPE_APPROVAL), "tr_revoke_model")

    def model_attestation(self, challenge: bytes) -> bytes:
        """The robotaxi signs (challenge, running model hash). Stand-in for a DICE/TPM quote (S79)."""
        return self.robotaxi.sign_message(encode_defunct(primitive=keccak(challenge + self.running_model))).signature

    def av_lane_check(self) -> Dict[str, Any]:
        """Gate: fresh challenge -> signed model hash -> provenance VC -> authority's current list."""
        t0 = time.perf_counter()
        challenge = secrets.token_bytes(32)
        reported, sig = self.running_model, self.model_attestation(challenge)
        signer = Account.recover_message(encode_defunct(primitive=keccak(challenge + reported)), signature=sig)
        reason = ""
        if signer != self.robotaxi.address:
            reason = "attestation_invalid"
        else:
            trusted = TrustedIssuerRegistry()
            trusted.register(self.ta_issuer.issuer_did, self.ta_issuer.address)
            r = CredentialVerifier(trusted_issuers=trusted).verify_credential(self.provenance_vc)
            subj = self.provenance_vc["credentialSubject"]
            if not r.valid:
                reason = "provenance_vc_invalid"
            elif subj.get("id") != self.did or subj.get("model_hash") != "0x" + reported.hex():
                reason = "model_hash_mismatch"
            elif not self.tr.functions.isAuthorized(model_entity(reported), CERTIFIED_MODEL, AV_LANE,
                                                    FW_TYPE_APPROVAL).call():
                reason = "model_not_on_authority_list"
        return {"admitted": reason == "", "reason": reason, "ms": (time.perf_counter() - t0) * 1000}

    # ------------------------------------------------------------ operator delegation
    def delegate(self, valid_s: int = DELEGATION_S, cap: int = SPEND_CAP_PER_DAY) -> Delegate:
        sk = Account.create()
        valid_until = self.now() + valid_s
        policy = ([self.stable.address, self.corridor.address, self.channel.address],
                  [bytes(keccak(text=s)[:4]) for s in ("approve(address,uint256)", "deposit(address,uint256)",
                                                       "open(address,address,address,uint128,uint64,bytes32)")],
                  cap, valid_until, self.stable.address)
        self._send(self.operator, self.account.functions.addSessionKey(sk.address, policy), "install_session_key")
        claims = _check(DELEGATION_SCHEMA, {
            "capability": "carry_passengers", "zone": ZONE, "agent_id": int(self.agent_id),
            "session_key": sk.address, "account": self.account.address, "valid_until": valid_until,
            "spend_cap_per_day": cap})
        self.delegation_vc = self.op_issuer.issue_credential(DELEGATION_TYPE, self.did, claims, validity_days=365,
                                                            revocable=False, enforce_schema=False)["verifiableCredential"]
        return Delegate(sk)

    def passenger_checks_robotaxi(self, zone: str = ZONE) -> Dict[str, Any]:
        """Before boarding: registry entry -> DID, operator delegation (zone, chain-time expiry), provenance."""
        owner, wallet, uri = self.agents.functions.agentOf(self.agent_id).call()
        trusted = TrustedIssuerRegistry()
        trusted.register(self.op_issuer.issuer_did, self.op_issuer.address)
        trusted.register(self.ta_issuer.issuer_did, self.ta_issuer.address)
        ver = CredentialVerifier(trusted_issuers=trusted)
        d = self.delegation_vc["credentialSubject"]
        if uri != self.did or wallet != self.robotaxi.address:
            return {"ok": False, "reason": "registry_mismatch"}
        if owner != self.operator.address or self.delegation_vc["issuer"] != self.op_issuer.issuer_did:
            return {"ok": False, "reason": "delegation_not_from_registered_operator"}
        if not ver.verify_credential(self.delegation_vc).valid:
            return {"ok": False, "reason": "delegation_vc_invalid"}
        if d["zone"] != zone or d["capability"] != "carry_passengers":
            return {"ok": False, "reason": "out_of_zone"}
        if self.now() > d["valid_until"]:
            return {"ok": False, "reason": "delegation_expired"}
        if not ver.verify_credential(self.provenance_vc).valid:
            return {"ok": False, "reason": "provenance_vc_invalid"}
        return {"ok": True, "reason": ""}

    # ------------------------------------------------------------ hail
    def new_passenger(self, age_over_18: bool = True, fund: int = 100 * CUSD) -> Passenger:
        acct = Account.create()
        did = f"did:ethr:{hex(self.chain_id)}:{acct.address}"
        wallet = HolderWallet(did, private_key=acct.key.hex())
        claims = _check(PAYMENT_SCHEMA, {"payment_ability": True, "age_over_18": age_over_18,
                                         "account_ref": f"psp:{secrets.token_hex(6)}"})
        env = self.psp_issuer.issue_credential(PAYMENT_TYPE, did, claims, validity_days=365,
                                               selective_disclosure=True, revocable=False, enforce_schema=False)
        p = Passenger(acct, wallet, wallet.store_credential(env))
        self._fund(acct)
        self._send(self.deployer, self.stable.functions.mint(acct.address, fund))
        return p

    def hail_challenge(self) -> str:
        return self.rider_nonces.issue()

    def present(self, p: Passenger, challenge: str, need_age: bool = False) -> Dict[str, Any]:
        disclose = ["payment_ability"] + (["age_over_18"] if need_age else [])
        return p.wallet.create_presentation([p.cid], challenge, self.domain, disclose_claims={p.cid: disclose})

    def accept_hail(self, vp: Dict[str, Any], challenge: str, need_age: bool = False) -> Dict[str, Any]:
        t0 = time.perf_counter()
        trusted = TrustedIssuerRegistry()
        trusted.register(self.psp_issuer.issuer_did, self.psp_issuer.address)
        ok, rep = CredentialVerifier(trusted_issuers=trusted, nonce_store=self.rider_nonces) \
            .verify_presentation(vp, challenge, self.domain)
        out = {"accepted": False, "reason": "", "vp_bytes": _nbytes(vp)}
        if not ok:
            errs = rep["presentation"]["errors"] + [e for c in rep["credentials"] for e in c["errors"]]
            out["reason"] = "vp_invalid"
            out["errors"] = errs
        else:
            disc = {k: v["value"] for c in vp["verifiableCredential"] for k, v in c.get("disclosedClaims", {}).items()}
            if disc.get("payment_ability") is not True:
                out["reason"] = "no_payment_ability"
            elif need_age and disc.get("age_over_18") is not True:
                out["reason"] = "age_not_proven"
            else:
                out["accepted"] = True
                out["disclosed"] = sorted(disc)
        out["verify_ms"] = (time.perf_counter() - t0) * 1000
        return out

    # ------------------------------------------------------------ ride legs
    def pay_fare(self, p: Passenger, fare: int = FARE) -> OpResult:
        return self._try(p.account, self.stable.functions.transfer(self.account.address, fare), "fare_transfer")

    def charge(self, d: Delegate, kwh: float = 2.0, deposit: int = CHARGE_DEPOSIT) -> Dict[str, Any]:
        """X6 leg: the session key approves + opens a channel (payer = the operator's account,
        signer = the robotaxi key, which owns its ERC-1056 identity); vouchers off-chain; charger closes."""
        a = self.session_op(d, self.stable.address, _enc(self.stable, "approve", [self.channel.address, deposit]),
                            "charge_approve_userop")
        if not a.ok:
            return {"charged": False, "reason": a.reason}
        salt = secrets.token_bytes(32)
        o = self.session_op(d, self.channel.address, _enc(self.channel, "open", [
            self.robotaxi.address, self.charger.address, self.robotaxi.address, deposit, CHALLENGE_PERIOD, salt]),
            "charge_open_userop")
        if not o.ok:
            return {"charged": False, "reason": o.reason}
        cid = self.channel.functions.channelIdOf(self.account.address, self.charger.address, salt).call()
        steps = round(kwh * 10)
        best = None
        for seq in range(1, steps + 1):
            v = {"channelId": cid, "cumulativeAmount": PRICE_PER_STEP * seq, "sequence": seq}
            best = {**v, "sig": Account.sign_typed_data(self.robotaxi.key, self.channel_domain, VOUCHER_TYPES,
                                                        v).signature}
        c = self._try(self.charger, self.channel.functions.close(cid, best["cumulativeAmount"], best["sequence"],
                                                                 best["sig"]), "charge_close")
        return {"charged": c.ok, "reason": c.reason, "paid": best["cumulativeAmount"], "vouchers": steps}

    def ride_receipt(self, p: Passenger, fare: int = FARE) -> Dict[str, Any]:
        r = {"agentId": self.agent_id, "passenger": p.account.address, "rideId": secrets.token_bytes(32),
             "fare": fare, "endedAt": self.now()}
        return {"receipt": r, "sig": Account.sign_typed_data(self.robotaxi.key, self.agent_domain, RECEIPT_TYPES,
                                                             r).signature}

    def rate(self, sender, rr: Dict[str, Any], value: int = 5, label: Optional[str] = "reputation_giveFeedback") -> OpResult:
        t = tuple(rr["receipt"][k["name"]] for k in RECEIPT_TYPES["RideReceipt"])
        return self._try(sender, self.agents.functions.giveFeedback(t, rr["sig"], value, 0, "ride", "",
                                                                    b"\x00" * 32), label)


# ====================================================================== end to end

RIDE_LEGS = ("fare_transfer", "toll_approve_userop", "toll_deposit_userop", "toll_payToll",
             "charge_approve_userop", "charge_open_userop", "charge_close", "reputation_giveFeedback")


def run_story(rpc: str, need_age: bool = False) -> Dict[str, Any]:
    w = RobotaxiWorld(rpc).deploy()
    w.certify_model()
    d = w.delegate()
    lane = w.av_lane_check()
    p = w.new_passenger()
    check = w.passenger_checks_robotaxi()
    ch = w.hail_challenge()
    hail = w.accept_hail(w.present(p, ch, need_age), ch, need_age)
    fare = w.pay_fare(p)
    toll = w.pay_toll(d)
    charge = w.charge(d)
    rr = w.ride_receipt(p)
    rep = w.rate(p.account, rr)
    count, total = w.agents.functions.getSummary(w.agent_id).call()
    ride_gas = {k: w.gas[k] for k in RIDE_LEGS}
    return {"av_lane": lane, "passenger_check": check, "hail": hail, "fare_paid": fare.ok, "toll": toll,
            "charge": charge, "reputation": {"ok": rep.ok, "count": count, "sum": total},
            "remaining_today": w.account.functions.remainingToday(d.session_key.address).call(),
            "ride_gas": ride_gas, "ride_gas_total": sum(ride_gas.values()), "setup_gas": {
                k: v for k, v in w.gas.items() if k not in RIDE_LEGS}}


def measure_lane(rpc: str, n: int = 30) -> Dict[str, Any]:
    w = RobotaxiWorld(rpc).deploy()
    w.certify_model()
    xs = []
    for _ in range(n):
        r = w.av_lane_check()
        assert r["admitted"], r
        xs.append(r["ms"])
    xs.sort()
    return {"n": n, "median_ms": round(statistics.median(xs), 2), "min_ms": round(xs[0], 2),
            "max_ms": round(xs[-1], 2)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--rpc", default="http://127.0.0.1:8548")
    ap.add_argument("-n", type=int, default=30, help="AV-lane checks timed")
    args = ap.parse_args(argv)
    print(json.dumps({"story": run_story(args.rpc, need_age=True), "lane_timing": measure_lane(args.rpc, args.n)},
                     indent=2, default=lambda o: "0x" + o.hex() if isinstance(o, (bytes, bytearray)) else str(o)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
