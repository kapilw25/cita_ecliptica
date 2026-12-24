#!/usr/bin/env python3
"""kb_cron.py: the 15-minute knowledge-base sync, run by the devbox crontab through kb_cron.sh, never by a Claude session (owner Sat Dec 5
2026 ~8:25 PM PST, button "System cron, no Claude": no Claude credits for watching).

One run: git pull (merge, never rebase) -> the profile's update commands (numbers, ACL tables, table pictures, lists) -> kb_sync.py
--check-only (one copy, drafts read only from the folder; no draft build, so it never races a session's latexmk) -> kb_tracker.py (TRACKER.md
and tracker_ablation.md) -> todo_status.py (status dots of official_review/TODOs.md) -> the owner-check list -> commit and push ONLY the generated knowledge-base files, and only when they changed
(git_push.sh is not used: it stages the whole tree). The GitHub token is read from the gitignored .env, as git_push.sh does; it is never
printed, and any git output is redacted before it reaches the log. One summary line per run goes to logs/kb_cron.log.
    python3 knowledge-base/kb_cron.py
"""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN = ["knowledge-base/tables", "knowledge-base/figures", "knowledge-base/manifest.json", "knowledge-base/INDEX.md", "knowledge-base/HOOKS.md",
       "knowledge-base/PROOF.md", "knowledge-base/TRACKER.md", "knowledge-base/tracker_ablation.md", "knowledge-base/un_verified_builds.md",
       "knowledge-base/.aliases.json", "knowledge-base/.drafts_built.json",
       "overleaf/official_review/TODOs.md", "overleaf/official_review/visuals/TODOs",
       "overleaf/official_review/other_papers/TODOs.md", "overleaf/official_review/other_papers/visuals/TODOs"]   # status dots and section pictures from todo_status.py (owner picks Sun Dec 13 2026)
REPO = "github.com/kapilw25/cita_ecliptica.git"


def now():
    return dt.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%a %b %-d %-I:%M %p %Z")


def token():
    for line in open(os.path.join(ROOT, ".env"), encoding="utf-8"):
        m = re.match(r"\s*(?:export\s+)?GITHUB_TOKEN_KAPIL\s*=\s*['\"]?([^'\"\s]+)", line)
        if m:
            return m.group(1)
    sys.exit("FATAL: GITHUB_TOKEN_KAPIL not in .env")


def run(cmd, timeout=1500, secret=""):
    r = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    out = (r.stdout + r.stderr).strip()
    return r.returncode, out.replace(secret, "***") if secret else out


def last(out):
    return out.splitlines()[-1][:220] if out else ""


def main():
    parts = []
    rc, out = run(["git", "pull", "-q", "--no-rebase"], 300)
    if rc:
        print(f"{now()} | KB SYNC STOPPED: git pull failed ({last(out)}); nothing changed")
        return 1
    prof = json.loads(re.search(r"```json\n(.*?)\n```", open(os.path.join(ROOT, ".claude", "skill-profiles", "knowledge-base.md")).read(), re.S).group(1))
    for cmd in prof["update"]:
        rc, out = run(cmd)
        if rc:
            parts.append(f"update FAIL ({cmd.split()[-1]}: {last(out)})")
    sync = sorted(glob.glob("/root/.claude/plugins/cache/research-skills/research-skills/*/skills/knowledge-base/kb_sync.py"),
                  key=lambda p: [int(x) for x in re.search(r"/(\d+(?:\.\d+)+)/skills/", p).group(1).split(".")])
    rc, out = run(["python3", "-I", sync[-1], "--check-only"])
    parts.append(last(out))
    rc, out = run(["python3", os.path.join(HERE, "kb_tracker.py")])
    parts.append(last(out))
    rc, out = run(["python3", "-I", os.path.join(ROOT, "overleaf", "official_review", "todo_status.py")])
    parts.append(last(out))
    run(["python3", os.path.join(ROOT, ".claude", "hooks", "owner_verify.py"), "md"])
    rc, st = run(["git", "status", "--porcelain", "--", *GEN])
    if st:
        n = len(st.splitlines())
        run(["git", "add", "--", *GEN])
        msg = f"knowledge-base sync {now()}: {n} generated files changed (kb_cron.py, devbox crontab, no Claude session)"
        rc, out = run(["git", "commit", "-q", "-m", msg, "--", *GEN])
        if rc:
            parts.append(f"commit FAIL ({last(out)})")
        else:
            t = token()
            rc, out = run(["git", "-c", "credential.helper=", "push", "-q", f"https://kapilw25:{t}@{REPO}", "main"], 300, secret=t)
            parts.append(f"pushed {n} files" if rc == 0 else f"push FAIL ({last(out)})")
    else:
        parts.append("no generated file changed, nothing pushed")
    print(f"{now()} | " + " | ".join(p for p in parts if p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
