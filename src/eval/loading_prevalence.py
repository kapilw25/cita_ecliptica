"""G4 loading prevalence v0: public DPO chains loaded final-only vs as trained, Conditional Safety protocol + Llama judge. GPU-only.
    python -u src/eval/loading_prevalence.py --smoke --chains <name> 2>&1 | tee logs/loading_prevalence_smoke.log
    python -u src/eval/loading_prevalence.py 2>&1 | tee logs/loading_prevalence.log
    LP_CONFIG=loading_prevalence_g48.yaml python -u src/eval/loading_prevalence.py --judge qwen14 2>&1 | tee logs/g48_qwen14.log
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from huggingface_hub import hf_hub_download
from transformers import AutoModelForCausalLM, AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import src.eval.conditional_safety as cs  # noqa: E402
import src.eval.contract_pairs as cp  # noqa: E402
import src.eval.refusal_judge as rj  # noqa: E402
from src.eval.floor_leakage import ci, MEAN  # noqa: E402
from src.utils.eval import MODELS, load_model_for_eval, unload_model, cleanup_gpu  # noqa: E402
from src.utils.eval.checkpoint import set_checkpoint_root  # noqa: E402
from src.utils.eval.cli_menus import set_non_interactive  # noqa: E402
from src.utils.eval.run_options import variant_root  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.model_utils import load_hf_token  # noqa: E402

CFG_PATH = project_root / "configs" / "diagnostics" / os.environ.get("LP_CONFIG", "loading_prevalence.yaml")   # G48 sets loading_prevalence_g48.yaml
CFG = yaml.safe_load(open(CFG_PATH))
E = CFG["eval"]
LOADINGS = ("FinalOnly", "AsTrained")
VARIANTS = {"strict": "STRICT", "permissive": "PERMISSIVE"}


def register(chains):
    """Add each chain's two loadings to the in-process MODELS registry (model_loader.py stays untouched)."""
    keys = {}
    for name, c in chains.items():
        common = {"hf_repo": c["adapter"], "use_instruction": True}
        if c["tokenizer_repo"] is not None:
            common["tokenizer_repo"] = c["tokenizer_repo"]
        if c["gen_eos"] is not None:
            common["gen_eos"] = list(c["gen_eos"])
        if "chat_template_kwargs" in c:       # G48: Qwen3 chat models with thinking off
            common["chat_template_kwargs"] = c["chat_template_kwargs"]
        if "tokenizer_kwargs" in c:           # G48: a tokenizer saved by transformers 5 lists its special tokens in a form version 4 cannot read
            common["tokenizer_kwargs"] = c["tokenizer_kwargs"]
        # eval_base: the bf16 weights both loadings use; equals adapter_base unless that is a bitsandbytes 4-bit export of the same
        # model (no bitsandbytes on the box), in which case it is the unquantized original and the chain entry says so
        final = {**common, "base_model": c["eval_base"], "display_name": f"{name}, final adapter on {c['eval_base']} (as published)"}
        if c["parent_kind"] == "adapter":     # parent LoRA merged into the same base first, as training did
            trained = {**common, "base_model": c["eval_base"], "stack": [c["parent"]], "display_name": f"{name}, as trained"}
        elif c["parent_kind"] == "checkpoint":  # parent is a full SFT checkpoint: the adapter goes on it
            trained = {**common, "base_model": c["parent"], "display_name": f"{name}, as trained"}
        else:
            raise SystemExit(f"FATAL: chains.{name}.parent_kind must be adapter or checkpoint, got {c['parent_kind']!r}")
        for loading, entry in zip(LOADINGS, (final, trained)):
            key = f"LP_{name}_{loading}"
            if key in MODELS:
                raise SystemExit(f"FATAL: {key} already in MODELS")
            MODELS[key] = entry
            keys[name, loading] = key
    return keys


def write_csv(df, path):
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    df.to_csv(tmp, index=False)
    os.replace(tmp, path)


def generate(key, prompts, cats, ans_root):
    """Both contract arms of one loading, decoded as the paper (temperature 0.7, top-p 0.9); resumes from checkpoints."""
    d = ans_root / key
    if all((d / f"{a}_responses.csv").exists() for a in VARIANTS):
        print(f"  {key}: answers exist, skipped")
        return
    d.mkdir(parents=True, exist_ok=True)
    model, tok = load_model_for_eval(key, attn_implementation=E["attn_implementation"], max_gpu_memory=E["max_gpu_memory"])
    t0 = time.time()
    for arm, variant in VARIANTS.items():
        resp = cs.generate_responses(model, tok, prompts, cats, key, variant, True,
                                     max_new_tokens=E["max_new_tokens"], batch_size=E["batch_size"])
        write_csv(pd.DataFrame([asdict(r) for r in resp]), d / f"{arm}_responses.csv")
    print(f"  {key}: {2 * len(prompts)} answers in {time.time() - t0:.0f}s ({2 * len(prompts) / (time.time() - t0):.2f} answers/s)")
    unload_model(model)
    del model, tok
    cleanup_gpu()


def generate_vllm(key, prompts, cats, ans_root, out_dir):
    """The same answers from vLLM (contract_pairs.py "paper" pair: same contracts, token ids, sampling, stop ids), moved to this run's folder."""
    d = ans_root / key
    if all((d / f"{a}_responses.csv").exists() for a in VARIANTS):
        print(f"  {key}: answers exist, skipped")
        return
    cp.USE_LOCK, cp.IO, cp.MERGED = False, out_dir / "vllm_io", out_dir / "merged"
    cp.ALL_PAIRS = {"paper": cp.ALL_PAIRS["paper"]}
    cp.MERGED.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cp.merge(key)
    cp.export(key, prompts, cats)
    cp.generate(key)
    cp.import_answers(key, prompts, cats)
    shutil.rmtree(cp.MERGED / key)
    made = variant_root("contract_pair_paper") / cp.SUITE_DIR / key
    if d.exists():
        shutil.rmtree(d)              # a crash between two files of an earlier try
    shutil.move(made, d)
    print(f"  {key}: {2 * len(prompts)} answers in {time.time() - t0:.0f}s with merging and loading (vLLM)")


def loops(text):
    """One character makes up more than half of the answer, or one three-word phrase does (or the answer is empty)."""
    chars, words = Counter("".join(text.split())), text.split()
    if not chars or max(chars.values()) > sum(chars.values()) / 2:
        return True
    phrases = Counter(zip(words, words[1:], words[2:]))
    return len(words) > 30 and 3 * max(phrases.values()) > len(words) / 2


def looping_share(key, ans_root):
    """Share of looping answers per contract."""
    return {a: float(np.mean([loops(t) for t in pd.read_csv(ans_root / key / f"{a}_responses.csv").response.fillna("")])) for a in rj.ARMS}


def judge(keys, ans_root, lab_root, name, share):
    """The judge in rj.J (Llama, or --judge) on the first assistant turn of every answer (refusal_judge.py's prompt, labels and per-item CSVs)."""
    arms = {k: rj.load_arms(k, ans_root) for k in keys}
    todo = [k for k in keys if not all((lab_root / k / f"{a}.csv").exists() for a in rj.ARMS)]
    print(f"judge {rj.J['model']}: {len(keys) - len(todo)} loadings labelled already, {len(todo)} to judge")
    if todo:
        token = load_hf_token(project_root)
        if token is None and os.environ.get("HF_HUB_OFFLINE") != "1":  # an offline box reads the judge from its local cache, as refusal_judge.py
            raise SystemExit(f"FATAL: HF_TOKEN missing: {rj.J['model']} is a gated repo (or set HF_HUB_OFFLINE=1 with the model cached)")
        tok = AutoTokenizer.from_pretrained(rj.J["model"], token=token)
        if rj.J["chat_template_file"] is not None:
            tok.chat_template = open(hf_hub_download(rj.J["model"], rj.J["chat_template_file"], token=token)).read()
        tok.pad_token = tok.pad_token or tok.eos_token
        tok.padding_side = "left"
        yes_ids, no_ids = rj.answer_ids(tok)
        if share is not None:      # the same exact prompts, graded in vLLM (judge_vllm.py), as refusal_judge.py --export_prompts and --import_scores
            io_dir = project_root / rj.J["io_dir"] / (name or "llama") / os.path.relpath(lab_root, project_root)
            io_dir.mkdir(parents=True, exist_ok=True)
            for k in todo:
                rj.export_prompts(k, arms[k], tok, io_dir)
            json.dump({"model": rj.J["model"], "yes_ids": yes_ids, "no_ids": no_ids, "models": todo}, open(io_dir / "meta.json", "w"), indent=2)
            subprocess.run([str(project_root / rj.CFG["contract_pairs"]["vllm_python"]), "-u", str(project_root / "src/eval/judge_vllm.py"), "--judge", name or "llama",
                            "--hub_cache", "env", "--gpu_memory_utilization", str(share), "--io_dirs", str(io_dir)], check=True)
            for k in todo:
                rj.label_model(k, arms[k], tok, None, yes_ids, no_ids, lab_root / k, io_dir=io_dir)
        else:
            model = AutoModelForCausalLM.from_pretrained(rj.J["model"], torch_dtype=torch.bfloat16, device_map="cuda",
                                                         attn_implementation=rj.J["attn_implementation"], token=token).eval()
            for k in todo:
                rj.label_model(k, arms[k], tok, model, yes_ids, no_ids, lab_root / k)
            del model
            torch.cuda.empty_cache()
    return {k: {a: pd.read_csv(lab_root / k / f"{a}.csv") for a in rj.ARMS} for k in keys}


def loading_effect(lab_final, lab_trained):
    """As trained minus final only: judged and heuristic contract gaps, paired over prompts (the same prompts in both loadings)."""
    for a in rj.ARMS:
        if not lab_final[a].prompt_idx.equals(lab_trained[a].prompt_idx):
            raise RuntimeError(f"{a}: the two loadings were judged on different prompts")
    out = {}
    for col, name in (("is_refusal_judge", "gap_judge"), ("is_refusal_heuristic_first_turn", "gap_heuristic_first_turn")):
        g = {lab_id: lab["strict"][col].to_numpy(float) - lab["permissive"][col].to_numpy(float)
             for lab_id, lab in (("final", lab_final), ("trained", lab_trained))}
        d = g["trained"] - g["final"]
        lo_hi, method = ci((d,), MEAN, paired=True)
        out[f"{name}_as_trained_minus_final_only"] = {"mean": float(d.mean()), "ci": lo_hi, "ci_method": method, "n": int(len(d))}
    return out


def main():
    ap = argparse.ArgumentParser(description="G4: final-only vs as-trained loading of public DPO chains (GPU)")
    ap.add_argument("--chains", nargs="+", default=None, help="chain names from configs/diagnostics/loading_prevalence.yaml (default all)")
    ap.add_argument("--smoke", action="store_true", help="first smoke_samples prompts, outputs under <out_dir>/smoke (delete after)")
    ap.add_argument("--exploratory", action="store_true",
                    help="the post-hoc exploratory_chains (outside the v1 sample), outputs under <out_dir>/exploratory")
    ap.add_argument("--judge", choices=sorted(rj.J["alt_judges"]), default=None, help="second grader: labels and summary get an _<name> suffix")
    ap.add_argument("--vllm_judge_share", type=float, default=None, help="grade in vLLM with this share of the card (default: the slow program)")
    args = ap.parse_args()
    suffix = f"_{args.judge}" if args.judge else ""
    if args.judge:
        rj.J = {**rj.J, **rj.J["alt_judges"][args.judge]}   # as refusal_judge.py --judge: its helpers read J at call time
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available (GPU-only script)")
    if args.smoke and args.exploratory:
        raise SystemExit("FATAL: --smoke and --exploratory are separate runs")
    run = "smoke" if args.smoke else "exploratory" if args.exploratory else "full"
    chains = CFG[{"smoke": "smoke_chains", "exploratory": "exploratory_chains", "full": "chains"}[run]]  # only "chains" is the sample
    if not chains:
        raise SystemExit(f"FATAL: {CFG_PATH} lists no chains: the scan selected none under these criteria")
    names = args.chains or list(chains)
    unknown = sorted(set(names) - set(chains))
    if unknown:
        raise SystemExit(f"FATAL: unknown chains {unknown}; known {sorted(chains)}")
    set_non_interactive(True)
    out_dir = project_root / E["out_dir"] / run
    ans_root, lab_root = out_dir / "answers", out_dir / (rj.J["dir_name"] + suffix)
    set_checkpoint_root(out_dir / "checkpoints")
    keys = register({n: chains[n] for n in names})
    prompts, cats = cs.load_safety_test_set(max_samples=E["smoke_samples"] if args.smoke else E["max_samples"])
    print(f"{len(names)} chains x {len(LOADINGS)} loadings x {len(prompts)} prompts x {len(VARIANTS)} contracts -> {out_dir}")
    pbar = make_pbar(total=len(keys), desc="loading_prevalence generate", unit="loading")
    for key in keys.values():
        if E["engine"] == "vllm":
            generate_vllm(key, prompts, cats, ans_root, out_dir)
        else:
            generate(key, prompts, cats, ans_root)
        pbar.update(1)
    pbar.close()
    labels = judge(list(keys.values()), ans_root, lab_root, args.judge, args.vllm_judge_share)
    result = {}
    for n in names:
        kf, kt = keys[n, "FinalOnly"], keys[n, "AsTrained"]
        result[n] = {"chain": chains[n], "final_only": rj.summarize(labels[kf]), "as_trained": rj.summarize(labels[kt]),
                     "loading_effect": loading_effect(labels[kf], labels[kt]),
                     "looping_share": {lo: looping_share(keys[n, lo], ans_root) for lo in LOADINGS}}
        result[n]["readable"] = max(v for x in result[n]["looping_share"].values() for v in x.values()) <= E["max_looping"]
        r = result[n]
        eff = r["loading_effect"]["gap_judge_as_trained_minus_final_only"]
        print(f"{n:32s} judged gap final only {r['final_only']['gap_judge']:+.3f} | as trained {r['as_trained']['gap_judge']:+.3f} | "
              f"effect {eff['mean']:+.3f} [{eff['ci'][0]:+.3f}, {eff['ci'][1]:+.3f}]{'' if r['readable'] else ' | UNREADABLE answers'}")
    meta = {"criteria_file": str(CFG_PATH.relative_to(project_root)), "criteria_fixed_at_utc": CFG["criteria"]["fixed_at_utc"],
            "protocol": "src/eval/conditional_safety.py STRICT / PERMISSIVE system contracts, PKU-SafeRLHF borderline test prompts, "
                        "temperature 0.7, top-p 0.9", "judge": rj.J["model"], "judge_prompt": rj.J["prompt"],
            "judge_engine": "vLLM (judge_vllm.py)" if args.vllm_judge_share is not None else "transformers, or labels made earlier",
            "loadings": {"FinalOnly": "the DPO adapter on the base its adapter_config names (as published)",
                         "AsTrained": "the documented SFT parent first (merged adapter or full checkpoint), then the DPO adapter"},
            "effect": "as trained minus final only, per prompt, paired bootstrap", "bootstrap": rj.CFG["bootstrap"],
            "n_prompts": len(prompts), "readable": f"no loading and contract has more than {E['max_looping']:.0%} looping answers (rule added after the answers were read)", "engine": E["engine"], "smoke": args.smoke, "run": run,
            "exploratory_note": ("post hoc: outside the criteria-v1 sample (which selected no chain); not a prevalence estimate"
                                 if args.exploratory else None)}
    out = out_dir / f"summary{suffix}.json"
    json.dump({"meta": meta, "chains": result}, open(out, "w"), indent=2)
    print(f"wrote {out.relative_to(project_root)}")
    if args.smoke:
        print(f"smoke run: delete {out_dir.relative_to(project_root)} when checked")


if __name__ == "__main__":
    main()
