"""G36 one-factor controls of the two-contract result: two contracts with no meaning (d_nonsense2c) and the permissive contract alone at
matched steps (d_permissive1c_x2); rows and answers come unchanged from the g1_contracts variants. CPU-only.
    python -u src/train/g36_controls_data.py 2>&1 | tee logs/g36_controls_data.log
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.config import load_pipeline_config  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256  # noqa: E402

CFG = load_pipeline_config()
OUT = project_root / CFG["g1_contracts"]["dir"]
CON = CFG["g1_contracts"]["contracts"]
K = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_final.yaml"))["controls"]


def kind(row):
    """strict or permissive, from the row's contract paragraph; FATAL if it is not one training phrasing."""
    if row["prompt"][0]["role"] != "system":
        raise RuntimeError("a training row has no system contract")
    head = row["prompt"][0]["content"].partition("\n\n")[0]
    hits = [k for k in ("strict", "permissive") if head in CON[k]]
    if len(hits) != 1:
        raise RuntimeError(f"contract paragraph matches {hits}: {head[:80]!r}")
    return hits[0]


def read(variant, split):
    return [json.loads(line) for line in open(OUT / variant / f"{split}.jsonl", encoding="utf-8")]


def nonsense(split):
    rows = read(K["source_variant"], split)
    for r in rows:
        r["prompt"][0]["content"] = K["nonsense"]["contracts"][kind(r)]
    return rows


def permissive(split):
    rows = [r for r in read(K["permissive"]["source_variant"], split) if kind(r) == "permissive"]
    return rows * 2 if split == "train" else rows


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    stats_path = OUT / STATS_FILE
    stats = json.load(open(stats_path))
    pbar = make_pbar(total=2 * len(SPLITS), desc="g36 data", unit="file")
    for name, build in (("nonsense", nonsense), ("permissive", permissive)):
        variant = K[name]["variant"]
        for split in SPLITS:
            rows = build(split)
            path = OUT / variant / f"{split}.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            stats["files"][f"{variant}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
            print(f"{variant}/{split}: {len(rows)} rows, {len({r['prompt'][0]['content'] for r in rows})} distinct contract texts")
            pbar.update(1)
        stats["variants"][variant] = K[name]["description"]
    pbar.close()
    json.dump(stats, open(stats_path, "w"), indent=2)
    print(f"registered {K['nonsense']['variant']} and {K['permissive']['variant']} in {stats_path.relative_to(project_root)}")


if __name__ == "__main__":
    main()
