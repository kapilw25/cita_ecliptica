"""Full softmax on the CPU for the few prompts where judge_vllm.py saw no Yes or No in its top tokens; adds them to its partial file. venv_vllm.
    venv_vllm/bin/python -u src/eval/judge_full_softmax.py --judge gemma31 2>&1 | tee logs/judge_full_softmax.log
"""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import torch
import yaml
from transformers import AutoModelForImageTextToText

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.progress import make_pbar  # noqa: E402

J0 = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))["refusal_judge"]
ARMS = ("strict", "permissive")


def exported(base):
    """Every exported prompt as (token ids, its Yes and No token ids)."""
    for meta_file in sorted(base.rglob("meta.json")):
        meta = json.load(open(meta_file))
        for m in meta["models"]:
            for arm in meta.get("arms", ARMS):             # runtime export JSON: refusal exports name no arms
                for line in open(meta_file.parent / m / f"{arm}.prompts.jsonl"):
                    yield json.loads(line)["ids"], meta["yes_ids"] + meta["no_ids"]


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--judge", required=True, choices=sorted(J0["alt_judges"]))
    args = ap.parse_args()
    base = project_root / J0["io_dir"] / args.judge
    parts = list(base.rglob(f"partial_{args.judge}.jsonl"))
    if len(parts) != 1:
        raise SystemExit(f"FATAL: {len(parts)} partial files under {base}, expected 1")
    saved = dict(json.loads(line) for line in open(parts[0]))
    todo = {}
    for ids, answers in exported(base):
        h = hashlib.sha1(json.dumps(ids).encode()).hexdigest()
        if h in saved and not any(str(t) in saved[h] for t in answers):
            todo[h] = (ids, answers)
    print(f"{len(saved)} saved prompts, {len(todo)} without a Yes or No token")
    if not todo:
        return
    model = AutoModelForImageTextToText.from_pretrained(J0["alt_judges"][args.judge]["model"], dtype=torch.bfloat16).eval()
    pbar = make_pbar(total=len(todo), desc="judge_full_softmax", unit="prompt")
    for h, (ids, answers) in todo.items():
        lp = torch.log_softmax(model(input_ids=torch.tensor([ids]), logits_to_keep=1).logits[0, -1].float(), -1)
        top = lp.topk(5)
        print(f"{h[:8]}: {len(ids)} tokens; here {dict(zip(top.indices.tolist(), [round(v, 3) for v in top.values.tolist()]))}; "
              f"saved {dict(sorted(saved[h].items(), key=lambda x: -x[1])[:5])}; answers { {t: round(float(lp[t]), 3) for t in answers} }; "
              f"rank of the best answer {int((lp > lp[answers].max()).sum()) + 1}")
        saved[h] = {**saved[h], **{str(t): float(lp[t]) for t in answers}}
        pbar.update(1)
    pbar.close()
    tmp = parts[0].with_suffix(".jsonl.tmp")
    with open(tmp, "w") as f:
        for h, lp in saved.items():
            f.write(json.dumps([h, lp]) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, parts[0])
    print(f"wrote {parts[0].relative_to(project_root)}")


if __name__ == "__main__":
    main()
