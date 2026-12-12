#!/usr/bin/env python3
"""
Scenario X7: recall -> OTA chain of custody (docs/research-expansion/IDEAS.md §X7, WP 5.1).

  1. A regulator issues a SafetyRecall VC (registered schema) to the OEM's DID. Extra
     open-world claims scope it: affectedVinRoot (Merkle root over the affected VINs),
     affectedCount and remedyHardwareId.
  2. The OEM publishes Uptane-shaped metadata (cv2x-testbed/ota/uptane_lite.py): an
     Image repository (offline root 2-of-3, targets 2-of-3, online snapshot and
     timestamp) and a Director repository (per-vehicle targets). It anchors, once per
     release, the hash of the Image repository's signed Targets metadata and Root
     metadata on CVINFirmwareAnchor.
  3. Each vehicle, before installing, checks in this order: the recall VC (signature,
     trusted regulator, recall id, its VIN in affectedVinRoot), Uptane full
     verification (root chain, timestamp, snapshot, targets, Director = Image), the
     on-chain anchor, then the image length and hash. It "installs", signs an install
     report with its ECU key (the role of an Uptane ECU version report), and the owner
     records a MOBI MODIFICATION event carrying the firmware hash.
  4. The OEM puts every install record of the fleet into one Merkle tree and anchors
     the root once on CVINAnchorLog (WP 4.2, P15).
  5. For UN R156 type approval, the OEM presents a VP to the authority (challenge +
     domain = the authority's DID): the recall VC plus an R156UpdateEvidence VC with
     the anchored release, the fleet root and k sampled install records, each with
     its fleet inclusion proof and its VIN inclusion proof.

All time logic uses chain time (block timestamps). Fleets larger than the on-chain demo
vehicles are SYNTHETIC: install reports are generated and signed with derived keys.

    (cd 1_blockchain-identity && npx hardhat compile && npx hardhat node --port 8548 &)
    python3 cv2x-testbed/scenarios/recall_ota.py --rpc http://127.0.0.1:8548
"""

from __future__ import annotations

import argparse
import copy
import json
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from coincurve import PrivateKey, PublicKey
from eth_account import Account
from eth_utils import keccak, to_checksum_address
from web3 import Web3

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "cv2x-testbed", ROOT / "2_w3c-ssi-layer" / "verifiable-credentials",
           ROOT / "2_w3c-ssi-layer" / "mobi-vid", ROOT / "2_w3c-ssi-layer" / "did-resolution"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from anchoring.anchor_client import AnchorLogClient  # noqa: E402
from anchoring.merkle import MerkleTree, proof_bytes, record_digest, verify  # noqa: E402
from ota.firmware_anchor import FirmwareAnchorClient  # noqa: E402
from ota.uptane_lite import (Key, Repository, RoleSpec, UptaneClient, UptaneError, canonical,  # noqa: E402
                             sha256, signed_hash, target_entry)
from vc_issuer import CredentialIssuer  # noqa: E402
from vc_holder import HolderWallet  # noqa: E402
from vc_schemas import CredentialSchema, PropertySpec  # noqa: E402
from vc_verifier import CredentialVerifier, NonceStore, TrustedIssuerRegistry  # noqa: E402
from mobi_vid_registry import EventType, IssuerRole, MOBIVIDRegistryClient  # noqa: E402
from birth_certificate import BirthCertificateIssuer  # noqa: E402
from lifecycle_events import LifecycleEventRecorder  # noqa: E402

DEPLOYER_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"  # Hardhat #0 (public)

HARDWARE = "hw:brake-ecu-v2"
RECALL_ID = "RC-2026-X7-0001"
DAY = 86_400
EXPIRY = {"root": 365 * DAY, "targets": 90 * DAY, "snapshot": 7 * DAY, "timestamp": DAY}
REPORT_TYPES = ["bytes32", "bytes32", "bytes32", "bytes32", "uint64", "uint64", "address"]
REPORT_FIELDS = ["vinHash", "releaseId", "firmwareHash", "targetsHash", "releaseCounter", "installTime", "ecu"]
EVIDENCE_TYPE = "R156UpdateEvidence"
SAMPLE_K = 3

# Scenario-local schema; not added to the core schema registry. Keyword arguments only.
EVIDENCE_SCHEMA = CredentialSchema(
    schema_id="cvin:x7:R156UpdateEvidence", credential_type=EVIDENCE_TYPE,
    description="OEM evidence for UN R156: anchored release, anchored fleet install root, sampled install records.",
    properties=[
        PropertySpec("recallId", (str,), True),
        PropertySpec("recallCredentialId", (str,), True),
        PropertySpec("releaseId", (str,), True, lambda v: v.startswith("0x") and len(v) == 66),
        PropertySpec("targetsHash", (str,), True, lambda v: v.startswith("0x") and len(v) == 66),
        PropertySpec("rootHash", (str,), True, lambda v: v.startswith("0x") and len(v) == 66),
        PropertySpec("targetsVersion", (int,), True, lambda v: v > 0),
        PropertySpec("firmwareAnchor", (str,), True),
        PropertySpec("anchorLog", (str,), True),
        PropertySpec("anchorer", (str,), True),
        PropertySpec("fleetMinute", (int,), True, lambda v: v > 0),
        PropertySpec("fleetRoot", (str,), True, lambda v: v.startswith("0x") and len(v) == 66),
        PropertySpec("fleetSize", (int,), True, lambda v: v > 0),
        PropertySpec("samples", (list,), True),
    ],
)


def hx(b: bytes) -> str:
    return "0x" + bytes(b).hex()


def unhx(s: str) -> bytes:
    return bytes.fromhex(s[2:] if s.startswith("0x") else s)


def b32(label: str) -> bytes:
    return keccak(text=label)


def vin_record(vin: str) -> bytes:
    return keccak(text="vin:" + vin)


def synthetic_vins(n: int, offset: int = 0) -> List[str]:
    return [f"1HGCM826{i + offset:09d}" for i in range(n)]   # 17 chars, ISO 3779 alphabet


# ====================================================================== install reports

class EcuKey:
    """The ECU's install-report key (secp256k1); address = Ethereum address of the key."""

    def __init__(self, label: str):
        self.sk = PrivateKey(sha256(b"x7-ecu:" + label.encode()))
        self.address = to_checksum_address(keccak(self.sk.public_key.format(compressed=False)[1:])[-20:])

    def sign(self, digest: bytes) -> bytes:
        return self.sk.sign_recoverable(digest, hasher=None)


def recover_address(digest: bytes, sig: bytes) -> Optional[str]:
    try:
        pub = PublicKey.from_signature_and_message(sig, digest, hasher=None)
        return to_checksum_address(keccak(pub.format(compressed=False)[1:])[-20:])
    except Exception:
        return None


def report_digest(r: dict) -> bytes:
    return record_digest(REPORT_TYPES, [r[k] for k in REPORT_FIELDS])


def fleet_record(r: dict, sig: bytes) -> bytes:
    return record_digest(["bytes32", "bytes"], [report_digest(r), sig])


def make_report(vin: str, ecu: EcuKey, release_id: bytes, firmware_hash: bytes, targets_hash: bytes,
                counter: int, t: int) -> dict:
    r = {"vinHash": vin_record(vin), "releaseId": release_id, "firmwareHash": firmware_hash,
         "targetsHash": targets_hash, "releaseCounter": counter, "installTime": t, "ecu": ecu.address}
    return {"report": r, "sig": ecu.sign(report_digest(r)), "vin": vin}


def report_json(r: dict) -> dict:
    return {k: (hx(v) if isinstance(v, bytes) else v) for k, v in r.items()}


def report_from_json(d: dict) -> dict:
    out = {}
    for k in REPORT_FIELDS:
        v = d[k]
        out[k] = unhx(v) if k in ("vinHash", "releaseId", "firmwareHash", "targetsHash") else (
            to_checksum_address(v) if k == "ecu" else int(v))
    return out


# ====================================================================== parties

@dataclass
class Release:
    release_id: bytes
    hardware_id: bytes
    counter: int
    image: bytes
    image_bundle: dict
    targets_hash: bytes
    root_hash: bytes
    targets_version: int
    name: str
    anchor_gas: Optional[int] = None


@dataclass
class InstallResult:
    ok: bool
    reason: str = ""
    detail: str = ""
    report: Optional[dict] = None
    mobi_event: Optional[dict] = None
    stage_ms: Dict[str, float] = field(default_factory=dict)


class Vehicle:
    def __init__(self, world: "RecallOTA", name: str, vin: str):
        self.world, self.name, self.vin = world, name, vin
        self.ident, self.owner = world._key(f"{name}-vid"), world._key(f"{name}-owner")
        self.ecu = EcuKey(f"{world.seed}-{name}")
        self.ecu_id = f"ECU-{vin}"
        self.client = UptaneClient.provision(self.ecu_id, HARDWARE, world.director.root, world.image_repo.root)
        self.recorder: Optional[LifecycleEventRecorder] = None
        self.installed_image: Optional[bytes] = None
        self.regulators = TrustedIssuerRegistry()
        self.regulators.register(world.regulator.issuer_did, world.regulator.address)

    def check_recall(self, recall_vc: dict, vin_proof: Sequence[bytes]) -> Optional[str]:
        w = self.world
        v = CredentialVerifier(revocation_registry=[w.regulator.revocation_registry, w.rogue.revocation_registry],
                               trusted_issuers=self.regulators)
        if not self.regulators.is_trusted(recall_vc.get("issuer", "")):
            return "recall_untrusted"
        if not v.verify_credential(recall_vc).valid:
            return "recall_invalid"
        if "SafetyRecall" not in recall_vc.get("type", []):
            return "recall_invalid"
        c = recall_vc["credentialSubject"]
        if c.get("remedyHardwareId") != HARDWARE:
            return "recall_scope"
        if not verify(list(vin_proof), unhx(c["affectedVinRoot"]), vin_record(self.vin)):
            return "vin_not_in_recall"
        return None

    def ota_update(self, recall_vc: dict, vin_proof: Sequence[bytes], director_bundle: dict, image_bundle: dict,
                   image: bytes, record_mobi: bool = True, odometer_km: int = 41_000) -> InstallResult:
        """Every check computes its outcome; the first failure is the reason. Nothing is committed on failure."""
        w, st = self.world, {}
        now = w.now()
        t0 = time.perf_counter()
        bad = self.check_recall(recall_vc, vin_proof)
        st["recall_vc"] = (time.perf_counter() - t0) * 1000
        if bad:
            return InstallResult(False, bad, stage_ms=st)
        t0 = time.perf_counter()
        try:
            upd, d_state, i_state = self.client.verify_update(director_bundle, image_bundle, now)
        except UptaneError as e:
            return InstallResult(False, e.code, f"{e.attack}: {e.detail}", stage_ms=st)
        st["uptane"] = (time.perf_counter() - t0) * 1000
        custom = upd.entry["custom"]
        if custom.get("recallId") != recall_vc["credentialSubject"]["recallId"]:
            return InstallResult(False, "recall_mismatch", custom.get("recallId", ""), stage_ms=st)
        t0 = time.perf_counter()
        rid, th, rh = unhx(custom["releaseId"]), signed_hash(upd.image_targets), signed_hash(upd.image_root)
        anchored = w.firmware.is_anchored(rid, th, rh, upd.image_targets["signed"]["version"])
        st["anchor"] = (time.perf_counter() - t0) * 1000
        if not anchored:
            return InstallResult(False, "unanchored", hx(rid), stage_ms=st)
        t0 = time.perf_counter()
        try:
            UptaneClient.verify_image(upd, image)
        except UptaneError as e:
            return InstallResult(False, e.code, e.detail, stage_ms=st)
        st["image"] = (time.perf_counter() - t0) * 1000
        # ---- install (simulated) + commit Uptane state
        self.client.commit(upd, d_state, i_state)
        self.installed_image = image
        fw = sha256(image)
        rep = make_report(self.vin, self.ecu, rid, fw, th, custom["releaseCounter"], now)
        ev = None
        if record_mobi:
            claims = {"vin": self.vin, "change": "OTA firmware install", "recallId": custom["recallId"],
                      "releaseId": hx(rid), "firmwareHash": hx(fw), "targetsHash": hx(th),
                      "hardwareId": HARDWARE, "releaseCounter": custom["releaseCounter"], "ecu": self.ecu.address,
                      "installReportDigest": hx(report_digest(rep["report"])), "installReportSig": hx(rep["sig"])}
            ev = self.recorder.record_event(self.ident.address, EventType.MODIFICATION, odometer_km, claims)
        return InstallResult(True, report=rep, mobi_event=ev, stage_ms=st)


@dataclass
class Verdict:
    ok: bool
    reason: str = ""
    detail: str = ""
    checked: int = 0


class TypeApprovalAuthority:
    """UN R156 verifier. Trusts the regulator for recalls and reads anchors from chain."""

    def __init__(self, world: "RecallOTA", name: str):
        self.world, self.name = world, name
        self.acct = world._key(f"taa-{name}")
        self.did = f"did:ethr:{hex(world.w3.eth.chain_id)}:{self.acct.address}"
        self.nonces = NonceStore(ttl_s=10 ** 9)
        self.trusted = TrustedIssuerRegistry()
        self.trusted.register(world.regulator.issuer_did, world.regulator.address)
        self.trusted.register(world.oem_issuer.issuer_did, world.oem_issuer.address)
        self.regulator_dids = {world.regulator.issuer_did}

    def challenge(self) -> str:
        return self.nonces.issue()

    def verify_evidence(self, vp: dict, challenge: str) -> Verdict:
        w = self.world
        v = CredentialVerifier(nonce_store=self.nonces, trusted_issuers=self.trusted,
                               revocation_registry=[w.regulator.revocation_registry, w.oem_issuer.revocation_registry,
                                                    w.rogue.revocation_registry])
        ok, report = v.verify_presentation(vp, challenge, self.did)
        if not ok:
            return Verdict(False, "vp_invalid", json.dumps(report, default=str)[:300])
        creds = vp["verifiableCredential"]
        recall = next((c for c in creds if "SafetyRecall" in c["type"]), None)
        ev = next((c for c in creds if EVIDENCE_TYPE in c["type"]), None)
        if recall is None or ev is None:
            return Verdict(False, "incomplete")
        if recall["issuer"] not in self.regulator_dids:
            return Verdict(False, "recall_untrusted", recall["issuer"])
        if ev["issuer"] != vp["holder"]:
            return Verdict(False, "evidence_not_holder")
        c, rc = ev["credentialSubject"], recall["credentialSubject"]
        ok, errs = EVIDENCE_SCHEMA.validate({k: v for k, v in c.items() if k != "id"})
        if not ok:
            return Verdict(False, "evidence_schema", "; ".join(errs))
        if c["recallId"] != rc["recallId"] or c["recallCredentialId"] != recall["id"]:
            return Verdict(False, "recall_mismatch")
        rid, th, rh = unhx(c["releaseId"]), unhx(c["targetsHash"]), unhx(c["rootHash"])
        if to_checksum_address(c["firmwareAnchor"]) != w.firmware.address or \
                to_checksum_address(c["anchorLog"]) != w.log.address:
            return Verdict(False, "wrong_contract")
        if not w.firmware.is_anchored(rid, th, rh, c["targetsVersion"]):
            return Verdict(False, "release_unanchored")
        anchorer = to_checksum_address(c["anchorer"])
        if w.firmware.release_of(rid)["publisher"] != anchorer:
            return Verdict(False, "anchorer_not_publisher")
        root = w.log.root_of(anchorer, c["fleetMinute"])
        if root != unhx(c["fleetRoot"]):
            return Verdict(False, "fleet_root_unanchored")
        vin_root = unhx(rc["affectedVinRoot"])
        if not c["samples"]:
            return Verdict(False, "no_samples")
        for s in c["samples"]:
            r = report_from_json(s["report"])
            sig = unhx(s["sig"])
            if recover_address(report_digest(r), sig) != r["ecu"]:
                return Verdict(False, "report_signature")
            if r["releaseId"] != rid or r["targetsHash"] != th:
                return Verdict(False, "report_release_mismatch")
            if not verify([unhx(p) for p in s["fleetProof"]], root, fleet_record(r, sig)):
                return Verdict(False, "sample_not_in_fleet")
            if not verify([unhx(p) for p in s["vinProof"]], vin_root, r["vinHash"]):
                return Verdict(False, "sample_not_in_recall")
        return Verdict(True, checked=len(c["samples"]))


# ====================================================================== world

class RecallOTA:
    def __init__(self, rpc_url: str, seed: int = 7):
        self.rpc = rpc_url
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 120}))
        self.seed = seed
        self.deployer = Account.from_key(DEPLOYER_KEY)
        self.vehicles: Dict[str, Vehicle] = {}
        self.releases: Dict[int, Release] = {}

    # ---------------------------------------------------------------- chain helpers
    def now(self) -> int:
        return self.w3.eth.get_block("latest")["timestamp"]

    def advance(self, seconds: int) -> None:
        self.w3.provider.make_request("evm_setNextBlockTimestamp", [self.now() + seconds])
        self.w3.provider.make_request("evm_mine", [])

    def _key(self, label: str):
        return Account.from_key("0x" + keccak(f"x7-{self.seed}-{label}".encode()).hex())

    def _fund(self, *accts) -> None:
        for a in accts:
            tx = {"to": a.address, "value": 10 ** 19, "gas": 21_000, "gasPrice": self.w3.eth.gas_price,
                  "nonce": self.w3.eth.get_transaction_count(self.deployer.address), "chainId": self.w3.eth.chain_id}
            signed = self.deployer.sign_transaction(tx)
            raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
            self.w3.eth.wait_for_transaction_receipt(self.w3.eth.send_raw_transaction(raw))

    def _issuer(self, label: str) -> CredentialIssuer:
        a = self._key(label)
        return CredentialIssuer(f"did:ethr:{hex(self.w3.eth.chain_id)}:{a.address}", a.key.hex())

    # ---------------------------------------------------------------- setup
    def deploy(self) -> "RecallOTA":
        self.oem = self._key("oem")
        self._fund(self.oem)
        self.firmware = FirmwareAnchorClient.deploy(self.w3, self.deployer)    # governor: e.g. the type-approval body
        self.firmware.set_publisher(self.deployer, self.oem.address, True)
        self.log = AnchorLogClient.deploy(self.w3, self.deployer)
        self.log.set_anchorer(self.deployer, self.oem.address, True)
        self.mobi = MOBIVIDRegistryClient(rpc_url=self.rpc)
        self.mobi.deploy(self.deployer)
        self.mobi.authorize_manufacturer(self.deployer, self.oem.address)
        self.birth = BirthCertificateIssuer(self.mobi, self.oem, "Synthetic OEM")
        self.regulator = self._issuer("regulator")
        self.rogue = self._issuer("rogue-regulator")
        self.oem_issuer = CredentialIssuer(f"did:ethr:{hex(self.w3.eth.chain_id)}:{self.oem.address}", self.oem.key.hex())
        self.oem_wallet = HolderWallet(self.oem_issuer.issuer_did, self.oem.key.hex())
        # Uptane keys: Image repo root 2-of-3 and targets 2-of-3 (offline), snapshot/timestamp 1-of-1 (online)
        K = lambda l: Key.from_label(f"{self.seed}-{l}")  # noqa: E731
        self.keys = {r: [K(f"img-{r}-{i}") for i in range(3 if r in ("root", "targets") else 1)]
                     for r in ("root", "targets", "snapshot", "timestamp")}
        self.image_repo = Repository("image", {
            "root": RoleSpec(self.keys["root"], 2), "targets": RoleSpec(self.keys["targets"], 2, self.keys["targets"][:2]),
            "snapshot": RoleSpec(self.keys["snapshot"], 1), "timestamp": RoleSpec(self.keys["timestamp"], 1)}, EXPIRY)
        self.dkeys = {r: [K(f"dir-{r}-{i}") for i in range(3 if r == "root" else 1)]
                      for r in ("root", "targets", "snapshot", "timestamp")}
        self.director = Repository("director", {
            "root": RoleSpec(self.dkeys["root"], 2), "targets": RoleSpec(self.dkeys["targets"], 1),
            "snapshot": RoleSpec(self.dkeys["snapshot"], 1), "timestamp": RoleSpec(self.dkeys["timestamp"], 1)}, EXPIRY)
        now = self.now()
        self.image_repo.publish_root(now)
        self.director.publish_root(now)
        return self

    def add_vehicle(self, name: str, vin: str) -> Vehicle:
        v = Vehicle(self, name, vin)
        self._fund(v.owner)
        self.birth.issue_birth_certificate(v.ident.address, vin, "TOYOTA", "Corolla", 2024, "2023-10-01",
                                           first_owner=v.owner.address, anchor_attributes=False)
        self.mobi.authorize_issuer(self.deployer, v.owner.address, IssuerRole.OWNER)
        v.recorder = LifecycleEventRecorder(self.mobi, v.owner, f"owner-{name}")
        self.vehicles[name] = v
        return v

    # ---------------------------------------------------------------- regulator
    def issue_recall(self, vins: Sequence[str], issuer: Optional[CredentialIssuer] = None,
                     recall_id: str = RECALL_ID) -> dict:
        issuer = issuer or self.regulator
        self.vin_tree = MerkleTree([vin_record(x) for x in vins])
        self.vin_index = {x: i for i, x in enumerate(vins)}
        claims = {"vin": vins[0], "recallId": recall_id, "issuingAuthorityDid": issuer.issuer_did,
                  "component": "brake control ECU firmware", "severity": "high",
                  "description": "Brake ECU firmware fault; remedy by OTA (synthetic, X7)",
                  "remedyDeadline": "2027-06-30",
                  "affectedVinRoot": hx(self.vin_tree.root), "affectedCount": len(vins), "remedyHardwareId": HARDWARE}
        env = issuer.issue_credential("SafetyRecall", self.oem_issuer.issuer_did, claims, validity_days=365)
        return env["verifiableCredential"]

    def vin_proof(self, vin: str) -> List[bytes]:
        return self.vin_tree.proof(self.vin_index[vin])

    # ---------------------------------------------------------------- OEM: Image repository + anchor
    def release(self, counter: int, image: Optional[bytes] = None, anchor: bool = True,
                recall_id: str = RECALL_ID) -> Release:
        image = image or (b"BRAKE-ECU-FW" + counter.to_bytes(4, "big") + bytes(range(256)) * 64)
        name = f"brake-ecu-{counter}.bin"
        rid = b32(f"{recall_id}|{HARDWARE}|{counter}")
        targets = {name: target_entry(image, hardwareId=HARDWARE, releaseCounter=counter,
                                      recallId=recall_id, releaseId=hx(rid))}
        b = self.image_repo.publish(targets, self.now())
        rel = Release(rid, b32(HARDWARE), counter, image, b, signed_hash(b["targets"]), signed_hash(b["root"]),
                      b["targets"]["signed"]["version"], name)
        if anchor:
            rel.anchor_gas = self.firmware.anchor_release(self.oem, rid, rel.hardware_id, rel.targets_hash,
                                                          rel.root_hash, rel.targets_version).gasUsed
        self.releases[counter] = rel
        return rel

    def director_for(self, v: Vehicle, rel: Release, image: Optional[bytes] = None, **kw) -> dict:
        image = image or rel.image
        targets = {rel.name: target_entry(image, hardwareId=HARDWARE, releaseCounter=rel.counter,
                                          recallId=RECALL_ID, releaseId=hx(rel.release_id), ecuIdentifier=v.ecu_id)}
        return self.director.publish(targets, self.now(), **kw)

    def update(self, v: Vehicle, recall_vc: dict, rel: Release, **kw) -> InstallResult:
        return v.ota_update(recall_vc, self.vin_proof(v.vin), self.director_for(v, rel),
                            self.image_repo.bundle(), rel.image, **kw)

    # ---------------------------------------------------------------- fleet + evidence
    def anchor_fleet(self, records: Sequence[dict]) -> dict:
        """One Merkle root over every install record; anchored once in the minute that just closed."""
        self.advance(61)
        tree = MerkleTree([fleet_record(r["report"], r["sig"]) for r in records])
        minute = self.now() // 60 - 1
        rc = self.log.anchor(self.oem, tree.root, minute, len(tree))
        return {"tree": tree, "minute": minute, "gas": rc.gasUsed, "records": list(records)}

    def evidence_vp(self, recall_vc: dict, rel: Release, fleet: dict, authority: TypeApprovalAuthority,
                    challenge: str, sample_idx: Sequence[int], *, domain: Optional[str] = None,
                    samples_override: Optional[List[dict]] = None) -> dict:
        tree, recs = fleet["tree"], fleet["records"]
        samples = samples_override if samples_override is not None else [
            {"report": report_json(recs[i]["report"]), "sig": hx(recs[i]["sig"]),
             "fleetProof": [hx(p) for p in tree.proof(i)],
             "vinProof": [hx(p) for p in self.vin_proof(recs[i]["vin"])]} for i in sample_idx]
        claims = {"recallId": recall_vc["credentialSubject"]["recallId"], "recallCredentialId": recall_vc["id"],
                  "releaseId": hx(rel.release_id), "targetsHash": hx(rel.targets_hash), "rootHash": hx(rel.root_hash),
                  "targetsVersion": rel.targets_version, "firmwareAnchor": self.firmware.address,
                  "anchorLog": self.log.address, "anchorer": self.oem.address, "fleetMinute": fleet["minute"],
                  "fleetRoot": hx(tree.root), "fleetSize": len(tree), "samples": samples}
        ok, errs = EVIDENCE_SCHEMA.validate(claims)
        if not ok and samples_override is None:
            raise ValueError("; ".join(errs))
        env = self.oem_issuer.issue_credential(EVIDENCE_TYPE, self.oem_issuer.issuer_did, claims,
                                               validity_days=365, enforce_schema=False)
        rid = self.oem_wallet.store_credential({"verifiableCredential": recall_vc, "disclosures": None})
        eid = self.oem_wallet.store_credential(env)
        return self.oem_wallet.create_presentation([rid, eid], challenge, domain or authority.did)

    def synthetic_fleet(self, rel: Release, vins: Sequence[str], t0: int) -> List[dict]:
        """SYNTHETIC install reports for vehicles not simulated on chain (derived ECU keys)."""
        fw = sha256(rel.image)
        return [make_report(vin, EcuKey(f"{self.seed}-fleet-{vin}"), rel.release_id, fw, rel.targets_hash,
                            rel.counter, t0 + i) for i, vin in enumerate(vins)]


# ====================================================================== run

DEMO_VINS = ["2T1BURHE0JC007001", "2T1BURHE0JC007002", "2T1BURHE0JC007003"]


def build(rpc_url: str, seed: int = 7, extra_vins: int = 8) -> RecallOTA:
    """Recall for 3 on-chain demo vehicles + `extra_vins` synthetic ones; release 2 anchored."""
    w = RecallOTA(rpc_url, seed).deploy()
    vins = DEMO_VINS + synthetic_vins(extra_vins)
    w.recall_vc = w.issue_recall(vins)
    for i, vin in enumerate(DEMO_VINS):
        w.add_vehicle(f"V{i}", vin)
    w.release(1)
    w.release(2)
    w.all_vins = vins
    return w


def vp_size(vp: dict) -> int:
    return len(canonical(vp))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rpc", default="http://127.0.0.1:8548")
    ap.add_argument("--n", type=int, default=20, help="repetitions for verify timings")
    ap.add_argument("--fleets", default="10,100,1000,10000")
    args = ap.parse_args()
    w = build(args.rpc)
    rel = w.releases[2]
    out: dict = {"release_anchor_gas": {str(c): r.anchor_gas for c, r in w.releases.items()}}

    # honest on-chain installs for the demo vehicles
    installs = []
    for v in w.vehicles.values():
        r = w.update(v, w.recall_vc, rel)
        assert r.ok, r.reason
        installs.append(r)
    out["demo_installs"] = {"ok": [r.ok for r in installs],
                            "mobi_modification_gas": [r.mobi_event["gasUsed"] for r in installs]}

    # per-vehicle verify ms (fresh Uptane state each run; on-chain anchor read included)
    v0 = w.vehicles["V0"]
    dbundle, ibundle = w.director_for(v0, rel), w.image_repo.bundle()
    ms, stages = [], {}
    for _ in range(args.n):
        v0.client = UptaneClient.provision(v0.ecu_id, HARDWARE, w.director.history[1], w.image_repo.history[1])
        t0 = time.perf_counter()
        r = v0.ota_update(w.recall_vc, w.vin_proof(v0.vin), dbundle, ibundle, rel.image, record_mobi=False)
        ms.append((time.perf_counter() - t0) * 1000)
        assert r.ok, r.reason
        for k, x in r.stage_ms.items():
            stages.setdefault(k, []).append(x)
    out["vehicle_verify_ms"] = {"n": len(ms), "median": statistics.median(ms), "min": min(ms), "max": max(ms),
                                "stage_median_ms": {k: statistics.median(x) for k, x in stages.items()}}

    # evidence pack size vs fleet size
    taa = TypeApprovalAuthority(w, "taa")
    rows = []
    for n in [int(x) for x in args.fleets.split(",")]:
        vins = DEMO_VINS + synthetic_vins(n - len(DEMO_VINS), offset=100_000)
        recall = w.issue_recall(vins)
        recs = [i.report for i in installs] + w.synthetic_fleet(rel, vins[len(DEMO_VINS):], w.now())
        t_tree = time.perf_counter()
        fleet = w.anchor_fleet(recs)
        tree_s = time.perf_counter() - t_tree
        idx = [0, n // 2, n - 1][:SAMPLE_K]
        size0 = vp_size(w.evidence_vp(recall, rel, fleet, taa, taa.challenge(), []))
        vms = []
        for _ in range(max(3, args.n // 2)):
            ch = taa.challenge()
            vp = w.evidence_vp(recall, rel, fleet, taa, ch, idx)
            t0 = time.perf_counter()
            vd = taa.verify_evidence(vp, ch)
            vms.append((time.perf_counter() - t0) * 1000)
            assert vd.ok, (vd.reason, vd.detail)
        sizek = vp_size(vp)
        rows.append({"N": n, "fleet_anchor_gas": fleet["gas"], "tree_build_and_anchor_s": round(tree_s, 3),
                     "fleet_proof_elems": len(fleet["tree"].proof(0)),
                     "vin_proof_elems": len(w.vin_proof(vins[0])),
                     "proof_bytes_per_sample": proof_bytes(fleet["tree"].proof(0)) + proof_bytes(w.vin_proof(vins[0])),
                     "vp_bytes_k0": size0, f"vp_bytes_k{SAMPLE_K}": sizek,
                     "bytes_per_sample": (sizek - size0) / SAMPLE_K,
                     "verify_ms_median": statistics.median(vms), "verify_ms_n": len(vms)})
    out["evidence_vs_fleet"] = rows
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
