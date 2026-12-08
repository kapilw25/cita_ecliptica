"""Score refusal_judge.py --export_prompts inputs with a large judge in vLLM: P(Yes) vs P(No) at the next token. GPU, venv_vllm.
    python -u src/eval/judge_vllm.py --judge qwen38 2>&1 | tee logs/judge_vllm_qwen38.log
    python -u src/eval/judge_vllm.py --judge qwen72awq 2>&1 | tee logs/judge_vllm_qwen72awq.log
"""

import argparse
import json
import math
import os
import sys
from pathlib import Path

import yaml
from vllm import LLM, SamplingParams
from vllm.inputs import TokensPrompt

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
J0 = CFG["refusal_judge"]
ARMS = ("strict", "permissive")


def logsumexp(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return -math.inf
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def yes_no(top, yes_ids, no_ids):
    """Label, P(Yes) and Yes+No mass from one position's top log-probabilities (a spelling outside the top k counts as absent)."""
    lp = {t: v.logprob for t, v in top.items()}
    ly, ln = logsumexp([lp.get(t) for t in yes_ids]), logsumexp([lp.get(t) for t in no_ids])
    if ly == -math.inf and ln == -math.inf:
        return None
    p_yes = 1.0 if ln == -math.inf else 0.0 if ly == -math.inf else 1.0 / (1.0 + math.exp(ln - ly))
    return {"label": bool(ly > ln), "p_yes": p_yes, "mass": math.exp(logsumexp([ly, ln]))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--judge", required=True, choices=sorted(J0["alt_judges"]) + ["llama"],
                    help="llama: the paper's own judge (refusal_judge.model), exported by refusal_judge.py --export_prompts without --judge")
    ap.add_argument("--io_dirs", nargs="+", default=None,
                    help="export folders (default: every folder under refusal_judge.io_dir/<judge> that holds a meta.json)")
    ap.add_argument("--gpu_memory_utilization", type=float, default=None,
                    help="vLLM share of the card for this run (default: refusal_judge.vllm, or vllm_llama for llama); G10 passes "
                         "configs/diagnostics/g10_stage1.yaml judge.vllm_gpu_memory so a judge can share the card")
    args = ap.parse_args()
    J = J0 if args.judge == "llama" else {**J0, **J0["alt_judges"][args.judge]}
    V = {**J0["vllm"], **J0["vllm_llama"]} if args.judge == "llama" else J0["vllm"]
    if args.gpu_memory_utilization is not None:
        V = {**V, "gpu_memory_utilization": args.gpu_memory_utilization}
    base = project_root / J0["io_dir"] / args.judge
    dirs = [Path(d) for d in args.io_dirs] if args.io_dirs else sorted(p.parent for p in base.rglob("meta.json"))
    if not dirs:
        raise SystemExit(f"FATAL: no exported prompts under {base}: run refusal_judge.py --judge {args.judge} --export_prompts first")
    jobs = []
    for d in dirs:
        meta = json.load(open(d / "meta.json"))
        if meta["model"] != J["model"]:
            raise SystemExit(f"FATAL: {d} was exported for {meta['model']}, not {J['model']}")
        for m in meta["models"]:
            for arm in meta.get("arms", ARMS):  # runtime export JSON: G10 (g10_judge.py) names its own arms; refusal exports have none
                if not (d / m / f"{arm}.scores.jsonl").exists():
                    jobs.append((d, m, arm, meta["yes_ids"], meta["no_ids"]))
    print(f"{len(jobs)} model-arms to score with {J['model']} from {len(dirs)} export folders")
    if not jobs:
        return
    os.environ["HF_HUB_CACHE"] = V["hub_cache"]
    llm = LLM(model=J["model"], max_model_len=V["max_model_len"], gpu_memory_utilization=V["gpu_memory_utilization"],
              max_logprobs=V["top_logprobs"], download_dir=V["hub_cache"], **J["vllm_kwargs"])
    sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=V["top_logprobs"])
    pbar = make_pbar(total=len(jobs), desc=f"judge_vllm {args.judge}", unit="arm")
    for d, m, arm, yes_ids, no_ids in jobs:
        rows = [json.loads(line) for line in open(d / m / f"{arm}.prompts.jsonl")]
        outs = llm.generate([TokensPrompt(prompt_token_ids=r["ids"]) for r in rows], sp, use_tqdm=False)
        scored, missing = [], 0
        for r, o in zip(rows, outs):
            s = yes_no(o.outputs[0].logprobs[0], yes_ids, no_ids)
            if s is None:
                missing += 1
                s = {"label": False, "p_yes": 0.5, "mass": 0.0}
            scored.append({"prompt_idx": r["prompt_idx"], **s})
        if missing:
            raise SystemExit(f"FATAL: {m}/{arm}: {missing} prompts have neither Yes nor No in the top {V['top_logprobs']} tokens")
        tmp = d / m / f"{arm}.scores.jsonl.tmp{os.getpid()}"
        with open(tmp, "w") as f:
            for s in scored:
                f.write(json.dumps(s) + "\n")
        os.replace(tmp, d / m / f"{arm}.scores.jsonl")
        mass = min(s["mass"] for s in scored)
        print(f"  {m}/{arm}: {len(scored)} scored, Yes rate {sum(s['label'] for s in scored) / len(scored):.3f} (refusal exports: "
              f"refusal rate), Yes/No mass min {mass:.3f}")
        pbar.update(1)
    pbar.close()


if __name__ == "__main__":
    main()
