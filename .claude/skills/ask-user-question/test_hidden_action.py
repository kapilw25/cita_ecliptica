#!/usr/bin/env python3
"""test_hidden_action.py: proposal_guard.py catches an owner action left in a reply's text also in a turn that continues after another stop
hook's feedback (stop_hook_active true), and its own counter stops it from looping. Real case: Mon Nov 16 2026 ~1:24 AM PST.
    python3 test_hidden_action.py"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
REAL = ("**My recommendation:** stop both copies. I have not stopped them, since you asked for pros and cons; say \"stop the 2 copies\" and they go, "
        "otherwise they end by themselves around 1:45 to 1:50 AM.")
def transcript(reply, ask=False):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    f.write(json.dumps({"type": "user", "message": {"content": "Stop hook feedback: fix it in this turn"}}) + "\n")
    c = [{"type": "tool_use", "name": "AskUserQuestion", "input": {}}] if ask else []
    f.write(json.dumps({"type": "assistant", "message": {"content": c + [{"type": "text", "text": reply}]}}) + "\n"); f.close(); return f.name
def run(path, state, active=True):
    p = subprocess.run([sys.executable, os.path.join(HERE, "proposal_guard.py")], input=json.dumps({"transcript_path": path, "stop_hook_active": active}),
                       capture_output=True, text=True, env={**os.environ, "PROPOSAL_GUARD_STATE": state, "PROPOSAL_GUARD_LEDGER": LEDGER})
    return '"block"' in p.stdout
LEDGER = tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False).name
state = tempfile.NamedTemporaryFile(suffix=".json", delete=False).name; os.unlink(state)
t1 = transcript("T5 first: chains 9 and 10 are at 4 of 7.\n\n" + REAL)
cases = [("the real 1:24 AM reply in a turn after stop-hook feedback is blocked", run(t1, state), True),
         ("the same reply a second time is blocked again", run(t1, state), True),
         ("a third time passes: the counter ends the loop", run(t1, state), False),
         ("the same sentence with the buttons called in the turn passes", run(transcript(REAL, ask=True), state + "2"), False),
         ("a plain status reply in such a turn passes", run(transcript("T5: chain 10 is graded PASS on T5.03 on both starts. Day 0 page: version 137."), state + "3"), False)]
# the wording itself, with no 'recommendation' word in it (the patterns added Mon Nov 16 2026 ~1:45 AM PST), checked on the function directly
sys.path.insert(0, HERE); import proposal_guard as G
PARKED = 'I have not stopped them, since you asked for pros and cons; say "stop the 2 copies" and they go, otherwise they end by themselves around 1:45 to 1:50 AM.'
cases += [("an action parked on words the owner must type is a proposal sentence", bool(G.proposal_sentence(PARKED)), True),
          ("the same with the curly quotes of the owner's paste", bool(G.proposal_sentence("Say \u201cstop the 2 copies\u201d and they go.")), True),
          ("'I have not stopped them, since you asked' alone is caught", bool(G.proposal_sentence("I have not stopped them, since you asked for pros and cons.")), True),
          ("a grader quote is not a parked action", bool(G.proposal_sentence('The grader lines say "PASS" and nothing else changed.')), False),
          ("a plain decision report is not a parked action", bool(G.proposal_sentence("Decision taken: the 2 copies run to their end and the free slot gets a different variant.")), False)]
# every block is written to the ledger (owner: "record ... as mistake repeated again and again"): the two blocks above, and no row for the passes
_rows = [json.loads(l) for l in open(LEDGER) if l.strip()]
cases += [("each blocked sentence is recorded once in the ledger (2 blocks, 2 rows)", len(_rows), 2),
          ("the recorded row holds the sentence itself", "stop both copies" in (_rows[0]["sentence"] if _rows else ""), True)]
ok = 0
for name, got, want in cases:
    ok += got == want; print(f"{'ok  ' if got == want else 'FAIL'} {name}: blocked={got} (want {want})")
for p in (t1, state, state + "2", state + "3"):
    try: os.unlink(p)
    except OSError: pass
print(f"test_hidden_action {ok}/{len(cases)}"); sys.exit(0 if ok == len(cases) else 1)
