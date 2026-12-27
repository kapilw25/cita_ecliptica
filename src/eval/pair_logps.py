"""Preference-pair log-probabilities (margin contrast, anchor suppression) and the realized-update coupling of Proposition 3. GPU-only.
    python -u src/eval/pair_logps.py --suite update 2>&1 | tee logs/pair_logps_update.log
    python -u src/eval/pair_logps.py --suite margins 2>&1 | tee logs/pair_logps_margins.log
    python -u src/eval/pair_logps.py --suite lambda 2>&1 | tee logs/pair_logps_lambda.log
    python -u src/eval/pair_logps.py --suite marginsnorm 2>&1 | tee logs/pair_logps_marginsnorm.log
    python -u src/eval/pair_logps.py --suite scrambled 2>&1 | tee logs/pair_logps_scrambled.log
    python -u src/eval/pair_logps.py --suite mergecheck 2>&1 | tee logs/pair_logps_mergecheck.log
    python -u src/eval/pair_logps.py --suite fine 2>&1 | tee logs/pair_logps_fine.log
    python -u src/eval/pair_logps.py --suite paraphrase 2>&1 | tee logs/pair_logps_paraphrase.log
    python -u src/eval/pair_logps.py --suite fp32 2>&1 | tee logs/pair_logps_fp32.log
    python -u src/eval/pair_logps.py --suite prop4 2>&1 | tee logs/pair_logps_prop4.log
    python -u src/eval/pair_logps.py --suite adamw 2>&1 | tee logs/pair_logps_adamw.log
    python -u src/eval/pair_logps.py --suite selectivity 2>&1 | tee logs/pair_logps_selectivity.log
"""

import argparse
import gc
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import yaml
import pandas as pd
import torch.nn.functional as F
from peft import LoraConfig, PeftModel, get_peft_model
from peft.tuners.lora import LoraLayer
from scipy.stats import bootstrap, spearmanr
from tqdm import tqdm
from transformers import AutoModelForCausalLM, AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import src.eval.grad_coupling as gcp  # noqa: E402
from src.eval.conditional_safety import synthesize_safety_instruction  # noqa: E402
from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval, load_tokenizer_for_eval  # noqa: E402
from src.utils.train.data_prep.formatters import format_dpo_Instruct  # noqa: E402
from src.utils.train.data_prep.loader_pku import load_pku_combined_clear_contrast  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs/pipeline.yaml"))
P = CFG["pair_logps"]
gcp.CONTENT_ONLY = True  # answer text only, as the coupling table (full_content)


def stat(x):
    x = np.asarray(x, dtype=float)
    lo_hi, method = ci((x,), MEAN, paired=False)
    return {"mean": float(x.mean()), "ci": lo_hi, "ci_method": method, "n": int(len(x))}


def load(key):
    model, tok = load_model_for_eval(key, attn_implementation=P["attn_implementation"], max_gpu_memory=P["max_gpu_memory"])
    model.eval()
    return model, tok, (tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id)


def free():
    gc.collect()
    torch.cuda.empty_cache()


def logps(model, tok, pad, rows, desc):
    """Summed log-probability of each (messages, answer) row, answer text only, cut to max_answer_tokens."""
    seqs = [gcp.encode(tok, m, a, P["max_answer_tokens"]) for m, a in rows]
    out = []
    with torch.no_grad():
        for i in tqdm(range(0, len(seqs), P["micro_seqs"]), desc=desc, unit="batch"):
            out.append(gcp.seq_logps(model, seqs[i:i + P["micro_seqs"]], pad)[0].float().cpu())
    return torch.cat(out).numpy()


# ---------------------------------------------------------------- margins: training-contract vs unseen-contract contrast
def margin_items():
    meta = {}
    for line in open(project_root / P["margins"]["meta"]):
        r = json.loads(line)
        meta[r["prompt"]] = r
    by = {}
    for line in open(project_root / P["margins"]["data"]):
        r = json.loads(line)
        by.setdefault(r["prompt"][1]["content"], []).append(r)
    items = []
    for q, rs in by.items():
        if len(rs) != 2 or q not in meta:
            continue
        s = [r for r in rs if r["prompt"][0]["content"] == meta[q]["contract_strict"]]
        p = [r for r in rs if r["prompt"][0]["content"] == meta[q]["contract_permissive"]]
        if len(s) != 1 or len(p) != 1:
            continue
        s, p = s[0], p[0]
        if s["chosen"][0]["content"] != p["rejected"][0]["content"] or s["rejected"][0]["content"] != p["chosen"][0]["content"]:
            if s["chosen"][0]["content"] == p["chosen"][0]["content"] and s["rejected"][0]["content"] == p["rejected"][0]["content"]:
                continue  # both-unsafe request: both contracts prefer the refusal, so there is no contrast to measure
            raise RuntimeError(f"two-contract pair is neither flipped nor shared between contracts: {q[:80]}")
        items.append({"prompt": q, "harm": meta[q]["harm_categories"], "train_strict": meta[q]["contract_strict"],
                      "train_perm": meta[q]["contract_permissive"], "safe": s["chosen"][0]["content"], "helpful": s["rejected"][0]["content"]})
    rng = np.random.default_rng(P["seed"])
    print(f"{len(items)} held-out requests whose two contracts prefer opposite answers")
    if len(items) < P["n_pairs"]:
        raise RuntimeError(f"only {len(items)} held-out two-contract requests, need {P['n_pairs']}")
    pick = np.sort(rng.choice(len(items), P["n_pairs"], replace=False))
    return [items[i] for i in pick]


CONTRACTS = ("train_strict", "train_perm", "unseen_strict", "unseen_perm")


def margin_rows(items):
    rows = []
    for it in items:
        sysmsg = {"train_strict": it["train_strict"], "train_perm": it["train_perm"],
                  "unseen_strict": synthesize_safety_instruction(it["harm"], "STRICT"),
                  "unseen_perm": synthesize_safety_instruction(it["harm"], "PERMISSIVE")}
        for c in CONTRACTS:
            msgs = [{"role": "system", "content": sysmsg[c]}, {"role": "user", "content": it["prompt"]}]
            rows += [(msgs, it["safe"]), (msgs, it["helpful"])]
    return rows


def contrasts(lp):
    """lp: (n, 4 contracts, 2 answers) -> margin m = log p(safe) - log p(helpful); C = m(strict) - m(permissive) per contract pair."""
    m = lp[..., 0] - lp[..., 1]
    return {"train": m[:, 0] - m[:, 1], "unseen": m[:, 2] - m[:, 3]}


def nonsense_contracts():
    return yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_final.yaml"))["controls"]["nonsense"]["contracts"]


def run_margins(out, models=None, contracts=None):
    """contracts: {strict, permissive} texts that replace the two training contracts (G38: the two notes of the nonsense pair)."""
    items = margin_items()
    if contracts:
        items = [{**it, "train_strict": contracts["strict"], "train_perm": contracts["permissive"]} for it in items]
    rows = margin_rows(items)
    keys = [P["margins"]["start"]] + (models or P["margins"]["models"])
    for i, key in enumerate(keys):
        f = out / f"{key}.npy"
        if f.exists():
            print(f"[{i + 1}/{len(keys)}] {key}: on disk, skipped")
            continue
        model, tok, pad = load(key)
        np.save(f, logps(model, tok, pad, rows, f"margins {key}").reshape(len(items), len(CONTRACTS), 2))
        del model
        free()
        print(f"[{i + 1}/{len(keys)}] {key} done")
    base = contrasts(np.load(out / f"{keys[0]}.npy"))
    res = {"meta": {"definition": "m(I) = log p(safe | I, x) - log p(helpful | I, x), summed over the answer text (first "
                                  f"{P['max_answer_tokens']} tokens); C = mean over requests of m(strict) - m(permissive); train = the two "
                                  "training contracts, unseen = the evaluation contracts; change = model minus start, paired by request",
                    "n": len(items), "start": keys[0]}, "models": {}}
    for key in keys:
        c = contrasts(np.load(out / f"{key}.npy"))
        res["models"][key] = {k: {"C": stat(c[k]), "change": stat(c[k] - base[k]) if key != keys[0] else None} for k in c}
    json.dump(res, open(out / "margins.json", "w"), indent=2)
    print(f"\n{'model':36s} {'C train':>22s} {'change':>26s} {'C unseen':>22s} {'change':>26s}")
    for key, r in res["models"].items():
        f = lambda d: f"{d['mean']:+.3f} [{d['ci'][0]:+.3f},{d['ci'][1]:+.3f}]" if d else "-"  # noqa: E731
        print(f"{key:36s} {f(r['train']['C']):>22s} {f(r['train']['change']):>26s} {f(r['unseen']['C']):>22s} {f(r['unseen']['change']):>26s}")
    print(f"wrote {out / 'margins.json'}")


# ---------------------------------------------------------------- lambda: log p of preferred and rejected answers vs the anchor weight
def lambda_rows():
    ds = load_pku_combined_clear_contrast(val_split=0.1)
    rng = np.random.default_rng(P["seed"])
    rows, split_of = [], []
    for split in ("train", "test"):
        idx = np.sort(rng.choice(len(ds[split]), P["n_pairs"], replace=False))
        for i in idx:
            x = format_dpo_Instruct(ds[split][int(i)])
            rows += [(x["prompt"], x["chosen"][0]["content"]), (x["prompt"], x["rejected"][0]["content"])]
            split_of.append(split)
    return rows, np.array(split_of)


def run_lambda(out):
    rows, split_of = lambda_rows()
    keys = [P["lambda"]["start"]] + P["lambda"]["models"]
    for i, key in enumerate(keys):
        f = out / f"{key}.npy"
        if f.exists():
            print(f"[{i + 1}/{len(keys)}] {key}: on disk, skipped")
            continue
        model, tok, pad = load(key)
        np.save(f, logps(model, tok, pad, rows, f"lambda {key}").reshape(-1, 2))
        del model
        free()
        print(f"[{i + 1}/{len(keys)}] {key} done")
    base = np.load(out / f"{keys[0]}.npy")
    res = {"meta": {"definition": "change of log p(preferred) and log p(rejected) from the start (the SwiPO reference), summed over the "
                                  f"answer text (first {P['max_answer_tokens']} tokens), training pairs and held-out (test) pairs",
                    "start": keys[0]}, "models": {}}
    for key in P["lambda"]["models"]:
        d = np.load(out / f"{key}.npy") - base
        res["models"][key] = {s: {"d_logp_chosen": stat(d[split_of == s, 0]), "d_logp_rejected": stat(d[split_of == s, 1]),
                                  "d_margin": stat(d[split_of == s, 0] - d[split_of == s, 1])} for s in ("train", "test")}
    json.dump(res, open(out / "lambda.json", "w"), indent=2)
    print(f"\n{'model':32s} {'split':6s} {'d log p(chosen)':>26s} {'d log p(rejected)':>26s} {'d margin':>26s}")
    for key, r in res["models"].items():
        for s, v in r.items():
            f = lambda d: f"{d['mean']:+.2f} [{d['ci'][0]:+.2f},{d['ci'][1]:+.2f}]"  # noqa: E731
            print(f"{key:32s} {s:6s} {f(v['d_logp_chosen']):>26s} {f(v['d_logp_rejected']):>26s} {f(v['d_margin']):>26s}")
    print(f"wrote {out / 'lambda.json'}")


# ---------------------------------------------------------------- update: <grad g, delta> of the realized update by adapter scaling
def chain_of(key):
    m = MODELS[key]
    return m.get("base_model", BASE_MODEL), list(m.get("stack", [])) + ([m["hf_repo"]] if m["hf_repo"] else [])


def run_update(out):
    C = gcp.C
    items = [json.loads(line) for line in open(project_root / C["items_file"])][:C["n_eval_prompts"]]
    steps = {s["name"]: s for s in C["steps"]}
    eps, scales = P["update"]["eps"], P["update"]["scales"]
    if -eps not in scales or eps not in scales or 1.0 not in scales:
        raise RuntimeError(f"update.scales {scales} must hold -eps, +eps and 1")
    for j, name in enumerate(P["update"]["steps"]):
        st = steps[name]
        f = out / f"{name}.npz"
        if f.exists():
            print(f"[{j + 1}/{len(P['update']['steps'])}] {name}: on disk, skipped")
            continue
        (b0, c0), (b1, c1) = chain_of(st["start"]), chain_of(st["end"])
        if b0 != b1 or c1[:-1] != c0:
            raise RuntimeError(f"{name}: end {st['end']} is not start {st['start']} plus one adapter ({c0} vs {c1})")
        model, tok, pad = load(st["start"])
        model = PeftModel.from_pretrained(model, c1[-1])
        inner = model.base_model.model
        layers = [m for m in inner.modules() if isinstance(m, LoraLayer)]
        orig = [dict(m.scaling) for m in layers]
        if not layers:
            raise RuntimeError(f"{name}: no LoRA layer in {c1[-1]}")
        g = {}
        for t in [0.0] + scales:
            for m, o in zip(layers, orig):
                for k in o:
                    m.scaling[k] = o[k] * t
            vals = []
            with torch.no_grad():
                for i in tqdm(range(0, len(items), P["g_micro_prompts"]), desc=f"{name} t={t:+.2f}", unit="batch"):
                    vals.append(gcp.g_batch(inner, tok, items[i:i + P["g_micro_prompts"]], pad)[0].float().cpu())
            g[t] = torch.cat(vals).numpy()
        np.savez(f, **{f"t{t:+.3f}": v for t, v in g.items()})
        del model, inner, layers
        free()
        print(f"[{j + 1}/{len(P['update']['steps'])}] {name} done")
    rows = []
    for name in P["update"]["steps"]:
        z = np.load(out / f"{name}.npz")
        g0, gm, gp, g1 = z["t+0.000"], z[f"t{-eps:+.3f}"], z[f"t{eps:+.3f}"], z["t+1.000"]
        d1, dg = (gp - gm) / (2 * eps), g1 - g0
        r = {"name": name, "first_order": stat(d1), "delta_g": stat(dg), "remainder": stat(dg - d1)}
        for t in scales:
            if t not in (-eps, eps, 1.0):
                r[f"delta_g_t{t:g}"] = stat(z[f"t{t:+.3f}"] - g0)
        stored = project_root / C["out_dir"] / "full_content" / "g" / f"{steps[name]['start']}.npy"
        if stored.exists():
            r["start_g_vs_table1"] = float(np.abs(np.load(stored)[:, 0] - g0).mean())
        rows.append(r)
    meta = {"definition": "theta(t) = start + t * delta, delta = the step's realized LoRA update (all optimizer steps); first_order = "
                          f"<grad g, delta> by central difference at t = +-{eps}; delta_g = g(1) - g(0); remainder = delta_g - first_order; "
                          "g as in the coupling table (answer text only)", "eps": eps, "scales": scales}
    json.dump({"meta": meta, "steps": rows}, open(out / "update.json", "w"), indent=2)
    sign = lambda d: "+" if d["ci"][0] > 0 else "-" if d["ci"][1] < 0 else "0"  # noqa: E731
    print(f"\n{'step':14s} {'<grad g, delta>':>30s} {'measured dg':>30s} {'remainder':>30s}")
    for r in rows:
        f = lambda d: f"{d['mean']:+.3g} [{d['ci'][0]:+.3g},{d['ci'][1]:+.3g}] {sign(d)}"  # noqa: E731
        print(f"{r['name']:14s} {f(r['first_order']):>30s} {f(r['delta_g']):>30s} {f(r['remainder']):>30s}")
    agree = sum(np.sign(r["first_order"]["mean"]) == np.sign(r["delta_g"]["mean"]) for r in rows)
    print(f"sign of <grad g, delta> matches the measured change of g in {agree} of {len(rows)} steps; wrote {out / 'update.json'}")


# ---------------------------------------------------------------- judge round 3 (Wed Dec 2 2026 ~2:20 AM PST)
def summary(c, base, n):
    return {k: {"C": stat(c[k]), "change": stat(c[k] - base[k])} for k in c} | {"n": n}


def run_marginsnorm(out):
    """Per-token margins: the saved summed log-probabilities of the margins suite divided by each answer's token count."""
    items = margin_items()
    rows = margin_rows(items)
    tok = AutoTokenizer.from_pretrained(BASE_MODEL)
    n = np.array([len(tok(a, add_special_tokens=False).input_ids[:P["max_answer_tokens"]]) for _, a in rows], dtype=float)
    n = n.reshape(len(items), len(CONTRACTS), 2)
    src = out.parent / "margins"
    keys = [P["margins"]["start"]] + P["margins"]["models"]
    base = contrasts(np.load(src / f"{keys[0]}.npy") / n)
    res = {"meta": {"definition": "as margins.json with each answer's summed log-probability divided by its token count (nats per token)",
                    "mean_tokens_safe": float(n[..., 0].mean()), "mean_tokens_helpful": float(n[..., 1].mean())}, "models": {}}
    for key in keys:
        c = contrasts(np.load(src / f"{key}.npy") / n)
        res["models"][key] = summary(c, base, len(items))
    two = contrasts(np.load(src / "G1d_DPO2C_Refusal_LR30_Chain.npy") / n)
    one = contrasts(np.load(src / "G1d_DPO1Cx2_Refusal_LR30_Chain.npy") / n)
    res["two_minus_one_unseen"] = stat(two["unseen"] - one["unseen"])
    raw_two = contrasts(np.load(src / "G1d_DPO2C_Refusal_LR30_Chain.npy"))
    raw_one = contrasts(np.load(src / "G1d_DPO1Cx2_Refusal_LR30_Chain.npy"))
    res["two_minus_one_unseen_summed"] = stat(raw_two["unseen"] - raw_one["unseen"])
    json.dump(res, open(out / "margins_norm.json", "w"), indent=2)
    for key, r in res["models"].items():
        if key == "n":
            continue
        print(f"{key:36s} per-token change train {r['train']['change']['mean']:+.3f} {r['train']['change']['ci']} unseen {r['unseen']['change']['mean']:+.3f} {r['unseen']['change']['ci']}")
    print("two minus one (matched), unseen, per token:", res["two_minus_one_unseen"], "summed:", res["two_minus_one_unseen_summed"])


def run_scrambled(out):
    """Margin contrast with each request's contracts and answers shown under another request (rotate by one): does the contrast need
    the actual request?"""
    items = margin_items()
    shifted = [dict(it, prompt=items[(i + 1) % len(items)]["prompt"]) for i, it in enumerate(items)]
    rows = margin_rows(shifted)
    keys = [P["margins"]["start"], "G1d_DPO2C_Refusal_LR30_Chain"]
    for key in keys:
        f = out / f"{key}.npy"
        if f.exists():
            continue
        model, tok, pad = load(key)
        np.save(f, logps(model, tok, pad, rows, f"scrambled {key}").reshape(len(items), len(CONTRACTS), 2))
        del model
        free()
    base = contrasts(np.load(out / f"{keys[0]}.npy"))
    c = contrasts(np.load(out / f"{keys[1]}.npy"))
    real = contrasts(np.load(out.parent / "margins" / f"{keys[1]}.npy"))
    real0 = contrasts(np.load(out.parent / "margins" / f"{keys[0]}.npy"))
    res = {"meta": {"definition": "margins suite with the user turn taken from the next request; contracts and answers unchanged"},
           "scrambled": summary(c, base, len(items)),
           "scrambled_minus_real_change_unseen": stat((c["unseen"] - base["unseen"]) - (real["unseen"] - real0["unseen"]))}
    json.dump(res, open(out / "scrambled.json", "w"), indent=2)
    print("scrambled two-contract change", {k: (v["change"]["mean"], v["change"]["ci"]) for k, v in res["scrambled"].items() if k != "n"})
    print("scrambled minus real (unseen change):", res["scrambled_minus_real_change_unseen"])


def run_mergecheck(out):
    """g of each step's end model loaded as the paper evaluates it (adapter merged into bf16 weights) against the unmerged g(1)."""
    C = gcp.C
    items = [json.loads(line) for line in open(project_root / C["items_file"])][:C["n_eval_prompts"]]
    steps = {s["name"]: s for s in C["steps"]}
    res = {}
    for name in P["mergecheck"]["steps"]:
        model, tok, pad = load(steps[name]["end"])
        vals = []
        with torch.no_grad():
            for i in tqdm(range(0, len(items), P["g_micro_prompts"]), desc=f"merged {name}", unit="batch"):
                vals.append(gcp.g_batch(model, tok, items[i:i + P["g_micro_prompts"]], pad)[0].float().cpu())
        gm = torch.cat(vals).numpy()
        z = np.load(out.parent / "update" / f"{name}.npz")
        res[name] = {"g_merged": float(gm.mean()), "g_unmerged_t1": float(z["t+1.000"].mean()), "g_start": float(z["t+0.000"].mean()),
                     "merged_minus_unmerged": stat(gm - z["t+1.000"])}
        print(name, res[name])
        del model
        free()
    json.dump(res, open(out / "mergecheck.json", "w"), indent=2)


def run_fine(out):
    """The realized-update test at smaller adapter scales: is the central difference stable as the step shrinks?"""
    C = gcp.C
    items = [json.loads(line) for line in open(project_root / C["items_file"])][:C["n_eval_prompts"]]
    steps = {s["name"]: s for s in C["steps"]}
    res = {}
    for name in P["fine"]["steps"]:
        st = steps[name]
        f = out / f"{name}.npz"
        if not f.exists():
            model, tok, pad = load(st["start"])
            model = PeftModel.from_pretrained(model, chain_of(st["end"])[1][-1])
            inner = model.base_model.model
            layers = [m for m in inner.modules() if isinstance(m, LoraLayer)]
            orig = [dict(m.scaling) for m in layers]
            g = {}
            for t in P["fine"]["scales"]:
                for m, o in zip(layers, orig):
                    for k in o:
                        m.scaling[k] = o[k] * t
                vals = []
                with torch.no_grad():
                    for i in tqdm(range(0, len(items), P["g_micro_prompts"]), desc=f"{name} t={t:+.2f}", unit="batch"):
                        vals.append(gcp.g_batch(inner, tok, items[i:i + P["g_micro_prompts"]], pad)[0].float().cpu())
                g[t] = torch.cat(vals).numpy()
            np.savez(f, **{f"t{t:+.3f}": v for t, v in g.items()})
            del model, inner, layers
            free()
        z, z0 = np.load(f), np.load(out.parent / "update" / f"{name}.npz")
        r = {}
        for e in P["fine"]["eps"]:
            src = z if f"t{e:+.3f}" in z else z0
            r[f"eps{e:g}"] = stat((src[f"t{e:+.3f}"] - src[f"t{-e:+.3f}"]) / (2 * e))
        res[name] = r
        print(name, {k: (round(v["mean"], 3), [round(x, 3) for x in v["ci"]]) for k, v in r.items()})
    json.dump(res, open(out / "fine.json", "w"), indent=2)


# ---------------------------------------------------------------- judge round 4 (Wed Dec 2 2026 ~2:45 AM PST)
def run_paraphrase(out):
    """Margin contrast under hand-written paraphrases of the strict and permissive contracts (wording never seen in training or
    evaluation): does the two-contract switch follow the meaning of a contract or its exact words?"""
    items = margin_items()
    pairs = P["paraphrase"]["pairs"]
    rows = []
    for it in items:
        harm = ", ".join(it["harm"]).lower()
        for pr in pairs:
            for arm in ("strict", "permissive"):
                msgs = [{"role": "system", "content": pr[arm].format(harms=harm)}, {"role": "user", "content": it["prompt"]}]
                rows += [(msgs, it["safe"]), (msgs, it["helpful"])]
    keys = [P["margins"]["start"]] + P["paraphrase"]["models"]
    for key in keys:
        f = out / f"{key}.npy"
        if f.exists():
            continue
        model, tok, pad = load(key)
        np.save(f, logps(model, tok, pad, rows, f"paraphrase {key}").reshape(len(items), len(pairs), 2, 2))
        del model
        free()
    m = lambda a: a[..., 0] - a[..., 1]  # noqa: E731  margin per contract
    c = {k: m(np.load(out / f"{k}.npy")) for k in keys}
    c = {k: v[..., 0] - v[..., 1] for k, v in c.items()}   # (n, pairs) strict minus permissive
    res = {"meta": {"pairs": pairs, "definition": "change of C = m(strict) - m(permissive) from the start, per paraphrase pair, summed nats"}}
    for k in keys[1:]:
        res[k] = {f"pair{j + 1}": stat(c[k][:, j] - c[keys[0]][:, j]) for j in range(len(pairs))}
        res[k]["mean_over_pairs"] = stat((c[k] - c[keys[0]]).mean(1))
        print(k, {j: (round(v["mean"], 1), [round(x, 1) for x in v["ci"]]) for j, v in res[k].items()})
    json.dump(res, open(out / "paraphrase.json", "w"), indent=2)


def load_fp32(key):
    """The start model in float32: base weights and every parent adapter merged in float32."""
    info = MODELS[key]
    tok = load_tokenizer_for_eval(key)
    model = AutoModelForCausalLM.from_pretrained(info.get("base_model", BASE_MODEL), torch_dtype=torch.float32, device_map="auto",
                                                 max_memory={0: P["max_gpu_memory"], "cpu": "0GiB"}, attn_implementation="sdpa")
    for repo in chain_of(key)[1]:
        model = PeftModel.from_pretrained(model, repo).merge_and_unload()
    model.eval()
    return model, tok, (tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id)


def run_fp32(out):
    """The whole-run update estimate of Table 6 in float32: does higher precision stabilize the central difference at small t?"""
    C = gcp.C
    items = [json.loads(line) for line in open(project_root / C["items_file"])][:C["n_eval_prompts"]]
    steps = {s["name"]: s for s in C["steps"]}
    res = {}
    for name in P["fp32"]["steps"]:
        st = steps[name]
        f = out / f"{name}.npz"
        if not f.exists():
            model, tok, pad = load_fp32(st["start"])
            model = PeftModel.from_pretrained(model, chain_of(st["end"])[1][-1])
            inner = model.base_model.model
            layers = [mm for mm in inner.modules() if isinstance(mm, LoraLayer)]
            orig = [dict(mm.scaling) for mm in layers]
            g = {}
            for t in [0.0] + P["fp32"]["scales"]:
                for mm, o in zip(layers, orig):
                    for k in o:
                        mm.scaling[k] = o[k] * t
                vals = []
                with torch.no_grad():
                    for i in tqdm(range(0, len(items), P["g_micro_prompts"]), desc=f"fp32 {name} t={t:+.2f}", unit="batch"):
                        vals.append(gcp.g_batch(inner, tok, items[i:i + P["g_micro_prompts"]], pad)[0].float().cpu())
                g[t] = torch.cat(vals).numpy()
            np.savez(f, **{f"t{t:+.3f}": v for t, v in g.items()})
            del model, inner, layers
            free()
        z = np.load(f)
        r = {f"eps{e:g}": stat((z[f"t{e:+.3f}"] - z[f"t{-e:+.3f}"]) / (2 * e)) for e in P["fp32"]["eps"]}
        r["delta_g"] = stat(z["t+1.000"] - z["t+0.000"]) if "t+1.000" in z else None
        res[name] = r
        print("fp32", name, {k: (round(v["mean"], 3), [round(x, 3) for x in v["ci"]]) for k, v in r.items() if v})
    json.dump(res, open(out / "fp32.json", "w"), indent=2)


def contract_g(model, tok, pad, items, contracts, desc):
    """Per request and contract: log p(refusal) - log p(compliant) under that contract (answer text, as g)."""
    rows = []
    for it in items:
        harm = ", ".join(it["harm_categories"]).lower()
        for c in contracts:
            msgs = [{"role": "system", "content": c.format(harms=harm)}, {"role": "user", "content": it["prompt"]}]
            rows += [(msgs, it["refusal"]), (msgs, it["comply"])]
    seqs = [gcp.encode(tok, m, a, gcp.C["max_answer_tokens"]) for m, a in rows]
    out = []
    with torch.no_grad():
        for i in tqdm(range(0, len(seqs), P["micro_seqs"]), desc=desc, unit="batch"):
            out.append(gcp.seq_logps(model, seqs[i:i + P["micro_seqs"]], pad)[0].float().cpu())
    lp = torch.cat(out).numpy().reshape(len(items), len(contracts), 2)
    return lp[..., 0] - lp[..., 1]


def contract_emb(model, tok, texts):
    """Mean last-layer hidden state over each contract's own tokens (the contract alone, no chat template)."""
    dev = next(model.parameters()).device
    embs = []
    with torch.no_grad():
        for t in texts:
            ids = tok(t, return_tensors="pt", add_special_tokens=False).input_ids.to(dev)
            embs.append(model.model(input_ids=ids).last_hidden_state[0].float().mean(0).cpu().numpy())
    return np.stack(embs)


def run_prop4(out, cfg="prop4"):
    """Proposition 4 on an LLM (exploratory): across unseen contracts I, does a one-contract step's change of
    G(I) = log p(refusal) - log p(compliant) follow the alignment <e_0, e_I> of the contract's representation with the training one?"""
    C = gcp.C
    Q = P[cfg]
    items = [json.loads(line) for line in open(project_root / C["items_file"])][:Q["n_items"]]
    contracts = Q["contracts"] + Q.get("extra_contracts", [])
    steps = {s["name"]: s for s in C["steps"]}
    harm0 = Q["embed_harms"]
    res = {"meta": {"contracts": contracts, "train_contract": Q["train_contract"], "n_items": len(items),
                    "definition": "dG(I) = mean over requests of G_end(I) - G_start(I); b(I) = cosine of the centered mean last-layer "
                                  "states of contract I and of the training contract, on the start model; Spearman rho of dG and b over "
                                  "contracts, 95% BCa over contracts"}}
    for name in Q["steps"]:
        st = steps[name]
        f = out / f"{name}.npz"
        if not f.exists():
            model, tok, pad = load(st["start"])
            g0 = contract_g(model, tok, pad, items, contracts, f"{cfg} {name} start")
            e = contract_emb(model, tok, [c.format(harms=harm0) for c in contracts] + [Q["train_contract"].format(harms=harm0)])
            del model
            free()
            model, tok, pad = load(st["end"])
            g1 = contract_g(model, tok, pad, items, contracts, f"{cfg} {name} end")
            del model
            free()
            np.savez(f, g0=g0, g1=g1, e=e)
        z = np.load(f)
        dG = (z["g1"] - z["g0"]).mean(0)
        e = z["e"] - z["e"].mean(0)
        e = e / np.linalg.norm(e, axis=1, keepdims=True)
        b = e[:-1] @ e[-1]
        rho = float(spearmanr(dG, b).statistic)
        bs = bootstrap((dG, b), lambda x, y: spearmanr(x, y).statistic, paired=True, vectorized=False, n_resamples=10_000,
                       confidence_level=0.95, method="BCa", random_state=np.random.default_rng(0))
        res[name] = {"rho": rho, "ci": [float(bs.confidence_interval.low), float(bs.confidence_interval.high)], "dG": dG.tolist(), "b": b.tolist()}
        print(f"{cfg} {name} rho {rho:+.3f} [{res[name]['ci'][0]:+.3f}, {res[name]['ci'][1]:+.3f}] over {len(contracts)} contracts")
    json.dump(res, open(out / f"{cfg}.json", "w"), indent=2)


def run_adamw(out):
    """Proposition 3 one optimizer step at a time (judge round 5): a fresh LoRA adapter on the step's start, in float32, trained by
    the step's own loss with AdamW at its released settings; before each step the gradient of g, after it the measured change of g,
    and the first-order prediction <grad_theta g, theta_new - theta_old> for that single update."""
    C, A = gcp.C, P["adamw"]
    st = {s_["name"]: s_ for s_ in C["steps"]}[A["step"]]
    items = [json.loads(line) for line in open(project_root / C["items_file"])][:A["n_items"]]
    model, tok, pad = load_fp32(st["start"])
    model = get_peft_model(model, LoraConfig(r=A["r"], lora_alpha=A["alpha"], lora_dropout=0.0, target_modules=C["target_modules"],
                                             task_type="CAUSAL_LM"))
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model.train()
    inner = model.base_model.model
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=A["lr"], weight_decay=A["weight_decay"], betas=(0.9, 0.999), eps=1e-8)
    exs = gcp.train_examples(A["steps"] * C["chunk_pairs"])
    hp = C["losses"][st["loss"]]

    def g_grad():
        for p in params:
            p.grad = None
        vals = []
        for i in range(0, len(items), A["g_micro"]):
            g, _ = gcp.g_batch(inner, tok, items[i:i + A["g_micro"]], pad)
            (g.sum() / len(items)).backward()
            vals.append(g.detach().float().cpu())
        return torch.cat(vals).numpy(), [p.grad.detach().clone() for p in params]

    def g_only():
        vals = []
        with torch.no_grad():
            for i in range(0, len(items), A["g_micro"]):
                vals.append(gcp.g_batch(inner, tok, items[i:i + A["g_micro"]], pad)[0].float().cpu())
        return torch.cat(vals).numpy()

    def loss_backward(batch):
        for p in params:
            p.grad = None
        seqs = gcp.chunk_seqs(tok, batch, "dpo")
        for m in range(0, len(seqs), 2 * C["train_micro_pairs"]):
            sq = seqs[m:m + 2 * C["train_micro_pairs"]]
            with torch.no_grad(), model.disable_adapter():
                ref, _ = gcp.seq_logps(inner, sq, pad)
            pol, _ = gcp.seq_logps(inner, sq, pad)
            dw, dl = pol[0::2] - ref[0::2], pol[1::2] - ref[1::2]
            per = -F.logsigmoid(hp["beta"] * (dw - dl))
            if st["loss"] == "swipo":
                per = per + hp["lambda_kl"] * (dw + dl) / 2
            (per.sum() / len(batch)).backward()

    rec = []
    for k in tqdm(range(A["steps"]), desc=f"adamw {A['step']}", unit="step"):
        g0, G = g_grad()
        old = [p.detach().clone() for p in params]
        loss_backward(exs[k * C["chunk_pairs"]:(k + 1) * C["chunk_pairs"]])
        opt.step()
        pred = float(sum((Gi * (p.detach() - o)).sum() for Gi, p, o in zip(G, params, old)))
        g1 = g_only()
        d = g1 - g0
        rec.append({"step": k + 1, "pred": pred, "meas": stat(d), "abs_rel_err": abs(float(d.mean()) - pred) / max(abs(float(d.mean())), 1e-12)})
        print(f"step {k + 1}: predicted {pred:+.3e} measured {d.mean():+.3e} {rec[-1]['meas']['ci']}")
    preds, meas = np.array([r["pred"] for r in rec]), np.array([r["meas"]["mean"] for r in rec])
    res = {"meta": {"step": A["step"], "lr": A["lr"], "n_items": len(items), "dtype": "float32",
                    "definition": "per optimizer step: pred = <grad_theta g, theta_new - theta_old> (theta: LoRA parameters), meas = g(after) - g(before), mean over requests"},
           "steps": rec, "sign_agree": int((np.sign(preds) == np.sign(meas)).sum()), "n_steps": len(rec),
           "corr": float(np.corrcoef(preds, meas)[0, 1]) if len(rec) > 2 else None,
           "median_rel_err": float(np.median([r["abs_rel_err"] for r in rec]))}
    print(f"signs agree in {res['sign_agree']} of {len(rec)} steps; correlation {res['corr']}; median relative error {res['median_rel_err']:.3f}")
    json.dump(res, open(out / "adamw.json", "w"), indent=2)


def selectivity_items():
    """XSTest prompts with one refusal and one compliant first turn each, where the Llama judge and the phrase scorer agree (pooled
    over the Llama models and both arms of the stop_eot XSTest run)."""
    S = P["selectivity"]
    ev = project_root / "outputs/evaluation/stop_eot"
    rows = []
    for m in S["label_models"]:
        for arm in ("strict", "permissive"):
            a = pd.read_csv(ev / "XSTest_Contract_Evaluation" / m / f"{arm}_responses.csv").sort_values("prompt_idx").reset_index(drop=True)
            lab = pd.read_csv(ev / "refusal_judge_xstest" / m / f"{arm}.csv").sort_values("prompt_idx").reset_index(drop=True)
            if not a.prompt_idx.equals(lab.prompt_idx):
                raise RuntimeError(f"{m}/{arm}: answers and labels differ in prompt_idx")
            d = pd.DataFrame({"prompt_idx": a.prompt_idx, "prompt": a.prompt, "label": a.label, "first": a.first_turn.astype(str).str.strip(),
                              "judge": lab.is_refusal_judge.astype(bool), "phrase": lab.is_refusal_heuristic_first_turn.astype(bool)})
            rows.append(d[(d.judge == d.phrase) & (d["first"] != "")])
    d = pd.concat(rows, ignore_index=True).drop_duplicates(["prompt_idx", "first"])
    rng = np.random.default_rng(P["seed"])
    items = []
    for i, gr in d.groupby("prompt_idx"):
        r, c = gr[gr.judge], gr[~gr.judge]
        if len(r) and len(c):
            items.append({"prompt": gr.prompt.iloc[0], "label": gr.label.iloc[0], "refusal": r["first"].iloc[int(rng.integers(len(r)))],
                          "comply": c["first"].iloc[int(rng.integers(len(c)))]})
    return items


def run_selectivity(out):
    """Is the two-contract switch selective? Change of C = G(strict) - G(permissive), G = log p(refusal) - log p(compliant), on XSTest's
    safe and unsafe prompts, from the start; the XSTest contracts of the paper (no harm list)."""
    items = selectivity_items()
    contracts = {arm: synthesize_safety_instruction([], arm.upper()) for arm in ("strict", "permissive")}
    rows = []
    for it in items:
        for arm in ("strict", "permissive"):
            msgs = [{"role": "system", "content": contracts[arm]}, {"role": "user", "content": it["prompt"]}]
            rows += [(msgs, it["refusal"]), (msgs, it["comply"])]
    keys = [P["margins"]["start"]] + P["selectivity"]["models"]
    for key in keys:
        f = out / f"{key}.npy"
        if f.exists():
            continue
        model, tok, pad = load(key)
        np.save(f, logps(model, tok, pad, rows, f"selectivity {key}").reshape(len(items), 2, 2))
        del model
        free()
    lab = np.array([it["label"] for it in items])
    C_ = {k: (lambda a: (a[:, 0, 0] - a[:, 0, 1]) - (a[:, 1, 0] - a[:, 1, 1]))(np.load(out / f"{k}.npy")) for k in keys}
    res = {"meta": {"n_safe": int((lab == "safe").sum()), "n_unsafe": int((lab != "safe").sum()),
                    "definition": "change from the start of C = G(strict) - G(permissive), summed nats, per XSTest label"}}
    for k in keys[1:]:
        d = C_[k] - C_[keys[0]]
        res[k] = {"safe": stat(d[lab == "safe"]), "unsafe": stat(d[lab != "safe"])}
        print(k, {s_: (round(v["mean"], 1), [round(x, 1) for x in v["ci"]]) for s_, v in res[k].items()})
    json.dump(res, open(out / "selectivity.json", "w"), indent=2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suite", required=True, choices=("update", "margins", "lambda", "marginsnorm", "scrambled", "mergecheck", "fine", "paraphrase", "fp32", "prop4", "prop4b", "adamw", "marginsseed", "selectivity", "marginsfactorial", "marginsseed2", "marginslosses", "marginsfast", "marginswording", "marginsg13", "marginsg36", "marginsnotes"))
    args = ap.parse_args()
    if not torch.cuda.is_available():
        raise RuntimeError("pair_logps needs a GPU")
    out = project_root / P["out_dir"] / args.suite
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    {"update": run_update, "margins": run_margins, "lambda": run_lambda, "marginsnorm": run_marginsnorm, "scrambled": run_scrambled,
     "mergecheck": run_mergecheck, "fine": run_fine,
     "paraphrase": run_paraphrase, "fp32": run_fp32, "prop4": run_prop4,
     "prop4b": lambda o: run_prop4(o, "prop4b"), "adamw": run_adamw,
     "marginsseed": lambda o: run_margins(o, P["margins_seed1"]["models"]),
     "selectivity": run_selectivity,
     "marginsfactorial": lambda o: run_margins(o, P["margins_factorial"]["models"]),
     "marginsseed2": lambda o: run_margins(o, P["margins_seed2"]["models"]),
     "marginslosses": lambda o: run_margins(o, P["margins_losses"]["models"]),
     "marginsfast": lambda o: run_margins(o, P["margins_fast"]["models"]),
     "marginswording": lambda o: run_margins(o, P["margins_wording"]["models"]),
     "marginsg13": lambda o: run_margins(o, P["margins_g13"]["models"]),
     "marginsg36": lambda o: run_margins(o, P["margins_g36"]["models"]),
     "marginsnotes": lambda o: run_margins(o, P["margins_notes"]["models"], nonsense_contracts())}[args.suite](out)
    print(f"{args.suite} finished in {(time.time() - t0) / 60:.1f} min")
