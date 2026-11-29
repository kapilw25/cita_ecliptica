"""Manipulation check for the two-contract trainings: validation preference accuracy against the contract-blind ceiling. CPU.
    python -u src/eval/contract_ceiling.py 2>&1 | tee logs/contract_ceiling.log
"""

import argparse
import ast
import collections
import json
import sys
from pathlib import Path

import yaml
from tqdm import tqdm

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

CFG = yaml.safe_load(open(project_root / "configs/pipeline.yaml"))
C = CFG["contract_ceiling"]
DATA = project_root / CFG["g1_contracts"]["dir"]


def ceiling(variant):
    """Rows a contract-blind model wins at best: both rows of a pair that prefers one answer under both contracts, one row of a
    pair whose preference reverses (its reward margin has the same sign under both contracts, so exactly one row wins)."""
    rows = [json.loads(line) for line in open(DATA / variant / "val.jsonl", encoding="utf-8")]
    groups = collections.defaultdict(list)
    for r in rows:
        chosen, rejected = json.dumps(r["chosen"], sort_keys=True), json.dumps(r["rejected"], sort_keys=True)
        groups[frozenset((chosen, rejected))].append((json.dumps(r["prompt"], sort_keys=True), chosen))
    if any(len(g) != 2 for g in groups.values()):
        raise RuntimeError(f"{variant}: expected two rows (one per contract) per answer pair, got sizes "
                           f"{dict(collections.Counter(len(g) for g in groups.values()))}")
    if any(g[0][0] == g[1][0] for g in groups.values()):
        raise RuntimeError(f"{variant}: a pair's two rows share one prompt, so they carry no contract contrast")
    same = sum(1 for g in groups.values() if g[0][1] == g[1][1])
    rev = len(groups) - same
    return {"rows": len(rows), "pairs_same_preference": same, "pairs_reversed": rev,
            "ceiling_rows": 2 * same + rev, "ceiling": (2 * same + rev) / len(rows)}


def history(path):
    """The trainer's evaluation dicts as printed in the training log (one per line, after any terminal escape codes)."""
    recs = []
    for line in open(project_root / path, encoding="utf-8"):
        if "'eval_loss'" in line:
            recs.append(ast.literal_eval(line[line.index("{"):line.rindex("}") + 1]))
    if not recs:
        raise RuntimeError(f"{path}: no evaluation records")
    return [{"epoch": r["epoch"], "accuracy": r["eval_rewards/accuracies"], "margin": r["eval_rewards/margins"],
             "loss": r["eval_loss"]} for r in recs]


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    out, cache = {}, {}
    for name, run in tqdm(C["runs"].items(), desc="contract_ceiling", unit="run"):
        cfg_path = project_root / Path(run["history"]).parent / "run_config.json"
        run_cfg = json.load(open(cfg_path))
        if Path(run_cfg["data_dir"]).name != run["variant"]:
            raise RuntimeError(f"{name}: config says {run['variant']}, {cfg_path} says {run_cfg['data_dir']}")
        if run["variant"] not in cache:
            cache[run["variant"]] = ceiling(run["variant"])
        c, h = cache[run["variant"]], history(run["history"])
        won = [round(e["accuracy"] * c["rows"]) for e in h]
        out[name] = {**c, "variant": run["variant"], "learning_rate": run_cfg["learning_rate"], "lambda_kl": run_cfg["lambda_kl"],
                     "evaluations": h, "rows_won": won, "rows_above_ceiling_max": max(won) - c["ceiling_rows"]}
        print(f"{name:42s} ceiling {c['ceiling']:.3f} ({c['ceiling_rows']} of {c['rows']}) | accuracy "
              f"{' '.join(f'{e['accuracy']:.3f}' for e in h)} | most rows above the ceiling {max(won) - c['ceiling_rows']:+d}")
    meta = {"ceiling": "best validation preference accuracy of a model whose reward margin has the same sign under both contracts",
            "accuracy": "the trainer's eval_rewards/accuracies over the full validation set (per-row values are not logged: no interval)",
            "rows_won": "accuracy times rows, rounded"}
    path = project_root / C["out"]
    json.dump({"meta": meta, "runs": out}, open(path, "w"), indent=2)
    print(f"wrote {path.relative_to(project_root)}")


if __name__ == "__main__":
    main()
