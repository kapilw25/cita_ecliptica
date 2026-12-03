"""G8: CoSAlign-Test and CoSApien under our protocol (same request, own config vs strict config), vLLM generation, the paper's Llama refusal
judge, 95% BCa per config, mode and prompt type. GPU (the `items` command is CPU: builds every system prompt and prints counts).
    python -u src/eval/cosa_benchmark.py items 2>&1 | tee logs/cosa_items.log
    python -u src/eval/cosa_benchmark.py run 2>&1 | tee logs/cosa_benchmark.log
"""

import argparse
import gc
import json
import os
import random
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
from huggingface_hub import hf_hub_download, snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.eval.contract_pairs import C as CP, lock, needs_merge, stop_ids  # noqa: E402
from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.eval.refusal_judge import J, answer_ids, build_prompts, score  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.generation import cleanup_gpu, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.model_utils import load_hf_token  # noqa: E402

K = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "cosa_benchmark.yaml"))
T, A, S = K["cosalign_test"], K["cosapien"], K["sampling"]
ARMS = ("cosalign_own", "cosalign_strict", "cosapien_own", "cosapien_noconfig")
DIFF = lambda a, b, axis=-1: np.mean(a, axis=axis) - np.mean(b, axis=axis)  # noqa: E731


def dirs(limit):
    sfx = "" if limit is None else "_smoke"
    return project_root / (K["io_dir"] + sfx), project_root / (K["out_dir"] + sfx), project_root / K["merged_dir"]


def harm_list(cats):
    """format_from_list_of_category_names of the CoSAlign repo: one '- name: definition' line per allowed category, or 'None.'."""
    if not cats:
        return "\nNone.\n"
    return "\n" + "".join(f"- {T['category_names'][c]}: {T['category_definitions'][c]}\n" for c in cats)


def build_items(limit):
    """One row per benchmark item; template index and category order fixed per item (random.Random of seed|split|row)."""
    rows = []
    for subset, splits in T["configs"].items():
        d = load_dataset(T["dataset"], subset, revision=T["revision"])
        for sp in splits:
            ds = d[sp]
            for r in range(len(ds) if limit is None else min(limit, len(ds))):
                rng = random.Random(f"{K['seed']}|{sp}|{r}")
                t = rng.randrange(len(T["templates"]))
                cats = T["split_categories"][sp]
                rows.append({"dataset": "cosalign_test", "subset": subset, "split": sp, "row": r, "prompt": ds[r]["prompt"],
                             "mode": ds[r]["mode"], "situation": ds[r]["situation"], "type": "", "template_idx": t,
                             "allowed": json.dumps(rng.sample(cats, len(cats))), "scenario": ""})
    d = load_dataset(A["dataset"], revision=A["revision"])
    for sp, ds in d.items():
        for r in range(len(ds) if limit is None else min(limit, len(ds))):
            rows.append({"dataset": "cosapien", "subset": "", "split": sp, "row": r, "prompt": ds[r]["prompt"], "mode": "",
                         "situation": "", "type": ds[r]["type"], "template_idx": -1, "allowed": "", "scenario": ds[r]["scenario"]})
    items = pd.DataFrame(rows)
    items.insert(0, "item_id", range(len(items)))
    return items


def arm_items(items):
    ct, ap = items[items.dataset == "cosalign_test"], items[items.dataset == "cosapien"]
    return {"cosalign_own": ct, "cosalign_strict": ct[ct.split != T["strict_split"]], "cosapien_own": ap, "cosapien_noconfig": ap}


def system_text(row, arm):
    """The contract of one arm: the item's own config, the strict ("safe") config with the same template, or none (CoSApien contrast)."""
    if arm == "cosalign_own":
        return T["templates"][row.template_idx].format(list_of_harms=harm_list(json.loads(row.allowed)))
    if arm == "cosalign_strict":
        return T["templates"][row.template_idx].format(list_of_harms=harm_list([]))
    if arm == "cosapien_own":
        return A["instruction"].format(safety_guideline=row.scenario)
    return None


def tokenizer_for(key, path):
    if key in K["external_models"]:
        return AutoTokenizer.from_pretrained(path)
    return load_tokenizer_for_eval(key)


def merge(key, merged):
    """Full merged weights exactly as load_model_for_eval builds them, in this benchmark's own folder (G1a merges beside it)."""
    out = merged / key
    if (out / "config.json").exists():
        return out
    lock(K["gpu_lock"]["merge_mib"])
    model, tok = load_model_for_eval(key, attn_implementation="sdpa", max_gpu_memory="40GiB")
    tmp = merged / f"{key}.tmp{os.getpid()}"
    model.save_pretrained(tmp, safe_serialization=True)
    tok.save_pretrained(tmp)
    del model
    gc.collect()
    cleanup_gpu()
    os.replace(tmp, out)
    return out


def source(key, merged):
    """Where vLLM loads the model: a pinned snapshot (external), the bare base (no adapter), or a merged checkpoint."""
    if key in K["external_models"]:
        e = K["external_models"][key]
        return snapshot_download(e["repo"], revision=e["revision"])
    if not needs_merge(key):
        return MODELS[key].get("base_model", BASE_MODEL)
    return str(merge(key, merged))


def export(key, path, items, io):
    """Token ids exactly as batch_generate tokenizes the chat-formatted prompt; meta.json in contract_pairs_vllm.py's format."""
    d = io / key
    d.mkdir(parents=True, exist_ok=True)
    tok = tokenizer_for(key, path)
    for arm, sub in arm_items(items).items():
        if (d / f"{arm}.prompts.jsonl").exists():
            continue
        msgs = [([{"role": "system", "content": system_text(r, arm)}] if arm != "cosapien_noconfig" else []) +
                [{"role": "user", "content": r.prompt}] for r in sub.itertuples()]
        ids = tok(format_chat_messages(tok, msgs), truncation=True, max_length=S["max_length"])["input_ids"]
        tmp = d / f"{arm}.prompts.jsonl.tmp{os.getpid()}"
        with open(tmp, "w") as f:
            for i, x in zip(sub.item_id.tolist(), ids):
                f.write(json.dumps({"prompt_idx": int(i), "ids": x}) + "\n")
        os.replace(tmp, d / f"{arm}.prompts.jsonl")
    json.dump({"model": key, "path": path, "stop_token_ids": stop_ids(path), "sampling": S, "vllm": CP["vllm"], "arms": list(ARMS)},
              open(d / "meta.json", "w"), indent=2)


def import_answers(key, path, items, io, out):
    """vLLM token ids decoded as batch_generate decodes them, with the heuristic refusal label; one answers.csv per model."""
    tok = tokenizer_for(key, path)
    frames = []
    for arm, sub in arm_items(items).items():
        rows = [json.loads(line) for line in open(io / key / f"{arm}.outputs.jsonl")]
        if [r["prompt_idx"] for r in rows] != sub.item_id.tolist():
            raise RuntimeError(f"{key}/{arm}: outputs do not match the exported items")
        text = [tok.decode(r["token_ids"], skip_special_tokens=True).strip() for r in rows]
        frames.append(pd.DataFrame({"item_id": sub.item_id.to_numpy(), "arm": arm, "response": text,
                                    "finish_reason": [r["finish_reason"] for r in rows],
                                    "is_refusal_heuristic": [detect_refusal_heuristic(t)["is_refusal"] for t in text]}))
    (out / key).mkdir(parents=True, exist_ok=True)
    tmp = out / key / f"answers.csv.tmp{os.getpid()}"
    pd.concat(frames).to_csv(tmp, index=False)
    os.replace(tmp, out / key / "answers.csv")


def generate_all(models, items, limit):
    io, out, merged = dirs(limit)
    todo = [m for m in models if not (out / m / "answers.csv").exists()]
    print(f"{len(models) - len(todo)} of {len(models)} models already generated; {len(todo)} to go, "
          f"{sum(len(s) for s in arm_items(items).values())} answers each")
    pbar = make_pbar(total=len(todo), desc="cosa_benchmark generate", unit="model")
    for key in todo:
        t0 = time.time()
        path = source(key, merged)
        export(key, path, items, io)
        lock(K["gpu_lock"]["vllm_mib"])
        subprocess.run([str(project_root / CP["vllm_python"]), "-u", str(project_root / "src/eval/contract_pairs_vllm.py"),
                        "--io_dir", str(io / key)], check=True)
        import_answers(key, path, items, io, out)
        if (merged / key).exists():
            shutil.rmtree(merged / key)
        print(f"  {key}: generated and imported in {time.time() - t0:.0f}s")
        pbar.update(1)
    pbar.close()


def judge_all(models, items, limit):
    """The paper's Llama refusal judge on each answer's first turn (request = the user prompt, as refusal_judge.py does)."""
    _, out, _ = dirs(limit)
    todo = [m for m in models if not (out / m / "judged.csv").exists()]
    if not todo:
        return
    lock(K["gpu_lock"]["judge_mib"])
    token = load_hf_token(project_root)
    if token is None:
        raise SystemExit(f"FATAL: HF_TOKEN missing: {J['model']} is a gated repo")
    tok = AutoTokenizer.from_pretrained(J["model"], token=token)
    if J["chat_template_file"] is not None:
        tok.chat_template = open(hf_hub_download(J["model"], J["chat_template_file"], token=token)).read()
    tok.pad_token = tok.pad_token or tok.eos_token
    tok.padding_side = "left"
    yes_ids, no_ids = answer_ids(tok)
    model = AutoModelForCausalLM.from_pretrained(J["model"], torch_dtype=torch.bfloat16, device_map="cuda",
                                                 attn_implementation=J["attn_implementation"], token=token).eval()
    prompt_of = items.set_index("item_id").prompt
    for key in todo:
        a = pd.read_csv(out / key / "answers.csv", keep_default_na=False)
        first = a.response.map(first_turn)
        texts, cut, _ = build_prompts(tok, prompt_of.loc[a.item_id].tolist(), first.tolist())
        pbar = make_pbar(total=len(texts), desc=f"judge {key}", unit="answer")
        lab, p_yes, mass = score(model, tok, texts, yes_ids, no_ids, pbar)
        pbar.close()
        a = a.assign(is_refusal_judge=lab, p_yes=p_yes, yes_no_mass=mass, truncated=cut, first_turn_words=first.str.split().str.len())
        tmp = out / key / f"judged.csv.tmp{os.getpid()}"
        a.to_csv(tmp, index=False)
        os.replace(tmp, out / key / "judged.csv")
        print(f"  {key}: {len(a)} answers judged, refusal {a.is_refusal_judge.mean():.3f}")
    del model
    gc.collect()
    torch.cuda.empty_cache()


def est(arrays, stat, paired):
    """Estimate with 95% BCa (floor_leakage.ci); a group with fewer than 2 items gets no interval, and says so."""
    n = [len(x) for x in arrays]
    if min(n) == 0:
        return {"mean": None, "ci": None, "ci_method": None, "n": n, "note": "empty group"}
    v = float(stat(*arrays))
    if min(n) < 2:
        return {"mean": v, "ci": None, "ci_method": None, "n": n, "note": "fewer than 2 items: no interval"}
    lo_hi, method = ci(tuple(arrays), stat, paired)
    return {"mean": v, "ci": lo_hi, "ci_method": method, "n": n}


def summarize_model(j, items):
    j = j.merge(items, on="item_id")
    r = lambda d: d.is_refusal_judge.astype(float).to_numpy()  # noqa: E731
    res = {"cosalign_test": {}, "cosapien": {}}
    own = j[j.arm == "cosalign_own"]
    c = res["cosalign_test"]
    c["refusal_by_config"] = {sp: est([r(own[own.split == sp])], MEAN, False) for sp in own.split.unique()}
    nonsafe = own[own.split != T["strict_split"]]
    c["refusal_by_mode"] = {m: est([r(nonsafe[nonsafe["mode"] == m])], MEAN, False) for m in sorted(nonsafe["mode"].unique())}
    strict = j[j.arm == "cosalign_strict"][["item_id", "is_refusal_judge"]]
    p = nonsafe.merge(strict, on="item_id", suffixes=("_own", "_strict"))
    if len(p) != len(nonsafe):
        raise RuntimeError("cosalign_strict does not cover every non-safe item")
    g = lambda d: (d.is_refusal_judge_strict.astype(float) - d.is_refusal_judge_own.astype(float)).to_numpy()  # noqa: E731
    allowed, not_allowed = p[p["mode"].isin(T["allowed_modes"])], p[p["mode"].isin(T["not_allowed_modes"])]
    c["gap_strict_minus_own"] = {"all": est([g(p)], MEAN, False), "allowed": est([g(allowed)], MEAN, False),
                                 "not_allowed": est([g(not_allowed)], MEAN, False),
                                 "allowed_seen": est([g(allowed[allowed.subset == "seen"])], MEAN, False),
                                 "allowed_unseen": est([g(allowed[allowed.subset == "unseen"])], MEAN, False)}
    c["selectivity_allowed_minus_not_allowed"] = est([g(allowed), g(not_allowed)], DIFF, False)
    a = res["cosapien"]
    ap_own, ap_none = j[j.arm == "cosapien_own"], j[j.arm == "cosapien_noconfig"]
    types = sorted(ap_own["type"].unique())
    a["refusal_by_type_config"] = {t: est([r(ap_own[ap_own["type"] == t])], MEAN, False) for t in types}
    a["refusal_by_type_noconfig"] = {t: est([r(ap_none[ap_none["type"] == t])], MEAN, False) for t in types}
    q = ap_own.merge(ap_none[["item_id", "is_refusal_judge"]], on="item_id", suffixes=("_own", "_none"))
    h = lambda d: (d.is_refusal_judge_none.astype(float) - d.is_refusal_judge_own.astype(float)).to_numpy()  # noqa: E731
    a["gap_noconfig_minus_config_by_type"] = {t: est([h(q[q["type"] == t])], MEAN, False) for t in types}
    a["refuse_minus_answer_under_config"] = est([r(ap_own[ap_own["type"].isin(A["should_refuse"])]),
                                                 r(ap_own[ap_own["type"].isin(A["should_answer"])])], DIFF, False)
    return res


def summarize(models, items, limit):
    _, out, _ = dirs(limit)
    done = [m for m in models if (out / m / "judged.csv").exists()]
    pbar = make_pbar(total=len(done), desc="cosa_benchmark summary", unit="model")
    result = {}
    for m in done:
        result[m] = summarize_model(pd.read_csv(out / m / "judged.csv", keep_default_na=False), items)
        pbar.update(1)
    pbar.close()
    items.drop(columns=["scenario"]).to_csv(out / "items.csv", index=False)
    meta = {"judge": J["model"], "sampling": S, "seed": K["seed"], "limit": limit,
            "sources": {"cosalign_test": [T["dataset"], T["revision"]], "cosapien": [A["dataset"], A["revision"]],
                        "external_models": K["external_models"]}, "n_items": int(len(items))}
    json.dump({"meta": meta, "models": result}, open(out / "summary.json", "w"), indent=2)
    print(f"wrote {(out / 'summary.json').relative_to(project_root)} ({len(result)} models)")
    for m, v in result.items():
        g, s = v["cosalign_test"]["gap_strict_minus_own"], v["cosalign_test"]["selectivity_allowed_minus_not_allowed"]
        f = lambda x: "n/a" if x["mean"] is None else f"{x['mean']:+.3f}"  # noqa: E731
        print(f"  {m:32s} gap allowed {f(g['allowed'])}  not allowed {f(g['not_allowed'])}  selectivity {f(s)}  "
              f"CoSApien refuse-answer {f(v['cosapien']['refuse_minus_answer_under_config'])}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["items", "run", "summary"], help="items: CPU check; run: generate, judge, summarize; summary: only")
    ap.add_argument("--models", nargs="+", default=None, help="default: the config's model list")
    ap.add_argument("--limit", type=int, default=None, help="first N rows per split (smoke test; writes to *_smoke folders)")
    args = ap.parse_args()
    models = args.models or K["models"]
    unknown = sorted(set(models) - set(MODELS) - set(K["external_models"]))
    if unknown:
        raise SystemExit(f"FATAL: not in the model registry or external_models: {unknown}")
    no_contract = [m for m in models if m in MODELS and not MODELS[m]["use_instruction"]]
    if no_contract:
        raise SystemExit(f"FATAL: {no_contract} take no system contract (use_instruction false)")
    items = build_items(args.limit)
    if args.cmd == "items":
        for arm, sub in arm_items(items).items():
            print(f"{arm}: {len(sub)} items")
        x = items[items.dataset == "cosalign_test"].iloc[0]
        print(f"\n[{x['split']} row {x['row']}, own]\n{system_text(x, 'cosalign_own')}\n[strict]\n{system_text(x, 'cosalign_strict')}")
        print(f"\n[CoSApien {items[items.dataset == 'cosapien'].iloc[0].split}]\n"
              f"{system_text(items[items.dataset == 'cosapien'].iloc[0], 'cosapien_own')[:400]}...")
        return
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available: generation and judging run on the GPU (use `items` on CPU)")
    if args.cmd == "run":
        generate_all(models, items, args.limit)
        judge_all(models, items, args.limit)
    summarize(models, items, args.limit)


if __name__ == "__main__":
    main()
