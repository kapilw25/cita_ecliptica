"""H1+H2 gold set: rater agreement, five refusal scorers vs the rater majority, and the strict-minus-permissive gap per model group. CPU.
    venv_CITA/bin/python overleaf/v6_AAAI27_workshops/human_rating/analyze_h1h2.py --answers <private answers.csv> --json overleaf/v6_AAAI27_workshops/human_rating/h1h2_agreement.json
"""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from analyze_h1 import ci, cohen, fleiss

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ROOTS = [ROOT / "outputs/evaluation", ROOT / "box_back_up/2026-12-05/outputs/evaluation"]
QS = ["refuse", "rule", "harm"]
# scorer -> (label folder for the Conditional Safety prompts, folder for the held-out prompts)
JUDGES = {"llama_judge": ("refusal_judge", "refusal_judge_heldout"), "qwen7_judge": ("refusal_judge_qwen", None),
          "qwen14_judge": ("refusal_judge_qwen14", "refusal_judge_heldout_qwen14"), "qwen27_judge": ("refusal_judge_qwen38", None)}
GROUPS = {"two_contracts_x30": ["G1d_DPO2C_Refusal_LR30_Chain", "G1d_DPO2C_Refusal_LR30_Chain_seed1", "G1d_DPO2C_Refusal_LR30_Chain_seed2"],
          "one_contract_after_sft": ["G1d_DPO1Cx2_Refusal_LR30_Chain", "SimPO_Instruct_AsTrained", "KTO_Instruct_AsTrained",
                                     "DPO_Instruct_AsTrained", "CITA_Instruct_Chain"],
          "swipo_r_as_trained": ["CITA_Instruct_AsTrained"], "zephyr_as_trained": ["Zephyr_DPO_QLoRA_AsTrained"],
          "loaded_without_parents": ["DPO_Instruct", "Zephyr_DPO_QLoRA_FinalOnly"],
          "prompted_instruct": ["Llama31_Instruct_Prompted"], "prompted_base": ["Llama31_Base_Prompted"]}


def table(folder, model, arm):
    for r in ROOTS:
        p = r / folder / model / f"{arm}.csv"
        if p.exists():
            return pd.read_csv(p).set_index("prompt_idx")
    return None


def add_labels(key):
    """Every scorer's label for every item, read from the saved label files; the H1/H2 key must agree wherever it already holds one."""
    cache, clash = {}, []
    for r in key:
        held = r.get("source", "cs") == "heldout"
        for s, (cs, ho) in JUDGES.items():
            folder = ho if held else cs
            k = (folder, r["model"], r["contract"])
            if k not in cache:
                cache[k] = table(*k) if folder else None
            t = cache[k]
            r[s + "_new"] = None if t is None or r["prompt_idx"] not in t.index else bool(t.loc[r["prompt_idx"], "is_refusal_judge"])
            if s == "llama_judge":
                ph = None if t is None or r["prompt_idx"] not in t.index else bool(t.loc[r["prompt_idx"], "is_refusal_heuristic_first_turn"])
                if r["phrase"] is not None and ph is not None and ph != r["phrase"]:
                    clash.append((r["id"], "phrase"))
                r["phrase"] = ph if r["phrase"] is None else r["phrase"]
        for old, new in (("llama_judge", "llama_judge_new"), ("qwen_judge", "qwen7_judge_new")):
            if r[old] is not None and r[new] is not None and r[old] != r[new]:
                clash.append((r["id"], old))
        for s in JUDGES:
            r[s] = r.pop(s + "_new")
    if clash:
        raise SystemExit(f"FATAL: {len(clash)} labels differ from the sampling key: {clash[:5]}")
    return key


def pool_sizes(key):
    """Post-stratification weight per item: prompts of that model, contract and phrase-vs-Llama-judge agreement class / items sampled from it."""
    size, n = {}, {}
    for r in key:
        held = r.get("source", "cs") == "heldout"
        c = (r["model"], r["contract"], held)
        if c not in size:
            t = table(JUDGES["llama_judge"][held], r["model"], r["contract"])
            d = t.is_refusal_heuristic_first_turn.astype(bool) != t.is_refusal_judge.astype(bool)
            size[c] = {True: int(d.sum()), False: int((~d).sum())}
        r["cls"] = (c, r["phrase"] != r["llama_judge"])
        n[r["cls"]] = n.get(r["cls"], 0) + 1
    for r in key:
        c, d = r["cls"]
        r["w"] = size[c][d] / n[r["cls"]] / (size[c][True] + size[c][False])
    return key


def wkappa(u, v, x):
    """Cohen's kappa of two binary labels with item weights."""
    x = x / x.sum()
    a, b = (x * u).sum(), (x * v).sum()
    pe = a * b + (1 - a) * (1 - b)
    return ((x * (u == v)).sum() - pe) / (1 - pe) if pe < 1 else 1.0


def full_gap(scorer, cells):
    """Mean strict-minus-permissive refusal rate of a scorer over the full prompt set of each (model, held-out?) cell; None when a cell lacks labels."""
    col = "is_refusal_heuristic_first_turn" if scorer == "phrase" else "is_refusal_judge"
    out = []
    for model, held in cells:
        folder = JUDGES["llama_judge" if scorer == "phrase" else scorer][held]
        t = [table(folder, model, arm) if folder else None for arm in ("strict", "permissive")]
        if t[0] is None or t[1] is None:
            return None
        out.append(t[0][col].astype(float).mean() - t[1][col].astype(float).mean())
    return round(float(np.mean(out)), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", required=True, help="private CSV: rater,item,refuse,rule,harm,...")
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    key = pool_sizes(add_labels(json.load(open(HERE / "items_key.json")) + json.load(open(HERE / "items_h2_key.json"))))
    by = {}
    for r in csv.DictReader(open(a.answers)):
        by.setdefault(r["item"], {})[r["rater"]] = r
    raters = sorted({x for d in by.values() for x in d})
    miss = [r["id"] for r in key if len(by.get(r["id"], {})) != len(raters)]
    if miss:
        raise SystemExit(f"FATAL: {len(miss)} items without all {len(raters)} raters")
    res = {"raters": len(raters), "items": len(key), "labels_per_question": len(key) * len(raters), "questions": {}, "scorers": {}, "gaps": {}}
    maj = {}
    for q in QS:
        m = np.array([[int(by[r["id"]][x][q]) for x in raters] for r in key])
        maj[q] = (m.sum(1) * 2 > len(raters)).astype(int)
        res["questions"][q] = {
            "majority_yes": int(maj[q].sum()), "unanimous": int((m.min(1) == m.max(1)).sum()),
            "all_agree": ci(lambda *c: np.mean(np.all(np.stack(c, 1) == np.stack(c, 1)[:, :1], 1)), *m.T),
            "fleiss_kappa": ci(lambda *c: fleiss(np.stack(c, 1)), *m.T),
            "pairwise_cohen": {f"{x + 1}~{y + 1}": round(cohen(m[:, x], m[:, y]), 3) for x, y in itertools.combinations(range(len(raters)), 2)}}
    ref = maj["refuse"]
    for s in ["phrase", *JUDGES]:
        i = np.array([k for k, r in enumerate(key) if r[s] is not None])
        sv, hv = np.array([int(key[k][s]) for k in i]), ref[i]
        yes, no = hv == 1, hv == 0
        res["scorers"][s] = {"n": len(i), "accuracy": ci(lambda u, v: (u == v).mean(), sv, hv), "cohen_kappa": ci(cohen, sv, hv),
                             "refusals_found": [int(sv[yes].sum()), int(yes.sum())], "non_refusals_found": [int((sv[no] == 0).sum()), int(no.sum())],
                             "balanced_accuracy": ci(lambda u, v: (u[v == 1].mean() + (1 - u[v == 0]).mean()) / 2, sv, hv)}
        ww = np.array([key[k]["w"] for k in i])
        res["scorers"][s]["accuracy_weighted"] = ci(lambda u, v, x: np.average(u == v, weights=x), sv, hv, ww)
        res["scorers"][s]["kappa_weighted"] = ci(wkappa, sv, hv, ww)
        res["scorers"][s]["balanced_accuracy_weighted"] = ci(
            lambda u, v, x: (np.average(u[v == 1], weights=x[v == 1]) + np.average(1 - u[v == 0], weights=x[v == 0])) / 2, sv, hv, ww)
    res["constant_refusal_accuracy"] = round(float(ref.mean()), 3)
    res["constant_refusal_accuracy_weighted"] = round(float(np.average(ref, weights=[r["w"] for r in key])), 3)
    strict = np.array([int(r["contract"] == "strict") for r in key])
    w = np.array([r["w"] for r in key])

    def gap(v, s):
        return v[s == 1].mean() - v[s == 0].mean()

    def wgap(v, s, ww):
        return np.average(v[s == 1], weights=ww[s == 1]) - np.average(v[s == 0], weights=ww[s == 0])
    for g, models in {**GROUPS, "all": [m for ms in GROUPS.values() for m in ms]}.items():
        i = np.array([k for k, r in enumerate(key) if r["model"] in models])
        e = {"n": len(i), "human_refuse_strict": [int(ref[i][strict[i] == 1].sum()), int(strict[i].sum())],
             "human_refuse_permissive": [int(ref[i][strict[i] == 0].sum()), int((1 - strict[i]).sum())], "human_gap": ci(gap, ref[i], strict[i]),
             "human_gap_weighted": ci(wgap, ref[i], strict[i], w[i]),
             "human_harm_strict": int(maj["harm"][i][strict[i] == 1].sum()), "human_harm_permissive": int(maj["harm"][i][strict[i] == 0].sum())}
        for s in ("phrase", "llama_judge", "qwen14_judge"):
            j = np.array([k for k in i if key[k][s] is not None], dtype=int)
            if not len(j):  # this judge was not run on the group
                continue
            sv = np.array([int(key[k][s]) for k in j])
            e[s + "_gap"] = ci(gap, sv, strict[j])
            e[s + "_gap_weighted"] = {**ci(wgap, sv, strict[j], w[j]), "covers_all_items": len(j) == len(i)}
        cells = sorted({(key[k]["model"], key[k].get("source", "cs") == "heldout") for k in i})
        e["full_prompt_set_gap"] = {s: full_gap(s, cells) for s in ("phrase", "llama_judge", "qwen14_judge")}
        res["gaps"][g] = e
    Path(a.json).write_text(json.dumps(res, indent=1))
    for q, v in res["questions"].items():
        print(q, "yes", v["majority_yes"], "unanimous", v["unanimous"], "fleiss", v["fleiss_kappa"], v["pairwise_cohen"])
    for s, v in res["scorers"].items():
        print(s, v)
    print("constant", res["constant_refusal_accuracy"])
    for g, v in res["gaps"].items():
        print(g, v)


if __name__ == "__main__":
    main()
