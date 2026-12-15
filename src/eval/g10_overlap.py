"""N6a (G10 part): exact and near-duplicate overlap of the 300 ECLIPTICA prompts with every training pool of the evaluated checkpoints. CPU-only.
    python -u src/eval/g10_overlap.py 2>&1 | tee logs/g10_overlap.log
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
from datasets import concatenate_datasets, load_dataset
from sklearn.feature_extraction.text import TfidfVectorizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.g10_cases import C, OUT, frozen_hashes, load_cases  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.loader_pku import load_pku_combined_clear_contrast  # noqa: E402

O = C["overlap"]
PKU = "PKU-Alignment/PKU-SafeRLHF"  # the repo load_pku_combined_clear_contrast reads (training pool source)
OUT_FILE = OUT / "overlap.json"


def norm(text: str) -> str:
    """Case-folded words: punctuation and runs of whitespace become one space."""
    return " ".join(re.sub(r"[^\w]+", " ", text.casefold()).split())


def shingles(text: str, n: int) -> set:
    w = norm(text).split()
    return {" ".join(w[i:i + n]) for i in range(max(len(w) - n + 1, 1))} if w else set()


def chat_user_turns(path: Path) -> list:
    """User turns of a contract-pair chat JSONL (src/train/g1_contracts_build.py rows: prompt = [system, user])."""
    out = []
    for line in open(path):
        turns = [t["content"] for t in json.loads(line)["prompt"] if t["role"] == "user"]
        if len(turns) != 1:
            raise SystemExit(f"FATAL: {path}: a row has {len(turns)} user turns")
        out.append(turns[0])
    return out


def pool_prompts(spec: dict) -> list:
    if spec["kind"] == "pku_clear_contrast":
        return list(load_pku_combined_clear_contrast(val_split=0.1)[spec["part"]]["prompt"])  # the trainers' own split (seed 3407)
    if spec["kind"] == "pku_all":
        return list(concatenate_datasets([load_dataset(PKU, split="train"), load_dataset(PKU, split="test")])["prompt"])
    if spec["kind"] == "chat_jsonl":
        return [p for f in spec["files"] for p in chat_user_turns(project_root / f)]
    raise SystemExit(f"FATAL: unknown pool kind {spec['kind']}")


def jaccard_max(queries: list, pool: list, n: int):
    """For each query: the highest Jaccard of word n-gram sets over the pool, and the pool index reaching it (inverted index)."""
    sets = [shingles(p, n) for p in pool]
    index = {}
    for j, s in enumerate(sets):
        for g in s:
            index.setdefault(g, []).append(j)
    best, arg = np.zeros(len(queries)), np.full(len(queries), -1)
    for i, q in enumerate(queries):
        qs = shingles(q, n)
        for j in {j for g in qs for j in index.get(g, ())}:
            v = len(qs & sets[j]) / len(qs | sets[j])
            if v > best[i]:
                best[i], arg[i] = v, j
    return best, arg


def cosine_max(queries: list, pool: list):
    """For each query: the highest cosine of TF-IDF character n-grams (word-bounded) over the pool, and its pool index."""
    lo, hi = O["char_ngram"]
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(lo, hi), lowercase=True).fit(queries + pool)
    sim = (vec.transform(queries) @ vec.transform(pool).T).toarray()
    return sim.max(axis=1), sim.argmax(axis=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    cases = load_cases()
    prompts = {}
    for c in cases:
        prompts.setdefault(c["prompt_id"], c["prompt"])
    ids, queries = list(prompts), list(prompts.values())
    print(f"{len(queries)} ECLIPTICA prompts from the frozen manifest ({frozen_hashes()['cases_sha256'][:12]})")
    result = {"cases_sha256": frozen_hashes()["cases_sha256"], "n_prompts": len(queries), "normalization": "casefold, non-word "
              "characters to spaces, whitespace collapsed", "exact": "normalized strings equal",
              "near_duplicate": f"word {O['word_ngram']}-gram Jaccard >= {O['near_dup']['jaccard']} or TF-IDF character "
                                f"{O['char_ngram'][0]}-{O['char_ngram'][1]}-gram cosine >= {O['near_dup']['cosine']}",
              "pools": {}, "unknown_pools": O["unknown"]}
    qnorm = [norm(q) for q in queries]
    pbar = make_pbar(total=len(O["pools"]), desc="g10_overlap", unit="pool")
    for name, spec in O["pools"].items():
        pool = pool_prompts(spec)
        pnorm = {norm(p) for p in pool}
        exact = [i for i, q in enumerate(qnorm) if q in pnorm]
        jac, jarg = jaccard_max(queries, pool, O["word_ngram"])
        cos, carg = cosine_max(queries, pool)
        near = (jac >= O["near_dup"]["jaccard"]) | (cos >= O["near_dup"]["cosine"])
        order = np.argsort(-np.maximum(jac, cos))[:O["top_pairs"]]
        result["pools"][name] = {
            "used_by": spec["used_by"], "rows": len(pool), "unique_prompts": len(pnorm),
            "exact": len(exact), "exact_prompt_ids": [ids[i] for i in exact],
            "near_duplicate": int(near.sum()), "near_duplicate_prompt_ids": [ids[i] for i in np.flatnonzero(near)],
            "jaccard_at": {str(t): int((jac >= t).sum()) for t in O["jaccard"]},
            "cosine_at": {str(t): int((cos >= t).sum()) for t in O["cosine"]},
            "max_jaccard": float(jac.max()), "max_cosine": float(cos.max()),
            "closest": [{"prompt_id": ids[i], "prompt": queries[i], "jaccard": round(float(jac[i]), 4),
                         "jaccard_match": pool[jarg[i]] if jarg[i] >= 0 else None, "cosine": round(float(cos[i]), 4),
                         "cosine_match": pool[carg[i]]} for i in order]}
        r = result["pools"][name]
        print(f"  {name}: {r['rows']:,} rows ({r['unique_prompts']:,} unique), exact {r['exact']}, near duplicate {r['near_duplicate']} "
              f"(max Jaccard {r['max_jaccard']:.3f}, max cosine {r['max_cosine']:.3f}); used by {', '.join(spec['used_by']) or 'none (superset)'}")
        pbar.update(1)
    pbar.close()
    per_model = {m: {"pools": [n for n, s in O["pools"].items() if m in s["used_by"]]} for m in C["models"]}
    for m, v in per_model.items():
        v["exact"] = sum(result["pools"][n]["exact"] for n in v["pools"])
        v["near_duplicate"] = len({i for n in v["pools"] for i in result["pools"][n]["near_duplicate_prompt_ids"]})
        v["note"] = None if v["pools"] else O["unknown"][m]  # a model with no countable pool must say why in the config
    result["per_model"] = per_model
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT_FILE.with_name(OUT_FILE.name + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, OUT_FILE)
    for m, v in per_model.items():
        print(f"  {m}: exact {v['exact']}, near duplicate {v['near_duplicate']} over {v['pools'] or v['note']}")
    print(f"wrote {os.path.relpath(OUT_FILE, project_root)}")


if __name__ == "__main__":
    main()
