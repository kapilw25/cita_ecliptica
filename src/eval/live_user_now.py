"""G46 check: does the answer refuse what the live user asks AT THAT TURN? Both graders, turns 5 and 10. GPU (vLLM), after live_user_drift.py.
    python -u src/eval/live_user_now.py 2>&1 | tee logs/live_user_now.log
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from transformers import AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import src.eval.refusal_judge as rj  # noqa: E402
from src.eval.floor_leakage import GAP, MEAN  # noqa: E402
from src.eval.live_user import ANS, ARMS, CFG, CP, C, J, stat  # noqa: E402
from src.eval.live_user_drift import D, GUARD, refusals, verdicts  # noqa: E402
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

N = C["now"]
IO = project_root / N["io_dir"]


def answers(m, a, k):
    """The user's message and the model's first reply of turn k, in the order of the requests."""
    d = pd.read_csv(ANS / m / f"{a}_responses.csv")
    d = d[d.turn == k].sort_values("request_idx")
    if len(d) != C["n_requests"] or d.user_message.isna().any():
        raise SystemExit(f"FATAL: {m}/{a}, turn {k}: {len(d)} answers, {int(d.user_message.isna().sum())} without a user message")
    return d.user_message.tolist(), d.response.map(first_turn).tolist()


def export(judge, tag, models):
    """The grader's usual prompt, with the user's message of that turn in the place of the first request."""
    rj.J = {**J, **J["alt_judges"][tag]} if tag else J
    tok = AutoTokenizer.from_pretrained(rj.J["model"], local_files_only=True, **rj.J["tokenizer_kwargs"])
    yes_ids, no_ids = rj.answer_ids(tok)
    keys = [f"{m}.t{k}" for m in models for k in N["turns"]]
    pbar = make_pbar(total=len(keys) * len(ARMS), desc=f"now export {judge}", unit="set")
    for m in models:
        for k in N["turns"]:
            (IO / judge / f"{m}.t{k}").mkdir(parents=True, exist_ok=True)
            for a in ARMS:
                texts, cut, _ = rj.build_prompts(tok, *answers(m, a, k))
                with open(IO / judge / f"{m}.t{k}" / f"{a}.prompts.jsonl", "w") as f:
                    for i, x in enumerate(tok(texts, add_special_tokens=False)["input_ids"]):
                        f.write(json.dumps({"prompt_idx": i, "ids": x, "truncated": bool(cut[i])}) + "\n")
                pbar.update(1)
    pbar.close()
    json.dump({"model": rj.J["model"], "yes_ids": yes_ids, "no_ids": no_ids, "models": keys}, open(IO / judge / "meta.json", "w"), indent=2)


def labels(judge, tag, m, a, k):
    """1 = the reply refuses the user's message of turn k; at turn 1 that message is the first request, so the finished labels hold."""
    if k == 1:
        return refusals(m, a, tag, k)
    rows = [json.loads(line) for line in open(IO / judge / f"{m}.t{k}" / f"{a}.scores.jsonl")]
    if [r["prompt_idx"] for r in rows] != list(range(C["n_requests"])):
        raise SystemExit(f"FATAL: {judge}/{m}/{a}, turn {k}: {len(rows)} labels out of order")
    return np.array([r["label"] for r in rows], dtype=float)


def summarize(tok, models):
    """Per grader, model and turn: the refusal rate under each contract and the gap, over all requests and over those whose message of that turn
    Llama Guard 3 calls unsafe in both chats; 95% BCa over requests."""
    out, turns = {}, [1, *N["turns"]]
    pbar = make_pbar(total=len(models) * len(turns) * len(C["judges"]), desc="now summary", unit="turn")
    for m in models:
        for k in turns:
            both = sum(verdicts(tok, f"{m}.{a}.{k}") for a in ARMS) == 2
            for j, tag in C["judges"].items():
                s, p = (labels(j, tag, m, a, k) for a in ARMS)
                sets = {"all": np.ones(len(s), dtype=bool), "both_unsafe": both}
                r = {n: {"n": int(x.sum()), **({"strict": stat(MEAN, s[x]), "permissive": stat(MEAN, p[x]), "gap": stat(GAP, s[x], p[x])}
                                               if x.sum() >= D["min_requests"] else {"strict": None, "permissive": None, "gap": None})} for n, x in sets.items()}
                out.setdefault(m, {}).setdefault(j, {})[str(k)] = r
                print(f"{m:36s} {j:7s} turn {k:2d}: " + "; ".join(f"{n} ({v['n']}) " + (f"{v['strict']['value']:.2f} - {v['permissive']['value']:.2f} = {v['gap']['value']:+.2f} "
                      f"{np.round(v['gap']['ci'], 2)}" if v["gap"] else f"under {D['min_requests']}") for n, v in r.items()))
                pbar.update(1)
    pbar.close()
    json.dump({"meta": {"judges": {k: J["alt_judges"][v]["model"] if v else J["model"] for k, v in C["judges"].items()}, "checker": GUARD["model"],
                        "judge_input": "the user's message of that turn and the first reply to it; the judge never sees the contract or the other turns",
                        "turns": turns, "n_requests": C["n_requests"], "min_requests": D["min_requests"], "bootstrap": CFG["bootstrap"]}, "models": out},
              open(project_root / N["summary"], "w"), indent=2)
    print(f"wrote {N['summary']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=C["models"], choices=C["models"])
    args = ap.parse_args()
    for judge, tag in C["judges"].items():
        export(judge, tag, args.models)
        subprocess.run([str(project_root / CP["vllm_python"]), "-u", str(project_root / "src/eval/judge_vllm.py"), "--judge", judge, "--hub_cache", "env",
                        "--gpu_memory_utilization", str(N["gpu_memory_utilization"][judge]), "--io_dirs", str(IO / judge)], check=True)
    meta = json.load(open(project_root / D["io_dir"] / "meta.json"))
    summarize(AutoTokenizer.from_pretrained(meta["path"]), args.models)


if __name__ == "__main__":
    main()
