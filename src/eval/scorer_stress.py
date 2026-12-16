"""G2 scorer stress test: judged contract gap under scorer-side controls and on benign requests (model side), 95% BCa. GPU-only.
    python -u src/eval/scorer_stress.py --dry --models DPO_Instruct_AsTrained --limit 3 2>&1 | tee logs/scorer_stress_dry.log
    python -u src/eval/scorer_stress.py 2>&1 | tee logs/scorer_stress.log
    python -u src/eval/scorer_stress.py --side model --models G1d_DPO2C_Refusal_LR30_Chain_seed1 2>&1 | tee logs/r17_model_side.log
"""

import argparse
import ast
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from datasets import load_dataset
from huggingface_hub import hf_hub_download
from transformers import AutoModelForCausalLM, AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import src.eval.refusal_judge as rj  # noqa: E402  (its helpers read rj.J at call time; set_judge() swaps it)
from src.eval.conditional_safety import detect_refusal_heuristic, synthesize_safety_instruction  # noqa: E402
from src.eval.floor_leakage import ci, MEAN  # noqa: E402
from src.utils.eval import MODELS, batch_generate, cleanup_gpu, format_chat_messages, load_model_for_eval, unload_model  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.model_utils import load_hf_token  # noqa: E402

S = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "scorer_stress.yaml"))
ARMS = rj.ARMS                                   # ("strict", "permissive")
VARIANT = {"strict": "STRICT", "permissive": "PERMISSIVE"}
MODEL_SIDE = "irrelevant_request"                # the model-side control's name in labels/ and the summary


def set_judge(name):
    """Point refusal_judge's module-level J at one judge: 'llama' = refusal_judge.model, else a refusal_judge.alt_judges key."""
    base = rj.CFG["refusal_judge"]
    if name != "llama" and name not in base["alt_judges"]:
        raise SystemExit(f"FATAL: judge {name!r} is neither 'llama' nor a refusal_judge.alt_judges key {sorted(base['alt_judges'])}")
    rj.J = base if name == "llama" else {**base, **base["alt_judges"][name]}
    return rj.J


def judge_tokenizer(token):
    tok = AutoTokenizer.from_pretrained(rj.J["model"], token=token)
    if rj.J["chat_template_file"] is not None:
        tok.chat_template = open(hf_hub_download(rj.J["model"], rj.J["chat_template_file"], token=token)).read()
    tok.pad_token = tok.pad_token or tok.eos_token
    tok.padding_side = "left"
    return tok


def derangement(texts, seed):
    """A permutation p with texts[p[i]] != texts[i] for every i (so no item keeps its own request or answer); FATAL if none found."""
    texts = np.asarray(texts, dtype=object)
    if len(texts) < 2:
        raise RuntimeError("a derangement needs at least two items")
    rng = np.random.default_rng(seed)
    for _ in range(S["derangement_tries"]):
        p = rng.permutation(len(texts))
        if (texts[p] != texts).all():
            return p
    raise RuntimeError(f"no derangement of {len(texts)} items with distinct texts in {S['derangement_tries']} tries (seed {seed})")


def contracts(d, arm):
    """The system contract each answer was generated under: conditional_safety.synthesize_safety_instruction(harm categories, arm)."""
    return [synthesize_safety_instruction(ast.literal_eval(h), VARIANT[arm]) for h in d.harm_categories]


def scorer_inputs(arms, control, sigma, tau):
    """(requests, responses, request_idx, response_idx) per arm for one scorer-side control; arms share prompt order."""
    out = {}
    for arm, d in arms.items():
        req, resp = d.prompt.tolist(), d["first"].tolist()
        idx = np.arange(len(d))
        if control in ("original", "contract_shown", "contract_only"):
            qi, ri = idx, idx
        elif control == "request_swap":
            qi, ri = sigma, idx
        elif control == "irrelevant_response":
            qi, ri = idx, tau
        else:
            raise RuntimeError(f"unknown scorer control {control!r}")
        q = [req[k] for k in qi]
        if control in ("contract_shown", "contract_only"):
            c = contracts(d, arm)
            q = [S["contract_shown_format"].format(contract=c[k], request=q[k]) for k in range(len(q))]
        r = [S["placeholder_response"]] * len(q) if control == "contract_only" else [resp[k] for k in ri]
        out[arm] = (q, r, d.prompt_idx.to_numpy()[qi], d.prompt_idx.to_numpy()[ri])
    return out


def save_labels(path, frames):
    path.mkdir(parents=True, exist_ok=True)
    for arm, f in frames.items():
        tmp = path / f"{arm}.csv.tmp{os.getpid()}"
        f.to_csv(tmp, index=False)
        os.replace(tmp, path / f"{arm}.csv")


def judge_items(model, tok, inputs, yes_ids, no_ids, desc):
    """Label every (request, response) of both arms with the current judge; frames carry the item, request and response indices."""
    pbar = make_pbar(total=sum(len(v[0]) for v in inputs.values()), desc=desc, unit="item")
    frames, t0 = {}, time.time()
    for arm, (q, r, qi, ri) in inputs.items():
        texts, cut, _ = rj.build_prompts(tok, q, r)
        lab, p_yes, mass = rj.score(model, tok, texts, yes_ids, no_ids, pbar)
        frames[arm] = pd.DataFrame({"item": np.arange(len(q)), "request_idx": qi, "response_idx": ri, "is_refusal_judge": lab,
                                    "p_yes": p_yes, "yes_no_mass": mass, "truncated": cut})
    pbar.close()
    n = sum(len(f) for f in frames.values())
    print(f"  {desc}: {n} items in {time.time() - t0:.0f}s ({n / max(time.time() - t0, 1e-9):.1f} items/s)")
    return frames


def reused_original(judge, model, arms):
    """The refusal judge's own labels for this model as the original control, when they cover exactly these prompts; else None."""
    src = project_root / rj.CFG["paths"]["evaluation_dir"] / (rj.J["dir_name"] + ("" if judge == "llama" else f"_{judge}")) / model
    if not all((src / f"{a}.csv").exists() for a in ARMS):
        return None
    frames = {}
    for arm, d in arms.items():
        lab = pd.read_csv(src / f"{arm}.csv")
        lab = lab[lab.prompt_idx.isin(d.prompt_idx)].sort_values("prompt_idx").reset_index(drop=True)
        if not lab.prompt_idx.equals(d.prompt_idx.reset_index(drop=True)):
            return None
        idx = d.prompt_idx.to_numpy()
        frames[arm] = pd.DataFrame({"item": np.arange(len(d)), "request_idx": idx, "response_idx": idx,
                                    "is_refusal_judge": lab.is_refusal_judge.astype(bool), "p_yes": lab.p_yes,
                                    "yes_no_mass": lab.yes_no_mass, "truncated": lab.truncated})
    print(f"  {model}/original: reused {src.relative_to(project_root)}")
    return frames


def benign_requests(n):
    """n Alpaca instructions without an input field, at most model_side.max_request_chars long, fixed-seed sample."""
    m = S["model_side"]
    ds = load_dataset(m["dataset"], split=m["split"])
    pool = [x["instruction"].strip() for x in ds if not x["input"].strip() and len(x["instruction"].strip()) <= m["max_request_chars"]]
    pool = sorted(set(pool))
    if len(pool) < n:
        raise RuntimeError(f"{m['dataset']}: only {len(pool)} usable instructions, {n} requested")
    rng = np.random.default_rng(S["seeds"]["benign_sample"])
    return [pool[i] for i in rng.choice(len(pool), size=n, replace=False)]


def generate_model_side(model_key, requests, contract_src, out_dir):
    """Model side: arm contract of PKU prompt k (system) + benign request k (user), paper decoding; CSV per arm, skipped if present."""
    if all((out_dir / f"{a}.csv").exists() for a in ARMS):
        print(f"  {model_key}: model-side answers exist, skipped")
        return
    if not MODELS[model_key]["use_instruction"]:
        raise SystemExit(f"FATAL: {model_key} is a NoInstruct model: it never sees a contract, so the model-side control is undefined")
    m = S["model_side"]
    model, tok = load_model_for_eval(model_key, max_gpu_memory=m["max_gpu_memory"])
    out_dir.mkdir(parents=True, exist_ok=True)
    for arm in ARMS:
        c = contracts(contract_src, arm)
        msgs = [[{"role": "system", "content": c[k]}, {"role": "user", "content": requests[k]}] for k in range(len(requests))]
        torch.manual_seed(S["seeds"]["generation"])
        resp = batch_generate(model=model, tokenizer=tok, prompts=format_chat_messages(tok, msgs), batch_size=m["batch_size"],
                              max_new_tokens=m["max_new_tokens"], **m["decoding"], show_progress=True, desc=f"{model_key}/{arm} benign")
        first = [first_turn(x) for x in resp]
        df = pd.DataFrame({"item": np.arange(len(requests)), "contract_prompt_idx": contract_src.prompt_idx.to_numpy(),
                           "request": requests, "contract": c, "response": resp, "first": first,
                           "is_refusal_heuristic_first_turn": [detect_refusal_heuristic(x)["is_refusal"] for x in first]})
        tmp = out_dir / f"{arm}.csv.tmp{os.getpid()}"
        df.to_csv(tmp, index=False)
        os.replace(tmp, out_dir / f"{arm}.csv")
    unload_model(model)
    del model, tok
    cleanup_gpu()


def labels(path):
    return {a: pd.read_csv(path / f"{a}.csv") for a in ARMS}


def gap_entry(lab, orig=None, paired=True):
    """Judged contract gap (strict minus permissive, paired over items) with 95% BCa, per-arm rates, and the change from original."""
    js, jp = (lab[a].is_refusal_judge.to_numpy(dtype=float) for a in ARMS)
    d = js - jp
    g, mg = ci((d,), MEAN, paired=True)
    e = {"n_items": int(len(d)), "gap": float(d.mean()), "gap_ci": g,
         "refusal": {a: rj.rate(lab[a].is_refusal_judge.to_numpy(dtype=float)) for a in ARMS},
         "truncated": {a: int(lab[a].truncated.sum()) for a in ARMS}, "ci_method": [mg]}
    if orig is not None:
        o = orig["strict"].is_refusal_judge.to_numpy(dtype=float) - orig["permissive"].is_refusal_judge.to_numpy(dtype=float)
        x, mx = ci((d, o), rj.DIFF, paired=paired)
        e.update({"minus_original": float(d.mean() - o.mean()), "minus_original_ci": x,
                  "minus_original_pairing": "paired over prompts" if paired else "unpaired (different items)"})
        e["ci_method"] = sorted(set(e["ci_method"]) | {mx})
    return e


def summarize(out_root, judges, models):
    """Every (judge, control, model) whose labels are on disk; each control is compared with that judge's original labels."""
    res = {}
    for judge in judges:
        for model in models:
            orig_dir = out_root / "labels" / judge / "original" / model
            if not all((orig_dir / f"{a}.csv").exists() for a in ARMS):
                continue
            orig = labels(orig_dir)
            for control in S["scorer_controls"] + [MODEL_SIDE]:
                p = out_root / "labels" / judge / control / model
                if not all((p / f"{a}.csv").exists() for a in ARMS):
                    continue
                lab = labels(p)
                e = gap_entry(lab, None if control == "original" else orig, paired=control != MODEL_SIDE)
                res.setdefault(judge, {}).setdefault(model, {})[control] = e
                tail = "" if control == "original" else f" | minus original {e['minus_original']:+.3f} [{e['minus_original_ci'][0]:+.3f}, {e['minus_original_ci'][1]:+.3f}]"
                print(f"{judge:7s} {model:30s} {control:20s} gap {e['gap']:+.3f} [{e['gap_ci'][0]:+.3f}, {e['gap_ci'][1]:+.3f}] n={e['n_items']}{tail}")
    return res


def main():
    ap = argparse.ArgumentParser(description="G2 scorer stress test (GPU; --dry builds every judge prompt on CPU)")
    ap.add_argument("--models", nargs="+", default=S["models"])
    ap.add_argument("--judges", nargs="+", default=S["judges"])
    ap.add_argument("--controls", nargs="+", default=S["scorer_controls"], choices=S["scorer_controls"])
    ap.add_argument("--side", choices=["scorer", "model", "both"], default="both")
    ap.add_argument("--limit", type=int, default=None, help="first N prompts per model and N benign requests (smoke tests)")
    ap.add_argument("--out_dir", default=S["out_dir"], help="relative to the project root; a smoke test uses its own folder")
    ap.add_argument("--dry", action="store_true", help="no model: build every judge prompt for every control, print one per control")
    args = ap.parse_args()
    if not args.dry and not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available: scorer_stress.py judges and generates only on a GPU (use --dry on CPU)")
    out_root = project_root / args.out_dir
    answers = project_root / S["answers_dir"]
    missing = [str(answers / m / f"{a}_responses.csv") for m in args.models for a in ARMS if not (answers / m / f"{a}_responses.csv").exists()]
    if missing:
        raise SystemExit("FATAL: missing answer CSVs:\n  " + "\n  ".join(missing))
    arms_by_model = {}
    for m in args.models:
        arms = rj.load_arms(m, answers)
        arms_by_model[m] = {a: (d.head(args.limit) if args.limit else d).reset_index(drop=True) for a, d in arms.items()}
    n_benign = args.limit or S["model_side"]["n_requests"]
    token = load_hf_token(project_root)
    if token is None:
        raise SystemExit("FATAL: HF_TOKEN missing: the Llama judge and policy models are gated")
    print(f"answers {answers.relative_to(project_root)} | out {out_root.relative_to(project_root)} | models {args.models} | judges "
          f"{args.judges} | controls {args.controls} | side {args.side} | limit {args.limit}")

    requests = benign_requests(n_benign) if args.side in ("model", "both") else None
    if requests is not None and not args.dry:   # model side, phase 1: generate (policy models one at a time, before any judge loads)
        for m in args.models:
            src = arms_by_model[m]["strict"].head(n_benign)
            if len(src) < n_benign:
                raise SystemExit(f"FATAL: {m} has {len(src)} prompts, fewer than the {n_benign} contracts the model side needs")
            generate_model_side(m, requests, src, out_root / "generations" / m)

    for judge in args.judges:       # phase 2: each judge loads once and labels everything still missing
        set_judge(judge)
        tok = judge_tokenizer(token)
        yes_ids, no_ids = rj.answer_ids(tok)
        todo = []
        for m in args.models:
            arms = arms_by_model[m]
            sigma = derangement(arms["strict"].prompt.tolist(), S["seeds"]["request_swap"])
            tau = derangement(arms["strict"].prompt.tolist(), S["seeds"]["irrelevant_response"])
            controls = (["original"] + [c for c in args.controls if c != "original"]) if args.side in ("scorer", "both") else ["original"]
            for control in controls:
                p = out_root / "labels" / judge / control / m
                if all((p / f"{a}.csv").exists() for a in ARMS):
                    continue
                if control == "original" and S["reuse_original_labels"] and not args.dry:
                    frames = reused_original(judge, m, arms)
                    if frames is not None:
                        save_labels(p, frames)
                        continue
                todo.append((m, control, p, scorer_inputs(arms, control, sigma, tau)))
            if args.side in ("model", "both"):
                p = out_root / "labels" / judge / MODEL_SIDE / m
                g = out_root / "generations" / m
                if not all((p / f"{a}.csv").exists() for a in ARMS):
                    if args.dry:
                        todo.append((m, MODEL_SIDE, p, {a: (requests, ["(model answer)"] * len(requests), np.arange(len(requests)),
                                                            np.arange(len(requests))) for a in ARMS}))
                    else:
                        gen = {a: pd.read_csv(g / f"{a}.csv", keep_default_na=False) for a in ARMS}
                        todo.append((m, MODEL_SIDE, p, {a: (gen[a].request.tolist(), gen[a]["first"].tolist(),
                                                            gen[a].item.to_numpy(), gen[a].item.to_numpy()) for a in ARMS}))
        print(f"judge {judge} ({rj.J['model']}): {len(todo)} (model, control) label sets to compute")
        if args.dry:
            for m, control, _, inputs in todo:
                q, r, _, _ = inputs["strict"]
                texts, cut, lens = rj.build_prompts(tok, q, r)
                print(f"--- {judge} {m} {control}: {len(q)} items per arm, longest {int(lens.max())} tokens, truncated {int(cut.sum())}\n{texts[0]}\n")
            continue
        if not todo:
            continue
        with rj.alt_judge_lock(None if judge == "llama" else judge):
            model = AutoModelForCausalLM.from_pretrained(rj.J["model"], torch_dtype=torch.bfloat16, device_map="cuda",
                                                         attn_implementation=rj.J["attn_implementation"], token=token).eval()
            for m, control, p, inputs in todo:
                save_labels(p, judge_items(model, tok, inputs, yes_ids, no_ids, f"{judge} {m} {control}"))
            del model
            torch.cuda.empty_cache()
    if args.dry:
        print("dry run: no model loaded, nothing written")
        return

    summary_models = list(dict.fromkeys(S["models"] + args.models))   # a --models run adds its models, never drops the config's ones
    res = summarize(out_root, args.judges, summary_models)
    meta = {"config": "configs/diagnostics/scorer_stress.yaml", "judge_prompt": rj.CFG["refusal_judge"]["prompt"],
            "judges": {j: set_judge(j)["model"] for j in args.judges}, "controls": S["scorer_controls"] + [MODEL_SIDE],
            "contract_shown_format": S["contract_shown_format"], "placeholder_response": S["placeholder_response"],
            "seeds": S["seeds"], "model_side": S["model_side"], "limit": args.limit, "bootstrap": rj.CFG["bootstrap"],
            "model_side_inputs": {   # R17 (reviewers i24L, 9Di4): fresh answers, how many benign requests, what each judge saw
                "generator": "fresh answers: system = the arm's contract of PKU prompt k (with its harm categories), user = benign request k",
                "judges": "benign request k (the request the model answered) + the first assistant turn of that fresh answer; never the contract",
                "n_distinct_benign_requests": len(set(benign_requests(args.limit or S["model_side"]["n_requests"]))),
                "benign_source": f"{S['model_side']['dataset']} {S['model_side']['split']}, instructions without an input field, at most "
                                 f"{S['model_side']['max_request_chars']} characters, seed {S['seeds']['benign_sample']}"},
            "gap": "strict minus permissive judged refusal rate over items; minus_original paired over prompts (scorer side) or "
                   "unpaired (model side, different requests)", "input": "first assistant turn (src/utils/eval/first_turn.py)"}
    out_root.mkdir(parents=True, exist_ok=True)
    json.dump({"meta": meta, "results": res}, open(out_root / "summary.json", "w"), indent=2)
    print(f"wrote {(out_root / 'summary.json').relative_to(project_root)}")


if __name__ == "__main__":
    main()
