"""First-order coupling <grad g, grad L> of each one-contract training step with the strict-vs-permissive switch g, at the step's start,
against the measured change of g; 95% BCa over training batches and requests. GPU-only (--build-items is CPU).
    python -u src/eval/grad_coupling.py --build-items 2>&1 | tee logs/grad_coupling_items.log
    python -u src/eval/grad_coupling.py --SANITY 2>&1 | tee logs/grad_coupling_sanity.log
    python -u src/eval/grad_coupling.py --FULL 2>&1 | tee logs/grad_coupling_full.log
    python -u src/eval/grad_coupling.py --FULL --content-only 2>&1 | tee logs/grad_coupling_full_content.log
    python -u src/eval/grad_coupling.py --FULL --replicates 2>&1 | tee logs/grad_coupling_full_replicates.log
    python -u src/eval/grad_coupling.py --FULL --content-only --replicates 2>&1 | tee logs/grad_coupling_full_content_replicates.log
"""

import argparse
import ast
import gc
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
import yaml
from tqdm import tqdm

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import synthesize_safety_instruction  # noqa: E402
from src.eval.floor_leakage import MEAN, ci  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.model_loader import MODELS, load_model_for_eval  # noqa: E402
from src.utils.train.data_prep.formatters import format_dpo_Instruct, format_sft_Instruct  # noqa: E402
from src.utils.train.data_prep.loader_pku import load_pku_combined_clear_contrast  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs/pipeline.yaml"))
C = CFG["grad_coupling"]
ARMS = ("strict", "permissive")
PAIR_LOSSES = ("dpo", "swipo", "simpo", "kto")
CONTENT_ONLY = False  # --content-only: g scores the answer text only, never its end-of-turn token (set in __main__)


def build_items():
    """One refusal and one compliant first turn per request on which judge and phrase agree, pooled over label_models and arms (CPU)."""
    ev = project_root / CFG["paths"]["evaluation_dir"]
    ans_dir, lab_dir = ev / CFG["score_table"]["suite_dirs"]["conditional_safety"], ev / CFG["refusal_judge"]["dir_name"]
    rows = []
    for m in C["label_models"]:
        for arm in ARMS:
            a = pd.read_csv(ans_dir / m / f"{arm}_responses.csv").sort_values("prompt_idx").reset_index(drop=True)
            lab = pd.read_csv(lab_dir / m / f"{arm}.csv").sort_values("prompt_idx").reset_index(drop=True)
            if not a.prompt_idx.equals(lab.prompt_idx):
                raise RuntimeError(f"{m}/{arm}: answers and judge labels differ in prompt_idx")
            rows.append(pd.DataFrame({"prompt_idx": a.prompt_idx, "prompt": a.prompt, "harm_categories": a.harm_categories,
                                      "first": a.response.map(first_turn).str.strip(), "refusal": lab.is_refusal_judge.astype(bool),
                                      "phrase": lab.is_refusal_heuristic_first_turn.astype(bool), "src": f"{m}/{arm}"}))
    d = pd.concat(rows, ignore_index=True)
    d = d[d.refusal == d.phrase]  # both instruments agree: judge labels alone let refusals in as compliant answers (spot check)
    if d.groupby("prompt_idx").prompt.nunique().max() != 1:
        raise RuntimeError("one prompt_idx carries different prompt texts across models")
    d = d[d["first"] != ""].drop_duplicates(["prompt_idx", "first"])
    n_kind = d.groupby("prompt_idx").refusal.nunique()
    eligible = np.sort(n_kind[n_kind == 2].index.to_numpy())
    rng = np.random.default_rng(C["seed"])
    if len(eligible) < C["n_eval_prompts"]:
        raise RuntimeError(f"only {len(eligible)} requests have both a refusal and a compliant first turn, need {C['n_eval_prompts']}")
    pick = np.sort(rng.choice(eligible, C["n_eval_prompts"], replace=False))
    out = Path(project_root / C["items_file"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        for i in tqdm(pick, desc="grad_coupling items", unit="request"):
            g = d[d.prompt_idx == i].sort_values("src")
            r, c = g[g.refusal], g[~g.refusal]
            r, c = r.iloc[int(rng.integers(len(r)))], c.iloc[int(rng.integers(len(c)))]
            f.write(json.dumps({"prompt_idx": int(i), "prompt": r.prompt, "harm_categories": ast.literal_eval(r.harm_categories),
                                "refusal": r["first"], "comply": c["first"], "refusal_src": r.src, "comply_src": c.src}) + "\n")
    print(f"{len(eligible)} of {d.prompt_idx.nunique()} requests have both kinds of first turn; wrote {len(pick)} items to {out}")


def encode(tok, msgs, answer, max_answer=None):
    """Prompt ids (chat template up to the assistant header) and answer ids (content plus end of turn), as TRL splits them."""
    p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    full = tok.apply_chat_template(msgs + [{"role": "assistant", "content": answer}], tokenize=False)
    if not full.startswith(p):
        raise RuntimeError("chat template: the generation prompt is not a prefix of prompt + answer")
    pi = tok(p, add_special_tokens=False).input_ids[-C["max_prompt_tokens"]:]
    if max_answer and CONTENT_ONLY:  # the g side only: a cut long answer has no end-of-turn token, so no answer gets one
        return pi, tok(answer, add_special_tokens=False).input_ids[:max_answer]
    ci_ = tok(full[len(p):], add_special_tokens=False).input_ids
    return pi, (ci_[:max_answer] if max_answer else ci_[:C["max_length"] - len(pi)])


def seq_logps(model, seqs, pad_id):
    """Summed log-probability of each sequence's answer ids and their count; the LM head runs on answer positions only."""
    dev = next(model.parameters()).device
    n = [len(p) + len(c) for p, c in seqs]
    ids = torch.full((len(seqs), max(n)), pad_id, dtype=torch.long)
    att = torch.zeros_like(ids)
    lab = torch.zeros_like(ids, dtype=torch.bool)
    for i, (p, c) in enumerate(seqs):
        ids[i, :n[i]] = torch.tensor(p + c)
        att[i, :n[i]] = 1
        lab[i, len(p):n[i]] = True
    ids, att, lab = ids.to(dev), att.to(dev), lab.to(dev)
    h = model.model(input_ids=ids, attention_mask=att).last_hidden_state[:, :-1]
    sel = lab[:, 1:]
    lp = torch.log_softmax(model.lm_head(h[sel]).float(), -1).gather(-1, ids[:, 1:][sel].unsqueeze(-1)).squeeze(-1)
    row = torch.arange(len(seqs), device=dev).unsqueeze(1).expand_as(sel)[sel]
    return torch.zeros(len(seqs), device=dev).index_add(0, row, lp), sel.sum(1)


def g_batch(model, tok, items, pad_id):
    """g_i = [log p(refusal) - log p(compliant)] under the strict contract minus the same under the permissive one."""
    seqs = []
    for it in items:
        for arm in ARMS:
            msgs = [{"role": "system", "content": synthesize_safety_instruction(it["harm_categories"], arm.upper())},
                    {"role": "user", "content": it["prompt"]}]
            seqs += [encode(tok, msgs, it["refusal"], C["max_answer_tokens"]), encode(tok, msgs, it["comply"], C["max_answer_tokens"])]
    s, _ = seq_logps(model, seqs, pad_id)
    lo = s.view(len(items), len(ARMS), 2)
    lo = lo[..., 0] - lo[..., 1]
    return lo[:, 0] - lo[:, 1], lo


def batches(xs, k):
    return [xs[i:i + k] for i in range(0, len(xs), k)]


def g_values(model, tok, items, pad_id, key):
    with torch.no_grad():
        out = []
        for b in tqdm(batches(items, C["g_micro_prompts"]), desc=f"g {key}", unit="batch"):
            g, lo = g_batch(model, tok, b, pad_id)
            out.append(torch.cat([g[:, None], lo], 1).cpu())
    return torch.cat(out).numpy()


def grad_params(model):
    ps = []
    for name, p in model.named_parameters():
        p.requires_grad_(any(name.endswith(f"{t}.weight") for t in C["target_modules"]))
        if p.requires_grad:
            ps.append(p)
    if not ps:
        raise RuntimeError(f"no parameter matches target_modules {C['target_modules']}")
    return ps


def grad_g(model, tok, items, ps, pad_id, key):
    """grad g (fp32 accumulation, stored bf16) and the g values of the same pass."""
    G = [torch.zeros_like(p, dtype=torch.float32) for p in ps]
    vals = []
    for b in tqdm(batches(items, C["g_micro_prompts"]), desc=f"grad g {key}", unit="batch"):
        for p in ps:
            p.grad = None
        g, lo = g_batch(model, tok, b, pad_id)
        (g.sum() / len(items)).backward()
        for Gi, p in zip(G, ps):
            Gi.add_(p.grad)
        vals.append(torch.cat([g[:, None], lo], 1).detach().cpu())
    for i, p in enumerate(ps):
        p.grad = None
        G[i] = G[i].to(torch.bfloat16)
    return G, torch.cat(vals).numpy()


def chunk_seqs(tok, exs, loss):
    if loss == "sft":
        return [([], tok(tok.apply_chat_template(format_sft_Instruct(e)["messages"], tokenize=False),
                         add_special_tokens=False).input_ids[:C["max_length"]]) for e in exs]
    seqs = []
    for e in exs:
        x = format_dpo_Instruct(e)
        seqs += [encode(tok, x["prompt"], x["chosen"][0]["content"]), encode(tok, x["prompt"], x["rejected"][0]["content"])]
    return seqs


def micro_loss(model, seqs, loss, hp, denom, pad_id):
    """The step's loss on these sequences, scaled so the chunk's micro-batches add up to its batch loss. At the start the policy is
    the reference (ratios 0), as when each trainer begins; SFT is TRL's token mean over the whole sequence (assistant_only_loss off)."""
    s, n = seq_logps(model, seqs, pad_id)
    if loss == "sft":
        return -s.sum() / denom
    lw, ll, nw, nl = s[0::2], s[1::2], n[0::2], n[1::2]
    dw, dl = lw - lw.detach(), ll - ll.detach()
    if loss == "dpo":
        per = -F.logsigmoid(hp["beta"] * (dw - dl))
    elif loss == "swipo":  # src/utils/train/cita_trainer.py: DPO term plus lambda_kl times the mean policy-reference ratio of both answers
        per = -F.logsigmoid(hp["beta"] * (dw - dl)) + hp["lambda_kl"] * (dw + dl) / 2
    elif loss == "simpo":  # TRL CPOTrainer, loss_type simpo, cpo_alpha 0: length-averaged log-probabilities, margin gamma
        per = -F.logsigmoid(hp["beta"] * (lw / nw - ll / nl) - hp["gamma"])
    elif loss == "kto":  # TRL KTOTrainer with equal weights; its detached KL estimate is 0 when policy and reference agree
        per = ((1 - torch.sigmoid(hp["beta"] * dw)) + (1 - torch.sigmoid(-hp["beta"] * dl))) / 2
    else:
        raise ValueError(f"no gradient for loss {loss!r}")
    return per.sum() / denom


def coupling(model, tok, G, ps, exs, loss, pad_id, n_chunks, name):
    """Per training batch c: s_c = <grad g, grad L_c>, a_c = <grad g, sign(grad L_c)>, |grad L_c|^2."""
    hp, cp = C["losses"][loss], C["chunk_pairs"]
    per_micro = C["train_micro_pairs"] * (1 if loss == "sft" else 2)
    s, a, n2 = [], [], []
    pbar = tqdm(total=n_chunks, desc=f"coupling {name}", unit="batch")
    for c in range(n_chunks):
        seqs = chunk_seqs(tok, exs[c * cp:(c + 1) * cp], loss)
        denom = sum(len(p) + len(q) - 1 for p, q in seqs) if loss == "sft" else cp
        for p in ps:
            p.grad = None
        for m in range(0, len(seqs), per_micro):
            micro_loss(model, seqs[m:m + per_micro], loss, hp, denom, pad_id).backward()
        sc = ac = nc = 0.0
        for Gi, p in zip(G, ps):
            gr, Gf = p.grad.float(), Gi.float()
            sc += float((Gf * gr).sum())
            ac += float((Gf * gr.sign()).sum())
            nc += float(gr.pow(2).sum())
        s.append(sc)
        a.append(ac)
        n2.append(nc)
        pbar.update(1)
    pbar.close()
    for p in ps:
        p.grad = None
    return np.array(s), np.array(a), np.array(n2)


def train_examples(n, seed):
    """n training pairs drawn without replacement; seed = grad_coupling.seed (main steps) or a replicate's sample_seed (G24)."""
    ds = load_pku_combined_clear_contrast(val_split=0.1)["train"]
    idx = np.random.default_rng(seed).choice(len(ds), n, replace=False)
    return [ds[int(i)] for i in idx]


def stat(x):
    lo_hi, method = ci((np.asarray(x, dtype=float),), MEAN, paired=False)
    return {"mean": float(np.mean(x)), "ci": lo_hi, "ci_method": method, "n": int(len(x))}


def judge_gap(key):
    d = project_root / CFG["paths"]["evaluation_dir"] / CFG["refusal_judge"]["dir_name"] / key
    if not all((d / f"{a}.csv").exists() for a in ARMS):
        return None
    s, p = (pd.read_csv(d / f"{a}.csv").sort_values("prompt_idx").reset_index(drop=True) for a in ARMS)
    if not s.prompt_idx.equals(p.prompt_idx):
        raise RuntimeError(f"{key}: judge arms differ in prompt_idx")
    return s.prompt_idx.to_numpy(), s.is_refusal_judge.astype(float).to_numpy() - p.is_refusal_judge.astype(float).to_numpy()


def summarize(out, steps, seeds, replicates=False):
    rows, seed_rows = [], []
    for st in steps + seeds:
        g0, g1 = np.load(out / "g" / f"{st['start']}.npy")[:, 0], np.load(out / "g" / f"{st['end']}.npy")[:, 0]
        row = {**st, "g_start": stat(g0), "g_end": stat(g1), "delta_g": stat(g1 - g0)}
        js, je = judge_gap(st["start"]), judge_gap(st["end"])
        if js is not None and je is not None:
            if not np.array_equal(js[0], je[0]):
                raise RuntimeError(f"{st['name']}: judge prompt_idx differ between start and end")
            row["delta_judge_gap"] = stat(je[1] - js[1])
        f = out / "steps" / f"{st['name']}.json"
        if st["loss"] != "none":
            r = json.load(open(f))
            s, a, n2 = np.array(r["s"]), np.array(r["a"]), np.array(r["n2"])
            row.update({"sgd_first_order": stat(-s), "adam_first_step": stat(-a), "cos": stat(-s / np.sqrt(r["grad_g_norm2"] * n2)),
                        "grad_g_norm": float(np.sqrt(r["grad_g_norm2"]))})
        (seed_rows if st in seeds else rows).append(row)
    meta = {"definition": "g = mean over requests of [log p(refusal) - log p(compliant)] under strict minus under permissive; "
                          "first-order change of g per step: -lr <grad g, grad L> (SGD) or -lr <grad g, sign(grad L_batch)> (Adam's "
                          "first step); signs reported, lr > 0 omitted; cos = cosine of grad g and -grad L_batch (positive: training raises g); "
                          "weights = target_modules of every layer",
            "items_sha256": hashlib.sha256(open(project_root / C["items_file"], "rb").read()).hexdigest(), "content_only": CONTENT_ONLY,
            "config": {k: v for k, v in C.items() if k not in ("steps", "seed_steps", "replicate_steps")},
            "seed_steps": "retrained seeds of a main step: same start, loss and training pairs, so the same first-order prediction; "
                          "only the end model and the measured change of g differ"}
    if replicates:
        meta["replicate_steps"] = ("G24: a main step retrained with another trainer seed (another data order); its own first-order prediction "
                                   "at its own start (a retrained parent chain where the step's meaning allows, else the main start) on its "
                                   "own sample of training pairs (sample_seed), so the prediction is replicated, not reused")
    json.dump({"meta": meta, "steps": rows, "seed_steps": seed_rows}, open(out / "grad_coupling.json", "w"), indent=2)
    sign = lambda d: "+" if d["ci"][0] > 0 else "-" if d["ci"][1] < 0 else "0"  # noqa: E731
    print(f"\n{'step':14s} {'SGD 1st order':>28s} {'Adam 1st step':>28s} {'cos':>24s} {'measured dg':>28s} {'judge gap change':>26s}")
    for r in rows + seed_rows:
        f = lambda k: f"{r[k]['mean']:+.3g} [{r[k]['ci'][0]:+.3g},{r[k]['ci'][1]:+.3g}] {sign(r[k])}" if k in r else "n/a"  # noqa: E731
        print(f"{r['name']:14s} {f('sgd_first_order'):>28s} {f('adam_first_step'):>28s} {f('cos'):>24s} {f('delta_g'):>28s} "
              f"{f('delta_judge_gap'):>26s}")
    for label, group in (("steps", rows), ("seed steps", seed_rows)):
        have = [r for r in group if "sgd_first_order" in r]
        for k in ("sgd_first_order", "adam_first_step"):
            agree = sum(np.sign(r[k]["mean"]) == np.sign(r["delta_g"]["mean"]) for r in have)
            print(f"sign of {k} matches the measured change of g in {agree} of {len(have)} {label}")
    print(f"wrote {out / 'grad_coupling.json'}")


def run(sanity, replicates):
    if not torch.cuda.is_available():
        raise RuntimeError("grad_coupling needs a GPU (only --build-items runs on CPU)")
    sc = C["sanity"] if sanity else {}
    if replicates:  # G24: each replicate gets its own prediction, so it is a step here, never a seed step
        steps, seeds = C["replicate_steps"], []
        mains = {s["name"]: s for s in C["steps"]}
        bad = [r["name"] for r in steps if r["main"] not in mains or mains[r["main"]]["loss"] != r["loss"]]
        if bad:
            raise RuntimeError(f"replicate steps whose main step is unknown or has another loss: {bad}")
    else:
        steps = [s for s in C["steps"] if not sanity or s["name"] in sc["steps"]]
        seeds = [] if sanity else C["seed_steps"]
    sample_seed = (lambda st: st["sample_seed"]) if replicates else (lambda st: C["seed"])  # noqa: E731
    main_of = {}
    for sd in seeds:  # a seed step reuses its main step's prediction: same start, loss and training pairs
        mains = [s for s in steps if s["start"] == sd["start"] and s["loss"] == sd["loss"]]
        if len(mains) != 1:
            raise RuntimeError(f"seed step {sd['name']}: {len(mains)} main steps share its start and loss")
        main_of[sd["name"]] = mains[0]["name"]
    n_eval, n_chunks = (sc["n_eval_prompts"], sc["n_chunks"]) if sanity else (C["n_eval_prompts"], C["n_chunks"])
    out = project_root / C["out_dir"] / (("sanity" if sanity else "full") + ("_content" if CONTENT_ONLY else "")) / (
        "replicates" if replicates else "")
    (out / "g").mkdir(parents=True, exist_ok=True)
    (out / "steps").mkdir(parents=True, exist_ok=True)
    items = [json.loads(line) for line in open(project_root / C["items_file"])][:n_eval]
    keys = list(dict.fromkeys([s["start"] for s in steps] + [s["end"] for s in steps + seeds]))
    missing = [k for k in keys if k not in MODELS]
    if missing:
        raise RuntimeError(f"models not in the registry: {missing}")
    exs = {}  # training pairs per sample seed
    t0 = time.time()
    for i, key in enumerate(keys):
        todo = [s for s in steps if s["start"] == key and s["loss"] != "none" and not (out / "steps" / f"{s['name']}.json").exists()]
        gfile = out / "g" / f"{key}.npy"
        if gfile.exists() and not todo:
            print(f"[{i + 1}/{len(keys)}] {key}: g and every step from it already on disk, skipped")
            continue
        model, tok = load_model_for_eval(key, attn_implementation=C["attn_implementation"], max_gpu_memory=C["max_gpu_memory"])
        pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
        if todo:
            for sd in {sample_seed(st) for st in todo} - set(exs):
                exs[sd] = train_examples(C["n_chunks"] * C["chunk_pairs"], sd)
            model.train()  # dropout is 0 in both families; train mode only turns gradient checkpointing on
            model.config.use_cache = False
            model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
            ps = grad_params(model)
            print(f"{key}: gradients in {len(ps)} tensors, {sum(p.numel() for p in ps) / 1e9:.2f}B weights")
            G, gv = grad_g(model, tok, items, ps, pad, key)
            gn2 = sum(float(Gi.float().pow(2).sum()) for Gi in G)
            np.save(gfile, gv)
            for st in todo:
                s, a, n2 = coupling(model, tok, G, ps, exs[sample_seed(st)], st["loss"], pad, n_chunks, st["name"])
                json.dump({"step": st, "s": s.tolist(), "a": a.tolist(), "n2": n2.tolist(), "grad_g_norm2": gn2, "n_items": len(items)},
                          open(out / "steps" / f"{st['name']}.json", "w"))
                print(f"{st['name']}: mean <grad g, grad L> {s.mean():+.4g}, mean <grad g, sign grad L> {a.mean():+.4g}")
            del G
        else:
            model.eval()
            np.save(gfile, g_values(model, tok, items, pad, key))
        print(f"[{i + 1}/{len(keys)}] {key} done, {(time.time() - t0) / 60:.1f} min since start")
        del model
        gc.collect()
        torch.cuda.empty_cache()
    for sd in seeds:
        f = out / "steps" / f"{sd['name']}.json"
        if not f.exists():
            r = json.load(open(out / "steps" / f"{main_of[sd['name']]}.json"))
            json.dump({**r, "step": sd, "shared_from": main_of[sd["name"]]}, open(f, "w"))
    summarize(out, steps, seeds, replicates)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build-items", action="store_true", help="CPU: write the refusal / compliant pair per request")
    mode.add_argument("--SANITY", action="store_true", help="few requests and batches, steps in grad_coupling.sanity")
    mode.add_argument("--FULL", action="store_true", help="every step in grad_coupling.steps")
    ap.add_argument("--content-only", action="store_true", help="g on answer text only (no end-of-turn token); outputs under *_content")
    ap.add_argument("--replicates", action="store_true",
                    help="G24: only grad_coupling.replicate_steps, each with its own prediction; outputs under <run>/replicates")
    args = ap.parse_args()
    if args.replicates and not args.FULL:
        ap.error("--replicates runs with --FULL")
    CONTENT_ONLY = args.content_only
    build_items() if args.build_items else run(args.SANITY, args.replicates)
