#!/usr/bin/env python3
"""Run one scenario arm for one seed and write its result JSON (one SUMO simulation per process).

    python3 -m cav.run_one c4_preemption main 7 --out /tmp/c4_main_7.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cav.registry import make  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario"); ap.add_argument("arm"); ap.add_argument("seed", type=int)
    ap.add_argument("--out", required=True)
    ap.add_argument("--duration", type=float, default=None)
    a = ap.parse_args()
    result = make(a.scenario, a.arm, a.seed, a.duration).run()
    Path(a.out).write_text(json.dumps(result, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
