#!/usr/bin/env python3
"""PreToolUse hook on AskUserQuestion: refuse the blocking button dialog while the owner is away from the keyboard (Thu Nov 26 2026).

Owner: "change from BUTTONs to TEXT, when i am 'Away from keyboard' so that you will not get STUCK". Away = no typed message or button
click for 15 minutes, or the newest owner message is a short one saying "afk" (owner_presence.away). The owner's next message or click
brings buttons back. Exit 2 blocks the call and tells Claude to post the decision as a numbered text question with a 5-minute default.
Wire it in a project's .claude/settings.json: {"matcher": "AskUserQuestion", "hooks": [{"type": "command",
"command": "python3 \"$HOME/.claude/skills/ask-user-question/afk_buttons_gate.py\""}]} under hooks.PreToolUse.
Self-test: python3 afk_buttons_gate.py --selftest
"""
import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from owner_presence import AWAY_S, away  # noqa: E402

TEXT_RULE = ("Post the decision as a numbered text question instead: recommended option first with its pro and con, the line "
             "'No answer in 5 minutes runs option 1.', and a background `sleep 300` timer in the same turn. On timeout run option 1 "
             "and say so in one line (a later answer can reverse it). Spending money, deleting, or anything only the owner can do "
             "(licence, login, credential) never auto-runs: it waits for the owner.")


def decide(hook_input):
    """(exit code, message) for one PreToolUse call."""
    if hook_input.get("tool_name") != "AskUserQuestion":
        return 0, ""
    is_away, why = away(hook_input.get("transcript_path", ""))
    if not is_away:
        return 0, ""
    return 2, f"Owner away from keyboard ({why}): a button dialog would block this session until they return. {TEXT_RULE}"


def _row(kind, ts, text=""):
    iso = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(ts))
    if kind == "typed":
        return {"type": "user", "timestamp": iso, "message": {"role": "user", "content": text}}
    if kind == "click":
        return {"type": "user", "timestamp": iso, "message": {"role": "user", "content": [
            {"type": "tool_result", "content": "Your questions have been answered: \"x\"=\"y\""}]}}
    return {"type": "user", "timestamp": iso, "message": {"role": "user", "content": text}}  # e.g. a system notice


def selftest():
    now = time.time()
    cases = [
        ("typed 2 min ago", [("typed", now - 120, "go ahead")], 0),
        ("typed 20 min ago", [("typed", now - 1200, "go ahead")], 2),
        ("click 5 min ago", [("typed", now - 3000, "hi"), ("click", now - 300)], 0),
        ("afk 1 min ago", [("typed", now - 60, "afk")], 2),
        ("'away from keyboard' 1 min ago", [("typed", now - 60, "away from keyboard")], 2),
        ("afk, then a click", [("typed", now - 600, "going afk"), ("click", now - 60)], 0),
        ("afk, then typed", [("typed", now - 600, "afk"), ("typed", now - 30, "back")], 0),
        ("long message that mentions afk", [("typed", now - 60, "update the skill so that when i am afk you switch from buttons to text questions and never get stuck")], 0),
        ("system notice does not count", [("typed", now - 1500, "hi"), ("other", now - 10, "[SYSTEM NOTIFICATION - NOT USER INPUT] job done")], 2),
        ("no owner activity", [], 2),
    ]
    ok = 0
    for name, rows, want in cases:
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            for kind, ts, *text in rows:
                f.write(json.dumps(_row(kind, ts, text[0] if text else "")) + "\n")
        code, _ = decide({"tool_name": "AskUserQuestion", "transcript_path": f.name})
        os.unlink(f.name)
        mark = "ok" if code == want else "FAIL"
        ok += code == want
        print(f"{mark:4s} {name:34s} exit {code} (want {want})")
    other, _ = decide({"tool_name": "Bash", "transcript_path": ""})
    ok += other == 0
    print(f"{'ok' if other == 0 else 'FAIL':4s} {'other tools pass through':34s} exit {other} (want 0)")
    total = len(cases) + 1
    print(f"selftest {ok}/{total} (away limit {AWAY_S // 60} min)")
    return 0 if ok == total else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    code, msg = decide(json.load(sys.stdin))
    if msg:
        print(msg, file=sys.stderr)
    sys.exit(code)
