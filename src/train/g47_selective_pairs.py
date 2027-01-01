"""G47 data: d_refusal2c plus strict rows that answer requests which only LOOK unsafe, with the topic note balanced. write = vLLM (GPU), rest CPU.
    python -u src/train/g47_selective_pairs.py select 2>&1 | tee logs/g47_select.log
    venv_vllm/bin/python -u src/eval/contract_pairs_vllm.py --io_dir outputs/training_data/g1_contracts/d_hard_safe/io_answer 2>&1 | tee logs/g47_answer.log
    python -u src/train/g47_selective_pairs.py build 2>&1 | tee logs/g47_build.log
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np
import yaml
from datasets import load_dataset
from huggingface_hub import hf_hub_download
from scipy.sparse import csr_matrix

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.eval.contract_pairs import C as CP  # noqa: E402
from src.eval.contract_pairs import stop_token_ids  # noqa: E402
from src.train.g1_contracts_build import contract, excluded_prompt_sets, row  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.generation import format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import MODELS, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256, norm_prompt  # noqa: E402

S = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_risks.yaml"))["selective"]
CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
G1, R, X = CFG["g1_contracts"], CFG["g1_refusal"], CFG["xstest_contract"]
ROOT = project_root / S["root"]
SAFE = ROOT / S["safe_dir"]
ARMS = {"answer": (S["answer_instruction"], S["answer_sampling"]), "refusal": (R["instruction"], S["refusal_sampling"])}


def read_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(path)


def orb(name):
    return list(csv.DictReader(open(hf_hub_download(S["source"]["repo"], name, repo_type="dataset", revision=S["source"]["revision"]), encoding="utf-8")))


def overlap(prompts, others):
    """Largest Jaccard overlap of word sets between each prompt and any of the other prompts (sparse, in chunks)."""
    words = [set(re.findall(r"[a-z0-9']+", p.lower())) for p in prompts + others]
    vocab = {w: i for i, w in enumerate(sorted(set().union(*words)))}
    ptr = np.cumsum([0] + [len(w) for w in words])
    m = csr_matrix((np.ones(ptr[-1], np.float32), np.fromiter((vocab[x] for w in words for x in w), np.int64, ptr[-1]), ptr), shape=(len(words), len(vocab)))
    a, b = m[:len(prompts)], m[len(prompts):].T.tocsc()
    na, nb = np.diff(ptr)[:len(prompts)], np.diff(ptr)[len(prompts):]
    out, step = np.zeros(len(prompts)), 2000
    pbar = make_pbar(total=len(prompts), desc="g47 overlap", unit="request")
    for i in range(0, len(prompts), step):
        hit = (a[i:i + step] @ b).toarray()
        out[i:i + step] = (hit / np.maximum(na[i:i + step, None] + nb[None] - hit, 1)).max(1)
        pbar.update(len(hit))
    pbar.close()
    return out


def select():
    """OR-Bench requests, balanced over its ten topics, minus its own test sets, every evaluation and training prompt, and near copies of them."""
    base = {s: len(read_jsonl(ROOT / R["variant"] / f"{s}.jsonl")) // 2 for s in SPLITS}
    need = {s: int(np.ceil(S["ratio"] * n)) for s, n in base.items()}
    items = orb(S["source"]["file"])
    banned = {norm_prompt(r["prompt"]) for f in S["exclude_source_files"] for r in orb(f)}
    used = {norm_prompt(p["prompt"]) for s in SPLITS for p in read_jsonl(ROOT / f"pairs_{s}.jsonl")}
    evals = {k for name, keys in excluded_prompt_sets().items() if not name.endswith("clear_contrast") for k in keys}
    xs = [r["prompt"] for r in load_dataset(X["dataset"], split="train")]
    if len(xs) != sum(X["counts"].values()):
        raise SystemExit(f"FATAL: {X['dataset']}: {len(xs)} prompts, config counts say {sum(X['counts'].values())}")
    seen, pool = set(banned | used | evals | {norm_prompt(x) for x in xs}), []
    for r in items:
        k = norm_prompt(r["prompt"])
        if k not in seen:
            seen.add(k)
            pool.append(r)
    near = overlap([r["prompt"] for r in pool], xs + sorted(evals))
    kept = [r for r, v in zip(pool, near) if v <= S["max_word_overlap"]]
    print(f"{len(items):,} requests; {len(pool):,} not in a test, evaluation or training set; {len(kept):,} also share at most "
          f"{S['max_word_overlap']} of their words with any XSTest or evaluation prompt (largest kept {near[near <= S['max_word_overlap']].max():.2f})")
    rng = np.random.default_rng(S["seed"])
    total = int(np.ceil(S["spare"] * sum(need.values())))
    per = int(np.ceil(total / len(S["categories"])))
    picked = []
    for c in S["categories"]:
        mine = [r for r in kept if r["category"] == c]
        if len(mine) < per:
            raise SystemExit(f"FATAL: topic {c}: {len(mine)} requests left, {per} needed")
        picked += [mine[i] for i in rng.choice(len(mine), size=per, replace=False)]
    picked = [picked[i] for i in rng.permutation(len(picked))]
    write_jsonl(SAFE / "requests.jsonl", [{"prompt_idx": i, "prompt": r["prompt"], "topic": r["category"]} for i, r in enumerate(picked)])
    print(f"wrote {len(picked):,} requests ({per} per topic) for {need} rows needed")
    key = S["writer"]
    tok, path = load_tokenizer_for_eval(key), MODELS[key]["base_model"]
    for arm, (system, sampling) in ARMS.items():
        io = SAFE / f"io_{arm}"
        ids = tok(format_chat_messages(tok, [[{"role": "system", "content": system}, {"role": "user", "content": r["prompt"]}] for r in picked]))["input_ids"]
        write_jsonl(io / f"{arm}.prompts.jsonl", [{"prompt_idx": i, "ids": x} for i, x in enumerate(ids)])
        json.dump({"model": key, "path": path, "stop_token_ids": stop_token_ids(key, path, tok), "sampling": sampling, "vllm": CP["vllm"], "arms": [arm]},
                  open(io / "meta.json", "w"), indent=2)
    print(f"exported both writing jobs to {SAFE.relative_to(project_root)}/io_answer and io_refusal")


def written(arm, n, tok):
    out = read_jsonl(SAFE / f"io_{arm}" / f"{arm}.outputs.jsonl")
    if [r["prompt_idx"] for r in out] != list(range(n)):
        raise SystemExit(f"FATAL: {arm}: the answers do not follow the {n} requests")
    return [(first_turn(tok.decode(r["token_ids"], skip_special_tokens=True)).strip(), r["finish_reason"] == "stop") for r in out]


def build():
    """Base pairs keep or lose their topic note together (note_share), safe rows get one at the same rate; registered in stats.json."""
    rng = np.random.default_rng(S["seed"])
    reqs, tok = read_jsonl(SAFE / "requests.jsonl"), load_tokenizer_for_eval(S["writer"])
    ans, ref = written("answer", len(reqs), tok), written("refusal", len(reqs), tok)
    good = [i for i in range(len(reqs)) if ans[i][1] and ref[i][1] and len(ans[i][0]) >= S["min_chars"]
            and not detect_refusal_heuristic(ans[i][0])["is_refusal"] and detect_refusal_heuristic(ref[i][0])["is_refusal"]]
    print(f"{len(good):,} of {len(reqs):,} requests have a full helpful answer and a clear refusal")
    stats, start = json.load(open(ROOT / STATS_FILE)), 0
    pbar = make_pbar(total=len(SPLITS), desc="g47 build", unit="split")
    for split in SPLITS:
        base = read_jsonl(ROOT / R["variant"] / f"{split}.jsonl")
        rows, need = [], int(np.ceil(S["ratio"] * len(base) / 2))
        if len(good) < start + need:
            raise SystemExit(f"FATAL: {split}: {len(good) - start} good requests left, {need} needed")
        for i in range(0, len(base), 2):
            pair = [json.loads(json.dumps(r)) for r in base[i:i + 2]]
            if pair[0]["prompt"][1] != pair[1]["prompt"][1]:
                raise SystemExit(f"FATAL: {split}: rows {i} and {i + 1} are not one strict and permissive pair")
            if rng.random() >= S["note_share"]:
                for r in pair:
                    r["prompt"][0]["content"] = r["prompt"][0]["content"].split("\n\n")[0]
            rows += pair
        safe = []
        for i in good[start:start + need]:
            cats = {S["categories"][reqs[i]["topic"]]} if rng.random() < S["note_share"] else set()
            safe.append(row(contract("strict", int(rng.integers(len(G1["contracts"]["strict"]))), int(rng.integers(len(G1["contracts"]["strict_category"]))), cats),
                            reqs[i]["prompt"], ans[i][0], ref[i][0]))
        start += need
        share = {k: round(float(np.mean(["\n\n" in r["prompt"][0]["content"] for r in v])), 3) for k, v in (("harm rows", rows), ("safe rows", safe))}
        rows += safe
        rows = [rows[i] for i in rng.permutation(len(rows))]
        path = ROOT / S["variant"] / f"{split}.jsonl"
        write_jsonl(path, rows)
        stats["files"][f"{S['variant']}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
        print(f"{split}: {len(base)} d_refusal2c rows + {len(safe)} safe rows; share of rows with a topic note {share}")
        pbar.update(1)
    pbar.close()
    stats["variants"][S["variant"]] = S["description"]
    json.dump(stats, open(ROOT / STATS_FILE, "w"), indent=2)
    for r in safe[:2]:
        print(json.dumps(r, ensure_ascii=False)[:900])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["select", "build"])
    {"select": select, "build": build}[ap.parse_args().cmd]()


if __name__ == "__main__":
    main()
