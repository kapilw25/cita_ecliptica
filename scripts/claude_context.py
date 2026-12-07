#!/usr/bin/env python3
"""claude_context.py: carry Claude Code's private memory for this repo between machines through the PRIVATE GitHub repo
kapilw25/cita_ecliptica_context (owner Sun Dec 6 2026, button "Private context repo": cita_ecliptica is public, so memory and chat
summaries never go into it).

    python3 scripts/claude_context.py export   # devbox: copy ~/.claude/projects/<key>/memory into the private repo and push
    python3 scripts/claude_context.py import   # new machine or cloud session: clone it and fill this machine's memory folder
                                               # (files that already exist here are kept, never overwritten)
<key> is the repo folder with every non-alphanumeric run turned into "-" (Claude Code's own rule), so the notes land where a session
started in this folder looks for them. Auth: GITHUB_TOKEN in the environment, else GITHUB_TOKEN_KAPIL in the gitignored .env, else the
machine's own git credentials (a claude.ai cloud session's GitHub access). The token is never printed.
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "github.com/kapilw25/cita_ecliptica_context.git"
CLONE = os.path.join(os.path.expanduser("~"), ".cache", "cita_ecliptica_context")
MEMORY = os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]+", "-", ROOT), "memory")


def token():
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    env = os.path.join(ROOT, ".env")
    if os.path.isfile(env):
        for line in open(env, encoding="utf-8"):
            m = re.match(r"\s*(?:export\s+)?GITHUB_TOKEN_KAPIL\s*=\s*['\"]?([^'\"\s]+)", line)
            if m:
                return m.group(1)
    return ""


def git(args, cwd=None, secret=""):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if secret:
        out = out.replace(secret, "***")
    if r.returncode:
        sys.exit(f"FATAL: git {args[0]} failed: {out[-300:]}")
    return out


def url():
    t = token()
    return (f"https://x-access-token:{t}@{REPO}" if t else f"https://{REPO}"), t


def fresh_clone():
    u, t = url()
    if os.path.isdir(os.path.join(CLONE, ".git")):
        git(["-c", "credential.helper=", "pull", "-q", u, "main"], CLONE, t) if git(["branch", "--list", "main"], CLONE) else None
    else:
        os.makedirs(os.path.dirname(CLONE), exist_ok=True)
        git(["-c", "credential.helper=", "clone", "-q", u, CLONE], secret=t)
        git(["remote", "set-url", "origin", f"https://{REPO}"], CLONE)   # never keep the token in .git/config
    return u, t


def export():
    if not os.path.isdir(MEMORY):
        sys.exit(f"FATAL: no memory folder at {MEMORY}")
    u, t = fresh_clone()
    dst = os.path.join(CLONE, "memory")
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(MEMORY)):
        if f.endswith(".md"):
            shutil.copy2(os.path.join(MEMORY, f), os.path.join(dst, f))
    readme = os.path.join(CLONE, "README.md")
    if not os.path.isfile(readme):
        open(readme, "w").write("# cita_ecliptica_context (private)\n\nClaude Code memory notes and chat summaries for the public repo "
                                "kapilw25/cita_ecliptica. Restore on a new machine: `bash setup_claude.sh --context-only` in that repo.\n")
    git(["add", "-A"], CLONE)
    if not git(["status", "--porcelain"], CLONE):
        print(f"context export: nothing changed ({len(os.listdir(dst))} notes already in the private repo)")
        return 0
    git(["-c", "user.name=kapilw25", "-c", "user.email=kapilw25@users.noreply.github.com", "commit", "-q", "-m",
         "Claude Code memory export from the devbox"], CLONE)
    git(["-c", "credential.helper=", "push", "-q", u, "HEAD:main"], CLONE, t)
    print(f"context export: {len([f for f in os.listdir(dst) if f.endswith('.md')])} notes pushed to the private repo")
    return 0


def import_():
    fresh_clone()
    src = os.path.join(CLONE, "memory")
    if not os.path.isdir(src):
        sys.exit("FATAL: the private context repo has no memory/ folder yet (run export on the devbox first)")
    os.makedirs(MEMORY, exist_ok=True)
    new = kept = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith(".md"):
            continue
        if os.path.exists(os.path.join(MEMORY, f)):
            kept += 1
            continue
        shutil.copy2(os.path.join(src, f), os.path.join(MEMORY, f))
        new += 1
    print(f"context import: {new} notes copied into {MEMORY}, {kept} already here and kept; start with MEMORY.md and "
          "project_chat_summary_*.md")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "export":
        sys.exit(export())
    if cmd == "import":
        sys.exit(import_())
    print(__doc__)
    sys.exit(2)
