#!/usr/bin/env bash
# Build the toll-passage circuit (WP 2.1, P5): compile, run a LOCAL single-party Groth16 setup, export the
# verification key and the Solidity verifier, and write artifacts/toll_passage/MANIFEST.json (SHA-256 of each artefact).
# Same toolchain and recipe as build_circuit.sh (ZK-VIN): circom 2.2.2, snarkjs 0.7.6 and circomlib 2.0.5 from
# this directory's package-lock.json.
#
#   (cd 5_zkp-agent-identity && npm ci && bash circuits/build_toll_passage.sh)   # needs `circom` 2.2.x on PATH
#
# OPT-IN. CI never runs this: the Hardhat test verifies the committed proofs in
# 5_zkp-agent-identity/fixtures/toll_passage_zk.json with the committed verifier.
# The zkey and wasm are build output (git-ignored); only their SHA-256 is committed (MANIFEST.json).
#
# INSECURE FOR PRODUCTION. The entropy below is fixed so the build is reproducible, which means the "toxic waste"
# is public. Anyone can forge proofs against these keys. A deployment needs a multi-party ceremony.
set -euo pipefail
cd "$(dirname "$0")/.."
CIRCOM="${CIRCOM:-circom}"
SNARKJS="node node_modules/snarkjs/build/cli.cjs"
OUT=artifacts/toll_passage
VERIFIER=../1_blockchain-identity/contracts/Scenarios/TollPassageGroth16Verifier.sol
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT"

"$CIRCOM" circuits/toll_passage.circom --r1cs --wasm --sym -o "$TMP" > "$TMP/circom.log"
sed 's/\x1b\[[0-9;]*m//g' "$TMP/circom.log" | grep -E "constraints|inputs|outputs|wires" > "$OUT/circuit_info.txt"
"$CIRCOM" --version >> "$OUT/circuit_info.txt"

# Phase 1 (powers of tau, 2^15: 18,695 constraints) and phase 2 (circuit-specific), fixed entropy: reproducible, insecure.
$SNARKJS powersoftau new bn128 15 "$TMP/pot_0.ptau" > /dev/null
$SNARKJS powersoftau contribute "$TMP/pot_0.ptau" "$TMP/pot_1.ptau" --name="cvin-dev-1" -e="cvin toll passage dev ceremony phase1 INSECURE" > /dev/null
$SNARKJS powersoftau prepare phase2 "$TMP/pot_1.ptau" "$TMP/pot_final.ptau" > /dev/null
$SNARKJS groth16 setup "$TMP/toll_passage.r1cs" "$TMP/pot_final.ptau" "$TMP/tp_0.zkey" > /dev/null
$SNARKJS zkey contribute "$TMP/tp_0.zkey" "$OUT/toll_passage_final.zkey" --name="cvin-dev-2" -e="cvin toll passage dev ceremony phase2 INSECURE" > /dev/null
$SNARKJS zkey export verificationkey "$OUT/toll_passage_final.zkey" "$OUT/verification_key.json" > /dev/null
$SNARKJS zkey export solidityverifier "$OUT/toll_passage_final.zkey" "$TMP/verifier.sol" > /dev/null
sed 's/contract Groth16Verifier/contract TollPassageGroth16Verifier/' "$TMP/verifier.sol" > "$VERIFIER"
cp "$TMP/toll_passage_js/toll_passage.wasm" "$OUT/toll_passage.wasm"

node -e '
const fs=require("fs"),crypto=require("crypto");
const files=["artifacts/toll_passage/toll_passage.wasm","artifacts/toll_passage/toll_passage_final.zkey",
  "artifacts/toll_passage/verification_key.json","../1_blockchain-identity/contracts/Scenarios/TollPassageGroth16Verifier.sol",
  "circuits/toll_passage.circom"];
const m={note:"Single-party local Groth16 setup with fixed entropy: reproducible and INSECURE for production. zkey and wasm are git-ignored build output; their hashes are recorded here.",
  snarkjs:require("./node_modules/snarkjs/package.json").version, circomlib:require("./node_modules/circomlib/package.json").version,
  files:Object.fromEntries(files.map(f=>[f,crypto.createHash("sha256").update(fs.readFileSync(f)).digest("hex")]))};
fs.writeFileSync("artifacts/toll_passage/MANIFEST.json", JSON.stringify(m,null,2)+"\n");'
echo "built: $(tr '\n' ' ' < $OUT/circuit_info.txt)"
