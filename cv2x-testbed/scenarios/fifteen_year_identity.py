#!/usr/bin/env python3
"""
Moonshot M9 (WP 6.3): the fifteen-year identity. Crypto-agility of a vehicle DID.

A vehicle outlives its cryptosystem. This scenario walks one vehicle DID through:

  1. birth: MOBI VID I birth certificate VC (EIP-191 / secp256k1 proof) + on-chain anchor
     on MOBIVIDRegistryV2 (an ERC-1056 registry);
  2. services: two MAINTENANCE lifecycle events (VC + on-chain anchor), one of them
     co-signed on chain by the DMV through attestEvent (EIP-191, ecrecover on chain);
     plus one off-chain, never-anchored DMV registration VC held by the owner;
  3. two ownership transfers (transferVehicleOwnership, ownershipHistory);
  4. the key-rotation ceremony: owner key O3 -> new secp256k1 owner O3' AND an ML-DSA-44
     key (FIPS 204, S74) published as an ERC-1056 attribute did/pub/MLDSA44/veriKey/hex.
     A cross-signature binds old -> new: one message signed by O3 (EIP-191), O3'
     (EIP-191) and the ML-DSA key, published as did/svc/PQKeyBinding;
  5. mitigation (a), before the cut-over: a HistorySnapshotCredential listing the digest
     of every history item, signed with ML-DSA (and EIP-191, hybrid), its hash anchored as
     did/svc/HistorySnapshot;
  6. "ECDSA deprecated": a verifier policy with cut-over time T (chain time) and an
     injected clock. After T no secp256k1-only signature is trusted on its own.

The verifier then checks the full history using only post-rotation trust (the DID
document's ML-DSA key, pinned to its publication before T) under five policies:

  legacy        no deprecation policy (what a verifier does today)
  post_T        clock >= T, no mitigation
  post_T_a      + (a) the PQ-signed history snapshot
  post_T_b      + (b) timestamped anchoring: a secp256k1 signature counts only if the
                  signed object is anchored on chain in a block with timestamp < T
  post_T_ab     both

It also runs three post-T attacks with keys assumed broken (a quantum adversary that
recovered the secp256k1 private keys of the owner and the service center):
  * a fresh lifecycle VC + on-chain event (the chain accepts it: ECDSA is still the
    contract's only authority),
  * an ownership transfer to the attacker (same: did:ethr controller semantics),
  * a substitute ML-DSA key + forged history snapshot published by the attacker.
and one honest post-T transfer carried by an ML-DSA co-signature (mitigation (c)).

PQ library: dilithium-py (pure Python ML-DSA, pinned in ci/requirements-ci.txt). It is an
unaudited reference implementation; it is used here for correctness of the protocol,
not for timing claims.

Run against a Hardhat node with compiled artifacts:
    python3 cv2x-testbed/scenarios/fifteen_year_identity.py --rpc http://127.0.0.1:8548
"""

from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set

from eth_account import Account
from eth_account.messages import encode_defunct
from eth_utils import keccak
from web3 import Web3

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "2_w3c-ssi-layer" / "mobi-vid", ROOT / "2_w3c-ssi-layer" / "did-resolution",
           ROOT / "2_w3c-ssi-layer" / "verifiable-credentials"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from dilithium_py.ml_dsa import ML_DSA_44  # noqa: E402

from mobi_vid_registry import EventType, IssuerRole, MOBIVIDRegistryClient  # noqa: E402
from birth_certificate import BirthCertificateIssuer, credential_content_hash  # noqa: E402
from lifecycle_events import LifecycleEventRecorder  # noqa: E402
from vc_issuer import CredentialIssuer, canonicalize  # noqa: E402
from vc_verifier import CredentialVerifier  # noqa: E402
from did_resolver import DIDResolver  # noqa: E402

DEPLOYER_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat #0 (public)
VIN = "1HGCV1F30PA012345"
FIFTEEN_YEARS = 15 * 365 * 86_400
PQ_ATTR = "did/pub/MLDSA44/veriKey/hex"
BINDING_ATTR = "did/svc/PQKeyBinding"
SNAPSHOT_ATTR = "did/svc/HistorySnapshot"
TRANSFER_AUTH_ATTR = "did/svc/PQTransferAuth"
ATTR_VALIDITY = 20 * 365 * 86_400

POLICIES = ("legacy", "post_T", "post_T_a", "post_T_b", "post_T_ab")
MITIGATIONS = {"legacy": set(), "post_T": set(), "post_T_a": {"a"}, "post_T_b": {"b"},
               "post_T_ab": {"a", "b"}}


def b32(name: str) -> bytes:
    raw = name.encode()
    if len(raw) > 32:
        raise ValueError(name)
    return raw.ljust(32, b"\0")


def h(data: bytes) -> str:
    return "0x" + keccak(data).hex()


# ====================================================================== verifier policy

@dataclass
class DeprecationPolicy:
    """'ECDSA deprecated after T'. `now` is an injected clock (seconds, chain-time scale),
    never the wall clock. `pinned` = the ML-DSA keys the verifier trusts (published < T)."""
    cutover: int
    now: int
    mitigations: Set[str] = field(default_factory=set)
    enforce: bool = True              # False = legacy verifier, no deprecation policy

    @property
    def deprecated(self) -> bool:
        return self.enforce and self.now >= self.cutover

    def judge_ecdsa(self, crypto_ok: bool, digest: str, anchor_ts: Optional[int],
                    snapshot: Set[str]) -> "Verdict":
        if not crypto_ok:
            return Verdict(False, "signature does not verify")
        if not self.deprecated:
            return Verdict(True, "secp256k1 signature verifies (no deprecation in force)")
        if "a" in self.mitigations and digest in snapshot:
            return Verdict(True, "covered by the ML-DSA history snapshot")
        if "b" in self.mitigations and anchor_ts is not None and anchor_ts < self.cutover:
            return Verdict(True, f"anchored on chain before T (t={anchor_ts})")
        why = "secp256k1-only signature after T"
        if "b" in self.mitigations:
            why += "; not anchored before T" if anchor_ts is None or anchor_ts >= self.cutover \
                else ""
        if "a" in self.mitigations:
            why += "; not in the history snapshot"
        return Verdict(False, why)


@dataclass
class Verdict:
    ok: bool
    reason: str


@dataclass
class Item:
    """One piece of vehicle history as a verifier receives it."""
    name: str
    kind: str                         # ecdsa | hash | pq
    crypto_ok: bool                   # the bare cryptographic check, policy-free
    digest: str                       # what a snapshot lists
    anchor_ts: Optional[int] = None   # chain timestamp of an anchor of exactly this object
    genuine: bool = True              # False for the attacker's forgeries
    note: str = ""


# ====================================================================== ML-DSA helpers

class PQKey:
    def __init__(self):
        self.pk, self.sk = ML_DSA_44.keygen()

    def sign(self, msg: bytes) -> bytes:
        return ML_DSA_44.sign(self.sk, msg)


def pq_verify(pk: bytes, msg: bytes, sig: bytes) -> bool:
    try:
        return bool(ML_DSA_44.verify(pk, msg, sig))
    except Exception:
        return False


def eip191_sign(acct, digest: bytes) -> bytes:
    return bytes(Account.sign_message(encode_defunct(digest), acct.key).signature)


def eip191_recover(digest: bytes, sig: bytes) -> Optional[str]:
    try:
        return Account.recover_message(encode_defunct(digest), signature=sig)
    except Exception:
        return None


def binding_message(registry: str, chain_id: int, vehicle: str, old: str, new: str, pq_pk: bytes) -> bytes:
    return keccak(b"CVIN-KeyRotation-v1" + bytes.fromhex(registry[2:]) + chain_id.to_bytes(32, "big")
                  + bytes.fromhex(vehicle[2:]) + bytes.fromhex(old[2:]) + bytes.fromhex(new[2:])
                  + keccak(pq_pk))


def transfer_auth_message(registry: str, chain_id: int, vehicle: str, frm: str, to: str, odometer: int) -> bytes:
    return keccak(b"CVIN-PQTransfer-v1" + bytes.fromhex(registry[2:]) + chain_id.to_bytes(32, "big")
                  + bytes.fromhex(vehicle[2:]) + bytes.fromhex(frm[2:]) + bytes.fromhex(to[2:])
                  + odometer.to_bytes(32, "big"))


# ====================================================================== the world

class FifteenYearIdentity:
    def __init__(self, rpc_url: str):
        self.rpc = rpc_url
        self.mobi = MOBIVIDRegistryClient(rpc_url=rpc_url)
        self.w3 = self.mobi.w3
        self.chain_id = self.w3.eth.chain_id
        self.deployer = Account.from_key(DEPLOYER_KEY)
        new = lambda: Account.from_key("0x" + secrets.token_hex(32))  # noqa: E731
        (self.vehicle, self.manufacturer, self.service, self.dmv, self.o1, self.o2, self.o3, self.o3n,
         self.buyer, self.attacker) = (new() for _ in range(10))
        self.gas: Dict[str, int] = {}
        self.vcs: Dict[str, dict] = {}        # name -> VC held by the owner
        self.status_registries: List[Any] = []
        self.cutover: Optional[int] = None
        self.snapshot_vc: Optional[dict] = None
        self.binding: Optional[dict] = None
        self.attacks: Dict[str, Any] = {}

    # ------------------------------------------------------------ chain I/O
    def _fund(self, *accts, eth: int = 10**18):
        for a in accts:
            tx = {"to": a.address, "value": eth, "gas": 21_000, "gasPrice": self.w3.eth.gas_price,
                  "nonce": self.w3.eth.get_transaction_count(self.deployer.address), "chainId": self.chain_id}
            raw = self.deployer.sign_transaction(tx).raw_transaction
            self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))

    def _tx(self, acct, fn, label: Optional[str] = None):
        tx = fn.build_transaction({"from": acct.address, "nonce": self.w3.eth.get_transaction_count(acct.address),
                                   "gas": 6_000_000, "gasPrice": self.w3.eth.gas_price, "chainId": self.chain_id})
        rc = self.w3.eth.wait_for_transaction_receipt(
            self.w3.eth.send_raw_transaction(acct.sign_transaction(tx).raw_transaction))
        if rc["status"] != 1:
            raise RuntimeError(f"tx reverted: {label}")
        if label:
            self.gas[label] = rc["gasUsed"]
        return rc

    def block_ts(self, block_number: int) -> int:
        return int(self.w3.eth.get_block(block_number)["timestamp"])

    @property
    def did(self) -> str:
        return self.mobi.vehicle_did(self.vehicle.address)

    def set_attribute(self, acct, name: str, value: bytes, label: Optional[str] = None):
        return self._tx(acct, self.mobi.contract.functions.setAttribute(
            self.vehicle.address, b32(name), value, ATTR_VALIDITY), label)

    def transfer(self, acct, to: str, odometer: int, authority: str, label: Optional[str] = None):
        return self._tx(acct, self.mobi.contract.functions.transferVehicleOwnership(
            self.vehicle.address, to, odometer, authority), label)

    def _account(self, address: str):
        return {a.address: a for a in (self.o1, self.o2, self.o3, self.o3n, self.buyer, self.attacker)}[address]

    def owner(self) -> str:
        return self.mobi.identity_owner(self.vehicle.address)

    # ------------------------------------------------------------ 1-3 life before the rotation
    def deploy(self) -> "FifteenYearIdentity":
        self._fund(self.manufacturer, self.service, self.dmv, self.o1, self.o2, self.o3, self.o3n,
                   self.buyer, self.attacker)
        self.mobi.deploy(self.deployer)
        self.mobi.authorize_manufacturer(self.deployer, self.manufacturer.address)
        self.mobi.authorize_issuer(self.deployer, self.service.address, IssuerRole.SERVICE_CENTER)
        self.mobi.authorize_issuer(self.deployer, self.dmv.address, IssuerRole.GOVERNMENT_DMV)
        return self

    def live(self) -> "FifteenYearIdentity":
        """Birth, services, an off-chain VC, two ownership transfers."""
        birth = BirthCertificateIssuer(self.mobi, self.manufacturer, "Synthetic OEM")
        out = birth.issue_birth_certificate(self.vehicle.address, VIN, "HONDA", "Accord", 2026, "2026-01-15",
                                            first_owner=self.o1.address, anchor_attributes=False)
        self.gas["birth"] = out["gasUsed"]
        self.vcs["birth_certificate"] = out["verifiableCredential"]
        self.status_registries.append(birth.status_registry)

        self.recorder = LifecycleEventRecorder(self.mobi, self.service, "Synthetic Service Center")
        self.status_registries.append(self.recorder.status_registry)
        self.event_ids: List[bytes] = []
        for i, km in enumerate((15_000, 61_000)):
            ev = self.recorder.record_event(self.vehicle.address, EventType.MAINTENANCE, km, {
                "vin": VIN, "serviceCenterDid": self.recorder.issuer_did, "serviceDate": f"203{i}-06-01",
                "serviceType": "scheduled", "odometerKm": km})
            self.event_ids.append(ev["eventId"])
            self.vcs[f"service_{i + 1}_vc"] = ev["verifiableCredential"]
            if i == 0:
                # the DMV co-signs the first service on chain (needs the owner's veriKey delegation)
                self.mobi.add_delegate(self.o1, self.vehicle.address, self.dmv.address)
                dmv_rec = LifecycleEventRecorder(self.mobi, self.dmv, "Synthetic DMV")
                self.gas["attestEvent"] = dmv_rec.attest_event(ev["eventId"], self.vehicle.address)["gasUsed"]
            if i == 0:
                self.transfer(self.o1, self.o2.address, 30_000, "WA DMV", "transfer_1")
        # an off-chain VC that was never anchored: the DMV's registration record for owner 2
        dmv_vc = CredentialIssuer(issuer_did=f"did:ethr:{hex(self.chain_id)}:{self.dmv.address}",
                                  private_key=self.dmv.key.hex())
        self.status_registries.append(dmv_vc.revocation_registry)
        self.vcs["offchain_registration_vc"] = dmv_vc.issue_credential(
            credential_type="VehicleRegistrationRecord", subject_did=self.did,
            claims={"owner": f"did:ethr:{hex(self.chain_id)}:{self.o2.address}", "plate": "SYN-0001"},
            validity_days=None, enforce_schema=False)["verifiableCredential"]
        self.transfer(self.o2, self.o3.address, 90_000, "BC ICBC", "transfer_2")
        return self

    # ------------------------------------------------------------ 4-5 rotation ceremony
    def rotate(self) -> "FifteenYearIdentity":
        """O3 -> O3' (secp256k1) + ML-DSA key, cross-signed; then the history snapshot; then T."""
        assert self.owner() == self.o3.address
        self.pq = PQKey()
        msg = binding_message(self.mobi.address, self.chain_id, self.vehicle.address, self.o3.address,
                              self.o3n.address, self.pq.pk)
        self.binding = {"oldOwner": self.o3.address, "newOwner": self.o3n.address,
                        "pqKeyHash": h(self.pq.pk),
                        "sigOld": "0x" + eip191_sign(self.o3, msg).hex(),
                        "sigNew": "0x" + eip191_sign(self.o3n, msg).hex(),
                        "sigPQ": "0x" + self.pq.sign(msg).hex()}
        self.transfer(self.o3, self.o3n.address, 140_000, "KEY_ROTATION", "rotation_changeOwner")
        self.set_attribute(self.o3n, PQ_ATTR, self.pq.pk, "setAttribute_mldsa_pk")
        self.set_attribute(self.o3n, BINDING_ATTR, json.dumps(self.binding, sort_keys=True).encode(),
                           "setAttribute_binding")
        # (a) history snapshot, signed with ML-DSA (and EIP-191: a hybrid proof), hash anchored
        items = [it for it in self.collect() if it.kind == "ecdsa" and it.genuine]
        pre = DeprecationPolicy(cutover=2**63, now=0)   # the snapshotter checks under pre-T rules
        assert all(pre.judge_ecdsa(it.crypto_ok, it.digest, it.anchor_ts, set()).ok for it in items)
        body = {"type": ["VerifiableCredential", "HistorySnapshotCredential"], "issuer": self.did,
                "credentialSubject": {"id": self.did, "registry": self.mobi.address, "chainId": self.chain_id,
                                      "headBlock": self.w3.eth.block_number,
                                      "items": [[k, v] for k, v in sorted({it.name: it.digest for it in items}.items())]}}
        payload = keccak(canonicalize(body))
        self.snapshot_vc = dict(body, proof=[
            {"type": "MLDSA44Signature", "verificationMethod": f"{self.did}#{PQ_ATTR}",
             "proofValue": "0x" + self.pq.sign(payload).hex()},
            {"type": "EIP191Signature", "verificationMethod": f"{self.did}#controller",
             "proofValue": "0x" + eip191_sign(self.o3n, payload).hex()}])
        self.set_attribute(self.o3n, SNAPSHOT_ATTR, json.dumps(
            {"hash": h(canonicalize(self.snapshot_vc)), "items": len(items)}).encode(), "setAttribute_snapshot")
        # cut-over: every later block has timestamp >= T (Hardhat timestamps strictly increase)
        self.cutover = self.block_ts(self.w3.eth.block_number) + 1
        return self

    # ------------------------------------------------------------ 6 post-T attacks + honest transfer
    def attack(self) -> "FifteenYearIdentity":
        """Keys assumed broken after T: the service center's and the current owner's secp256k1 keys."""
        owner_acct = self._account(self.owner())
        ev = self.recorder.record_event(self.vehicle.address, EventType.MAINTENANCE, 20_000, {
            "vin": VIN, "serviceCenterDid": self.recorder.issuer_did, "serviceDate": "2031-01-01",
            "serviceType": "odometer-correction", "odometerKm": 20_000})
        self.vcs["forged_service_vc"] = ev["verifiableCredential"]
        self.attacks["forged_event_accepted_by_chain"] = True
        # substitute PQ key + forged snapshot claiming the forged VC (controller is still ECDSA)
        evil = PQKey()
        self.set_attribute(owner_acct, PQ_ATTR, evil.pk)
        body = {"type": ["VerifiableCredential", "HistorySnapshotCredential"], "issuer": self.did,
                "credentialSubject": {"id": self.did, "registry": self.mobi.address, "chainId": self.chain_id,
                                      "headBlock": self.w3.eth.block_number,
                                      "items": [["forged_service_vc", h(canonicalize(ev["verifiableCredential"]))]]}}
        self.forged_snapshot = dict(body, proof=[{"type": "MLDSA44Signature",
                                                  "verificationMethod": f"{self.did}#{PQ_ATTR}",
                                                  "proofValue": "0x" + evil.sign(keccak(canonicalize(body))).hex()}])
        self.set_attribute(owner_acct, SNAPSHOT_ATTR, json.dumps(
            {"hash": h(canonicalize(self.forged_snapshot)), "items": 1}).encode())
        # ownership transfer to the attacker, signed with the broken owner key
        self.transfer(owner_acct, self.attacker.address, 170_000, "ATTACKER")
        self.attacks["attacker_owner_on_chain"] = self.owner() == self.attacker.address
        return self

    def honest_post_t_transfer(self, signer_pq: Optional[PQKey] = None) -> dict:
        """(c): a post-T transfer counts only with an ML-DSA co-signature from the pinned key."""
        signer_pq = signer_pq or self.pq
        frm, odo = self.owner(), 160_000
        owner_acct = self._account(frm)
        msg = transfer_auth_message(self.mobi.address, self.chain_id, self.vehicle.address, frm,
                                    self.buyer.address, odo)
        sig = signer_pq.sign(msg)
        self.transfer(owner_acct, self.buyer.address, odo, "WA DMV (PQ co-signed)", "transfer_post_T")
        auth = {"index": self.ownership_count() - 1, "sigPQ": "0x" + sig.hex()}
        self.set_attribute(self.buyer, TRANSFER_AUTH_ATTR, json.dumps(auth).encode(), "setAttribute_pq_transfer")
        return auth

    # ------------------------------------------------------------ what a verifier collects
    def ownership(self) -> List[dict]:
        rows = self.mobi.contract.functions.getOwnershipHistory(self.vehicle.address).call()
        return [{"from": r[0], "to": r[1], "timestamp": r[2], "blockNumber": r[3], "odometer": r[4],
                 "authority": r[5]} for r in rows]

    def ownership_count(self) -> int:
        return len(self.ownership())

    def _tx_sender_ok(self, rec: dict) -> bool:
        """The transfer's authorising signature: a tx from `from` to the registry in that block."""
        blk = self.w3.eth.get_block(rec["blockNumber"], full_transactions=True)
        return any(tx["from"] == rec["from"] and tx["to"] == self.mobi.address for tx in blk["transactions"])

    def vc_crypto_ok(self, vc: dict) -> bool:
        return CredentialVerifier(revocation_registry=self.status_registries,
                                  strict_schema=False).verify_credential(vc).valid

    def collect(self) -> List[Item]:
        items: List[Item] = []
        birth = self.mobi.get_vehicle_birth(self.vehicle.address)
        bvc = self.vcs["birth_certificate"]
        bh = credential_content_hash(bvc)
        items.append(Item("birth_certificate.proof (EIP-191 VC)", "ecdsa", self.vc_crypto_ok(bvc), h(canonicalize(bvc)),
                          birth["timestamp"] if bh == birth["birthCertHash"] else None))
        items.append(Item("birth_certificate.anchor (keccak on chain)", "hash", bh == birth["birthCertHash"],
                          "0x" + bh.hex()))
        anchored_events = {e: self.mobi.get_event(self.vehicle.address, e)
                           for e in self.mobi.get_vehicle_events(self.vehicle.address)}
        by_cred = {ev["credentialHash"]: ev for ev in anchored_events.values()}
        for name in sorted(k for k in self.vcs if k.startswith(("service_", "forged_"))):
            vc = self.vcs[name]
            ev = by_cred.get(credential_content_hash(vc))
            items.append(Item(f"{name}.proof (EIP-191 VC)", "ecdsa", self.vc_crypto_ok(vc), h(canonicalize(vc)),
                              ev["timestamp"] if ev else None, genuine=not name.startswith("forged_")))
        for i, eid in enumerate(self.event_ids):
            for att in self.mobi.get_event_attestations(eid):
                rec = LifecycleEventRecorder.recover_attester(self.mobi.address, self.chain_id,
                                                              self.vehicle.address, eid, att["signature"])
                items.append(Item(f"service_{i + 1}.attestEvent (ecrecover)", "ecdsa", rec == att["attester"],
                                  h(att["signature"]), att["timestamp"]))
        ovc = self.vcs["offchain_registration_vc"]
        items.append(Item("offchain_registration_vc.proof (EIP-191, never anchored)", "ecdsa",
                          self.vc_crypto_ok(ovc), h(canonicalize(ovc)), None))
        for i, rec in enumerate(self.ownership()):
            genuine = rec["to"] != self.attacker.address and rec["from"] != self.attacker.address
            items.append(Item(f"ownership[{i}] {rec['authority']}", "ecdsa", self._tx_sender_ok(rec),
                              h(canonicalize({k: str(v) for k, v in rec.items()})), rec["timestamp"],
                              genuine=genuine))
        if self.binding is not None:
            msg = binding_message(self.mobi.address, self.chain_id, self.vehicle.address,
                                  self.binding["oldOwner"], self.binding["newOwner"], self.pq.pk)
            bts = self.attr_logs(BINDING_ATTR)
            bts = bts[0]["ts"] if bts else None
            items.append(Item("rotation.binding sigOld (EIP-191, O3)", "ecdsa",
                              eip191_recover(msg, bytes.fromhex(self.binding["sigOld"][2:])) == self.binding["oldOwner"],
                              h(bytes.fromhex(self.binding["sigOld"][2:])), bts))
            items.append(Item("rotation.binding sigPQ (ML-DSA-44)", "pq",
                              pq_verify(self.pq.pk, msg, bytes.fromhex(self.binding["sigPQ"][2:])),
                              h(bytes.fromhex(self.binding["sigPQ"][2:]))))
        return items

    # ------------------------------------------------------------ DID state the verifier trusts
    def attr_logs(self, name: str) -> List[dict]:
        """DIDAttributeChanged logs for the vehicle with this name, oldest first, with block time."""
        logs = self.mobi.contract.events.DIDAttributeChanged.get_logs(
            from_block=0, argument_filters={"identity": self.vehicle.address})
        out = [{"value": bytes(lg["args"]["value"]), "ts": self.block_ts(lg["blockNumber"]),
                "block": lg["blockNumber"]} for lg in logs if bytes(lg["args"]["name"]) == b32(name)]
        return sorted(out, key=lambda r: r["block"])

    def resolve(self) -> dict:
        res = DIDResolver(blockchain_provider=self.w3, ethr_registry=self.mobi.address).resolve(self.did)
        return res.to_dict()

    def pq_keys_in_document(self) -> List[bytes]:
        doc = self.resolve().get("didDocument") or {}
        return [bytes.fromhex(vm["publicKeyHex"]) for vm in doc.get("verificationMethod", [])
                if vm.get("type") == "MLDSA44" and vm.get("publicKeyHex")]

    def pinned_pq_key(self, policy: DeprecationPolicy) -> Optional[bytes]:
        """Post-rotation trust root: an ML-DSA key in the current DID document. Under a deprecation
        policy only one published before T counts (later publications are ECDSA-authorised)."""
        in_doc = set(self.pq_keys_in_document())
        cands = [r for r in self.attr_logs(PQ_ATTR) if r["value"] in in_doc]
        if policy.deprecated:
            cands = [r for r in cands if r["ts"] < policy.cutover]
        return cands[0]["value"] if cands else None

    def snapshot_digests(self, policy: DeprecationPolicy, pq_pk: Optional[bytes],
                         presented: Sequence[dict]) -> Set[str]:
        """Digests from the presented snapshot credentials whose ML-DSA proof verifies under the
        pinned key and whose hash is anchored as did/svc/HistorySnapshot."""
        anchored = {json.loads(r["value"])["hash"] for r in self.attr_logs(SNAPSHOT_ATTR)}
        out: Set[str] = set()
        for snap in presented:
            if pq_pk is None or h(canonicalize(snap)) not in anchored:
                continue
            body = {k: v for k, v in snap.items() if k != "proof"}
            pq_proofs = [p for p in snap["proof"] if p["type"] == "MLDSA44Signature"]
            if any(pq_verify(pq_pk, keccak(canonicalize(body)), bytes.fromhex(p["proofValue"][2:]))
                   for p in pq_proofs):
                out |= {d for _, d in body["credentialSubject"]["items"]}
        return out

    def pq_transfer_auth_ok(self, index: int, pq_pk: Optional[bytes]) -> bool:
        if pq_pk is None:
            return False
        rec = self.ownership()[index]
        msg = transfer_auth_message(self.mobi.address, self.chain_id, self.vehicle.address, rec["from"],
                                    rec["to"], rec["odometer"])
        for r in self.attr_logs(TRANSFER_AUTH_ATTR):
            a = json.loads(r["value"])
            if a["index"] == index and pq_verify(pq_pk, msg, bytes.fromhex(a["sigPQ"][2:])):
                return True
        return False

    # ------------------------------------------------------------ the verification
    def policy(self, name: str) -> DeprecationPolicy:
        assert self.cutover is not None
        if name == "legacy":
            return DeprecationPolicy(self.cutover, self.cutover + FIFTEEN_YEARS, set(), enforce=False)
        return DeprecationPolicy(self.cutover, self.cutover + FIFTEEN_YEARS, set(MITIGATIONS[name]))

    def verify(self, policy_name: str, presented_snapshots: Optional[Sequence[dict]] = None) -> Dict[str, Verdict]:
        pol = self.policy(policy_name)
        pq_pk = self.pinned_pq_key(pol)
        presented = presented_snapshots if presented_snapshots is not None else \
            [s for s in (self.snapshot_vc, getattr(self, "forged_snapshot", None)) if s]
        snap = self.snapshot_digests(pol, pq_pk, presented) if "a" in pol.mitigations else set()
        out: Dict[str, Verdict] = {}
        for it in self.collect():
            if it.kind == "hash":
                out[it.name] = Verdict(it.crypto_ok, "hash comparison, no signature" if it.crypto_ok
                                       else "hash mismatch")
            elif it.kind == "pq":
                out[it.name] = Verdict(it.crypto_ok and pq_pk is not None and h(pq_pk) == self.binding["pqKeyHash"],
                                       "ML-DSA signature under the pinned key" if pq_pk else "no pinned PQ key")
            else:
                v = pol.judge_ecdsa(it.crypto_ok, it.digest, it.anchor_ts, snap)
                if it.name.startswith("ownership[") and pol.deprecated and it.anchor_ts is not None \
                        and it.anchor_ts >= pol.cutover:
                    idx = int(it.name.split("]")[0].split("[")[1])
                    v = Verdict(True, "post-T transfer with ML-DSA co-signature (c)") \
                        if self.pq_transfer_auth_ok(idx, pq_pk) else \
                        Verdict(False, "post-T transfer authorised by secp256k1 only")
                out[it.name] = v
        out["did.controller (who can change the DID after T)"] = Verdict(
            not pol.deprecated, "an Ethereum address (secp256k1); the PQ key has no authority over the registry"
            if pol.deprecated else "secp256k1 controller trusted")
        out["did.pq_key pinned before T"] = Verdict(pq_pk is not None and pq_pk == self.pq.pk,
                                                     "first ML-DSA key in the document, published < T"
                                                     if pq_pk == self.pq.pk else "no trustworthy PQ key")
        return out


# ====================================================================== tables

def table(world: FifteenYearIdentity, policies: Sequence[str] = POLICIES) -> Dict[str, Dict[str, Verdict]]:
    res = {p: world.verify(p) for p in policies}
    rows = list(res[policies[0]].keys())
    return {r: {p: res[p][r] for p in policies} for r in rows}


def markdown(tab: Dict[str, Dict[str, Verdict]], genuine: Dict[str, bool]) -> str:
    cols = list(next(iter(tab.values())).keys())
    lines = ["| item | genuine | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for r, vs in tab.items():
        lines.append(f"| {r} | {'yes' if genuine.get(r, True) else 'FORGED'} | "
                     + " | ".join("ok" if vs[c].ok else "BREAKS" for c in cols) + " |")
    return "\n".join(lines)


def run(rpc_url: str) -> dict:
    w = FifteenYearIdentity(rpc_url).deploy().live().rotate()
    before_attack = table(w)
    w.honest_post_t_transfer()
    w.attack()
    final = table(w)
    genuine = {it.name: it.genuine for it in w.collect()}
    sizes = {"mldsa44_pk_bytes": len(w.pq.pk), "mldsa44_sig_bytes": len(bytes.fromhex(w.binding["sigPQ"][2:])),
             "secp256k1_sig_bytes": 65, "snapshot_items": len(w.snapshot_vc["credentialSubject"]["items"]),
             "snapshot_vc_bytes": len(canonicalize(w.snapshot_vc))}
    return {"cutover_T": w.cutover, "gas": w.gas, "sizes": sizes,
            "attacks": w.attacks, "markdown_before_attack": markdown(before_attack, genuine),
            "markdown_final": markdown(final, genuine),
            "reasons_final": {r: {p: v.reason for p, v in vs.items()} for r, vs in final.items()}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--rpc", default="http://127.0.0.1:8545")
    out = run(ap.parse_args().rpc)
    print(out.pop("markdown_before_attack"))
    print()
    print(out.pop("markdown_final"))
    print(json.dumps(out, indent=2, default=str))
