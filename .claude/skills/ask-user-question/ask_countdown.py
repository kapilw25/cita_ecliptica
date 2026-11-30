#!/usr/bin/env python3
"""ask_countdown.py: a DETERMINISTIC 5-minute countdown for owner decisions (owner order 2026-11-09 ~10:55 UTC: "I waited for 5 mins, why
/ask-user-question is not moving ahead with first, recommended choice >> FIX it NOW >> add some .../ask-user-question/<code_file>.py or .sh to make
the countdown deterministic").

Why code: an AskUserQuestion button dialog blocks the whole turn until a click, so no timer can fire while it is open (2026-11-09: the owner
waited 5 min on the dead-probes question and nothing ran). A timed decision is therefore a NUMBERED TEXT question in the reply plus this timer:

  python3 ask_countdown.py ask Q12 --option1 "Stop them + robot pre-proof" --action "stop C s0, D s1, F s0; pre-proof B, E" [--seconds 300]
      run with run_in_background. Records logs/handover/questions.jsonl, prints the deadline line for the reply, sleeps to the deadline, then:
      no answer recorded -> prints "TIMEOUT Q12: RUN OPTION 1 NOW: <action>" (the session wakes on the exit and runs it);
      answered          -> prints "ANSWERED Q12: <choice>".
  python3 ask_countdown.py answer Q12 "2"          the owner replied (any reply naming an option); the timer then does nothing
  python3 ask_countdown.py ran Q12 "what was run"  option 1 (or the owner's pick) has been carried out
  python3 ask_countdown.py open                    exit 1 when a question is past its deadline and neither answered-and-ran nor ran;
                                                    hawk_check.py turns that into a FINDING on every stop, so a timeout cannot be ignored
"""
import argparse, datetime as dt, json, os, sys, time
LOG = "/workspace/dataset-bench-lab/logs/handover/questions.jsonl"
now = lambda: dt.datetime.now(dt.timezone.utc).replace(microsecond=0)

def _answer_is_for(cur, row):
    """True when the answer already on record belongs to the ask in `row`: it was recorded after that ask, or at most 120 s before it.
    Real case Mon Nov 16 2026 9:51 AM PST (TEST3): the answer row was written in the same second as the ask and landed in the log BEFORE the
    ask's own 'open' row; load() let the later 'open' row overwrite the status, and the tool printed 'TIMEOUT ... RUN OPTION 1 NOW' against a
    recorded answer. test_ask_countdown.py T2 failed for the same reason (the answer after 3 s beat the ask's first write). An older answer
    (a question asked again later) is still reset by the new ask."""
    try:
        a = dt.datetime.fromisoformat(cur.get("answered_utc") or cur.get("ran_utc")); q0 = dt.datetime.fromisoformat(row["asked_utc"])
        return (q0 - a).total_seconds() <= 120
    except (TypeError, ValueError, KeyError): return False


def load():
    q = {}
    try:
        for line in open(LOG):
            r = json.loads(line); cur = q.setdefault(r["id"], {})
            if r.get("status") == "open" and cur.get("status") in ("answered", "ran") and _answer_is_for(cur, r): r = {k: v for k, v in r.items() if k != "status"}
            cur.update(r)
    except (OSError, ValueError): pass
    return q

def put(r):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f: f.write(json.dumps(r) + "\n")

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
a = sp.add_parser("ask"); a.add_argument("id"); a.add_argument("--option1", required=True); a.add_argument("--action", required=True); a.add_argument("--seconds", type=int, default=300); a.add_argument("--buttons", action="store_true"); a.add_argument("--needs-agreement", action="store_true"); a.add_argument("--now", default="")
b = sp.add_parser("answer"); b.add_argument("id"); b.add_argument("choice")
w_ = sp.add_parser("withdraw"); w_.add_argument("id"); w_.add_argument("why")
c = sp.add_parser("ran"); c.add_argument("id"); c.add_argument("what")
sp.add_parser("open"); sp.add_parser("present")
A = ap.parse_args()

PRESENT_S = 1800


def last_owner_utc():
    """2026-11-09 ~23:35 UTC (owner ~23:22 UTC: "Without buttons I am not sure how to give you answer ?"): time of the owner's last own message in the
    newest session transcript. Skips tool results, system notices (<...>), hook feedback and HAWK ORDER sidecar messages, which are not the owner typing."""
    import glob
    fs = sorted(glob.glob(os.path.expanduser("~/.claude/projects/-workspace-dataset-bench-lab/*.jsonl")), key=os.path.getmtime)
    # 2026-11-11 13:44 UTC: the newest transcript was a hawk-brain `claude -p` session (cd1e3c10, prompt at 13:43), read as the owner typing,
    # so Q77 was refused as 'owner at the screen' while the owner last wrote at 10:44. Read THIS session's transcript when its id is known.
    _own = os.path.expanduser(f"~/.claude/projects/-workspace-dataset-bench-lab/{os.environ.get('CLAUDE_CODE_SESSION_ID', '')}.jsonl")
    if os.environ.get("CLAUDE_CODE_SESSION_ID") and os.path.exists(_own): fs = [_own]
    if os.environ.get("ASK_COUNTDOWN_TRANSCRIPT"): fs = [os.environ["ASK_COUNTDOWN_TRANSCRIPT"]]   # tests
    last = None
    for f in fs[-1:]:
        for line in open(f, errors="ignore"):
            try: r = json.loads(line)
            except ValueError: continue
            # Mon Nov 16 2026 ~4:06 AM PST: the owner typed "'Chore films' is so messed up ..." at 3:58 AM while a turn was running. Such a
            # message is stored as an attachment row (queued_command, origin kind human), not as a user row, so this function answered
            # "owner last wrote 21.8 min ago", Q240 went out as text, and the owner wrote "this is not acceptable, i want you to INVOKE BUTTONs".
            _att = r.get("attachment") or {}
            if r.get("type") == "attachment" and _att.get("type") == "queued_command":
                if (_att.get("origin") or {}).get("kind") == "human" or _att.get("humanTurn") is True:
                    last = _att.get("timestamp") or r.get("timestamp") or last
                continue
            if r.get("type") != "user" or r.get("isMeta") or r.get("isCompactSummary"): continue
            c = (r.get("message") or {}).get("content")
            # a click on a button question is the owner at the screen too (Mon Nov 16 2026: the owner clicked Q240 at 12:14 UTC, Q241 went out as
            # text at 12:30 UTC, and the owner wrote "why are you NOT INVOKIng BUTTONs? via /ask-user-question")
            if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" and ("questions have been answered" in json.dumps(x.get("content", ""))
                                           or "The user answered" in json.dumps(x.get("content", ""))) for x in c):
                last = r.get("timestamp") or last; continue
            txt = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
            t = (txt or "").strip()
            if not t or t.startswith("<") or t.startswith("Stop hook feedback") or t.startswith("HAWK ORDER") or "[SYSTEM NOTIFICATION" in t[:200]: continue
            last = r.get("timestamp") or last
    return dt.datetime.fromisoformat(last.replace("Z", "+00:00")) if last else None


WITHDRAW_BAD = ("gate", "refus", "decides", "already decide", "no fair")


def withdraw_refusal(why, owner_present, buttons_on):
    """'' = may withdraw; else the refusal. Wed Nov 25 2026 (Q452): while the owner is present with buttons on, only a question events overtook
    may be withdrawn ("overtaken: <event>"); a gate that refused one option or a rule the owner could change is never a reason."""
    if not (owner_present and buttons_on): return ""
    w = (why or "").strip().lower()
    if not w.startswith("overtaken:") or any(b in w for b in WITHDRAW_BAD):
        return ("REFUSED: the owner is at the screen with buttons on, so post the question on buttons. If a gate refused an option, rewrite that "
                "option; if a standing rule seems to decide it, the owner may change the rule, so ask. Withdraw only a question that events "
                "overtook, with the reason starting 'overtaken: <the event>'.")
    return ""


def _present_now():
    try:
        t = last_owner_utc()
        return t is not None and (now() - t).total_seconds() <= PRESENT_S
    except Exception:
        return False


def _buttons_off():
    try: return time.time() < dt.datetime.fromisoformat(json.load(open("/workspace/dataset-bench-lab/logs/handover/no_buttons_until.json"))["until"].replace("Z", "+00:00")).timestamp()
    except (OSError, ValueError, KeyError): return False


if A.cmd == "present":
    lo = last_owner_utc(); print(f"owner last wrote {lo:%H:%M:%S} UTC, {(now() - lo).total_seconds() / 60:.1f} min ago" if lo else "no owner message found"); sys.exit(0)

if A.cmd == "ask":
    _lo = last_owner_utc(); _t = dt.datetime.fromisoformat(A.now) if A.now else now()
    _nb_on = False
    try: _nb_on = time.time() < dt.datetime.fromisoformat(json.load(open("/workspace/dataset-bench-lab/logs/handover/no_buttons_until.json"))["until"]).timestamp()   # owner 2026-11-10 ~10:10 UTC: no buttons for 16 h
    except (OSError, ValueError, KeyError, NameError): _nb_on = False
    # window 30 min since Mon Nov 16 2026 ~4:35 AM PST (was 10): the owner was at the screen 16 to 20 min after their last message and asked
    # for buttons; the 2 h case of Nov 8 (a button question sent to an absent owner) stays outside it
    if _lo and (_t - _lo).total_seconds() < PRESENT_S and not A.buttons and not _nb_on:   # owner at the screen: the same question must also go out as AskUserQuestion buttons
        print(f"REFUSED {A.id}: the owner wrote {(_t - _lo).total_seconds() / 60:.0f} min ago ({_lo:%H:%M} UTC), so they are at the screen; post the question with the "
              "AskUserQuestion buttons too, then run ask again with --buttons (owner 2026-11-09 ~23:22 UTC: 'Without buttons I am not sure how to give you answer')"); sys.exit(3)
    # 2026-11-13 ~18:08 UTC owner: "That's so stuoid. For scripted robot, you can change anything. Only for Benchmarks you can not change the frozen
    # env", and "why simple run 'maximum variants on only 1 chore a time, till the current chore, task-chain passes end2end for scripted_robot' is
    # not enough for you?" Q153/Q154 asked permission for two T3 robot-code fixes (stn5, place drop log) and chore T3 waited ~3.5 h. A question whose
    # option 1 or action is only about changing or running the scripted robot is refused: build it, run it, report it. Benchmark questions pass.
    import re as _re
    _rt = (A.option1 + " " + A.action).lower()
    # 2026-11-13 ~19:52 UTC owner: "Why question [unfreeze env T3: install kdeep, stop T3 chains 66 67 68 69] was needed?" A standing order (plan-note row
    # 'T3 standing order: build, unfreeze, break, stop, run anything until both starts pass') now covers stops and unfreezes: asking the owner to type
    # stop or unfreeze words for the focus chore is refused too.
    _robot = _re.search(r"robot (code|fix|change|variant)|scripted.robot|parity_t\d|t\d+_skills|variant token|new t\d+ code|unfreeze env|stance fix|drop log|stop t\d+ (chains?|runs?)|kill_by_tag|send exactly", _rt)
    _bench = _re.search(r"benchmark|\bwalks?\b|overlay|grader|model run|frozen env for", _rt)
    if _robot and not _bench:
        print(f"REFUSED {A.id}: scripted-robot changes and runs are never asked (owner 2026-11-13: 'For scripted robot, you can change anything. Only for "
              f"Benchmarks you can not change the frozen env'). Matched '{_robot.group(0)}': build it, launch it through the chore daemon, report the result."); sys.exit(4)
    # owner Q156 (button 2026-11-14 ~08:12 UTC, 'Focus-first + memory fill'), after Q155 offered T7 walks for a free slot: "why are you diverging again
    # and again? spreading GPU resources ... why are you not spinning up as many VARIATIONs for current CHORE's scripted_robot building?" A question
    # whose option 1 or action runs a chore other than robot_focus.json focus_chore is refused: spare GPU goes to focus-chore robot variants.
    try: _fcs = str(json.load(open("/workspace/dataset-bench-lab/logs/handover/robot_focus.json")).get("focus_chore") or "").upper()
    except (OSError, ValueError): _fcs = ""
    _named = {f"T{n}" for n in _re.findall(r"(?:^|[^a-z0-9])t(\d{1,2})(?![0-9])", _rt)}
    if _fcs and _named - {_fcs}:
        print(f"REFUSED {A.id}: option 1 runs chore(s) {sorted(_named - {_fcs})}, not the focus chore {_fcs} (owner Q156 2026-11-14: 'why are you diverging "
              f"again and again? spreading GPU resources'). Spare GPU goes to {_fcs} robot variants: enqueue them (hawk/variant_enqueue.py), never ask."); sys.exit(4)
    if A.now: print(f"TEST {A.id}: not refused at {_t:%H:%M} (owner last wrote {_lo:%H:%M} UTC)" if _lo else "TEST: no owner message"); sys.exit(0)
    t0 = now(); dl = t0 + dt.timedelta(seconds=A.seconds)
    # 2026-11-10 ~11:40 UTC incident (Q46): the owner wrote "once agreed update the decision here" and a 5-minute timeout recorded it as decided.
    # A question that needs the owner's agreement has NO default: --needs-agreement (or "once agreed" / "after you agree" in the texts) makes the
    # timeout wait instead of "RUN OPTION 1", and `ran` refuses it until an owner answer is recorded.
    # 2026-11-11 ~20:30 UTC owner: "Is even a single chore completed? ... why are you still working on multiple chores?" Q77 (T10->T1) and Q80
    # (T1->T3) moved the focus chore on a 5-minute timeout, so 3 chores were touched in one day and none finished. A focus move is now the
    # owner's call only: any question whose option 1 or action changes focus_task (or "move focus") gets NO default on timeout.
    _focus = any(w in (A.option1 + " " + A.action).lower() for w in ("focus_task", "move focus", "focus moves", "focus to chore"))
    if _focus:   # 2026-11-11 ~20:45 UTC owner: the focus chore lives in bench/hospital/owner_rules.json and only the owner changes it, by hand
        print(f"REFUSED {A.id}: the focus chore is set only by the owner, by hand, in papers/p03-spatial-agent-bench/bench/hospital/owner_rules.json (focus_chore); no question may move it"); sys.exit(2)
    _na = A.needs_agreement or _focus or any(w in (A.option1 + " " + A.action).lower() for w in ("once agreed", "after you agree", "needs agreement", "owner agreement"))
    put({"id": A.id, "asked_utc": t0.isoformat(), "deadline_utc": dl.isoformat(), "option1": A.option1, "action": A.action, "status": "open", "needs_agreement": _na})
    print((f"ASKED {A.id}: NO DEFAULT. It waits for the owner's answer; at {dl:%H:%M} UTC the timer only reminds, option 1 does NOT run ({A.option1})." if _na else f"ASKED {A.id}: no answer by {dl:%H:%M} UTC runs option 1 ({A.option1})."), flush=True)
    while now() < dl:
        time.sleep(min(15, max(1, (dl - now()).total_seconds())))
        if load().get(A.id, {}).get("status") in ("answered", "ran", "withdrawn"): break
    r = load().get(A.id, {})
    # Fri Nov 20 2026 ~10:50 PM PST incident (Q382): the owner wrote "do NOT be in rush to change TITLE names" and the lead withdrew Q382,
    # but the running timer only stopped on answered/ran, so at its deadline it wrote status "timeout" over the withdrawal and the hawk
    # demanded "RUN OPTION 1" (a retitle the owner had just refused). A withdrawn question now stops its timer quietly, like an answer.
    if r.get("status") == "withdrawn":
        print(f"WITHDRAWN {A.id}: {r.get('why_withdrawn', '')}"); sys.exit(0)
    if r.get("status") in ("answered", "ran"):
        print(f"ANSWERED {A.id}: {r.get('choice') or r.get('what')}"); sys.exit(0)
    if r.get("needs_agreement"):
        put({"id": A.id, "status": "waiting_agreement", "timeout_utc": now().isoformat()})
        print(f"TIMEOUT {A.id}: NO DEFAULT. This question needs the owner's agreement ('once agreed'), so option 1 does NOT run; "
              f"keep waiting and ask again in plain words."); sys.exit(0)
    put({"id": A.id, "status": "timeout", "timeout_utc": now().isoformat()})
    print(f"TIMEOUT {A.id}: no owner answer by {dl:%H:%M} UTC. RUN OPTION 1 NOW: {A.action} "
          f"(then: ask_countdown.py ran {A.id} \"<what ran>\"; a later owner answer can still reverse it)"); sys.exit(0)
elif A.cmd == "withdraw":
    # Mon Nov 16 2026: a question the events have overtaken (Q242: the walk hold it asked about ended by itself at the proof) had no way to be closed;
    # it stayed 'waiting_agreement' for ever. A withdrawn question is not answered and not run: the row says why it no longer needs an answer.
    _w = load().get(A.id, {})
    if not _w: print(f"REFUSED: no question {A.id}"); sys.exit(1)
    if _w.get("status") in ("answered", "ran"): print(f"REFUSED: {A.id} is already {_w.get('status')}"); sys.exit(1)
    if len(A.why.split()) < 6: print("REFUSED: give the reason in a full sentence (what happened that made the question moot)"); sys.exit(1)
    # Wed Nov 25 2026 ~10:40 AM PST (owner: "Why are not asking questions again ? With Buttons ON /ask-user-question"): Q452 (start Sol and
    # Terra top setting now vs wait) was withdrawn before it reached the owner, who was at the screen with buttons on. The reason given: a
    # question gate refused the 'wait' option and R29 'already decides it'. A gate refusing one option means rewrite that option; a rule the
    # owner may change is the owner's call. While the owner is present and buttons are on, only a question that events overtook may be
    # withdrawn, and the reason must say so ("overtaken: <the event>"), never a gate refusal or a rule that "decides" it.
    _r = withdraw_refusal(A.why, _present_now(), not _buttons_off())
    if _r: print(_r); sys.exit(1)
    put({"id": A.id, "status": "withdrawn", "why_withdrawn": A.why, "withdrawn_utc": now().isoformat()}); print(f"withdrawn {A.id}: {A.why}")
elif A.cmd == "answer":
    put({"id": A.id, "status": "answered", "choice": A.choice, "answered_utc": now().isoformat()}); print(f"recorded answer {A.id}: {A.choice}")
    # Mon Nov 16 2026: the Q232 answer (1:02 AM PST) named T5 and T8, which made six hand-written robot notes older than an owner decision.
    # sync_numbers.py then refused every run (STALE_HAND_INPUT) 40 times in 52 minutes before the check loop said so. The same check now
    # runs the moment an answer is recorded, so the stale notes are named in that turn.
    try:
        import subprocess
        _p = subprocess.run([sys.executable, "/workspace/dataset-bench-lab/papers/p03-spatial-agent-bench/bench/hospital/robot_cells.py", "--check"], capture_output=True, text=True, timeout=60)
        if _p.returncode:
            for _l in _p.stdout.strip().splitlines(): print("STALE NOW (refresh it in this turn or the number sync stops): " + _l)
        else: print("stale-input check after this answer: none")
    except Exception as _e: print(f"stale-input check not run: {type(_e).__name__}")
elif A.cmd == "ran":
    _r = load().get(A.id, {})
    if _r.get("needs_agreement") and _r.get("status") != "answered":
        print(f"REFUSED {A.id}: it needs the owner's agreement and no answer is recorded; a timeout is not agreement"); sys.exit(2)
    put({"id": A.id, "status": "ran", "what": A.what, "ran_utc": now().isoformat()}); print(f"recorded {A.id} ran: {A.what}")
else:
    late = []
    for k, r in load().items():
        if r.get("status") in ("open", "timeout") and dt.datetime.fromisoformat(r["deadline_utc"]) < now() - dt.timedelta(seconds=60):
            late.append(f"{k} ({r['status']}, deadline {r['deadline_utc'][11:16]} UTC): run option 1 '{r['option1']}': {r['action']}")
    print("\n".join(late) if late else "no question past its deadline")
    sys.exit(1 if late else 0)
