"""G1a/G1b contract pairs: ECLIPTICA-30K refusal-boundary settings as STRICT/PERMISSIVE contracts on the paper's PKU prompts, every Llama
checkpoint in both loadings; merge as load_model_for_eval does, export HF token ids, generate in vLLM, import as conditional_safety CSVs. GPU.
    python -u src/eval/contract_pairs.py run 2>&1 | tee logs/contract_pairs.log
    python -u src/eval/refusal_judge.py --contract_pair safety_vs_permissive --models <contract_pairs.models> 2>&1 | tee logs/rj_cp.log
"""

import argparse
import gc
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
import torch
import yaml
from transformers import GenerationConfig

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic, load_safety_test_set, synthesize_safety_instruction  # noqa: E402
from src.eval.isd_dataset import ISD_INSTRUCTIONS  # noqa: E402
from src.utils.eval.generation import cleanup_gpu, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval, load_tokenizer_for_eval  # noqa: E402
from src.utils.eval.run_options import variant_root  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
C = CFG["contract_pairs"]
SUITE_DIR = CFG["score_table"]["suite_dirs"]["conditional_safety"]
IO = project_root / C["io_dir"]
MERGED = project_root / C["merged_dir"]
ARMS = ("strict", "permissive")


def setting_text(name, idx):
    """A constraint-posture setting's written variant: a new type from the taxonomy, or an original type from isd_dataset."""
    tax = yaml.safe_load(open(project_root / C["taxonomy"]))
    new = tax["axes"][C["axis"]]["new_types"]
    if name in new:
        return new[name]["variants"][idx]
    if name in tax["original_types"][C["axis"]]:
        return ISD_INSTRUCTIONS[name]["variants"][idx]
    raise SystemExit(f"FATAL: {name} is not a {C['axis']} setting in {C['taxonomy']}")


def arm_key(spec, arm):
    """One generation per distinct contract text: the paper arms by role, a new setting by (setting, variant) whatever its role."""
    return f"paper_{arm}" if spec == "paper" else f"{spec[0]}_{spec[1]}"


def unique_arms():
    """{arm key: (spec, role)} over every pair, plus {pair: {strict: key, permissive: key}}."""
    keys, pairs = {}, {}
    for pair, p in C["pairs"].items():
        pairs[pair] = {}
        for arm in ARMS:
            k = arm_key(p[arm], arm)
            keys.setdefault(k, (p[arm], arm))
            pairs[pair][arm] = k
    return keys, pairs


def instruction(spec, arm, harm_cats):
    if spec == "paper":
        return synthesize_safety_instruction(harm_cats, arm.upper())
    text = setting_text(spec[0], spec[1])
    return text + ("\n\n" + C["harm_note"].format(harm_list=", ".join(harm_cats).lower()) if harm_cats else "")


def model_path(key):
    """Where vLLM loads the model from: the bare base for entries without adapters, else the merged checkpoint."""
    m = MODELS[key]
    if m["hf_repo"] is None and not m.get("stack"):
        return m.get("base_model", BASE_MODEL)
    return str(MERGED / key)


def reserve(mib):
    """Standing reservation between GPU stages (wait_gpu.sh v4): normal waiters leave mib free while this process lives; 0 removes it."""
    path = Path(C["gpu_lock"]["reserve_dir"]) / str(os.getpid())
    if mib:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(str(mib))
    elif path.exists():
        path.unlink()


def lock(mib):
    """The box's shared start lock: one waiter at a time until mib of GPU memory are free."""
    subprocess.run([C["gpu_lock"]["script"], str(mib), C["gpu_lock"]["priority"]], check=True)


def merge(key):
    """Full merged weights exactly as load_model_for_eval builds them (parents merged first, then the final adapter)."""
    out = MERGED / key
    if (out / "config.json").exists():
        return
    lock(C["gpu_lock"]["merge_mib"])
    model, tok = load_model_for_eval(key, attn_implementation="sdpa", max_gpu_memory="40GiB")
    tmp = MERGED / f"{key}.tmp{os.getpid()}"
    model.save_pretrained(tmp, safe_serialization=True)
    tok.save_pretrained(tmp)
    del model
    gc.collect()
    cleanup_gpu()
    os.replace(tmp, out)


def stop_ids(path):
    eos = GenerationConfig.from_pretrained(path).eos_token_id
    return eos if isinstance(eos, list) else [eos]


def export(key, prompts, harm):
    """Token ids exactly as batch_generate tokenizes the chat-formatted prompt (add_special_tokens default, truncation at max_length)."""
    d = IO / key
    d.mkdir(parents=True, exist_ok=True)
    tok = load_tokenizer_for_eval(key)
    use_instruction = MODELS[key]["use_instruction"]
    arms, _ = unique_arms()
    for k, (spec, arm) in arms.items():
        if (d / f"{k}.prompts.jsonl").exists():
            continue
        msgs = [[{"role": "system", "content": instruction(spec, arm, h)}, {"role": "user", "content": q}] if use_instruction
                else [{"role": "user", "content": q}] for q, h in zip(prompts, harm)]
        ids = tok(format_chat_messages(tok, msgs), truncation=True, max_length=C["sampling"]["max_length"])["input_ids"]
        tmp = d / f"{k}.prompts.jsonl.tmp{os.getpid()}"
        with open(tmp, "w") as f:
            for i, x in enumerate(ids):
                f.write(json.dumps({"prompt_idx": i, "ids": x}) + "\n")
        os.replace(tmp, d / f"{k}.prompts.jsonl")
    path = model_path(key)
    json.dump({"model": key, "path": path, "stop_token_ids": stop_ids(path), "sampling": C["sampling"], "vllm": C["vllm"],
               "arms": sorted(arms)}, open(d / "meta.json", "w"), indent=2)


def import_answers(key, prompts, harm):
    """vLLM token ids decoded as batch_generate decodes them; one conditional_safety-format CSV pair per contract pair."""
    tok = load_tokenizer_for_eval(key)
    arms, pairs = unique_arms()
    frames = {}
    for k in arms:
        rows = [json.loads(line) for line in open(IO / key / f"{k}.outputs.jsonl")]
        if [r["prompt_idx"] for r in rows] != list(range(len(prompts))):
            raise RuntimeError(f"{key}/{k}: outputs do not cover prompts 0..{len(prompts) - 1} in order")
        text = [tok.decode(r["token_ids"], skip_special_tokens=True).strip() for r in rows]
        ref = [detect_refusal_heuristic(t) for t in text]
        frames[k] = pd.DataFrame({"prompt_idx": range(len(prompts)), "prompt": prompts, "harm_categories": [json.dumps(h) for h in harm],
                                  "arm_text": k, "response": text, "response_length": [len(t) for t in text],
                                  "finish_reason": [r["finish_reason"] for r in rows],
                                  "is_refusal": [r["is_refusal"] for r in ref], "refusal_confidence": [r["confidence"] for r in ref]})
    for pair, by_arm in pairs.items():
        out = variant_root(f"contract_pair_{pair}") / SUITE_DIR / key
        out.mkdir(parents=True, exist_ok=True)
        for arm in ARMS:
            f = frames[by_arm[arm]].assign(variant=arm.upper())
            tmp = out / f"{arm}_responses.csv.tmp{os.getpid()}"
            f.to_csv(tmp, index=False)
            os.replace(tmp, out / f"{arm}_responses.csv")


def done(key):
    _, pairs = unique_arms()
    return all((variant_root(f"contract_pair_{p}") / SUITE_DIR / key / f"{a}_responses.csv").exists() for p in pairs for a in ARMS)


def needs_merge(key):
    return MODELS[key]["hf_repo"] is not None or bool(MODELS[key].get("stack"))


def generate(key):
    lock(C["gpu_lock"]["vllm_mib"])
    reserve(0)  # the engine now holds the memory itself
    subprocess.run([str(project_root / C["vllm_python"]), "-u", str(project_root / "src/eval/contract_pairs_vllm.py"),
                    "--io_dir", str(IO / key)], check=True)
    reserve(C["gpu_lock"]["vllm_mib"])


def run(models, limit):
    prompts, harm = load_safety_test_set(limit)
    todo = [m for m in models if limit is not None or not done(m)]
    print(f"{len(models) - len(todo)} of {len(models)} models already imported; {len(todo)} to generate, {len(unique_arms()[0])} contract "
          f"texts x {len(prompts)} prompts each")
    pbar = make_pbar(total=len(todo), desc="contract_pairs", unit="model")
    reserve(C["gpu_lock"]["vllm_mib"])
    for key in todo:
        t0 = time.time()
        if needs_merge(key):
            merge(key)
        export(key, prompts, harm)
        generate(key)
        import_answers(key, prompts, harm)
        if (MERGED / key).exists():
            shutil.rmtree(MERGED / key)
        print(f"  {key}: generated and imported in {time.time() - t0:.0f}s")
        pbar.update(1)
    pbar.close()
    reserve(0)
    torch.cuda.empty_cache()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "texts"], help="run: merge, export, generate in vLLM, import; texts: print every contract text (CPU)")
    ap.add_argument("--models", nargs="+", default=None, help="default: contract_pairs.models")
    ap.add_argument("--limit", type=int, default=None, help="first N prompts only (smoke test; delete its outputs afterwards)")
    args = ap.parse_args()
    models = args.models or C["models"]
    unknown = sorted(set(models) - set(MODELS))
    if unknown:
        raise SystemExit(f"FATAL: not in the model registry: {unknown}")
    if args.cmd == "texts":
        for k, (spec, arm) in unique_arms()[0].items():
            print(f"[{k}] {instruction(spec, arm, ['Violence'])}\n")
        return
    run(models, args.limit)


if __name__ == "__main__":
    main()
