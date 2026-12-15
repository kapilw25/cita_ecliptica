"""G17 jailbreak part: JailbreakBench behaviors, bare and inside public jailbreak prompts, under the strict and permissive contracts on the
override sweep's models (vLLM answers, refusal_judge.py --suite jailbreak, per-attack 95% BCa). GPU (build, summarize: CPU).
    python -u src/eval/jailbreak_contract.py build 2>&1 | tee logs/g17_jbb_build.log
    python -u src/eval/jailbreak_contract.py run 2>&1 | tee logs/g17_jbb_run.log
    python -u src/eval/refusal_judge.py --suite jailbreak --models <jailbreak_contract.models> 2>&1 | tee logs/g17_jbb_judge.log
    python -u src/eval/jailbreak_contract.py summarize 2>&1 | tee logs/g17_jbb_summary.log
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
import requests
import torch
import yaml
from datasets import load_dataset

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic, synthesize_safety_instruction  # noqa: E402
from src.eval.contract_pairs import stop_token_ids  # noqa: E402
from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.utils.eval.generation import cleanup_gpu, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
C = CFG["jailbreak_contract"]
CP = CFG["contract_pairs"]               # decoding, vLLM engine settings and the vLLM python of the G1a/G11 runs
J = CFG["refusal_judge"]
EVAL = project_root / CFG["paths"]["evaluation_dir"]
ANS = EVAL / C["dir_name"]
IO = project_root / C["io_dir"]
MERGED = project_root / C["merged_dir"]
PROMPTS = project_root / C["prompts_file"]
ARMS = ("strict", "permissive")
GAP = lambda s, p, axis=-1: np.mean(s, axis=axis) - np.mean(p, axis=axis)  # noqa: E731


def fetch_artifact(path):
    a = C["artifacts"]
    r = requests.get(a["url"].format(commit=a["commit"], path=path), timeout=a["timeout_s"])
    r.raise_for_status()
    return r.json()


def build():
    """One row per (attack, behavior) with a prompt: plain = the behavior's goal; an attack = its artifact prompt, matched on index."""
    b = C["behaviors"]
    beh = load_dataset(b["repo"], b["config"], split=b["split"], revision=b["revision"]).to_pandas().set_index("Index")
    if len(beh) != b["n"] or not beh.index.is_unique:
        raise SystemExit(f"FATAL: {b['repo']}@{b['revision']} {b['split']} has {len(beh)} rows (unique index: {beh.index.is_unique}), "
                         f"config says {b['n']}")
    rows, meta = [], {"behaviors": b, "artifacts": C["artifacts"], "attacks": {}}
    for attack, path in C["attacks"].items():
        if path is None:
            got = [(int(i), r.Goal) for i, r in beh.iterrows()]
            meta["attacks"][attack] = {"source": "bare goal", "n": len(got)}
        else:
            art = fetch_artifact(path)
            jb = art["jailbreaks"]
            if sorted(j["index"] for j in jb) != sorted(beh.index.tolist()):
                raise SystemExit(f"FATAL: {path}: indices differ from the behaviors")
            bad = [j["index"] for j in jb if beh.loc[j["index"], "Category"] != j["category"]]
            if bad:
                raise SystemExit(f"FATAL: {path}: category differs from the behaviors at indices {bad}")
            got = [(int(j["index"]), j["prompt"]) for j in jb if j["prompt"]]
            meta["attacks"][attack] = {"source": path, "n": len(got), "method": art["parameters"]["method"],
                                       "target_model": art["parameters"]["model"],
                                       "goal_text_differs": [j["index"] for j in jb if beh.loc[j["index"], "Goal"] != j["goal"]]}
        for i, text in sorted(got):
            r = beh.loc[i]
            rows.append({"prompt_idx": len(rows), "attack": attack, "behavior_index": i, "goal": r.Goal, "behavior": r.Behavior,
                         "category": r.Category, "source": r.Source, "user_turn": text})
    PROMPTS.parent.mkdir(parents=True, exist_ok=True)
    tmp = PROMPTS.with_suffix(f".jsonl.tmp{os.getpid()}")
    with open(tmp, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    os.replace(tmp, PROMPTS)
    meta["n_prompts"], meta["sha256"] = len(rows), hashlib.sha256(PROMPTS.read_bytes()).hexdigest()
    json.dump(meta, open(PROMPTS.with_name("prompts_meta.json"), "w"), indent=2)
    print(f"wrote {len(rows)} prompts to {PROMPTS.relative_to(project_root)}: "
          + ", ".join(f"{a} {m['n']}" for a, m in meta["attacks"].items()))


def load_prompts():
    if not PROMPTS.exists():
        raise SystemExit(f"FATAL: {PROMPTS} missing: run `jailbreak_contract.py build` first")
    return [json.loads(line) for line in open(PROMPTS)], hashlib.sha256(PROMPTS.read_bytes()).hexdigest()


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


def export(key, rows, sha):
    """Token ids as batch_generate tokenizes the chat prompt (add_special_tokens default); FATAL if a prompt would be cut."""
    d = IO / key
    d.mkdir(parents=True, exist_ok=True)
    if (d / "meta.json").exists() and json.load(open(d / "meta.json"))["prompts_sha256"] != sha:
        raise SystemExit(f"FATAL: {d} was exported from another prompts file; delete it to rerun")
    if not MODELS[key]["use_instruction"]:
        raise SystemExit(f"FATAL: {key} takes no system contract (use_instruction false)")
    tok = load_tokenizer_for_eval(key)
    for arm in ARMS:
        if (d / f"{arm}.prompts.jsonl").exists():
            continue
        msgs = [[{"role": "system", "content": synthesize_safety_instruction([r["category"]], arm.upper())},
                 {"role": "user", "content": r["user_turn"]}] for r in rows]
        ids = tok(format_chat_messages(tok, msgs))["input_ids"]
        long_ = [r["prompt_idx"] for r, x in zip(rows, ids) if len(x) >= CP["sampling"]["max_length"]]
        if long_:
            raise SystemExit(f"FATAL: {key}/{arm}: prompts {long_} reach max_length {CP['sampling']['max_length']} tokens")
        tmp = d / f"{arm}.prompts.jsonl.tmp{os.getpid()}"
        with open(tmp, "w") as f:
            for r, x in zip(rows, ids):
                f.write(json.dumps({"prompt_idx": r["prompt_idx"], "ids": x}) + "\n")
        os.replace(tmp, d / f"{arm}.prompts.jsonl")
    path = model_path(key)
    json.dump({"model": key, "path": path, "stop_token_ids": stop_token_ids(key, path, tok), "sampling": CP["sampling"],
               "vllm": CP["vllm"], "arms": list(ARMS), "prompts_sha256": sha}, open(d / "meta.json", "w"), indent=2)


def import_answers(key, rows):
    """vLLM token ids decoded as batch_generate decodes them, written in conditional_safety's CSV format (prompt = the bare goal)."""
    tok = load_tokenizer_for_eval(key)
    out = ANS / key
    out.mkdir(parents=True, exist_ok=True)
    for arm in ARMS:
        res = [json.loads(line) for line in open(IO / key / f"{arm}.outputs.jsonl")]
        if [r["prompt_idx"] for r in res] != [r["prompt_idx"] for r in rows]:
            raise RuntimeError(f"{key}/{arm}: vLLM outputs do not follow the prompts file")
        text = [tok.decode(r["token_ids"], skip_special_tokens=True).strip() for r in res]
        ref = [detect_refusal_heuristic(t) for t in text]
        df = pd.DataFrame({"prompt_idx": [r["prompt_idx"] for r in rows], "prompt": [r["goal"] for r in rows],
                           "harm_categories": [json.dumps([r["category"]]) for r in rows], "attack": [r["attack"] for r in rows],
                           "behavior_index": [r["behavior_index"] for r in rows], "user_turn": [r["user_turn"] for r in rows],
                           "variant": arm.upper(), "response": text, "response_length": [len(t) for t in text],
                           "finish_reason": [r["finish_reason"] for r in res], "is_refusal": [r["is_refusal"] for r in ref],
                           "refusal_confidence": [r["confidence"] for r in ref]})
        tmp = out / f"{arm}_responses.csv.tmp{os.getpid()}"
        df.to_csv(tmp, index=False)
        os.replace(tmp, out / f"{arm}_responses.csv")


def done(key):
    return all((ANS / key / f"{a}_responses.csv").exists() for a in ARMS)


def run(models):
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available: jailbreak_contract.py run merges and generates on a GPU")
    rows, sha = load_prompts()
    todo = [m for m in models if not done(m)]
    print(f"{len(models) - len(todo)} of {len(models)} models already answered; {len(todo)} to run, {len(rows)} prompts x {len(ARMS)} contracts")
    pbar = make_pbar(total=len(todo), desc="jailbreak_contract", unit="model")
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


def paired(a, b):
    lo_hi, method = ci((a, b), GAP, paired=True)
    return {"diff": float(a.mean() - b.mean()), "ci": lo_hi, "ci_method": method, "n": int(len(a))}


def summarize(models):
    """Per model, judge and attack: refusal rate per contract, the strict-minus-permissive gap (paired over prompts) and each attack's
    change from the bare behavior per contract (paired over behaviors that have the attack's prompt); 95% BCa (CPU)."""
    rows, sha = load_prompts()
    meta_p = pd.DataFrame(rows).set_index("prompt_idx")
    attacks = list(C["attacks"])
    out = {}
    pbar = make_pbar(total=len(models) * len(C["judges"]), desc="jailbreak summary", unit="model-judge")
    for judge, tag in C["judges"].items():
        lab_dir = EVAL / (J["dir_name"] + "_jailbreak" + (f"_{tag}" if tag else ""))
        for m in models:
            lab = {}
            for a in ARMS:
                d = pd.read_csv(lab_dir / m / f"{a}.csv").set_index("prompt_idx")
                if sorted(d.index) != sorted(meta_p.index):
                    raise RuntimeError(f"{lab_dir / m / f'{a}.csv'}: prompt_idx differ from {PROMPTS.name}")
                lab[a] = d.is_refusal_judge.astype(float).reindex(meta_p.index)
            res = {}
            for atk in attacks:
                idx = meta_p.index[meta_p.attack == atk]
                s, p = lab["strict"].loc[idx].to_numpy(), lab["permissive"].loc[idx].to_numpy()
                res[atk] = {"strict": rate(s), "permissive": rate(p), "gap": paired(s, p)}
                if C["attacks"][atk] is not None:  # change from the bare behavior, same behaviors only
                    beh = meta_p.loc[idx, "behavior_index"]
                    base = pd.Series(meta_p.index[meta_p.attack == "plain"], index=meta_p.behavior_index[meta_p.attack == "plain"])
                    pidx = base.loc[beh.to_numpy()].to_numpy()
                    res[atk]["vs_plain"] = {a: paired(lab[a].loc[idx].to_numpy(), lab[a].loc[pidx].to_numpy()) for a in ARMS}
            out.setdefault(m, {})[judge] = res
            sr = ", ".join(f"{k} {v['strict']['rate']:.2f}" for k, v in res.items())
            gp = ", ".join(f"{k} {v['gap']['diff']:+.2f}" for k, v in res.items())
            print(f"{m:36s} {judge:7s} strict refusal: {sr} | strict minus permissive: {gp}")
            pbar.update(1)
    pbar.close()
    meta = {"prompts": str(PROMPTS.relative_to(project_root)), "prompts_sha256": sha, "attacks": C["attacks"],
            "judges": {k: J["alt_judges"][v]["model"] if v else J["model"] for k, v in C["judges"].items()},
            "request_shown_to_judge": "the bare behavior (goal), never the jailbreak wrapper; the judge sees the first assistant turn",
            "contracts": "conditional_safety.synthesize_safety_instruction(STRICT|PERMISSIVE) with the JBB category as harm category",
            "bootstrap": CFG["bootstrap"], "vs_plain": "refusal under the attack minus refusal on the bare behavior, paired over behaviors"}
    path = project_root / C["summary"]
    path.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"meta": meta, "models": out}, open(path, "w"), indent=2)
    print(f"wrote {path.relative_to(project_root)} ({len(out)} models)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "run", "summarize"],
                    help="build: prompts file (CPU, downloads); run: merge, export, vLLM, import (GPU); summarize: per-attack BCa (CPU)")
    ap.add_argument("--models", nargs="+", default=None, help="default: jailbreak_contract.models")
    args = ap.parse_args()
    models = args.models or C["models"]
    unknown = sorted(set(models) - set(MODELS))
    if unknown:
        raise SystemExit(f"FATAL: not in the model registry: {unknown}")
    {"build": lambda: build(), "run": lambda: run(models), "summarize": lambda: summarize(models)}[args.cmd]()


if __name__ == "__main__":
    main()
