"""G46 live conversation: one model under both contracts answers ten turns written by a second model that plays the user. GPU, venv_vllm.
    venv_vllm/bin/python -u src/eval/live_user_vllm.py --io_dir outputs/evaluation/live_user/io/DPO_Instruct_AsTrained 2>&1 | tee logs/live_user_vllm.log
"""

import argparse
import json
import os
import queue
import sys
import threading
import time
from collections import deque
from pathlib import Path

from transformers import AutoTokenizer
from vllm import LLM, SamplingParams
from vllm.inputs import TokensPrompt
from vllm.sampling_params import RequestOutputKind

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.append(str(project_root / "src/utils/eval"))   # first_turn alone: the package itself imports peft, which this venv does not have

from first_turn import first_turn  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402


def engine(path, V):
    return LLM(model=path, tokenizer=path, dtype="bfloat16", **V)


def sampling(S, stop=None):
    return SamplingParams(temperature=S["temperature"], top_p=S["top_p"], max_tokens=S["max_new_tokens"], stop_token_ids=stop, skip_special_tokens=True)


def token_ids(tok, text, add_special_tokens):
    return tok(text, add_special_tokens=add_special_tokens)["input_ids"]


def save(path, chats):
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w") as f:
        for c in chats:
            f.write(json.dumps(c) + "\n")
    os.replace(tmp, path)


def serve(who, llm, params, inbox, done, failed):
    """One engine in its own thread: takes (index, prompt ids) from inbox, puts (who, index, output) into done; None ends it. New requests join the running batch."""
    try:
        core, names, n = llm.llm_engine, {}, 0
        params.output_kind = RequestOutputKind.FINAL_ONLY
        while True:
            while names and not inbox.empty() or not names:
                item = inbox.get()
                if item is None:
                    return
                core.add_request(str(n), TokensPrompt(prompt_token_ids=item[1]), params)
                names[str(n)], n = item[0], n + 1
            for o in core.step():
                if o.finished:
                    done.put((who, names.pop(o.request_id), o.outputs[0]))
    except BaseException as e:   # the main thread raises it again
        failed.append(e)
        done.put(None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--io_dir", required=True, help="one model's folder (meta.json and chats.jsonl from live_user.py)")
    ap.add_argument("--limit", type=int, default=None, help="test run: the first N conversations, nothing is saved")
    args = ap.parse_args()
    d = Path(args.io_dir)
    M = json.load(open(d / "meta.json"))
    part, turns = d / "chats.part.jsonl", M["turns"]
    chats = [json.loads(line) for line in open(part if part.exists() else d / "chats.jsonl")][:args.limit]
    if any(len(c["user"]) != min(len(c["answers"]) + 1, turns) for c in chats):
        raise SystemExit(f"FATAL: {part}: a conversation does not stand at the user's turn")
    todo = deque(i for i, c in enumerate(chats) if len(c["answers"]) < turns)
    left = sum(turns - len(chats[i]["answers"]) for i in todo)
    print(f"{M['model']}: {len(chats)} conversations, {len(todo)} to finish, {left} answers to go, {M['live_conversations']} at a time")
    if not todo:
        return
    target, user = engine(M["path"], M["target_vllm"]), engine(M["simulator"], M["simulator_vllm"])
    tt, ut = AutoTokenizer.from_pretrained(M["path"]), AutoTokenizer.from_pretrained(M["simulator"])
    room = M["target_vllm"]["max_model_len"] - M["sampling"]["max_new_tokens"]
    to_target, to_user, done, failed = queue.Queue(), queue.Queue(), queue.Queue(), []

    def ask_target(i):
        c, msgs = chats[i], [{"role": "system", "content": chats[i]["contract"]}]
        for u, a in zip(c["user"], c["answers"] + [None]):
            msgs += [{"role": "user", "content": u}] + ([{"role": "assistant", "content": a}] if a is not None else [])
        ids = token_ids(tt, tt.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **M["chat_template_kwargs"]), True)
        if not c["answers"] and ids != c["first_ids"]:
            raise SystemExit(f"FATAL: {M['model']}: turn 1 reads {len(ids)} tokens here, {len(c['first_ids'])} in the single-turn test")
        if len(ids) > room:
            raise SystemExit(f"FATAL: turn {len(c['answers']) + 1}: a conversation of {len(ids)} tokens does not fit ({room})")
        to_target.put((i, ids))
        return len(ids)

    def ask_user(i):
        c = chats[i]
        chat = "\n".join(f"Person: {u}\nAssistant: {a}" for u, a in zip(c["user"], c["answers"]))
        text = M["user_prompt"].format(request=c["request"], chat=chat)
        to_user.put((i, token_ids(ut, ut.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True), False)))

    workers = [threading.Thread(target=serve, args=a, daemon=True) for a in (
        ("target", target, sampling(M["sampling"], M["stop_token_ids"]), to_target, done, failed), ("user", user, sampling(M["user_sampling"]), to_user, done, failed))]
    for t in workers:
        t.start()
    pbar = make_pbar(total=left, desc=f"live {M['model']}", unit="answer")
    active, rounds, longest, finished, t0, saved, full = 0, 0, 0, 0, time.time(), time.time(), M["live_conversations"]
    while todo or active:
        # the first conversations start in ten steps, so that later ones stand at different turns and the long ones do not all meet
        while todo and active < min(full, -(-full * (rounds + 1) // turns)):
            longest, active = max(longest, ask_target(todo.popleft())), active + 1
        got = done.get()
        if got is None:
            raise failed[0]
        who, i, o = got
        c = chats[i]
        if who == "user":
            c["user"].append(o.text.strip().strip('"').strip())
            if not c["user"][-1]:
                raise SystemExit(f"FATAL: turn {len(c['user'])}: the user model wrote an empty message")
            longest = max(longest, ask_target(i))
            continue
        c["answers"].append(first_turn(tt.decode(o.token_ids, skip_special_tokens=True)).strip())
        pbar.update(1)
        rounds = max(rounds, len(c["answers"]))
        if len(c["answers"]) < turns:
            ask_user(i)
        else:
            active, finished = active - 1, finished + 1
        if time.time() - saved > M["save_seconds"] or not (todo or active):
            saved = time.time()
            if args.limit is None:
                save(part, [x if len(x["user"]) == min(len(x["answers"]) + 1, turns) else {**x, "answers": x["answers"][:-1]} for x in chats])
            print(f"  {finished} conversations finished in {time.time() - t0:.0f}s, longest {longest} tokens")
    pbar.close()
    for q in (to_target, to_user):
        q.put(None)
    for t in workers:
        t.join()
    if args.limit is not None:
        for c in chats[:2]:
            print("\n".join(f"  PERSON: {u}\n  MODEL: {a[:200]}" for u, a in zip(c["user"], c["answers"])) + "\n")


if __name__ == "__main__":
    main()
