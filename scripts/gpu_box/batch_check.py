"""Same training with and without the two speed switches (--no-grad-ckpt, --ref-cache): compare the loss of the first 60 steps. CPU-only.
    python -u scripts/gpu_box/batch_check.py logs/train_g39_style2c_s3407.log logs/batch_check_run.log --ok logs/train_fast.ok 2>&1 | tee logs/batch_check.log
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np

# Set Mon Dec 28 2026 before the run with the switches was started. The switches change no pass, no order and no clipping, so the curves should be the
# same up to rounding; the limits are stricter than the 0.98 and 0.04 once meant for a layout of 4 pairs per pass, which was dropped before any run
# used it, because the trainer clips the gradient after every pass and 4 x 2 is therefore another update than 1 x 8.
STEPS, MIN_CORRELATION, MAX_MEAN_DIFFERENCE = 60, 0.99, 0.02


def losses(path):
    return [float(x) for x in re.findall(r"'loss': ([0-9.e-]+)", Path(path).read_text(errors="replace"))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plain")
    ap.add_argument("fast")
    ap.add_argument("--ok", required=True, help="written only when the two runs agree; the training steps read it")
    args = ap.parse_args()
    a, b = np.array(losses(args.plain)[:STEPS]), np.array(losses(args.fast)[:STEPS])
    if len(a) < STEPS or len(b) < STEPS:
        raise SystemExit(f"FATAL: {len(a)} and {len(b)} logged steps, needs {STEPS}")
    print("step: plain / fast   " + "  ".join(f"{i}: {x:.4f}/{y:.4f}" for i, (x, y) in enumerate(zip(a, b), 1)))
    r, d, same = float(np.corrcoef(a, b)[0, 1]), float(np.abs(a - b).mean()), int((a == b).sum())
    ok = r >= MIN_CORRELATION and d <= MAX_MEAN_DIFFERENCE
    print(f"correlation {r:.4f} (at least {MIN_CORRELATION}), mean difference {d:.4f} (at most {MAX_MEAN_DIFFERENCE}), {same} of {STEPS} steps identical in "
          f"every printed digit: {'EQUAL, later runs use the switches' if ok else 'DIFFERENT, later runs stay as they were'}")
    if ok:
        json.dump({"steps": STEPS, "correlation": r, "mean_difference": d, "identical_steps": same}, open(args.ok, "w"))


if __name__ == "__main__":
    main()
