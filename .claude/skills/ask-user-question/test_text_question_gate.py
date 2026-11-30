#!/usr/bin/env python3
"""test_text_question_gate.py: proposal_guard.text_question_refusal() and owner_presence. Real case, Mon Nov 16 2026: the owner clicked Q240 at
12:14:02 UTC, Q241 went out as numbered text at 12:30 UTC, and the owner wrote "why are you NOT INVOKIng BUTTONs? via /ask-user-question".
    python3 test_text_question_gate.py"""
import datetime as dt, json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import proposal_guard as G, owner_presence as OP

def ts(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
def record(rows):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    for r in rows: f.write(json.dumps(r) + "\n")
    f.close(); return f.name
typed = {"type": "user", "timestamp": "2026-11-16T12:11:05.000Z", "message": {"content": "this is not acceptable, i want you to INVOKE BUTTONs"}}
click = {"type": "user", "timestamp": "2026-11-16T12:14:02.000Z", "message": {"content": [{"type": "tool_result", "content": "Your questions have been answered: Q240"}]}}
helper = {"type": "attachment", "timestamp": "2026-11-16T14:10:00.000Z", "attachment": {"type": "queued_command", "prompt": "<agent-message from=a>x", "origin": {"kind": "peer"}}}
cron = {"type": "attachment", "timestamp": "2026-11-16T14:10:00.000Z", "attachment": {"type": "queued_command", "prompt": "Owner's standing order (...)", "origin": {"kind": "cron"}}}
cron_turn = {"type": "user", "timestamp": "2026-11-16T14:10:00.000Z", "message": {"content": "Owner's standing order (Mon Nov 16 2026 ~12:30 AM PST: ...)"}}
midturn = {"type": "attachment", "timestamp": "2026-11-16T14:10:00.000Z", "attachment": {"type": "queued_command", "prompt": "i need BUTTONs", "origin": {"kind": "human"}, "humanTurn": True}}
Q241 = ("## Q241. Add Gemini Argon and Muse Spark Open to the launcher's model list?\n**1. Yes, add both names (Recommended).**\n- Pro: both models can run.\n"
        "**2. Leave the file as it is.**\n**Reply 1 or 2.** Nothing is edited on a timeout.")
Q240 = "**If you do not answer by 4:11 AM PST, option 1 runs.** Reply 1, 2, 3 or 4."
STATUS = "**T8 (chore build) at 4:36 AM PST:** the whole-chain pair is running on both starts."
p1 = record([typed, click]); p2 = record([typed, click, helper]); p3 = record([typed, click, cron, cron_turn]); p4 = record([typed, click, midturn])
t1230, t1415 = ts("2026-11-16T12:30:30Z"), ts("2026-11-16T14:15:00Z")
NO_WINDOW = "/nonexistent/no_buttons_until.json"          # the tests never read the live buttons-off file
b = lambda *a, **k: bool(G.text_question_refusal(*a, **{"nb_path": NO_WINDOW, **k}))
cases = [("the real Q241 reply, 16 min after the owner's click: refused", b([Q241], ["Bash"], p1, now=t1230), True),
         ("the real Q240 answer line, same record: refused", b([Q240], ["Bash"], p1, now=t1230), True),
         ("the same reply when buttons were used in the turn", b([Q241], ["Bash", "AskUserQuestion"], p1, now=t1230), False),
         ("the same reply 2 h after the owner's last activity: text is right (Nov 8 case)", b([Q241], ["Bash"], p1, now=t1415), False),
         ("a helper's message 5 min ago does not make the owner present", b([Q241], ["Bash"], p2, now=t1415), False),
         ("a scheduled prompt 5 min ago does not make the owner present", b([Q241], ["Bash"], p3, now=t1415), False),
         ("a message the owner typed mid-turn 5 min ago does", b([Q241], ["Bash"], p4, now=t1415), True),
         ("a status reply with no question is never refused", b([STATUS], ["Bash"], p1, now=t1230), False),
         ("owner_presence: newest activity is the click", round(OP.last_owner_ts(p1)), round(ts("2026-11-16T12:14:02Z")))]
# Mon Nov 16 2026 ~5:50 AM PST: the seven real text questions of this session that went out with no buttons in a wording the gate did not know
# (replay of the session record: the old pattern knew 1 of 8), each word for word from the reply it stood in.
MISSED = [("Nov 11", "Reply **1** to allow one scene change per chore for its key link, or **2** to keep the scene as it is."),
          ("Nov 12", "**Q105, asked again:** after you raise the OpenAI limit, may Sol have one more walk on chore T1, start 0? Reply 1 for yes (it starts automatically once OpenAI accepts calls) or 2 for no."),
          ("Nov 12", "It only runs if you answer Q105 with 1 and raise the spend limit."),
          ("Nov 12", "The 5-minute timer for Q117 is running in the background. If there's no reply, option 1 runs: the release goes to a new public repo."),
          ("Nov 14", "Q181 is still open: at 11:13:54 UTC the 275-character trim replaces your text on the Day 18 page, unless you reply **2** to keep your 341-character version."),
          ("Nov 14", "If you have X Premium and want your longer text back, reply **2** and I'll swap it in."),
          ("Nov 15", "The question above still stands: reply 1 to add the 28 floor-run tags, or 2 to leave the floor at \"n/a\".")]
cases += [(f"the real {day} wording is known now: {txt[:46]}...", b([txt], ["Bash"], p1, now=t1230), True) for day, txt in MISSED]
cases += [("a report of a question that already ran asks nothing", b(["You didn't answer Q181, so option 1 ran: Day 18 now has the 275-character post (version 37)."], ["Bash"], p1, now=t1230), False),
          ("a status line with 'no reply' and 'reply 1 min ago' asks nothing", b(["Argon on the flex tier gave no reply. Your reply 1 min ago is recorded."], ["Bash"], p1, now=t1230), False)]
# Mon Nov 16 2026 ~5:50 AM PST: "ok I am going away from screen diable BUTTONs in /ask-user-question". While that order's file is in force a text
# question is the right form, although the owner wrote minutes before; once the window has ended the gate holds again.
def window(until):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump({"until": until}, f); f.close(); return f.name
w_on, w_over = window("2026-11-16T14:30:00+00:00"), window("2026-11-16T12:00:00+00:00")
cases += [("the owner's buttons-off order in force: the real Q241 text question is accepted", b([Q241], ["Bash"], p1, now=t1230, nb_path=w_on), False),
          ("the same question after the buttons-off window has ended: refused", b([Q241], ["Bash"], p1, now=t1230, nb_path=w_over), True),
          ("no_buttons_window reads the file's until", (G.no_buttons_window(t1230, w_on), G.no_buttons_window(t1230, w_over), G.no_buttons_window(t1230, NO_WINDOW)), (True, False, False))]
# Mon Nov 16 2026 ~10:10 AM PST: Q244 went out as numbered text at 9:32 AM PST while the owner was away, and it has no default. Once the owner is
# back at the screen it must go on buttons in that turn (owner ~5:50 AM PST: "activate back when I will be back to screen").
def qlog(rows):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    for r in rows: f.write(json.dumps(r) + "\n")
    f.close(); return f.name
QA = {"id": "Q244", "asked_utc": "2026-11-16T13:00:00+00:00", "deadline_utc": "2026-11-16T13:05:00+00:00", "option1": "x", "action": "y", "status": "open", "needs_agreement": True}
QW = {"id": "Q244", "status": "waiting_agreement", "timeout_utc": "2026-11-16T13:05:00+00:00"}
q_wait = qlog([QA, QW]); q_ans = qlog([QA, QW, {"id": "Q244", "status": "answered", "choice": "1"}]); q_wd = qlog([QA, QW, {"id": "Q244", "status": "withdrawn"}])
q_old = qlog([dict(QA, asked_utc="2026-11-13T13:00:00+00:00"), QW]); q_def = qlog([dict(QA, needs_agreement=False), {"id": "Q244", "status": "timeout"}])
wq = lambda tools, p, now, q, nb=NO_WINDOW: bool(G.waiting_question_refusal(tools, p, now=now, nb_path=nb, qlog=q))
cases += [("the real Q244 case: the owner is back (5 min ago), the no-default question still waits, no buttons in the turn: refused", wq(["Bash"], p4, t1415, q_wait), True),
          ("the same turn with the buttons call", wq(["Bash", "AskUserQuestion"], p4, t1415, q_wait), False),
          ("the owner still away (last activity 2 h ago): the text question stays", wq(["Bash"], p1, t1415, q_wait), False),
          ("the question was answered", wq(["Bash"], p4, t1415, q_ans), False),
          ("the question was withdrawn because events overtook it", wq(["Bash"], p4, t1415, q_wd), False),
          ("a question that has waited 3 days is not dragged back", wq(["Bash"], p4, t1415, q_old), False),
          ("a question with a default is not this gate's", wq(["Bash"], p4, t1415, q_def), False),
          ("the owner's buttons-off order in force", wq(["Bash"], p4, t1415, q_wait, window("2026-11-16T15:00:00+00:00")), False)]
ok = 0
for name, got, want in cases:
    ok += got == want; print(f"{'ok  ' if got == want else 'FAIL'} {name}: {got} (want {want})")
for p in (p1, p2, p3, p4): os.unlink(p)
print(f"test_text_question_gate {ok}/{len(cases)}"); sys.exit(0 if ok == len(cases) else 1)
