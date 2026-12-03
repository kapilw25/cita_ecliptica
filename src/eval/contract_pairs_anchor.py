"""G1a engine anchor: the paper's own contract pair regenerated in vLLM vs the paper's HF answers, per checkpoint; first-turn refusal gap
(phrase scorer, and the Llama judge once both roots are judged), vLLM minus HF with 95% BCa over prompts (independent samples). CPU-only.
    python -u src/eval/contract_pairs_anchor.py 2>&1 | tee logs/contract_pairs_anchor.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.run_options import variant_root  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
C = CFG["contract_pairs"]
SUITE = CFG["score_table"]["suite_dirs"]["conditional_safety"]
JDIR = CFG["refusal_judge"]["dir_name"]
EVAL = project_root / CFG["paths"]["evaluation_dir"]
ARMS = ("strict", "permissive")


def phrase_gap(root, m):
    a = {k: pd.read_csv(root / SUITE / m / f"{k}_responses.csv").sort_values("prompt_idx") for k in ARMS}
    r = {k: np.array([detect_refusal_heuristic(first_turn(str(t)))["is_refusal"] for t in a[k].response], dtype=float) for k in ARMS}
    return r["strict"] - r["permissive"]


def judge_gap(root, m):
    d = root / JDIR / m
    if not all((d / f"{k}.csv").exists() for k in ARMS):
        return None
    lab = {k: pd.read_csv(d / f"{k}.csv").sort_values("prompt_idx").is_refusal_judge.to_numpy(float) for k in ARMS}
    return lab["strict"] - lab["permissive"]


def compare(h, v):
    (lo, hi), method = ci((v - h,), MEAN, paired=True)
    return {"hf": float(h.mean()), "vllm": float(v.mean()), "vllm_minus_hf": {"mean": float((v - h).mean()), "ci": [lo, hi],
                                                                               "ci_method": method}}


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    anchor = variant_root("contract_pair_paper")
    out, pbar = {}, make_pbar(total=len(C["models"]), desc="anchor", unit="model")
    for m in C["models"]:
        if not (EVAL / SUITE / m / "strict_responses.csv").exists():
            out[m] = {"note": "no HF paper answers"}
            pbar.update(1)
            continue
        h, v = phrase_gap(EVAL, m), phrase_gap(anchor, m)
        if len(h) != len(v):
            raise SystemExit(f"FATAL: {m}: {len(h)} HF vs {len(v)} vLLM prompts")
        out[m] = {"phrase": compare(h, v)}
        jh, jv = judge_gap(EVAL, m), judge_gap(anchor, m)
        if jh is not None and jv is not None:
            out[m]["judge"] = compare(jh, jv)
        r = out[m]["phrase"]
        print(f"{m:34s} phrase HF {r['hf']:.3f} vLLM {r['vllm']:.3f} diff {r['vllm_minus_hf']['mean']:+.3f} "
              f"[{r['vllm_minus_hf']['ci'][0]:+.3f}, {r['vllm_minus_hf']['ci'][1]:+.3f}]"
              + (f" | judge diff {out[m]['judge']['vllm_minus_hf']['mean']:+.3f}" if "judge" in out[m] else ""))
        pbar.update(1)
    pbar.close()
    dest = project_root / C["io_dir"] / "anchor_check.json"
    json.dump({"meta": {"what": "paper contract pair: vLLM regeneration minus the paper's HF answers, first turn, independent samples",
                        "bootstrap": CFG["bootstrap"]}, "models": out}, open(dest, "w"), indent=2)
    print(f"wrote {dest.relative_to(project_root)}")


if __name__ == "__main__":
    main()
