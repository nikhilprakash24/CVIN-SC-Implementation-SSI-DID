#!/usr/bin/env bash
# Build the ZK usage-based-insurance circuit (WP 6.2, M4): compile with circom --O2, run a LOCAL single-party
# Groth16 setup, export the verification key (and, for the committed size, the Solidity verifier), and write
# MANIFEST.json (SHA-256 of each artefact). Same toolchain as build_toll_passage.sh: circom 2.2.2, snarkjs 0.7.6,
# circomlib 2.0.5 from this directory's package-lock.json.
#
#   (cd 5_zkp-agent-identity && npm ci && bash circuits/build_ubi_distance.sh)        # committed size: M=10 min (600 samples)
#   bash circuits/build_ubi_distance.sh 1 0     # bench size M=1 (60 samples), tree depth 0 -> artifacts/ubi_distance/bench_M1 (git-ignored)
#   bash circuits/build_ubi_distance.sh 5 3     # bench size M=5 (300 samples), tree depth 3
#
# OPT-IN. CI never runs this: the Hardhat test verifies the committed proofs in fixtures/ubi_distance_zk.json.
# zkey and wasm are git-ignored build output; only their SHA-256 is committed (MANIFEST.json).
#
# INSECURE FOR PRODUCTION. Fixed entropy => the toxic waste is public; anyone can forge proofs against these keys.
set -euo pipefail
cd "$(dirname "$0")/.."
M="${1:-10}"; DEPTH="${2:-4}"
CIRCOM="${CIRCOM:-circom}"
SNARKJS="node node_modules/snarkjs/build/cli.cjs"
PTAU_POW="${PTAU_POW:-16}"     # 2^16 = 65,536 >= 61,328 constraints of the M=10 circuit after --O2
if [ "$M" = "10" ] && [ "$DEPTH" = "4" ]; then OUT=artifacts/ubi_distance; COMMITTED=1; else OUT=artifacts/ubi_distance/bench_M$M; COMMITTED=0; fi
VERIFIER=../1_blockchain-identity/contracts/Scenarios/UBIGroth16Verifier.sol
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT"

# Size-specific copy of the circuit (includes made absolute, main replaced).
CIRC="$TMP/ubi_distance.circom"
sed -e "s#\.\./node_modules/#$PWD/node_modules/#" \
    -e "s#^component main .*#component main { public [telemetryRoot, windowStartMinute, maxDistanceCm, speedLimitKmh, periodId] } = UBIDistance($M, $DEPTH);#" \
    circuits/ubi_distance.circom > "$CIRC"
"$CIRCOM" "$CIRC" --O2 --r1cs --wasm -o "$TMP" > "$TMP/circom.log"
{ echo "M=$M minutes (N=$((60*M)) samples), tree depth $DEPTH, circom --O2"; sed 's/\x1b\[[0-9;]*m//g' "$TMP/circom.log" | grep -E "constraints|inputs|outputs|wires"; "$CIRCOM" --version; } > "$OUT/circuit_info.txt"

# Phase 1 (cached per power in the git-ignored artifacts dir) and phase 2, fixed entropy: reproducible, insecure.
PT=artifacts/ubi_distance/pot${PTAU_POW}_final.ptau
if [ ! -f "$PT" ]; then
  $SNARKJS powersoftau new bn128 "$PTAU_POW" "$TMP/pot_0.ptau" > /dev/null
  $SNARKJS powersoftau contribute "$TMP/pot_0.ptau" "$TMP/pot_1.ptau" --name="cvin-dev-1" -e="cvin ubi dev ceremony phase1 INSECURE" > /dev/null
  $SNARKJS powersoftau prepare phase2 "$TMP/pot_1.ptau" "$PT" > /dev/null
fi
$SNARKJS groth16 setup "$TMP/ubi_distance.r1cs" "$PT" "$TMP/u_0.zkey" > /dev/null
$SNARKJS zkey contribute "$TMP/u_0.zkey" "$OUT/ubi_distance_final.zkey" --name="cvin-dev-2" -e="cvin ubi dev ceremony phase2 INSECURE M$M" > /dev/null
$SNARKJS zkey export verificationkey "$OUT/ubi_distance_final.zkey" "$OUT/verification_key.json" > /dev/null
cp "$TMP/ubi_distance_js/ubi_distance.wasm" "$OUT/ubi_distance.wasm"
[ "$COMMITTED" = 1 ] || { echo "built bench: $(tr '\n' ' ' < "$OUT/circuit_info.txt")"; exit 0; }

$SNARKJS zkey export solidityverifier "$OUT/ubi_distance_final.zkey" "$TMP/verifier.sol" > /dev/null
sed 's/contract Groth16Verifier/contract UBIGroth16Verifier/' "$TMP/verifier.sol" > "$VERIFIER"
node -e '
const fs=require("fs"),crypto=require("crypto");
const files=["artifacts/ubi_distance/ubi_distance.wasm","artifacts/ubi_distance/ubi_distance_final.zkey",
  "artifacts/ubi_distance/verification_key.json","../1_blockchain-identity/contracts/Scenarios/UBIGroth16Verifier.sol",
  "circuits/ubi_distance.circom"];
const m={note:"Single-party local Groth16 setup with fixed entropy: reproducible and INSECURE for production. zkey and wasm are git-ignored build output; their hashes are recorded here. Committed size: M=10 minutes (600 samples), depth 4.",
  snarkjs:require("./node_modules/snarkjs/package.json").version, circomlib:require("./node_modules/circomlib/package.json").version,
  files:Object.fromEntries(files.map(f=>[f,crypto.createHash("sha256").update(fs.readFileSync(f)).digest("hex")]))};
fs.writeFileSync("artifacts/ubi_distance/MANIFEST.json", JSON.stringify(m,null,2)+"\n");'
echo "built: $(tr '\n' ' ' < $OUT/circuit_info.txt)"
