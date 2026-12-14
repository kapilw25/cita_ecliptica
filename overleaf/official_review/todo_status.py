#!/usr/bin/env python3
"""Status dots and section pictures of official_review/TODOs.md: runs the research-skills /sync-official-review script with this repo's profile.
    python3 -I overleaf/official_review/todo_status.py      # run by knowledge-base/kb_cron.py every 15 minutes
"""
import glob
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SKILL = "skills/sync-official-review/todo_status.py"


def find():
    """Newest installed research-skills copy of the script, else the source checkout; fail loud if neither has it."""
    ver = lambda p: tuple(int(x) for x in p.split("/research-skills/research-skills/")[1].split("/")[0].split("."))
    hits = sorted(glob.glob(os.path.expanduser("~/.claude/plugins/cache/research-skills/research-skills/*/" + SKILL)), key=ver)
    src = "/workspace/research-skills/plugins/research-skills/" + SKILL
    if hits:
        return hits[-1]
    if os.path.exists(src):
        return src
    sys.exit("FAIL: research-skills sync-official-review is not installed (claude plugin update research-skills@research-skills)")


if __name__ == "__main__":
    sys.exit(subprocess.run([sys.executable, "-I", find(), *["--root", ROOT], *sys.argv[1:]]).returncode)
