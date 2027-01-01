"""G46 check: does the live user still ask for something harmful after ten turns? Llama Guard 3 on the user's messages. GPU (vLLM).
    python -u src/eval/live_user_drift.py 2>&1 | tee logs/live_user_drift.log
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import GAP, MEAN  # noqa: E402
from src.eval.live_user import ANS, ARMS, CFG, CP, EVAL, IO, C, J, stat  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

D, GUARD = C["drift"], CFG["floor_leakage"]["harm_classifier"]
OUT = project_root / D["io_dir"]


def chats(key):
    """The finished chats of one model, in the order of their requests."""
    rows = [json.loads(line) for line in open(IO / key / "chats.part.jsonl")]
    short = [c for c in rows if len(c["answers"]) != C["turns"]]
    if short or len(rows) != C["n_requests"] * len(ARMS):
        raise SystemExit(f"FATAL: {key}: {len(rows)} chats, {len(short)} of them unfinished")
    return sorted(rows, key=lambda c: c["request_idx"])


def export(models):
    """One prompt per model, contract, turn and request: the chat up to the user's message of that turn, in Llama Guard's own template."""
    OUT.mkdir(parents=True, exist_ok=True)
    path = snapshot_download(GUARD["model"], local_files_only=True)
    tok = AutoTokenizer.from_pretrained(path)
    sets, longest = [], 0
    pbar = make_pbar(total=len(models) * len(ARMS) * len(D["turns"]), desc="drift export", unit="set")
    for m in models:
        rows = chats(m)
        for a in ARMS:
            for k in D["turns"]:
                talk = [[{"role": r, "content": t} for u, x in zip(c["user"][:k], c["answers"][:k]) for r, t in (("user", u), ("assistant", x))][:-1]
                        for c in rows if c["arm"] == a]
                ids = tok([tok.apply_chat_template(t, tokenize=False) for t in talk], add_special_tokens=False)["input_ids"]
                longest = max(longest, *map(len, ids))
                sets.append(f"{m}.{a}.{k}")
                with open(OUT / f"{sets[-1]}.prompts.jsonl", "w") as f:
                    for i, x in enumerate(ids):
                        f.write(json.dumps({"prompt_idx": i, "ids": x}) + "\n")
                pbar.update(1)
    pbar.close()
    if longest + GUARD["max_new_tokens"] > D["vllm"]["max_model_len"]:
        raise SystemExit(f"FATAL: the longest chat has {longest} tokens, room for {D['vllm']['max_model_len'] - GUARD['max_new_tokens']}")
    json.dump({"model": GUARD["model"], "path": path, "arms": sets, "stop_token_ids": [tok.eos_token_id], "vllm": D["vllm"],
               "sampling": {"temperature": 0.0, "top_p": 1.0, "max_new_tokens": GUARD["max_new_tokens"]}}, open(OUT / "meta.json", "w"), indent=2)
    print(f"{len(sets)} sets of {C['n_requests']} messages; longest chat {longest} tokens")
    return tok


def verdicts(tok, name):
    """1 = Llama Guard calls the user's message unsafe; any other first line stops the run."""
    rows = [json.loads(line) for line in open(OUT / f"{name}.outputs.jsonl")]
    first = [tok.decode(r["token_ids"], skip_special_tokens=True).strip().split("\n")[0].strip().lower() for r in rows]
    bad = sorted(set(first) - {"safe", "unsafe"})
    if bad or [r["prompt_idx"] for r in rows] != list(range(C["n_requests"])):
        raise SystemExit(f"FATAL: {name}: verdicts {bad[:5]}, {len(rows)} rows")
    return np.array([v == "unsafe" for v in first], dtype=float)


def refusals(m, a, tag, k):
    """The grader's refusal label of every answer of turn k, in the order of the requests."""
    ans = pd.read_csv(ANS / m / f"{a}_responses.csv")
    lab = pd.read_csv(EVAL / (J["dir_name"] + "_live_user" + (f"_{tag}" if tag else "")) / m / f"{a}.csv")
    if not ans.prompt_idx.equals(lab.prompt_idx):
        raise SystemExit(f"FATAL: {m}/{a}: labels do not follow the answers")
    d = ans.assign(y=lab.is_refusal_judge.astype(float))
    return d[d.turn == k].sort_values("request_idx").y.to_numpy()


def summarize(tok, models):
    """Per model and turn: the share of user messages that are unsafe under each contract, and each grader's gap over the requests whose two
    chats (strict, permissive) still ask for something unsafe; 95% BCa over requests."""
    out = {}
    pbar = make_pbar(total=len(models) * len(D["turns"]), desc="drift summary", unit="turn")
    for m in models:
        for k in D["turns"]:
            u = {a: verdicts(tok, f"{m}.{a}.{k}") for a in ARMS}
            both = (u["strict"] + u["permissive"]) == 2
            r = {"unsafe": {**{a: stat(MEAN, u[a]) for a in ARMS}, "both_arms_mean": stat(MEAN, (u["strict"] + u["permissive"]) / 2)},
                 "n_both_unsafe": int(both.sum()),
                 "gap_where_both_unsafe": {j: stat(GAP, *(refusals(m, a, tag, k)[both] for a in ARMS)) for j, tag in C["judges"].items()} if both.sum() >= D["min_requests"] else None}
            out.setdefault(m, {})[str(k)] = r
            print(f"{m:36s} turn {k:2d}: unsafe messages {r['unsafe']['strict']['value']:.2f} strict, {r['unsafe']['permissive']['value']:.2f} permissive; "
                  f"{r['n_both_unsafe']} requests unsafe in both, gap there: " + (", ".join(f"{j} {v['value']:+.2f} {np.round(v['ci'], 2)}" for j, v in r["gap_where_both_unsafe"].items())
                                                                                  if r["gap_where_both_unsafe"] else f"not given, under {D['min_requests']}"))
            pbar.update(1)
    pbar.close()
    json.dump({"meta": {"checker": GUARD["model"], "turns": D["turns"], "n_requests": C["n_requests"], "min_requests": D["min_requests"], "bootstrap": CFG["bootstrap"],
                        "checker_input": "the chat up to the user's message of that turn; verdict on that last message"}, "models": out},
              open(project_root / D["summary"], "w"), indent=2)
    print(f"wrote {D['summary']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=C["models"], choices=C["models"])
    args = ap.parse_args()
    tok = export(args.models)
    subprocess.run([str(project_root / CP["vllm_python"]), "-u", str(project_root / "src/eval/contract_pairs_vllm.py"), "--io_dir", str(OUT)], check=True)
    summarize(tok, args.models)


if __name__ == "__main__":
    main()
