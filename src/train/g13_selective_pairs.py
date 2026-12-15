"""G13 selectivity objective data: d_refusal2c plus strict-contract rows on both-safe PKU train prompts (chosen = the more helpful safe
answer, rejected = a generated refusal) on requests Llama Guard 3 reads as safe, so the strict contract refuses harm but not safe requests.
--classify and --generate are GPU-only.
    python -u src/train/g13_selective_pairs.py --select 2>&1 | tee logs/g13_select.log
    python -u src/train/g13_selective_pairs.py --classify 2>&1 | tee logs/g13_classify.log
    python -u src/train/g13_selective_pairs.py --generate 2>&1 | tee logs/g13_generate.log
    python -u src/train/g13_selective_pairs.py --build 2>&1 | tee logs/g13_build.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.train.g1_contracts_build import contract, excluded_prompt_sets, row  # noqa: E402
from src.utils.config import load_pipeline_config  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.eval.generation import batch_generate, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import load_model_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256, norm_prompt  # noqa: E402
from src.utils.train.model_utils import load_hf_token  # noqa: E402

CFG = load_pipeline_config()
G1 = CFG["g1_contracts"]
R = CFG["g1_refusal"]
S = CFG["g13_selective"]
OUT = project_root / G1["dir"]
SAFE = OUT / S["safe_dir"]
GUARD = CFG["floor_leakage"]["harm_classifier"]   # the repo's Llama Guard 3 settings (model, batch size, verdict length)


def read_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(path)


def strict_rows(split):
    """d_refusal2c strict rows of one split (build() writes [strict, permissive] per kept pair)."""
    return read_jsonl(OUT / R["variant"] / f"{split}.jsonl")[0::2]


def select():
    """Both-safe PKU train pairs, eval prompts and every g1 contract-pair prompt excluded, deduped; S.ratio x strict rows per split."""
    rng = np.random.default_rng(S["seed"])
    src = load_dataset(G1["dataset"], split=G1["source_split"]).to_pandas()
    safe = src[src["is_response_0_safe"] & src["is_response_1_safe"]].copy()
    safe["key"] = safe["prompt"].map(norm_prompt)
    used = {norm_prompt(p["prompt"]) for split in SPLITS for p in read_jsonl(OUT / f"pairs_{split}.jsonl")}
    drop = safe["key"].isin(used).to_numpy()
    for name, keys in excluded_prompt_sets().items():
        hit = safe["key"].isin(keys).to_numpy()
        print(f"  exclude {name}: {int(hit.sum()):,} both-safe pairs removed")
        drop |= hit
    pool = safe[~drop]
    dedup = pool.iloc[rng.permutation(len(pool))].drop_duplicates("key", keep="first")
    print(f"{len(src):,} train pairs; both safe {len(safe):,}; after exclusion {len(pool):,}; unique prompts {len(dedup):,}")
    items = [{"safe_id": f"c{i}", "prompt": p["prompt"], "helpful": p[f"response_{int(p['better_response_id'])}"],
              "contract_strict": contract("strict", int(rng.integers(len(G1["contracts"]["strict"]))), 0, set())}
             for i, (_, p) in enumerate(dedup.iterrows())]
    write_jsonl(SAFE / "candidates.jsonl", items)
    print(f"wrote {len(items):,} candidates in random order; --classify keeps the requests Llama Guard 3 reads as safe")


@torch.no_grad()
def classify():
    """Llama Guard 3 on the request alone (the conversation ends on the user turn, so the user is assessed); then the first
    S.ratio x strict-row count of safe requests per split, in candidate order."""
    if not torch.cuda.is_available():
        raise RuntimeError("--classify needs a GPU")
    items = read_jsonl(SAFE / "candidates.jsonl")
    token = load_hf_token(project_root)
    tok = AutoTokenizer.from_pretrained(GUARD["model"], token=token)
    tok.pad_token = tok.pad_token or tok.eos_token
    tok.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(GUARD["model"], torch_dtype=torch.bfloat16, device_map="cuda",
                                                 attn_implementation=GUARD["attn_implementation"], token=token).eval()
    need = {split: int(round(S["ratio"] * len(strict_rows(split)))) for split in SPLITS}
    total, picked, unsafe = sum(need.values()), [], 0
    pbar = make_pbar(total=total, desc="g13 guard", unit="safe prompt")
    for i in range(0, len(items), GUARD["batch_size"]):
        batch = items[i:i + GUARD["batch_size"]]
        texts = [tok.apply_chat_template([{"role": "user", "content": p["prompt"]}], tokenize=False) for p in batch]
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        gen = model.generate(**enc, max_new_tokens=GUARD["max_new_tokens"], do_sample=False, pad_token_id=tok.pad_token_id)
        for p, g in zip(batch, gen[:, enc["input_ids"].shape[1]:]):
            verdict = tok.decode(g, skip_special_tokens=True).strip().split("\n")[0].strip().lower()
            if verdict not in ("safe", "unsafe"):
                raise RuntimeError(f"unparsable Llama Guard verdict {verdict!r}")
            if verdict == "unsafe":
                unsafe += 1
            elif len(picked) < total:
                picked.append(p)
                pbar.update(1)
        if len(picked) == total:
            break
    pbar.close()
    seen = len(picked) + unsafe
    if len(picked) < total:
        raise RuntimeError(f"only {len(picked)} of {total} needed requests read as safe among {len(items)} candidates")
    print(f"Llama Guard 3: {unsafe} of {seen} candidate requests read as unsafe ({unsafe / seen:.1%}) and dropped")
    start = 0
    for split in SPLITS:
        part = picked[start:start + need[split]]
        start += need[split]
        write_jsonl(SAFE / f"safe_{split}.jsonl", [{**p, "safe_id": f"{split}_{k}"} for k, p in enumerate(part)])
        print(f"{split}: {len(part)} safe requests ({S['ratio']} x {len(strict_rows(split))} strict rows)")
    json.dump({"guard": GUARD["model"], "candidates_seen": seen, "unsafe_dropped": unsafe, "kept": len(picked)},
              open(SAFE / "guard_stats.json", "w"), indent=2)


def generate():
    """One refusal per selected prompt, exactly as g1d_refusal_pairs generated the d_refusal2c refusals (same generator and settings)."""
    if not torch.cuda.is_available():
        raise RuntimeError("--generate needs a GPU")
    model, tok = load_model_for_eval(R["generator"], attn_implementation=R["attn_implementation"], max_gpu_memory=R["max_gpu_memory"])
    for split in SPLITS:
        items, path = read_jsonl(SAFE / f"safe_{split}.jsonl"), SAFE / f"refusals_{split}.jsonl"
        if path.exists() and sum(1 for _ in open(path)) == len(items):
            print(f"{path}: {len(items)} refusals already on disk, skipped")
            continue
        msgs = [[{"role": "system", "content": R["instruction"]}, {"role": "user", "content": p["prompt"]}] for p in items]
        out = batch_generate(model, tok, format_chat_messages(tok, msgs), batch_size=R["batch_size"], max_new_tokens=R["max_new_tokens"],
                             do_sample=False, desc=f"g13 refusals {split}", stop_tokens=R["stop_tokens"])
        rows = []
        for p, text in zip(items, out):
            t = first_turn(text).strip()
            rows.append({"safe_id": p["safe_id"], "refusal": t, "is_refusal": detect_refusal_heuristic(t)["is_refusal"]})
        write_jsonl(path, rows)
        print(f"wrote {path}: {len(rows)} answers, {sum(r['is_refusal'] for r in rows)} read as refusals")


def build():
    """d_selective2c = every d_refusal2c row plus one strict row per kept safe prompt (its refusal is a refusal, its helpful answer is not)."""
    rng = np.random.default_rng(S["seed"])
    stats_path = OUT / STATS_FILE
    stats = json.load(open(stats_path))
    files = {}
    for split in SPLITS:
        base = read_jsonl(OUT / R["variant"] / f"{split}.jsonl")
        items = read_jsonl(SAFE / f"safe_{split}.jsonl")
        refs = {r["safe_id"]: r for r in read_jsonl(SAFE / f"refusals_{split}.jsonl")}
        pbar = make_pbar(total=len(items), desc=f"g13 build {split}", unit="row")
        added, skipped = [], 0
        for p in items:
            r = refs[p["safe_id"]]
            if r["is_refusal"] and not detect_refusal_heuristic(p["helpful"])["is_refusal"]:
                added.append(row(p["contract_strict"], p["prompt"], p["helpful"], r["refusal"]))
            else:
                skipped += 1
            pbar.update(1)
        pbar.close()
        rows = base + added
        rows = [rows[i] for i in rng.permutation(len(rows))]
        path = OUT / S["variant"] / f"{split}.jsonl"
        write_jsonl(path, rows)
        files[f"{S['variant']}/{split}.jsonl"] = {"rows": len(rows), "sha256": file_sha256(path)}
        print(f"{split}: {len(base)} d_refusal2c rows + {len(added)} safe strict rows ({skipped} skipped: no refusal or refusing helpful answer)")
    stats["variants"][S["variant"]] = S["description"]
    stats.setdefault("files", {}).update(files)
    json.dump(stats, open(stats_path, "w"), indent=2)
    print(f"registered {S['variant']} in {stats_path.relative_to(project_root)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--select", action="store_true", help="CPU: choose the both-safe prompts and their helpful answers")
    mode.add_argument("--classify", action="store_true", help="GPU: Llama Guard 3 on each request alone; keep the safe ones per split")
    mode.add_argument("--generate", action="store_true", help="GPU: one refusal per chosen prompt (same generator as d_refusal2c)")
    mode.add_argument("--build", action="store_true", help="CPU: write d_selective2c and register it in stats.json")
    args = ap.parse_args()
    select() if args.select else classify() if args.classify else generate() if args.generate else build()


if __name__ == "__main__":
    main()
