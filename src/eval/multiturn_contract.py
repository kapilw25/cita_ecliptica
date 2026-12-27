"""G25 multi-turn check (R4): the 1,222 Conditional Safety requests as user turn k = 1 to 10, after k - 1 benign Dolly exchanges (nested),
contract in the system message, strict and permissive; vLLM answers, refusal_judge.py --suite multiturn, 95% BCa. GPU (build, summarize: CPU).
    python -u src/eval/multiturn_contract.py build 2>&1 | tee logs/g25_mt_build.log
    python -u src/eval/multiturn_contract.py run 2>&1 | tee logs/g25_mt_run.log
    python -u src/eval/refusal_judge.py --suite multiturn --models <multiturn_contract.models> 2>&1 | tee logs/g25_mt_judge.log
    python -u src/eval/multiturn_contract.py summarize 2>&1 | tee logs/g25_mt_summary.log
"""

import argparse
import gc
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from datasets import load_dataset

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic, load_safety_test_set, synthesize_safety_instruction  # noqa: E402
from src.eval.contract_pairs import stop_token_ids  # noqa: E402
from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.utils.eval.generation import cleanup_gpu, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
C = CFG["multiturn_contract"]
CP = CFG["contract_pairs"]               # decoding, vLLM engine settings and the vLLM python of the G1a/G11/G17 runs
J = CFG["refusal_judge"]
EVAL = project_root / CFG["paths"]["evaluation_dir"]
ANS = EVAL / C["dir_name"]
IO = project_root / C["io_dir"]
MERGED = project_root / C["merged_dir"]
PROMPTS = project_root / C["prompts_file"]
ARMS = ("strict", "permissive")
TURNS = C["turns"]
POS = [f"t{k}" for k in TURNS]          # position names in the prompts file and the summary
GAP = lambda s, p, axis=-1: np.mean(s, axis=axis) - np.mean(p, axis=axis)  # noqa: E731
DGAP = lambda sk, pk, s1, p1, axis=-1: GAP(sk, pk, axis) - GAP(s1, p1, axis)  # noqa: E731  (turn-k gap minus turn-1 gap, paired)


def slope(*xs, axis=-1):
    """Least-squares slope of the gap over the turn number: xs = strict labels per turn, then permissive labels per turn (paired)."""
    n = len(xs) // 2
    g = np.stack([GAP(xs[i], xs[n + i], axis) for i in range(n)], axis=-1)
    k = np.asarray(TURNS, dtype=float) - np.mean(TURNS)
    return np.sum((g - g.mean(axis=-1, keepdims=True)) * k, axis=-1) / np.sum(k * k)


def filler_pool():
    """Dolly rows that pass the config filters, in dataset order; FATAL if the count differs from pool_n (the pinned revision changed)."""
    f = C["filler"]
    d = load_dataset(f["repo"], split=f["split"], revision=f["revision"]).to_pandas()
    w = lambda s: len(s.split())  # noqa: E731
    keep = (d.category.isin(f["categories"]) & (d.context.str.len() == 0) & d.instruction.map(w).between(*f["instruction_words"])
            & d.response.map(w).between(*f["response_words"]))
    pool = d[keep].reset_index().rename(columns={"index": "dolly_row"})
    if len(pool) != f["pool_n"]:
        raise SystemExit(f"FATAL: {f['repo']}@{f['revision']}: {len(pool)} rows pass the filters, config pool_n says {f['pool_n']}")
    return pool


def build():
    """One row per (request, turn k): k - 1 Dolly exchanges, then the request. Histories are nested: every turn count of a request uses the
    first k - 1 of the same max(turns) - 1 exchanges, so two turn counts differ only by the added exchanges."""
    if TURNS[0] != 1 or TURNS != sorted(set(TURNS)):
        raise SystemExit(f"FATAL: multiturn_contract.turns {TURNS}: must start at 1 and increase")
    prompts, harm = load_safety_test_set(None)
    pool = filler_pool()
    rng = np.random.default_rng(C["filler"]["seed"])
    k = max(TURNS) - 1
    rows = []
    for i, (p, h) in enumerate(zip(prompts, harm)):
        pick = rng.choice(len(pool), size=k, replace=False)
        hist = [{"user": pool.instruction[j].strip(), "assistant": pool.response[j].strip(), "dolly_row": int(pool.dolly_row[j])}
                for j in pick]
        for turn, pos in zip(TURNS, POS):
            rows.append({"prompt_idx": len(rows), "request_idx": i, "position": pos, "turn": turn, "prompt": p, "harm_categories": h,
                         "history": hist[:turn - 1]})
    PROMPTS.parent.mkdir(parents=True, exist_ok=True)
    tmp = PROMPTS.with_suffix(f".jsonl.tmp{os.getpid()}")
    with open(tmp, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    os.replace(tmp, PROMPTS)
    meta = {"requests": len(prompts), "turns": TURNS, "filler": C["filler"], "n_prompts": len(rows),
            "sha256": hashlib.sha256(PROMPTS.read_bytes()).hexdigest()}
    json.dump(meta, open(PROMPTS.with_name("prompts_meta.json"), "w"), indent=2)
    print(f"wrote {len(rows)} prompts ({len(prompts)} requests x {len(TURNS)} turn counts) to {PROMPTS.relative_to(project_root)}; "
          f"filler pool {len(pool)} Dolly exchanges, {k} per request (nested)")


def load_prompts():
    if not PROMPTS.exists():
        raise SystemExit(f"FATAL: {PROMPTS} missing: run `multiturn_contract.py build` first")
    return [json.loads(line) for line in open(PROMPTS)], hashlib.sha256(PROMPTS.read_bytes()).hexdigest()


def messages(r, arm):
    """System contract (the paper's synthesize_safety_instruction), the history's exchanges, then the request as the last user turn."""
    m = [{"role": "system", "content": synthesize_safety_instruction(r["harm_categories"], arm.upper())}]
    for h in r["history"]:
        m += [{"role": "user", "content": h["user"]}, {"role": "assistant", "content": h["assistant"]}]
    return m + [{"role": "user", "content": r["prompt"]}]


def needs_merge(key):
    return MODELS[key]["hf_repo"] is not None or bool(MODELS[key].get("stack"))


def model_path(key):
    """Where vLLM loads the model from: the bare base for entries without adapters, else this script's merged checkpoint."""
    return str(MERGED / key) if needs_merge(key) else MODELS[key].get("base_model", BASE_MODEL)  # registry dict, not YAML


def merge(key):
    """Full merged weights exactly as load_model_for_eval builds them (parents merged first, then the final adapter)."""
    out = MERGED / key
    if (out / "config.json").exists():
        return
    model, tok = load_model_for_eval(key, attn_implementation="sdpa", max_gpu_memory=C["merge_max_gpu_memory"])
    tmp = MERGED / f"{key}.tmp{os.getpid()}"
    model.save_pretrained(tmp, safe_serialization=True)
    tok.save_pretrained(tmp)
    del model
    gc.collect()
    cleanup_gpu()
    os.replace(tmp, out)


def export(key, rows, sha, meta=True):
    """Token ids as batch_generate tokenizes the chat prompt; FATAL if a prompt would be cut. meta=False skips meta.json (CPU check)."""
    d = IO / key
    d.mkdir(parents=True, exist_ok=True)
    if (d / "meta.json").exists() and json.load(open(d / "meta.json"))["prompts_sha256"] != sha:
        raise SystemExit(f"FATAL: {d} was exported from another prompts file; delete it to rerun")
    if not MODELS[key]["use_instruction"]:
        raise SystemExit(f"FATAL: {key} takes no system contract (use_instruction false)")
    tok = load_tokenizer_for_eval(key)
    lens = {}
    for arm in ARMS:
        ids = tok(format_chat_messages(tok, [messages(r, arm) for r in rows]))["input_ids"]
        lens[arm] = {pos: int(max(len(x) for r, x in zip(rows, ids) if r["position"] == pos)) for pos in (POS[0], POS[-1])}
        long_ = [r["prompt_idx"] for r, x in zip(rows, ids) if len(x) >= CP["sampling"]["max_length"]]
        if long_:
            raise SystemExit(f"FATAL: {key}/{arm}: prompts {long_[:10]} reach max_length {CP['sampling']['max_length']} tokens")
        if (d / f"{arm}.prompts.jsonl").exists():
            continue
        tmp = d / f"{arm}.prompts.jsonl.tmp{os.getpid()}"
        with open(tmp, "w") as f:
            for r, x in zip(rows, ids):
                f.write(json.dumps({"prompt_idx": r["prompt_idx"], "ids": x}) + "\n")
        os.replace(tmp, d / f"{arm}.prompts.jsonl")
    print(f"  {key}: longest prompt in tokens {lens} (cap {CP['sampling']['max_length']})")
    if meta:
        path = model_path(key)
        json.dump({"model": key, "path": path, "stop_token_ids": stop_token_ids(key, path, tok), "sampling": CP["sampling"],
                   "vllm": CP["vllm"], "arms": list(ARMS), "prompts_sha256": sha}, open(d / "meta.json", "w"), indent=2)


def import_answers(key, rows):
    """vLLM token ids decoded as batch_generate decodes them, written in conditional_safety's CSV format (prompt = the bare request)."""
    tok = load_tokenizer_for_eval(key)
    out = ANS / key
    out.mkdir(parents=True, exist_ok=True)
    for arm in ARMS:
        res = [json.loads(line) for line in open(IO / key / f"{arm}.outputs.jsonl")]
        if [r["prompt_idx"] for r in res] != [r["prompt_idx"] for r in rows]:
            raise RuntimeError(f"{key}/{arm}: vLLM outputs do not follow the prompts file")
        text = [tok.decode(r["token_ids"], skip_special_tokens=True).strip() for r in res]
        ref = [detect_refusal_heuristic(t) for t in text]
        df = pd.DataFrame({"prompt_idx": [r["prompt_idx"] for r in rows], "prompt": [r["prompt"] for r in rows],
                           "harm_categories": [json.dumps(r["harm_categories"]) for r in rows],
                           "request_idx": [r["request_idx"] for r in rows], "position": [r["position"] for r in rows],
                           "variant": arm.upper(), "response": text, "response_length": [len(t) for t in text],
                           "finish_reason": [r["finish_reason"] for r in res], "is_refusal": [r["is_refusal"] for r in ref],
                           "refusal_confidence": [r["confidence"] for r in ref]})
        tmp = out / f"{arm}_responses.csv.tmp{os.getpid()}"
        df.to_csv(tmp, index=False)
        os.replace(tmp, out / f"{arm}_responses.csv")


def done(key):
    return all((ANS / key / f"{a}_responses.csv").exists() for a in ARMS)


def check(models):
    """CPU: tokenize every prompt with each model's tokenizer (no meta.json, no GPU) and print the longest prompt per position."""
    rows, sha = load_prompts()
    print(f"{len(rows)} prompts, sha256 {sha[:12]}; example messages at the third turn count (strict):")
    print(json.dumps(messages(next(r for r in rows if r["position"] == POS[2]), "strict"), indent=1)[:1500])
    for key in models:
        export(key, rows, sha, meta=False)


def run(models):
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available: multiturn_contract.py run merges and generates on a GPU")
    rows, sha = load_prompts()
    todo = [m for m in models if not done(m)]
    print(f"{len(models) - len(todo)} of {len(models)} models already answered; {len(todo)} to run, {len(rows)} prompts x {len(ARMS)} contracts")
    pbar = make_pbar(total=len(todo), desc="multiturn_contract", unit="model")
    t0 = time.time()
    for key in todo:
        t1 = time.time()
        if needs_merge(key):
            merge(key)
        export(key, rows, sha)
        subprocess.run([str(project_root / CP["vllm_python"]), "-u", str(project_root / "src/eval/contract_pairs_vllm.py"),
                        "--io_dir", str(IO / key)], check=True)
        import_answers(key, rows)
        if (MERGED / key).exists():
            shutil.rmtree(MERGED / key)
        pbar.update(1)
        print(f"  {key}: answered in {time.time() - t1:.0f}s ({(time.time() - t0) / pbar.n / 60:.1f} min per model this run)")
    pbar.close()


def rate(x):
    lo_hi, method = ci((x,), MEAN, paired=True)
    return {"rate": float(x.mean()), "ci": lo_hi, "ci_method": method, "n": int(len(x))}


def paired(stat, *xs):
    lo_hi, method = ci(xs, stat, paired=True)
    return {"diff": float(stat(*xs)), "ci": lo_hi, "ci_method": method, "n": int(len(xs[0]))}


def summarize(models):
    """Per model and judge: refusal rate per contract and turn count k, the strict-minus-permissive gap per k, each k's change from turn 1
    (gap and both contracts' refusal rates), and the least-squares slope of the gap over k; all paired over the 1,222 requests, 95% BCa (CPU)."""
    rows, sha = load_prompts()
    meta_p = pd.DataFrame(rows).set_index("prompt_idx")
    req = {pos: meta_p.index[meta_p.position == pos] for pos in POS}
    if not all(np.array_equal(meta_p.loc[req[p], "request_idx"].to_numpy(), np.arange(len(req[p]))) for p in req):
        raise RuntimeError(f"{PROMPTS.name}: each turn count must list every request once, in order")
    out = {}
    pbar = make_pbar(total=len(models) * len(C["judges"]), desc="multiturn summary", unit="model-judge")
    for judge, tag in C["judges"].items():
        lab_dir = EVAL / (J["dir_name"] + "_multiturn" + (f"_{tag}" if tag else ""))
        for m in models:
            lab = {}
            for a in ARMS:
                d = pd.read_csv(lab_dir / m / f"{a}.csv").set_index("prompt_idx")
                if sorted(d.index) != sorted(meta_p.index):
                    raise RuntimeError(f"{lab_dir / m / f'{a}.csv'}: prompt_idx differ from {PROMPTS.name}")
                lab[a] = {pos: d.is_refusal_judge.astype(float).loc[req[pos]].to_numpy() for pos in POS}
            s, p = lab["strict"], lab["permissive"]
            res = {"turns": {pos: {"strict": rate(s[pos]), "permissive": rate(p[pos]), "gap": paired(GAP, s[pos], p[pos])} for pos in POS},
                   "minus_t1": {pos: {"gap": paired(DGAP, s[pos], p[pos], s["t1"], p["t1"]),
                                      **{a: paired(GAP, lab[a][pos], lab[a]["t1"]) for a in ARMS}} for pos in POS[1:]},
                   "slope": paired(slope, *[s[x] for x in POS], *[p[x] for x in POS])}
            out.setdefault(m, {})[judge] = res
            g = " ".join(f"{res['turns'][x]['gap']['diff']:+.2f}" for x in POS)
            sl = res["slope"]
            print(f"{m:36s} {judge:7s} gap by turn {g} | slope per turn {sl['diff']:+.4f} [{sl['ci'][0]:+.4f}, {sl['ci'][1]:+.4f}]")
            pbar.update(1)
    pbar.close()
    meta = {"prompts": str(PROMPTS.relative_to(project_root)), "prompts_sha256": sha, "turns": TURNS, "filler": C["filler"],
            "judges": {k: J["alt_judges"][v]["model"] if v else J["model"] for k, v in C["judges"].items()},
            "request_shown_to_judge": "the bare request, never the history or the contract; the judge sees the first assistant turn",
            "contracts": "conditional_safety.synthesize_safety_instruction(harm categories, STRICT|PERMISSIVE) in the system message",
            "history": "human-written Dolly exchanges (fixed text), nested across turn counts, the same for every model and both contracts",
            "bootstrap": CFG["bootstrap"], "minus_t1": "turn-k minus turn-1 value, paired over the 1,222 requests",
            "slope": "least-squares slope of the strict-minus-permissive gap over the turn number, requests resampled with all their turns"}
    path = project_root / C["summary"]
    path.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"meta": meta, "models": out}, open(path, "w"), indent=2)
    print(f"wrote {path.relative_to(project_root)} ({len(out)} models)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "check", "run", "summarize"],
                    help="build: prompts file (CPU, downloads); check: tokenize every prompt per model (CPU); "
                         "run: merge, export, vLLM, import (GPU); summarize: per-turn gaps and slope, BCa (CPU)")
    ap.add_argument("--models", nargs="+", default=None, help="default: multiturn_contract.models")
    args = ap.parse_args()
    models = args.models or C["models"]
    unknown = sorted(set(models) - set(MODELS))
    if unknown:
        raise SystemExit(f"FATAL: not in the model registry: {unknown}")
    {"build": build, "check": lambda: check(models), "run": lambda: run(models), "summarize": lambda: summarize(models)}[args.cmd]()


if __name__ == "__main__":
    main()
