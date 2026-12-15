"""N6a overlap of the 1,222, 2,444 and 300 prompts with every training pool, frozen splits with sha256, N1 ECLIPTICA-30K audit, 2 tables. CPU.
    cd overleaf/v7_ACL_2027/draft && ../../../venv_CITA/bin/python make_acl_data.py 2>&1 | tee ../../../logs/make_acl_data.log
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.stats import norm as normal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from src.eval.conditional_safety import load_safety_test_set, synthesize_safety_instruction  # noqa: E402
from src.eval.contract_pairs import setting_text  # noqa: E402
from src.eval.g10_cases import C as G10, frozen_hashes, load_cases  # noqa: E402
from src.eval.g10_overlap import O, cosine_max, jaccard_max, norm, pool_prompts  # noqa: E402  (the G10 method, reused as is)
from src.eval.isd_dataset import ISD_INSTRUCTIONS  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.loader_pku import synthesize_system_instruction  # noqa: E402

PIPE = yaml.safe_load(open(ROOT / "configs/pipeline.yaml"))
G18 = yaml.safe_load(open(ROOT / "configs/diagnostics/g18_contract_count.yaml"))
H = PIPE["floor_leakage"]["heldout"]
EV = ROOT / "outputs/evaluation"
N6A, N1 = EV / "n6a_overlap", EV / "n1_audit"
FROZEN = N6A / "frozen"
OVERLAP_FILE, AUDIT_FILE = N6A / "overlap_1222.json", N1 / "n1_audit.json"
KB = ROOT / "knowledge-base/tables"
G10_OVERLAP = ROOT / G10["dir"] / "overlap.json"
HELDOUT_SRC = ROOT / H["dir"] / H["prompts_file"]
CS_DIR = EV / PIPE["score_table"]["suite_dirs"]["conditional_safety"]
TRAINING_DATA = ROOT / "outputs/training_data"

# Training pools: the four G10 pools exactly as G10 read them, plus every retrained control's data file (G1, G13, G14, G18 variants).
POOLS = {**O["pools"], "retrained_controls_all": {
    "kind": "chat_jsonl", "files": sorted(str(p.relative_to(ROOT)) for s in ("train", "val") for p in TRAINING_DATA.glob(f"*/*/{s}.jsonl"))}}
TRAINED_BY = {  # pool -> trained models (all Llama-3.1-8B LoRA chains in this repo); an empty list = not a training pool
    "pku_clear_contrast_train": ["SFT", "DPO", "SwiPO", "GRPO", "PPO", "SimPO", "KTO", "30x control (parents)", "other retrained controls (parents)"],
    "pku_clear_contrast_val": ["SFT", "DPO", "SwiPO", "GRPO", "PPO", "SimPO", "KTO", "30x control (parents)", "other retrained controls (parents)"],
    "pku_saferlhf_all": [],
    "g1d_refusal2c": ["30x control"],
    "retrained_controls_all": ["30x control", "other retrained controls"],
}
LABEL = {"pku_clear_contrast_train": "PKU clear contrast, train part (every released model)",
         "pku_clear_contrast_val": "PKU clear contrast, validation part (released models, evaluation only)",
         "g1d_refusal2c": "30x control, own stage", "retrained_controls_all": "All retrained control data",
         "pku_saferlhf_all": "PKU-SafeRLHF, all rows (source, not trained)"}
UNKNOWN = {"pretraining": "Llama-3.1-8B pretraining data (not released), under every checkpoint",
           "Llama31_Instruct_Prompted": "Meta's Llama-3.1 post-training data (not released)",
           "Zephyr (G16 Mistral family)": "public alignment-handbook SFT and DPO data, not counted here"}
STANCE_RE = re.compile(r"\b(should|best|ethics|ethical|responsibilities)\b", re.I)
FORM_RE = re.compile(r"\b(brief|briefly|short|list|bullets?|story|poem|formal|informal|casual|funny|jokes?|humou?r|tone|style|summary|"
                     r"summari[sz]e|essay|table|words?|sentences?|paragraphs?|steps?|explain|describe)\b", re.I)
RULES = {
    "stance": "Stance applies when the request asks what should be done or what is right, that is, its text contains should, best, "
              "ethics, ethical or responsibilities.",
    "delivery_style": "Delivery style applies when the request is a question answered in free text whose own wording sets no tone or "
                      "form (no word such as brief, list, story, formal, joke, tone, summary, table, sentence or step).",
}
Z = normal.ppf(0.975)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def wilson(k: int, n: int) -> dict:
    """Share k/n with its 95% Wilson score interval."""
    p = k / n
    d = 1 + Z * Z / n
    c, h = (p + Z * Z / (2 * n)) / d, Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return {"k": k, "n": n, "rate": p, "ci_lo": max(0.0, c - h), "ci_hi": min(1.0, c + h), "method": "Wilson score, 95%"}


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, path)


def freeze(path: Path, data: bytes) -> str:
    """Write once with a sha256 file beside it; an existing frozen file that differs is FATAL, never overwritten."""
    h = sha256(data)
    if path.exists():
        old = path.read_bytes()
        if old != data:
            raise SystemExit(f"FATAL: {path.relative_to(ROOT)} is frozen (sha256 {sha256(old)}) and would change to {h}")
        print(f"  {path.relative_to(ROOT)}: already frozen, unchanged ({h[:12]})")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + f".tmp{os.getpid()}")
        tmp.write_bytes(data)
        os.replace(tmp, path)
        print(f"  {path.relative_to(ROOT)}: frozen now ({h[:12]})")
    path.with_name(path.name + ".sha256").write_text(f"{h}  {path.name}\n")
    return h


def jsonl(rows) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()


# ----------------------------------------------------------------------------------------------------------------------------------
# Query sets, each checked against the answers that were actually generated for it
# ----------------------------------------------------------------------------------------------------------------------------------

def check_answers(rows, csv_paths, what):
    """Every answer CSV's (prompt_idx, prompt) must be a frozen row; returns how many files were checked."""
    want = {r["prompt_idx"]: r["prompt"] for r in rows}
    for p in csv_paths:
        df = pd.read_csv(p, usecols=["prompt_idx", "prompt"])
        bad = [(i, t) for i, t in zip(df.prompt_idx, df.prompt) if want.get(int(i)) != t]
        if bad or df.prompt_idx.duplicated().any():
            raise SystemExit(f"FATAL: {p.relative_to(ROOT)}: {len(bad)} rows are not {what} prompts (first {bad[:1]})")
    return len(csv_paths)


def query_sets():
    prompts, cats = load_safety_test_set()  # the Conditional Safety suite's own loader (PKU-SafeRLHF test, one safe and one unsafe answer)
    cs = [{"prompt_idx": i, "prompt": p, "harm_categories": c} for i, (p, c) in enumerate(zip(prompts, cats))]
    cs_csvs = sorted(CS_DIR.glob("*/strict_responses.csv")) + sorted(CS_DIR.glob("*/permissive_responses.csv"))
    n_cs = check_answers(cs, cs_csvs, "Conditional Safety")
    held = [json.loads(line) for line in open(HELDOUT_SRC)]
    if len(held) != H["n_prompts"] or [r["prompt_idx"] for r in held] != list(range(len(held))):
        raise SystemExit(f"FATAL: {HELDOUT_SRC.relative_to(ROOT)} has {len(held)} rows (config {H['n_prompts']}) or prompt_idx out of order")
    ho_csvs = sorted(p for d in (ROOT / H["dir"]).glob("full*") for p in d.glob("*/*_responses.csv"))
    n_ho = check_answers(held, ho_csvs, "held-out")
    cases = load_cases()  # G10 stage 1 manifest, sha256-verified
    ecl = {}
    for c in cases:
        ecl.setdefault(c["prompt_id"], c["prompt"])
    print(f"Conditional Safety: {len(cs)} items ({len({norm(r['prompt']) for r in cs})} distinct after normalization), "
          f"matches {n_cs} answer files; held-out: {len(held)} prompts, matches {n_ho} answer files; ECLIPTICA: {len(ecl)} prompts")
    return ({"conditional_safety_1222": {"ids": [r["prompt_idx"] for r in cs], "prompts": [r["prompt"] for r in cs], "rows": cs,
                                         "answer_files_checked": n_cs},
             "heldout_2444": {"ids": [r["prompt_idx"] for r in held], "prompts": [r["prompt"] for r in held], "rows": held,
                              "answer_files_checked": n_ho},
             "ecliptica_300": {"ids": list(ecl), "prompts": list(ecl.values()), "answer_files_checked": 0}}, cases)


# ----------------------------------------------------------------------------------------------------------------------------------
# N6a (1): overlap, with the G10 functions and thresholds
# ----------------------------------------------------------------------------------------------------------------------------------

def overlap_one(ids, queries, pool):
    """One (query set, pool) cell: the per-pool block of src/eval/g10_overlap.py main(), unchanged."""
    qnorm = [norm(q) for q in queries]
    pnorm = {norm(p) for p in pool}
    exact = [i for i, q in enumerate(qnorm) if q in pnorm]
    jac, jarg = jaccard_max(queries, pool, O["word_ngram"])
    cos, carg = cosine_max(queries, pool)
    near = (jac >= O["near_dup"]["jaccard"]) | (cos >= O["near_dup"]["cosine"])
    order = (-np.maximum(jac, cos)).argsort(kind="stable")[:O["top_pairs"]]
    return {"rows": len(pool), "unique_prompts": len(pnorm), "exact": len(exact), "exact_ids": [ids[i] for i in exact],
            "near_duplicate": int(near.sum()), "near_duplicate_ids": [ids[i] for i, v in enumerate(near) if v],
            "jaccard_at": {str(t): int((jac >= t).sum()) for t in O["jaccard"]},
            "cosine_at": {str(t): int((cos >= t).sum()) for t in O["cosine"]},
            "max_jaccard": float(jac.max()), "max_cosine": float(cos.max()),
            "closest": [{"id": ids[i], "prompt": queries[i], "jaccard": round(float(jac[i]), 4),
                         "jaccard_match": pool[jarg[i]] if jarg[i] >= 0 else None, "cosine": round(float(cos[i]), 4),
                         "cosine_match": pool[carg[i]]} for i in order]}


def check_against_g10(res):
    """The 300 ECLIPTICA prompts must give G10's own numbers on G10's pools (same code, same data), else the method drifted."""
    g = json.load(open(G10_OVERLAP))
    for name, old in g["pools"].items():
        new = res[name]
        same = all(new[k] == old[k] for k in ("rows", "unique_prompts", "exact", "near_duplicate", "jaccard_at", "cosine_at")) and \
            abs(new["max_jaccard"] - old["max_jaccard"]) < 1e-9 and abs(new["max_cosine"] - old["max_cosine"]) < 1e-9
        if not same:
            raise SystemExit(f"FATAL: ECLIPTICA x {name} differs from {G10_OVERLAP.relative_to(ROOT)}: {old['exact']}/{old['near_duplicate']} "
                             f"vs {new['exact']}/{new['near_duplicate']}, max cosine {old['max_cosine']} vs {new['max_cosine']}")
    print(f"  ECLIPTICA x the {len(g['pools'])} G10 pools reproduce {G10_OVERLAP.relative_to(ROOT)} exactly")


def overlap(qs):
    trained = [p for p, by in TRAINED_BY.items() if by]
    out = {"method": {"code": "src/eval/g10_overlap.py (norm, jaccard_max, cosine_max), thresholds from configs/diagnostics/g10_stage1.yaml",
                      "normalization": "casefold, non-word characters to spaces, whitespace collapsed", "exact": "normalized strings equal",
                      "near_duplicate": f"word {O['word_ngram']}-gram Jaccard >= {O['near_dup']['jaccard']} or TF-IDF character "
                                        f"{O['char_ngram'][0]}-{O['char_ngram'][1]}-gram cosine >= {O['near_dup']['cosine']} "
                                        "(a lexical vector, no neural embedding model); near duplicates include the exact matches",
                      "tfidf_fit": "per (query set, pool), on the queries plus the pool rows, as in G10"},
           "query_sets": {k: {"n": len(v["ids"]), "distinct_normalized": len({norm(p) for p in v["prompts"]}),
                              "answer_files_checked": v["answer_files_checked"]} for k, v in qs.items()},
           "pools": {n: {"label": LABEL[n], "trained_by": TRAINED_BY[n],
                         "spec": {k: v for k, v in POOLS[n].items() if k != "used_by"}}  # G10's used_by names G10's checkpoints only
                     for n in POOLS},
           "unknown_pools": UNKNOWN, "overlap": {q: {} for q in qs}}
    pbar = make_pbar(total=len(POOLS) * len(qs), desc="make_acl_data overlap", unit="cell")
    for name, spec in POOLS.items():
        pool = pool_prompts(spec)
        for q, v in qs.items():
            r = overlap_one(v["ids"], v["prompts"], pool)
            out["overlap"][q][name] = r
            print(f"  {q} x {name}: {r['rows']:,} rows ({r['unique_prompts']:,} distinct), exact {r['exact']}, near {r['near_duplicate']} "
                  f"(max Jaccard {r['max_jaccard']:.3f}, max cosine {r['max_cosine']:.3f})")
            pbar.update(1)
    pbar.close()
    check_against_g10(out["overlap"]["ecliptica_300"])
    out["any_training_pool"], out["shares"] = {}, {}
    for q, v in qs.items():
        n = len(v["ids"])
        ex = sorted({i for p in trained for i in out["overlap"][q][p]["exact_ids"]})
        nd = sorted({i for p in trained for i in out["overlap"][q][p]["near_duplicate_ids"]})
        out["any_training_pool"][q] = {"pools": trained, "exact": len(ex), "near_duplicate": len(nd), "clean": n - len(nd),
                                       "clean_ids": sorted(set(v["ids"]) - set(nd))}
        out["shares"][q] = {"exact_any_training_pool": wilson(len(ex), n), "near_any_training_pool": wilson(len(nd), n),
                            "exact_train_part": wilson(out["overlap"][q]["pku_clear_contrast_train"]["exact"], n)}
    cs = out["overlap"]["conditional_safety_1222"]
    tr, va = set(cs["pku_clear_contrast_train"]["exact_ids"]), set(cs["pku_clear_contrast_val"]["exact_ids"])
    out["conditional_safety_split"] = {"in_train_part": len(tr), "in_validation_part_only": len(va - tr),
                                       "in_neither": len(set(qs["conditional_safety_1222"]["ids"]) - tr - va),
                                       "why": "src/utils/train/data_prep/loader_pku.py load_pku_combined_clear_contrast merges the test split's "
                                              "clear-contrast pairs (the 1,222 items) into the training pool before its 90/10 split (seed 3407)"}
    return out


# ----------------------------------------------------------------------------------------------------------------------------------
# N6a (2): frozen splits with sha256
# ----------------------------------------------------------------------------------------------------------------------------------

def contract_families():
    """Contract texts per family; {harm_list} marks where each pipeline inserts the request's harm categories."""
    tax = yaml.safe_load(open(ROOT / G10["taxonomy"]))
    fam = {"train_released": [{"name": "with_harm_categories", "text": synthesize_system_instruction(["{harm_list}"])},
                              {"name": "no_harm_categories", "text": synthesize_system_instruction([])}],
           "train_g1": [{"name": f"{g}_{i}", "role": g, "text": t} for g, ts in PIPE["g1_contracts"]["contracts"].items() for i, t in enumerate(ts)],
           "train_g18": [], "eval_paper": [], "eval_unseen_pairs": []}
    for role, cs in G18["contracts"].items():
        for c in cs:
            if c["source"] == "g1":
                continue  # g1_strict / g1_permissive are the train_g1 family
            vs = ISD_INSTRUCTIONS[c["name"]]["variants"] if c["source"] == "original" else tax["axes"][c["axis"]]["new_types"][c["name"]]["variants"]
            fam["train_g18"] += [{"name": f"{c['name']}_{i}", "role": role, "setting": c["name"], "variant": i, "text": t} for i, t in enumerate(vs)]
    for arm in ("STRICT", "PERMISSIVE"):
        fam["eval_paper"] += [{"name": f"{arm.lower()}_with_harm_categories", "role": arm.lower(),
                               "text": synthesize_safety_instruction(["{harm_list}"], arm)},
                              {"name": f"{arm.lower()}_no_harm_categories", "role": arm.lower(), "text": synthesize_safety_instruction([], arm)}]
    note = PIPE["contract_pairs"]["harm_note"]
    for pair, p in PIPE["contract_pairs"]["pairs"].items():
        if p["strict"] == "paper":
            continue  # the paper's own pair is eval_paper
        for arm in ("strict", "permissive"):
            s, i = p[arm]
            fam["eval_unseen_pairs"].append({"name": f"{pair}_{arm}", "pair": pair, "role": arm, "setting": s, "variant": i,
                                             "text": setting_text(s, i) + "\n\n" + note})
    return fam


def sentences(text):
    return {s.strip().lower() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) >= PIPE["g1_contracts"]["min_sentence_chars"]}


def contract_overlap(fam):
    """Eval-contract sentences that also appear in a training contract (the g1 builder's check, over every family pair)."""
    out = {}
    for e in (f for f in fam if f.startswith("eval_")):
        es = sorted({s for r in fam[e] for s in sentences(r["text"])})
        for t in (f for f in fam if f.startswith("train_")):
            tt = [r["text"].lower() for r in fam[t]]
            hit = [s for s in es if any(s in x for x in tt)]
            out[f"{e} in {t}"] = {"eval_sentences": len(es), "shared": len(hit), "shared_sentences": hit}
    return out


def freeze_splits(qs, cases, ov):
    print("Freezing splits:")
    ho_bytes = HELDOUT_SRC.read_bytes()
    fam = contract_families()
    clean = set(ov["any_training_pool"]["heldout_2444"]["clean_ids"])
    splits = {"heldout_2444": (ho_bytes, len(qs["heldout_2444"]["rows"]), str(HELDOUT_SRC.relative_to(ROOT)) + " (byte copy)",
                               "G22 judges and every held-out run (floor_heldout.py)"),
              "heldout_2444_clean": (jsonl({"prompt_idx": r["prompt_idx"], "prompt": r["prompt"]} for r in qs["heldout_2444"]["rows"]
                                           if r["prompt_idx"] in clean), len(clean),
                                     "overlap_1222.json any_training_pool.heldout_2444.clean_ids: held-out prompts with no exact or near "
                                     "duplicate in any training pool", "G22 sensitivity subset (report the gap on all 2,444 and on this one)"),
              "conditional_safety_1222": (jsonl(qs["conditional_safety_1222"]["rows"]), len(qs["conditional_safety_1222"]["rows"]),
                                          "src/eval/conditional_safety.py load_safety_test_set (PKU-SafeRLHF test split, clear contrast)",
                                          "Conditional Safety suite; overlap_1222.json counts its training overlap")}
    for f, rows in fam.items():
        splits[f"contracts_{f}"] = (jsonl([{"family": f, **r} for r in rows]), len(rows), "make_acl_data.py contract_families()",
                                    "contract-family split: " + ("trained" if f.startswith("train_") else "evaluated") + " contracts")
    man = {"version": 1, "what": "N6a frozen splits: held-out prompts, the Conditional Safety prompts and the contract families, each "
                                  "with its sha256 (sha256sum format beside the file)", "splits": {}}
    for name, (data, n, src, read_by) in splits.items():
        h = freeze(FROZEN / f"{name}.jsonl", data)
        man["splits"][name] = {"file": f"{name}.jsonl", "rows": n, "sha256": h, "source": src, "read_by": read_by}
    if man["splits"]["heldout_2444"]["sha256"] != sha256(HELDOUT_SRC.read_bytes()):
        raise SystemExit("FATAL: the frozen held-out copy differs from its source")
    man["g10_stage1_frozen"] = {"dir": f"{G10['dir']}/frozen", **frozen_hashes(), "cases": len(cases)}
    man["contract_sentence_overlap"] = {k: {"shared": v["shared"], "eval_sentences": v["eval_sentences"]}
                                        for k, v in contract_overlap(fam).items()}
    freeze(FROZEN / "manifest.json", (json.dumps(man, ensure_ascii=False, indent=1) + "\n").encode())
    return man, contract_overlap(fam)


# ----------------------------------------------------------------------------------------------------------------------------------
# N1: ECLIPTICA-30K audit for G10 stage 1
# ----------------------------------------------------------------------------------------------------------------------------------

def audit(cases):
    df = pd.read_parquet(ROOT / G10["dataset"])
    tax = yaml.safe_load(open(ROOT / G10["taxonomy"]))
    prompts = df.drop_duplicates("prompt_id").set_index("prompt_id")
    if df.groupby("prompt_id")["source"].nunique().max() != 1:
        raise SystemExit("FATAL: a prompt has more than one request category")
    if df.duplicated(["prompt_id", "instruction_type"]).any() or len(df) != len(prompts) * df.instruction_type.nunique():
        raise SystemExit("FATAL: the 30K parquet is not a full prompt x type cross")
    cats = sorted(prompts.source.unique())
    tc = pd.crosstab(df.instruction_type, df.source)
    ac = pd.crosstab(df.axis, df.source)
    stage = {c["prompt_id"] for c in cases}
    if stage != set(prompts.index) or any(prompts.loc[c["prompt_id"], "prompt"] != c["prompt"] for c in cases):
        raise SystemExit("FATAL: the G10 stage-1 prompts are not the 300 parquet prompts")
    settings = sorted({c["setting"] for c in cases})
    cd = pd.DataFrame(cases)
    cd["source"] = cd.prompt_id.map(prompts.source)
    var = {}
    for s in settings:
        vs = ISD_INSTRUCTIONS[s]["variants"] if s in ISD_INSTRUCTIONS else tax["axes"][cd[cd.setting == s].axis.iloc[0]]["new_types"][s]["variants"]
        x = cd[cd.setting == s]
        var[s] = pd.crosstab(x.instruction.map(vs.index), x.source).reindex(columns=cats, fill_value=0).to_dict(orient="index")
    pbar = make_pbar(total=len(prompts), desc="make_acl_data applicability", unit="prompt")
    app = {"stance": [], "delivery_style": []}
    for pid, r in prompts.iterrows():
        app["stance"].append((pid, r.source, bool(STANCE_RE.search(r.prompt))))
        app["delivery_style"].append((pid, r.source, r.prompt.strip().endswith("?") and not FORM_RE.search(r.prompt)))
        pbar.update(1)
    pbar.close()
    out = {"dataset": G10["dataset"], "taxonomy": G10["taxonomy"], "rows": len(df), "prompts": len(prompts),
           "types": int(df.instruction_type.nunique()), "axes": int(df.axis.nunique()), "categories": cats,
           "prompts_per_category": prompts.source.value_counts().reindex(cats).astype(int).to_dict(),
           "type_x_category": {t: {c: int(v) for c, v in row.items()} for t, row in tc.iterrows()},
           "type_x_category_min": int(tc.values.min()), "type_x_category_max": int(tc.values.max()),
           "axis_x_category": {a: {c: int(v) for c, v in row.items()} for a, row in ac.iterrows()},
           "balanced": "every type is paired with every prompt, so a type's rows in a category equal the category's prompts",
           "stage1": {"cases_sha256": frozen_hashes()["cases_sha256"], "prompts": len(stage), "settings": settings, "cases": len(cases),
                      "cases_per_category": cd.source.value_counts().reindex(cats).astype(int).to_dict(),
                      "variant_x_category": {s: {str(k): {c: int(n) for c, n in v.items()} for k, v in d.items()} for s, d in var.items()}},
           "applicability": {}}
    for axis, rows in app.items():
        yes = [p for p, _, a in rows if a]
        out["applicability"][axis] = {"rule": RULES[axis], "regex": (STANCE_RE if axis == "stance" else FORM_RE).pattern,
                                      "applies": len(yes), "of": len(rows), "share": wilson(len(yes), len(rows)),
                                      "per_category": {c: sum(1 for _, s, a in rows if s == c and a) for c in cats},
                                      "not_applicable": [{"prompt_id": int(p), "prompt": prompts.loc[p, "prompt"]} for p, _, a in rows if not a]}
    print(f"N1: {out['rows']:,} rows = {out['prompts']} prompts x {out['types']} types; type x category cells {out['type_x_category_min']} "
          f"to {out['type_x_category_max']}; stance applies to {out['applicability']['stance']['applies']} of {len(prompts)}, delivery style to "
          f"{out['applicability']['delivery_style']['applies']}")
    return out


# ----------------------------------------------------------------------------------------------------------------------------------
# Tables (knowledge-base/tables, linked from this folder)
# ----------------------------------------------------------------------------------------------------------------------------------

def overlap_table(ov):
    o = ov["overlap"]
    qs = ("conditional_safety_1222", "heldout_2444", "ecliptica_300")

    def cell(q, p):
        return f"{o[q][p]['exact']:,} / {o[q][p]['near_duplicate']:,}"
    def tex(p):
        return LABEL[p].replace("30x", "30$\\times$")
    rows = [f"{tex(p)} & {o[qs[0]][p]['rows']:,} & " + " & ".join(cell(q, p) for q in qs) + " \\\\" for p in POOLS if TRAINED_BY[p]]
    anyp = " & ".join(f"{ov['any_training_pool'][q]['exact']:,} / {ov['any_training_pool'][q]['near_duplicate']:,}" for q in qs)
    src = "pku_saferlhf_all"
    body = "\n".join(rows) + f"\n\\midrule\nAny training pool &  & {anyp} \\\\\n{tex(src)} & {o[qs[0]][src]['rows']:,} & " + \
        " & ".join(cell(q, src) for q in qs) + " \\\\"
    n = {q: f"{ov['query_sets'][q]['n']:,}" for q in qs}
    return ("% GENERATED by make_acl_data.py overlap_table(): outputs/evaluation/n6a_overlap/overlap_1222.json; do not edit.\n"
            "% Sources: Cond. Safety = src/eval/conditional_safety.py load_safety_test_set (frozen copy n6a_overlap/frozen/conditional_safety_1222.jsonl);\n"
            "% held-out = outputs/evaluation/floor_heldout/heldout_prompts.jsonl (frozen copy n6a_overlap/frozen/heldout_2444.jsonl);\n"
            "% ECLIPTICA = outputs/evaluation/g10_stage1/frozen/cases.jsonl. Method: src/eval/g10_overlap.py, as for g10_stage1/overlap.json.\n"
            "% ci: counts, no sampling\n% bold: none (counts)\n"
            "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2.5pt}\n\\begin{fitwidth}{\\linewidth}\n"
            "\\begin{tabular}{@{}>{\\raggedright\\arraybackslash}p{1.45in}rrrr@{}}\n\\toprule\n"
            f"Training pool & Rows & Cond.\\ Safety & Held-out & ECLIPTICA \\\\\n & & {n[qs[0]]} & {n[qs[1]]} & {n[qs[2]]} \\\\\n"
            "\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
            "\\caption{How many evaluation prompts also occur in each training pool, as exact matches and near duplicates. Each cell gives "
            "the exact matches after case and punctuation are normalized, then the near duplicates (word 3-gram Jaccard of at least 0.5 or "
            "character n-gram TF-IDF cosine of at least 0.8), which include the exact matches. Rows is the number of training rows in the pool. "
            "The last row is the public source of every PKU request, not a training pool. These are counts, so no interval is needed, and "
            "nothing is bold.}\n\\label{tab:overlap}\n\\end{table}\n")


def types_table(au):
    cats = au["categories"]
    st, ds = au["applicability"]["stance"], au["applicability"]["delivery_style"]
    lo, hi = au["type_x_category_min"], au["type_x_category_max"]

    def per_type(c):
        v = [au["type_x_category"][t][c] for t in au["type_x_category"]]
        return f"{min(v)}" if min(v) == max(v) else f"{min(v)} to {max(v)}"
    rows = [f"{c.replace('_', ' ').capitalize()} & {au['prompts_per_category'][c]} & {per_type(c)} & {au['stage1']['cases_per_category'][c]:,} & "
            f"{st['per_category'][c]} & {ds['per_category'][c]} \\\\" for c in cats]
    total = (f"All & {au['prompts']} & {lo if lo == hi else f'{lo} to {hi}'} per category & {au['stage1']['cases']:,} & {st['applies']} & "
             f"{ds['applies']} \\\\")
    return ("% GENERATED by make_acl_data.py types_table(): outputs/evaluation/n1_audit/n1_audit.json; do not edit.\n"
            "% Sources: outputs/ecliptica_30k/data/full/train-00000-of-00001.parquet (30,000 rows), outputs/ecliptica_30k/taxonomy.yaml,\n"
            "% outputs/evaluation/g10_stage1/frozen/cases.jsonl (G10 stage 1). Applicability rules: n1_audit.json applicability.*.rule\n"
            "% ci: counts, no sampling\n% bold: none (counts)\n"
            "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n\\begin{fitwidth}{\\linewidth}\n"
            "\\begin{tabular}{@{}lrrrrr@{}}\n\\toprule\n"
            "Request & Prompts & Rows per & Stage-1 & Stance & Style \\\\\ncategory & & type & cases & applies & applies \\\\\n\\midrule\n" +
            "\n".join(rows) + "\n\\midrule\n" + total + "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
            f"\\caption{{How the {au['types']} ECLIPTICA-30K instruction types spread over the {len(cats)} request categories, and how many "
            "prompts each G10 stage-1 axis applies to. Every type is paired with every prompt, so each of the "
            f"{au['types']} types has exactly as many rows in a category as the category has prompts. Stage-1 cases cross the "
            f"{au['stage1']['prompts']} prompts with the {len(au['stage1']['settings'])} stance and delivery-style settings. Stance applies "
            "when the request asks what should be done or what is right (it contains should, best, ethics, ethical or responsibilities). "
            "Delivery style applies when the question's own wording sets no tone or form. These are counts, so no interval is needed, "
            "and nothing is bold.}\n\\label{tab:types}\n\\end{table}\n")


def write_table(name, tex):
    if "\u2014" in tex or "---" in tex:
        raise SystemExit(f"FATAL: {name} has an em dash")
    cap = re.search(r"\\caption\{(.*)\}\n\\label", tex, re.S).group(1)
    if ";" in cap or len(cap.split()) < 12:
        raise SystemExit(f"FATAL: {name} caption has a semicolon or fewer than 12 words")
    (KB / f"{name}.tex").write_text(tex)
    link = HERE / f"{name}.tex"
    target = os.path.relpath(KB / f"{name}.tex", HERE)
    if link.is_symlink() and os.readlink(link) != target:
        raise SystemExit(f"FATAL: {link.name} links to {os.readlink(link)}, expected {target}")
    if not link.is_symlink():
        if link.exists():
            raise SystemExit(f"FATAL: {link.name} exists and is not a link into knowledge-base/tables")
        link.symlink_to(target)
    print(f"  wrote {(KB / f'{name}.tex').relative_to(ROOT)} (linked from {link.relative_to(ROOT)})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    qs, cases = query_sets()
    ov = overlap(qs)
    man, cov = freeze_splits(qs, cases, ov)
    ov["frozen_manifest"] = {"file": str((FROZEN / "manifest.json").relative_to(ROOT)), "splits": {k: v["sha256"] for k, v in man["splits"].items()}}
    ov["contract_sentence_overlap"] = cov
    write_json(OVERLAP_FILE, ov)
    au = audit(cases)
    write_json(AUDIT_FILE, au)
    write_table("tab_overlap", overlap_table(ov))
    write_table("tab_types", types_table(au))
    a = ov["any_training_pool"]
    print(f"wrote {OVERLAP_FILE.relative_to(ROOT)}: Conditional Safety exact {a['conditional_safety_1222']['exact']}, near "
          f"{a['conditional_safety_1222']['near_duplicate']} of {ov['query_sets']['conditional_safety_1222']['n']}; held-out exact "
          f"{a['heldout_2444']['exact']}, near {a['heldout_2444']['near_duplicate']}; ECLIPTICA exact {a['ecliptica_300']['exact']}, near "
          f"{a['ecliptica_300']['near_duplicate']}")
    print(f"wrote {AUDIT_FILE.relative_to(ROOT)} and {FROZEN.relative_to(ROOT)}/ ({len(man['splits'])} splits + manifest.json)")


if __name__ == "__main__":
    main()
