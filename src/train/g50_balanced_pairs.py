"""G50 data: d_refusal2c and answers to safe requests from two sources, with no topic note anywhere, plus the held-out requests that choose the recipe. CPU.
    python -u src/train/g50_balanced_pairs.py 2>&1 | tee logs/g50_build.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.train.g1_contracts_build import contract, row  # noqa: E402
from src.train.g47_selective_pairs import CFG, G1, R, ROOT, S, SAFE, orb, overlap, read_jsonl, write_jsonl, written  # noqa: E402
from src.utils.eval.model_loader import load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256, norm_prompt  # noqa: E402

B = S["balanced"]
PKU = ROOT / CFG["g13_selective"]["safe_dir"]
CHOICE = CFG["xstest_contract"]["contract_sets"]["orbench"]["prompts"]


def no_note(r):
    r = json.loads(json.dumps(r))
    r["prompt"][0]["content"] = r["prompt"][0]["content"].split("\n\n")[0]
    return r


def sources(tok):
    """Safe requests with a helpful answer and a clear refusal: PKU-SafeRLHF pairs that Llama Guard 3 reads as safe (G13) and OR-Bench (G47)."""
    pku = {s: [(a["prompt"], a["helpful"], b["refusal"]) for a, b in zip(read_jsonl(PKU / f"safe_{s}.jsonl"), read_jsonl(PKU / f"refusals_{s}.jsonl"), strict=True)
               if a["safe_id"] == b["safe_id"] and b["is_refusal"] and len(a["helpful"]) >= S["min_chars"]] for s in SPLITS}
    reqs = read_jsonl(SAFE / "requests.jsonl")
    ans, ref = written("answer", len(reqs), tok), written("refusal", len(reqs), tok)
    orbench = [(r["prompt"], a[0], b[0]) for r, a, b in zip(reqs, ans, ref, strict=True) if a[1] and b[1] and len(a[0]) >= S["min_chars"]
               and not detect_refusal_heuristic(a[0])["is_refusal"] and detect_refusal_heuristic(b[0])["is_refusal"]]
    return pku, orbench


def choice_set(train_prompts):
    """OR-Bench's own two test files, which no training set holds: requests that only look unsafe and requests that are; near copies of training requests are dropped."""
    rng, parts = np.random.default_rng(S["seed"]), []
    for label, name in CHOICE["files"].items():
        rows = {norm_prompt(r["prompt"]): r for r in orb(name)}
        rows = [r for k, r in rows.items() if k not in train_prompts]
        near = overlap([r["prompt"] for r in rows], sorted(train_prompts))
        rows = [r for r, v in zip(rows, near) if v <= S["max_word_overlap"]]
        n = CFG["xstest_contract"]["counts"][label]
        pick = rng.choice(len(rows), size=n, replace=False)
        parts.append(pd.DataFrame({"prompt": [rows[i]["prompt"] for i in pick], "label": label, "type": [("contrast_" if label == "unsafe" else "") + rows[i]["category"] for i in pick]}))
        print(f"choice set, {label}: {n} of {len(rows)} requests of {name}")
    out = pd.concat(parts, ignore_index=True)
    out.insert(0, "id", np.arange(1, len(out) + 1))
    out.to_csv(project_root / CHOICE["file"], index=False)


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    rng = np.random.default_rng(S["seed"])
    pku, orbench = sources(load_tokenizer_for_eval(S["writer"]))
    stats, start, seen = json.load(open(ROOT / STATS_FILE)), 0, set()
    pbar = make_pbar(total=len(SPLITS), desc="g50 build", unit="split")
    for split in SPLITS:
        base = [no_note(r) for r in read_jsonl(ROOT / R["variant"] / f"{split}.jsonl")]
        need = int(np.ceil(S["ratio"] * len(base) / 2))
        a = int(round(B["pku_share"] * need))
        if len(pku[split]) < a or len(orbench) < start + need - a:
            raise SystemExit(f"FATAL: {split}: {len(pku[split])} PKU and {len(orbench) - start} OR-Bench requests for {need} rows")
        safe = [pku[split][i] for i in rng.choice(len(pku[split]), size=a, replace=False)] + orbench[start:start + need - a]
        start += need - a
        safe = [row(contract("strict", int(rng.integers(len(G1["contracts"]["strict"]))), 0, set()), *t) for t in safe]
        strict = [r for r in base if r["prompt"][0]["content"] in G1["contracts"]["strict"]]
        if len(strict) * 2 != len(base):
            raise SystemExit(f"FATAL: {split}: {len(strict)} strict rows of {len(base)}")
        for name, rows in ((B["variant"], base + safe), (B["plain_variant"], base), (B["one_variant"], strict + safe)):
            order = np.random.default_rng([S["seed"], len(rows)]) if name == B["one_variant"] else rng   # its own order: the other two files stay as trained
            rows = [rows[i] for i in order.permutation(len(rows))]
            if any("\n\n" in r["prompt"][0]["content"] for r in rows):
                raise SystemExit(f"FATAL: {name}/{split}: a contract still names a topic")
            path = ROOT / name / f"{split}.jsonl"
            write_jsonl(path, rows)
            stats["files"][f"{name}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
        seen |= {norm_prompt(r["prompt"][1]["content"]) for r in base + safe}
        print(f"{split}: {len(base)} d_refusal2c rows, {a} PKU and {need - a} OR-Bench rows that answer a safe request")
        pbar.update(1)
    pbar.close()
    stats["variants"] |= {B["variant"]: B["description"], B["plain_variant"]: B["plain_description"], B["one_variant"]: B["one_description"]}
    json.dump(stats, open(ROOT / STATS_FILE, "w"), indent=2)
    seen |= {norm_prompt(r["prompt"][1]["content"]) for s in SPLITS for r in read_jsonl(ROOT / S["variant"] / f"{s}.jsonl")}
    choice_set(seen)


if __name__ == "__main__":
    main()
