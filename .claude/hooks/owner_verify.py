#!/usr/bin/env python3
"""owner_verify.py: nothing I build counts as done until the owner has tried it and said so. SwiPO copy (owner Sat Dec 5 2026 ~8:25 PM PST,
button "Owner-check list") of the HospitalBench hook g90_owner_verify.py (owner pick there Tue Dec 1 2026,
'Block until you verify', after: "isnt there any HARDCODE FIX, where you WAIT and GUIDE me till I manually verify the thing you
built and updated ?" and "how can you hardcode it NOT to miss my manual verification of each new skill you build in future? and NOT
move ahead until I manually verify the skill").

The waiting list is .claude/owner_verify.json: {"items": [{"id": "V1", "what": "...", "steps": ["...", "..."], "expect": "...",
"files": ["path fixes may touch"], "status": "waiting" | "verified", "added": "...", "verified": "...", "owner_words": "..."}]}

Modes (wired in .claude/settings.json):
  --prompt  (UserPromptSubmit) an owner message 'verified V1' (or 'V1 verified', 'verified V1 V2', 'verified all') marks those items
            verified with the owner's words; then the open items and their steps are put into the turn.
  --pretool (PreToolUse Write|Edit|NotebookEdit) refuses a file edit while any item waits, unless the file is one of a waiting
            item's own files (a fix to the thing being verified), the waiting list itself, or this hook.
  --stop    (Stop) refuses a reply that does not show the waiting list ("Unverified builds") while any item waits; replies to the
            scheduled auto-sync need only the one line, replies to the owner need every waiting id and its first step.
  add ID "what" --step "..." [--step ...] --expect "..." [--file path ...]      put a new build on the list (every new skill,
            check, page link or prompt the owner will use)
  list | --selftest
Scheduled prompts and helper messages never verify anything: only the owner's own typed message does.
"""
import datetime as dt, json, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
LIST = os.path.join(ROOT, ".claude", "owner_verify.json")
SCHED = ("Quiet auto-sync of THREE things",)
VERIFY = re.compile(r"\bverified\b", re.I)


def load(path=LIST):
    try:
        return json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        return {"items": []}


def save(d, path=LIST):
    json.dump(d, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    open(path, "a").write("\n")


def paused(d, now=None):
    """Owner Tue Dec 1 2026 ~8:05 PM PST: 'for next 12 horus, stop asking me to verify, just focus on deadlines'.
    While d['paused_until'] (UTC ISO) is in the future, nothing waits: no list in replies, no edit refusals. Items stay on the list."""
    import datetime as _dt
    u = d.get("paused_until")
    if not u: return False
    now = now or _dt.datetime.now(_dt.timezone.utc)
    return now < _dt.datetime.fromisoformat(u.replace("Z", "+00:00"))


def waiting(d):
    if paused(d): return []
    return [i for i in d["items"] if i.get("status") == "waiting"]


MD = os.path.join(ROOT, "knowledge-base", "un_verified_builds.md")
MD_URL = "https://github.com/kapilw25/cita_ecliptica/blob/main/knowledge-base/un_verified_builds.md"


def block(items):
    """Owner Thu Dec 3 2026 ~3:05 PM PST: "add each task in [knowledge-base/un_verified_builds.md] and keep reminding with just 1 line
    [github URL and number of unverified builds]" (the full list in every reply was "overwhelming, I can NOT read it")."""
    return f"Unverified builds: {len(items)} waiting, one at a time on buttons; list: {MD_URL}"


def render_md(d):
    """The full waiting list, one section per build, rewritten on every change."""
    w = [i for i in d["items"] if i.get("status") == "waiting"]
    done = [i for i in d["items"] if i.get("status") == "verified"]
    out = ["# Unverified builds", "",
           f"{len(w)} waiting for the owner's check, one at a time on buttons (owner Thu Dec 3 2026 ~3:05 PM PST). "
           "Written by .claude/hooks/owner_verify.py from .claude/owner_verify.json; do not edit by hand.", ""]
    for i in w:
        out += [f"## ⬜ {i['id']}: {i['what']}", ""]
        out += [f"{n}. {s}" for n, s in enumerate(i["steps"], 1)]
        out += ["", f"You should see: {i['expect']}", ""]
    if done:
        out += ["## ✅ Verified", "", "| ✅ Build | 🕒 Verified (UTC) |", "|---|---|"]
        out += [f"| {i['id']} {i['what'][:60]} | {i.get('verified', '')} |" for i in done]
        out += ["", "ELI5: the top part is what still waits for you; the table is what you already checked.", ""]
    return "\n".join(out)


def write_md(d, path=None):
    path = path or MD
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(render_md(d))


LIST_LINE = re.compile(r"^\s*(Unverified builds \(\d+\)|V\d+ \S|\d+\.\s|You should see:)")


def strip_pasted_list(text):
    """Thu Dec 3 2026 ~3:00 PM PST: the owner pasted the waiting list back ("its overwhelming, I can NOT read it"); its header
    "...until you reply 'verified <id>'" plus the V ids marked V7-V20 verified. Lines copied from the list never count."""
    return "\n".join(l for l in text.splitlines() if not LIST_LINE.match(l))


def mark(d, text, now):
    """Owner text -> ids marked verified."""
    text = strip_pasted_list(text)
    if not VERIFY.search(text):
        return []
    ids = {i["id"].upper() for i in waiting(d)}
    named = {x.upper() for x in re.findall(r"\bV\d+\b", text, re.I)} & ids
    if re.search(r"\bverified\s+all\b", text, re.I):
        named = ids
    for i in d["items"]:
        if i["id"].upper() in named:
            i.update(status="verified", verified=now, owner_words=text.strip()[:300])
    return sorted(named)


def not_owner_prompt(text):
    """Harness rows (helper hand-backs, system reminders, task notices, stop-hook feedback) are never the owner's words."""
    t = text.lstrip()
    return t.startswith(("<", "[SYSTEM NOTIFICATION", "[Subagent", "Stop hook feedback", "[Request interrupted")) or "[Subagent hand-back]" in t


def stdin_json():
    try:
        return json.load(sys.stdin)
    except Exception:  # noqa: BLE001
        return {}


def last_user_text(transcript):
    """Newest message the owner typed (not a tool result)."""
    txt = ""
    try:
        for line in open(transcript, encoding="utf-8"):
            e = json.loads(line)
            if e.get("type") != "user" or e.get("toolUseResult") is not None:
                continue
            c = (e.get("message") or {}).get("content")
            if isinstance(c, list):
                c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
            if isinstance(c, str) and c.strip():
                # a system notice or scheduled prompt is not the owner: quiet one-line mode (quiet mode allows 6 lines)
                # stop-hook feedback and other harness rows are not the owner either (Tue Dec 1: one was read as the owner's message)
                not_owner = c.lstrip().startswith(("<", "Stop hook feedback", "[Request interrupted")) or e.get("isMeta")
                txt = SCHED[0] if not_owner else c
    except Exception:  # noqa: BLE001
        pass
    return txt


def last_reply(transcript):
    reply = ""
    try:
        for line in open(transcript, encoding="utf-8"):
            e = json.loads(line)
            if e.get("type") == "assistant":
                c = (e.get("message") or {}).get("content")
                t = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text") if isinstance(c, list) else ""
                if t.strip():
                    reply = t
    except Exception:  # noqa: BLE001
        pass
    return reply


def stop_refusal(items, user_text, reply):
    if not items:
        return ""
    if "Unverified builds" not in reply:
        return "the reply does not show the one-line reminder"
    return ""


def ordered_files(d, now=None):
    """Owner Thu Dec 3 2026 ~5:20 PM PST, button 'Allow my orders': a file the owner orders changed (the Table IV yes/no table) may be
    edited while builds wait; d['owner_orders'] = [{file, order (the owner's words), until (UTC ISO, 12 h)}]. Nothing else opens."""
    import datetime as _dt
    now = now or _dt.datetime.now(_dt.timezone.utc)
    return [o["file"] for o in d.get("owner_orders", [])
            if o.get("order") and now < _dt.datetime.fromisoformat(o["until"].replace("Z", "+00:00"))]


def pretool_refusal(items, path, orders=()):
    if not items or not path:
        return ""
    p = os.path.normpath(os.path.abspath(path))
    allowed = {os.path.normpath(os.path.join(ROOT, f)) for i in items for f in i.get("files", [])}
    allowed |= {os.path.normpath(os.path.join(ROOT, f)) for f in orders}
    allowed |= {LIST, MD, os.path.abspath(__file__)}
    if p in allowed or any(p.startswith(a.rstrip("/") + "/") for a in allowed):
        return ""
    return (f"{len(items)} build(s) wait for the owner's check ({', '.join(i['id'] for i in items)}); new work on {os.path.relpath(p, ROOT)} "
            "waits until the owner replies 'verified <id>'. Fixes to a waiting item's own files are allowed.")


def main(a):
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if a and a[0] == "add":
        d = load(); args = a[1:]
        iid, what = args[0], args[1]
        steps = [args[k + 1] for k, x in enumerate(args) if x == "--step"]
        files = [args[k + 1] for k, x in enumerate(args) if x == "--file"]
        expect = next((args[k + 1] for k, x in enumerate(args) if x == "--expect"), "")
        if not steps or not expect:
            sys.exit("add needs at least one --step and an --expect")
        d["items"] = [i for i in d["items"] if i["id"] != iid] + [dict(id=iid, what=what, steps=steps, expect=expect, files=files, status="waiting", added=now)]
        save(d); print(block(waiting(d))); return 0
    if a and a[0] == "list":
        print(block(waiting(load())) if waiting(load()) else "nothing waits for the owner"); return 0
    if a and a[0] == "md":
        write_md(load()); print(MD); return 0
    if a and a[0] == "verify":
        # the owner's button answer (AskUserQuestion) is a tool result, not a typed prompt: the session records it here, with the
        # owner's own button text, right after the click (owner Thu Dec 3 2026: "use BUTTONs ... to let me manually VERIFY each")
        d = load(); iid, words = a[1].upper(), " ".join(a[2:]) or "owner button: Verified"
        hit = [i for i in d["items"] if i["id"].upper() == iid and i.get("status") == "waiting"]
        for i in hit:
            i.update(status="verified", verified=now, owner_words=words[:300])
        save(d); write_md(d); print(f"{iid} verified" if hit else f"{iid} not waiting"); print(block(waiting(d))); return 0
    hook = stdin_json()
    d = load()
    if "--prompt" in a:
        text = hook.get("prompt", "")
        # Wed Dec 2 2026 ~10:14 PM PST: a helper's hand-back ('<agent-message ...>', it quoted "verified V15" and "V6-V14") was read
        # as the owner and marked V6, V14, V15 verified. Only text the owner typed counts: harness rows start with '<' or '['.
        done = [] if text.startswith(SCHED) or not_owner_prompt(text) else mark(d, text, now)
        if done:
            save(d); write_md(d)
        w = waiting(d)
        if done:
            print(f"[owner verify] verified by the owner: {', '.join(done)}.")
        if w:
            print("[owner verify] end the reply with this one line: " + block(w))
        return 0
    if "--pretool" in a:
        ti = hook.get("tool_input") or {}
        why = pretool_refusal(waiting(d), ti.get("file_path") or ti.get("notebook_path"), ordered_files(d))
        # owner Fri Dec 4 2026 ~2:00 AM PST: "Disable the waiting list check if it stops you, Ok ? But keep updating the list*.md file so
        # that I can manually verify". d['edit_gate'] = {'off': True, 'order': <owner's words>} turns the edit refusal off; the waiting list,
        # un_verified_builds.md and the one-line reminder keep running.
        if why and (d.get("edit_gate") or {}).get("off") and (d.get("edit_gate") or {}).get("order"):
            why = ""
        if why:
            print("REFUSED by owner_verify: " + why, file=sys.stderr); return 2
        return 0
    if "--stop" in a:
        tr = hook.get("transcript_path", "")
        why = stop_refusal(waiting(d), last_user_text(tr), last_reply(tr))
        if why:
            print(json.dumps({"decision": "block", "reason": f"owner_verify: {why}. Owner pick Tue Dec 1 2026 ('Block until you verify'): "
                              "every reply ends with the one-line reminder (owner Thu Dec 3 2026 ~3:05 PM PST: 'keep reminding with just 1 line'):\n" + block(waiting(d))}))
        return 0
    return 0


def selftest():
    import tempfile
    tmp = tempfile.mktemp(suffix=".json")
    d = {"items": [dict(id="V1", what="audit-draft-pages skill", steps=["type /reload-plugins", "type /research-skills:audit-draft-pages"],
                        expect="a table with 3 drafts", files=["papers/x/build.sh"], status="waiting")]}
    save(d, tmp); d = load(tmp); w = waiting(d)
    full = block(w)
    cases = [
        ("reply to the owner without the list is refused", bool(stop_refusal(w, "did you update the URL?", "Done: pushed.")), True),
        ("reply to the owner with the list passes", bool(stop_refusal(w, "did you update the URL?", full + "\nAnswer: yes")), False),
        ("auto-sync reply needs only the one line", bool(stop_refusal(w, "Quiet auto-sync of THREE things ...", "Synced: ...\nUnverified builds (1): V1")), False),
        ("auto-sync reply with no list is refused", bool(stop_refusal(w, "Quiet auto-sync of THREE things ...", "Synced: ...")), True),
        ("edit of an unrelated file is refused", bool(pretool_refusal(w, os.path.join(ROOT, "scripts", "venues_all.py"))), True),
        ("edit of the waiting item's own file passes", bool(pretool_refusal(w, os.path.join(ROOT, "papers/x/build.sh"))), False),
        ("a file the owner ordered changed passes (Table IV, Thu Dec 3)",
         bool(pretool_refusal(w, os.path.join(ROOT, "papers/x/sec/t.tex"), ordered_files({"owner_orders": [
             {"file": "papers/x/sec/t.tex", "order": "extend the yes/no table", "until": "2999-01-01T00:00:00Z"}]}))), False),
        ("an expired owner order no longer opens the file",
         bool(pretool_refusal(w, os.path.join(ROOT, "papers/x/sec/t.tex"), ordered_files({"owner_orders": [
             {"file": "papers/x/sec/t.tex", "order": "old", "until": "2000-01-01T00:00:00Z"}]}))), True),
        ("an order without the owner's words opens nothing",
         bool(pretool_refusal(w, os.path.join(ROOT, "papers/x/sec/t.tex"), ordered_files({"owner_orders": [
             {"file": "papers/x/sec/t.tex", "order": "", "until": "2999-01-01T00:00:00Z"}]}))), True),
        ("an owner order opens only its own file",
         bool(pretool_refusal(w, os.path.join(ROOT, "scripts/venues_all.py"), ordered_files({"owner_orders": [
             {"file": "papers/x/sec/t.tex", "order": "extend the yes/no table", "until": "2999-01-01T00:00:00Z"}]}))), True),
        ("a message without 'verified' marks nothing", mark(json.loads(json.dumps(d)), "looks fine, next task", "t"), []),
        ("a helper hand-back quoting 'verified V1' is not the owner",
         not_owner_prompt('<agent-message from="a73e">\n[Subagent hand-back] ... the owner has to reply \'verified V1\'.'), True),
        ("a system notice is not the owner", not_owner_prompt("[SYSTEM NOTIFICATION - NOT USER INPUT] verified V1"), True),
        ("the owner's own 'verified V1' is the owner", not_owner_prompt("verified V1, looks good"), False),
        ("a pasted copy of the list marks nothing (real case Thu Dec 3)",
         mark(json.loads(json.dumps(d)), "its overwhelming, I can NOT read it\n\nUnverified builds (1): nothing new starts until you reply 'verified <id>'.\nV1 audit-draft-pages skill\n1. type /reload-plugins\nYou should see: a table", "t"), []),
        ("'verified V1' typed after a pasted list still counts",
         mark(json.loads(json.dumps(d)), full + "\nverified V1", "t"), ["V1"]),
        ("owner 'verified V1' marks it", mark(d, "verified V1, looks good", "t"), ["V1"]),
        ("after verify nothing is refused", bool(stop_refusal(waiting(d), "next task", "ok")), False),
    ]
    ok = sum(got == want for _, got, want in cases)
    for name, got, want in cases:
        print(f"{'ok  ' if got == want else 'FAIL'} {name}: {got} (want {want})")
    os.remove(tmp)
    print(f"selftest {ok}/{len(cases)}")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main(sys.argv[1:]))
