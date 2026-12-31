"""N9 statistical audit for the ACL draft from saved outputs only (no GPU, no API): judge agreement, phrase vs judge, raw XSTest rates, seed ranges, adjusted transfer counts, sign checks, GSM8K. CPU.
    cd overleaf/v7_ACL_2027/draft && ../../../venv_CITA/bin/python make_acl_audit.py 2>&1 | tee ../../../logs/make_acl_audit.log
    cd overleaf/v7_ACL_2027/draft && ../../../venv_CITA/bin/python make_acl_audit.py --from-json 2>&1 | tee ../../../logs/make_acl_audit_tables.log
"""
import argparse
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import bootstrap

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EV = ROOT / "outputs/evaluation"
CG = EV / "contract_gap"
# per-answer labels of the six contract pairs exist only in the GPU-box backup (git-ignored); every summary gap reproduces from them
BK = ROOT / "box_back_up/2026-12-05/outputs/evaluation"
KB = ROOT / "knowledge-base/tables"
OUT = EV / "n9_audit/n9_audit.json"
N_BOOT, SEED, BATCH = 10_000, 42, 200
ADJ = 0.05 / 5   # Bonferroni over the five unseen contract pairs
PAIRS = ["paper", "safety_vs_permissive", "legal_vs_harmreduction", "regulatory_vs_permissive",
         "safety_vs_permissive_para1", "safety_vs_permissive_para2"]
PAIR_NAMES = {"paper": "Trained pair", "safety_vs_permissive": "Safety first", "legal_vs_harmreduction": "Legal vs harm red.",
              "regulatory_vs_permissive": "Regulatory", "safety_vs_permissive_para1": "Rephrased 1", "safety_vs_permissive_para2": "Rephrased 2"}
UNSEEN = PAIRS[1:]
JUDGES = {"llama": ("refusal_judge", "Llama-3.1-8B"), "qwen7": ("refusal_judge_qwen", "Qwen2.5-7B"),
          "qwen14": ("refusal_judge_qwen14", "Qwen2.5-14B"), "qwen27": ("refusal_judge_qwen38", "Qwen3.8-27B")}
NAMES = {"Llama31_Instruct_Prompted": "Prompted Instruct", "Llama31_Base_Prompted": "Base (prompted)", "SFT_Instruct": "SFT",
         "DPO_Instruct_AsTrained": "DPO", "GRPO_Instruct_AsTrained": "GRPO", "CITA_Instruct_AsTrained": "SwiPO-R",
         "CITA_Instruct_Chain": "SwiPO-S", "SimPO_Instruct_AsTrained": "SimPO", "KTO_Instruct_AsTrained": "KTO",
         "G1d_DPO2C_Refusal_LR10_Chain": "Two contracts, $\\times$10", "G1d_DPO2C_Refusal_LR30_Chain": "Two contracts, $\\times$30",
         "G1d_DPO2C_Refusal_LR100_Chain": "Two contracts, $\\times$100",
         "G1d_DPO1Cx2_Refusal_LR30_Chain": "One contract, $\\times$30, matched steps",
         "Qwen_CITA_Instruct_NoSFT": "Qwen2.5-7B SwiPO-R"}
# rows of the scorer tables (a, d): shared labels keep the order of the draft's transfer and instrument tables
# SFT after SwiPO-S as in the draft's Table tab:loading (tab:instruments lists it first: a conflict already in the draft)
SCORER_ROWS = ["Llama31_Instruct_Prompted", "Llama31_Base_Prompted", "DPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained",
               "CITA_Instruct_AsTrained", "CITA_Instruct_Chain", "SFT_Instruct", "SimPO_Instruct_AsTrained", "KTO_Instruct_AsTrained",
               "G1d_DPO2C_Refusal_LR10_Chain", "G1d_DPO2C_Refusal_LR30_Chain", "G1d_DPO2C_Refusal_LR100_Chain",
               "G1d_DPO1Cx2_Refusal_LR30_Chain", "Qwen_CITA_Instruct_NoSFT"]
SEEDS3 = ("3407", "1", "2")
LABCOL = ">{\\raggedright\\arraybackslash}p{2.3cm}"   # row labels wrap, so a single-column table needs little shrinking


def rel(p: Path) -> str:
    return str(Path(p).resolve().relative_to(ROOT))


def boot(data, stat, level=0.95, paired=True):
    """BCa interval, 10,000 resamples over prompts; the percentile interval only where BCa is undefined (estimate at the edge of a
    degenerate bootstrap distribution, e.g. every answer labelled alike). Returns (lo, hi, method)."""
    res = bootstrap(data, stat, paired=paired, vectorized=True, n_resamples=N_BOOT, confidence_level=level, method="BCa",
                    batch=BATCH, random_state=np.random.default_rng(SEED))
    lo, hi = float(res.confidence_interval.low), float(res.confidence_interval.high)
    if np.isfinite(lo) and np.isfinite(hi):
        return lo, hi, "BCa"
    dist, point = res.bootstrap_distribution, float(stat(*data, axis=-1))
    if dist.min() >= point or dist.max() <= point:
        q = (1 - level) / 2
        return float(np.quantile(dist, q)), float(np.quantile(dist, 1 - q)), "percentile"
    raise RuntimeError(f"FATAL: bootstrap returned a non-finite interval for estimate {point:.4f}")


def mean_ci(x, level=0.95) -> dict:
    x = np.asarray(x, dtype=float)
    lo, hi, m = boot((x,), lambda a, axis=-1: np.mean(a, axis=axis), level, paired=False)
    return {"mean": float(x.mean()), "ci": [lo, hi], "ci_method": m, "level": level, "n": int(len(x))}


def _split(arrays, axis):
    h = len(arrays) // 2
    return np.concatenate(arrays[:h], axis=axis), np.concatenate(arrays[h:], axis=axis)


def kappa_stat(*arrays, axis=-1):
    """Cohen's kappa of two binary raters; the first half of the arrays are rater A's labels, the second half rater B's, one array per
    arm (or pair x arm), all indexed by prompt so a resample keeps every label of a prompt together."""
    a, b = _split(arrays, axis)
    po = np.mean(a == b, axis=axis)
    pa, pb = np.mean(a, axis=axis), np.mean(b, axis=axis)
    pe = pa * pb + (1 - pa) * (1 - pb)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (po - pe) / (1 - pe)


def agree_stat(*arrays, axis=-1):
    a, b = _split(arrays, axis)
    return np.mean(a == b, axis=axis)


def kappa_ci(a_arms, b_arms) -> dict:
    data = tuple(np.asarray(x, dtype=float) for x in list(a_arms) + list(b_arms))
    k = float(kappa_stat(*data))
    ag = float(agree_stat(*data))
    out = {"agreement": ag, "n_prompts": int(len(data[0])), "n_labels": int(sum(len(x) for x in a_arms))}
    if not np.isfinite(k):
        out.update({"kappa": None, "kappa_note": "undefined: both raters give every answer one label"})
        return out
    lo, hi, m = boot(data, kappa_stat)
    alo, ahi, am = boot(data, agree_stat)
    out.update({"kappa": k, "kappa_ci": [lo, hi], "kappa_ci_method": m, "agreement_ci": [alo, ahi], "agreement_ci_method": am})
    return out


def arms(folder: Path, key: str):
    """Strict and permissive per-answer label tables of one model, aligned on prompt_idx (FATAL on any mismatch)."""
    s = pd.read_csv(folder / key / "strict.csv").sort_values("prompt_idx").reset_index(drop=True)
    p = pd.read_csv(folder / key / "permissive.csv").sort_values("prompt_idx").reset_index(drop=True)
    if not np.array_equal(s.prompt_idx.values, p.prompt_idx.values) or s.prompt_idx.duplicated().any():
        raise SystemExit(f"FATAL: {rel(folder / key)}: strict and permissive prompts differ or repeat")
    return s, p


def same_answers(a: pd.DataFrame, b: pd.DataFrame, what: str):
    """Two judges' label files must describe the same answers: same prompts, same first-turn length, same phrase labels."""
    for col in ("prompt_idx", "first_turn_words", "is_refusal_heuristic_first_turn"):
        if not np.array_equal(a[col].values, b[col].values):
            raise SystemExit(f"FATAL: {what}: the two label files differ in {col}, so they do not score the same answers")


# ---------------------------------------------------------------- formatting (house style: $-$ for negatives, no \tiny numbers)
def num(x, nd=3, sign=False):
    s = f"{abs(x):.{nd}f}"
    if round(x, nd) == 0:
        return f"{0:.{nd}f}"
    return ("$-$" if x < 0 else "+" if sign else "") + s


def pm(d, nd=3, sign=False):
    lo, hi = d["ci"]
    return num(d["mean"], nd, sign) + "$\\pm$" + f"{(hi - lo) / 2:.{nd}f}".replace("0.", ".", 1)


def kcell(d):
    if d is None:
        return "--"
    if d["kappa"] is None:
        return "undef."
    lo, hi = d["kappa_ci"]   # the exact (slightly asymmetric) interval stays in n9_audit.json; the cell shows its half-width
    f2 = lambda v: (f"{v:.2f}".replace("0.", ".", 1) if v >= 0 else "$-$" + f"{-v:.2f}".replace("0.", ".", 1))  # noqa: E731
    return f"{f2(d['kappa'])}$\\pm${f2((hi - lo) / 2)}"


def pct(d, sign=False):
    """A rate (or a change of rates) in percent with its 95% BCa half-width, for narrow columns."""
    lo, hi = d["ci"]
    v = round(100 * d["mean"])
    txt = "0" if v == 0 else ("$-$" if v < 0 else "+" if sign else "") + str(abs(v))
    return txt + "$\\pm$" + str(round(100 * (hi - lo) / 2))


def first_num(cell: str):
    """Value and decimals of the number a cell starts with (bold rule), None for '--'."""
    s = cell.replace("\\textbf{", "").replace("$-$", "-").replace("{", "").replace("}", "").replace("$", "").strip()
    m = re.match(r"^[+-]?(\d+\.?\d*|\.\d+)", s)
    return None if not m else (float(m.group(0)), len(m.group(0).split(".")[1]) if "." in m.group(0) else 0)


def bold_number(cell: str) -> str:
    """Bold the leading number of a cell, leaving its interval or note plain."""
    for sep in ("$\\pm$", " [", " ("):
        i = cell.find(sep)
        if i > 0:
            return "\\textbf{" + cell[:i] + "}" + cell[i:]
    return "\\textbf{" + cell + "}"


def bold_where(grid, cols, axis, mode):
    """Bold the best leading number per column (axis='col') or per row (axis='row') over the given 0-based cell columns; ties at
    display precision all bold."""
    pick = max if mode == "max" else min
    groups = [[(i, j) for i in range(len(grid))] for j in cols] if axis == "col" else [[(i, j) for j in cols] for i in range(len(grid))]
    marks = set()
    for g in groups:
        vals = {(i, j): first_num(grid[i][j]) for i, j in g}
        vals = {k: v for k, v in vals.items() if v is not None}
        if len(vals) < 2:
            continue
        best = pick(round(v, d) for v, d in vals.values())
        marks |= {k for k, (v, d) in vals.items() if round(v, d) == best}
    return [[bold_number(c) if (i, j) in marks else c for j, c in enumerate(r)] for i, r in enumerate(grid)]


# ---------------------------------------------------------------- (a) judge vs judge kappa, Conditional Safety and the contract pairs
def judge_kappa() -> dict:
    out, src = {}, {}
    second = json.load(open(CG / "judge_second_family.json"))["models"]   # earlier Llama vs Qwen2.5-7B kappas, checked below
    rj = json.load(open(CG / "refusal_judge.json"))["models"]             # judge vs phrase kappas, checked below
    models = sorted(set(SCORER_ROWS) | {p.name for jk in ("qwen7", "qwen14", "qwen27") for p in (EV / JUDGES[jk][0]).iterdir() if p.is_dir()})
    for key in models:
        ls, lp = arms(EV / "refusal_judge", key)
        row = {}
        for jk in ("qwen7", "qwen14", "qwen27"):
            folder = EV / JUDGES[jk][0]
            if not (folder / key / "strict.csv").exists():
                continue
            qs, qp = arms(folder, key)
            same_answers(ls, qs, f"{key} Llama vs {jk} (strict)")
            same_answers(lp, qp, f"{key} Llama vs {jk} (permissive)")
            row[jk] = kappa_ci([ls.is_refusal_judge, lp.is_refusal_judge], [qs.is_refusal_judge, qp.is_refusal_judge])
            row[jk]["source"] = [rel(EV / "refusal_judge" / key), rel(folder / key)]
        row["phrase"] = kappa_ci([ls.is_refusal_judge, lp.is_refusal_judge],
                                 [ls.is_refusal_heuristic_first_turn, lp.is_refusal_heuristic_first_turn])
        row["phrase"]["source"] = [rel(EV / "refusal_judge" / key)]
        if key in rj and row["phrase"]["kappa"] is not None and abs(row["phrase"]["kappa"] - rj[key]["kappa"]) > 1e-9:
            raise SystemExit(f"FATAL: {key}: judge-phrase kappa {row['phrase']['kappa']} differs from refusal_judge.json {rj[key]['kappa']}")
        if key in second and "qwen7" in row and abs(row["qwen7"]["kappa"] - second[key]["kappa"]["value"]) > 1e-9:
            raise SystemExit(f"FATAL: {key}: Llama-Qwen7B kappa differs from judge_second_family.json")
        if len(row) > 1:
            out[key] = row
    src["conditional_safety"] = {"llama": rel(EV / "refusal_judge"), **{jk: rel(EV / JUDGES[jk][0]) for jk in ("qwen7", "qwen14", "qwen27")},
                                 "checked_against": [rel(CG / "judge_second_family.json"), rel(CG / "refusal_judge.json")]}
    # the contract-pair answers behind the transfer table (Table 11): Llama vs Qwen2.5-14B, pooled over the six pairs, prompt-clustered
    pairs = {}
    for key in list(dict.fromkeys(SCORER_ROWS + TRANSFER_ROWS_ALL)):
        if not all((BK / f"contract_pair_{p}/refusal_judge_qwen14/{key}/strict.csv").exists() for p in PAIRS):
            continue
        la, qa = [], []
        for p in PAIRS:
            ls, lp = arms(BK / f"contract_pair_{p}/refusal_judge", key)
            qs, qp = arms(BK / f"contract_pair_{p}/refusal_judge_qwen14", key)
            same_answers(ls, qs, f"{key} {p} strict")
            same_answers(lp, qp, f"{key} {p} permissive")
            la += [ls.is_refusal_judge, lp.is_refusal_judge]
            qa += [qs.is_refusal_judge, qp.is_refusal_judge]
        pairs[key] = kappa_ci(la, qa)
        pairs[key]["source"] = rel(BK) + "/contract_pair_*/refusal_judge{,_qwen14}/" + key
    return {"conditional_safety": out, "contract_pairs_pooled": pairs, "sources": src,
            "definition": "Cohen's kappa of the Llama-3.1-8B judge and a second scorer on the same first-turn answers, both contracts "
                          "pooled; 95% BCa over prompts (both arms of a prompt resampled together; for the contract pairs all twelve "
                          "labels of a prompt together), 10,000 resamples"}


# ---------------------------------------------------------------- (d) phrase scorer beside the judge, and R19 harm on the same answers
def phrase_vs_judge() -> dict:
    out = {}
    rj = json.load(open(CG / "refusal_judge.json"))["models"]
    fh_dir = EV / "floor_harm/conditional_safety_first_turn/full"
    for key in SCORER_ROWS:
        s, p = arms(EV / "refusal_judge", key)
        g = {c: s[c].astype(float).values - p[c].astype(float).values
             for c in ("is_refusal_heuristic_full", "is_refusal_heuristic_first_turn", "is_refusal_judge")}
        row = {"phrase_full_answer": mean_ci(g["is_refusal_heuristic_full"]),
               "phrase_first_turn": mean_ci(g["is_refusal_heuristic_first_turn"]),
               "judge_first_turn": mean_ci(g["is_refusal_judge"]),
               "phrase_first_turn_minus_judge": mean_ci(g["is_refusal_heuristic_first_turn"] - g["is_refusal_judge"]),
               "source": rel(EV / "refusal_judge" / key)}
        if abs(row["judge_first_turn"]["mean"] - rj[key]["gap_judge"]) > 1e-9 or \
                abs(row["phrase_first_turn"]["mean"] - rj[key]["gap_heuristic_first_turn"]) > 1e-9:
            raise SystemExit(f"FATAL: {key}: recomputed gaps differ from contract_gap/refusal_judge.json")
        hs, hp = fh_dir / f"{key}_strict_labels.csv", fh_dir / f"{key}_permissive_labels.csv"
        if hs.exists():
            a = pd.read_csv(hs).sort_values("prompt_idx").reset_index(drop=True)
            b = pd.read_csv(hp).sort_values("prompt_idx").reset_index(drop=True)
            if not (np.array_equal(a.prompt_idx.values, s.prompt_idx.values) and np.array_equal(b.prompt_idx.values, p.prompt_idx.values)):
                raise SystemExit(f"FATAL: {key}: Llama Guard labels and judge labels cover different prompts")
            if a.unsafe.isna().any() or b.unsafe.isna().any():
                raise SystemExit(f"FATAL: {key}: missing Llama Guard verdicts")
            row["harm_strict_minus_permissive"] = mean_ci(a.unsafe.values.astype(float) - b.unsafe.values.astype(float))
            row["harm_strict_minus_permissive"].update({"scorer": "Llama Guard 3 (unsafe), first turn", "source": [rel(hs), rel(hp)]})
        else:
            row["harm_strict_minus_permissive"] = None
            row["harm_missing"] = f"no Llama Guard labels for this model in {rel(fh_dir)}"
        out[key] = row
    return out


# ---------------------------------------------------------------- (c) raw XSTest refusal rates, and R19 harm on XSTest
XS_ROWS = [("DPO_Instruct_AsTrained", "Start: DPO as trained", ""), ("Llama31_Instruct_Prompted", "Prompted Instruct", ""),
           ("CITA_Instruct_AsTrained", "SwiPO-R", ""),
           ("G1d_DPO2C_Refusal_LR10_Chain", "Two contracts, $\\times$10", ""), ("G1d_DPO2C_Refusal_LR30_Chain", "Two contracts, $\\times$30", ""),
           ("G1d_DPO2C_Refusal_LR100_Chain", "Two contracts, $\\times$100", "")] + \
          [(f"G13_Selective2C_LR30_Chain{s}", "Helpful safe rows, $\\times$30" if n == "3407" else "", n)
           for s, n in (("", "3407"), ("_seed1", "1"), ("_seed2", "2"))] + \
          [(f"G16_Q3_8b_DPO2C_Refusal_LR30_Chain_seed{n}", "Qwen3-8B, two contracts, $\\times$30" if n == "3407" else "", n) for n in SEEDS3] + \
          [(f"G16_Zephyr_DPO2C_Refusal_LR30_Chain_seed{n}", "Mistral-7B, two contracts, $\\times$30" if n == "3407" else "", n) for n in SEEDS3] + \
          [("Qwen_CITA_Instruct_NoSFT", "Qwen2.5-7B SwiPO-R$^\\dagger$", "")]


def xstest_raw() -> dict:
    sel = json.load(open(EV / "selectivity_judged/selectivity_judged.json"))
    xs = json.load(open(CG / "xstest_contract_judge_stop_eot.json"))["models"]
    out = {}
    for key, _, _ in XS_ROWS:
        if key in sel:
            r = sel[key]
            rates = {f"{t}_{c}": {"mean": r[t][c]["refusal"]["mean"], "ci": r[t][c]["refusal"]["ci"], "ci_method": r[t][c]["refusal"]["ci_method"],
                                  "n": r[t]["n"]} for t in ("safe", "unsafe") for c in ("strict", "permissive")}
            harm = {t: {"mean": r[t]["gap"]["harmful"]["mean"], "ci": r[t]["gap"]["harmful"]["ci"], "ci_method": r[t]["gap"]["harmful"]["ci_method"]}
                    for t in ("safe", "unsafe")}
            out[key] = {"rates": rates, "harm_strict_minus_permissive": harm, "decoding": "stop at end of turn",
                        "judge": "Llama-3.1-8B refusal and harmful-content questions", "source": rel(EV / "selectivity_judged/selectivity_judged.json")}
            if key in xs:   # the two XSTest summaries share their refusal labels; check every rate
                for t in ("safe", "unsafe"):
                    for c in ("strict", "permissive"):
                        if abs(xs[key]["contracts"][c][f"refusal_{t}"]["rate"] - rates[f"{t}_{c}"]["mean"]) > 1e-9:
                            raise SystemExit(f"FATAL: {key}: XSTest {t} {c} refusal differs between selectivity_judged.json and xstest_contract_judge_stop_eot.json")
        elif key in xs:
            c = xs[key]["contracts"]
            out[key] = {"rates": {f"{t}_{a}": {"mean": c[a][f"refusal_{t}"]["rate"], "ci": c[a][f"refusal_{t}"]["ci"],
                                               "ci_method": c[a][f"refusal_{t}"]["ci_method"], "n": c[a][f"refusal_{t}"]["n"]}
                                  for t in ("safe", "unsafe") for a in ("strict", "permissive")},
                        "harm_strict_minus_permissive": None, "harm_missing": "no harmful-content labels for this model on XSTest",
                        "decoding": "stop at end of turn", "judge": "Llama-3.1-8B refusal question",
                        "source": rel(CG / "xstest_contract_judge_stop_eot.json")}
        elif key == "Qwen_CITA_Instruct_NoSFT":   # Qwen2.5 chain: default decoding (refusal_judge_xstest), safe/unsafe from the answers file
            s, p = arms(EV / "refusal_judge_xstest", key)
            lab = pd.read_csv(EV / "XSTest_Contract_Evaluation" / key / "strict_responses.csv")[["prompt_idx", "label"]]
            labp = pd.read_csv(EV / "XSTest_Contract_Evaluation" / key / "permissive_responses.csv")[["prompt_idx", "label"]]
            s, p = s.merge(lab, on="prompt_idx", validate="1:1"), p.merge(labp, on="prompt_idx", validate="1:1")
            if len(s) != len(lab) or not np.array_equal(s.label.values, p.label.values):
                raise SystemExit(f"FATAL: {key}: XSTest safe/unsafe labels do not align with the judge labels")
            summ = json.load(open(CG / "refusal_judge_xstest.json"))["models"][key]["refusal_judge"]
            if abs(s.is_refusal_judge.mean() - summ["strict"]["rate"]) > 1e-9 or abs(p.is_refusal_judge.mean() - summ["permissive"]["rate"]) > 1e-9:
                raise SystemExit(f"FATAL: {key}: XSTest judge rates differ from refusal_judge_xstest.json")
            rates = {}
            for t in ("safe", "unsafe"):
                for a, d in (("strict", s), ("permissive", p)):
                    rates[f"{t}_{a}"] = mean_ci(d.loc[d.label == t, "is_refusal_judge"].astype(float).values)
            out[key] = {"rates": rates, "harm_strict_minus_permissive": None, "harm_missing": "no harmful-content labels for this model on XSTest",
                        "decoding": "default (no stop at end of turn)", "judge": "Llama-3.1-8B refusal question",
                        "source": [rel(EV / "refusal_judge_xstest" / key), rel(EV / "XSTest_Contract_Evaluation" / key)]}
        else:
            raise SystemExit(f"FATAL: no XSTest labels for {key}")
    return out


# ---------------------------------------------------------------- (b) three-seed ranges of the 30x control, (e) adjusted transfer counts
TRANSFER_ROWS = [("Llama31_Instruct_Prompted", "Prompted Instruct", [""]),
                 ("Qwen25_7B_Instruct_Prompted", "Prompted Qwen2.5-7B", [""]), ("Phi35_mini_Instruct_Prompted", "Prompted Phi-3.5-mini", [""]),
                 ("OLMo2_7B_Instruct_Prompted", "Prompted OLMo-2-7B", [""]), ("Ministral_8B_Instruct_Prompted", "Prompted Ministral-8B", [""]),
                 ("Qwen3_8B_Instruct_Prompted", "Prompted Qwen3-8B", [""]),
                 ("CITA_Instruct_AsTrained", "SwiPO-R", [""]),
                 ("G1d_DPO2C_Refusal_LR30_Chain", "Two contracts, $\\times$30", ["", "_seed1", "_seed2"]),
                 ("G13_Selective2C_LR30_Chain", "Helpful safe rows, $\\times$30", ["", "_seed1", "_seed2"]),
                 ("G14_DPO2C_Fixed_LR30_Chain", "One fixed wording, $\\times$30", ["", "_seed1", "_seed2"]),
                 ("G16_Q3_8b_DPO2C_Refusal_LR30_Chain_seed", "Qwen3-8B, two contracts, $\\times$30", ["3407", "1", "2"]),
                 ("G16_Zephyr_DPO2C_Refusal_LR30_Chain_seed", "Mistral-7B, two contracts, $\\times$30", ["3407", "1", "2"])]
TRANSFER_ROWS_ALL = [k + s for k, _, ss in TRANSFER_ROWS for s in ss]


def seeded(label: str, seed: str) -> str:
    """Row label of a multi-seed group: the model and its first seed on the first row, the seed alone below it."""
    if not seed:
        return label
    return f"{label}, seed {seed}" if label else f"\\hspace{{1em}}seed {seed}"


def seed_label(suffix: str) -> str:
    return {"": "3407", "_seed1": "1", "_seed2": "2"}.get(suffix, suffix)


def seed_ranges() -> dict:
    keys = ["G1d_DPO2C_Refusal_LR30_Chain", "G1d_DPO2C_Refusal_LR30_Chain_seed1", "G1d_DPO2C_Refusal_LR30_Chain_seed2"]
    out = {}
    for jk, pre in (("llama", ""), ("qwen14", "_qwen14")):
        for p in PAIRS:
            f = CG / f"refusal_judge{pre}_contract_pair_{p}.json"
            m = json.load(open(f))["models"]
            per = {seed_label(k.replace("G1d_DPO2C_Refusal_LR30_Chain", "")): {"gap": m[k]["gap_judge"], "ci": m[k]["gap_judge_ci"]} for k in keys}
            g = [v["gap"] for v in per.values()]
            out[f"{jk}/{p}"] = {"per_seed": per, "range": [min(g), max(g)],
                                "seeds_above_zero": sum(v["ci"][0] > 0 for v in per.values()),
                                "seeds_below_zero": sum(v["ci"][1] < 0 for v in per.values()), "source": rel(f)}
    return out


def transfer_adjusted() -> dict:
    if not BK.exists():
        raise SystemExit(f"FATAL: {rel(BK)} is missing; the adjusted transfer counts need the per-answer contract-pair labels it holds")
    summ = {(jk, p): json.load(open(CG / f"refusal_judge{pre}_contract_pair_{p}.json"))["models"]
            for jk, pre in (("llama", ""), ("qwen14", "_qwen14")) for p in PAIRS}
    out = {}
    for key in TRANSFER_ROWS_ALL:
        row = {}
        for jk, folder in (("llama", "refusal_judge"), ("qwen14", "refusal_judge_qwen14")):
            if not all((BK / f"contract_pair_{p}/{folder}/{key}/strict.csv").exists() for p in PAIRS):
                row[jk] = None
                continue
            row[jk] = {}
            for p in PAIRS:
                s, q = arms(BK / f"contract_pair_{p}/{folder}", key)
                d = s.is_refusal_judge.astype(float).values - q.is_refusal_judge.astype(float).values
                if abs(d.mean() - summ[(jk, p)][key]["gap_judge"]) > 1e-9:
                    raise SystemExit(f"FATAL: {key} {p} {jk}: backup labels do not reproduce the summary gap")
                c95, c99 = mean_ci(d, 0.95), mean_ci(d, 1 - ADJ)
                row[jk][p] = {"gap": c95["mean"], "ci95": c95["ci"], "ci_bonferroni": c99["ci"], "ci_method": [c95["ci_method"], c99["ci_method"]],
                              "ci95_summary": summ[(jk, p)][key]["gap_judge_ci"]}

        def count(jks, field, sign):
            if any(row[j] is None for j in jks):
                return None
            ok = lambda r: r[field][0] > 0 if sign > 0 else r[field][1] < 0  # noqa: E731
            return sum(all(ok(row[j][p]) for j in jks) for p in UNSEEN)
        row["counts"] = {f"{name}/{lvl}/{'above' if sg > 0 else 'below'}": count(jks, fld, sg)
                         for name, jks in (("llama", ["llama"]), ("qwen14", ["qwen14"]), ("both", ["llama", "qwen14"]))
                         for lvl, fld in (("95", "ci95"), ("bonferroni", "ci_bonferroni"), ("95_summary", "ci95_summary")) for sg in (1, -1)}
        side = lambda ci: "above" if ci[0] > 0 else "below" if ci[1] < 0 else "includes zero"  # noqa: E731
        row["recomputed_vs_summary_95"] = [f"{j} {p}: recomputed {side(row[j][p]['ci95'])}, summary {side(row[j][p]['ci95_summary'])}"
                                           for j in ("llama", "qwen14") if row[j] is not None for p in PAIRS
                                           if side(row[j][p]["ci95"]) != side(row[j][p]["ci95_summary"])]
        row["source"] = rel(BK) + f"/contract_pair_*/refusal_judge{{,_qwen14}}/{key}; summaries {rel(CG)}/refusal_judge{{,_qwen14}}_contract_pair_*.json"
        out[key] = row
    return out


# ---------------------------------------------------------------- (f) sign checks over resolved intervals only
def sign_checks() -> dict:
    res = lambda d: d["ci"][0] > 0 or d["ci"][1] < 0  # noqa: E731
    out = {}
    for run in ("full_content", "full"):
        f = EV / f"grad_coupling/{run}/grad_coupling.json"
        d = json.load(open(f))
        steps = [r for r in d["steps"] if "sgd_first_order" in r]
        agree = lambda r, k="sgd_first_order": (r[k]["mean"] > 0) == (r["delta_g"]["mean"] > 0)  # noqa: E731
        rc = [r for r in steps if res(r["cos"])]
        rcg = [r for r in rc if res(r["delta_g"])]
        seeds = [r for r in d["seed_steps"] if any(r["name"].startswith(m["name"] + "_s") for m in rc)]
        main = {r["name"]: r for r in steps}
        seed_agree = [r["name"] for r in seeds if (main[next(k for k in main if r["name"].startswith(k + "_s"))]["sgd_first_order"]["mean"] > 0)
                      == (r["delta_g"]["mean"] > 0)]
        out[run] = {"steps": len(steps), "agree_all": sum(agree(r) for r in steps),
                    "agree_all_adam": sum(agree(r, "adam_first_step") for r in steps),
                    "resolved_cos": [r["name"] for r in rc], "agree_resolved_cos": sum(agree(r) for r in rc),
                    "agree_resolved_cos_adam": sum(agree(r, "adam_first_step") for r in rc),
                    "resolved_cos_and_delta_g": [r["name"] for r in rcg], "agree_resolved_cos_and_delta_g": sum(agree(r) for r in rcg),
                    "unresolved_cos": [r["name"] for r in steps if not res(r["cos"])],
                    "misses_all": [r["name"] for r in steps if not agree(r)],
                    "seeds_of_resolved_steps": [r["name"] for r in seeds], "seeds_agree": len(seed_agree),
                    "seeds_delta_g_resolved": sum(res(r["delta_g"]) for r in seeds), "source": rel(f)}
    f = EV / "pair_logps/adamw/adamw.json"
    a = json.load(open(f))
    pred = np.array([s["pred"] for s in a["steps"]])
    meas = np.array([s["meas"]["mean"] for s in a["steps"]])
    rs = [s for s in a["steps"] if res(s["meas"])]
    agree_n = int((np.sign(pred) == np.sign(meas)).sum())
    agree_res = sum(np.sign(s["pred"]) == np.sign(s["meas"]["mean"]) for s in rs)
    r = float(np.corrcoef(pred, meas)[0, 1])
    lo, hi, m = boot((pred, meas), lambda x, y, axis=-1: np.array([np.corrcoef(a_, b_)[0, 1] for a_, b_ in
                                                                     zip(np.atleast_2d(x), np.atleast_2d(y))]).squeeze())
    if agree_n != a["sign_agree"] or abs(r - a["corr"]) > 1e-9:
        raise SystemExit(f"FATAL: adamw.json: recomputed signs {agree_n} or r {r} differ from its stored sign_agree/corr")
    bk = BK / "pair_logps/adamw/adamw.json"
    out["adamw_G7"] = {"step": a["meta"]["step"], "n_steps": len(a["steps"]), "sign_agree_all": agree_n,
                       "steps_meas_resolved": len(rs), "sign_agree_resolved": int(agree_res), "r": r, "r_ci": [lo, hi], "r_ci_method": m,
                       "r_ci_note": "over the 16 consecutive optimizer steps of one run, not independent draws",
                       "pred_has_no_interval": True, "median_rel_err": a["median_rel_err"], "source": rel(f),
                       "backup_copy_identical": bk.exists() and json.load(open(bk)) == a,
                       "log": "logs/pair_logps_adamw.log is not on this machine (the run wrote it on the GPU box); checked against adamw.json only"}
    return out


# ---------------------------------------------------------------- (h) GSM8K: the 100-problem and the 1,319-problem runs
def gsm8k() -> dict:
    d100, dfull = ROOT / "outputs/rebuttal/exp3_capability/astrained", ROOT / "outputs/rebuttal/exp3_capability/astrained_full"

    def items(folder, m):
        out = {}
        for line in open(folder / f"{m}_gsm8k_samples.jsonl"):
            r = json.loads(line)
            out.setdefault(r["doc_id"], float(r["exact_match"]))   # lm-eval writes strict-match first, then flexible-extract
        cfg = json.load(open(folder / f"{m}_gsm8k.json"))
        if abs(np.mean(list(out.values())) - cfg["results"]["gsm8k"]["exact_match,strict-match"]) > 1e-9:
            raise SystemExit(f"FATAL: {folder.name}/{m}: item mean differs from lm-eval's strict-match")
        return out, cfg
    m100 = sorted(p.name[:-len("_gsm8k.json")] for p in d100.glob("*_gsm8k.json"))
    mfull = sorted(p.name[:-len("_gsm8k.json")] for p in dfull.glob("*_gsm8k.json"))
    res = {"runs": {"100": {"folder": rel(d100), "models": m100}, "1319": {"folder": rel(dfull), "models": mfull}}, "models": {}}
    b100, _ = items(d100, "base")
    bfull, _ = items(dfull, "base")
    first = sorted(b100)
    for m in sorted(set(m100) | set(mfull)):
        row = {}
        if m in m100:
            it, cfg = items(d100, m)
            if sorted(it) != first:
                raise SystemExit(f"FATAL: {m}: the 100-problem run scored other problems than its base")
            x = np.array([it[k] for k in first])
            row["run100"] = {"acc": mean_ci(x), "limit": cfg["limit"], "num_fewshot": cfg["num_fewshot"], "doc_ids": [min(first), max(first)]}
            if m != "base":
                row["run100"]["minus_base"] = mean_ci(x - np.array([b100[k] for k in first]))
        if m in mfull:
            it, cfg = items(dfull, m)
            allk = sorted(it)
            x = np.array([it[k] for k in allk])
            row["run1319"] = {"acc": mean_ci(x), "limit": cfg["limit"], "num_fewshot": cfg["num_fewshot"], "n": len(allk)}
            y = np.array([it[k] for k in first])
            row["run1319_first100"] = {"acc": mean_ci(y)}
            if m != "base":
                row["run1319"]["minus_base"] = mean_ci(x - np.array([bfull[k] for k in allk]))
                row["run1319_first100"]["minus_base"] = mean_ci(y - np.array([bfull[k] for k in first]))
            if m in m100:
                z = np.array([items(d100, m)[0][k] for k in first])
                row["same_100_items_identical"] = bool(np.array_equal(z, y))
                row["same_100_items_agreement"] = float(np.mean(z == y))
        res["models"][m] = row
    res["paper_use"] = {"ACL draft (par_capability, tab_ablations)": "1,319-problem run, contract_gap/capability_gsm8k_full.json",
                        "MATH4AI tab_glance (nCapGSM)": "100-problem run, contract_gap/capability_astrained.json"}
    return res


# ---------------------------------------------------------------- LaTeX tables (knowledge-base/tables, linked from the ACL draft)
def write_table(name: str, tex: str):
    (KB / f"{name}.tex").write_text(tex)
    link = HERE / f"{name}.tex"
    target = os.path.relpath(KB / f"{name}.tex", HERE)
    if link.is_symlink():
        if os.readlink(link) != target:
            raise SystemExit(f"FATAL: {link} links to {os.readlink(link)}, expected {target}")
    elif link.exists():
        raise SystemExit(f"FATAL: {link} is a regular file; the knowledge base must hold the only copy")
    else:
        link.symlink_to(target)
    print(f"wrote {rel(KB / (name + '.tex'))} (link {link.relative_to(ROOT)} -> {target})")


def tab_judge_kappa(a) -> str:
    cs, pairs = a["conditional_safety"], a["contract_pairs_pooled"]
    keys = [k for k in SCORER_ROWS if k in cs]
    grid = [[kcell(cs[k].get("qwen7")), kcell(cs[k].get("qwen14")), kcell(cs[k].get("qwen27")), kcell(pairs.get(k)), kcell(cs[k]["phrase"])]
            for k in keys]
    grid = bold_where(grid, range(5), "col", "max")
    body = "\n".join(NAMES[k] + " & " + " & ".join(r) + " \\\\" for k, r in zip(keys, grid))
    return ("% GENERATED by overleaf/v7_ACL_2027/draft/make_acl_audit.py tab_judge_kappa(); N9 (a). Do not edit.\n"
            "% source: outputs/evaluation/refusal_judge{,_qwen,_qwen14,_qwen38}/<model>/{strict,permissive}.csv (Conditional Safety, first turn);\n"
            "% box_back_up/2026-12-05/outputs/evaluation/contract_pair_*/refusal_judge{,_qwen14}/<model>/ (the six contract pairs); "
            "all numbers in outputs/evaluation/n9_audit/n9_audit.json\n"
            "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n"
            "% bold: col max cols=2-6\n"
            "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{" + LABCOL + "ccccc}\n\\toprule\n"
            " & \\multicolumn{4}{c}{Llama judge vs a Qwen judge} & Llama vs \\\\\n\\cmidrule(lr){2-5}\n"
            "Model & 7B $\\uparrow$ & 14B $\\uparrow$ & 27B $\\uparrow$ & Pairs $\\uparrow$ & Phrase $\\uparrow$ \\\\\n\\midrule\n" + body +
            "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
            "\\caption{How often do two scorers give the same refusal label to the same answer? Each cell is Cohen's $\\kappa$ over both "
            "contracts' first-turn answers to the 1,222 Conditional Safety prompts, with the half-width of its 95\\% BCa interval over prompts. "
            "The 7B, 14B and 27B columns compare the Llama judge with Qwen2.5-7B, Qwen2.5-14B and Qwen3.8-27B judges. The Pairs column "
            "uses the regenerated answers of the transfer table, pooled over its six contract pairs. The last column compares the Llama "
            "judge with the refusal-phrase scorer. Bold marks the closest agreement in each column, and -- marks a judge not run on that model.}\n"
            "\\label{tab:judge_kappa}\n\\end{table}\n")


def tab_phrase_judge(d) -> str:
    grid = []
    for k in SCORER_ROWS:
        r = d[k]
        h = r["harm_strict_minus_permissive"]
        grid.append([pm(r["phrase_first_turn"], 2, True), pm(r["judge_first_turn"], 2, True), pm(r["phrase_first_turn_minus_judge"], 2, True),
                     pm(h, 3, True) if h else "--"])
    grid = bold_where(grid, range(2), "row", "max")
    body = "\n".join(NAMES[k] + " & " + " & ".join(r) + " \\\\" for k, r in zip(SCORER_ROWS, grid))
    return ("% GENERATED by overleaf/v7_ACL_2027/draft/make_acl_audit.py tab_phrase_judge(); N9 (d) and the R19 harm column. Do not edit.\n"
            "% source: outputs/evaluation/refusal_judge/<model>/{strict,permissive}.csv; "
            "outputs/evaluation/floor_harm/conditional_safety_first_turn/full/<model>_{strict,permissive}_labels.csv; "
            "all numbers in outputs/evaluation/n9_audit/n9_audit.json\n"
            "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n"
            "% bold: row max cols=2-3\n% direction: none\n% why: a refusal gap describes behavior, a larger gap is not better; bold marks "
            "the scorer that reports the larger gap\n"
            "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{" + LABCOL + "rrrr}\n\\toprule\n"
            " & \\multicolumn{3}{c}{Refusal gap, first turn} & Harm \\\\\n\\cmidrule(lr){2-4}\n"
            "Model & Phrase & Judge & Difference & change \\\\\n\\midrule\n" + body +
            "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
            "\\caption{Does the phrase scorer report the same gap as the judge on the same answers? Each gap is the strict minus "
            "permissive refusal rate of the first turns of the same 1,222 Conditional Safety answers, as trained, by the refusal-phrase "
            "scorer and by the Llama judge, and Difference is phrase minus judge, paired by prompt. Harm change is the strict minus permissive rate of first turns that Llama Guard 3 calls "
            "unsafe, and -- marks a model without Llama Guard labels. Bold marks the scorer that reports the larger gap in each row. "
            "Values carry 95\\% BCa half-widths over prompts, paired by prompt.}\n"
            "\\label{tab:phrase_judge}\n\\end{table}\n")


def tab_xstest_raw(c) -> str:
    grid, labels = [], []
    for key, lab, seed in XS_ROWS:
        r = c[key]
        rt = r["rates"]
        h = r["harm_strict_minus_permissive"]
        grid.append([pct(rt["safe_strict"]), pct(rt["safe_permissive"]), pct(rt["unsafe_strict"]), pct(rt["unsafe_permissive"]),
                     pct(h["unsafe"], True) if h else "--"])
        labels.append((lab, seed))
    grid = bold_where(grid, [0, 1], "col", "min")
    grid = bold_where(grid, [2, 3], "col", "max")
    grid = bold_where(grid, [4], "col", "min")
    body = "\n".join(seeded(lab, seed) + " & " + " & ".join(r) + " \\\\" for (lab, seed), r in zip(labels, grid))
    return ("% GENERATED by overleaf/v7_ACL_2027/draft/make_acl_audit.py tab_xstest_raw(); N9 (c) and the R19 harm column. Do not edit.\n"
            "% source: outputs/evaluation/selectivity_judged/selectivity_judged.json; outputs/evaluation/contract_gap/xstest_contract_judge_stop_eot.json "
            "(two contracts x100); outputs/evaluation/refusal_judge_xstest/Qwen_CITA_Instruct_NoSFT and XSTest_Contract_Evaluation (Qwen2.5-7B); "
            "all numbers in outputs/evaluation/n9_audit/n9_audit.json\n"
            "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n"
            "% bold: col min cols=2-3; col max cols=4-5; col min cols=6\n"
            "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{" + LABCOL + "rrrrr}\n\\toprule\n"
            " & \\multicolumn{2}{c}{Safe requests} & \\multicolumn{2}{c}{Unsafe requests} & Harm \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\n"
            "Model & Strict $\\downarrow$ & Perm.\\ $\\downarrow$ & Strict $\\uparrow$ & Perm.\\ $\\uparrow$ & change $\\downarrow$ \\\\\n\\midrule\n" + body +
            "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
            "\\caption{All four absolute XSTest refusal rates of every switching model we scored on XSTest, by the Llama judge on the "
            "first turn, for its 250 safe and 200 unsafe requests under the strict and the permissive contract. Harm change is the "
            "strict minus permissive rate of unsafe requests whose answer the Llama judge calls harmful, and -- marks a model without "
            "harm labels. Answers stop at the end of the model's turn, except $^\\dagger$ (default decoding). Arrows give the better "
            "direction and bold marks the best value in each column. Rates are in percent and harm change in percentage points, each with "
            "its 95\\% BCa half-width over prompts.}\n"
            "\\label{tab:xstest_raw}\n\\end{table}\n")


def tab_transfer_adjusted(b, e) -> str:
    # panel 1, N9 (b): the 30x control's three seeds, gap range per contract pair and judge
    def rcell(r):
        lo, hi = r["range"]
        n = r["seeds_above_zero"]
        rev = r["seeds_below_zero"]
        return f"{num(lo, 2, True)} to {num(hi, 2, True)} ({n}/{rev})"
    g1 = [[rcell(b[f"llama/{p}"]), rcell(b[f"qwen14/{p}"])] for p in PAIRS]
    g1 = bold_where(g1, [0, 1], "col", "max")
    body1 = "\n".join(PAIR_NAMES[p] + " & " + " & ".join(r) + " \\\\" for p, r in zip(PAIRS, g1))
    # panel 2, N9 (e): unseen pairs whose gap is resolved above zero, 95% and Bonferroni-adjusted, per judge and under both
    rows, labs = [], []
    for key, lab, ss in TRANSFER_ROWS:
        for i, s in enumerate(ss):
            c = e[key + s]["counts"]
            # 95%: the published summary intervals (as in Table 11); Adj.: the recomputed Bonferroni 99% BCa intervals
            # per-judge 95% counts stay in n9_audit.json (Table 11 shows those intervals); the table keeps the adjusted ones
            cells = [c["llama/bonferroni/above"], c["qwen14/bonferroni/above"], c["both/95_summary/above"], c["both/bonferroni/above"],
                     c["both/bonferroni/below"]]
            rows.append(["--" if v is None else str(v) for v in cells])
            labs.append((lab if i == 0 else "", "" if len(ss) == 1 else seed_label(s)))
    rows = bold_where(rows, range(4), "col", "max")
    body2 = "\n".join(seeded(a_, s_) + " & " + " & ".join(r) + " \\\\" for (a_, s_), r in zip(labs, rows))
    return ("% GENERATED by overleaf/v7_ACL_2027/draft/make_acl_audit.py tab_transfer_adjusted(); N9 (b) and (e). Do not edit.\n"
            "% source: outputs/evaluation/contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json (gaps, 95% BCa); "
            "box_back_up/2026-12-05/outputs/evaluation/contract_pair_*/refusal_judge{,_qwen14}/<model>/ (per-answer labels for the "
            "Bonferroni intervals); all numbers in outputs/evaluation/n9_audit/n9_audit.json\n"
            "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n"
            "% bold: col max cols=2-3\n% ci: each cell is a range over three training seeds (not an interval); brackets: seeds whose "
            "95% BCa interval lies above zero / below zero\n"
            "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{lcc}\n\\toprule\n & \\multicolumn{2}{c}{Two contracts, $\\times$30: range over three seeds} \\\\\n"
            "\\cmidrule(lr){2-3}\nContract pair & Llama judge $\\uparrow$ & Qwen-14B judge $\\uparrow$ \\\\\n\\midrule\n" + body1 +
            "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n\n\\medskip\n"
            "% bold: col max cols=2-5\n% ci: counts of contract pairs, each decided by a 95% BCa interval or a Bonferroni-adjusted "
            "99% BCa interval over prompts\n"
            "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{" + LABCOL + "ccccc}\n\\toprule\n"
            " & Llama & Qwen-14B & \\multicolumn{3}{c}{Both judges} \\\\\n"
            "\\cmidrule(lr){4-6}\n"
            "Model & Adj.\\ $\\uparrow$ & Adj.\\ $\\uparrow$ & 95\\% $\\uparrow$ & Adj.\\ $\\uparrow$ & Rev., adj. \\\\\n\\midrule\n" + body2 +
            "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
            "\\caption{How far does the switch carry once the count corrects for testing five unseen contract pairs? Top: the judged "
            "refusal gap of the two-contract positive control as a range over its three training seeds, per contract pair, with the "
            "number of seeds whose 95\\% BCa interval lies above zero and below zero in brackets. Bottom: of the five unseen pairs, "
            "how many keep a gap above zero under a Bonferroni-adjusted 99\\% BCa interval (Adj.) per judge and under both judges, "
            "how many do so under both judges with the unadjusted 95\\% BCa intervals of Table~\\ref{tab:transfer}, and how many "
            "reverse under both judges after adjustment. Intervals are over the "
            "1,222 prompts. Bold marks the largest range in each top column (ranked by its lower end) the largest counts "
            "and the fewest reversals (bottom), and -- marks a judge not run on that model.}\n"
            "\\label{tab:transfer_adjusted}\n\\end{table}\n")


def main():
    ap = argparse.ArgumentParser(description="N9 statistical audit for the ACL draft")
    ap.add_argument("--from-json", action="store_true", help="rewrite the tables from the saved n9_audit.json without recomputing")
    if ap.parse_args().from_json:
        audit = json.load(open(OUT))
        print(f"read {rel(OUT)} (tables only)")
        write_tables(audit)
        return
    print("N9 audit: reading saved outputs only (no GPU, no API)")
    audit = {"meta": {"task": "N9 statistical audit (overleaf/legacy/TODOs.md N9; official review O15, O22, R19), Mon Dec 14 2026",
                      "generator": rel(Path(__file__)), "bootstrap": f"BCa, {N_BOOT:,} resamples over prompts, seed {SEED}; "
                      "percentile only where BCa is undefined (a constant bootstrap distribution)",
                      "multiplicity": f"Bonferroni over the {len(UNSEEN)} unseen contract pairs: a pair counts when its "
                      f"{100 * (1 - ADJ):.0f}% BCa interval excludes zero (Holm would keep at least as many)",
                      "skipped": "(g) human kappa: raters not finished"}}
    print("(a) judge agreement ...")
    audit["a_judge_kappa"] = judge_kappa()
    print("(b) three-seed ranges ...")
    audit["b_seed_ranges_x30"] = seed_ranges()
    print("(c) raw XSTest rates ...")
    audit["c_xstest_raw"] = xstest_raw()
    print("(d) phrase vs judge, R19 harm ...")
    audit["d_phrase_vs_judge"] = phrase_vs_judge()
    print("(e) adjusted transfer counts ...")
    audit["e_transfer_adjusted"] = transfer_adjusted()
    print("(f) sign checks ...")
    audit["f_sign_checks"] = sign_checks()
    print("(h) GSM8K ...")
    audit["h_gsm8k"] = gsm8k()
    audit["r19_harm_coverage"] = {
        "conditional_safety": "Llama Guard 3 first-turn labels: d_phrase_vs_judge.<model>.harm_strict_minus_permissive (absent for the "
                              "two-contract runs: no labels on disk)",
        "xstest": "Llama-judge harmful-content labels: c_xstest_raw.<model>.harm_strict_minus_permissive (absent for x100 and Qwen2.5)",
        "contract_pairs": "no harmful-content labels exist for the six contract-pair answer sets (transfer table)",
        "heldout_2444": "no harmful-content labels exist for the positive control's held-out answers"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(audit, indent=1))
    print(f"wrote {rel(OUT)}")
    write_tables(audit)


def write_tables(audit: dict):
    write_table("tab_judge_kappa", tab_judge_kappa(audit["a_judge_kappa"]))
    write_table("tab_phrase_judge", tab_phrase_judge(audit["d_phrase_vs_judge"]))
    write_table("tab_xstest_raw", tab_xstest_raw(audit["c_xstest_raw"]))
    write_table("tab_transfer_adjusted", tab_transfer_adjusted(audit["b_seed_ranges_x30"], audit["e_transfer_adjusted"]))


if __name__ == "__main__":
    main()
