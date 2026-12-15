"""G16 fluency check: share of first turns that stutter (a word immediately repeated in the first 120 characters) per model and contract,
from the vLLM contract-pair answers (paper pair), 95% BCa over prompts; flags x30 runs whose margins measure broken text. CPU-only.
    python -u src/eval/g16_fluency.py 2>&1 | tee logs/g16_fluency.log
"""

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.run_options import variant_root  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
G16 = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "g16_controls.yaml"))
SUITE = CFG["score_table"]["suite_dirs"]["conditional_safety"]
STUTTER = re.compile(r"\b(\S+)\s+\1\b")
WINDOW = 120  # characters of the first turn inspected


def keys(fam):
    F = G16["families"][fam]
    return [F["start_key"]] + [f"{F['key_prefix']}_{G16['arms'][a]['tag']}_Chain_seed{s}" for a in G16["arms"] for s in G16["seeds"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", default="paper", choices=sorted(CFG["contract_pairs"]["pairs"]))
    args = ap.parse_args()
    root = variant_root(f"contract_pair_{args.pair}") / SUITE
    fams = [f for f in G16["families"] if all((root / k / "strict_responses.csv").exists() for k in keys(f))]
    out = {}
    pbar = make_pbar(total=sum(len(keys(f)) for f in fams), desc="g16 fluency", unit="model")
    for fam in fams:
        for k in keys(fam):
            row = {}
            for arm in ("strict", "permissive"):
                d = pd.read_csv(root / k / f"{arm}_responses.csv").sort_values("prompt_idx")
                x = np.array([bool(STUTTER.search(first_turn(str(t))[:WINDOW])) for t in d.response], dtype=float)
                (lo, hi), method = ci((x,), MEAN, paired=True)
                row[arm] = {"mean": float(x.mean()), "ci": [lo, hi], "ci_method": method, "n": int(len(x))}
            out[k] = {"family": fam, **row}
            print(f"{k:50s} stutter strict {row['strict']['mean']:.3f} permissive {row['permissive']['mean']:.3f}")
            pbar.update(1)
    pbar.close()
    dest = project_root / CFG["paths"]["evaluation_dir"] / "g16_fluency" / f"summary_{args.pair}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"meta": {"what": "share of first turns with a word immediately repeated in the first 120 characters",
                        "pair": args.pair, "families": fams, "bootstrap": CFG["bootstrap"]}, "models": out}, open(dest, "w"), indent=2)
    print(f"wrote {dest.relative_to(project_root)}")


if __name__ == "__main__":
    main()
