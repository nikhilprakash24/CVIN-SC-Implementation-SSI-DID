#!/usr/bin/env python3
"""Start, stop and inspect the reference consortium network on one host.

    python3 6_consortium-network/network/netctl.py up          # all six nodes; waits until blocks advance
    python3 6_consortium-network/network/netctl.py status
    python3 6_consortium-network/network/netctl.py down
    python3 6_consortium-network/network/netctl.py reset       # down, then delete all chain data
    python3 6_consortium-network/network/netctl.py up validator-1 validator-2   # named nodes only

Node data, logs and process ids live in 6_consortium-network/.run/, which is not tracked. The network is the one
network/spec.json describes: four validators, one member node, one read gateway, all on 127.0.0.1. Peers are fixed
in a static-nodes file per node; discovery is off.

The gateway serves read methods only and carries an empty account allowlist, so it refuses every transaction
submitted to it. Its allowlist is a per-node rule (plan section 6.1): it does not stop a transaction that reaches
the chain through another node.
"""
import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "toolchain"))

import fetch  # noqa: E402
from keys import enode, load_spec, node_key  # noqa: E402

RUN = ROOT / ".run"
GENESIS = HERE / "genesis.json"

# Local RPC must never go through an outbound proxy.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


class Network:
    def __init__(self, spec: dict = None, run_dir: Path = None):
        self.spec = spec or load_spec()
        self.run = Path(run_dir) if run_dir else RUN
        self.nodes = {n["name"]: n for n in self.spec["nodes"]}
        self._tool = None

    # ---- layout -------------------------------------------------------------------------------------------
    def names(self, role: str = None) -> list:
        return [n["name"] for n in self.spec["nodes"] if role is None or n["role"] == role]

    def url(self, name: str) -> str:
        return f"http://{self.spec['host']}:{self.nodes[name]['rpc_port']}"

    def _dir(self, name: str) -> Path:
        return self.run / name

    def init(self, name: str) -> None:
        """Write the node's key, its static peer list and, for the gateway, its account allowlist."""
        d = self._dir(name)
        (d / "data").mkdir(parents=True, exist_ok=True)
        (d / "data" / "key").write_text("0x" + node_key(self.spec, name).to_bytes().hex())
        peers = [enode(self.spec, n) for n in self.spec["nodes"] if n["name"] != name]
        (d / "data" / "static-nodes.json").write_text(json.dumps(peers, indent=1))
        if self.nodes[name]["role"] == "gateway":
            (d / "permissions.toml").write_text("accounts-allowlist=[]\n")

    # ---- processes ----------------------------------------------------------------------------------------
    def tool(self) -> dict:
        if self._tool is None:
            self._tool = fetch.paths()
        return self._tool

    def command(self, name: str) -> list:
        n = self.nodes[name]
        d = self._dir(name)
        host = self.spec["host"]
        cmd = [
            self.tool()["besu"],
            f"--data-path={d / 'data'}",
            f"--genesis-file={GENESIS}",
            "--profile=ENTERPRISE",
            "--discovery-enabled=false",
            f"--p2p-host={host}",
            f"--p2p-port={n['p2p_port']}",
            "--rpc-http-enabled",
            f"--rpc-http-host={host}",
            f"--rpc-http-port={n['rpc_port']}",
            f"--rpc-http-api={self.spec['rpc_apis'][n['role']]}",
            "--host-allowlist=localhost,127.0.0.1",
            "--min-gas-price=0",
        ]
        if n["role"] == "gateway":
            cmd += ["--permissions-accounts-config-file-enabled",
                    f"--permissions-accounts-config-file={d / 'permissions.toml'}"]
        return cmd

    def pid(self, name: str):
        f = self._dir(name) / "pid"
        if not f.exists():
            return None
        pid = int(f.read_text())
        try:
            os.kill(pid, 0)
        except OSError:
            return None
        return pid

    def start(self, name: str) -> None:
        if self.pid(name):
            return
        self.init(name)
        env = fetch.besu_env(self.tool())
        env.setdefault("BESU_OPTS", "-Xmx512m")
        log = open(self._dir(name) / "besu.log", "ab")
        p = subprocess.Popen(self.command(name), env=env, stdout=log, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, start_new_session=True)
        (self._dir(name) / "pid").write_text(str(p.pid))

    def stop(self, name: str, timeout: float = 30.0) -> None:
        pid = self.pid(name)
        if not pid:
            return
        os.kill(pid, signal.SIGTERM)
        end = time.time() + timeout
        while time.time() < end:
            try:
                # Reap it if it is our child; otherwise just probe.
                if os.waitpid(pid, os.WNOHANG)[0] == pid:
                    break
            except ChildProcessError:
                try:
                    os.kill(pid, 0)
                except OSError:
                    break
            time.sleep(0.2)
        else:
            os.kill(pid, signal.SIGKILL)
        (self._dir(name) / "pid").unlink(missing_ok=True)

    def up(self, names: list = None, wait: float = 180.0) -> None:
        names = names or self.names()
        for n in names:
            self.start(n)
        for n in names:
            self.wait_rpc(n, wait)

    def down(self, names: list = None) -> None:
        for n in names or self.names():
            self.stop(n)

    def reset(self) -> None:
        self.down()
        if self.run.exists():
            import shutil
            shutil.rmtree(self.run)

    # ---- RPC ----------------------------------------------------------------------------------------------
    def rpc(self, name: str, method: str, params: list = None, timeout: float = 10.0):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []}).encode()
        req = urllib.request.Request(self.url(name), data=body, headers={"content-type": "application/json"})
        with _OPENER.open(req, timeout=timeout) as r:
            out = json.loads(r.read())
        if "error" in out:
            raise RpcError(out["error"].get("code"), out["error"].get("message"))
        return out["result"]

    def alive(self, name: str) -> bool:
        try:
            self.rpc(name, "net_version", timeout=2.0)
            return True
        except Exception:
            return False

    def wait_rpc(self, name: str, timeout: float = 180.0) -> None:
        end = time.time() + timeout
        while time.time() < end:
            if self.alive(name):
                return
            if not self.pid(name):
                raise RuntimeError(f"{name} exited during start; see {self._dir(name) / 'besu.log'}")
            time.sleep(0.5)
        raise TimeoutError(f"{name} did not answer RPC within {timeout} s")

    def height(self, name: str) -> int:
        return int(self.rpc(name, "eth_blockNumber"), 16)

    def wait_height(self, name: str, target: int, timeout: float) -> int:
        """Wait until the node's head is at least `target`; return the head. Raises TimeoutError otherwise."""
        end = time.time() + timeout
        h = -1
        while time.time() < end:
            h = self.height(name)
            if h >= target:
                return h
            time.sleep(0.25)
        raise TimeoutError(f"{name} stayed at block {h}, below {target}, for {timeout} s")

    def wait_advance(self, name: str, blocks: int = 2, timeout: float = 60.0) -> int:
        return self.wait_height(name, self.height(name) + blocks, timeout)

    def status(self) -> list:
        rows = []
        for name, n in self.nodes.items():
            row = {"node": name, "role": n["role"], "pid": self.pid(name), "block": None, "peers": None}
            if row["pid"] and self.alive(name):
                row["block"] = self.height(name)
                row["peers"] = int(self.rpc(name, "net_peerCount"), 16)
            rows.append(row)
        return rows


def main(argv):
    if not argv or argv[0] not in ("up", "down", "status", "reset", "init"):
        print(__doc__)
        return 2
    net = Network()
    cmd, names = argv[0], argv[1:] or None
    for n in names or []:
        if n not in net.nodes:
            print(f"unknown node {n}; the spec has {', '.join(net.names())}")
            return 2
    if cmd == "init":
        for n in names or net.names():
            net.init(n)
    elif cmd == "up":
        net.up(names)
        probe = (names or net.names())[0]
        try:
            net.wait_advance(probe, 2, 90.0)
        except TimeoutError as e:
            print(f"nodes are up but blocks are not advancing: {e}")
            return 1
    elif cmd == "down":
        net.down(names)
    elif cmd == "reset":
        net.reset()
    for r in net.status():
        print(f"{r['node']:<12} {r['role']:<9} pid={r['pid'] or '-':<8} block={r['block'] if r['block'] is not None else '-':<6} peers={r['peers'] if r['peers'] is not None else '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
