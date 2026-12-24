#!/usr/bin/env python3
"""Status dots and section pictures of official_review/TODOs.md and other_papers/TODOs.md: runs the research-skills script once per profile.
    python3 -I overleaf/official_review/todo_status.py      # run by knowledge-base/kb_cron.py every 15 minutes
"""
import glob
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SKILL = "skills/sync-official-review/todo_status.py"
PROFILES = ["sync-official-review.md", "sync-official-review_other-papers.md"]   # our own reviews, then other people's papers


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
    script = find()
    for name in PROFILES:   # stop at the first failure, so kb_cron.py logs that list's FAIL line
        rc = subprocess.run([sys.executable, "-I", script, "--root", ROOT, "--profile", os.path.join(ROOT, ".claude", "skill-profiles", name)]).returncode
        if rc:
            sys.exit(rc)
