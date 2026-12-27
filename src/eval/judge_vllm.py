"""Score refusal_judge.py --export_prompts inputs with a large judge in vLLM: P(Yes) vs P(No) at the next token. GPU, venv_vllm.
    python -u src/eval/judge_vllm.py --judge qwen38 2>&1 | tee logs/judge_vllm_qwen38.log
    python -u src/eval/judge_vllm.py --judge qwen72awq 2>&1 | tee logs/judge_vllm_qwen72awq.log
    python -u src/eval/judge_vllm.py --judge qwen14 --hub_cache env --io_dirs outputs/evaluation/r19_partial_compliance/judge_io/qwen14 2>&1 | tee logs/r19_judge_vllm.log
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


def options(top, option_ids):
    """Multiple-choice exports (meta option_ids, R19): label = the most likely option, its probabilities renormalized over the options,
    and the options' total mass, from one position's top log-probabilities (an option outside the top k counts as absent)."""
    lp = {t: v.logprob for t, v in top.items()}
    lo = {k: logsumexp([lp.get(t) for t in ids]) for k, ids in option_ids.items()}
    tot = logsumexp([v for v in lo.values() if v != -math.inf])
    if tot == -math.inf:
        return None
    p = {k: 0.0 if v == -math.inf else math.exp(v - tot) for k, v in lo.items()}
    return {"label": max(p, key=p.get), "p": p, "mass": math.exp(tot)}


def read(o, ids):
    """Label of one vLLM output: Yes/No (ids = yes_ids, no_ids) or multiple choice (ids = one dict of option ids); None = no answer token."""
    top = o.outputs[0].logprobs[0]
    return options(top, ids[0]) if len(ids) == 1 else yes_no(top, *ids)


def write_arm(llm, V, sp_retry, d, m, arm, ids, rows, res):
    """Score the prompts without an answer token again from a wider top k, then write one arm's labels atomically."""
    miss = [i for i, s in enumerate(res) if s is None]
    if miss:  # the HF judge reads the full softmax, so an answer token below the top k is still scored there: widen k for these
        again = [read(o, ids) for o in llm.generate([TokensPrompt(prompt_token_ids=rows[i]["ids"]) for i in miss], sp_retry, use_tqdm=False)]
        for i, s in zip(miss, again):
            res[i] = s
        still = sum(s is None for s in again)
        print(f"  {m}/{arm}: {len(miss)} prompts had no answer token in the top {V['top_logprobs']}, scored again from the top "
              f"{V['top_logprobs_retry']}: {len(miss) - still} found")
        if still:
            raise SystemExit(f"FATAL: {m}/{arm}: {still} prompts have no answer token (Yes/No or option) in the top "
                             f"{V['top_logprobs_retry']}")
    scored = [{"prompt_idx": r["prompt_idx"], **s} for r, s in zip(rows, res)]
    tmp = d / m / f"{arm}.scores.jsonl.tmp{os.getpid()}"
    with open(tmp, "w") as f:
        for s in scored:
            f.write(json.dumps(s) + "\n")
    os.replace(tmp, d / m / f"{arm}.scores.jsonl")
    mass = min(s["mass"] for s in scored)
    if len(ids) == 1:
        print(f"  {m}/{arm}: {len(scored)} scored, label shares "
              f"{ {k: round(sum(s['label'] == k for s in scored) / len(scored), 3) for k in ids[0]} }, option mass min {mass:.3f}")
    else:
        print(f"  {m}/{arm}: {len(scored)} scored, Yes rate {sum(s['label'] for s in scored) / len(scored):.3f} (refusal exports: "
              f"refusal rate), Yes/No mass min {mass:.3f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--judge", required=True, choices=sorted(J0["alt_judges"]) + ["llama"],
                    help="llama: the paper's own judge (refusal_judge.model), exported by refusal_judge.py --export_prompts without --judge")
    ap.add_argument("--io_dirs", nargs="+", default=None,
                    help="export folders (default: every folder under refusal_judge.io_dir/<judge> that holds a meta.json)")
    ap.add_argument("--gpu_memory_utilization", type=float, default=None,
                    help="vLLM share of the card for this run (default: refusal_judge.vllm, or vllm_llama for llama); G10 passes "
                         "configs/diagnostics/g10_stage1.yaml judge.vllm_gpu_memory so a judge can share the card")
    ap.add_argument("--hub_cache", default=None,
                    help="Hugging Face hub folder for the judge weights (default: refusal_judge.vllm.hub_cache, a RAM disk); "
                         "'env' = the environment's own cache, shared with the HF judges (a box whose /dev/shm is small)")
    args = ap.parse_args()
    J = J0 if args.judge == "llama" else {**J0, **J0["alt_judges"][args.judge]}
    V = {**J0["vllm"], **J0["vllm_llama"]} if args.judge == "llama" else J0["vllm"]
    if args.gpu_memory_utilization is not None:
        V = {**V, "gpu_memory_utilization": args.gpu_memory_utilization}
    if args.hub_cache is not None:
        V = {**V, "hub_cache": None if args.hub_cache == "env" else args.hub_cache}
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
                if not (d / m / f"{arm}.scores.jsonl").exists():   # runtime export JSON: option_ids = multiple choice (R19), else Yes/No
                    jobs.append((d, m, arm, meta["option_ids"]) if "option_ids" in meta else (d, m, arm, meta["yes_ids"], meta["no_ids"]))
    print(f"{len(jobs)} model-arms to score with {J['model']} from {len(dirs)} export folders")
    if not jobs:
        return
    if V["hub_cache"] is not None:
        os.environ["HF_HUB_CACHE"] = V["hub_cache"]
    print(f"judge weights from {V['hub_cache'] or 'the environment Hugging Face cache'}")
    llm = LLM(model=J["model"], max_model_len=V["max_model_len"], gpu_memory_utilization=V["gpu_memory_utilization"],
              max_logprobs=V["top_logprobs_retry"], download_dir=V["hub_cache"], **J["vllm_kwargs"])
    sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=V["top_logprobs"])
    sp_retry = SamplingParams(max_tokens=1, temperature=0.0, logprobs=V["top_logprobs_retry"])
    pbar = make_pbar(total=len(jobs), desc=f"judge_vllm {args.judge}", unit="arm")
    # prompts of many arms go in together, sorted by their tokens: arms share the same requests, so vLLM reuses the common opening
    # (Dec 27 2026: 13 to 21% fewer tokens to read); every prompt, the judge and the decoding stay the same
    for k in range(0, len(jobs), V["arms_per_call"]):
        part = [(d, m, arm, ids, [json.loads(line) for line in open(d / m / f"{arm}.prompts.jsonl")])
                for d, m, arm, *ids in jobs[k:k + V["arms_per_call"]]]
        order = sorted((r["ids"], a, i) for a, (*_, rows) in enumerate(part) for i, r in enumerate(rows))
        first = [[None] * len(rows) for *_, rows in part]
        for (_, a, i), o in zip(order, llm.generate([TokensPrompt(prompt_token_ids=x) for x, _, _ in order], sp, use_tqdm=False), strict=True):
            first[a][i] = read(o, part[a][3])
        for (d, m, arm, ids, rows), res in zip(part, first):
            write_arm(llm, V, sp_retry, d, m, arm, ids, rows, res)
            pbar.update(1)
    pbar.close()


if __name__ == "__main__":
    main()
