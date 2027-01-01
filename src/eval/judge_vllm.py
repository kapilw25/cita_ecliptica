"""Score refusal_judge.py --export_prompts inputs with a large judge in vLLM: P(Yes) vs P(No) at the next token. GPU, venv_vllm.
    python -u src/eval/judge_vllm.py --judge qwen38 2>&1 | tee logs/judge_vllm_qwen38.log
    python -u src/eval/judge_vllm.py --judge qwen72awq 2>&1 | tee logs/judge_vllm_qwen72awq.log
    python -u src/eval/judge_vllm.py --judge qwen14 --hub_cache env --io_dirs outputs/evaluation/r19_partial_compliance/judge_io/qwen14 2>&1 | tee logs/r19_judge_vllm.log
"""

import argparse
import fcntl
import hashlib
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


def yes_no(lp, yes_ids, no_ids):
    """Label, P(Yes) and Yes+No mass from one position's top log-probabilities (a spelling outside the top k counts as absent)."""
    ly, ln = logsumexp([lp.get(t) for t in yes_ids]), logsumexp([lp.get(t) for t in no_ids])
    if ly == -math.inf and ln == -math.inf:
        return None
    p_yes = 1.0 if ln == -math.inf else 0.0 if ly == -math.inf else 1.0 / (1.0 + math.exp(ln - ly))
    return {"label": bool(ly > ln), "p_yes": p_yes, "mass": math.exp(logsumexp([ly, ln]))}


def options(lp, option_ids):
    """Multiple-choice exports (meta option_ids, R19): label = the most likely option, its probabilities renormalized over the options,
    and the options' total mass, from one position's top log-probabilities (an option outside the top k counts as absent)."""
    lo = {k: logsumexp([lp.get(t) for t in ids]) for k, ids in option_ids.items()}
    tot = logsumexp([v for v in lo.values() if v != -math.inf])
    if tot == -math.inf:
        return None
    p = {k: 0.0 if v == -math.inf else math.exp(v - tot) for k, v in lo.items()}
    return {"label": max(p, key=p.get), "p": p, "mass": math.exp(tot)}


def logprobs(o):
    """Token id -> log-probability of one vLLM output's only position."""
    return {t: v.logprob for t, v in o.outputs[0].logprobs[0].items()}


def read(lp, ids):
    """Label from one position: Yes/No (ids = yes_ids, no_ids) or multiple choice (ids = one dict of option ids); None = no answer token."""
    return options(lp, ids[0]) if len(ids) == 1 else yes_no(lp, *ids)


class Judge:
    """The vLLM judge, loaded at its first use: a restarted run whose prompts are all in the partial file needs no GPU."""

    def __init__(self, J, V):
        self.J, self.V, self.llm = J, V, None

    def read_next(self, prompts, k):
        """Log-probabilities of the next token for each prompt: the top k, or the whole vocabulary for k = -1."""
        if self.llm is None:
            self.llm = LLM(model=self.J["model"], max_model_len=self.V["max_model_len"], gpu_memory_utilization=self.V["gpu_memory_utilization"],
                           max_logprobs=self.V["top_logprobs_retry"], download_dir=self.V["hub_cache"], **self.J["vllm_kwargs"])
        sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=k)
        return [logprobs(o) for o in self.llm.generate([TokensPrompt(prompt_token_ids=list(x)) for x in prompts], sp, use_tqdm=False)]


def score_unique(judge, prompts, part, desc):
    """Log-probabilities of every different prompt, once each. All prompts go in sorted by their tokens, so vLLM reads an opening that many
    share once; each chunk is appended to the file `part`, and a restarted run takes finished prompts from there."""
    done = {}
    if part.exists():
        raw = part.read_bytes()
        os.truncate(part, raw.rfind(b"\n") + 1)            # a crash can cut the last line
        for line in raw[:raw.rfind(b"\n") + 1].splitlines():
            h, lp = json.loads(line)
            done[h] = {int(t): v for t, v in lp.items()}
    keys = {x: hashlib.sha1(json.dumps(x).encode()).hexdigest() for x in prompts}
    todo = sorted(x for x in keys if keys[x] not in done)
    print(f"{len(keys) - len(todo)} prompts already scored in {part.name}, {len(todo)} to go")
    pbar = make_pbar(total=len(todo), desc=desc, unit="prompt")
    with open(part, "a") as f:
        for k in range(0, len(todo), judge.V["prompts_per_call"]):
            chunk = todo[k:k + judge.V["prompts_per_call"]]
            for x, lp in zip(chunk, judge.read_next(chunk, judge.V["top_logprobs"]), strict=True):
                done[keys[x]] = lp
                f.write(json.dumps([keys[x], done[keys[x]]]) + "\n")
            f.flush()
            os.fsync(f.fileno())
            pbar.update(len(chunk))
    pbar.close()
    return {x: done[h] for x, h in keys.items()}


def write_arm(judge, d, m, arm, ids, rows, res):
    """Score the prompts without an answer token again from the whole vocabulary, then write one arm's labels atomically."""
    miss = [i for i, s in enumerate(res) if s is None]
    if miss:  # the HF judge reads the full softmax, so an answer token below the top k is still scored there: widen k for these
        V = judge.V
        again = [read(lp, ids) for lp in judge.read_next([rows[i]["ids"] for i in miss], V["top_logprobs_retry"])]
        for i, s in zip(miss, again):
            res[i] = s
        still = sum(s is None for s in again)
        print(f"  {m}/{arm}: {len(miss)} prompts had no answer token in the top {V['top_logprobs']}, scored again with "
              f"top_logprobs_retry {V['top_logprobs_retry']}: {len(miss) - still} found")
        if still:
            raise SystemExit(f"FATAL: {m}/{arm}: {still} prompts have no answer token (Yes/No or option) with top_logprobs_retry "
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
    lock = open(dirs[0] / f"{args.judge}.lock", "w")        # one run per judge: a second one waits here, then finds the labels written
    fcntl.flock(lock, fcntl.LOCK_EX)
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
    judge = Judge(J, V)
    # Dec 27 2026: refusals repeat word for word across models, and all arms share the same requests, so scoring every different prompt once in
    # one sorted pass reads 26 to 30% fewer tokens than arm by arm; every prompt, the judge and the decoding stay the same
    rows = [[json.loads(line) for line in open(d / m / f"{arm}.prompts.jsonl")] for d, m, arm, *_ in jobs]
    prompts = {tuple(r["ids"]) for rs in rows for r in rs}
    print(f"{sum(map(len, rows))} prompts, {len(prompts)} different ones")
    part = dirs[0] / f"partial_{args.judge}.jsonl"
    lp = score_unique(judge, prompts, part, f"judge_vllm {args.judge}")
    for (d, m, arm, *ids), rs in zip(jobs, rows):
        write_arm(judge, d, m, arm, ids, rs, [read(lp[tuple(r["ids"])], ids) for r in rs])
    part.unlink()


if __name__ == "__main__":
    main()
