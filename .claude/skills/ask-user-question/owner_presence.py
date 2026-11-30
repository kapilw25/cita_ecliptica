#!/usr/bin/env python3
"""owner_presence.py: when was the owner last at the screen, read from a session record (Mon Nov 16 2026 ~4:45 AM PST).

Three things count: a turn the owner typed, a message the owner typed while a turn was running (an attachment row, queued_command, origin
kind human), and a click on a button question (the tool result of AskUserQuestion). Nothing else does: tool results, system notices, hook
feedback, a helper's message, a background job's notice and a scheduled prompt are not the owner.
Why one file: three readers had three answers that morning. ask_countdown.py counted only typed turns (so Q240 and Q241 went out as text while
the owner was there), g13 counted every queued row (so a scheduled prompt every 10 minutes made the owner look present all night)."""
import datetime as dt, json

PRESENT_S = 1800
SKIP = ("<", "Stop hook feedback", "HAWK ORDER", "Owner's standing order", "Owner's standing 30-minute report", "Another Claude session", "Caveat:")


def _ts(s):
    try: return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError: return None


def last_owner_ts(path):
    """epoch seconds of the owner's newest typed turn, mid-turn message or button click; None when there is none"""
    last = None
    try: lines = open(path, errors="replace")
    except OSError: return None
    for line in lines:
        try: r = json.loads(line)
        except ValueError: continue
        if r.get("isSidechain"): continue
        t = None
        att = r.get("attachment") or {}
        if r.get("type") == "attachment" and att.get("type") == "queued_command":
            if (att.get("origin") or {}).get("kind") == "human" or att.get("humanTurn") is True: t = _ts(att.get("timestamp") or r.get("timestamp"))
        elif r.get("type") == "user" and not r.get("isMeta") and not r.get("isCompactSummary"):
            c = (r.get("message") or {}).get("content")
            if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" and
                                           ("questions have been answered" in json.dumps(x.get("content", "")) or "The user answered" in json.dumps(x.get("content", ""))) for x in c):
                t = _ts(r.get("timestamp"))
            else:
                txt = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
                txt = (txt or "").strip()
                if txt and not txt.startswith(SKIP) and "[SYSTEM NOTIFICATION" not in txt[:200]: t = _ts(r.get("timestamp"))
        if t is not None and (last is None or t > last): last = t
    return last


def present(path, now=None, window_s=PRESENT_S):
    """(True/False, seconds since the owner's last activity or None)"""
    import time
    lo = last_owner_ts(path)
    if lo is None: return False, None
    age = (now if now is not None else time.time()) - lo
    return age < window_s, age


# Away from keyboard (owner Thu Nov 26 2026 ~11:45 AM PST: "change from BUTTONs to TEXT, when i am 'Away from keyboard' so that you will
# not get STUCK"; picks: either signal, 15 minutes, run the recommended option after 5 minutes, rule plus a hook).
AWAY_S = 900
AFK_MAX_LEN = 80  # "afk" counts only in a short message, so a sentence that merely discusses afk does not switch modes


def _afk(txt):
    import re
    t = (txt or "").strip()
    # "afk" or the owner's own longer wordings ("away from keyboard", Thu Nov 26 2026; "going away from screen", Nov 16)
    return len(t) <= AFK_MAX_LEN and re.search(r"\bafk\b|\baway from (the )?(keyboard|screen|desk)\b|\bstepping away\b|\bbrb\b", t, re.I) is not None


def newest_owner_event(path):
    """(epoch seconds, kind, text) of the owner's newest typed turn, mid-turn message or button click; None when there is none.
    Same filters as last_owner_ts; kind is 'typed' or 'click'."""
    best = None
    try: lines = open(path, errors="replace")
    except OSError: return None
    for line in lines:
        try: r = json.loads(line)
        except ValueError: continue
        if r.get("isSidechain"): continue
        ev = None
        att = r.get("attachment") or {}
        if r.get("type") == "attachment" and att.get("type") == "queued_command":
            if (att.get("origin") or {}).get("kind") == "human" or att.get("humanTurn") is True:
                txt = att.get("prompt") if isinstance(att.get("prompt"), str) else att.get("content") if isinstance(att.get("content"), str) else ""
                ev = (_ts(att.get("timestamp") or r.get("timestamp")), "typed", txt)
        elif r.get("type") == "user" and not r.get("isMeta") and not r.get("isCompactSummary"):
            c = (r.get("message") or {}).get("content")
            if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" and
                                           ("questions have been answered" in json.dumps(x.get("content", "")) or "The user answered" in json.dumps(x.get("content", ""))) for x in c):
                ev = (_ts(r.get("timestamp")), "click", "")
            else:
                txt = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
                txt = (txt or "").strip()
                if txt and not txt.startswith(SKIP) and "[SYSTEM NOTIFICATION" not in txt[:200]: ev = (_ts(r.get("timestamp")), "typed", txt)
        if ev and ev[0] is not None and (best is None or ev[0] > best[0]): best = ev
    return best


def away(path, now=None, window_s=AWAY_S):
    """(True/False, reason). Away when the owner's newest activity is older than window_s, or is a short typed message saying 'afk'.
    The owner's next message or click ends it (a newer event replaces the afk one). No owner activity at all counts as away."""
    import time
    ev = newest_owner_event(path)
    if ev is None: return True, "no owner message or click found in this session"
    age = (now if now is not None else time.time()) - ev[0]
    if ev[1] == "typed" and _afk(ev[2]): return True, f"your newest message says afk ({int(age // 60)} min ago)"
    if age >= window_s: return True, f"no message or click from you for {int(age // 60)} min (limit {window_s // 60})"
    return False, f"active {int(age // 60)} min ago"
