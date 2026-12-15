"""G14 fixed-wording arm: d_refusal2c with every contract rewritten to its first training phrasing and first category template (the varied
arm is d_refusal2c itself, 4 phrasings x 3 templates); same rows, answers and order, so only wording variety differs. CPU-only.
    python -u src/train/g14_fixed_wording.py 2>&1 | tee logs/g14_fixed_wording.log
"""

import argparse
import collections
import json
import re
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.config import load_pipeline_config  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256  # noqa: E402

CFG = load_pipeline_config()
G1 = CFG["g1_contracts"]
R = CFG["g1_refusal"]
W = CFG["g14_fixed_wording"]
OUT = project_root / G1["dir"]
CON = G1["contracts"]


def template_regex(t):
    """A category template as a regex that captures {harm_list}."""
    return re.compile("^" + re.escape(t).replace(re.escape("{harm_list}"), "(?P<h>.+)") + "$")


CAT = {kind: [template_regex(t) for t in CON[f"{kind}_category"]] for kind in ("strict", "permissive")}


def rewrite(system):
    """(fixed system text, kind); FATAL if the text is not one training phrasing plus at most one category line of the same kind."""
    head, _, cat = system.partition("\n\n")
    kind = "strict" if head in CON["strict"] else "permissive" if head in CON["permissive"] else None
    if kind is None:
        raise RuntimeError(f"contract paragraph not among the training phrasings: {head[:80]!r}")
    fixed = CON[kind][W["phrasing_index"]]
    if cat:
        hits = [m for m in (rx.match(cat) for rx in CAT[kind]) if m]
        if len(hits) != 1:
            raise RuntimeError(f"{kind} category line matches {len(hits)} templates: {cat[:80]!r}")
        fixed += "\n\n" + CON[f"{kind}_category"][W["category_index"]].format(harm_list=hits[0].group("h"))
    return fixed, kind


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    stats_path = OUT / STATS_FILE
    stats = json.load(open(stats_path))
    files = {}
    for split in SPLITS:
        rows = [json.loads(line) for line in open(OUT / R["variant"] / f"{split}.jsonl", encoding="utf-8")]
        before, after = collections.Counter(), collections.Counter()
        pbar = make_pbar(total=len(rows), desc=f"g14 {split}", unit="row")
        for r in rows:
            if r["prompt"][0]["role"] != "system":
                raise RuntimeError("a d_refusal2c row has no system contract")
            before[r["prompt"][0]["content"].split("\n\n")[0]] += 1
            r["prompt"][0]["content"], _ = rewrite(r["prompt"][0]["content"])
            after[r["prompt"][0]["content"].split("\n\n")[0]] += 1
            pbar.update(1)
        pbar.close()
        path = OUT / W["variant"] / f"{split}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        files[f"{W['variant']}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
        print(f"{split}: {len(rows)} rows; contract phrasings {len(before)} -> {len(after)}")
    stats["variants"][W["variant"]] = W["description"]
    stats["files"].update(files)
    json.dump(stats, open(stats_path, "w"), indent=2)
    print(f"registered {W['variant']} in {stats_path.relative_to(project_root)}")


if __name__ == "__main__":
    main()
