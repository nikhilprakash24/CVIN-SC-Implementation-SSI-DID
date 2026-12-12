"""
Scenario X7 (WP 5.1): recall -> OTA chain of custody. A regulator's SafetyRecall VC,
Uptane-shaped metadata (cv2x-testbed/ota/uptane_lite.py), a per-release anchor on
CVINFirmwareAnchor, a MOBI MODIFICATION event per install, one anchored Merkle root
over the fleet's install records (CVINAnchorLog), and a UN R156 evidence VP.

Every attack must be rejected with a computed reason. Fleets beyond the on-chain demo
vehicles are SYNTHETIC; no network calls beyond the local Hardhat node. Tests run in
file order: the ones that publish or revoke a release come last.
"""

import copy
import math
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scenarios'))

from recall_ota import (DEMO_VINS, HARDWARE, SAMPLE_K, EcuKey, MerkleTree, TypeApprovalAuthority,  # noqa: E402
                        build, fleet_record, hx, make_report, report_json, synthetic_vins, unhx, vp_size)
from ota.uptane_lite import (Key, Repository, RoleSpec, UptaneClient, UptaneError, file_bytes,  # noqa: E402
                             sha256, signed_hash, target_entry)
from mobi_vid_registry import EventType  # noqa: E402


@pytest.fixture(scope='module')
def world(rpc_url):
    w = build(rpc_url)
    w.installs, w.dir_bundles = {}, {}
    return w


def _fresh(w, name, i):
    """A new on-chain vehicle whose VIN is in the recall (synthetic VIN i of the recall list)."""
    return w.add_vehicle(name, w.all_vins[len(DEMO_VINS) + i])


def _forge(bundle, keys, *, targets_body=None, targets_signers, snapshot_key, timestamp_key):
    """Re-sign a bundle as an attacker holding the given keys; snapshot/timestamp are made consistent."""
    b = copy.deepcopy(bundle)
    tb = targets_body or b["targets"]["signed"]
    b["targets"] = {"signed": tb, "signatures": [k.sign(tb) for k in targets_signers]}
    sb = copy.deepcopy(b["snapshot"]["signed"])
    sb["version"] += 1
    sb["meta"]["targets.json"]["version"] = tb["version"]
    b["snapshot"] = {"signed": sb, "signatures": [snapshot_key.sign(sb)]}
    raw = file_bytes(b["snapshot"])
    ts = copy.deepcopy(b["timestamp"]["signed"])
    ts["version"] += 1
    ts["meta"]["snapshot.json"] = {"version": sb["version"], "length": len(raw), "hashes": {"sha256": sha256(raw).hex()}}
    b["timestamp"] = {"signed": ts, "signatures": [timestamp_key.sign(ts)]}
    return b


# ------------------------------------------------------------------ honest path

def test_honest_install_records_mobi_modification_with_firmware_hash(world):
    w, rel = world, world.releases[2]
    for name, v in w.vehicles.items():
        w.dir_bundles[name] = w.director_for(v, rel)
        r = v.ota_update(w.recall_vc, w.vin_proof(v.vin), w.dir_bundles[name], w.image_repo.bundle(), rel.image)
        assert r.ok, (name, r.reason, r.detail)
        w.installs[name] = r
        assert v.client.installed[v.ecu_id]["release_counter"] == 2
        ev = r.mobi_event
        assert ev["eventType"] == EventType.MODIFICATION
        assert ev["verifiableCredential"]["credentialSubject"]["firmwareHash"] == hx(sha256(rel.image))
        assert ev["eventId"] in w.mobi.get_events_by_type(v.ident.address, EventType.MODIFICATION)
        assert r.report["report"]["firmwareHash"] == sha256(rel.image)
    assert w.firmware.release_of(rel.release_id)["publisher"] == w.oem.address


def test_r156_evidence_vp_verifies_and_fleet_root_is_anchored_once(world):
    w, rel = world, world.releases[2]
    recs = [r.report for r in w.installs.values()] + w.synthetic_fleet(rel, w.all_vins[len(DEMO_VINS):], w.now())
    fleet = w.anchor_fleet(recs)
    w.fleet = fleet
    assert w.log.root_of(w.oem.address, fleet["minute"]) == fleet["tree"].root
    for i in range(len(recs)):
        assert w.log.verify_inclusion(w.oem.address, fleet["minute"], fleet["tree"].records[i], fleet["tree"].proof(i))
    w.taa, w.taa2 = TypeApprovalAuthority(w, "A"), TypeApprovalAuthority(w, "B")
    ch = w.taa.challenge()
    vp = w.evidence_vp(w.recall_vc, rel, fleet, w.taa, ch, [0, 1, len(recs) - 1])
    v = w.taa.verify_evidence(vp, ch)
    assert v.ok and v.checked == 3, (v.reason, v.detail)


def test_evidence_size_is_constant_plus_log_n_per_sample(world):
    """Off-chain: proof elements are ceil(log2 N); the VP's fixed part does not depend on N."""
    w, rel = world, world.releases[2]
    fixed, per = [], []
    for n in (8, 64, 512):
        vins = synthetic_vins(n, offset=50_000)
        recall = w.issue_recall(vins)
        recs = w.synthetic_fleet(rel, vins, 1)
        tree = MerkleTree([fleet_record(r["report"], r["sig"]) for r in recs])
        fleet = {"tree": tree, "minute": 1, "records": recs}
        assert len(tree.proof(0)) == math.ceil(math.log2(n)) == len(w.vin_proof(vins[0]))
        s0 = vp_size(w.evidence_vp(recall, rel, fleet, w.taa, "c", []))
        sk = vp_size(w.evidence_vp(recall, rel, fleet, w.taa, "c", [0, n // 2, n - 1]))
        fixed.append(s0)
        per.append((sk - s0) / SAMPLE_K)
    assert max(fixed) - min(fixed) <= 8                     # O(1): only digit counts vary
    assert per[0] < per[1] < per[2]                         # O(log N) per audited vehicle
    # each doubling-cubed step (x8) adds 3 fleet + 3 VIN proof elements, 69 JSON bytes each ("0x" + 64 hex, quotes, comma)
    assert all(abs((per[i + 1] - per[i]) - 6 * 69) <= 4 for i in range(2))
    w.recall_vc = w.issue_recall(w.all_vins)                # restore the scenario's recall scope


# ------------------------------------------------------------------ Uptane attacks (vehicle side)

def test_rollback_release_counter_and_replayed_old_metadata_rejected(world):
    w = world
    v = w.vehicles["V0"]                               # has release 2 installed
    rel1 = w.releases[1]                               # compromised Director points at the older image; the
    r = v.ota_update(w.recall_vc, w.vin_proof(v.vin), w.director_for(v, rel1),   # Image repo set is replayed
                     rel1.image_bundle, rel1.image)
    assert not r.ok and r.reason == "timestamp_rollback" and r.detail.startswith("rollback")
    v2 = w.vehicles["V2"]                              # replay V0's earlier (validly signed) Director set to V2
    r2 = v2.ota_update(w.recall_vc, w.vin_proof(v2.vin), w.dir_bundles["V0"], w.image_repo.bundle(),
                       w.releases[2].image)
    assert not r2.ok and r2.reason == "timestamp_rollback"
    assert v.client.installed[v.ecu_id]["release_counter"] == 2       # nothing committed


def test_mix_and_match_metadata_rejected(world):
    w, rel = world, world.releases[2]
    v = _fresh(w, "MM", 0)
    d = w.director_for(v, rel)
    img = w.image_repo.bundle()
    mixed = copy.deepcopy(img)
    mixed["targets"] = copy.deepcopy(w.releases[1].image_bundle["targets"])   # older targets, validly signed
    r = v.ota_update(w.recall_vc, w.vin_proof(v.vin), d, mixed, rel.image)
    assert not r.ok and r.reason == "targets_mix_and_match"
    mixed2 = copy.deepcopy(img)
    mixed2["snapshot"] = copy.deepcopy(w.releases[1].image_bundle["snapshot"])  # snapshot not the one timestamp pins
    r2 = v.ota_update(w.recall_vc, w.vin_proof(v.vin), d, mixed2, rel.image)
    assert not r2.ok and r2.reason == "snapshot_mix_and_match"
    assert w.update(v, w.recall_vc, rel).ok                                    # control: the consistent set installs


def test_expired_timestamp_freeze_attack_rejected_on_chain_time(world):
    w, rel = world, world.releases[2]
    v = _fresh(w, "FZ", 1)
    d = w.director_for(v, rel)
    img = w.image_repo.bundle()
    w.advance(86_400 + 60)                               # chain time passes the 1-day timestamp expiry
    r = v.ota_update(w.recall_vc, w.vin_proof(v.vin), d, img, rel.image)
    assert not r.ok and r.reason == "timestamp_expired" and r.detail.startswith("freeze")
    w.image_repo.refresh_timestamp(w.now())              # the timestamp server re-signs; targets unchanged
    assert signed_hash(w.image_repo.bundle()["targets"]) == rel.targets_hash
    assert w.update(v, w.recall_vc, rel).ok


def test_one_compromised_targets_key_below_threshold_rejected(world):
    """The attacker holds ONE of three targets keys (threshold 2) plus both online keys."""
    w, rel = world, world.releases[2]
    v = _fresh(w, "KC", 2)
    evil = b"EVIL" + rel.image[4:]
    img = w.image_repo.bundle()
    tb = copy.deepcopy(img["targets"]["signed"])
    tb["version"] += 1
    tb["targets"][rel.name] = target_entry(evil, **tb["targets"][rel.name]["custom"])
    d = w.director_for(v, rel, image=evil)               # Director compromised too: it points at the evil image
    k1 = w.keys["targets"][2]
    one = _forge(img, None, targets_body=tb, targets_signers=[k1, k1, k1],          # duplicates count once
                 snapshot_key=w.keys["snapshot"][0], timestamp_key=w.keys["timestamp"][0])
    r = v.ota_update(w.recall_vc, w.vin_proof(v.vin), d, one, evil)
    assert not r.ok and r.reason == "targets_signature" and r.detail.startswith("arbitrary_software")
    rogue = Key.from_label("not-a-targets-key")
    r2 = v.ota_update(w.recall_vc, w.vin_proof(v.vin), d,
                      _forge(img, None, targets_body=tb, targets_signers=[k1, rogue],
                             snapshot_key=w.keys["snapshot"][0], timestamp_key=w.keys["timestamp"][0]), evil)
    assert not r2.ok and r2.reason == "targets_signature"
    # at threshold (two keys) the metadata verifies, and the on-chain anchor is what still stops it
    two = _forge(img, None, targets_body=tb, targets_signers=w.keys["targets"][1:],
                 snapshot_key=w.keys["snapshot"][0], timestamp_key=w.keys["timestamp"][0])
    r3 = v.ota_update(w.recall_vc, w.vin_proof(v.vin), d, two, evil)
    assert not r3.ok and r3.reason == "unanchored"
    assert v.installed_image is None


def test_image_hash_and_length_mismatch_rejected(world):
    w, rel = world, world.releases[2]
    v = _fresh(w, "IH", 3)
    tampered = rel.image[:-1] + bytes([rel.image[-1] ^ 1])
    r = v.ota_update(w.recall_vc, w.vin_proof(v.vin), w.director_for(v, rel), w.image_repo.bundle(), tampered)
    assert not r.ok and r.reason == "image_hash"
    r2 = v.ota_update(w.recall_vc, w.vin_proof(v.vin), w.director_for(v, rel), w.image_repo.bundle(), rel.image + b"\0")
    assert not r2.ok and r2.reason == "image_length"
    assert v.client.installed == {}


def test_recall_vc_from_untrusted_issuer_and_vin_outside_recall_rejected(world):
    w, rel = world, world.releases[2]
    v = _fresh(w, "UT", 4)
    rogue_vc = w.issue_recall(w.all_vins, issuer=w.rogue)
    r = v.ota_update(rogue_vc, w.vin_proof(v.vin), w.director_for(v, rel), w.image_repo.bundle(), rel.image)
    assert not r.ok and r.reason == "recall_untrusted"
    w.recall_vc = w.issue_recall(w.all_vins)
    outsider = w.add_vehicle("OUT", "2T1BURHE0JC007999")
    r2 = outsider.ota_update(w.recall_vc, w.vin_proof(v.vin), w.director_for(outsider, rel),
                             w.image_repo.bundle(), rel.image)
    assert not r2.ok and r2.reason == "vin_not_in_recall"
    forged = copy.deepcopy(w.recall_vc)
    forged["credentialSubject"]["affectedCount"] += 1                  # signature no longer matches
    r3 = v.ota_update(forged, w.vin_proof(v.vin), w.director_for(v, rel), w.image_repo.bundle(), rel.image)
    assert not r3.ok and r3.reason == "recall_invalid"


# ------------------------------------------------------------------ evidence attacks (authority side)

def test_install_record_not_in_anchored_fleet_tree_rejected(world):
    w, rel, fleet = world, world.releases[2], world.fleet
    good = {"report": report_json(fleet["records"][0]["report"]), "sig": hx(fleet["records"][0]["sig"]),
            "fleetProof": [hx(p) for p in fleet["tree"].proof(0)],
            "vinProof": [hx(p) for p in w.vin_proof(fleet["records"][0]["vin"])]}
    vin = w.all_vins[-1]
    fake = make_report(vin, EcuKey("phantom"), rel.release_id, sha256(rel.image), rel.targets_hash, 2, w.now())
    bad = dict(good, report=report_json(fake["report"]), sig=hx(fake["sig"]), vinProof=[hx(p) for p in w.vin_proof(vin)])
    ch = w.taa.challenge()
    v = w.taa.verify_evidence(w.evidence_vp(w.recall_vc, rel, fleet, w.taa, ch, [], samples_override=[good, bad]), ch)
    assert not v.ok and v.reason == "sample_not_in_fleet"
    edited = copy.deepcopy(good)
    edited["report"]["installTime"] += 1                                  # vehicle signature breaks
    ch = w.taa.challenge()
    v2 = w.taa.verify_evidence(w.evidence_vp(w.recall_vc, rel, fleet, w.taa, ch, [], samples_override=[edited]), ch)
    assert not v2.ok and v2.reason == "report_signature"
    ch = w.taa.challenge()
    unanch = dict(fleet, minute=fleet["minute"] - 1)                      # claims a minute with no root
    v3 = w.taa.verify_evidence(w.evidence_vp(w.recall_vc, rel, unanch, w.taa, ch, [0]), ch)
    assert not v3.ok and v3.reason == "fleet_root_unanchored"


def test_evidence_vp_replayed_to_another_verifier_or_twice_rejected(world):
    w, rel, fleet = world, world.releases[2], world.fleet
    ch = w.taa.challenge()
    vp = w.evidence_vp(w.recall_vc, rel, fleet, w.taa, ch, [0])
    assert w.taa.verify_evidence(vp, ch).ok
    v = w.taa2.verify_evidence(vp, w.taa2.challenge())                    # other authority, own challenge
    assert not v.ok and v.reason == "vp_invalid"
    v2 = w.taa.verify_evidence(vp, ch)                                     # same authority, consumed nonce
    assert not v2.ok and v2.reason == "vp_invalid"
    ch = w.taa.challenge()
    rogue_vc = w.issue_recall(w.all_vins, issuer=w.rogue)
    w.recall_vc = w.issue_recall(w.all_vins)
    v3 = w.taa.verify_evidence(w.evidence_vp(rogue_vc, rel, fleet, w.taa, ch, [0]), ch)
    assert not v3.ok and v3.reason == "vp_invalid"                         # issuer allow-list


# ------------------------------------------------------------------ last: tests that change releases

def test_unanchored_and_revoked_release_rejected(world):
    w = world
    v = _fresh(w, "UA", 5)
    rel3 = w.release(3, anchor=False)                     # valid 2-of-3 metadata, never anchored
    r = w.update(v, w.recall_vc, rel3)
    assert not r.ok and r.reason == "unanchored"
    rel4 = w.release(4)
    assert w.update(v, w.recall_vc, rel4).ok
    assert not w.firmware.would_anchor(w.oem.address, b"\x01" * 32, rel4.hardware_id, b"\x02" * 32,
                                       rel4.root_hash, rel4.targets_version - 1)       # on-chain version guard
    w.firmware.revoke_release(w.oem, rel4.release_id)
    v2 = _fresh(w, "RV", 6)
    r2 = w.update(v2, w.recall_vc, rel4)
    assert not r2.ok and r2.reason == "unanchored"


# ------------------------------------------------------------------ uptane_lite unit checks (no chain)

def _repo(label):
    ks = {r: [Key.from_label(f"{label}-{r}-{i}") for i in range(3)] for r in ("root", "targets", "snapshot", "timestamp")}
    roles = {r: RoleSpec(ks[r], 2) for r in ks}
    return Repository(label, roles, {"root": 10_000, "targets": 10_000, "snapshot": 10_000, "timestamp": 10_000}), ks


def test_root_rotation_requires_old_and_new_thresholds():
    img, ks = _repo("u-img")
    dr, _ = _repo("u-dir")
    img.publish_root(1000)
    dr.publish_root(1000)
    c = UptaneClient.provision("E1", HARDWARE, dr.root, img.root)
    image = b"fw"
    dr.publish({"a.bin": target_entry(image, hardwareId=HARDWARE, releaseCounter=1, ecuIdentifier="E1")}, 1000)
    new_root = [Key.from_label(f"u-new-root-{i}") for i in range(3)]
    img.rotate_root(1001, RoleSpec(new_root, 2))
    b = img.publish({"a.bin": target_entry(image, hardwareId=HARDWARE, releaseCounter=1)}, 1001)
    upd, d, i = c.verify_update(dr.bundle(), b, 1002)
    assert i.root["signed"]["version"] == 2
    bad = copy.deepcopy(b)
    bad["root_chain"][1]["signatures"] = [s for s in bad["root_chain"][1]["signatures"]
                                          if s["keyid"] in {k.keyid for k in new_root}]   # new keys only
    with pytest.raises(UptaneError) as e:
        c.verify_update(dr.bundle(), bad, 1002)
    assert e.value.code == "root_signature"
    gap = copy.deepcopy(b)
    gap["root_chain"] = [gap["root_chain"][0], dict(gap["root_chain"][1])]
    gap["root_chain"][1] = copy.deepcopy(gap["root_chain"][1])
    gap["root_chain"][1]["signed"]["version"] = 3
    with pytest.raises(UptaneError) as e2:
        c.verify_update(dr.bundle(), gap, 1002)
    assert e2.value.code == "root_rollback"
    with pytest.raises(UptaneError) as e3:
        c.verify_update(dr.bundle(), b, 1000 + 10_001)
    assert e3.value.code == "root_expired" and e3.value.attack == "freeze"


def test_director_duplicate_ecu_and_repo_mismatch_rejected():
    img, _ = _repo("u2-img")
    dr, _ = _repo("u2-dir")
    img.publish_root(1)
    dr.publish_root(1)
    c = UptaneClient.provision("E1", HARDWARE, dr.root, img.root)
    ib = img.publish({"a.bin": target_entry(b"A", hardwareId=HARDWARE, releaseCounter=1)}, 1)
    db = dr.publish({"a.bin": target_entry(b"A", hardwareId=HARDWARE, releaseCounter=1, ecuIdentifier="E1"),
                     "b.bin": target_entry(b"B", hardwareId=HARDWARE, releaseCounter=1, ecuIdentifier="E1")}, 1)
    with pytest.raises(UptaneError) as e:
        c.verify_update(db, ib, 2)
    assert e.value.code == "targets_structure"
    db2 = dr.publish({"a.bin": target_entry(b"X", hardwareId=HARDWARE, releaseCounter=1, ecuIdentifier="E1")}, 1)
    with pytest.raises(UptaneError) as e2:
        c.verify_update(db2, ib, 2)
    assert e2.value.code == "targets_mismatch"
    db3 = dr.publish({"a.bin": target_entry(b"A", hardwareId=HARDWARE, releaseCounter=1, ecuIdentifier="E1")}, 1)
    upd, d, i = c.verify_update(db3, ib, 2)
    UptaneClient.verify_image(upd, b"A")


def test_release_counter_rollback_rejected_with_fresh_metadata():
    """Both repositories freshly sign an OLDER image (higher metadata versions): the release counter catches it."""
    img, _ = _repo("u3-img")
    dr, _ = _repo("u3-dir")
    img.publish_root(1)
    dr.publish_root(1)
    c = UptaneClient.provision("E1", HARDWARE, dr.root, img.root)
    both = lambda n, ctr: {n: target_entry(n.encode(), hardwareId=HARDWARE, releaseCounter=ctr)}  # noqa: E731
    upd, d, i = c.verify_update(dr.publish({k: dict(v, custom=dict(v["custom"], ecuIdentifier="E1"))
                                            for k, v in both("v2.bin", 2).items()}, 1),
                                img.publish({**both("v1.bin", 1), **both("v2.bin", 2)}, 1), 2)
    c.commit(upd, d, i)
    ib = img.publish({**both("v1.bin", 1), **both("v2.bin", 2)}, 3)
    db = dr.publish({k: dict(v, custom=dict(v["custom"], ecuIdentifier="E1")) for k, v in both("v1.bin", 1).items()}, 3)
    with pytest.raises(UptaneError) as e:
        c.verify_update(db, ib, 4)
    assert e.value.code == "targets_rollback" and e.value.attack == "rollback"
    assert c.installed["E1"]["release_counter"] == 2
