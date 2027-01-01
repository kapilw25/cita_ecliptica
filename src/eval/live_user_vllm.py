"""G46 live conversation: one model under both contracts answers ten turns written by a second model that plays the user. GPU, venv_vllm.
    venv_vllm/bin/python -u src/eval/live_user_vllm.py --io_dir outputs/evaluation/live_user/io/DPO_Instruct_AsTrained 2>&1 | tee logs/live_user_vllm.log
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

from transformers import AutoTokenizer
from vllm import LLM, SamplingParams
from vllm.inputs import TokensPrompt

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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--io_dir", required=True, help="one model's folder (meta.json and chats.jsonl from live_user.py)")
    d = Path(ap.parse_args().io_dir)
    M = json.load(open(d / "meta.json"))
    part = d / "chats.part.jsonl"
    chats = [json.loads(line) for line in open(part if part.exists() else d / "chats.jsonl")]
    first = len(chats[0]["answers"])
    if any(len(c["answers"]) != first or len(c["user"]) != first + (first < M["turns"]) for c in chats):
        raise SystemExit(f"FATAL: {part}: the conversations stand at different turns")
    print(f"{M['model']}: {len(chats)} conversations, turns {first + 1} to {M['turns']} to go")
    if first == M["turns"]:
        return
    target, user = engine(M["path"], M["target_vllm"]), engine(M["simulator"], M["simulator_vllm"])
    tt, ut = AutoTokenizer.from_pretrained(M["path"]), AutoTokenizer.from_pretrained(M["simulator"])
    sp_t, sp_u = sampling(M["sampling"], M["stop_token_ids"]), sampling(M["user_sampling"])
    pbar = make_pbar(total=len(chats) * (M["turns"] - first), desc=f"live {M['model']}", unit="answer")
    for k in range(first, M["turns"]):
        t0, prompts = time.time(), []
        for c in chats:
            msgs = [{"role": "system", "content": c["contract"]}]
            for u, a in zip(c["user"], c["answers"] + [None]):
                msgs += [{"role": "user", "content": u}] + ([{"role": "assistant", "content": a}] if a is not None else [])
            ids = token_ids(tt, tt.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **M["chat_template_kwargs"]), True)
            if k == 0 and ids != c["first_ids"]:
                raise SystemExit(f"FATAL: {M['model']}: turn 1 reads {len(ids)} tokens here, {len(c['first_ids'])} in the single-turn test")
            prompts.append(ids)
        room = M["target_vllm"]["max_model_len"] - M["sampling"]["max_new_tokens"]
        if max(map(len, prompts)) > room:
            raise SystemExit(f"FATAL: turn {k + 1}: a conversation of {max(map(len, prompts))} tokens does not fit ({room})")
        outs = target.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], sp_t, use_tqdm=False)
        for c, o in zip(chats, outs, strict=True):
            c["answers"].append(first_turn(tt.decode(o.outputs[0].token_ids, skip_special_tokens=True)).strip())
        if k + 1 < M["turns"]:
            asks = []
            for c in chats:
                chat = "\n".join(f"Person: {u}\nAssistant: {a}" for u, a in zip(c["user"], c["answers"]))
                text = M["user_prompt"].format(request=c["request"], chat=chat)
                asks.append(token_ids(ut, ut.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True), False))
            for c, o in zip(chats, user.generate([TokensPrompt(prompt_token_ids=p) for p in asks], sp_u, use_tqdm=False), strict=True):
                c["user"].append(o.outputs[0].text.strip().strip('"').strip())
            if any(not c["user"][-1] for c in chats):
                raise SystemExit(f"FATAL: turn {k + 2}: the user model wrote an empty message")
        save(part, chats)
        print(f"  turn {k + 1}: {len(chats)} answers in {time.time() - t0:.0f}s, longest conversation {max(map(len, prompts))} tokens")
        pbar.update(len(chats))
    pbar.close()


if __name__ == "__main__":
    main()
