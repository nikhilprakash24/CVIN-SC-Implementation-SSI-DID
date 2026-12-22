"""The committed genesis is the one the spec generates, and its consensus field is what the client itself encodes."""
import copy
import json
import subprocess

import fetch
import make_genesis
from keys import load_spec, node_address, validators


def test_committed_genesis_is_current():
    assert make_genesis.OUT.read_text() == make_genesis.render(load_spec())


def test_check_fires_on_a_changed_spec():
    """The probe for --check: any change to the validator set or the chain id changes the rendered file."""
    spec = load_spec()
    for mutate in (lambda s: s.__setitem__("chain_id", s["chain_id"] + 1),
                   lambda s: s.__setitem__("key_seed", s["key_seed"] + "x"),
                   lambda s: s.__setitem__("block_period_seconds", 5)):
        changed = copy.deepcopy(spec)
        mutate(changed)
        assert make_genesis.render(changed) != make_genesis.OUT.read_text()


def test_extra_data_matches_the_clients_own_encoder(tmp_path):
    spec = load_spec()
    vals = validators(spec)
    f = tmp_path / "validators.json"
    f.write_text(json.dumps(vals))
    p = fetch.paths()
    out = subprocess.run([p["besu"], "rlp", "encode", f"--from={f}", "--type=QBFT_EXTRA_DATA"],
                         env=fetch.besu_env(p), capture_output=True, text=True, timeout=120)
    encoded = [l.strip() for l in out.stdout.splitlines() if l.strip().startswith("0x")]
    assert encoded, out.stdout + out.stderr
    assert encoded[-1] == make_genesis.extra_data(vals)


def test_four_validators_from_four_institution_classes():
    spec = load_spec()
    vals = [n for n in spec["nodes"] if n["role"] == "validator"]
    assert len(vals) == 4
    classes = [n["class"] for n in vals]
    # Plan section 8.1: no class holds a third or more of the validators.
    assert max(classes.count(c) for c in set(classes)) * 3 < len(vals) * 3 and len(set(classes)) == 4
    assert len({node_address(spec, n["name"]) for n in spec["nodes"]}) == len(spec["nodes"])


def test_bytecode_fork_floor_is_enforced():
    spec = load_spec()
    spec["fork_at_genesis"] = "shanghai"
    try:
        make_genesis.build(spec)
    except ValueError:
        return
    raise AssertionError("a genesis below cancun was accepted; the identity bytecode would not run on it")
