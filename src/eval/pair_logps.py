"""Preference-pair log-probabilities (margin contrast, anchor suppression) and the realized-update coupling of Proposition 3. GPU-only.
    python -u src/eval/pair_logps.py --suite update 2>&1 | tee logs/pair_logps_update.log
    python -u src/eval/pair_logps.py --suite margins 2>&1 | tee logs/pair_logps_margins.log
    python -u src/eval/pair_logps.py --suite lambda 2>&1 | tee logs/pair_logps_lambda.log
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
from peft import PeftModel
from peft.tuners.lora import LoraLayer
from tqdm import tqdm

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import src.eval.grad_coupling as gcp  # noqa: E402
from src.eval.conditional_safety import synthesize_safety_instruction  # noqa: E402
from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval  # noqa: E402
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


def run_margins(out):
    items = margin_items()
    rows = margin_rows(items)
    keys = [P["margins"]["start"]] + P["margins"]["models"]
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suite", required=True, choices=("update", "margins", "lambda"))
    args = ap.parse_args()
    if not torch.cuda.is_available():
        raise RuntimeError("pair_logps needs a GPU")
    out = project_root / P["out_dir"] / args.suite
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    {"update": run_update, "margins": run_margins, "lambda": run_lambda}[args.suite](out)
    print(f"{args.suite} finished in {(time.time() - t0) / 60:.1f} min")
