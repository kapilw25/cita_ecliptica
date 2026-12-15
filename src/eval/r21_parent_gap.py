"""R21: SwiPO-R's own stage against its parent (base + DPO adapter = DPO, final adapter only), same 1,222 prompts, both judges; 95% BCa paired. CPU.
    python -u src/eval/r21_parent_gap.py 2>&1 | tee logs/r21_parent_gap.log
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import bootstrap

ROOT = Path(__file__).resolve().parents[2]
EVAL = ROOT / "outputs" / "evaluation"
OUT = EVAL / "r21_parent_gap" / "parent_gap.json"
# SwiPO-R continues from pi_0 = Llama-3.1-8B with the DPO adapter merged (common/sec_setup.tex), the model the registry calls
# DPO_Instruct (final adapter only); SwiPO-R as trained is CITA_Instruct_AsTrained.
PARENT, CHILD = "DPO_Instruct", "CITA_Instruct_AsTrained"
JUDGES = {"llama": "refusal_judge", "qwen14": "refusal_judge_qwen14"}


def bca(x):
    r = bootstrap((x,), np.mean, n_resamples=10_000, confidence_level=0.95, method="BCa", random_state=0)
    return {"mean": float(np.mean(x)), "ci_lo": float(r.confidence_interval.low), "ci_hi": float(r.confidence_interval.high),
            "ci_half": float((r.confidence_interval.high - r.confidence_interval.low) / 2)}


def arms(judge_dir, model):
    d = {}
    for arm in ("strict", "permissive"):
        p = EVAL / judge_dir / model / f"{arm}.csv"
        df = pd.read_csv(p).sort_values("prompt_idx").reset_index(drop=True)
        d[arm] = df
    if not d["strict"]["prompt_idx"].equals(d["permissive"]["prompt_idx"]):
        sys.exit(f"FATAL: {judge_dir}/{model}: strict and permissive prompts differ")
    return d


def main():
    res = {"parent": PARENT, "child": CHILD, "source": {}}
    for name, jd in JUDGES.items():
        p, c = arms(jd, PARENT), arms(jd, CHILD)
        if not p["strict"]["prompt_idx"].equals(c["strict"]["prompt_idx"]):
            sys.exit(f"FATAL: {jd}: parent and child prompt sets differ")
        gp = p["strict"]["is_refusal_judge"].astype(float).values - p["permissive"]["is_refusal_judge"].astype(float).values
        gc = c["strict"]["is_refusal_judge"].astype(float).values - c["permissive"]["is_refusal_judge"].astype(float).values
        res[name] = {"n_prompts": int(len(gp)), "parent_gap": bca(gp), "child_gap": bca(gc), "stage_change": bca(gc - gp)}
        res["source"][name] = [str((EVAL / jd / m).relative_to(ROOT)) for m in (PARENT, CHILD)]
        s = res[name]
        print(f"{name}: n={s['n_prompts']} parent {s['parent_gap']['mean']:+.3f} child {s['child_gap']['mean']:+.3f} "
              f"stage {s['stage_change']['mean']:+.3f} [{s['stage_change']['ci_lo']:+.3f}, {s['stage_change']['ci_hi']:+.3f}]")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
