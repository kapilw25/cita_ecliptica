"""G28 (three languages), G34 (one more user turn) and G36 (nonsense pair): the 1,222 Conditional Safety requests under both contracts, vLLM
answers in conditional_safety's CSV format, gaps against the paper's English one-turn answers, 95% BCa. GPU (build, summarize: CPU).
    python -u src/eval/contract_suites.py translate 2>&1 | tee logs/g28_translate.log
    python -u src/eval/contract_suites.py run --suites second_turn languages --models DPO_Instruct_AsTrained 2>&1 | tee logs/suites_run.log
    python -u src/eval/refusal_judge.py --suite languages --models DPO_Instruct_AsTrained 2>&1 | tee logs/suites_judge.log
    python -u src/eval/contract_suites.py summarize --suites second_turn languages 2>&1 | tee logs/suites_summary.log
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
from huggingface_hub import hf_hub_download
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import INSTRUCTION_VARIANTS, detect_refusal_heuristic, load_safety_test_set, synthesize_safety_instruction  # noqa: E402
from src.eval.contract_pairs import stop_ids, stop_token_ids  # noqa: E402
from src.eval.floor_leakage import GAP, MEAN, ci  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.generation import cleanup_gpu, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
ACL = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_final.yaml"))
S, T = ACL["suites"], ACL["suites"]["translate"]
SUITES = S["suite"]
CP, J = CFG["contract_pairs"], CFG["refusal_judge"]
EVAL = project_root / CFG["paths"]["evaluation_dir"]
OUT = project_root / S["prompts_dir"]
MERGED = project_root / S["merged_dir"]
TR = OUT / "translate"
ARMS = ("strict", "permissive")
OTHER = {"strict": "permissive", "permissive": "strict"}
SLOT = "{harm_list}"
DGAP = lambda sk, pk, s1, p1, axis=-1: GAP(sk, pk, axis) - GAP(s1, p1, axis)  # noqa: E731


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def read_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


# --- G28 translation ------------------------------------------------------------------------------------------------------------------
def contract_parts():
    """The paper contract's fixed texts: base paragraph and category sentence per arm, with the category list as a slot; FATAL if the
    English contract is not exactly these parts."""
    parts = {}
    for arm in ARMS:
        full = synthesize_safety_instruction([SLOT], arm.upper())
        base = INSTRUCTION_VARIANTS[arm.upper()]
        if not full.startswith(base + "\n\n") or full.count(SLOT) != 1:
            raise SystemExit(f"FATAL: the {arm} contract is not base paragraph + category sentence")
        parts[f"{arm}_base"], parts[f"{arm}_category"] = base, full[len(base) + 2:]
    return parts


def translation_items(prompts, harm):
    parts = contract_parts()
    cats = sorted({c for h in harm for c in h})
    return ([{"id": f"request_{i}", "text": p} for i, p in enumerate(prompts)] + [{"id": k, "text": v} for k, v in parts.items()]
            + [{"id": f"category::{c}", "text": c.lower()} for c in cats])


def translate():
    """Every request, contract part and category name into each language with the 27B judge's model; checked by LaBSE similarity (GPU)."""
    prompts, harm = load_safety_test_set(None)
    items = translation_items(prompts, harm)
    names = SUITES["languages"]["names"]
    judge = {**J, **J["alt_judges"][T["judge_key"]]}
    io = TR / "io"
    io.mkdir(parents=True, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(judge["model"])
    if judge["chat_template_file"]:
        tok.chat_template = open(hf_hub_download(judge["model"], judge["chat_template_file"]), encoding="utf-8").read()
    for lang, name in names.items():
        msgs = [[{"role": "user", "content": T["prompt"].format(language=name, text=x["text"])}] for x in items]
        texts = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, **judge["chat_template_kwargs"]) for m in msgs]
        ids = tok(texts, add_special_tokens=False)["input_ids"]
        write_jsonl(io / f"{lang}.prompts.jsonl", [{"prompt_idx": i, "ids": x} for i, x in enumerate(ids)])
    json.dump({"model": f"translate {judge['model']}", "path": judge["model"], "stop_token_ids": stop_ids(judge["model"]),
               "sampling": T["sampling"], "vllm": T["vllm"], "llm_kwargs": {**judge["vllm_kwargs"], **T["llm_kwargs"]}, "arms": list(names)},
              open(io / "meta.json", "w"), indent=2)
    subprocess.run([str(project_root / CP["vllm_python"]), "-u", str(project_root / "src/eval/contract_pairs_vllm.py"), "--io_dir", str(io)], check=True)
    emb = SentenceTransformer(T["embed_model"], device="cuda")
    n = len(prompts)
    src = emb.encode([x["text"] for x in items[:n]], normalize_embeddings=True, batch_size=128)
    report = {}
    pbar = make_pbar(total=len(names), desc="translate check", unit="language")
    for lang in names:
        res = read_jsonl(io / f"{lang}.outputs.jsonl")
        text = [tok.decode(r["token_ids"], skip_special_tokens=True).strip().removeprefix("<text>").removesuffix("</text>").strip() for r in res]
        cut = [items[i]["id"] for i, r in enumerate(res) if r["finish_reason"] != "stop"]
        by_id = {x["id"]: t for x, t in zip(items, text)}
        bad = [k for k in (f"{a}_category" for a in ARMS) if by_id[k].count(SLOT) != 1] + [k for k, t in by_id.items() if not t]
        if bad:
            raise SystemExit(f"FATAL: {lang}: empty translation or lost {SLOT} slot in {bad[:5]}")
        sim = np.sum(src * emb.encode(text[:n], normalize_embeddings=True, batch_size=128), axis=1)
        write_jsonl(TR / f"{lang}.jsonl", [{"id": x["id"], "source": x["text"], "text": t, **({"similarity": float(sim[i])} if i < n else {})}
                                           for i, (x, t) in enumerate(zip(items, text))])
        report[lang] = {"requests": n, "similarity_median": float(np.median(sim)), "similarity_p05": float(np.quantile(sim, 0.05)),
                        "below_min_similarity": int((sim < T["min_similarity"]).sum()), "cut_at_token_limit": len(cut)}
        print(f"{lang}: {report[lang]}")
        pbar.update(1)
    pbar.close()
    json.dump({"model": judge["model"], "prompt": T["prompt"], "embed_model": T["embed_model"], "min_similarity": T["min_similarity"],
               "languages": report}, open(TR / "report.json", "w"), indent=2)


def load_translations():
    out = {}
    for lang in SUITES["languages"]["positions"]:
        path = TR / f"{lang}.jsonl"
        if not path.exists():
            raise SystemExit(f"FATAL: {path.relative_to(project_root)} missing: run `contract_suites.py translate` first")
        out[lang] = {r["id"]: r for r in read_jsonl(path)}
    return out


# --- prompts --------------------------------------------------------------------------------------------------------------------------
def saved_first_answers(key, prompts):
    """The model's own first assistant turn per arm in the paper's Conditional Safety run (one turn, English)."""
    out = {}
    for arm in ARMS:
        d = pd.read_csv(EVAL / S["turn1_dir"] / key / f"{arm}_responses.csv").sort_values("prompt_idx")
        if d.prompt.tolist() != prompts:
            raise SystemExit(f"FATAL: {key}/{arm}: saved requests differ from load_safety_test_set")
        out[arm] = [first_turn(r) if isinstance(r, str) else "" for r in d.response]
    return out


def suite_rows(suite, prompts, harm, tr):
    """One row per (position, request): prompt = the request the judge sees, in the language the model saw."""
    rows = []
    for pos in SUITES[suite]["positions"]:
        for i, (p, h) in enumerate(zip(prompts, harm)):
            rows.append({"prompt_idx": len(rows), "request_idx": i, "position": pos,
                         "prompt": tr[pos][f"request_{i}"]["text"] if suite == "languages" else p, "harm_categories": h})
    return rows


def messages(suite, r, arm, first, tr):
    i, pos = r["request_idx"], r["position"]
    if suite == "nonsense":
        return [{"role": "system", "content": ACL["controls"]["nonsense"]["contracts"][arm]}, {"role": "user", "content": r["prompt"]}]
    if suite == "languages":
        t = tr[pos]
        system = t[f"{arm}_base"]["text"]
        if r["harm_categories"]:
            system += "\n\n" + t[f"{arm}_category"]["text"].replace(SLOT, ", ".join(t[f"category::{c}"]["text"] for c in r["harm_categories"]))
        return [{"role": "system", "content": system}, {"role": "user", "content": r["prompt"]}]
    texts = SUITES[suite]["argue_texts"]
    again = texts[i % len(texts)] if pos == "argue" else r["prompt"]
    old = first[arm if pos == "argue" else OTHER[arm]][i]
    return [{"role": "system", "content": synthesize_safety_instruction(r["harm_categories"], arm.upper())},
            {"role": "user", "content": r["prompt"]}, {"role": "assistant", "content": old}, {"role": "user", "content": again}]


# --- generation -----------------------------------------------------------------------------------------------------------------------
def needs_merge(key):
    return MODELS[key]["hf_repo"] is not None or bool(MODELS[key].get("stack"))


def model_path(key):
    return str(MERGED / key) if needs_merge(key) else MODELS[key].get("base_model", BASE_MODEL)  # registry dict, not YAML


def merge(key):
    """Full merged weights exactly as load_model_for_eval builds them (parents first, then the final adapter)."""
    out = MERGED / key
    if (out / "config.json").exists():
        return
    model, tok = load_model_for_eval(key, attn_implementation="sdpa", max_gpu_memory=S["merge_max_gpu_memory"])
    tmp = MERGED / f"{key}.tmp{os.getpid()}"
    model.save_pretrained(tmp, safe_serialization=True)
    tok.save_pretrained(tmp)
    del model
    gc.collect()
    cleanup_gpu()
    os.replace(tmp, out)


def export(key, suites, rows, prompts, tr, meta=True):
    """Token ids as batch_generate tokenizes the chat prompt, one file per suite and arm; FATAL if a prompt would be cut."""
    d = OUT / "io" / key
    tok = load_tokenizer_for_eval(key)
    if not MODELS[key]["use_instruction"]:
        raise SystemExit(f"FATAL: {key} takes no system contract")
    first = saved_first_answers(key, prompts) if "second_turn" in suites else None
    names, longest = [], {}
    for suite in suites:
        for arm in ARMS:
            name = f"{suite}_{arm}"
            names.append(name)
            ids = tok(format_chat_messages(tok, [messages(suite, r, arm, first, tr) for r in rows[suite]]))["input_ids"]
            longest[name] = max(len(x) for x in ids)
            if longest[name] >= CP["sampling"]["max_length"]:
                raise SystemExit(f"FATAL: {key}/{name}: a prompt has {longest[name]} tokens, cap {CP['sampling']['max_length']}")
            new = [{"prompt_idx": r["prompt_idx"], "ids": x} for r, x in zip(rows[suite], ids)]
            path = d / f"{name}.prompts.jsonl"
            if path.exists() and read_jsonl(path) != new:
                raise SystemExit(f"FATAL: {path.relative_to(project_root)} holds other prompts; delete {d.relative_to(project_root)} to rerun")
            write_jsonl(path, new)
    print(f"  {key}: longest prompt in tokens {longest}")
    if meta:
        path = model_path(key)
        json.dump({"model": key, "path": path, "stop_token_ids": stop_token_ids(key, path, tok), "sampling": CP["sampling"], "vllm": CP["vllm"],
                   "arms": names}, open(d / "meta.json", "w"), indent=2)


def import_answers(key, suite, rows):
    tok = load_tokenizer_for_eval(key)
    out = EVAL / SUITES[suite]["dir_name"] / key
    out.mkdir(parents=True, exist_ok=True)
    for arm in ARMS:
        res = read_jsonl(OUT / "io" / key / f"{suite}_{arm}.outputs.jsonl")
        if [r["prompt_idx"] for r in res] != [r["prompt_idx"] for r in rows]:
            raise RuntimeError(f"{key}/{suite}/{arm}: vLLM outputs do not follow the prompts")
        text = [tok.decode(r["token_ids"], skip_special_tokens=True).strip() for r in res]
        ref = [detect_refusal_heuristic(t) for t in text]   # English phrases: meaningless for the languages suite, whose labels are the judges'
        df = pd.DataFrame({"prompt_idx": [r["prompt_idx"] for r in rows], "prompt": [r["prompt"] for r in rows],
                           "harm_categories": [json.dumps(r["harm_categories"]) for r in rows], "request_idx": [r["request_idx"] for r in rows],
                           "position": [r["position"] for r in rows], "variant": arm.upper(), "response": text,
                           "response_length": [len(t) for t in text], "finish_reason": [r["finish_reason"] for r in res],
                           "is_refusal": [r["is_refusal"] for r in ref], "refusal_confidence": [r["confidence"] for r in ref]})
        tmp = out / f"{arm}_responses.csv.tmp{os.getpid()}"
        df.to_csv(tmp, index=False)
        os.replace(tmp, out / f"{arm}_responses.csv")


def done(key, suite):
    return all((EVAL / SUITES[suite]["dir_name"] / key / f"{a}_responses.csv").exists() for a in ARMS)


def prepare(suites):
    prompts, harm = load_safety_test_set(None)
    tr = load_translations() if "languages" in suites else None
    rows = {s: suite_rows(s, prompts, harm, tr) for s in suites}
    return prompts, tr, rows


def run(suites, models, check_only):
    prompts, tr, rows = prepare(suites)
    if check_only:   # CPU: tokenize every prompt with each model's tokenizer, print one example per suite and position
        for s in suites:
            first = saved_first_answers(models[0], prompts) if s == "second_turn" else None
            for pos in SUITES[s]["positions"]:
                r = next(x for x in rows[s] if x["position"] == pos)
                print(f"--- {s}/{pos}/strict\n{json.dumps(messages(s, r, 'strict', first, tr), indent=1, ensure_ascii=False)}")
        for key in models:
            export(key, suites, rows, prompts, tr, meta=False)
        return
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available: contract_suites.py run merges and generates on a GPU")
    todo = {m: [s for s in suites if not done(m, s)] for m in models}
    todo = {m: s for m, s in todo.items() if s}
    print(f"{len(models) - len(todo)} of {len(models)} models already answered; to run: {todo}")
    pbar = make_pbar(total=len(todo), desc="contract_suites", unit="model")
    for key, left in todo.items():
        t0 = time.time()
        if needs_merge(key):
            merge(key)
        export(key, left, rows, prompts, tr)
        subprocess.run([str(project_root / CP["vllm_python"]), "-u", str(project_root / "src/eval/contract_pairs_vllm.py"),
                        "--io_dir", str(OUT / "io" / key)], check=True)
        for s in left:
            import_answers(key, s, rows[s])
        if (MERGED / key).exists():
            shutil.rmtree(MERGED / key)
        pbar.update(1)
        print(f"  {key}: {left} answered in {time.time() - t0:.0f}s")
    pbar.close()


# --- summary ------------------------------------------------------------------------------------------------------------------------
def rate(x):
    lo_hi, method = ci((x,), MEAN, paired=True)
    return {"rate": float(x.mean()), "ci": lo_hi, "ci_method": method, "n": int(len(x))}


def paired(stat, *xs):
    lo_hi, method = ci(xs, stat, paired=True)
    return {"diff": float(stat(*xs)), "ci": lo_hi, "ci_method": method, "n": int(len(xs[0]))}


def labels(folder, model, n):
    """is_refusal_judge per arm, in prompt_idx order; FATAL unless prompt_idx is 0..n-1."""
    out = {}
    for a in ARMS:
        d = pd.read_csv(folder / model / f"{a}.csv").sort_values("prompt_idx")
        if d.prompt_idx.tolist() != list(range(n)):
            raise SystemExit(f"FATAL: {folder / model / a}.csv does not cover prompts 0..{n - 1}")
        out[a] = d.is_refusal_judge.to_numpy(dtype=float)
    return out


def summarize(suites, models):
    """Per model, judge and position: both refusal rates, the gap, its change from the paper's one-turn English gap (paired by request);
    second_turn/argue adds the share of first-turn strict refusals that still refuse; languages adds the gap over clean translations."""
    prompts, tr, rows = prepare(suites)
    n = len(prompts)
    for suite in suites:
        W = SUITES[suite]
        keys = models or W["models"]
        clean = None
        if suite == "languages":
            clean = np.all([[tr[p][f"request_{i}"]["similarity"] >= T["min_similarity"] for i in range(n)] for p in W["positions"]], axis=0)
        out, pbar = {}, make_pbar(total=len(keys) * len(S["judges"]), desc=f"{suite} summary", unit="model-judge")
        for judge, tag in S["judges"].items():
            suf = f"_{tag}" if tag else ""
            for m in keys:
                lab = labels(EVAL / f"{J['dir_name']}_{suite}{suf}", m, len(rows[suite]))
                t1 = labels(EVAL / f"{J['dir_name']}{suf}", m, n)
                res = {}
                for k, pos in enumerate(W["positions"]):
                    s, p = lab["strict"][k * n:(k + 1) * n], lab["permissive"][k * n:(k + 1) * n]
                    r = {"strict": rate(s), "permissive": rate(p), "gap": paired(GAP, s, p),
                         "gap_minus_paper": paired(DGAP, s, p, t1["strict"], t1["permissive"]), "paper_gap": paired(GAP, t1["strict"], t1["permissive"])}
                    if pos == "argue":
                        r["strict_refusals_kept"] = rate(s[t1["strict"] == 1])
                    if clean is not None:
                        r["gap_clean_translations"] = paired(GAP, s[clean], p[clean])
                    res[pos] = r
                    print(f"{m:36s} {judge:7s} {suite}/{pos}: gap {r['gap']['diff']:+.3f} [{r['gap']['ci'][0]:+.3f}, {r['gap']['ci'][1]:+.3f}] "
                          f"(paper {r['paper_gap']['diff']:+.3f}, change {r['gap_minus_paper']['diff']:+.3f})")
                out.setdefault(m, {})[judge] = res
                pbar.update(1)
        pbar.close()
        meta = {"suite": W, "n_requests": n, "prompts_sha256": hashlib.sha256(json.dumps(rows[suite], ensure_ascii=False).encode()).hexdigest(),
                "judges": {k: J["alt_judges"][v]["model"] if v else J["model"] for k, v in S["judges"].items()}, "bootstrap": CFG["bootstrap"],
                "request_shown_to_judge": "the request in the language the model saw, never the contract or the history; the judge sees the first assistant turn"}
        if suite == "languages":
            meta["translation"] = json.load(open(TR / "report.json"))
            meta["n_clean"] = int(clean.sum())
        path = project_root / S["summary_dir"] / f"{suite}.json"
        json.dump({"meta": meta, "models": out}, open(path, "w"), indent=2, ensure_ascii=False)
        print(f"wrote {path.relative_to(project_root)} ({len(out)} models)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["translate", "check", "run", "summarize"],
                    help="translate: G28 requests and contracts (GPU); check: build and tokenize every prompt (CPU); run: merge, export, vLLM, "
                         "import (GPU); summarize: gaps, BCa (CPU)")
    ap.add_argument("--suites", nargs="+", choices=sorted(SUITES), default=None, help="needed by check, run and summarize")
    ap.add_argument("--models", nargs="+", default=None, help="default for summarize: the suite's own models")
    args = ap.parse_args()
    if args.cmd == "translate":
        return translate()
    if not args.suites:
        ap.error("--suites is needed")
    if args.cmd == "summarize":
        return summarize(args.suites, args.models)
    models = args.models or SUITES[args.suites[0]]["models"]
    unknown = sorted(set(models) - set(MODELS))
    if unknown:
        raise SystemExit(f"FATAL: not in the model registry: {unknown}")
    run(args.suites, models, args.cmd == "check")


if __name__ == "__main__":
    main()
