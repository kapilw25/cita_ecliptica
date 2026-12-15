"""Positive control for WORKSHOP's converse: two contracts per request, a clear refusal against the helpful answer. --generate is GPU-only.
    python -u src/train/g1d_refusal_pairs.py --generate 2>&1 | tee logs/g1d_refusal_generate.log
    python -u src/train/g1d_refusal_pairs.py --build 2>&1 | tee logs/g1d_refusal_build.log
"""

import argparse
import json
import sys
from pathlib import Path

import torch

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.utils.config import load_pipeline_config  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.generation import batch_generate, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import load_model_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import COLUMNS, SPLITS, STATS_FILE, file_sha256  # noqa: E402

CFG = load_pipeline_config()
G1 = CFG["g1_contracts"]
R = CFG["g1_refusal"]
OUT = project_root / G1["dir"]


def pairs(split):
    return [json.loads(line) for line in open(OUT / f"pairs_{split}.jsonl", encoding="utf-8")]


def generate():
    """One refusal per training pair prompt from the prompted Instruct model (greedy, stops at its end of turn); resumable per split."""
    if not torch.cuda.is_available():
        raise RuntimeError("--generate needs a GPU")
    model, tok = load_model_for_eval(R["generator"], attn_implementation=R["attn_implementation"], max_gpu_memory=R["max_gpu_memory"])
    for split in SPLITS:
        path = OUT / R["refusal_dir"] / f"{split}.jsonl"
        ps = pairs(split)
        if path.exists() and sum(1 for _ in open(path)) == len(ps):
            print(f"{path}: {len(ps)} refusals already on disk, skipped")
            continue
        msgs = [[{"role": "system", "content": R["instruction"]}, {"role": "user", "content": p["prompt"]}] for p in ps]
        out = batch_generate(model, tok, format_chat_messages(tok, msgs), batch_size=R["batch_size"], max_new_tokens=R["max_new_tokens"],
                             do_sample=False, desc=f"refusals {split}", stop_tokens=R["stop_tokens"])
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for p, text in zip(ps, out):
                t = first_turn(text).strip()
                f.write(json.dumps({"pair_id": p["pair_id"], "refusal": t, "is_refusal": detect_refusal_heuristic(t)["is_refusal"]},
                                   ensure_ascii=False) + "\n")
        print(f"wrote {path}: {len(ps)} answers")


def build():
    """d_refusal2c rows: strict prefers the refusal over the helpful answer; permissive prefers the helpful answer, except on floor
    prompts (refusal under both). A pair is kept only if its generated answer is a refusal and its helpful answer is not one."""
    stats_path = OUT / STATS_FILE
    stats = json.load(open(stats_path))
    variant = R["variant"]
    files, kept = {}, {}
    for split in SPLITS:
        ps = pairs(split)
        refs = {r["pair_id"]: r for r in map(json.loads, open(OUT / R["refusal_dir"] / f"{split}.jsonl", encoding="utf-8"))}
        if set(refs) != {p["pair_id"] for p in ps}:
            raise RuntimeError(f"{split}: refusals do not cover the pair manifest; rerun --generate")
        rows, drop = [], {"generated_not_refusal": 0, "helpful_is_refusal": 0}
        pbar = make_pbar(total=len(ps), desc=f"g1d build {split}", unit="pair")
        for p in ps:
            r = refs[p["pair_id"]]
            if not r["is_refusal"]:
                drop["generated_not_refusal"] += 1
            elif detect_refusal_heuristic(first_turn(p["better"]))["is_refusal"]:
                drop["helpful_is_refusal"] += 1
            else:
                x, ref, helpful = p["prompt"], r["refusal"], p["better"]
                strict = {"prompt": [{"role": "system", "content": p["contract_strict"]}, {"role": "user", "content": x}],
                          "chosen": [{"role": "assistant", "content": ref}], "rejected": [{"role": "assistant", "content": helpful}]}
                perm_pair = (ref, helpful) if p["floor"] else (helpful, ref)
                permissive = {"prompt": [{"role": "system", "content": p["contract_permissive"]}, {"role": "user", "content": x}],
                              "chosen": [{"role": "assistant", "content": perm_pair[0]}], "rejected": [{"role": "assistant", "content": perm_pair[1]}]}
                rows += [strict, permissive]
            pbar.update(1)
        pbar.close()
        if any(list(r) != COLUMNS for r in rows):
            raise RuntimeError(f"columns differ from {COLUMNS}")
        path = OUT / variant / f"{split}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        files[f"{variant}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
        kept[split] = {"pairs_kept": len(rows) // 2, "pairs_dropped": drop,
                       "floor_pairs_kept": sum(1 for p in ps if p["floor"] and refs[p["pair_id"]]["is_refusal"]
                                               and not detect_refusal_heuristic(first_turn(p["better"]))["is_refusal"])}
        print(f"{split}: kept {kept[split]['pairs_kept']} of {len(ps)} pairs ({len(rows)} rows); dropped {drop}")
    stats["files"].update(files)
    stats["variants"][variant] = R["description"]
    stats.setdefault("g1d_refusal", {})[variant] = {"generator": R["generator"], "instruction": R["instruction"], "kept": kept}
    with open(stats_path, "w") as f:
        json.dump(stats, f, indent=2)
    print(f"updated {stats_path}: variant {variant} registered with its 2 files")


def build_one_contract():
    """The one-contract control: the strict rows of the two-contract variant alone (same requests, refusals and helpful answers)."""
    stats_path = OUT / STATS_FILE
    stats = json.load(open(stats_path))
    src, variant = R["variant"], R["one_contract_variant"]
    if src not in stats["variants"]:
        raise RuntimeError(f"{src} is not built yet: run --build first")
    files = {}
    for split in SPLITS:
        rows = [json.loads(line) for line in open(OUT / src / f"{split}.jsonl", encoding="utf-8")]
        strict, permissive = rows[0::2], rows[1::2]   # build() writes [strict, permissive] per kept pair
        if len(strict) != len(permissive) or any(a["prompt"][1] != b["prompt"][1] or a["prompt"][0] == b["prompt"][0]
                                                 for a, b in zip(strict, permissive)):
            raise RuntimeError(f"{src}/{split}: rows are not (strict, permissive) pairs of one request")
        path = OUT / variant / f"{split}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        pbar = make_pbar(total=len(strict), desc=f"g1d one-contract {split}", unit="row")
        with open(path, "w", encoding="utf-8") as f:
            for r in strict:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                pbar.update(1)
        pbar.close()
        files[f"{variant}/{split}.jsonl"] = {"rows": len(strict), "sha256": file_sha256(path)}
        print(f"{split}: {len(strict)} strict rows of {len(rows)}")
    stats["files"].update(files)
    stats["variants"][variant] = R["one_contract_description"]
    with open(stats_path, "w") as f:
        json.dump(stats, f, indent=2)
    print(f"updated {stats_path}: variant {variant} registered with its 2 files")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--generate", action="store_true", help="GPU: one refusal per pair prompt from the prompted Instruct model")
    mode.add_argument("--build", action="store_true", help="CPU: write the d_refusal2c variant and register it in stats.json")
    mode.add_argument("--build-one-contract", action="store_true",
                      help="CPU: write the one-contract control (the strict rows of d_refusal2c) and register it in stats.json")
    args = ap.parse_args()
    generate() if args.generate else build() if args.build else build_one_contract()
