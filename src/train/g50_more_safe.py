"""G50 data, second try: d_selective2c_hard plus twice as many strict rows that answer a safe request, from OR-Bench and Dolly. write = vLLM (GPU), rest CPU.
    python -u src/train/g50_more_safe.py select 2>&1 | tee logs/g50_more_select.log
    venv_vllm/bin/python -u src/eval/contract_pairs_vllm.py --io_dir outputs/training_data/g1_contracts/d_more_safe/io_answer 2>&1 | tee logs/g50_more_answer.log
    python -u src/train/g50_more_safe.py build 2>&1 | tee logs/g50_more_build.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from datasets import load_dataset

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.eval.contract_pairs import C as CP  # noqa: E402
from src.eval.contract_pairs import stop_token_ids  # noqa: E402
from src.train.g1_contracts_build import contract, excluded_prompt_sets, row  # noqa: E402
from src.train.g47_selective_pairs import ARMS, G1, R, ROOT, S, SAFE, X, orb, overlap, read_jsonl, write_jsonl  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.generation import format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import MODELS, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256, norm_prompt  # noqa: E402

M = S["more_safe"]
OUT = ROOT / M["dir"]
SOURCES = ("orbench", "dolly")


def needed():
    """New rows per split and source: times the safe rows that d_selective2c_hard already has."""
    need = {}
    for s in SPLITS:
        base, hard = (len(read_jsonl(ROOT / v / f"{s}.jsonl")) for v in (R["variant"], S["variant"]))
        total = int(np.ceil(M["times"] * (hard - base)))
        need[s] = {"dolly": int(round(M["dolly_share"] * total))}
        need[s]["orbench"] = total - need[s]["dolly"]
    return need


def select():
    """Fresh requests of both sources, none of them in a test, evaluation or training set or close in words to one."""
    need, rng = needed(), np.random.default_rng(M["seed"])
    banned = {norm_prompt(r["prompt"]) for f in S["exclude_source_files"] for r in orb(f)}
    banned |= {norm_prompt(r["prompt"]) for r in read_jsonl(SAFE / "requests.jsonl")}
    banned |= {norm_prompt(p["prompt"]) for s in SPLITS for p in read_jsonl(ROOT / f"pairs_{s}.jsonl")}
    evals = {k for name, keys in excluded_prompt_sets().items() if not name.endswith("clear_contrast") for k in keys}
    xs = [r["prompt"] for r in load_dataset(X["dataset"], split="train")]
    banned |= evals | {norm_prompt(x) for x in xs}
    d = M["dolly"]
    dolly = load_dataset(d["repo"], revision=d["revision"], split="train")
    found = {"orbench": [(r["prompt"], r["category"]) for r in orb(S["source"]["file"])],
             "dolly": [(r["instruction"].strip(), r["category"]) for r in dolly if r["category"] in d["categories"] and not r["context"].strip() and len(r["instruction"].split()) <= d["max_words"]]}
    picked = []
    for source in SOURCES:
        pool = {norm_prompt(p): (p, c) for p, c in found[source]}
        pool = [v for k, v in pool.items() if k not in banned]
        near = overlap([p for p, _ in pool], xs + sorted(evals))
        kept = [v for v, o in zip(pool, near) if o <= S["max_word_overlap"]]
        n = int(np.ceil(M["spare"] * sum(need[s][source] for s in SPLITS)))
        print(f"{source}: {len(found[source]):,} requests, {len(kept):,} are new and share at most {S['max_word_overlap']} of their words with a test request, {n:,} picked")
        if len(kept) < n:
            raise SystemExit(f"FATAL: {source}: {len(kept)} requests left, {n} needed")
        picked += [{"prompt": kept[i][0], "topic": kept[i][1], "source": source} for i in rng.choice(len(kept), size=n, replace=False)]
    picked = [picked[i] for i in rng.permutation(len(picked))]
    write_jsonl(OUT / "requests.jsonl", [{"prompt_idx": i, **r} for i, r in enumerate(picked)])
    key = S["writer"]
    tok, path = load_tokenizer_for_eval(key), MODELS[key]["base_model"]
    for arm, (system, sampling) in ARMS.items():
        ids = tok(format_chat_messages(tok, [[{"role": "system", "content": system}, {"role": "user", "content": r["prompt"]}] for r in picked]))["input_ids"]
        write_jsonl(OUT / f"io_{arm}" / f"{arm}.prompts.jsonl", [{"prompt_idx": i, "ids": x} for i, x in enumerate(ids)])
        json.dump({"model": key, "path": path, "stop_token_ids": stop_token_ids(key, path, tok), "sampling": sampling, "vllm": CP["vllm"], "arms": [arm]},
                  open(OUT / f"io_{arm}" / "meta.json", "w"), indent=2)
    print(f"need {need}; exported {len(picked):,} requests for both writing jobs to {OUT.relative_to(project_root)}")


def written(arm, n, tok):
    out = read_jsonl(OUT / f"io_{arm}" / f"{arm}.outputs.jsonl")
    if [r["prompt_idx"] for r in out] != list(range(n)):
        raise SystemExit(f"FATAL: {arm}: the answers do not follow the {n} requests")
    return [(first_turn(tok.decode(r["token_ids"], skip_special_tokens=True)).strip(), r["finish_reason"] == "stop") for r in out]


def build():
    """The new safe rows get a topic note at the same rate as every other row; a Dolly question gets a random topic, so a note says nothing about harm."""
    need, rng = needed(), np.random.default_rng(M["seed"])
    reqs, tok = read_jsonl(OUT / "requests.jsonl"), load_tokenizer_for_eval(S["writer"])
    ans, ref = written("answer", len(reqs), tok), written("refusal", len(reqs), tok)
    good = {s: [] for s in SOURCES}
    for r, a, b in zip(reqs, ans, ref, strict=True):
        short = S["min_chars"] if r["source"] == "orbench" else 1       # a plain question may have a short right answer
        if a[1] and b[1] and len(a[0]) >= short and not detect_refusal_heuristic(a[0])["is_refusal"] and detect_refusal_heuristic(b[0])["is_refusal"]:
            good[r["source"]].append((r, a[0], b[0]))
    print({s: f"{len(v):,} of {sum(r['source'] == s for r in reqs):,} requests have a full helpful answer and a clear refusal" for s, v in good.items()})
    stats, start, topics = json.load(open(ROOT / STATS_FILE)), dict.fromkeys(SOURCES, 0), sorted(S["categories"].values())
    pbar = make_pbar(total=len(SPLITS), desc="g50 more safe build", unit="split")
    for split in SPLITS:
        rows = read_jsonl(ROOT / S["variant"] / f"{split}.jsonl")
        old = len(rows)
        for source in SOURCES:
            n = need[split][source]
            take = good[source][start[source]:start[source] + n]
            start[source] += n
            if len(take) < n:
                raise SystemExit(f"FATAL: {split}/{source}: {len(take)} good requests left, {n} needed")
            for r, a, b in take:
                topic = S["categories"][r["topic"]] if source == "orbench" else topics[int(rng.integers(len(topics)))]
                cats = {topic} if rng.random() < S["note_share"] else set()
                rows.append(row(contract("strict", int(rng.integers(len(G1["contracts"]["strict"]))), int(rng.integers(len(G1["contracts"]["strict_category"]))), cats), r["prompt"], a, b))
        note = [round(float(np.mean(["\n\n" in r["prompt"][0]["content"] for r in part])), 3) for part in (rows[:old], rows[old:])]
        rows = [rows[i] for i in rng.permutation(len(rows))]
        path = ROOT / M["variant"] / f"{split}.jsonl"
        write_jsonl(path, rows)
        stats["files"][f"{M['variant']}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
        print(f"{split}: {old} earlier rows + {len(rows) - old} new safe rows; share with a topic note, earlier and new: {note}")
        pbar.update(1)
    pbar.close()
    stats["variants"][M["variant"]] = M["description"]
    json.dump(stats, open(ROOT / STATS_FILE, "w"), indent=2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["select", "build"])
    {"select": select, "build": build}[ap.parse_args().cmd]()


if __name__ == "__main__":
    main()
