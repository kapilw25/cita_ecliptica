#!/usr/bin/env python3
"""Stop hook: a reply that proposes a change in prose is sent back to become an /ask-user-question.

Owner order 2026-10-27: "build HOOK, any sentence that proposes a change, calls /ask-user-question SKILL". Twice in one
hour a reply ended with a suggestion ("To get under $7, we'd have to add one of those limits ...") and work moved on
without the owner's input. This hook reads the turn from the transcript: if the last reply holds a proposal sentence and
no AskUserQuestion was called in that turn, it blocks the stop and tells Claude to ask with the tool, each option with
its pro and con. stop_hook_active (a second pass) is let through, so it never loops.

    echo '{"transcript_path": "...jsonl", "stop_hook_active": false}' | python3 proposal_guard.py
"""
import json, os
import re
import sys

PATTERNS = [
    r"\bwe(?:'d| would) (?:have|need) to\b", r"\bwe could\b", r"\bwe should\b", r"\bshould we\b", r"\bshall i\b",
    r"\bshould i\b", r"\bi (?:would |'d )?recommend\b", r"\bmy recommendation\b", r"\bi suggest\b", r"\bi propose\b",
    r"\bif you (?:want|meant|prefer|like)\b", r"\bwant me to\b", r"\blet me know if\b", r"\btell me (?:if|whether|and)\b",
    r"\bsay (?:the word|go|yes)\b", r"\bi can (?:add|build|run|switch|change|set|lay|launch|start|make)\b",
    r"\bthe (?:fix|option|alternative) (?:is|would be) to\b", r"\binstead,? (?:we|i) (?:could|can|would)\b",
    # pending decisions listed in prose (owner, 2026-10-27: "you hid the decision making again in PILE of TEXT")
    r"\bdecisions?\b.{0,40}\b(?:wait|waits|waiting|open|pending|left|remain|remaining)\b", r"\bwhether to\b",
    r"\b(?:wait|waits|waiting) (?:on|for) (?:you|your|the owner)\b", r"\b(?:still|left) open\b", r"\bopen questions?\b",
    r"\b(?:your|the owner's) (?:call|decision|ruling|pick|choice|answer|review|approval|go)\b", r"\bup to you\b",
    r"\byou (?:may|might) want to\b", r"\bdo you want\b", r"\bwould you like\b", r"\bneeds? (?:your|the owner's)\b",
    # an action handed to the owner in prose (owner 2026-11-14 ~11:00 PM PST: "why are you BURYing ACTIONs to do in PILE of TEXT?? again ?"): it goes out as buttons
    r"\bonly you can\b", r"\bfrom your (?:own )?(?:terminal|machine|mac|laptop)\b", r"\byou (?:need|have|will need) to (?:run|restart|click|upload|cancel|type|approve|allow)\b",
    r"\bplease (?:run|restart|type|upload|cancel|click)\b", r"\brestart (?:that|the|this) service\b", r"\bcancel both uploads\b",
    # an action parked on words the owner would have to type (owner Mon Nov 16 2026 ~1:27 AM PST: "invoke buttons, do not hide actions for me PILE of TEXT";
    # the real sentence: 'I have not stopped them, since you asked for pros and cons; say "stop the 2 copies" and they go')
    r"\bsay\s+[\"\u201c'\u2018][^\"\u201d'\u2019\n]{2,60}[\"\u201d'\u2019],?\s+and\s+(?:they|it|i|we|that|this)\b",
    r"\bi have not (?:stopped|started|launched|killed|run|queued|pushed) (?:it|them|these|those|that)\b[^.\n]{0,80}\b(?:since|because|as) you asked\b",
    r"\bon your (?:word|say-so|go-ahead)\b",
    # an owner action reworded to slip past the guard (owner Wed Nov 18 2026 ~10:20 AM PST: "Again you have hidden IMPORTANT STUFF in pile of TEXT,
    # rather than invoking BUTTONs"; the real reworded sentence: "Real balance alerts are waiting on two things from you: an OpenAI admin key, and
    # your Gemini balance from AI Studio."): anything still waiting on the owner goes out as buttons, never reworded
    r"\b(?:wait|waits|waiting) on .{0,40}\bfrom you\b", r"\b(?:one|two|three|\d+) things? (?:from|for) you\b",
    r"\b(?:add|create|put|paste) (?:an? |your )?[\w-]*\s?(?:admin )?(?:key|token|password|secret)\b",
    r"\byour [\w ]{0,30}\bbalance\b",
]
RX = re.compile("|".join(PATTERNS), re.I)


def turn_items(path):
    """Assistant text and tool names since the last genuine user message (tool results do not end a turn)."""
    texts, tools = [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        msg = e.get("message") or {}
        content = msg.get("content")
        if e.get("type") == "user":
            items = content if isinstance(content, list) else [{"type": "text", "text": content or ""}]
            if any(isinstance(i, dict) and i.get("type") != "tool_result" for i in items):
                texts, tools = [], []
        elif e.get("type") == "assistant" and isinstance(content, list):
            for i in content:
                if i.get("type") == "text" and i.get("text", "").strip():
                    texts.append(i["text"])
                elif i.get("type") == "tool_use":
                    tools.append(i.get("name", ""))
                    if i.get("name") == "Skill" and "ask-user-question" in json.dumps(i.get("input", {})):
                        tools.append("AskUserQuestion")
    return texts, tools


# Stakes words (owner 2026-10-29: "seems like click-bait"; 2026-10-30: "do NOT give me FALSE hallucinated answers, doing a
# scrub nurse work is not Life-Threatening or 24/7"). Broken twice, so code: a sentence that calls a task deadly or 24/7
# without a negation is sent back; name the measured harm event instead (e.g. "instrument off the tray").
STAKES = re.compile(r"\blife[- ]threatening\b|\b24/7\b|\b24 ?by ?7\b|\bcan kill\b|\bcould kill\b|\bsomeone (?:will|could|may) die\b|"
                    r"\bnever[- ]event\b|\bpatient (?:dies|could die|may die)\b", re.I)
NEGATE = re.compile(r"\bnot\b|n't\b|\bno\b|\bnever\b(?![- ]event)|\bdrop|\bwithout\b|\bfalse\b|\bwrong\b|\bisn't\b|\bnor\b|\bremov|\bgone\b|\bdelet|\bstrip|\brefus|\bset aside\b|\blabels?\b|\btags?\b", re.I)


def stakes_sentence(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        if STAKES.search(sent) and not NEGATE.search(sent) and not sent.lstrip().startswith(">"):
            return sent.strip()[:300]
    return None


# Lazy skips (owner 2026-10-30: "You can not just say Gemini Argon4 blocked? record ... as LAZY skips. What's the FIX?").
# A reply that calls a run or model blocked / skipped / stuck / refused / unable must also give the fix.
LAZY = re.compile(r"\b(blocked|skipped|skip it|stuck|refused|unable to (?:run|finish|continue)|can(?:no|')t (?:run|finish|continue))\b", re.I)
LAZY_OK = re.compile(r"\b(not|no longer|un)[- ]?(blocked|stuck)\b|\b(nothing|none|no run|no job)\b[^.]{0,20}\b(blocked|stuck|skipped)\b|\bfix(?:ed|es|ing)?\b|\bcause\b|\bbecause\b", re.I)


# Lazy shortcut (owner 2026-11-01: "build some character to NEVER ACCEPT lazy shortcuts"): a reply that raised a limit
# (timeout, retries, cap, band) must also name the cause found from evidence AND a web source; otherwise it is a guess
# dressed as a fix (the 2026-10-31 Gemini 600 -> 1800 s change hid an idle TCP drop). See speedup-n-stay-hungry.
SHORTCUT = re.compile(r"\b(rais(?:e|ed|ing)|increas(?:e|ed|ing)|extend(?:ed|ing)?|bump(?:ed)?|doubl(?:e|ed)|lengthen(?:ed)?)\b[^.]{0,40}\b(time ?limit|timeout|limit|retries|retry count|tries|cap|band|wait)\b", re.I)
SHORTCUT_OK = re.compile(r"\bcause\b[^.]{0,200}(https?://|\]\(http)|(https?://|\]\(http)[^\n]{0,400}\bcause\b|\b(revert(?:ed|ing)?|not the fix|lazy)\b", re.I | re.S)


def shortcut_sentence(text):
    if SHORTCUT_OK.search(text): return None
    for sent in re.split(r"(?<=[.!?])\s+|\n", text):
        if SHORTCUT.search(sent): return sent.strip()[:300]
    return None


def lazy_sentence(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    if LAZY_OK.search(text): return None              # the reply names a cause or a fix somewhere
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        if LAZY.search(sent): return sent.strip()[:300]
    return None


# Gaps (owner 2026-11-07, after "There is no Milestone 1 video for T10 on the v21 tab ... have no film and no entry on that page"
# ended a turn with no build and no question): a sentence that says something the owner looks at is missing, without a build verb,
# blocks the stop unless AskUserQuestion was called (checked before this runs).
GAP_NOUN = r"(?:film|video|clip|entry|entries|page|tab|row|table|chart|figure|plot|panel|section|link)s?"
GAP = re.compile(r"\b(?:there is no|there are no|has no|have no|no|without|missing|lacks?|not on|not shown on|not listed on)\b[^.\n]{0,50}?\b" + GAP_NOUN + r"\b"
                 r"|\b" + GAP_NOUN + r"\b[^.\n]{0,40}\b(?:missing|not built|not published|not shown|does not exist|doesn't exist|is absent)\b"
                 r"|\bexists? only in\b", re.I)
GAP_OK = re.compile(r"\b(?:built|building|launched|started|added|adding|now (?:shows|has|lists)|published|queued|in progress)\b", re.I)


def gap_sentence(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        if GAP.search(sent) and not GAP_OK.search(sent):
            return sent.strip()[:300]
    return None


def proposal_sentence(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        if RX.search(sent):
            return sent.strip()[:300]
    return None


def loop_down():
    """2026-11-03 (a rule broken twice becomes code): the 20-min check loop (bench/hospital/check_loop.sh) exits on every finding to
    wake the session, and the session must restart it. Twice on 11-03 it stayed down after its exit was read (08:48-10:30 and
    11:11-11:40 UTC). While lane jobs run and no check_loop.sh process is alive, the stop is blocked once. Returns the job count or 0."""
    import os
    loop, lanes = False, 0
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            a = open(f"/proc/{d}/cmdline", "rb").read().replace(b"\0", b" ").decode("utf-8", "replace")
        except OSError:
            continue
        w = a.split()
        if len(w) > 1 and w[0].endswith("bash") and w[1].endswith("check_loop.sh"):   # the loop itself, not a shell that mentions it
            loop = True
        if a.lstrip().startswith(("/bin/bash ./lane_run", "bash ./lane_run", "/bin/bash lane_run")) and " --tag " in a:
            lanes += 1
    return 0 if loop else lanes


# 2026-11-11 ~00:30 UTC: the lead wrote that M1 run r73 was "heading for a false failure" from 2 missed picks at call 6 of 12; r73 then
# PASSED in 8 calls. An outcome stated for a run still in progress is a guess (speedup skill: "promise ... before the risky step has passed").
PREDICT = re.compile(r"\b(?:heading for|headed for|is going to|about to|on (?:its|the) way to|bound to|will surely)\s+(?:a\s+)?(?:false\s+|real\s+)?(?:fail|pass|succeed)\w*", re.I)
PREDICT_RUN = re.compile(r"\b(?:run|test|probe|walk|proof|r\d{2,3}|p[A-Z]\d)\b", re.I)


def predict_sentence(text):
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        if PREDICT.search(sent) and PREDICT_RUN.search(sent) and not re.search(r"\b(?:was|wrongly|wrong that|i said)\b", sent, re.I):
            return sent.strip()[:300]
    return None



# 2026-11-11 ~03:15 UTC: a reply linked overleaf/v2_cvpr27_benchmarks/openreview_enrollment.md; the owner's viewer resolves links from the
# repo root /workspace/dataset-bench-lab and showed "Can't read this file" (the file lives under papers/p03-spatial-agent-bench/).
LINK_ROOT = "/workspace/dataset-bench-lab"
LINK_RX = re.compile(r"\]\(([^)\s]+)\)")


def broken_link(text):
    for m in LINK_RX.finditer(text):
        t = m.group(1)
        if re.match(r"^(https?:|mailto:|#)", t): continue
        t = re.sub(r"#.*$", "", t); t = re.sub(r":\d+(-\d+)?$", "", t)
        if not t: continue
        path = t if t.startswith("/") else os.path.join(LINK_ROOT, t)
        if not os.path.exists(path): return m.group(1)
    return None


HIDDEN_STATE = os.environ.get("PROPOSAL_GUARD_STATE", "/workspace/dataset-bench-lab/logs/handover/proposal_guard_state.json")
HIDDEN_MAX, HIDDEN_TURN_MAX, HIDDEN_WINDOW_S = 2, 3, 900


def may_block_again(path, sentence, now=None, state_path=None):
    """True (and counted) while this sentence has been blocked fewer than HIDDEN_MAX times and this transcript fewer than HIDDEN_TURN_MAX
    times in the last HIDDEN_WINDOW_S seconds. An unreadable state file allows the block; an unwritable one refuses it (never an endless loop)."""
    import hashlib, time
    now = time.time() if now is None else now; sp = state_path or HIDDEN_STATE
    try: st = json.load(open(sp))
    except (OSError, ValueError): st = {}
    rows = [r for r in st.get(path, []) if now - r[0] < HIDDEN_WINDOW_S]
    h = hashlib.md5(sentence.encode("utf-8", "replace")).hexdigest()[:12]
    if sum(1 for r in rows if r[1] == h) >= HIDDEN_MAX or len(rows) >= HIDDEN_TURN_MAX: return False
    rows.append([now, h]); st = {path: rows}
    try:
        with open(sp + ".tmp", "w") as f: json.dump(st, f)
        os.replace(sp + ".tmp", sp)
    except OSError: return False
    return True


HIDDEN_LEDGER = os.environ.get("PROPOSAL_GUARD_LEDGER", "/workspace/dataset-bench-lab/logs/handover/hidden_action_blocks.jsonl")


def record_block(sentence, continued, path=None):
    """Owner Mon Nov 16 2026 ~1:27 AM PST: "record ... as mistake repeated again and again". Every sentence this guard blocks is appended to
    logs/handover/hidden_action_blocks.jsonl with its time, so each repeat is counted by code and not from memory.
    `python3 proposal_guard.py --count` prints the total and the newest three."""
    import datetime as _dt
    try:
        with open(path or HIDDEN_LEDGER, "a") as f:
            f.write(json.dumps({"utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"), "sentence": sentence[:300], "continued_turn": bool(continued)}) + "\n")
    except OSError: pass


def count_blocks(path=None):
    try: rows = [json.loads(l) for l in open(path or HIDDEN_LEDGER) if l.strip().startswith("{")]
    except OSError: rows = []
    return rows


# A question sent as text while the owner is at the screen (owner Mon Nov 16 2026 ~4:10 and ~4:33 AM PST: "this is not acceptable, i want you to
# INVOKE BUTTONs /ask-user-question", "i need BUTTONs to answer INPUTs via /ask-user-question", "why are you NOT INVOKIng BUTTONs?"). Q240 and Q241
# went out as numbered text 8 and 16 minutes after the owner's last activity. The answer line of a text question gives it away.
# Mon Nov 16 2026 ~5:50 AM PST: a replay of this session's replies found 7 text questions that went out with no buttons in wordings the
# pattern did not know (it knew 1 of 8): "Reply **1** to allow ..., or **2** to keep", "Reply 1 for yes ... or 2 for no", "unless you
# reply **2**", "reply **2** and I'll swap it in", "reply 1 to add the 28 floor-run tags, or 2 to ...", "If there's no reply, option 1
# runs", "answer Q105 with 1". All seven are tested in test_text_question_gate.py.
TEXT_Q = re.compile(r"\bReply\s+\*{0,2}[1-4]\*{0,2}(?=\s*(?:[,.]|$|(?:or|to|for|and)\b))"
                    r"|\bNo (?:answer|reply)\b[^.\n]{0,60}\b(?:runs option 1|option 1 runs)\b"
                    r"|\bdo not answer by\b[^.\n]{0,40}\boption 1 runs\b"
                    r"|\banswer\s+Q\d+\w*\s+with\s+\*{0,2}[1-4]\b", re.I | re.M)
NO_BUTTONS = "/workspace/dataset-bench-lab/logs/handover/no_buttons_until.json"


def no_buttons_window(now=None, path=None):
    """True while the owner's text-only order is in force (logs/handover/no_buttons_until.json, the file g13_ask_owner_present.py and
    ask_countdown.py read). Owner Mon Nov 16 2026 ~5:50 AM PST: "ok I am going away from screen diable BUTTONs in /ask-user-question". Without
    this, a text question in that window was refused here (the owner had written minutes before) while g13 refused the buttons."""
    import datetime as _dt, time as _time
    try:
        until = _dt.datetime.fromisoformat(str(json.load(open(path or NO_BUTTONS))["until"]).replace("Z", "+00:00"))
    except (OSError, ValueError, KeyError, TypeError):
        return False
    if until.tzinfo is None: until = until.replace(tzinfo=_dt.timezone.utc)
    return (now if now is not None else _time.time()) < until.timestamp()


def text_question_refusal(texts, tools, path, now=None, nb_path=None):
    """'' or the reason: the turn's reply holds a text question, no AskUserQuestion call was made in the turn, and the owner was active inside
    the buttons window (owner_presence.PRESENT_S)."""
    if "AskUserQuestion" in tools: return ""
    m = TEXT_Q.search("\n".join(texts))
    if not m: return ""
    if no_buttons_window(now, nb_path): return ""
    try:
        import owner_presence as _OP
    except ImportError:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import owner_presence as _OP
    if now is None and os.environ.get("PROPOSAL_GUARD_NOW"): now = float(os.environ["PROPOSAL_GUARD_NOW"])
    here, age = _OP.present(path, now=now)
    if not here: return ""
    return (f"A question went out as text (\"{m.group(0)}\") while the owner is at the screen: their last message or click was {age / 60:.0f} min ago. "
            "Owner (Mon Nov 16 2026): \"i need BUTTONs to answer INPUTs via /ask-user-question\". Call AskUserQuestion now: one sentence for the "
            "question, short options, recommended first, each with its pro, con and the two lens lines; keep the ask_countdown.py timer beside it.")


QLOG = "/workspace/dataset-bench-lab/logs/handover/questions.jsonl"
WAITING_MAX_AGE_S = 12 * 3600


def waiting_question_refusal(tools, path, now=None, nb_path=None, qlog=None):
    """'' or the reason: the owner is at the screen (owner_presence.PRESENT_S), a question asked in the last 12 hours still waits for the owner's
    agreement with no default (ask_countdown.py --needs-agreement: status open or waiting_agreement), and the turn made no AskUserQuestion call.
    Owner Mon Nov 16 2026 ~5:50 AM PST: "disable BUTTONs in /ask-user-question and activate back when I will be back to screen". Real case: Q244
    went out as numbered text at 9:32 AM PST while the owner was away and has no default; nothing made the session put it on buttons once the
    owner is back, so it could stay in a pile of text. A question the events have overtaken is closed with `ask_countdown.py withdraw`."""
    import datetime as _dt, time as _time
    if "AskUserQuestion" in tools or no_buttons_window(now, nb_path): return ""
    q = {}
    try:
        for line in open(qlog or QLOG):
            try: r = json.loads(line)
            except ValueError: continue
            if isinstance(r, dict) and r.get("id"): q.setdefault(r["id"], {}).update(r)
    except OSError:
        return ""
    if now is None and os.environ.get("PROPOSAL_GUARD_NOW"): now = float(os.environ["PROPOSAL_GUARD_NOW"])
    t = now if now is not None else _time.time(); ids = []
    for i, r in sorted(q.items()):
        if r.get("needs_agreement") not in (True, "True") or r.get("status") not in ("open", "waiting_agreement") or str(i).startswith("TEST"): continue
        try: asked = _dt.datetime.fromisoformat(str(r.get("asked_utc")).replace("Z", "+00:00")).timestamp()
        except ValueError: continue
        if 0 <= t - asked <= WAITING_MAX_AGE_S: ids.append(str(i))
    if not ids: return ""
    try:
        import owner_presence as _OP
    except ImportError:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import owner_presence as _OP
    here, age = _OP.present(path, now=now)
    if not here: return ""
    return (f"The owner is at the screen (last message or click {age / 60:.0f} min ago) and {', '.join(ids)} still wait{'s' if len(ids) == 1 else ''} for the owner's "
            "agreement with no default. Owner (Mon Nov 16 2026): \"disable BUTTONs ... and activate back when I will be back to screen\". Put "
            f"{'it' if len(ids) == 1 else 'each'} on AskUserQuestion buttons in this turn (recommended option first, each option with its pro, con and "
            "the two lens lines), or close a question the events have overtaken with `ask_countdown.py withdraw <id> \"<why>\"`.")


def last_user_text(path):
    """text of the last genuine user message of the transcript (tool results are not one)"""
    last = ""
    for line in open(path, encoding="utf-8", errors="replace"):
        try: e = json.loads(line)
        except ValueError: continue
        if e.get("type") != "user": continue
        content = (e.get("message") or {}).get("content")
        items = content if isinstance(content, list) else [{"type": "text", "text": content or ""}]
        if any(isinstance(i, dict) and i.get("type") != "tool_result" for i in items):
            last = " ".join(str(i.get("text", "")) for i in items if isinstance(i, dict) and i.get("type") == "text")
    return last


MONEY_RX = re.compile(r"spend(?:ing)? limit|spend_limit|\bcut (?:us |them |it )?off\b|\bcut-?off\b|out of (?:credits?|money)|credits? (?:depleted|exhausted|ran out|left)|"
                      r"insufficient_quota|\bbilling\b|\btop(?:ped)? up\b|\bbalance\b|money (?:limit|cap|stop)", re.I)
TIME_RX = re.compile(r"\b\d{1,2}(?::\d\d)?\s?(?:AM|PM)\s?P[SD]T\b", re.I)
ACT_RX = re.compile(r"no action|nothing (?:for you )?to do|you (?:need|must|have) to|action needed|on (?:the )?buttons|already fixed|you fixed|you raised", re.I)


def money_time_refusal(texts, tools):
    """'' or the reason: a paragraph of the turn's reply names a money event (spend limit, cut-off, credits, billing, balance) without BOTH its California
    time and whether the owner must act. Wed Nov 18 2026 ~1:30 PM PST: 'the six Sol/Terra walks were cut off by OpenAI's organization spend limit, so I'm
    building their retry' was about the 6:00 AM PST cut-off the owner had fixed at 9:20 AM, but it named no time and no action, so the owner read a new
    emergency: "AGAIN ?? ... why are you not invoking BUTTONs to take immediate action? why this problem si repated againa nd again". A turn that asked
    on AskUserQuestion buttons passes (the money matter is on the buttons)."""
    if "AskUserQuestion" in tools: return ""
    for para in re.split(r"\n\s*\n|\n(?=\s*[-*\d]+[.)]?\s)", "\n".join(texts)):
        m = MONEY_RX.search(para)
        if m and not (TIME_RX.search(para) and ACT_RX.search(para)):
            return ("A money event is in the reply without its California time and whether the owner must act: \"" + para.strip()[:200] + "\". Owner (Wed Nov 18 2026 "
                    "~1:30 PM PST): \"why are you not invoking BUTTONs to take immediate action? why this problem si repated againa nd again\". Rewrite that paragraph with "
                    "the event's PST time and 'no action needed' (or what the owner must do), or put the money decision on AskUserQuestion buttons now.")
    return ""


def line_limit_refusal(texts, tools, path, user_text=None):
    """'' or the refusal: the turn's prompt is the owner's sync order ("Reply in at most 4 lines") and the final reply has more than 4 lines.
    Mon Nov 16 2026 2:30 PM PST: the reply to the sync order ran 10+ lines with bullets and a GPU block, because another stop check asked for a
    cause and a fix and nothing counted lines; the hawk flagged it at 2:42 PM PST. Not applied when the same prompt also carries the 30-minute
    report (its tables are ordered), when the turn asked the owner on buttons, or when the reply carries a numbered question block."""
    if not texts: return ""
    try: u = last_user_text(path) if user_text is None else user_text
    except OSError: return ""
    if "at most 4 lines" not in u or "standing 30-minute report" in u: return ""
    if "AskUserQuestion" in tools or re.search(r"^## Q\d+", texts[-1], re.M): return ""
    n = sum(1 for l in texts[-1].splitlines() if l.strip())
    if n <= 4: return ""
    return (f"The owner's sync order says 'Reply in at most 4 lines' and this reply has {n}. Rewrite it in at most 4 lines: the focus chore's grader line first, "
            "then only what changed; a cause and a fix go into one line each.")


def main():
    if sys.argv[1:] == ["--count"]:
        rows = count_blocks(); print(f"hidden-action sentences blocked so far: {len(rows)}")
        for r in rows[-3:]: print(f"  {r['utc']}  {r['sentence'][:160]}")
        return 0
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    path = data.get("transcript_path")
    if data.get("stop_hook_active"):
        # Mon Nov 16 2026 ~1:24 AM PST: "My recommendation: stop both copies. I have not stopped them ... say 'stop the 2 copies' and they go"
        # went out in a status reply and this guard said nothing, although 'my recommendation' is in PATTERNS. Cause: that reply was written
        # in a turn that continued after another stop hook's feedback, where stop_hook_active is true and this guard returned at once. The
        # owner: "invoke buttons, do not hide actions for me PILE of TEXT". The proposal check now runs in such a turn too; its own counter
        # (at most HIDDEN_MAX blocks per sentence, HIDDEN_TURN_MAX per transcript in 15 min) keeps it from looping, as the flag did.
        if not path: return 0
        try: texts, tools = turn_items(path)
        except OSError: return 0
        if not texts or "AskUserQuestion" in tools: return 0
        tq = text_question_refusal(texts, tools, path) or waiting_question_refusal(tools, path) or money_time_refusal(texts, tools) or line_limit_refusal(texts, tools, path)
        if tq and may_block_again(path, "TEXT_Q " + tq[:80]):
            record_block(tq[:200], True)
            print(json.dumps({"decision": "block", "reason": tq})); return 0
        hit = proposal_sentence("\n".join(texts))
        if hit and may_block_again(path, hit):
            record_block(hit, True)
            print(json.dumps({"decision": "block", "reason": (
                "An action or decision for the owner sits in the reply's text: \"" + hit + "\". Owner (Mon Nov 16 2026 ~1:27 AM PST): \"invoke buttons, "
                "do not hide actions for me PILE of TEXT use /ask-user-question\". Put it on AskUserQuestion buttons now (recommended option first, "
                "each option with its pro and con, the two lens lines), or, when it is a scripted-robot matter of the focus chore, do it and report it. "
                "If the sentence proposes nothing, send the same content reworded.")}))
        return 0
    if not path:
        return 0
    nl = loop_down()
    if nl:
        print(json.dumps({"decision": "block", "reason": (
            f"The 20-min check loop is not running while {nl} lane launchers are. Restart it before ending the turn, as a tracked "
            "background job (run_in_background): cd /workspace/dataset-bench-lab/papers/p03-spatial-agent-bench && bash bench/hospital/check_loop.sh "
            "2>&1 | grep -v -E \"Link T#.01|Paper floats|model info only\" | tail -n 12. (Rule broken twice on 2026-11-03; CLAUDE.md: a rule broken twice becomes code.)")}))
        return 0
    try:
        texts, tools = turn_items(path)
    except OSError:
        return 0
    if not texts:
        return 0
    tq = text_question_refusal(texts, tools, path) or waiting_question_refusal(tools, path) or money_time_refusal(texts, tools) or line_limit_refusal(texts, tools, path)
    if tq and may_block_again(path, "TEXT_Q " + tq[:80]):
        record_block(tq[:200], False)
        print(json.dumps({"decision": "block", "reason": tq}))
        return 0
    bl = broken_link("\n".join(texts))
    if bl:
        print(json.dumps({"decision": "block", "reason": (
            "Broken file link: \"" + bl + "\" does not exist from the repo root " + LINK_ROOT + " (the owner's viewer opens links from there). "
            "Link the full path from the repo root (papers/p03-spatial-agent-bench/...) or an absolute path, and send files the owner needs with SendUserFile.")}))
        return 0
    pr = predict_sentence("\n".join(texts))
    if pr:
        print(json.dumps({"decision": "block", "reason": (
            "Outcome guessed for a run still in progress: \"" + pr + "\". Report the measured state (calls used, steps passed, last call result) "
            "and give an outcome only from its END / GRADED line (2026-11-11: r73 was called a coming failure and passed).")}))
        return 0
    lz = lazy_sentence("\n".join(texts))
    if lz:
        print(json.dumps({"decision": "block", "reason": (
            "Lazy skip: \"" + lz + "\". Owner (2026-10-30): never report a run or model as blocked, skipped or refused "
            "without the cause and the fix. Find the cause with the cheapest check (provider limits, service tier, harness bug, "
            "run_validity.py), then rewrite the reply with 'cause:' and 'fix:'.")}))
        return 0
    sc = shortcut_sentence("\n".join(texts))
    if sc:
        print(json.dumps({"decision": "block", "reason": (
            "Lazy shortcut: \"" + sc + "\". Owner (2026-11-01): never accept a lazy shortcut; a raised limit, retry count, cap or "
            "band is not a fix. Answer the three questions of speedup-n-stay-hungry in the reply: cause (what every failure "
            "shares, from our logs), search (a web source for the symptom), fix (what removes the cause, with a number). Or revert the change.")}))
        return 0
    st = stakes_sentence("\n".join(texts))
    if st:
        print(json.dumps({"decision": "block", "reason": (
            "Stakes claim: \"" + st + "\". Owner (2026-10-30): \"do NOT give me FALSE hallucinated answers\"; a task is never "
            "called life-threatening, 24/7 or deadly unless the run measures that. Name only the measured harm event "
            "(e.g. 'instrument off the tray'). Reword the reply; if the word was a negation or the owner's quote, rephrase without it.")}))
        return 0
    if "AskUserQuestion" in tools:
        return 0
    gp = gap_sentence("\n".join(texts))
    if gp:
        print(json.dumps({"decision": "block", "reason": (
            "Gap reported and dropped: \"" + gp + "\". Owner (2026-11-07: \"why your hungry engineer is not asking you to jump on every "
            "opportunity to build? or else at least ask via /ask-user-question\"): a missing piece the owner looks for (a film, a tab entry, "
            "a table, a chart) is a build opportunity. In this turn either build it, or ask (AskUserQuestion buttons only if the owner wrote in the last 10 minutes, as g13 enforces after a 5.3-hour stall on 2026-11-08; otherwise a numbered text question with a 5-minute timer), option 1 (Recommended) = "
            "build it, each option with its pro and con for the goal. Do not end the turn on the gap alone.")}))
        return 0
    hit = proposal_sentence("\n".join(texts))          # every text block of the turn, not only the last one
    if not hit:
        return 0
    record_block(hit, False)
    print(json.dumps({"decision": "block", "reason": (
        "Your reply proposes a change or lists an open decision in prose: \"" + hit + "\". Owner rule (2026-10-27, ask-user-question/log_accident.md): "
        "invoke the /ask-user-question skill now. Post the proposal as its own numbered question, recommended option "
        "first, each option with its pro and con judged by the goal (p03: end-task success under 2% on 2 seeds), plus "
        "\"No answer in 5 minutes runs option 1.\" and a sleep-300 background timer (owner order 2026-10-28); start no "
        "work that depends on the answer. If the sentence was not a proposal, reply with the same content reworded so it proposes nothing.")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
