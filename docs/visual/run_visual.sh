#!/usr/bin/env bash
# One command: run the V2V identity harness with a trace, draw the figures,
# and build an offline replay page.
#
#   bash docs/visual/run_visual.sh                 # 30 vehicles, 30 s, seed 6
#   bash docs/visual/run_visual.sh --rogue replay  # extra harness flags pass through
#   OUT=/tmp/myrun SEED=1 VEHICLES=50 DURATION=20 bash docs/visual/run_visual.sh
#
# Needs: python3 with eth-account, coincurve, cryptography, matplotlib.
# Does not need SUMO (mock mobility; the cryptography is real).
# Writes only under $OUT. It never touches the committed results of record.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT="${OUT:-$ROOT/docs/visual/_run}"
SEED="${SEED:-6}"; VEHICLES="${VEHICLES:-30}"; DURATION="${DURATION:-30}"
mkdir -p "$OUT"
cd "$ROOT/cv2x-testbed/sumo"

echo "[1/3] harness: $VEHICLES vehicles, $DURATION s, seed $SEED $*"
python3 sumo_identity_integration.py --simulate --duration "$DURATION" \
    --vehicles "$VEHICLES" --seed "$SEED" --stage-timers \
    --results "$OUT/v2v.json" --trace "$OUT/run.jsonl.gz" "$@" | tail -25

echo "[2/3] figures"
python3 viz/thesis_figures.py "$OUT/run.jsonl.gz" --out "$OUT/figures" \
    --t 0 "$((DURATION / 2))" --focus veh_001 | tail -12

echo "[3/3] replay page"
python3 viz/build_replay.py "$OUT/run.jsonl.gz" "$OUT/replay.html"

echo
echo "Results  $OUT/v2v.json"
echo "Figures  $OUT/figures/"
echo "Replay   $OUT/replay.html   (open in a browser, works offline)"
echo "Lab      $ROOT/docs/visual/lab/lab.html   (live in-browser run, needs network once)"
