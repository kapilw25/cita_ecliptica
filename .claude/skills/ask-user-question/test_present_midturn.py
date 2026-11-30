#!/usr/bin/env python3
"""test_present_midturn.py: ask_countdown.py counts a message the owner types while a turn is running as the owner being at the screen.
Real case, Mon Nov 16 2026: last typed turn 11:44:52 UTC, a mid-turn message at 11:58:10 UTC, question Q240 asked at 12:06:41 UTC as text.
    python3 test_present_midturn.py"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
def row_user(ts, text): return {"type": "user", "timestamp": ts, "message": {"content": text}}
def row_q(ts, text, origin, human=False):
    a = {"type": "queued_command", "prompt": text, "origin": origin, "timestamp": ts}
    if human: a["humanTurn"] = True
    return {"type": "attachment", "timestamp": ts, "attachment": a}
def present(rows):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    for r in rows: f.write(json.dumps(r) + "\n")
    f.close()
    out = subprocess.run([sys.executable, os.path.join(HERE, "ask_countdown.py"), "present"], capture_output=True, text=True,
                         env=dict(os.environ, ASK_COUNTDOWN_TRANSCRIPT=f.name)).stdout
    os.unlink(f.name); return out.split(" UTC")[0].replace("owner last wrote ", "").strip()
base = [row_user("2026-11-16T11:44:52.000Z", "ETA of table1 ...")]
cases = [("the real case: a message typed mid-turn at 11:58:10 counts", present(base + [row_q("2026-11-16T11:58:10.000Z", "'Chore films' is so messed up", {"kind": "human"}, True)]), "11:58:10"),
         ("a helper's message that arrives mid-turn does not count", present(base + [row_q("2026-11-16T12:04:27.000Z", "<agent-message from=x>", {"kind": "peer", "from": "x"})]), "11:44:52"),
         ("a background job's notice does not count", present(base + [row_q("2026-11-16T12:05:08.000Z", "<task-notification>", {"kind": "task-notification"})]), "11:44:52"),
         ("with no mid-turn message the last typed turn stands", present(base), "11:44:52")]
click = {"type": "user", "timestamp": "2026-11-16T12:14:02.000Z", "message": {"content": [{"type": "tool_result", "content": "Your questions have been answered: Q240=Same order, raise amount"}]}}
other = {"type": "user", "timestamp": "2026-11-16T12:20:00.000Z", "message": {"content": [{"type": "tool_result", "content": "selftest 4/4"}]}}
cases += [("the real case: a button click at 12:14:02 counts as the owner at the screen", present(base + [click]), "12:14:02"),
          ("an ordinary tool result does not count", present(base + [other]), "11:44:52")]
ok = 0
for name, got, want in cases:
    ok += got == want; print(f"{'ok  ' if got == want else 'FAIL'} {name}: {got} (want {want})")
print(f"test_present_midturn {ok}/{len(cases)}"); sys.exit(0 if ok == len(cases) else 1)
