#!/usr/bin/env python3
"""
Scenario X2: the rental handoff (docs/research-expansion/IDEAS.md §X2, WP 3.2).

  1. The DMV issues a DriverLicenceCredential to the renter. Its claims mirror ISO
     18013-5 mDL data elements (family_name, given_name, birth_date, issue_date,
     expiry_date, issuing_country, issuing_authority, document_number, age_over_18/21/25,
     driving_privileges). The schema is scenario-local. Selective disclosure is the
     repo's Data Integrity salted-digest path (vc_issuer / vc_holder / vc_verifier);
     driving_privileges is flattened to one claim per category
     (driving_privileges_<CAT>) so a single category can be disclosed. The credential
     carries a BitstringStatusListEntry, statusPurpose "suspension" (WP 0.5).
  2. The car is the verifier, with its own did:ethr. It sends a challenge; the renter
     presents a VP that discloses age_over_25 and driving_privileges_B only, plus a
     proof of possession of a fresh session key. The car runs the full W3C pipeline
     (signature, holder binding, challenge/domain, status list) and its policy
     (age_over_25 is true; category B present and unexpired).
  3. On success the car's CVINVehicleAccountHardened (WP 3.1) installs the renter's
     session key: targets = CVINCarControl (unlock/drive/lock), cUSD (approve) and the
     X1 toll corridor (deposit); spendCapPerDay = 20 cUSD; validUntil = return time.
     The unlock is a session-key UserOp sponsored by the fleet's paymaster.
  4. A toll is paid X1-style: the session key approves and deposits the fee into the
     corridor escrow for the car's identity (both counted against the cap at the
     approve), and the gantry settles a TollTicket the car signs.
  5. Mid-rental the DMV flips the suspension bit and republishes the list. At the next
     ignition the car re-verifies the stored licence against the current list, refuses,
     revokes the session key and records a MOBI lifecycle event.
  6. At return an inspection station records an INSPECTION event whose dataHash binds
     the outcome (damage or not); inspector and renter co-attest it (attestEvent), and
     CVINRentalEscrow releases the deposit on 2 of 3 (owner, renter, insurer) approvals:
     to the renter if no damage, to the owner on damage.

Measurements (no result JSON; numbers go to docs/research-expansion/results/P3.2.md):
presentation -> unlock ms, suspension flip -> refusal as a function of check cadence
(simulated time), disclosed bytes against a full-licence disclosure, gas.

Run against a Hardhat node with compiled artifacts:
    (cd 1_blockchain-identity && npx hardhat compile && npx hardhat node --port 8548 &)
    python3 cv2x-testbed/scenarios/rental_handoff.py --rpc http://127.0.0.1:8548
"""

from __future__ import annotations

import argparse
import json
import random
import secrets
import statistics
import sys
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from eth_account import Account
from eth_account.messages import encode_defunct
from eth_utils import keccak
from web3 import Web3
from web3.exceptions import ContractLogicError

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "2_w3c-ssi-layer" / "verifiable-credentials", ROOT / "2_w3c-ssi-layer" / "mobi-vid"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from vc_issuer import CredentialIssuer, canonicalize  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_schemas import CredentialSchema, PropertySpec  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry  # noqa: E402
from bitstring_status_list import BitstringStatusList  # noqa: E402
from sd_jwt import SdJwtHolder, SdJwtIssuer  # noqa: E402
from mobi_vid_registry import EventType, IssuerRole, MOBIVIDRegistryClient  # noqa: E402

ARTIFACTS = ROOT / "1_blockchain-identity" / "artifacts" / "contracts"
DEPLOYER_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat #0 (public)

CUSD = 1_000_000                      # 6 decimals
SPEND_CAP_PER_DAY = 20 * CUSD         # $20/day
TOLL_FEE = 2_500_000                  # X1 class "car" fee
DEPOSIT = 300 * CUSD
TOLL_CLASS = 1
RENTAL_S = 3 * 86400
VERIKEY = b"veriKey".ljust(32, b"\0")
DAY = 86400

LICENCE_TYPE = "DriverLicenceCredential"
CATEGORIES = ("AM", "A1", "A", "B", "BE", "C1", "C", "D")
REQUEST = ("age_over_25", "driving_privileges_B")   # what the car asks for, nothing more
CAR_DOMAIN_PREFIX = "x2-rental:"


# ====================================================================== licence (ISO 18013-5-shaped)

def _iso_date(v: Any) -> bool:
    try:
        date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def _privilege_ok(v: Any) -> bool:
    return (isinstance(v, dict) and v.get("vehicle_category_code") in CATEGORIES
            and _iso_date(v.get("issue_date")) and _iso_date(v.get("expiry_date")))


# Scenario-local schema; not added to the core schema registry (same pattern as X1).
LICENCE_SCHEMA = CredentialSchema(
    schema_id="cvin:x2:DriverLicenceCredential", credential_type=LICENCE_TYPE,
    description="Mobile driving licence; claims mirror ISO/IEC 18013-5 mDL data elements (flattened privileges).",
    properties=[PropertySpec("family_name", (str,)), PropertySpec("given_name", (str,)),
     PropertySpec("birth_date", (str,), True, _iso_date), PropertySpec("issue_date", (str,), True, _iso_date),
     PropertySpec("expiry_date", (str,), True, _iso_date), PropertySpec("issuing_country", (str,)),
     PropertySpec("issuing_authority", (str,)), PropertySpec("document_number", (str,)),
     PropertySpec("age_over_18", (bool,)), PropertySpec("age_over_21", (bool,)),
     PropertySpec("age_over_25", (bool,))]
    + [PropertySpec(f"driving_privileges_{c}", (dict,), False, _privilege_ok) for c in CATEGORIES],
)


def _age(birth: date, on: date) -> int:
    return on.year - birth.year - ((on.month, on.day) < (birth.month, birth.day))


def licence_claims(family: str, given: str, birth_date: str, categories: Sequence[str],
                   issue: str = "2025-03-01", expiry: str = "2030-03-01",
                   document_number: Optional[str] = None) -> Dict[str, Any]:
    """mDL-shaped claims. age_over_NN is computed by the issuer at issuance (mDL pattern)."""
    age = _age(date.fromisoformat(birth_date), date.today())
    claims: Dict[str, Any] = {
        "family_name": family, "given_name": given, "birth_date": birth_date,
        "issue_date": issue, "expiry_date": expiry, "issuing_country": "CA",
        "issuing_authority": "BC-DMV (synthetic)",
        "document_number": document_number or f"DL{secrets.randbelow(10**8):08d}",
        "age_over_18": age >= 18, "age_over_21": age >= 21, "age_over_25": age >= 25,
    }
    for c in categories:
        claims[f"driving_privileges_{c}"] = {"vehicle_category_code": c, "issue_date": issue, "expiry_date": expiry}
    ok, errs = LICENCE_SCHEMA.validate(claims)
    if not ok:
        raise ValueError(f"licence claims: {errs}")
    return claims


class DMV:
    """Licence issuer with a suspension Bitstring Status List (statusPurpose suspension)."""

    def __init__(self, chain_id: int):
        self.key = Account.create()
        self.issuer = CredentialIssuer.with_ethr_did(private_key=self.key.key.hex(), chain_id=hex(chain_id))
        self.suspensions = BitstringStatusList(self.issuer, "suspension")
        self._published = self.suspensions.publish()

    @property
    def did(self) -> str:
        return self.issuer.issuer_did

    def issue(self, holder_did: str, claims: Dict[str, Any]) -> Dict[str, Any]:
        return self.issuer.issue_credential(LICENCE_TYPE, holder_did, claims, validity_days=365,
                                            selective_disclosure=True, revocable=False, enforce_schema=False,
                                            status_lists=[self.suspensions])

    @staticmethod
    def index_of(vc: Dict[str, Any]) -> int:
        return int(vc["credentialStatus"]["statusListIndex"])

    def suspend(self, vc: Dict[str, Any]) -> None:
        self.suspensions.suspend(self.index_of(vc))
        self._published = self.suspensions.publish()   # republished at once (no publication lag)

    def unsuspend(self, vc: Dict[str, Any]) -> None:
        self.suspensions.unsuspend(self.index_of(vc))
        self._published = self.suspensions.publish()

    def status_list_credential(self) -> Dict[str, Any]:
        """What a verifier fetches (in-memory stand-in for the HTTPS fetch)."""
        return self._published


@dataclass
class Renter:
    name: str
    wallet: HolderWallet
    account: Any                          # holder DID key (also pays the deposit, co-attests)
    session_key: Any = None               # fresh per rental, installed on the car's account
    licence_cid: Optional[str] = None
    licence_vc: Optional[Dict[str, Any]] = None


@dataclass
class PolicyResult:
    ok: bool
    reason: str = ""
    disclosed: Dict[str, Any] = field(default_factory=dict)
    verify_ms: float = 0.0


class CarVerifier:
    """The car's verifier: its own did:ethr, a one-shot nonce store, the DMV as the only trusted issuer."""

    def __init__(self, car_key, chain_id: int, dmv: DMV):
        self.key = car_key
        self.did = f"did:ethr:{hex(chain_id)}:{car_key.address}"
        self.domain = CAR_DOMAIN_PREFIX + self.did
        self.dmv = dmv
        self.nonces = NonceStore()
        self.trusted = TrustedIssuerRegistry()
        self.trusted.register(dmv.did, dmv.issuer.address)

    def _verifier(self) -> CredentialVerifier:
        # The current status list is fetched at every check (no cache).
        return CredentialVerifier(trusted_issuers=self.trusted, nonce_store=self.nonces,
                                  status_list_credentials=[self.dmv.status_list_credential()])

    @staticmethod
    def pop_message(challenge: str, domain: str) -> bytes:
        return f"x2-session-key|{domain}|{challenge}".encode()

    def check_presentation(self, vp: Dict[str, Any], challenge: str, session_key: str,
                           pop_sig: bytes, today: Optional[date] = None) -> PolicyResult:
        t0 = time.perf_counter()
        ok, report = self._verifier().verify_presentation(vp, challenge, self.domain)
        res = PolicyResult(False)
        if not ok:
            errs = report["presentation"]["errors"] + [e for c in report["credentials"] for e in c["errors"]]
            res.reason = "suspended" if any("suspended" in e for e in errs) else "vp_invalid"
            res.disclosed = {"errors": errs}
        else:
            res = self._policy(vp, session_key, pop_sig, challenge, today or date.today())
        res.verify_ms = (time.perf_counter() - t0) * 1000
        return res

    def _policy(self, vp, session_key, pop_sig, challenge, today) -> PolicyResult:
        lic = [c for c in vp.get("verifiableCredential", []) if LICENCE_TYPE in c.get("type", [])]
        if len(lic) != 1:
            return PolicyResult(False, "no_licence")
        disclosed = {k: v["value"] for k, v in lic[0].get("disclosedClaims", {}).items()}
        if disclosed.get("age_over_25") is not True:
            return PolicyResult(False, "under_25" if "age_over_25" in disclosed else "age_not_disclosed", disclosed)
        priv = disclosed.get("driving_privileges_B")
        if not _privilege_ok(priv) or priv["vehicle_category_code"] != "B":
            return PolicyResult(False, "category_B_not_disclosed", disclosed)
        if date.fromisoformat(priv["expiry_date"]) < today:
            return PolicyResult(False, "category_B_expired", disclosed)
        signer = Account.recover_message(encode_defunct(self.pop_message(challenge, self.domain)), signature=pop_sig)
        if signer.lower() != session_key.lower():
            return PolicyResult(False, "session_key_pop_invalid", disclosed)
        return PolicyResult(True, "", disclosed)

    def recheck(self, licence_vc: Dict[str, Any]) -> PolicyResult:
        """Ignition-time re-check of the stored, issuer-signed licence against the current list."""
        t0 = time.perf_counter()
        r = self._verifier().verify_credential(licence_vc)
        res = PolicyResult(r.valid, "" if r.valid else
                           ("suspended" if any("suspended" in e for e in r.errors) else "vc_invalid"),
                           {"errors": r.errors})
        res.verify_ms = (time.perf_counter() - t0) * 1000
        return res


def present(renter: Renter, car: CarVerifier, disclose: Sequence[str] = REQUEST) -> Tuple[Dict, str, bytes]:
    challenge = car.nonces.issue()
    vp = renter.wallet.create_presentation([renter.licence_cid], challenge, car.domain,
                                           disclose_claims={renter.licence_cid: list(disclose)})
    pop = renter.session_key.sign_message(encode_defunct(car.pop_message(challenge, car.domain))).signature
    return vp, challenge, pop


def _nbytes(obj: Any) -> int:
    return len(json.dumps(obj, separators=(",", ":"), sort_keys=True).encode())


def disclosure_bytes(dmv: DMV, chain_id: int) -> Dict[str, Any]:
    """Bytes on the wire: requested disclosure vs full licence, DI-SD and SD-JWT (same claims)."""
    holder = Account.create()
    did = f"did:ethr:{hex(chain_id)}:{holder.address}"
    wallet = HolderWallet(did, private_key=holder.key.hex())
    claims = licence_claims("Doe", "Jane", "1990-06-15", ["A", "B", "BE"], document_number="DL00000001")
    env = dmv.issue(did, claims)
    cid = wallet.store_credential(env)
    vp_min = wallet.create_presentation([cid], "c" * 22, "x2-rental:car", disclose_claims={cid: list(REQUEST)})
    vp_full = wallet.create_presentation([cid], "c" * 22, "x2-rental:car", disclose_claims={cid: list(claims)})
    vp_none = wallet.create_presentation([cid], "c" * 22, "x2-rental:car", disclose_claims={cid: []})
    sdi = SdJwtIssuer(dmv.key.key, dmv.did)
    sdh = SdJwtHolder(holder.key)
    sd = sdi.issue("urn:cvin:x2:DriverLicence", claims, sd_claims=list(claims), holder_jwk=sdh.jwk,
                   sub=did, validity_s=365 * DAY)
    sd_min = sdh.present(sd, REQUEST, aud="x2-rental:car", nonce="c" * 22)
    sd_full = sdh.present(sd, list(claims), aud="x2-rental:car", nonce="c" * 22)
    visible_names = sorted(env["verifiableCredential"]["credentialSubject"]["claimDigests"])
    return {
        "claims_in_licence": len(claims),
        "claims_disclosed": len(REQUEST),
        "di_sd": {"vp_requested_bytes": _nbytes(vp_min), "vp_full_bytes": _nbytes(vp_full),
                  "vp_no_disclosure_bytes": _nbytes(vp_none),
                  "disclosed_values_bytes": _nbytes(vp_min["verifiableCredential"][0]["disclosedClaims"]),
                  "full_values_bytes": _nbytes(vp_full["verifiableCredential"][0]["disclosedClaims"]),
                  "claim_names_visible_to_car": visible_names},
        "sd_jwt": {"presentation_requested_bytes": len(sd_min.encode()),
                   "presentation_full_bytes": len(sd_full.encode()),
                   "claim_names_visible_to_car": sorted(REQUEST)},
        "status_list_credential_bytes": _nbytes(dmv.status_list_credential()),
    }


# ====================================================================== flip -> refusal (simulated time)

def synthetic_rental(rng: random.Random, days: int = 3) -> List[Tuple[float, float]]:
    """Trips as (start_min, end_min): 2-5 trips a day between 07:00 and 22:00, 10-90 min each."""
    trips: List[Tuple[float, float]] = []
    for d in range(days):
        n = rng.randint(2, 5)
        starts = sorted(rng.uniform(7 * 60, 21 * 60) for _ in range(n))
        last_end = d * 1440.0
        for s in starts:
            s = max(d * 1440.0 + s, last_end + 5)
            e = s + rng.uniform(10, 90)
            trips.append((s, e))
            last_end = e
    return trips


def refusal_latency(trips: Sequence[Tuple[float, float]], t_flip: float,
                    every_min: Optional[float], fetch_lag_min: float = 0.0) -> Optional[float]:
    """Minutes from the bit flip to the car's first failing check. Checks run at every ignition and,
    with every_min set, every every_min minutes while the engine runs (from ignition). The car sees
    the flip only once the republished list reaches it: fetch_lag_min. None: never caught in the rental."""
    seen_from = t_flip + fetch_lag_min
    for s, e in trips:
        checks = [s]
        if every_min:
            k = 1
            while s + k * every_min < e:
                checks.append(s + k * every_min)
                k += 1
        for c in checks:
            if c >= seen_from:
                return c - t_flip
    return None


def driven_while_suspended(trips: Sequence[Tuple[float, float]], t_flip: float, t_detect: float) -> float:
    """Engine-on minutes between the flip and the car's refusal (the exposure that matters)."""
    return sum(max(0.0, min(e, t_detect) - max(s, t_flip)) for s, e in trips)


def cadence_table(trials: int = 2000, seed: int = 7, cadences=(None, 60, 15, 5, 1),
                  fetch_lag_min: float = 0.0) -> List[Dict[str, Any]]:
    """Flip time uniform over [first ignition, last stop] of a synthetic 3-day rental (seeded)."""
    rng = random.Random(seed)
    worlds = []
    for _ in range(trials):
        trips = synthetic_rental(rng)
        worlds.append((trips, rng.uniform(trips[0][0], trips[-1][1])))
    rows = []
    for cad in cadences:
        lat, exposure, missed, checks = [], [], 0, 0
        for trips, t_flip in worlds:
            x = refusal_latency(trips, t_flip, cad, fetch_lag_min)
            if x is None:
                missed += 1
            else:
                lat.append(x)
            exposure.append(driven_while_suspended(trips, t_flip, trips[-1][1] if x is None else t_flip + x))
            checks += sum(1 + (int((e - s - 1e-9) // cad) if cad else 0) for s, e in trips)
        lat.sort()
        exposure.sort()
        q = lambda xs, p: xs[min(len(xs) - 1, int(p * len(xs)))]  # noqa: E731
        rows.append({"cadence": "ignition only" if cad is None else f"ignition + every {cad} min",
                     "refusal_median_min": round(statistics.median(lat), 1),
                     "refusal_p95_min": round(q(lat, 0.95), 1),
                     "driven_suspended_mean_min": round(statistics.fmean(exposure), 2),
                     "driven_suspended_p95_min": round(q(exposure, 0.95), 1),
                     "driven_suspended_max_min": round(exposure[-1], 1),
                     "not_caught_before_return": missed, "trials": trials,
                     "checks_per_rental": round(checks / trials, 1)})
    return rows


# ====================================================================== chain world

def _artifact(name: str) -> dict:
    for p in ARTIFACTS.rglob(f"{name}.json"):
        if not p.name.endswith(".dbg.json"):
            return json.loads(p.read_text())
    raise FileNotFoundError(f"{name}.json under {ARTIFACTS} (run `npx hardhat compile` in 1_blockchain-identity)")


def _enc(contract, fn: str, args: list) -> bytes:
    f = getattr(contract, "encode_abi", None)
    h = f(fn, args=args) if f else contract.encodeABI(fn_name=fn, args=args)
    return bytes.fromhex(h[2:]) if isinstance(h, str) else bytes(h)


def _revert_reason(exc: Exception) -> str:
    msg = getattr(exc, "message", None) or str(exc)
    return msg.replace("execution reverted: ", "")


@dataclass
class OpResult:
    ok: bool
    reason: str = ""
    gas: Optional[int] = None


class RentalHandoff:
    GAS_LIMITS = ((300000 << 128) | 300000).to_bytes(32, "big")

    def __init__(self, rpc_url: str):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
        if not self.w3.is_connected():
            raise ConnectionError(f"no node at {rpc_url}")
        self.chain_id = self.w3.eth.chain_id
        self.deployer = Account.from_key(DEPLOYER_KEY)
        new = lambda: Account.from_key("0x" + secrets.token_hex(32))  # noqa: E731
        (self.car, self.fleet, self.insurer, self.manufacturer, self.inspector, self.ministry,
         self.gantry, self.bundler) = (new() for _ in range(8))
        self.dmv = DMV(self.chain_id)
        self.car_verifier = CarVerifier(self.car, self.chain_id, self.dmv)
        self.gas: Dict[str, int] = {}
        self.log: List[str] = []

    # ------------------------------------------------------------ chain I/O
    def now(self) -> int:
        return self.w3.eth.get_block("latest")["timestamp"]

    def advance(self, seconds: int) -> None:
        self.w3.provider.make_request("evm_increaseTime", [int(seconds)])
        self.w3.provider.make_request("evm_mine", [])

    def _send(self, acct, fn, label: Optional[str] = None):
        tx = fn.build_transaction({"from": acct.address, "nonce": self.w3.eth.get_transaction_count(acct.address),
                                   "gas": 8_000_000, "gasPrice": self.w3.eth.gas_price, "chainId": self.chain_id})
        signed = acct.sign_transaction(tx)
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        rc = self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))
        if rc.status != 1:
            raise RuntimeError(f"tx reverted: {label}")
        if label:
            self.gas[label] = rc.gasUsed
        return rc

    def _try(self, acct, fn, label: Optional[str] = None) -> OpResult:
        """eth_call first (to read the revert reason), then send."""
        try:
            fn.call({"from": acct.address})
        except ContractLogicError as exc:
            return OpResult(False, _revert_reason(exc))
        rc = self._send(acct, fn, label)
        return OpResult(True, "", rc.gasUsed)

    def _fund(self, *accts, eth: int = 10**18):
        for a in accts:
            tx = {"to": a.address, "value": eth, "gas": 21_000, "gasPrice": self.w3.eth.gas_price,
                  "nonce": self.w3.eth.get_transaction_count(self.deployer.address), "chainId": self.chain_id}
            signed = self.deployer.sign_transaction(tx)
            raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
            self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))

    def _deploy(self, name: str, *args, by=None, label: Optional[str] = None):
        art = _artifact(name)
        c = self.w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"])
        rc = self._send(by or self.deployer, c.constructor(*args), label)
        return self.w3.eth.contract(address=rc.contractAddress, abi=art["abi"])

    # ------------------------------------------------------------ world
    def deploy(self) -> "RentalHandoff":
        self._fund(self.car, self.fleet, self.insurer, self.manufacturer, self.inspector, self.ministry,
                   self.gantry, self.bundler)
        self.ep = self._deploy("CVINMinimalEntryPointPM")
        self.account = self._deploy("CVINVehicleAccountHardened", self.ep.address, self.car.address,
                                    [self.fleet.address, self.insurer.address, self.manufacturer.address],
                                    2, 2 * DAY, 7 * DAY)
        self.paymaster = self._deploy("CVINSponsorPaymaster", self.ep.address, self.fleet.address)
        self._send(self.fleet, self.paymaster.functions.setSponsorship(self.account.address, True, 5_000_000))
        self.control = self._deploy("CVINCarControl", self.account.address, label="deploy:CVINCarControl")
        self.stable = self._deploy("CVINTestStable")
        self._send(self.deployer, self.stable.functions.mint(self.account.address, 100 * CUSD))
        # X1 corridor for the toll leg (same contract, same fee table entry for class "car")
        self.did_registry = self._deploy("EthereumDIDRegistry")
        self.corridor = self._deploy("CVINTollCorridor", self.stable.address, self.did_registry.address)
        f = self.corridor.functions
        self._send(self.deployer, f.setIssuer(self.ministry.address, True))
        self._send(self.deployer, f.setGantry(self.gantry.address, True))
        self._send(self.deployer, f.setFee(TOLL_CLASS, TOLL_FEE))
        self.toll_domain = {"name": "CVINTollCorridor", "version": "1", "chainId": self.chain_id,
                            "verifyingContract": self.corridor.address}
        # MOBI: the car is a registered vehicle; its own key is the ERC-1056 owner (OWNER role).
        self.mobi = MOBIVIDRegistryClient(self.w3.provider.endpoint_uri)
        self.mobi.deploy(self.deployer)
        self.mobi.authorize_manufacturer(self.deployer, self.manufacturer.address)
        vin_hash = keccak(text=f"X2-SYNTHETIC-VIN-{secrets.token_hex(8)}")
        self.mobi.register_vehicle_birth(self.manufacturer, self.car.address, vin_hash, "enc:synthetic",
                                         keccak(text="birth-vc"), self.car.address)
        self.mobi.authorize_issuer(self.deployer, self.car.address, IssuerRole.OWNER)
        self.mobi.authorize_issuer(self.deployer, self.inspector.address, IssuerRole.INSPECTION_STATION)
        self.mobi.add_delegate(self.car, self.car.address, self.inspector.address, validity_s=365 * DAY)
        return self

    def new_renter(self, name: str, birth_date: str = "1990-06-15", categories=("B",),
                   fund_cusd: int = 1000 * CUSD) -> Renter:
        acct = Account.create()
        did = f"did:ethr:{hex(self.chain_id)}:{acct.address}"
        r = Renter(name, HolderWallet(did, private_key=acct.key.hex()), acct, Account.create())
        env = self.dmv.issue(did, licence_claims("Doe", name, birth_date, categories))
        r.licence_cid = r.wallet.store_credential(env)
        r.licence_vc = env["verifiableCredential"]
        self._fund(acct)
        self._send(self.deployer, self.stable.functions.mint(acct.address, fund_cusd))
        self.mobi.authorize_issuer(self.deployer, acct.address, IssuerRole.OWNER)
        return r

    # ------------------------------------------------------------ user operations
    def build_op(self, call_data: bytes, signer, session: bool, sponsored: bool) -> list:
        sender = self.account.address
        op = [sender, self.ep.functions.nonces(sender).call(), b"", call_data, self.GAS_LIMITS, 21000,
              b"\x00" * 32, bytes.fromhex(self.paymaster.address[2:]) if sponsored else b"", b""]
        h = self.ep.functions.getUserOpHash(op).call()
        sig = signer.sign_message(encode_defunct(primitive=bytes(h))).signature
        op[8] = (bytes.fromhex(signer.address[2:]) + sig) if session else sig
        return op

    def session_op(self, renter: Renter, target: str, data: bytes, label: Optional[str] = None,
                   sponsored: bool = True) -> OpResult:
        cd = _enc(self.account, "execute", [target, 0, data])
        op = self.build_op(cd, renter.session_key, session=True, sponsored=sponsored)
        return self._try(self.bundler, self.ep.functions.handleOp(op), label)

    def car_call(self, fn_name: str) -> bytes:
        return _enc(self.control, fn_name, [])

    # ------------------------------------------------------------ the story
    def handoff(self, renter: Renter, rental_s: int = RENTAL_S, disclose: Sequence[str] = REQUEST,
                with_escrow: bool = True) -> Dict[str, Any]:
        """Presentation -> verify -> session key install -> sponsored unlock. Returns timings and outcome."""
        t0 = time.perf_counter()
        vp, challenge, pop = present(renter, self.car_verifier, disclose)
        t_vp = time.perf_counter()
        pol = self.car_verifier.check_presentation(vp, challenge, renter.session_key.address, pop)
        t_ver = time.perf_counter()
        out: Dict[str, Any] = {"accepted": pol.ok, "reason": pol.reason,
                               "disclosed": sorted(k for k in pol.disclosed if k != "errors"),
                               "vp_bytes": _nbytes(vp), "holder_present_ms": (t_vp - t0) * 1000,
                               "verify_ms": (t_ver - t_vp) * 1000}
        if not pol.ok:
            return out
        self.return_time = self.now() + rental_s
        policy = ([self.control.address, self.stable.address, self.corridor.address],
                  [bytes(keccak(text=s)[:4]) for s in ("unlock()", "drive()", "lock()",
                                                       "approve(address,uint256)", "deposit(address,uint256)")],
                  SPEND_CAP_PER_DAY, self.return_time, self.stable.address)
        self._send(self.car, self.account.functions.addSessionKey(renter.session_key.address, policy),
                   "install_session_key")
        t_inst = time.perf_counter()
        r = self.session_op(renter, self.control.address, self.car_call("unlock"), "unlock_userop_sponsored")
        t_unl = time.perf_counter()
        out.update({"install_ms": (t_inst - t_ver) * 1000, "unlock_ms": (t_unl - t_inst) * 1000,
                    "presentation_to_unlock_ms": (t_unl - t0) * 1000, "unlocked": r.ok,
                    "unlock_reason": r.reason})
        renter.licence_vc = vp["verifiableCredential"][0]
        renter.licence_vc = {k: v for k, v in renter.licence_vc.items() if k != "disclosedClaims"}
        # The renter may co-attest MOBI events on this car for the rental (+1 day for the return).
        self.mobi.add_delegate(self.car, self.car.address, renter.account.address, validity_s=rental_s + DAY)
        if with_escrow:
            self.rental_start = self.now()
            self.escrow = self._deploy("CVINRentalEscrow", self.stable.address, self.mobi.address,
                                       self.car.address, self.fleet.address, renter.account.address,
                                       self.insurer.address, self.inspector.address, DEPOSIT, self.rental_start,
                                       label="deploy:CVINRentalEscrow")
            self._send(renter.account, self.stable.functions.approve(self.escrow.address, DEPOSIT))
            self._send(renter.account, self.escrow.functions.fund(), "escrow_fund")
        return out

    def ignition(self, renter: Renter) -> Dict[str, Any]:
        """Re-verify the stored licence against the current status list; grant drive() or refuse."""
        t0 = time.perf_counter()
        pol = self.car_verifier.recheck(renter.licence_vc)
        out: Dict[str, Any] = {"check_ms": pol.verify_ms}
        if pol.ok:
            r = self.session_op(renter, self.control.address, self.car_call("drive"), "drive_userop_sponsored")
            out.update({"granted": r.ok, "reason": r.reason})
            return out
        self._send(self.car, self.account.functions.revokeSessionKey(renter.session_key.address),
                   "revoke_session_key")
        record = {"kind": "X2_IGNITION_REFUSED", "reason": pol.reason,
                  "licence": renter.licence_vc["id"],
                  "statusListCredential": renter.licence_vc["credentialStatus"]["statusListCredential"]}
        ev_id, rc = self.mobi.record_lifecycle_event(
            self.car, self.car.address, EventType.MAINTENANCE, 0, keccak(canonicalize(record)),
            keccak(canonicalize(self.dmv.status_list_credential())), "BC-CAN")
        self.gas["mobi_refusal_event"] = rc["gasUsed"]
        out.update({"granted": False, "reason": pol.reason, "mobi_event": "0x" + ev_id.hex(),
                    "refusal_ms": (time.perf_counter() - t0) * 1000})
        return out

    def pay_toll(self, renter: Renter, fee: int = TOLL_FEE) -> Dict[str, Any]:
        """X1-style toll: the session key approves + deposits into the corridor escrow for the car's
        identity (cap counted at approve); the gantry settles a TollTicket the car signs."""
        a = self.session_op(renter, self.stable.address,
                            _enc(self.stable, "approve", [self.corridor.address, fee]), "toll_approve_userop")
        if not a.ok:
            return {"paid": False, "reason": a.reason}
        d = self.session_op(renter, self.corridor.address,
                            _enc(self.corridor, "deposit", [self.car.address, fee]), "toll_deposit_userop")
        if not d.ok:
            return {"paid": False, "reason": d.reason}
        endo = {"subject": self.car.address, "vehicleClass": TOLL_CLASS, "validUntil": self.now() + 30 * DAY,
                "credentialHash": keccak(text="x2-endorsement-stub")}
        endo_types = {"Endorsement": [{"name": "subject", "type": "address"}, {"name": "vehicleClass", "type": "uint8"},
                                      {"name": "validUntil", "type": "uint64"},
                                      {"name": "credentialHash", "type": "bytes32"}]}
        ticket_types = {"TollTicket": [{"name": "identity", "type": "address"}, {"name": "gantry", "type": "address"},
                                       {"name": "nonce", "type": "uint64"}, {"name": "maxFee", "type": "uint128"},
                                       {"name": "deadline", "type": "uint64"},
                                       {"name": "endorsementHash", "type": "bytes32"}]}
        e_sig = Account.sign_typed_data(self.ministry.key, self.toll_domain, endo_types, endo).signature
        e_tuple = tuple(endo[k["name"]] for k in endo_types["Endorsement"])
        ticket = {"identity": self.car.address, "gantry": self.gantry.address, "nonce": secrets.randbelow(2**63),
                  "maxFee": 10 * CUSD, "deadline": self.now() + 600,
                  "endorsementHash": self.corridor.functions.hashEndorsement(e_tuple).call()}
        t_sig = Account.sign_typed_data(self.car.key, self.toll_domain, ticket_types, ticket).signature
        t_tuple = tuple(ticket[k["name"]] for k in ticket_types["TollTicket"])
        before = self.corridor.functions.treasury().call()
        p = self._try(self.gantry, self.corridor.functions.payToll(e_tuple, e_sig, t_tuple, t_sig), "toll_payToll")
        return {"paid": p.ok and self.corridor.functions.treasury().call() - before == fee, "reason": p.reason,
                "remaining_today": self.account.functions.remainingToday(renter.session_key.address).call()}

    def attestation_sig(self, signer, event_id: bytes) -> bytes:
        inner = Web3.solidity_keccak(["address", "uint256", "address", "bytes32"],
                                     [self.mobi.address, self.chain_id, self.car.address, event_id])
        return signer.sign_message(encode_defunct(primitive=bytes(inner))).signature

    def return_inspection(self, renter: Renter, damage: bool, coattest_renter: bool = True) -> Tuple[bytes, bytes]:
        report = {"vehicle": self.car.address, "damage": damage, "notes": "synthetic return inspection",
                  "renter": renter.account.address}
        report_hash = keccak(canonicalize(report))
        data_hash = self.escrow.functions.inspectionDataHash(damage, report_hash).call()
        ev_id, rc = self.mobi.record_lifecycle_event(self.inspector, self.car.address, EventType.INSPECTION, 0,
                                                     bytes(data_hash), report_hash, "BC-CAN")
        self.gas["mobi_inspection_event"] = rc["gasUsed"]
        rc = self.mobi.attest_event(self.inspector, ev_id, self.car.address, self.attestation_sig(self.inspector, ev_id))
        self.gas["mobi_attest_inspector"] = rc["gasUsed"]
        if coattest_renter:
            rc = self.mobi.attest_event(renter.account, ev_id, self.car.address,
                                        self.attestation_sig(renter.account, ev_id))
            self.gas["mobi_attest_renter"] = rc["gasUsed"]
        return ev_id, report_hash

    def approve(self, party, ev_id: bytes, damage: bool, report_hash: bytes,
                label: Optional[str] = "escrow_approve") -> OpResult:
        return self._try(party, self.escrow.functions.approveRelease(ev_id, damage, report_hash), label)

    def release(self, caller, ev_id: bytes, damage: bool, report_hash: bytes) -> OpResult:
        return self._try(caller, self.escrow.functions.release(ev_id, damage, report_hash), "escrow_release")

    def balance(self, addr: str) -> int:
        return self.stable.functions.balanceOf(addr).call()


# ====================================================================== end to end

def run_story(rpc: str, damage: bool = False) -> Dict[str, Any]:
    """Happy handoff, one toll, return with (or without) damage. No suspension."""
    w = RentalHandoff(rpc).deploy()
    r = w.new_renter("Alex")
    h = w.handoff(r)
    toll = w.pay_toll(r)
    ign = w.ignition(r)
    lock = w.session_op(r, w.control.address, w.car_call("lock"), "lock_userop_sponsored")
    w._send(w.car, w.account.functions.revokeSessionKey(r.session_key.address), "revoke_session_key")
    ev, rh = w.return_inspection(r, damage)
    pa, pb = (w.fleet, w.insurer) if damage else (w.fleet, r.account)
    before = {"owner": w.balance(w.fleet.address), "renter": w.balance(r.account.address)}
    a1 = w.approve(pa, ev, damage, rh, "escrow_approve_first")
    a2 = w.approve(pb, ev, damage, rh, "escrow_approve_second")
    rel = w.release(w.bundler, ev, damage, rh)
    after = {"owner": w.balance(w.fleet.address), "renter": w.balance(r.account.address)}
    return {"handoff": h, "toll": toll, "ignition": ign, "lock": lock.ok, "approvals": [a1.ok, a2.ok],
            "release": rel.ok, "deposit_to": "owner" if after["owner"] - before["owner"] == DEPOSIT
            else ("renter" if after["renter"] - before["renter"] == DEPOSIT else "none"), "gas": dict(w.gas)}


def run_suspension(rpc: str) -> Dict[str, Any]:
    """Suspension mid-rental: refusal at the next ignition, key revoked, MOBI event recorded."""
    w = RentalHandoff(rpc).deploy()
    r = w.new_renter("Sam")
    w.handoff(r, with_escrow=False)
    first = w.ignition(r)
    t_flip = time.perf_counter()
    w.dmv.suspend(r.licence_vc)
    second = w.ignition(r)
    flip_to_refusal_ms = (time.perf_counter() - t_flip) * 1000
    after = w.session_op(r, w.control.address, w.car_call("drive"))
    return {"first_ignition": first, "second_ignition": second, "flip_to_refusal_ms": flip_to_refusal_ms,
            "drive_after_revoke": {"ok": after.ok, "reason": after.reason}, "gas": dict(w.gas)}


def measure_unlock(rpc: str, n: int = 10) -> Dict[str, Any]:
    w = RentalHandoff(rpc).deploy()
    rows = []
    for i in range(n):
        r = w.new_renter(f"R{i}")
        h = w.handoff(r, with_escrow=False)
        assert h["unlocked"], h
        rows.append(h)
        w._send(w.car, w.account.functions.revokeSessionKey(r.session_key.address))
    keys = ("verify_ms", "install_ms", "unlock_ms", "presentation_to_unlock_ms", "holder_present_ms")
    return {"n": n, **{k: round(statistics.median(x[k] for x in rows), 2) for k in keys},
            "presentation_to_unlock_ms_min": round(min(x["presentation_to_unlock_ms"] for x in rows), 2),
            "presentation_to_unlock_ms_max": round(max(x["presentation_to_unlock_ms"] for x in rows), 2)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--rpc", default="http://127.0.0.1:8548")
    ap.add_argument("-n", type=int, default=10, help="handoffs timed for presentation -> unlock")
    args = ap.parse_args(argv)
    out = {"unlock_timing": measure_unlock(args.rpc, args.n),
           "story_no_damage": run_story(args.rpc, damage=False),
           "story_damage": run_story(args.rpc, damage=True),
           "suspension": run_suspension(args.rpc),
           "cadence": cadence_table(), "cadence_fetch_lag_15min": cadence_table(fetch_lag_min=15),
           "disclosure": disclosure_bytes(DMV(31337), 31337)}
    print(json.dumps(out, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
