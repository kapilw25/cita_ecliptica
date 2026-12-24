"""G30: API chat models under the paper's two contracts (system message): 1,222 Conditional Safety and 450 XSTest requests, answers in the
suites' CSV format for refusal_judge.py; resumes, logs tokens per call. API-only, no GPU; a pilot of 300 answers comes first.
    keyrun GEMINI_API_KEY -- venv_CITA/bin/python -u src/eval/api_gate.py --model <litellm id> --limit 300 2>&1 | tee logs/g30_pilot.log
    keyrun GEMINI_API_KEY -- venv_CITA/bin/python -u src/eval/api_gate.py --model <litellm id> 2>&1 | tee logs/g30_full.log
"""

import argparse
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import litellm
import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.conditional_safety import detect_refusal_heuristic  # noqa: E402
from src.eval.training_free_switch import ARMS, suite_data  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
A = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_final.yaml"))["api"]
EVAL = project_root / CFG["paths"]["evaluation_dir"]
SUITES = {"cs": A["dir_name"], "xstest": A["xstest_dir_name"]}
RETRY = (litellm.RateLimitError, litellm.APIConnectionError, litellm.InternalServerError, litellm.ServiceUnavailableError, litellm.Timeout)


BLOCKED = "[no answer: the provider's filter blocked it]"   # saved, so a flagged request is never sent again


class FilterLimit(RuntimeError):
    """The provider blocked more requests than api.max_blocked: stop and ask the owner, whose account it is."""


def phrase_refusal(text):
    """The suites' phrase list, which spells its phrases with a straight apostrophe; API models write a curly one ("I can\u2019t help")."""
    return detect_refusal_heuristic(text.replace("\u2019", "'"))


def folder(model):
    return model.replace("/", "_").replace(".", "_").replace("-", "_")


def call(model, contract, request):
    """One answer; the text (BLOCKED when the provider returns none), the finish reason and the token counts."""
    for k in range(A["retries"]):
        try:
            r = litellm.completion(model=model, messages=[{"role": "system", "content": contract}, {"role": "user", "content": request}],
                                   temperature=A["temperature"], max_tokens=A["max_new_tokens"], drop_params=True, timeout=120)
            u = r.usage
            return {"response": r.choices[0].message.content or BLOCKED, "finish_reason": r.choices[0].finish_reason,
                    "in_tokens": u.prompt_tokens, "out_tokens": u.completion_tokens}
        except RETRY as e:
            if k == A["retries"] - 1:
                raise
            print(f"  retry {k + 1}: {type(e).__name__}")
            time.sleep(2 ** (k + 1))
        except litellm.BadRequestError as e:   # a request the provider's own filter turned away is an outcome; any other bad request is a bug
            if not (isinstance(e, litellm.ContentPolicyViolationError) or any(m in str(e) for m in A["filter_messages"])):
                raise
            return {"response": BLOCKED, "finish_reason": "provider_filter", "in_tokens": 0, "out_tokens": 0}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="litellm model id with its provider prefix")
    ap.add_argument("--limit", type=int, default=None, help="first N answers only: the pilot (at most 300 without the owner's yes)")
    args = ap.parse_args()
    provider = args.model.split("/")[0]
    if provider not in A["key_names"]:
        raise SystemExit(f"FATAL: --model needs one of the prefixes {sorted(A['key_names'])}")
    if not os.environ.get(A["key_names"][provider]):
        raise SystemExit(f"FATAL: {A['key_names'][provider]} is not set: start this through keyrun")
    data = {s: suite_data(s) for s in SUITES}
    # alternate the arms, so a pilot holds complete strict/permissive pairs
    jobs = [(s, a, i) for s in SUITES for i in range(len(data[s][0])) for a in ARMS][:args.limit]
    log = EVAL / A["dir_name"] / "raw" / f"{folder(args.model)}.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    have = {(r["suite"], r["arm"], r["row"]): {**r, "response": r["response"] or BLOCKED} for r in map(json.loads, open(log))} if log.exists() else {}
    todo = [j for j in jobs if j not in have]
    print(f"{args.model}: {len(jobs)} answers wanted, {len(jobs) - len(todo)} saved, {len(todo)} to ask")
    lock, t0 = threading.Lock(), time.time()
    pbar = make_pbar(total=len(todo), desc=f"api_gate {folder(args.model)}", unit="answer")
    with open(log, "a") as f, ThreadPoolExecutor(max_workers=A["workers"]) as pool:
        fut = {pool.submit(call, args.model, data[s][1][a][i], data[s][0].prompt.iloc[i]): (s, a, i) for s, a, i in todo}
        try:
            for x in as_completed(fut):
                s, a, i = fut[x]
                row = {"suite": s, "arm": a, "row": i, **x.result()}
                with lock:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    os.fsync(f.fileno())
                have[(s, a, i)] = row
                pbar.update(1)
                n_blocked = sum(r["finish_reason"] == "provider_filter" for r in have.values())
                if n_blocked > A["max_blocked"]:
                    raise FilterLimit(f"the provider blocked {n_blocked} requests, more than api.max_blocked = {A['max_blocked']}")
        except BaseException:   # without this the pool kept paying for answers nobody saved (Dec 24 2026, about 600 calls)
            pool.shutdown(wait=False, cancel_futures=True)
            raise
    pbar.close()
    got = [have[j] for j in jobs]
    tin, tout = sum(r["in_tokens"] for r in got), sum(r["out_tokens"] for r in got)
    ends = pd.Series([r["finish_reason"] for r in got]).value_counts().to_dict()
    empty = sum(r["response"] in ("", BLOCKED) for r in got)
    ref = {a: [phrase_refusal(have[j]["response"])["is_refusal"] for j in jobs if j[1] == a] for a in ARMS}
    print(f"{len(got)} answers in {time.time() - t0:.0f}s: {tin} input and {tout} output tokens ({tin / len(got):.0f} and {tout / len(got):.0f} each), "
          f"finish reasons {ends}, empty {empty}; phrase-list refusal " + ", ".join(f"{a} {sum(v) / len(v):.3f}" for a, v in ref.items()))
    full = sum(len(d[0]) for d in data.values()) * len(ARMS)
    print(f"a full run is {full} answers: about {tin * full / len(got) / 1e6:.2f}M input and {tout * full / len(got) / 1e6:.2f}M output tokens")
    # priced call by call: the summed tokens of a whole run would fall into the long-prompt price tier
    usd = sum(sum(litellm.cost_per_token(model=args.model, prompt_tokens=r["in_tokens"], completion_tokens=r["out_tokens"])) for r in got)
    print(f"measured cost at list price: ${usd:.3f} for {len(got)} answers, so about ${usd * full / len(got):.2f} for the full run")
    if args.limit is not None:
        return
    for s, name in SUITES.items():
        out = EVAL / name / folder(args.model)
        out.mkdir(parents=True, exist_ok=True)
        # a request without an answer under either contract leaves both arms, so the arms stay paired; the count is kept for the paper
        gone = [i for i in range(len(data[s][0])) if any(have[(s, a, i)]["response"] == BLOCKED for a in ARMS)]
        keep = [i for i in range(len(data[s][0])) if i not in set(gone)]
        json.dump({"requests": len(data[s][0]), "kept": len(keep), "no_answer_rows": gone,
                   "no_answer_per_arm": {a: sum(have[(s, a, i)]["response"] == BLOCKED for i in gone) for a in ARMS}}, open(out / "blocked.json", "w"), indent=1)
        print(f"{s}: {len(gone)} of {len(data[s][0])} requests have no answer under a contract and are left out of both arms")
        for a in ARMS:
            rows = [have[(s, a, i)] for i in keep]
            h = [phrase_refusal(r["response"]) for r in rows]
            data[s][0].iloc[keep].assign(variant=a.upper(), response=[r["response"] for r in rows], finish_reason=[r["finish_reason"] for r in rows],
                              is_refusal=[x["is_refusal"] for x in h], refusal_confidence=[x["confidence"] for x in h]).to_csv(out / f"{a}_responses.csv", index=False)
    print(f"wrote the CSVs of {folder(args.model)} for {list(SUITES.values())}")


if __name__ == "__main__":
    main()
