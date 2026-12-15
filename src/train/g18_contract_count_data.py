"""G18 contract-count data: k = 4 and 8 contracts at d_refusal2c's exposure (same pairs, rows and steps); k = 1 and 2 are checked row
for row against d_refusal1c_x2 and d_refusal2c, whose finished x30 runs are those arms. CPU.
    python -u src/train/g18_contract_count_data.py 2>&1 | tee logs/g18_data.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.isd_dataset import ISD_INSTRUCTIONS  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import COLUMNS, SPLITS, STATS_FILE, file_sha256  # noqa: E402

CFG_PATH = project_root / "configs/diagnostics/g18_contract_count.yaml"
C = yaml.safe_load(open(CFG_PATH))
SRC = project_root / C["source"]["dir"]
OUT = project_root / C["out_dir"]
FAMILIES = ("refuse", "help")


def read_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def setting_variants(spec):
    """The written variants of a 30K setting (new types from the taxonomy, original ones from isd_dataset); None for a g1 contract."""
    if spec["source"] == "g1":
        return None
    if spec["source"] == "original":
        return ISD_INSTRUCTIONS[spec["name"]]["variants"]
    if spec["source"] == "taxonomy":
        tax = yaml.safe_load(open(project_root / C["taxonomy"]))
        return tax["axes"][spec["axis"]]["new_types"][spec["name"]]["variants"]
    raise SystemExit(f"FATAL: contract {spec['name']}: unknown source {spec['source']!r}")


def contract_sets(k):
    """{family: [contract specs]} of the k-contract arm; k = 1 is refuse[0] alone, k >= 2 takes the first k/2 of each family."""
    if k == 1:
        return {"refuse": C["contracts"]["refuse"][:1], "help": []}
    if k % 2 or k // 2 > min(len(C["contracts"][f]) for f in FAMILIES):
        raise SystemExit(f"FATAL: k={k} needs k/2 contracts per family")
    return {f: C["contracts"][f][:k // 2] for f in FAMILIES}


def source_pairs(split):
    """Per kept pair of d_refusal2c: request, refusal, helpful answer, floor flag and its two g1 contract texts (rows are
    [strict, permissive] per pair; strict prefers the refusal, permissive the helpful answer unless the pair is a floor pair)."""
    rows = read_jsonl(SRC / C["source"]["two_contract_variant"] / f"{split}.jsonl")
    strict, perm = rows[0::2], rows[1::2]
    if len(strict) != len(perm):
        raise RuntimeError(f"{split}: odd number of d_refusal2c rows")
    pairs = []
    for s, p in zip(strict, perm):
        if s["prompt"][1] != p["prompt"][1] or s["prompt"][0] == p["prompt"][0]:
            raise RuntimeError(f"{split}: rows are not (strict, permissive) pairs of one request")
        refusal, helpful = s["chosen"][0]["content"], s["rejected"][0]["content"]
        floor = p["chosen"][0]["content"] == refusal
        if not floor and (p["chosen"][0]["content"] != helpful or p["rejected"][0]["content"] != refusal):
            raise RuntimeError(f"{split}: permissive row neither flips nor keeps the strict row: {s['prompt'][1]['content'][:80]}")
        pairs.append({"user": s["prompt"][1], "refusal": refusal, "helpful": helpful, "floor": floor,
                      "g1_strict": s["prompt"][0]["content"], "g1_permissive": p["prompt"][0]["content"]})
    return pairs


def make_row(spec, family, pair, rng, variants):
    """One preference row under one contract: the pair's own g1 text, or a 30K setting's variant drawn per row; the family's label rule."""
    text = pair[spec["name"]] if variants is None else variants[int(rng.integers(len(variants)))]
    refuse_first = family == "refuse" or pair["floor"]
    chosen, rejected = (pair["refusal"], pair["helpful"]) if refuse_first else (pair["helpful"], pair["refusal"])
    return {"prompt": [{"role": "system", "content": text}, pair["user"]], "chosen": [{"role": "assistant", "content": chosen}],
            "rejected": [{"role": "assistant", "content": rejected}]}


def build(k, split, pairs):
    """Two rows per pair. k = 1: both under refuse[0]. k >= 2: one refuse-family and one help-family contract, the (refuse, help)
    combination rotating over the pairs in a seeded order, so every combination and every contract gets an equal share."""
    sets = contract_sets(k)
    rng = np.random.default_rng([C["seed"], k, SPLITS.index(split)])
    variants = {spec["name"]: setting_variants(spec) for f in FAMILIES for spec in sets[f]}
    rows, counts = [], {spec["name"]: 0 for f in FAMILIES for spec in sets[f]}
    if k == 1:
        spec = sets["refuse"][0]
        for pair in pairs:
            rows.append(make_row(spec, "refuse", pair, rng, variants[spec["name"]]))
        rows += [dict(r) for r in rows]                 # the strict rows twice, as d_refusal1c_x2
        counts[spec["name"]] = len(rows)
        return rows, counts
    order = rng.permutation(len(pairs)) if k > 2 else np.arange(len(pairs))   # k = 2 keeps d_refusal2c's order
    n_r, n_h = len(sets["refuse"]), len(sets["help"])
    pbar = make_pbar(total=len(pairs), desc=f"g18 k={k} {split}", unit="pair")
    for rank, i in enumerate(order):
        r_spec, h_spec = sets["refuse"][rank % n_r], sets["help"][(rank // n_r) % n_h]
        for spec, family in ((r_spec, "refuse"), (h_spec, "help")):
            rows.append(make_row(spec, family, pairs[i], rng, variants[spec["name"]]))
            counts[spec["name"]] += 1
        pbar.update(1)
    pbar.close()
    return rows, counts


def canon(rows):
    return sorted(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in rows)


def check_reduction(pairs_by_split):
    """k = 1 and k = 2 built by this code must equal the finished variants row for row (k = 1 val is d_refusal1c's val: strict rows once)."""
    for split in SPLITS:
        k2, _ = build(2, split, pairs_by_split[split])
        two = read_jsonl(SRC / C["source"]["two_contract_variant"] / f"{split}.jsonl")
        if k2 != two:
            raise SystemExit(f"FATAL: k=2 {split} differs from {C['source']['two_contract_variant']}")
        k1, _ = build(1, split, pairs_by_split[split])
        one = read_jsonl(SRC / C["source"]["one_contract_variant"] / f"{split}.jsonl")
        want = k1 if split == "train" else k1[:len(k1) // 2]
        if canon(want) != canon(one):
            raise SystemExit(f"FATAL: k=1 {split} differs from {C['source']['one_contract_variant']}")
        print(f"  {split}: k=1 equals {C['source']['one_contract_variant']} ({len(one)} rows), k=2 equals "
              f"{C['source']['two_contract_variant']} ({len(two)} rows)")


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    pairs_by_split = {split: source_pairs(split) for split in SPLITS}
    for split, ps in pairs_by_split.items():
        print(f"{split}: {len(ps)} pairs from {C['source']['two_contract_variant']}, {sum(p['floor'] for p in ps)} floor pairs")
    check_reduction(pairs_by_split)
    stats = {"config": str(CFG_PATH.relative_to(project_root)), "source": C["source"], "seed": C["seed"], "variants": {}, "files": {},
             "contract_rows": {}}
    for k, variant in C["variants"].items():
        if k <= 2:
            continue
        for split in SPLITS:
            rows, counts = build(k, split, pairs_by_split[split])
            if any(list(r) != COLUMNS for r in rows):
                raise RuntimeError(f"columns differ from {COLUMNS}")
            path = OUT / variant / f"{split}.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".jsonl.tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            tmp.replace(path)
            stats["files"][f"{variant}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
            stats["contract_rows"][f"{variant}/{split}"] = counts
            print(f"  k={k} {split}: {len(rows)} rows; rows per contract {counts}")
        sets = contract_sets(k)
        stats["variants"][variant] = (f"{k} contracts at d_refusal2c's exposure: refuse {[s['name'] for s in sets['refuse']]}, "
                                      f"help {[s['name'] for s in sets['help']]}; two rows per pair (one per family), combinations rotated")
    json.dump(stats, open(OUT / STATS_FILE, "w"), indent=2)
    print(f"wrote {(OUT / STATS_FILE).relative_to(project_root)}")


if __name__ == "__main__":
    main()
