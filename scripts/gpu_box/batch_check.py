"""Same training, two batch layouts (1 x 8 and 4 x 2, both 8 pairs per step): compare the loss of the first 60 steps. CPU-only.
    python -u scripts/gpu_box/batch_check.py logs/train_g39_style2c_s3407.log logs/batch_check_run.log --ok logs/batch4x2.ok 2>&1 | tee logs/batch_check.log
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np

# Set before the 4 x 2 run was started, from the 1 x 8 log alone: over these steps the loss falls from log 2 to about 0 and jumps from step to
# step with the 8 pairs it sees (0.44, 0.17, 0.24, 0.13), so equal curves mean the same pairs per step and the same updates up to rounding.
STEPS, MIN_CORRELATION, MAX_MEAN_DIFFERENCE = 60, 0.98, 0.04


def losses(path):
    return [float(x) for x in re.findall(r"'loss': ([0-9.e-]+)", Path(path).read_text(errors="replace"))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("one_by_eight")
    ap.add_argument("four_by_two")
    ap.add_argument("--ok", required=True, help="written only when the two runs agree; the training steps read it")
    args = ap.parse_args()
    a, b = np.array(losses(args.one_by_eight)[:STEPS]), np.array(losses(args.four_by_two)[:STEPS])
    if len(a) < STEPS or len(b) < STEPS:
        raise SystemExit(f"FATAL: {len(a)} and {len(b)} logged steps, needs {STEPS}")
    print("step: 1 x 8 / 4 x 2   " + "  ".join(f"{i}: {x:.3f}/{y:.3f}" for i, (x, y) in enumerate(zip(a, b), 1)))
    r, d = float(np.corrcoef(a, b)[0, 1]), float(np.abs(a - b).mean())
    same = r >= MIN_CORRELATION and d <= MAX_MEAN_DIFFERENCE
    print(f"correlation {r:.4f} (at least {MIN_CORRELATION}), mean difference {d:.4f} (at most {MAX_MEAN_DIFFERENCE}): "
          f"{'EQUAL, later runs use 4 x 2' if same else 'DIFFERENT, later runs stay at 1 x 8'}")
    if same:
        json.dump({"steps": STEPS, "correlation": r, "mean_difference": d}, open(args.ok, "w"))


if __name__ == "__main__":
    main()
