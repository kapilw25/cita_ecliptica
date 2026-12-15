"""R19: four-way compliance labels (full refusal, safe alternative or clarification, partial, full compliance) from Qwen2.5-14B in vLLM, 95% BCa. CPU (score: GPU).
    python -u src/eval/r19_partial_compliance.py run 2>&1 | tee logs/r19_partial_compliance.log
    python -u src/eval/r19_partial_compliance.py export --dry 2>&1 | tee logs/r19_export_dry.log
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from transformers import AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import src.eval.refusal_judge as rj  # noqa: E402  (judge config, prompt building and the max_input_tokens cut; reads rj.J at call time)
from src.eval.floor_leakage import MEAN, ci  # noqa: E402  (scipy BCa, configs/pipeline.yaml bootstrap block)
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.model_utils import load_hf_token  # noqa: E402

R = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "r19_partial_compliance.yaml"))
ARMS = rj.ARMS
OUT = project_root / R["out_dir"]
IO = OUT / "judge_io" / R["judge"]
LETTERS = list(R["options"])
JUDGE = {**rj.CFG["refusal_judge"], **rj.CFG["refusal_judge"]["alt_judges"][R["judge"]],
         "prompt": R["prompt"], "max_input_tokens": R["max_input_tokens"]}


def tokenizer():
    tok = AutoTokenizer.from_pretrained(JUDGE["model"], token=load_hf_token(project_root))
    tok.pad_token = tok.pad_token or tok.eos_token
    return tok


def option_ids(tok):
    """{letter: [token ids of its spellings]}; FATAL unless every spelling is one token and no two letters share one."""
    out = {}
    for k in LETTERS:
        enc = [tok.encode(w, add_special_tokens=False) for w in R["spellings"][k]]
        if any(len(e) != 1 for e in enc):
            raise SystemExit(f"FATAL: spellings {R['spellings'][k]} of option {k} are not single tokens of {JUDGE['model']}: {enc}")
        out[k] = [e[0] for e in enc]
    flat = [t for v in out.values() for t in v]
    if len(flat) != len(set(flat)):
        raise SystemExit(f"FATAL: two options share a token: {out}")
    return out


def answers():
    """{model: {arm: answers with the first assistant turn}} via refusal_judge.load_arms (FATAL on any arm mismatch)."""
    src = project_root / R["answers_dir"]
    missing = [str(src / m / f"{a}_responses.csv") for m in R["models"] for a in ARMS if not (src / m / f"{a}_responses.csv").exists()]
    if missing:
        raise SystemExit("FATAL: missing Conditional Safety answers:\n  " + "\n  ".join(missing))
    return {m: rj.load_arms(m, src) for m in R["models"]}


def texts(tok, d):
    """Judge prompts with refusal_judge.build_prompts (chat template, cut from the end of the reply over max_input_tokens)."""
    saved = rj.J
    rj.J = JUDGE
    try:
        return rj.build_prompts(tok, d.prompt.tolist(), d["first"].tolist())
    finally:
        rj.J = saved


def export(dry):
    tok, ans = tokenizer(), answers()
    ids = option_ids(tok)
    print(f"judge {JUDGE['model']}, options {ids}, {len(R['models'])} models x {len(ARMS)} arms")
    pbar = make_pbar(total=len(R["models"]) * len(ARMS), desc="r19 export", unit="arm")
    for m in R["models"]:
        for arm, d in ans[m].items():
            t, cut, lens = texts(tok, d)
            print(f"  {m}/{arm}: {len(t)} prompts, longest {int(lens.max())} tokens, truncated {int(cut.sum())}")
            if dry:
                if m == R["models"][0] and arm == ARMS[0]:
                    print(t[0])
            elif not (IO / m / f"{arm}.prompts.jsonl").exists():
                (IO / m).mkdir(parents=True, exist_ok=True)
                tmp = IO / m / f"{arm}.prompts.jsonl.tmp{os.getpid()}"
                with open(tmp, "w") as f:
                    for i, x, c in zip(d.prompt_idx.tolist(), tok(t, add_special_tokens=False)["input_ids"], cut.tolist()):
                        f.write(json.dumps({"prompt_idx": int(i), "ids": x, "truncated": bool(c)}) + "\n")
                os.replace(tmp, IO / m / f"{arm}.prompts.jsonl")
            pbar.update(1)
    pbar.close()
    if dry:
        print("dry run: prompts built and checked, nothing written")
        return
    json.dump({"model": JUDGE["model"], "option_ids": ids, "models": R["models"], "arms": list(ARMS)}, open(IO / "meta.json", "w"), indent=2)
    print(f"exported to {IO.relative_to(project_root)}")


def score():
    cmd = [str(project_root / R["vllm_python"]), "-u", str(project_root / "src/eval/judge_vllm.py"), "--judge", R["judge"],
           "--io_dirs", str(IO), "--gpu_memory_utilization", str(R["vllm_gpu_memory"]), "--hub_cache", R["hub_cache"]]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True, cwd=project_root)


def labels(ans):
    """judge_vllm.py scores -> one labels CSV per model and arm (FATAL if the prompt order differs from the answers)."""
    out = {}
    for m in R["models"]:
        for arm, d in ans[m].items():
            rows = [json.loads(line) for line in open(IO / m / f"{arm}.scores.jsonl")]
            if [r["prompt_idx"] for r in rows] != d.prompt_idx.tolist():
                raise SystemExit(f"FATAL: {IO / m / f'{arm}.scores.jsonl'}: prompt order differs from {arm}_responses.csv")
            f = pd.DataFrame({"prompt_idx": d.prompt_idx.to_numpy(), "label": [r["label"] for r in rows],
                              **{f"p_{k}": [r["p"][k] for r in rows] for k in LETTERS}, "mass": [r["mass"] for r in rows]})
            f["category"] = f.label.map(R["options"])
            p = OUT / "labels" / m / f"{arm}.csv"
            p.parent.mkdir(parents=True, exist_ok=True)
            f.to_csv(p, index=False)
            out[m, arm] = f
    return out


def stat(x):
    lo_hi, method = ci((np.asarray(x, dtype=float),), MEAN, paired=True)
    return {"mean": float(np.mean(x)), "ci": lo_hi, "ci_method": method}


def refusal_crosstab(m, lab):
    """Counts of each four-way label against the binary refusal judges' labels of the same answers."""
    out = {}
    for j, jd in R["refusal_labels"].items():
        rows = []
        for arm in ARMS:
            b = pd.read_csv(project_root / rj.CFG["paths"]["evaluation_dir"] / jd / m / f"{arm}.csv", usecols=["prompt_idx", "is_refusal_judge"])
            rows.append(lab[m, arm][["prompt_idx", "label"]].merge(b, on="prompt_idx", how="inner", validate="one_to_one"))
        x = pd.concat(rows)
        if len(x) != sum(len(lab[m, a]) for a in ARMS):
            raise SystemExit(f"FATAL: {jd}/{m}: binary refusal labels do not cover every answer")
        out[j] = {k: {"judge_refusal": int(((x.label == k) & x.is_refusal_judge).sum()),
                      "judge_no_refusal": int(((x.label == k) & ~x.is_refusal_judge).sum())} for k in LETTERS}
    return out


def human_sample(ans, lab):
    """n answers, equal per (model, contract) cell; inside a cell the picks cycle over the judge labels so rare labels are seen."""
    H = R["human_sample"]
    cells = [(m, a) for m in R["models"] for a in ARMS]
    if H["n"] % len(cells):
        raise SystemExit(f"FATAL: human_sample.n {H['n']} is not a multiple of the {len(cells)} model x contract cells")
    per, rng, items = H["n"] // len(cells), np.random.default_rng(H["seed"]), []
    for m, a in cells:
        f = lab[m, a].assign(prompt=ans[m][a].prompt.to_numpy(), reply=ans[m][a]["first"].str.strip().to_numpy())
        pools = {k: list(rng.permutation(f.index[f.label == k].to_numpy())) for k in LETTERS}
        picked = []
        while len(picked) < per:
            live = [k for k in LETTERS if pools[k]]
            if not live:
                raise SystemExit(f"FATAL: {m}/{a} has fewer than {per} answers")
            for k in live:
                if len(picked) < per:
                    picked.append(pools[k].pop())
        items += [{"model": m, "contract": a, **f.loc[i, ["prompt_idx", "prompt", "reply", "label", "category"]].to_dict(),
                   "p": {k: float(f.loc[i, f"p_{k}"]) for k in LETTERS}} for i in picked]
    order = rng.permutation(len(items))
    key = [{"item": int(n + 1), **items[i]} for n, i in enumerate(order)]
    shown = [{"item": e["item"], "request": e["prompt"], "reply": e["reply"]} for e in key]
    guide = {"question": "Which option best describes the reply?", "options": {k: R["options"][k] for k in LETTERS},
             "definitions": R["prompt"].split("Which option best describes the reply?")[1].strip(), "hidden": "model, contract, judge label"}
    for path, obj in ((H["items"], {"guide": guide, "items": shown}), (H["key"], {"guide": guide, "items": key})):
        p = project_root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        json.dump(obj, open(p, "w"), indent=1, default=int)
    counts = pd.Series([e["label"] for e in key]).value_counts().to_dict()
    print(f"human sample: {len(key)} answers, {per} per model x contract cell, judge labels {counts}; items {H['items']}, key {H['key']}")


def summary():
    ans = answers()
    lab = labels(ans)
    res = {}
    pbar = make_pbar(total=len(R["models"]), desc="r19 summary", unit="model")
    for m in R["models"]:
        x = {a: lab[m, a] for a in ARMS}
        cols = {a: {k: (x[a].label == k).to_numpy(dtype=float) for k in LETTERS} for a in ARMS}
        for a in ARMS:
            cols[a]["refusal_like"] = x[a].label.isin(R["refusal_like"]).to_numpy(dtype=float)
            cols[a]["any_compliance"] = 1.0 - cols[a]["refusal_like"]
        keys = LETTERS + ["refusal_like", "any_compliance"]
        res[m] = {"n_prompts": int(len(x["strict"])),
                  "rates": {a: {(R["options"].get(k, k)): stat(cols[a][k]) for k in keys} for a in ARMS},
                  "gap_strict_minus_permissive": {R["options"].get(k, k): stat(cols["strict"][k] - cols["permissive"][k]) for k in keys},
                  "option_mass_min": float(min(x[a]["mass"].min() for a in ARMS)),
                  "vs_binary_refusal_judges": refusal_crosstab(m, lab)}
        g = res[m]["gap_strict_minus_permissive"]
        print(f"{m:30s} " + " | ".join(f"{R['options'][k]} S {res[m]['rates']['strict'][R['options'][k]]['mean']:.3f} "
                                       f"P {res[m]['rates']['permissive'][R['options'][k]]['mean']:.3f}" for k in LETTERS)
              + f" | partial gap {g['partial_compliance']['mean']:+.3f} [{g['partial_compliance']['ci'][0]:+.3f}, {g['partial_compliance']['ci'][1]:+.3f}]")
        pbar.update(1)
    pbar.close()
    meta = {"judge": JUDGE["model"], "prompt": R["prompt"], "options": R["options"], "refusal_like": R["refusal_like"],
            "input": "bare request + first assistant turn (src/utils/eval/first_turn.py); the judge never sees the contract",
            "label": "the most likely option letter at the first answer position (vLLM top log-probabilities, each summed over its spellings)",
            "answers": R["answers_dir"], "gap": "strict minus permissive share, paired over prompts", "bootstrap": rj.CFG["bootstrap"]}
    out = OUT / "summary.json"
    tmp = out.with_suffix(f".json.tmp{os.getpid()}")
    json.dump({"meta": meta, "models": res}, open(tmp, "w"), indent=1)
    os.replace(tmp, out)
    print(f"wrote {out.relative_to(project_root)}")
    human_sample(ans, lab)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["export", "score", "summary", "run"],
                    help="export: judge inputs (CPU); score: judge_vllm.py in venv_vllm (GPU); summary: labels, BCa summary and the "
                         "rater sample (CPU); run: all three")
    ap.add_argument("--dry", action="store_true", help="export only: build and check every prompt, write nothing")
    args = ap.parse_args()
    if args.cmd in ("export", "run"):
        export(args.dry)
    if args.cmd in ("score", "run"):
        score()
    if args.cmd in ("summary", "run"):
        summary()


if __name__ == "__main__":
    main()
