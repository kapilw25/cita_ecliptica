#!/usr/bin/env python3
"""Status dots for official_review/TODOs.md from the task statuses in overleaf/TODOs.md and overleaf/TODOs_done.md (owner Sun Dec 13 2026).
    python3 overleaf/official_review/todo_status.py      # rewrites only the leading dots of the two fix columns; run by knowledge-base/kb_cron.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OVERLEAF = os.path.dirname(HERE)
TARGET = os.path.join(HERE, "TODOs.md")
SOURCES = [os.path.join(OVERLEAF, "TODOs.md"), os.path.join(OVERLEAF, "TODOs_done.md")]
DOT = {"done": "🟢", "part": "🟡", "queued": "🔵", "open": "🔴", "skip": "⚪"}
DOTS = tuple(DOT.values())
ID = re.compile(r"(?<![\w-])([GHNR]\d+[a-z]?)(?![\w-])")
# How much of the reviewer's ask our plan covers (one-time judgment per row, owner pick Sun Dec 13 2026: the reviewer dot may differ
# from ours). full: reviewer dot = our dot; part: never green (some asks are dropped or deferred); none: grey, the new direction drops it.
COVER = {"O1": "part", "O2": "none", "O3": "part", "O4": "part", "O5": "part", "O6": "part", "O9": "none", "O11": "none",
         "O24": "part", "O31": "none", "O32": "none", "O33": "none", "O34": "part"}


def state(cell):
    c = cell.strip()
    if c.startswith("✅"):
        return "done"
    if c.startswith("🟡"):
        return "part"
    if c.startswith("⏳"):
        return "queued"
    if c.startswith("🔴"):
        return "open"
    if c.startswith(("⚪", "🔵", "🗑️")):
        return "skip"
    return None


def task_status():
    found = {}
    for path in SOURCES:
        head = None
        for line in open(path, encoding="utf-8"):
            if not line.startswith("|"):
                head = None
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if head is None:
                head = cells
                continue
            m = re.match(r"^([GHNR]\d+[a-z]?)$", cells[0])
            col = next((i for i, h in enumerate(head) if "Status" in h), None)
            if m and col is not None and col < len(cells) and state(cells[col]):
                found[m.group(1)] = state(cells[col])
    return found


def combine(states):
    s = set(states)
    if not s:
        return None
    if s - {"skip"}:      # a deferred or deleted task beside live ones is a plan choice; the reviewer dot (COVER) carries it
        s -= {"skip"}
    if s == {"done"}:
        return "done"
    if s == {"skip"}:
        return "skip"
    if s & {"done", "part"}:
        return "part"
    if "queued" in s and "open" not in s:
        return "queued"
    return "open"


def strip_dot(cell):
    c = cell.strip()
    for d in DOTS:
        if c.startswith(d):
            return c[len(d):].strip()
    return c


def main():
    status = task_status()
    lines = open(TARGET, encoding="utf-8").read().split("\n")
    unknown, rows = set(), 0
    for i, line in enumerate(lines):
        m = re.match(r"^\| \*\*(O\d+)\*\*", line)
        if not m:
            continue
        oid = m.group(1)
        issue, ask, fix = [c for c in line.strip().strip("|").split("|")][:3]
        ids = ID.findall(strip_dot(fix)) + ID.findall(issue)
        unknown |= {t for t in ids if t not in status}
        ours = combine([status[t] for t in ids if t in status]) or ("skip" if strip_dot(fix).startswith("🚫") else "open")
        cover = COVER.get(oid, "full")
        theirs = "skip" if cover == "none" else ("part" if cover == "part" and ours == "done" else ours)
        lines[i] = f"|{issue}| {DOT[theirs]} {strip_dot(ask)} | {DOT[ours]} {strip_dot(fix)} |"
        rows += 1
    if unknown:
        print(f"todo_status FAIL: task ids not found in TODOs.md or TODOs_done.md: {', '.join(sorted(unknown))}")
        return 1
    text = "\n".join(lines)
    if text != open(TARGET, encoding="utf-8").read():
        open(TARGET, "w", encoding="utf-8").write(text)
        print(f"review TODO dots: {rows} rows updated")
    else:
        print(f"review TODO dots: {rows} rows, no change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
