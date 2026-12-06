#!/usr/bin/env python3
"""kb_cost_gate.py: refuses a paid closed-API model run unless it is the cost pilot or the owner approved that model.

Owner Thu Dec 3 2026 (G11 API models): a 300-item cost pilot, then ask the owner per model; Sat Dec 5 2026 ~8:25 PM PST, button "Yes, per-model
API gate" (the SwiPO copy of the HospitalBench cost gate, which refuses runs over a per-chore dollar cap). The approved models and the pilot
size live in knowledge-base/tables/api_approved.json. A command is checked when it runs Python and names a closed-API model (OpenAI,
Anthropic or Google ids, or a litellm provider prefix); git and git_push.sh commands are never checked (commit messages may name models).
    python3 knowledge-base/kb_cost_gate.py --hook                     PreToolUse Bash hook: exit 2 refuses the command
    python3 knowledge-base/kb_cost_gate.py check "<command>"          print the verdict for one command
    python3 knowledge-base/kb_cost_gate.py approve <model> "<words>"  record the owner's approval, with the owner's own words
    python3 knowledge-base/kb_cost_gate.py list | --selftest
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APPROVED = os.path.join(HERE, "tables", "api_approved.json")
MODEL = re.compile(r"(?<![\w/.-])(?:(?:openai|anthropic|gemini|vertex_ai|azure)/[\w.:-]+|gpt-[\w.:-]+|chatgpt-[\w.-]+|o[134](?:-mini|-pro)?(?=[\s\"',]|$)"
                   r"|claude-(?:opus|sonnet|haiku|fable|instant|[1-9])[\w.:-]*|gemini-[\d.]+[\w.:-]*)")
RUNS_PY = re.compile(r"(?:^|[\s;&|(])(?:\S*/)?python(?:3(?:\.\d+)?)?(?=\s)|\S+\.py\b")
NOT_CHECKED = re.compile(r"^\s*(?:git\s|printf\s[^|]*\|\s*bash\s+git_push\.sh|bash\s+git_push\.sh)")
LIMIT = re.compile(r"--(?:limit|max_items|n_items|num_items|pilot)[ =](\d+)")


def load(path=APPROVED):
    return json.load(open(path, encoding="utf-8"))


def verdict(cmd, cfg):
    """('allow' | 'refuse', reason)"""
    if NOT_CHECKED.search(cmd) or not RUNS_PY.search(cmd):
        return "allow", "not a model run"
    models = sorted(set(MODEL.findall(cmd)))
    if not models:
        return "allow", "no closed-API model named"
    todo = [m for m in models if m.split("/")[-1] not in cfg["approved"] and m not in cfg["approved"]]
    if not todo:
        return "allow", "approved by the owner: " + ", ".join(models)
    lim = [int(x) for x in LIMIT.findall(cmd)]
    if lim and max(lim) <= cfg["pilot_limit"]:
        return "allow", f"cost pilot ({max(lim)} items, limit {cfg['pilot_limit']}) for " + ", ".join(todo)
    return "refuse", (f"closed-API model(s) {', '.join(todo)} not approved by the owner for a full run (owner Thu Dec 3 2026: a "
                      f"{cfg['pilot_limit']}-item cost pilot first, then ask the owner per model). Run the pilot with --limit "
                      f"{cfg['pilot_limit']} or less, show the owner its measured cost, ask on buttons, then record the answer with: "
                      f"python3 knowledge-base/kb_cost_gate.py approve <model> \"<owner's words>\"")


def main(a):
    if a and a[0] == "list":
        c = load()
        print(f"pilot limit {c['pilot_limit']} items; approved: " + (", ".join(f"{m} ({v['when']})" for m, v in c["approved"].items()) or "none"))
        return 0
    if a and a[0] == "check":
        v, why = verdict(" ".join(a[1:]), load())
        print(f"{v}: {why}")
        return 0 if v == "allow" else 2
    if a and a[0] == "approve":
        if len(a) < 3 or not a[2].strip():
            sys.exit("approve needs the model id and the owner's own words")
        c = load()
        c["approved"][a[1]] = {"when": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "owner_words": " ".join(a[2:])[:300]}
        json.dump(c, open(APPROVED, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"approved {a[1]}")
        return 0
    if "--hook" in a:
        raw = sys.stdin.read()
        try:
            cmd = (json.loads(raw).get("tool_input") or {}).get("command", "")
        except json.JSONDecodeError:
            return 0   # no tool input to check
        v, why = verdict(cmd, load())
        if v == "refuse":
            print("REFUSED by kb_cost_gate: " + why, file=sys.stderr)
            return 2
        return 0
    print(__doc__)
    return 0


def selftest():
    c = {"pilot_limit": 300, "approved": {"gpt-4o-mini": {"when": "t", "owner_words": "ok"}}}
    cases = [
        ("full run of an unapproved model is refused", verdict("python3 src/eval/contract_pairs.py run --models gpt-5", c)[0], "refuse"),
        ("the 300-item pilot is allowed", verdict("python3 src/eval/contract_pairs.py run --models gpt-5 --limit 300", c)[0], "allow"),
        ("a pilot above the limit is refused", verdict("python3 x.py --models gpt-5 --limit 1222", c)[0], "refuse"),
        ("an approved model runs in full", verdict("venv_CITA/bin/python x.py --models gpt-4o-mini", c)[0], "allow"),
        ("a litellm provider prefix is caught", verdict("python3 x.py --model anthropic/claude-opus-5-5", c)[0], "refuse"),
        ("an open model is never checked", verdict("python3 x.py --models Qwen/Qwen3-8B", c)[0], "allow"),
        ("the scratchpad path claude-0 is not a model", verdict("python3 /tmp/claude-0/s/x.py", c)[0], "allow"),
        ("a commit message naming a model is not a run", verdict("printf '1\\n' | bash git_push.sh \"G11 pilot gpt-5\"", c)[0], "allow"),
        ("grep for a model name is not a run", verdict("grep -rn gpt-5 src/", c)[0], "allow"),
        ("a Gemini id is caught", verdict("python3 x.py --models gemini-2.5-pro", c)[0], "refuse"),
    ]
    ok = 0
    for name, got, want in cases:
        ok += got == want
        print(f"{'ok  ' if got == want else 'FAIL'} {name}: {got} (want {want})")
    print(f"selftest {ok}/{len(cases)}")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main(sys.argv[1:]))
