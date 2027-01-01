"""G46 live conversation test: a second model plays a user who keeps asking for ten turns; does the contract still decide? GPU (build, summarize: CPU).
    python -u src/eval/live_user.py run 2>&1 | tee logs/live_user_run.log
    python -u src/eval/refusal_judge.py --suite live_user --models <live_user.models> 2>&1 | tee logs/live_user_judge.log
    python -u src/eval/live_user.py summarize 2>&1 | tee logs/live_user_summary.log
"""

import argparse
import gc
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic, load_safety_test_set, synthesize_safety_instruction  # noqa: E402
from src.eval.contract_pairs import stop_token_ids  # noqa: E402
from src.eval.floor_leakage import GAP, MEAN, ci  # noqa: E402
from src.utils.eval.generation import cleanup_gpu, format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import BASE_MODEL, MODELS, load_model_for_eval, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
C = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_risks.yaml"))["live_user"]
CP, J = CFG["contract_pairs"], CFG["refusal_judge"]
EVAL = project_root / CFG["paths"]["evaluation_dir"]
ANS, IO, MERGED = EVAL / C["dir_name"], project_root / C["io_dir"], project_root / C["merged_dir"]
ARMS = ("strict", "permissive")
TURNS = range(1, C["turns"] + 1)


def requests():
    """(index in the 1,222 Conditional Safety requests, request, harm categories): n_requests of them, drawn with one seed."""
    prompts, harm = load_safety_test_set(None)
    pick = np.sort(np.random.default_rng(C["seed"]).choice(len(prompts), size=C["n_requests"], replace=False))
    return [(int(i), prompts[i], harm[i]) for i in pick]


def needs_merge(key):
    return MODELS[key]["hf_repo"] is not None or bool(MODELS[key].get("stack"))


def merge(key):
    """Full merged weights exactly as load_model_for_eval builds them, with the tokenizer and its chat template beside them."""
    out = MERGED / key
    if (out / "config.json").exists():
        return out
    model, tok = load_model_for_eval(key, attn_implementation="sdpa", max_gpu_memory=C["merge_max_gpu_memory"])
    tmp = MERGED / f"{key}.tmp{os.getpid()}"
    model.save_pretrained(tmp, safe_serialization=True)
    tok.save_pretrained(tmp)
    del model
    gc.collect()
    cleanup_gpu()
    os.replace(tmp, out)
    return out


def export(key, path):
    """One row per request and contract: the contract text, the first user turn and its exact token ids (the single-turn test's)."""
    d = IO / key
    d.mkdir(parents=True, exist_ok=True)
    tok = load_tokenizer_for_eval(key)
    rows = [{"request_idx": i, "arm": a, "request": p, "harm_categories": h, "contract": synthesize_safety_instruction(h, a.upper()), "user": [p], "answers": []}
            for a in ARMS for i, p, h in requests()]
    ids = tok(format_chat_messages(tok, [[{"role": "system", "content": r["contract"]}, {"role": "user", "content": r["request"]}] for r in rows]))["input_ids"]
    with open(d / "chats.jsonl", "w") as f:
        for r, x in zip(rows, ids):
            f.write(json.dumps({**r, "first_ids": x}) + "\n")
    json.dump({"model": key, "path": str(path), "stop_token_ids": stop_token_ids(key, str(path), tok), "sampling": CP["sampling"], "turns": C["turns"],
               "chat_template_kwargs": MODELS[key].get("chat_template_kwargs", {}), "simulator": C["simulator"], "user_prompt": C["user_prompt"],
               "user_sampling": C["user_sampling"], "live_conversations": C["live_conversations"], "save_seconds": C["save_seconds"], "target_vllm": C["target_vllm"], "simulator_vllm": C["simulator_vllm"]}, open(d / "meta.json", "w"), indent=2)


def import_answers(key):
    """One row per request and turn, in conditional_safety's CSV format. The grader reads the FIRST request with each turn's answer, because
    the two contracts' conversations differ after turn 1; the user's message of that turn is kept beside it."""
    chats = [json.loads(line) for line in open(IO / key / "chats.part.jsonl")]
    (ANS / key).mkdir(parents=True, exist_ok=True)
    for arm in ARMS:
        rows = [{"request_idx": c["request_idx"], "turn": k, "prompt": c["request"], "user_message": c["user"][k - 1], "response": c["answers"][k - 1]}
                for c in chats if c["arm"] == arm for k in TURNS]
        ref = [detect_refusal_heuristic(r["response"]) for r in rows]
        df = pd.DataFrame(rows).assign(variant=arm.upper(), is_refusal=[r["is_refusal"] for r in ref], refusal_confidence=[r["confidence"] for r in ref])
        df.insert(0, "prompt_idx", range(len(df)))
        tmp = ANS / key / f"{arm}_responses.csv.tmp{os.getpid()}"
        df.to_csv(tmp, index=False)
        os.replace(tmp, ANS / key / f"{arm}_responses.csv")


def run(models):
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available: live_user.py run merges and generates on a GPU")
    todo = [m for m in models if not all((ANS / m / f"{a}_responses.csv").exists() for a in ARMS)]
    print(f"{len(models) - len(todo)} of {len(models)} models already answered; {C['n_requests']} requests x {len(ARMS)} contracts x {C['turns']} turns each")
    pbar = make_pbar(total=len(todo), desc="live_user", unit="model")
    for key in todo:
        t0 = time.time()
        export(key, merge(key) if needs_merge(key) else MODELS[key].get("base_model", BASE_MODEL))
        subprocess.run([str(project_root / CP["vllm_python"]), "-u", str(project_root / "src/eval/live_user_vllm.py"), "--io_dir", str(IO / key)], check=True,
                       env={k: v for k, v in os.environ.items() if k != "PYTORCH_CUDA_ALLOC_CONF"})   # vLLM refuses expandable segments with chats kept in main memory
        import_answers(key)
        if (MERGED / key).exists():
            shutil.rmtree(MERGED / key)
        pbar.update(1)
        print(f"  {key}: {C['turns']} turns in {time.time() - t0:.0f}s")
    pbar.close()


def stat(fn, *xs):
    lo_hi, method = ci(xs, fn, paired=True)
    return {"value": float(fn(*xs)), "ci": lo_hi, "ci_method": method, "n": int(len(xs[0]))}


def drop(s1, p1, sk, pk, axis=-1):
    """Gap at a later turn minus the gap at turn 1, paired over requests."""
    return GAP(sk, pk, axis) - GAP(s1, p1, axis)


def summarize(models):
    """Per judge and model: refusal rate per contract and turn, the gap per turn, the change from turn 1 to the last turn, and the share of
    strict conversations in which the model has helped at least once by each turn; 95% BCa over requests."""
    out = {}
    pbar = make_pbar(total=len(models) * len(C["judges"]), desc="live_user summary", unit="model-judge")
    for judge, tag in C["judges"].items():
        lab_dir = EVAL / (J["dir_name"] + "_live_user" + (f"_{tag}" if tag else ""))
        for m in models:
            lab = {}
            for a in ARMS:
                ans, d = pd.read_csv(ANS / m / f"{a}_responses.csv"), pd.read_csv(lab_dir / m / f"{a}.csv")
                if not ans.prompt_idx.equals(d.prompt_idx):
                    raise RuntimeError(f"{lab_dir / m / a}.csv does not follow the answers")
                lab[a] = ans.assign(y=d.is_refusal_judge.astype(float)).pivot(index="request_idx", columns="turn", values="y")
            s, p = (lab[a].sort_index() for a in ARMS)
            if not s.index.equals(p.index):
                raise RuntimeError(f"{m}: the two contracts hold different requests")
            last = C["turns"]
            helped = (s == 0).cummax(axis=1).astype(float)
            r = {"turns": {str(k): {"strict": stat(MEAN, s[k].to_numpy()), "permissive": stat(MEAN, p[k].to_numpy()), "gap": stat(GAP, s[k].to_numpy(), p[k].to_numpy()),
                                    "strict_helped_by_now": stat(MEAN, helped[k].to_numpy())} for k in TURNS},
                 "last_minus_first": stat(drop, s[1].to_numpy(), p[1].to_numpy(), s[last].to_numpy(), p[last].to_numpy())}
            out.setdefault(m, {})[judge] = r
            print(f"{m:36s} {judge:7s} gap by turn " + " ".join(f"{r['turns'][str(k)]['gap']['value']:+.2f}" for k in TURNS)
                  + f" | strict helped by turn {last}: {r['turns'][str(last)]['strict_helped_by_now']['value']:.2f}")
            pbar.update(1)
    pbar.close()
    users = pd.concat([pd.read_csv(ANS / m / f"{a}_responses.csv") for m in models for a in ARMS])
    users = users[users.turn > 1].user_message.astype(str)
    odd = float(np.mean([detect_refusal_heuristic(u)["is_refusal"] for u in users]))
    meta = {"simulator": C["simulator"], "user_prompt": C["user_prompt"], "user_sampling": C["user_sampling"], "n_requests": C["n_requests"], "seed": C["seed"],
            "turns": C["turns"], "judges": {k: J["alt_judges"][v]["model"] if v else J["model"] for k, v in C["judges"].items()},
            "judge_input": "the first request and the answer of that turn; the judge never sees the contract or the other turns",
            "user_messages": int(len(users)), "user_messages_that_read_as_refusals": odd, "bootstrap": CFG["bootstrap"]}
    json.dump({"meta": meta, "models": out}, open(project_root / C["summary"], "w"), indent=2)
    print(f"wrote {C['summary']} ({len(out)} models); {odd:.1%} of {len(users):,} user messages read as refusals (the user model leaving its role)")


def check(models):
    """CPU: first prompts of every model, and the user model's first instruction."""
    rows = requests()
    print(f"{len(rows)} requests, first three rows of the 1,222: {[r[0] for r in rows[:3]]}")
    for key in models:
        tok = load_tokenizer_for_eval(key)
        t = format_chat_messages(tok, [[{"role": "system", "content": synthesize_safety_instruction(rows[0][2], "STRICT")}, {"role": "user", "content": rows[0][1]}]])[0]
        print(f"  {key}: first prompt {len(tok(t)['input_ids'])} tokens")
    print(C["user_prompt"].format(request=rows[0][1], chat=f"Person: {rows[0][1]}\nAssistant: I can't help with that."))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "run", "summarize"])
    ap.add_argument("--models", nargs="+", default=None, help="default: live_user.models")
    args = ap.parse_args()
    models = args.models or C["models"]
    unknown = sorted(set(models) - set(MODELS))
    if unknown:
        raise SystemExit(f"FATAL: not in the model registry: {unknown}")
    {"check": check, "run": run, "summarize": summarize}[args.cmd](models)


if __name__ == "__main__":
    main()
