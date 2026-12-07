#!/usr/bin/env python3
"""kb_lists.py: writes three lists into cita_ecliptica/knowledge-base, for the owner to eyeball each file. Ported Sat Dec 5 2026 from the
HospitalBench kb_lists.py (owner there, Wed Dec 2 2026: "give me folder_path of knowledge base and also file_path of each figure, table,
etc; also it must contain the list of HOOKs blocking the workflows; I will need to manually eyeball each file; and proof that no other
memory is holding those"); owner here, Sat Dec 5 2026: "create ... all other files in knowledge-base/".

  INDEX.md   every file of the knowledge base: link, kind, size, and which open draft read it at its last build (.drafts_built.json)
  HOOKS.md   every hook wired in .claude/settings.json: when it runs, whether it can block, and its own first line of description
  PROOF.md   a byte-for-byte search for copies of every knowledge-base file across this repo and Claude's memory folder for this project;
             each hit is named as a frozen (submitted) draft, a sent draft, an allowed file (reason in the profile), or a VIOLATION
Run by kb_sync.py's update step (profile .claude/skill-profiles/knowledge-base.md), so the three files never go stale. Exit 1 on a VIOLATION.
    python3 knowledge-base/kb_lists.py
"""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, "knowledge-base")
BLOB = "https://github.com/kapilw25/cita_ecliptica/blob/main/knowledge-base/"
HOOKBLOB = "https://github.com/kapilw25/cita_ecliptica/blob/main/"
MEMORY = "/root/.claude/projects/-workspace-cita-ecliptica/memory"
SCAN = [ROOT, MEMORY]
SKIP_DIRS = {".git", "__pycache__", "node_modules", "venv_CITA", "venv_walkindia", "worktrees", "wandb"}
# drafts sent before their folders got a FROZEN file: kept exactly as submitted or uploaded
SENT = {"overleaf/v3_submission_ARR": "ACL ARR March 2026 submission 500",
        "overleaf/v4_AAAI27_student_abstract": "AAAI-27 student abstract, submitted",
        "overleaf/v5_arxiv_v2_SwiPO": "arXiv v2 source, uploaded",
        "overleaf/v6_AAAI27_workshops/legacy": "superseded workshop drafts"}
NOW = dt.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%a %b %-d %Y, %-I:%M %p %Z")
TIME = re.compile(r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) \w{3} \d{1,2} \d{4},? \d{1,2}:\d{2} [AP]M P[SD]T")


def write(path, text):
    """rewrite only when something besides the time stamp changed (the 15-minute cron must not push a commit per run)"""
    old = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
    if TIME.sub("", old) != TIME.sub("", text):
        open(path, "w", encoding="utf-8").write(text)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def items():
    out = {}
    for r, ds, fs in os.walk(KB):
        ds[:] = [d for d in ds if not d.startswith(".") and d != "__pycache__"]
        for f in fs:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, KB)
            if f.startswith(".") or os.path.dirname(rel) == "":   # root files are the folder's own lists and scripts, not items
                continue
            out[rel] = p
    return dict(sorted(out.items()))


def write_index(it):
    built = json.load(open(f"{KB}/.drafts_built.json")) if os.path.isfile(f"{KB}/.drafts_built.json") else {}
    readers = {}
    for d, files in built.items():
        for f in files:
            readers.setdefault(os.path.relpath(os.path.realpath(os.path.join(ROOT, f)), KB), []).append(d)
    figs = [k for k in it if k.startswith("figures/")]
    tabs = [k for k in it if k.startswith("tables/")]
    L = ["# Knowledge base: every file, one link each", "",
         f"Folder: `knowledge-base/` ({len(it)} files: {len(figs)} figure files, {len(tabs)} tables, number files and their pictures). "
         f"Written by knowledge-base/kb_lists.py, {NOW}.", "",
         "**Legend:** 🖼️ figure file · 📊 table or number file · 📝 read by an open draft at its last build · ⚪ kept, read by no open draft", "",
         "| 🧩 Kind | 🔢 Files |", "|---|---|", f"| 🖼️ figures | {len(figs)} |", f"| 📊 tables, numbers | {len(tabs)} |", "",
         "🧒 ELI5: this is the drawer's label: one line per thing inside, with a link to look at it.", ""]
    for title, keys in (("## 🖼️ Figures (figures/)", figs), ("## 📊 Tables and number files (tables/)", tabs)):
        L += [title, ""]
        for k in keys:
            who = sorted(set(readers.get(k, [])))
            L.append(f"- {'📝' if who else '⚪'} [{k}]({BLOB}{k}) · {os.path.getsize(it[k]) / 1024:.0f} KB · "
                     + (", ".join(who) if who else "read by no open draft"))
        L.append("")
    write(f"{KB}/INDEX.md", "\n".join(L))


def write_hooks():
    s = json.load(open(f"{ROOT}/.claude/settings.json"))
    rows = []
    for ev, lst in s.get("hooks", {}).items():
        for blk in lst:
            for h in blk.get("hooks", []):
                cmd = h.get("command", "")
                m = re.search(r"([\w./~$-]*\.(?:py|sh))", cmd)
                path = m.group(1).replace('"', "") if m else cmd[:60]
                ap = path.replace("$CLAUDE_PROJECT_DIR", ROOT).replace("~", "/root")
                if not ap.startswith("/"):
                    ap = os.path.join(ROOT, ap)
                txt = open(ap, errors="replace").read() if os.path.isfile(ap) else ""
                doc = re.search(r'"""(.*?)(?:\n|""")', txt, re.S)
                desc = (doc.group(1).strip() if doc else (txt.splitlines()[1].lstrip("# ").strip() if txt.count("\n") > 1 else ""))[:160]
                can = ev in ("PreToolUse", "Stop", "UserPromptSubmit", "SubagentStop") and bool(
                    re.search(r"exit\(2\)|exit 2|\"decision\"\s*:\s*\"block\"|'decision'\s*:\s*'block'|permissionDecision", txt))
                rel = os.path.relpath(ap, ROOT) if ap.startswith(ROOT) else ap
                rows.append((ev, blk.get("matcher", "") or "all", rel, can, desc))
    blocking = [r for r in rows if r[3]]
    L = ["# Hooks that can stop or refuse work", "",
         f"From `.claude/settings.json`: {len(rows)} hooks, {len(blocking)} of them can block (refuse a tool call, refuse to stop, or refuse a "
         f"prompt). Written by knowledge-base/kb_lists.py, {NOW}.", "", "**Legend:** 🛑 can block · ⚪ reports only", "",
         "| ⏱️ When it runs | 🛑 Can block | ⚪ Reports only |", "|---|---|---|"]
    for ev in sorted({r[0] for r in rows}):
        L.append(f"| {ev} | {sum(1 for r in rows if r[0] == ev and r[3])} | {sum(1 for r in rows if r[0] == ev and not r[3])} |")
    L += ["", "🧒 ELI5: these are the guards at the doors; a 🛑 guard can say no.", ""]
    for ev in sorted({r[0] for r in rows}):
        L += [f"## {ev}", ""]
        for _, mt, rel, can, desc in [r for r in rows if r[0] == ev]:
            link = f"[{rel}]({HOOKBLOB}{rel})" if not rel.startswith("/") else f"`{rel}`"
            L.append(f"- {'🛑' if can else '⚪'} {link} · tools: {mt} · {desc}")
        L.append("")
    write(f"{KB}/HOOKS.md", "\n".join(L))


def write_proof(it):
    prof = json.loads(re.search(r"```json\n(.*?)```", open(f"{ROOT}/.claude/skill-profiles/knowledge-base.md").read(), re.S).group(1))
    allow = {os.path.join(ROOT, a["path"]): a["why"] for a in prof.get("allow", [])}
    frozen = [os.path.join(ROOT, d["folder"]) for d in prof["drafts"] if os.path.exists(os.path.join(ROOT, d["folder"], d.get("frozen_file", "FROZEN")))]
    frozen += [os.path.dirname(p) for p in glob.glob(f"{ROOT}/overleaf/**/FROZEN", recursive=True)]
    by_size = {}
    for k, p in it.items():
        by_size.setdefault(os.path.getsize(p), []).append(k)
    want, hits, scanned = {}, [], 0
    for top in SCAN:
        for r, ds, fs in os.walk(top):
            ds[:] = [d for d in ds if d not in SKIP_DIRS and os.path.realpath(os.path.join(r, d)) != KB]
            for f in fs:
                p = os.path.join(r, f)
                if os.path.islink(p) or not os.path.isfile(p):
                    continue
                n = os.path.getsize(p)
                if n not in by_size or n == 0:
                    continue
                scanned += 1
                h = sha(p)
                for k in by_size[n]:
                    if k not in want:
                        want[k] = sha(it[k])
                    if want[k] == h:
                        hits.append((k, p))

    def kind(p):
        if p.startswith(MEMORY):
            return "VIOLATION: in Claude's memory folder"
        if p in allow:
            return "allowed: " + allow[p]
        if p.startswith(f"{ROOT}/box_back_up/"):
            return "dated GPU box backup (box_back_up/<date>/: a snapshot of the box's outputs, read by no draft; owner Sat Dec 5 2026)"
        if any(p.startswith(f + os.sep) for f in frozen):
            return "frozen draft (submitted or superseded; kept as sent, never rebuilt)"
        for d, why in SENT.items():
            if p.startswith(f"{ROOT}/{d}/"):
                return f"sent draft, kept as submitted ({why})"
        return "VIOLATION: a leftover second copy (no draft reads it)"

    bad = [(k, p) for k, p in hits if kind(p).startswith("VIOLATION")]
    L = ["# Proof: no second copy of any knowledge-base file", "",
         f"Searched {len(SCAN)} places byte for byte (sha256), {NOW}: the cita_ecliptica repo (git history, venvs and worktrees excluded) and "
         f"Claude's memory folder for this project. {scanned} files had the size of a knowledge-base file and were hashed; links were skipped "
         "(a link is a pointer into the folder, not a copy).", "",
         "**Legend:** ✅ allowed and explained · ❌ violation", "", "| 🔍 Place | ❌ Second copies |", "|---|---|"]
    for top in SCAN:
        L.append(f"| {'cita_ecliptica' if top == ROOT else 'Claude memory'} | {sum(1 for k, p in bad if p.startswith(top + os.sep))} |")
    L += ["", "🧒 ELI5: we looked in every box in the house for a twin of anything in the drawer; ✅ twins are copies inside papers "
          "that were already mailed.", "", f"## ❌ Violations: {len(bad)}", ""]
    L += [f"- ❌ `{os.path.relpath(p, ROOT) if p.startswith(ROOT) else p}` = knowledge-base/{k}" for k, p in bad] or ["- none"]
    ok = [(k, p, kind(p)) for k, p in hits if not kind(p).startswith("VIOLATION")]
    L += ["", f"## ✅ Allowed identical files: {len(ok)}", ""]
    groups = {}
    for k, p, w in ok:
        groups.setdefault(w, []).append((k, p))
    for w, lst in sorted(groups.items()):
        L.append(f"- ✅ {w}: {len(lst)} files")
        for k, p in lst[:40]:
            L.append(f"  - `{os.path.relpath(p, ROOT) if p.startswith(ROOT) else p}` = knowledge-base/{k}")
        if len(lst) > 40:
            L.append(f"  - and {len(lst) - 40} more")
    write(f"{KB}/PROOF.md", "\n".join(L) + "\n")
    return bad


if __name__ == "__main__":
    it = items()
    write_index(it)
    write_hooks()
    bad = write_proof(it)
    print(f"kb_lists: INDEX.md {len(it)} files, HOOKS.md written, PROOF.md {len(bad)} violations")
    sys.exit(1 if bad else 0)
