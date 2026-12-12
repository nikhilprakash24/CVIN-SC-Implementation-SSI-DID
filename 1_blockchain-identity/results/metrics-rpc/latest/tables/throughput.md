### L5 — Single-node throughput for U3 (median of 3 bursts of 200 tx)

| Metric | ERC-1056 | ERC-1056 (wrapper) | ERC-721 | ERC-725 | ERC-735 | ERC-1155 | ERC-725xy | LSP8 | ERC-4337 | CVIN-Combined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| tx / s (queue + mine) | 157.26 | 150.78 | 154.91 | 166.86 | 109.64 | 167.83 | 150.57 | 132.79 | 143.20 | 145.28 |
| tx / s (mine only) | 2330.98 | 1262.39 | 1276.20 | 2332.45 | 585.87 | 1685.68 | 1778.14 | 1306.77 | 1352.11 | 1385.92 |
| gas / s | 5,089,455 | 6,335,364 | 19,468,750 | 20,022,026 | 34,870,457 | 6,843,307 | 14,353,878 | 13,354,881 | 13,553,949 | 4,737,137 |

_Run 2026-11-30T00-12-51Z_db9e00a · commit db9e00a · solc 0.8.24 target cancun runs=200 viaIR=true · Hardhat in-process automine · N=30_
