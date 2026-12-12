"""
WP 5.1 (X7): a minimal, Uptane-SHAPED metadata repository and client (S58, Uptane
Standard 2.1.0). Research scaffolding, not an Uptane implementation.

What is modelled (section numbers of the Standard, checked against the published
text of v2.1.0, 5.4.4.2 - 5.4.4.6):
  * Two repositories, Director and Image, each with the four top-level roles
    root / timestamp / snapshot / targets. Every metadata file is
    {"signed": {...}, "signatures": [{"keyid", "sig"}]}; "signed" carries _type,
    version, expires and the role payload. Keys and k-of-n thresholds per role live
    in Root metadata.
  * Signing: secp256k1 ECDSA (recoverable, RFC 6979 deterministic via coincurve)
    over SHA-256 of canonical JSON (sorted keys, no whitespace). keyid = SHA-256 of
    the compressed public key. Uptane leaves the signing method open.
  * Client full verification (5.4.4.2), per repository, in this order:
      root      (5.4.4.3) chain N -> N+1, each new root signed by a threshold of the
                old AND the new root keys; version must be exactly N+1; not expired.
      timestamp (5.4.4.4) threshold signed; version >= previous; not expired (freeze).
      snapshot  (5.4.4.5) hash, length and version equal the timestamp's entry
                (mix-and-match); threshold signed; version >= previous; per-targets
                version >= previous; no targets file dropped; not expired.
      targets   (5.4.4.6) version equals snapshot's entry (mix-and-match); threshold
                signed; version >= previous; not expired. Director: no delegations,
                no ECU identifier twice.
    Then Director vs Image (5.4.4.2 steps 10-12): same length and hashes, same
    hardwareId and releaseCounter, releaseCounter not below the previous one.
    Then the image (5.4.3.4): length and SHA-256 equal the Director's entry.
  * State is committed only after every check passed (atomic update cycle).

Not modelled: delegations, repository mapping metadata, partial verification
Secondaries, encrypted images, time server, ECU version manifests (the install
report in recall_ota.py plays that part), metadata size limits.

All times are integers (Unix seconds) supplied by the caller: the scenario passes
CHAIN time (latest block timestamp), never the wall clock.
"""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

from coincurve import PrivateKey, PublicKey

SPEC = "uptane-lite/2.1.0"
ROLES = ("root", "timestamp", "snapshot", "targets")


# ====================================================================== primitives

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def sha256(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def signed_hash(md: dict) -> bytes:
    """SHA-256 of the canonical `signed` part: what the role keys signed, independent of the signature set."""
    return sha256(canonical(md["signed"]))


def file_bytes(md: dict) -> bytes:
    return canonical(md)


class Key:
    """A role key (secp256k1)."""

    def __init__(self, secret: bytes):
        self.sk = PrivateKey(secret)
        self.public = self.sk.public_key.format(compressed=True)
        self.keyid = sha256(self.public).hex()

    @classmethod
    def from_label(cls, label: str) -> "Key":
        return cls(sha256(b"uptane-lite-key:" + label.encode()))

    def entry(self) -> dict:
        return {"keytype": "ecdsa-secp256k1", "scheme": "ecdsa-sha2-secp256k1", "keyval": {"public": self.public.hex()}}

    def sign(self, signed: dict) -> dict:
        sig = self.sk.sign_recoverable(sha256(canonical(signed)), hasher=None)
        return {"keyid": self.keyid, "sig": sig.hex()}


def _sig_ok(signed: dict, sig: dict, key_entry: dict) -> bool:
    try:
        pub = PublicKey.from_signature_and_message(bytes.fromhex(sig["sig"]), sha256(canonical(signed)), hasher=None)
        return pub.format(compressed=True).hex() == key_entry["keyval"]["public"]
    except Exception:
        return False


def count_valid(md: dict, keys: Dict[str, dict], keyids: Iterable[str]) -> int:
    """Number of UNIQUE authorised keys with a valid signature on md['signed'] (duplicates count once)."""
    allowed = set(keyids)
    good = set()
    for s in md.get("signatures", []):
        kid = s.get("keyid")
        if kid in allowed and kid not in good and kid in keys and _sig_ok(md["signed"], s, keys[kid]):
            good.add(kid)
    return len(good)


def meets_threshold(md: dict, root_signed: dict, role: str) -> bool:
    r = root_signed["roles"][role]
    return count_valid(md, root_signed["keys"], r["keyids"]) >= r["threshold"]


# ====================================================================== errors

class UptaneError(Exception):
    """A failed check. `code` names the check, `attack` the Uptane attack class it defends against."""

    ATTACK = {
        "signature": "arbitrary_software", "rollback": "rollback", "expired": "freeze",
        "mix_and_match": "mix_and_match", "mismatch": "arbitrary_software", "length": "arbitrary_software", "hash": "arbitrary_software",
        "structure": "malformed",
    }

    def __init__(self, repo: str, role: str, kind: str, detail: str = ""):
        self.repo, self.role, self.kind, self.detail = repo, role, kind, detail
        self.code = f"{role}_{kind}"
        self.attack = self.ATTACK.get(kind, kind)
        super().__init__(f"[{repo}] {self.code} ({self.attack}): {detail}")


# ====================================================================== repository (server side)

@dataclass
class RoleSpec:
    keys: List[Key]
    threshold: int
    signers: Optional[List[Key]] = None   # which keys actually sign (default: all)


class Repository:
    """An Uptane-shaped repository (Director or Image) that publishes signed metadata."""

    def __init__(self, name: str, roles: Dict[str, RoleSpec], expiry_s: Dict[str, int]):
        self.name = name
        self.roles = roles
        self.expiry_s = expiry_s
        self.versions = {r: 0 for r in ROLES}
        self.root: Optional[dict] = None
        self.history: Dict[int, dict] = {}       # root version -> root metadata
        self.current: Dict[str, dict] = {}

    # ---- helpers
    def _sign(self, signed: dict, signers: Iterable[Key]) -> dict:
        return {"signed": signed, "signatures": [k.sign(signed) for k in signers]}

    def _signers(self, role: str) -> List[Key]:
        spec = self.roles[role]
        return spec.signers if spec.signers is not None else spec.keys

    def root_signed_body(self, now: int) -> dict:
        keys, roles = {}, {}
        for role, spec in self.roles.items():
            for k in spec.keys:
                keys[k.keyid] = k.entry()
            roles[role] = {"keyids": sorted(k.keyid for k in spec.keys), "threshold": spec.threshold}
        self.versions["root"] += 1
        return {"_type": "root", "spec_version": SPEC, "repository": self.name, "version": self.versions["root"],
                "expires": now + self.expiry_s["root"], "consistent_snapshot": False, "keys": keys, "roles": roles}

    def publish_root(self, now: int, extra_signers: Iterable[Key] = ()) -> dict:
        """New root version signed by the CURRENT root keys and any previous-root signers passed in."""
        body = self.root_signed_body(now)
        signers = list(self._signers("root")) + [k for k in extra_signers if k not in self._signers("root")]
        self.root = self._sign(body, signers)
        self.history[body["version"]] = self.root
        return self.root

    def rotate_root(self, now: int, new_root_spec: RoleSpec, **role_updates: RoleSpec) -> dict:
        """Root key rotation: N+1 signed by a threshold of the old root keys AND of the new ones."""
        old = self._signers("root")
        self.roles["root"] = new_root_spec
        self.roles.update(role_updates)
        return self.publish_root(now, extra_signers=old)

    def publish(self, targets: Dict[str, dict], now: int, *, delegations: Optional[dict] = None,
                versions: Optional[Dict[str, int]] = None, signers: Optional[Dict[str, List[Key]]] = None,
                expires: Optional[Dict[str, int]] = None) -> Dict[str, dict]:
        """Publish targets -> snapshot -> timestamp. Overrides exist so tests can forge bad metadata."""
        if self.root is None:
            self.publish_root(now)
        versions, signers, expires = versions or {}, signers or {}, expires or {}
        for r in ("targets", "snapshot", "timestamp"):
            self.versions[r] = versions.get(r, self.versions[r] + 1)
        tbody = {"_type": "targets", "spec_version": SPEC, "repository": self.name, "version": self.versions["targets"],
                 "expires": expires.get("targets", now + self.expiry_s["targets"]), "targets": copy.deepcopy(targets)}
        if delegations is not None:
            tbody["delegations"] = delegations
        tmd = self._sign(tbody, signers.get("targets", self._signers("targets")))
        sbody = {"_type": "snapshot", "spec_version": SPEC, "repository": self.name, "version": self.versions["snapshot"],
                 "expires": expires.get("snapshot", now + self.expiry_s["snapshot"]),
                 "meta": {"targets.json": {"version": tbody["version"]}}}
        smd = self._sign(sbody, signers.get("snapshot", self._signers("snapshot")))
        sb = file_bytes(smd)
        tsbody = {"_type": "timestamp", "spec_version": SPEC, "repository": self.name,
                  "version": self.versions["timestamp"],
                  "expires": expires.get("timestamp", now + self.expiry_s["timestamp"]),
                  "meta": {"snapshot.json": {"version": sbody["version"], "length": len(sb),
                                             "hashes": {"sha256": sha256(sb).hex()}}}}
        tsmd = self._sign(tsbody, signers.get("timestamp", self._signers("timestamp")))
        self.current = {"root": self.root, "timestamp": tsmd, "snapshot": smd, "targets": tmd}
        return self.bundle()

    def refresh_timestamp(self, now: int) -> Dict[str, dict]:
        """Re-sign only the timestamp (same snapshot): what a timestamp server does every few hours."""
        ts = copy.deepcopy(self.current["timestamp"]["signed"])
        self.versions["timestamp"] += 1
        ts["version"], ts["expires"] = self.versions["timestamp"], now + self.expiry_s["timestamp"]
        self.current["timestamp"] = self._sign(ts, self._signers("timestamp"))
        return self.bundle()

    def bundle(self) -> Dict[str, dict]:
        """What a client downloads: every root since v1 (for the chain walk) plus the current files."""
        b = copy.deepcopy(self.current)
        b["root_chain"] = [copy.deepcopy(self.history[v]) for v in sorted(self.history)]
        return b


def target_entry(image: bytes, **custom) -> dict:
    return {"length": len(image), "hashes": {"sha256": sha256(image).hex()}, "custom": dict(custom)}


# ====================================================================== client (vehicle side)

@dataclass
class TrustedRepoState:
    root: dict                                     # pinned / latest trusted root metadata
    timestamp: Optional[dict] = None
    snapshot: Optional[dict] = None
    targets: Optional[dict] = None


@dataclass
class VerifiedUpdate:
    director_targets: dict
    image_targets: dict
    image_root: dict
    target_name: str
    entry: dict                                    # Director's entry for this ECU


@dataclass
class UptaneClient:
    """Primary ECU doing full verification. Seeded with the two roots shipped in the vehicle."""
    ecu_id: str
    hardware_id: str
    director: TrustedRepoState
    image: TrustedRepoState
    installed: Dict[str, dict] = field(default_factory=dict)    # ecu_id -> {"name","entry","release_counter"}

    @classmethod
    def provision(cls, ecu_id: str, hardware_id: str, director_root: dict, image_root: dict) -> "UptaneClient":
        return cls(ecu_id, hardware_id, TrustedRepoState(copy.deepcopy(director_root)),
                   TrustedRepoState(copy.deepcopy(image_root)))

    # ---- per-role checks (return the new state, raise UptaneError)
    @staticmethod
    def _check_root(repo: str, trusted: dict, chain: List[dict], now: int) -> dict:
        cur = trusted
        for new in chain:
            nv = new["signed"]["version"]
            if nv <= cur["signed"]["version"]:
                continue                                         # already trusted (or older: ignored, not followed)
            if nv != cur["signed"]["version"] + 1:
                raise UptaneError(repo, "root", "rollback", f"root {nv} after {cur['signed']['version']} (gap)")
            if not meets_threshold(new, cur["signed"], "root"):
                raise UptaneError(repo, "root", "signature", f"root {nv} lacks old-root threshold")
            if not meets_threshold(new, new["signed"], "root"):
                raise UptaneError(repo, "root", "signature", f"root {nv} lacks new-root threshold")
            if new["signed"].get("_type") != "root":
                raise UptaneError(repo, "root", "structure", "_type")
            cur = new
        if now >= cur["signed"]["expires"]:
            raise UptaneError(repo, "root", "expired", f"root expired at {cur['signed']['expires']}, now {now}")
        return cur

    @staticmethod
    def _check_timestamp(repo: str, root: dict, prev: Optional[dict], md: dict, now: int) -> dict:
        s = md["signed"]
        if s.get("_type") != "timestamp":
            raise UptaneError(repo, "timestamp", "structure", "_type")
        if not meets_threshold(md, root["signed"], "timestamp"):
            raise UptaneError(repo, "timestamp", "signature", "below threshold")
        if prev is not None and s["version"] < prev["signed"]["version"]:
            raise UptaneError(repo, "timestamp", "rollback", f"{s['version']} < {prev['signed']['version']}")
        if now >= s["expires"]:
            raise UptaneError(repo, "timestamp", "expired", f"expired at {s['expires']}, now {now}")
        return md

    @staticmethod
    def _check_snapshot(repo: str, root: dict, ts: dict, prev: Optional[dict], md: dict, now: int) -> dict:
        s = md["signed"]
        want = ts["signed"]["meta"]["snapshot.json"]
        b = file_bytes(md)
        if (want.get("version") != s.get("version") or want.get("length") != len(b)
                or want.get("hashes", {}).get("sha256") != sha256(b).hex()):
            raise UptaneError(repo, "snapshot", "mix_and_match", "snapshot does not match the timestamp's hash/length/version")
        if s.get("_type") != "snapshot":
            raise UptaneError(repo, "snapshot", "structure", "_type")
        if not meets_threshold(md, root["signed"], "snapshot"):
            raise UptaneError(repo, "snapshot", "signature", "below threshold")
        if prev is not None:
            p = prev["signed"]
            if s["version"] < p["version"]:
                raise UptaneError(repo, "snapshot", "rollback", f"{s['version']} < {p['version']}")
            for name, meta in p["meta"].items():
                if name not in s["meta"]:
                    raise UptaneError(repo, "snapshot", "rollback", f"{name} dropped")
                if s["meta"][name]["version"] < meta["version"]:
                    raise UptaneError(repo, "snapshot", "rollback", f"{name} {s['meta'][name]['version']} < {meta['version']}")
        if now >= s["expires"]:
            raise UptaneError(repo, "snapshot", "expired", f"expired at {s['expires']}, now {now}")
        return md

    @staticmethod
    def _check_targets(repo: str, root: dict, snap: dict, prev: Optional[dict], md: dict, now: int,
                       director: bool) -> dict:
        s = md["signed"]
        if snap["signed"]["meta"].get("targets.json", {}).get("version") != s.get("version"):
            raise UptaneError(repo, "targets", "mix_and_match",
                              f"targets v{s.get('version')} != snapshot's v{snap['signed']['meta'].get('targets.json')}")
        if s.get("_type") != "targets":
            raise UptaneError(repo, "targets", "structure", "_type")
        if not meets_threshold(md, root["signed"], "targets"):
            raise UptaneError(repo, "targets", "signature", "below threshold")
        if prev is not None and s["version"] < prev["signed"]["version"]:
            raise UptaneError(repo, "targets", "rollback", f"{s['version']} < {prev['signed']['version']}")
        if now >= s["expires"]:
            raise UptaneError(repo, "targets", "expired", f"expired at {s['expires']}, now {now}")
        if director:
            if s.get("delegations"):
                raise UptaneError(repo, "targets", "structure", "Director targets must not delegate")
            ecus = [t.get("custom", {}).get("ecuIdentifier") for t in s["targets"].values()]
            if len(ecus) != len(set(ecus)):
                raise UptaneError(repo, "targets", "structure", "an ECU identifier appears twice")
        return md

    def _verify_repo(self, repo: str, st: TrustedRepoState, bundle: dict, now: int, director: bool) -> TrustedRepoState:
        root = self._check_root(repo, st.root, bundle.get("root_chain", []), now)
        ts = self._check_timestamp(repo, root, st.timestamp, bundle["timestamp"], now)
        snap = self._check_snapshot(repo, root, ts, st.snapshot, bundle["snapshot"], now)
        tg = self._check_targets(repo, root, snap, st.targets, bundle["targets"], now, director)
        return TrustedRepoState(root, ts, snap, tg)

    # ---- full verification + image
    def verify_update(self, director_bundle: dict, image_bundle: dict, now: int) -> Tuple[VerifiedUpdate, TrustedRepoState, TrustedRepoState]:
        """Metadata only (5.4.4.2). Returns the update and the NEW states; nothing is committed here."""
        d = self._verify_repo("director", self.director, director_bundle, now, director=True)
        i = self._verify_repo("image", self.image, image_bundle, now, director=False)
        mine = [(n, t) for n, t in d.targets["signed"]["targets"].items()
                if t.get("custom", {}).get("ecuIdentifier") == self.ecu_id]
        if not mine:
            raise UptaneError("director", "targets", "structure", f"no target for ECU {self.ecu_id}")
        name, de = mine[0]
        ie = i.targets["signed"]["targets"].get(name)
        if ie is None:
            raise UptaneError("image", "targets", "mismatch", f"{name} not in the Image repository")
        if ie["length"] != de["length"] or ie["hashes"] != de["hashes"]:
            raise UptaneError("image", "targets", "mismatch", f"{name}: Director and Image length/hashes differ")
        for k in ("hardwareId", "releaseCounter"):
            if de.get("custom", {}).get(k) != ie.get("custom", {}).get(k):
                raise UptaneError("image", "targets", "mismatch", f"{name}: custom {k} differs")
        if de["custom"].get("hardwareId") != self.hardware_id:
            raise UptaneError("director", "targets", "mismatch", f"hardwareId {de['custom'].get('hardwareId')} != {self.hardware_id}")
        prev = self.installed.get(self.ecu_id)
        if prev is not None and de["custom"].get("releaseCounter", 0) < prev["release_counter"]:
            raise UptaneError("director", "targets", "rollback",
                              f"releaseCounter {de['custom'].get('releaseCounter')} < installed {prev['release_counter']}")
        return VerifiedUpdate(d.targets, i.targets, i.root, name, de), d, i

    @staticmethod
    def verify_image(upd: VerifiedUpdate, image: bytes) -> None:
        """5.4.3.4: length and every listed hash must match the Director's entry."""
        e = upd.entry
        if len(image) != e["length"]:
            raise UptaneError("director", "image", "length", f"length {len(image)} != {e['length']}")
        if sha256(image).hex() != e["hashes"]["sha256"]:
            raise UptaneError("director", "image", "hash", "sha256 mismatch")

    def commit(self, upd: VerifiedUpdate, d: TrustedRepoState, i: TrustedRepoState) -> None:
        self.director, self.image = d, i
        self.installed[self.ecu_id] = {"name": upd.target_name, "entry": upd.entry,
                                       "release_counter": upd.entry["custom"].get("releaseCounter", 0)}
