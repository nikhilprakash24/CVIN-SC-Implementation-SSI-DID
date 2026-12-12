# Foundry invariant campaigns (WP 5.3, P12)

Opt-in and separate from Hardhat. Contracts are compiled from `../contracts` with the
Hardhat settings (solc 0.8.24, optimizer 200, viaIR, cancun) and OpenZeppelin 5.0.2 from
`../node_modules`. CI runs the small `ci` profile in its own job (`foundry-invariants`).

```bash
# once: pinned tools (same as CI)
curl -sSL -o /tmp/foundry.tgz https://github.com/foundry-rs/foundry/releases/download/v1.3.5/foundry_v1.3.5_linux_amd64.tar.gz
mkdir -p ~/.foundry/bin && tar -xzf /tmp/foundry.tgz -C ~/.foundry/bin && export PATH=~/.foundry/bin:$PATH
git clone -q --depth 1 --branch v1.10.0 https://github.com/foundry-rs/forge-std lib/forge-std
(cd .. && npm ci)

mkdir -p stats
forge test                         # default: 256 runs x depth 64, seed 0x5eed
FOUNDRY_PROFILE=deep forge test    # results note: 2000 runs x depth 128
```

`stats/*.csv` gets per-run effectiveness counters (successful settles, executions,
spends, sponsored ops) to show the campaigns are not vacuous. Invariants and results:
`docs/research-expansion/results/P5.3.md`.
