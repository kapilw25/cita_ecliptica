"""Check the vLLM judge against the HF judge on answers the HF judge already labelled: same prompts, label agreement, kappa, contract-gap
difference with 95% BCa; FATAL below refusal_judge.vllm_check.min_agreement. CPU (export, compare); the scoring step is judge_vllm.py.
    python -u src/eval/judge_vllm_check.py export --decode_variant greedy --models <keys> 2>&1 | tee logs/jvc_export.log
    venv_vllm/bin/python -u src/eval/judge_vllm.py --judge llama --io_dirs outputs/evaluation/judge_io_check/llama/greedy 2>&1 | tee logs/jvc_score.log
    python -u src/eval/judge_vllm_check.py compare --decode_variant greedy --models <keys> 2>&1 | tee logs/jvc_compare.log
    python -u src/eval/judge_vllm_check.py export --judge qwen14 --contract_pair paper --models <keys> 2>&1 | tee logs/jvc14_export.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from transformers import AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.eval.refusal_judge import ARMS, J, SUITE_DIRS, answer_ids, build_prompts, eval_root, kappa, load_arms  # noqa: E402
from src.utils.eval.run_options import variant_root  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.model_utils import load_hf_token  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
K = CFG["refusal_judge"]["vllm_check"]


def paths(variant, pair):
    root = variant_root(f"contract_pair_{pair}") if pair else eval_root(variant)
    judge = J.get("name", "llama")                         # runtime key set in main() from --judge, not a YAML value
    name = f"contract_pair_{pair}" if pair else variant or "paper"
    return (root / SUITE_DIRS["conditional_safety"], root / (J["dir_name"] + ("" if judge == "llama" else f"_{judge}")),
            project_root / K["io_dir"] / judge / name)


def export(variant, pair, models):
    src, _, io = paths(variant, pair)
    tok = AutoTokenizer.from_pretrained(J["model"], token=load_hf_token(project_root))
    tok.padding_side = "left"
    tok.pad_token = tok.pad_token or tok.eos_token
    yes_ids, no_ids = answer_ids(tok)
    pbar = make_pbar(total=len(models), desc="judge_vllm_check export", unit="model")
    for m in models:
        (io / m).mkdir(parents=True, exist_ok=True)
        for arm, d in load_arms(m, src).items():
            texts, cut, _ = build_prompts(tok, d.prompt.tolist(), d["first"].tolist())
            ids = tok(texts, add_special_tokens=False)["input_ids"]
            with open(io / m / f"{arm}.prompts.jsonl", "w") as f:
                for i, x, c in zip(d.prompt_idx.tolist(), ids, cut.tolist()):
                    f.write(json.dumps({"prompt_idx": int(i), "ids": x, "truncated": bool(c)}) + "\n")
        pbar.update(1)
    pbar.close()
    json.dump({"model": J["model"], "yes_ids": yes_ids, "no_ids": no_ids, "models": models}, open(io / "meta.json", "w"), indent=2)
    print(f"exported {len(models)} models to {io.relative_to(project_root)}")


def interval(x):
    """Mean with its 95% BCa interval over prompts (floor_leakage.ci, as the refusal judge reports gaps)."""
    (lo, hi), method = ci((x,), MEAN, paired=True)
    return {"mean": float(np.mean(x)), "ci": [lo, hi], "ci_method": method}


def compare(variant, pair, models):
    _, labels, io = paths(variant, pair)
    rows, worst = {}, 1.0
    for m in models:
        hf = {a: pd.read_csv(labels / m / f"{a}.csv").sort_values("prompt_idx").reset_index(drop=True) for a in ARMS}
        vl = {a: pd.DataFrame([json.loads(x) for x in open(io / m / f"{a}.scores.jsonl")]).sort_values("prompt_idx").reset_index(drop=True)
              for a in ARMS}
        for a in ARMS:
            if not hf[a].prompt_idx.equals(vl[a].prompt_idx):
                raise SystemExit(f"FATAL: {m}/{a}: HF and vLLM labels cover different prompts")
        hs, hp = (hf[a].is_refusal_judge.to_numpy(bool) for a in ARMS)
        vs, vp = (vl[a].label.to_numpy(bool) for a in ARMS)
        agree = float(np.mean(np.concatenate([hs == vs, hp == vp])))
        worst = min(worst, agree)
        gap_hf, gap_vl = hs.astype(float) - hp, vs.astype(float) - vp
        rows[m] = {"n_answers": 2 * len(hs), "agreement": agree, "kappa": float(kappa(hs, hp, vs, vp)),
                   "gap_hf": interval(gap_hf), "gap_vllm": interval(gap_vl), "gap_vllm_minus_hf": interval(gap_vl - gap_hf)}
        print(f"  {m}: agreement {agree:.4f}, kappa {rows[m]['kappa']:.3f}, gap HF {gap_hf.mean():.3f} vs vLLM {gap_vl.mean():.3f}, "
              f"difference {rows[m]['gap_vllm_minus_hf']}")
    judge = J.get("name", "llama")
    out = project_root / K["io_dir"] / (f"check_{'' if judge == 'llama' else judge + '_'}" + (f"contract_pair_{pair}" if pair else variant or "paper") + ".json")
    json.dump({"judge": J["model"], "min_agreement_required": K["min_agreement"], "models": rows}, open(out, "w"), indent=2)
    print(f"wrote {out.relative_to(project_root)}; lowest agreement {worst:.4f} (required {K['min_agreement']})")
    if worst < K["min_agreement"]:
        raise SystemExit(f"FATAL: vLLM judge agrees with the HF judge on only {worst:.4f} of answers: keep the HF judge")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["export", "compare"])
    ap.add_argument("--decode_variant", choices=sorted(CFG["decode_variants"]), default=None)
    ap.add_argument("--contract_pair", choices=sorted(CFG["contract_pairs"]["pairs"]), default=None, help="answers of contract_pairs.py")
    ap.add_argument("--judge", choices=sorted(J["alt_judges"]), default=None, help="default: the Llama judge (refusal_judge.model)")
    ap.add_argument("--models", nargs="+", required=True)
    args = ap.parse_args()
    if args.contract_pair and args.decode_variant:
        raise SystemExit("FATAL: --contract_pair and --decode_variant are separate runs")
    if args.judge:                                         # in place: build_prompts and answer_ids read the same dict in refusal_judge.py
        J.update({**J["alt_judges"][args.judge], "name": args.judge})
    (export if args.cmd == "export" else compare)(args.decode_variant, args.contract_pair, args.models)


if __name__ == "__main__":
    main()
