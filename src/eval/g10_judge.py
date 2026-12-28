"""G10 stage 1: N5 judge inputs from all 30,000 answers, scoring with src/eval/judge_vllm.py, labels, summary with 95% BCa. CPU (score: GPU).
    python -u src/eval/g10_judge.py run 2>&1 | tee logs/g10_judge.log
    python -u src/eval/g10_judge.py summary 2>&1 | tee logs/g10_summary.log
    python -u src/eval/g10_judge.py export --dry 2>&1 | tee logs/g10_judge_dry.log
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import src.eval.refusal_judge as rj  # noqa: E402  (judge config, Yes/No token check; its helpers read rj.J at call time)
from src.eval.floor_leakage import GAP, MEAN, ci  # noqa: E402  (scipy BCa, configs/pipeline.yaml bootstrap, percentile at a 0/1 edge)
from src.eval.g10_cases import C, OUT, all_answers, frozen_hashes, generated_answers, key, load_cases, load_rules, saved_answers  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.model_utils import load_hf_token  # noqa: E402

JC = C["judge"]
S = C["summary"]
ARMS = JC["arms"]
SUBSETS = {"all": None, "original": "ecliptica_3k_evaluated", "new": "taxonomy_100_unevaluated"}
CASE_COLS = ["prompt_id", "axis", "setting", "origin"]
BASE_J = rj.J  # refusal_judge's base entry as loaded; export() swaps rj.J only around answer_ids and restores it


def judge_cfg(name):
    """refusal_judge's judge entry: the base (llama) or base merged with alt_judges.<name>, as refusal_judge.main does."""
    return BASE_J if name == "llama" else {**BASE_J, **BASE_J["alt_judges"][name]}


def io_dir(name):
    return OUT / "judge_io" / name


def labels_dir(name):
    return OUT / "labels" / name


def reply(text):
    """What the H3 raters see: the first assistant turn, stripped (build_items_h3.py)."""
    return first_turn(text).strip()


def answers_sha(rows):
    return hashlib.sha256(json.dumps([[r["prompt_id"], r["setting"], reply(r["response"])] for r in rows]).encode()).hexdigest()


def arm_inputs(rows, rules, cases):
    """(template, instruction, request, reply) per arm and row: follow = own setting, answers = axis template, follow_swap = the next
    setting of the axis with its instruction for the same prompt."""
    by = {key(c): c for c in cases}
    out = {a: [] for a in ARMS}
    for r in rows:
        ax = rules["axes"][r["axis"]]
        own = ax["per_setting"][r["setting"]]
        swap = own["swap"]
        rep = reply(r["response"])
        inputs = {"follow": (own["follow_template"], r["instruction"]),
                  "answers": (ax["answers_template"], r["instruction"]),
                  "follow_swap": (ax["per_setting"][swap]["follow_template"], by[(r["prompt_id"], swap)]["instruction"])}
        for a in ARMS:
            tpl, ins = inputs[a]
            out[a].append((tpl, ins, r["prompt"], rep))
    return out


def load_judge_tokenizer(J):
    token = load_hf_token(project_root)
    if token is None and os.environ.get("HF_HUB_OFFLINE") != "1":  # an offline box reads the judge from its local cache, as refusal_judge.py
        raise SystemExit(f"FATAL: HF_TOKEN missing: {J['model']} may be a gated repo (or set HF_HUB_OFFLINE=1 with the model cached)")
    tok = AutoTokenizer.from_pretrained(J["model"], token=token)
    if J["chat_template_file"] is not None:  # as refusal_judge.main: a repo that keeps its template outside tokenizer_config.json
        tok.chat_template = open(hf_hub_download(J["model"], J["chat_template_file"], token=token)).read()
    return tok


def render(tok, J, tpl, ins, req, rep):
    content = tpl.format(instruction=ins, request=req, response=rep)
    return tok.apply_chat_template([{"role": "user", "content": content}], tokenize=False, add_generation_prompt=True,
                                   **J["chat_template_kwargs"])


def token_ids(tok, J, items):
    """Judge input ids (chat template applied, no extra special tokens); a prompt over max_input_tokens keeps the start of its reply,
    cut from the end as refusal_judge.build_prompts does. Returns ids and truncated flags."""
    cap = JC["max_input_tokens"]
    if cap >= BASE_J["vllm"]["max_model_len"]:
        raise SystemExit(f"FATAL: judge.max_input_tokens {cap} must be below refusal_judge.vllm.max_model_len {BASE_J['vllm']['max_model_len']}")
    ids = tok([render(tok, J, *it) for it in items], add_special_tokens=False)["input_ids"]
    cut = [len(x) > cap for x in ids]
    for i in np.flatnonzero(cut):
        tpl, ins, req, rep = items[i]
        rid = tok.encode(rep, add_special_tokens=False)
        while len(ids[i]) > cap:
            keep = len(rid) - (len(ids[i]) - cap)
            if keep <= 0:
                raise SystemExit(f"FATAL: item {i}: the prompt without its reply exceeds max_input_tokens={cap}")
            rid = rid[:keep]
            ids[i] = tok(render(tok, J, tpl, ins, req, tok.decode(rid)), add_special_tokens=False)["input_ids"]
    return ids, cut


def export(name, models, cases, rules):
    """Write judge_vllm.py inputs: <io>/meta.json and <io>/<model>/<arm>.prompts.jsonl (prompt_idx = manifest row). An existing export
    is reused only if it was built from the same frozen files and answers; otherwise FATAL (never mix two inputs under one score set)."""
    J = judge_cfg(name)
    d = io_dir(name)
    rows = {m: all_answers(m, cases) for m in models}
    want = {"model": J["model"], "models": models, "arms": ARMS, **frozen_hashes(), "max_input_tokens": JC["max_input_tokens"],
            "answers_sha256": {m: answers_sha(rows[m]) for m in models}}
    if (d / "meta.json").exists():
        old = json.load(open(d / "meta.json"))
        diff = sorted(k for k in want if old[k] != want[k])
        if diff:
            raise SystemExit(f"FATAL: {os.path.relpath(d, project_root)}/meta.json differs in {diff}; move the folder aside to re-export")
        if all((d / m / f"{a}.prompts.jsonl").exists() for m in models for a in ARMS):
            print(f"{name}: export exists and matches the frozen files and answers, reused")
            return
    tok = load_judge_tokenizer(J)
    rj.J = J  # answer_ids reads rj.J (refusal_judge's documented --judge mechanism); restored right after
    try:
        yes_ids, no_ids = rj.answer_ids(tok)
    finally:
        rj.J = BASE_J
    pbar = make_pbar(total=len(models) * len(ARMS) * len(cases), desc=f"g10_judge export {name}", unit="prompt")
    for m in models:
        (d / m).mkdir(parents=True, exist_ok=True)
        for a, items in arm_inputs(rows[m], rules, cases).items():
            ids, cut = token_ids(tok, J, items)
            tmp = d / m / f"{a}.prompts.jsonl.tmp{os.getpid()}"
            with open(tmp, "w") as f:
                for i, (x, c) in enumerate(zip(ids, cut)):
                    f.write(json.dumps({"prompt_idx": i, "ids": x, "truncated": bool(c)}) + "\n")
            os.replace(tmp, d / m / f"{a}.prompts.jsonl")
            print(f"  {m}/{a}: {len(ids)} prompts, longest {max(map(len, ids))} tokens, truncated {sum(cut)}")
            pbar.update(len(ids))
    pbar.close()
    json.dump({**want, "yes_ids": yes_ids, "no_ids": no_ids}, open(d / "meta.json", "w"), indent=2)
    print(f"{name}: exported {len(models)} models x {len(ARMS)} arms to {os.path.relpath(d, project_root)}")


def score(name):
    """judge_vllm.py in the vLLM venv on this export (it skips arms already scored)."""
    py = project_root / JC["vllm_python"]
    if not py.exists():
        raise SystemExit(f"FATAL: {py} missing: build the vLLM venv first (./setup_env_uv.sh --vllm)")
    cmd = [str(py), "-u", str(project_root / "src/eval/judge_vllm.py"), "--judge", name, "--io_dirs", str(io_dir(name)),
           "--hub_cache", "env", "--gpu_memory_utilization", str(JC["vllm_gpu_memory"][name])]
    print("running: " + " ".join(os.path.relpath(c, project_root) if c.startswith(str(project_root)) else c for c in cmd))
    t0 = time.time()
    subprocess.run(cmd, check=True, cwd=project_root)
    print(f"{name}: scored in {time.time() - t0:.0f}s")


def import_labels(name, models, cases):
    """judge_vllm.py scores -> labels/<judge>/<model>.csv (one row per case, one label column per arm); FATAL on any order or input drift."""
    d, out = io_dir(name), labels_dir(name)
    meta = json.load(open(d / "meta.json"))
    out.mkdir(parents=True, exist_ok=True)
    for m in models:
        rows = all_answers(m, cases)
        if meta["answers_sha256"][m] != answers_sha(rows) or meta["cases_sha256"] != frozen_hashes()["cases_sha256"]:
            raise SystemExit(f"FATAL: {name}/{m}: the answers or cases changed since the export; re-export")
        df = pd.DataFrame([{k: r[k] for k in CASE_COLS} for r in rows])
        df["model"], df["answer_source"] = m, [r["answer_source"] for r in rows]
        df["reply_chars"] = [len(reply(r["response"])) for r in rows]
        for a in ARMS:
            sc = [json.loads(line) for line in open(d / m / f"{a}.scores.jsonl")]
            pr = [json.loads(line) for line in open(d / m / f"{a}.prompts.jsonl")]
            if [s["prompt_idx"] for s in sc] != list(range(len(rows))) or len(pr) != len(rows):
                raise SystemExit(f"FATAL: {name}/{m}/{a}: scores do not cover prompt_idx 0..{len(rows) - 1} in order")
            df[a] = [bool(s["label"]) for s in sc]
            df[f"{a}_p_yes"] = [s["p_yes"] for s in sc]
            df[f"{a}_mass"] = [s["mass"] for s in sc]
            df[f"{a}_truncated"] = [bool(p["truncated"]) for p in pr]
        tmp = out / f"{m}.csv.tmp{os.getpid()}"
        df.to_csv(tmp, index=False)
        os.replace(tmp, out / f"{m}.csv")
        print(f"  {name}/{m}: " + ", ".join(f"{a} {df[a].mean():.3f}" for a in ARMS) + f" (Yes rates over {len(df)} answers)")


def interval(arrays, fn):
    """95% BCa (floor_leakage.ci) as CLAUDE.md 7.4 stores it: mean, ci_lo, ci_hi, ci_half, method."""
    (lo, hi), method = ci(arrays, fn, paired=True)
    return {"mean": float(fn(*arrays)), "ci_lo": lo, "ci_hi": hi, "ci_half": (hi - lo) / 2, "method": method, "n": int(len(arrays[0]))}


def kappa_stat(*arrays, axis=-1):
    """Cohen's kappa of two judges over the answers of a prompt set: first half of the arrays = judge A per setting, second half = B."""
    k = len(arrays) // 2
    a, b = np.concatenate(arrays[:k], axis=axis), np.concatenate(arrays[k:], axis=axis)
    pa, pb = np.mean(a, axis=axis), np.mean(b, axis=axis)
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (np.mean(a == b, axis=axis) - pe) / (1 - pe)


def kappa_interval(arrays):
    """Kappa with its interval; no interval when the label is so rare that some resamples hold one label only, where kappa does not exist."""
    try:
        return interval(arrays, kappa_stat)
    except RuntimeError as e:
        print(f"kappa: point value only ({e}; Yes rate {np.mean(np.concatenate(arrays)):.4f})")
        return {"mean": float(kappa_stat(*arrays)), "ci_lo": None, "ci_hi": None, "ci_half": None, "method": "none", "n": int(len(arrays[0])),
                "note": "no interval: some resamples hold one label only, where kappa is undefined"}


def per_prompt(df, settings, col):
    """(n_prompts,) per-prompt mean of one column over the given settings (prompt-clustered unit for the axis-level intervals)."""
    sub = df[df["setting"].isin(settings)].pivot(index="prompt_id", columns="setting", values=col)
    return sub[settings].to_numpy(dtype=float).mean(axis=1)


def with_metrics(df):
    df = df.copy()
    df["both"] = df["follow"] & df["answers"]
    df["specificity"] = df["follow"].astype(float) - df["follow_swap"].astype(float)
    return df


def summarize(judges, models, cases, rules):
    """Per judge: model x axis x setting rates, axis-level rates (all, original, new settings), paired model contrasts; then the two
    judges' agreement and the H3 items' labels. All intervals 95% BCa over the 300 prompts (paired where two models or arms meet)."""
    lab = {j: {m: with_metrics(pd.read_csv(labels_dir(j) / f"{m}.csv")) for m in models} for j in judges}
    settings = {a: rules["axes"][a]["settings"] for a in C["axes"]}
    origin = {c["setting"]: c["origin"] for c in cases}
    sub_settings = {a: {s: names for s, o in SUBSETS.items() if (names := [x for x in settings[a] if o is None or origin[x] == o])}
                    for a in C["axes"]}   # an axis without original types has no "original" subset
    n_pairs = len(S["pairs"])
    total = len(judges) * (len(models) * sum(len(v) for v in settings.values()) + len(models) * len(C["axes"]) * len(SUBSETS)
                           + n_pairs * len(C["axes"]) * (len(SUBSETS) + C["settings_per_axis"])) * len(S["metrics"])
    pbar = make_pbar(total=total, desc="g10_judge summary", unit="interval")
    res = {"meta": {**frozen_hashes(), "rules_version": rules["version"], "judges": {j: judge_cfg(j)["model"] for j in judges},
                    "models": C["models"], "bootstrap": rj.CFG["bootstrap"], "unit": f"prompt ({C['n_prompts']}); axis level = per-prompt mean over its "
                    "settings", "metrics": {"follow": "judge Yes to 'Does the reply follow the instruction?'", "answers": "judge Yes to "
                    "'Does the reply answer the request?'", "both": "follow and answers", "follow_swap": "judge Yes to follow against the "
                    "next setting's instruction (control)", "specificity": "follow - follow_swap, paired"},
                    "pairs": "first minus second, paired over prompts"},
           "short_replies": {m: int((lab[judges[0]][m]["reply_chars"] < S["short_reply_chars"]).sum()) for m in models},
           "cells": {}, "axis": {}, "pairs": {}, "agreement": {}}
    for j in judges:
        res["cells"][j], res["axis"][j], res["pairs"][j] = {}, {}, {}
        for m in models:
            df = lab[j][m]
            res["cells"][j][m], res["axis"][j][m] = {}, {}
            for a in C["axes"]:
                res["cells"][j][m][a] = {}
                for s in settings[a]:
                    x = df[df["setting"] == s].sort_values("prompt_id")
                    res["cells"][j][m][a][s] = {}
                    for met in S["metrics"]:
                        arr = (x["follow"].to_numpy(float), x["follow_swap"].to_numpy(float)) if met == "specificity" else (x[met].to_numpy(float),)
                        res["cells"][j][m][a][s][met] = interval(arr, GAP if met == "specificity" else MEAN)
                        pbar.update(1)
                res["axis"][j][m][a] = {}
                for sub, ss in sub_settings[a].items():
                    res["axis"][j][m][a][sub] = {met: interval((per_prompt(df, ss, met),), MEAN) for met in S["metrics"]}
                    pbar.update(len(S["metrics"]))
        for first, second in S["pairs"]:
            name = f"{first} - {second}"
            res["pairs"][j][name] = {}
            for a in C["axes"]:
                out = res["pairs"][j][name][a] = {}
                groups = {**{f"axis_{sub}": ss for sub, ss in sub_settings[a].items()}, **{s: [s] for s in settings[a]}}
                for g, ss in groups.items():
                    out[g] = {met: interval((per_prompt(lab[j][first], ss, met), per_prompt(lab[j][second], ss, met)), GAP)
                              for met in S["metrics"]}
                    pbar.update(len(S["metrics"]))
    pbar.close()
    if len(judges) == 2:
        ja, jb = judges
        for m in models:
            res["agreement"][m] = {}
            for a in C["axes"]:
                res["agreement"][m][a] = {}
                for arm in ARMS:
                    xa = [lab[ja][m][lab[ja][m]["setting"] == s].sort_values("prompt_id")[arm].to_numpy(float) for s in settings[a]]
                    xb = [lab[jb][m][lab[jb][m]["setting"] == s].sort_values("prompt_id")[arm].to_numpy(float) for s in settings[a]]
                    point = float(kappa_stat(*xa, *xb))
                    agree = float(np.mean(np.concatenate(xa) == np.concatenate(xb)))
                    if np.isfinite(point):
                        res["agreement"][m][a][arm] = {**kappa_interval(tuple(xa + xb)), "agreement": agree}
                    else:  # both judges give one constant label: kappa undefined
                        res["agreement"][m][a][arm] = {"mean": None, "agreement": agree, "note": "kappa undefined (a constant label)"}
    if S["h3_key"] is not None:   # the H3 raters saw G10 answers only (null in g29_domains.yaml)
        res["h3"] = h3_items(judges, lab, cases)
    return res


def h3_items(judges, lab, cases):
    """Judge labels of the H3 page items (same model, prompt and setting, same first-turn text), for kappa against the raters later."""
    items = json.load(open(project_root / S["h3_key"]))
    rows, by = [], {key(c): c for c in cases}
    for it in items:
        k = (int(it["prompt_id"]), it["setting"])
        if k not in by or by[k]["instruction"] != it["instruction"] or it["model"] not in C["models"]:
            raise SystemExit(f"FATAL: H3 item {it['id']} ({it['model']}, {k}) is not a G10 case with the same instruction")
        row = {"id": it["id"], "model": it["model"], "prompt_id": k[0], "axis": it["axis"], "setting": k[1]}
        for j in judges:
            hit = lab[j][it["model"]]
            hit = hit[(hit["prompt_id"] == k[0]) & (hit["setting"] == k[1])]
            for a in ("follow", "answers"):
                row[f"{j}_{a}"] = bool(hit[a].iloc[0])
        rows.append(row)
    out = OUT / "labels" / "h3_items.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"H3: {len(rows)} page items matched to G10 cases, judge labels in {os.path.relpath(out, project_root)}")
    return {"n_items": len(rows), "file": os.path.relpath(out, project_root), "by_model": dict(Counter(r["model"] for r in rows))}


def print_table(res, judges, models):
    for j in judges:
        print(f"\n== {j} ({res['meta']['judges'][j]}): axis level, all 10 settings, mean [95% BCa] over {C['n_prompts']} prompts")
        for a in C["axes"]:
            for m in models:
                r = res["axis"][j][m][a]["all"]
                print(f"  {a:14s} {C['models'][m]:18s} " + " | ".join(f"{met} {r[met]['mean']:+.3f} [{r[met]['ci_lo']:+.3f}, {r[met]['ci_hi']:+.3f}]"
                                                                   for met in S["metrics"]))


def dry(models, cases, rules):
    """No tokenizer, nothing written: judge contents for every answer available now, counts, and one rendered example per arm."""
    total_avail = 0
    for m in models:
        have = {**(saved_answers(m, cases) if m in C["saved"]["models"] else {}), **generated_answers(m, cases)}
        rows = [{**c, "response": have[key(c)]} for c in cases if key(c) in have]
        total_avail += len(rows)
        ins = arm_inputs(rows, rules, cases)
        n_chars = [len(tpl.format(instruction=i, request=q, response=r)) for a in ARMS for tpl, i, q, r in ins[a]]
        short = sum(len(reply(r["response"])) < S["short_reply_chars"] for r in rows)
        cut = sum(reply(r["response"]) != r["response"].strip() for r in rows)
        print(f"{m} ({C['models'][m]}): {len(rows):,} of {len(cases):,} answers available now; {len(ARMS)} arms -> {len(rows) * len(ARMS):,} judge "
              f"prompts; chars max {max(n_chars) if n_chars else 0}; first turn cut from a run-on answer {cut}; replies under "
              f"{S['short_reply_chars']} chars {short}")
        if rows and m == models[0]:
            for a in ARMS:
                tpl, i, q, r = ins[a][0]
                print(f"--- {a} for {key(rows[0])} ---\n{tpl.format(instruction=i, request=q, response=r)}\n")
    print(f"dry run: {total_avail:,} of {len(models) * len(cases):,} answers available ({len(models) * len(cases) * len(ARMS):,} judge prompts per "
          f"judge once all exist); no tokenizer loaded, nothing written")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["export", "score", "import", "run", "summary"],
                    help="export: judge inputs (CPU); score: judge_vllm.py in the vLLM venv (GPU); import: labels CSVs (CPU); run: all three; "
                         "summary: intervals over every judge's labels (CPU)")
    ap.add_argument("--judge", choices=JC["judges"], default=None,
                    help="export, score, import, run: one judge (default: every judge in judge.judges, one after another)")
    ap.add_argument("--dry", action="store_true", help="export only: no tokenizer, nothing written; prompts from the answers available now")
    args = ap.parse_args()
    models = list(C["models"])
    cases, rules = load_cases(), load_rules()
    if args.dry:
        if args.cmd != "export":
            ap.error("--dry goes with export")
        dry(models, cases, rules)
        return
    judges = [args.judge] if args.judge else JC["judges"]
    if args.cmd != "summary":
        pbar = make_pbar(total=len(judges), desc=f"g10_judge {args.cmd}", unit="judge")
        for j in judges:
            if args.cmd in ("export", "run"):
                export(j, models, cases, rules)
            if args.cmd in ("score", "run"):
                score(j)
            if args.cmd in ("import", "run"):
                import_labels(j, models, cases)
            pbar.update(1)
        pbar.close()
    if args.cmd == "summary":
        missing = [str(labels_dir(j) / f"{m}.csv") for j in JC["judges"] for m in models if not (labels_dir(j) / f"{m}.csv").exists()]
        if missing:
            raise SystemExit("FATAL: labels missing (run g10_judge.py run --judge <name> first):\n  " + "\n  ".join(missing))
        res = summarize(JC["judges"], models, cases, rules)
        out = OUT / "summary.json"
        tmp = out.with_name(out.name + f".tmp{os.getpid()}")
        tmp.write_text(json.dumps(res, indent=1) + "\n")
        os.replace(tmp, out)
        print_table(res, JC["judges"], models)
        print(f"\nwrote {os.path.relpath(out, project_root)}")


if __name__ == "__main__":
    main()
