#!/usr/bin/env python3
"""Price a judge's Step 4 table (prompt.md): GPU hours from run_times.json, finish times in the judge's order, fits/late per paper.
    python3 overleaf/price_step4.py overleaf/feedback/output/acl2027/by_claude/step4.md [--now "2026-12-07 21:00"] [--concurrency 3]
    python3 overleaf/price_step4.py --check-prompt overleaf/prompt.md
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
PST = ZoneInfo("America/Los_Angeles")
COST_PART = re.compile(r"^(\d[\d,]*|unknown|\?)\s*(?:x|×)?\s*([a-z0-9][a-z0-9-]*)$")
NO_GPU = {"none", "", "-", "n/a", "cpu", "writing", "human", "api"}


def load_inputs():
    with open(os.path.join(HERE, "run_times.json"), encoding="utf-8") as f:
        d = json.load(f)
    hours = {r["key"]: r["median_h"] for r in d["run_types"]}
    deadlines = {k: dt.datetime.strptime(v, "%Y-%m-%d %H:%M").replace(tzinfo=PST) for k, v in d["deadlines_pst"].items()}
    return d, hours, deadlines


def when(t):
    return f"{t:%a %b} {t.day}, {t.hour % 12 or 12}:{t:%M} {'AM' if t.hour < 12 else 'PM'}"


def long_date(t):
    return f"{t:%a %b} {t.day} {t.year}, {t.hour % 12 or 12}:{t:%M} {'AM' if t.hour < 12 else 'PM'}"


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def plain(text):
    return re.sub(r"[^a-z0-9#+ -]", "", text.lower().replace("`", "")).strip()


def find_table(md):
    """Return (header index map, data rows) of the first markdown table with action, paper and cost columns."""
    blocks, cur = [], []
    for line in md.splitlines():
        if line.lstrip().startswith("|"):
            cur.append(line)
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    for b in blocks:
        head = [plain(c) for c in cells(b[0])]
        col = {}
        for name in ("action", "paper", "gain", "cost"):
            hit = [i for i, h in enumerate(head) if name in h]
            if hit:
                col[name] = hit[0]
        if {"action", "paper", "cost"} <= col.keys():
            col["id"] = next((i for i, h in enumerate(head) if h in ("#", "id", "task", "todo")), 0)
            rows = [cells(r) for r in b[1:] if not re.fullmatch(r"[\s|:-]+", r)]
            return col, rows
    sys.exit("FATAL: no table with action, paper and cost columns in the judge's answer")


def paper_of(text):
    t = text.lower()
    hits = [name for k, name in (("bench", "Bench2Evidence"), ("acl", "ACL"), ("icml", "ICML")) if k in t]
    return hits[0] if len(hits) == 1 else None


def price_cost(text, hours):
    """Return (gpu hours or None, problem or '')."""
    t = text.lower().replace("`", "").replace("*", "").strip()
    if t in NO_GPU:
        return 0.0, ""
    total, problem = 0.0, ""
    for part in [p.strip() for p in t.split("+")]:
        m = COST_PART.match(part)
        if not m:
            return None, f"cannot read cost part '{part}'"
        count, key = m.groups()
        if key not in hours:
            return None, f"run type '{key}' has no measurement"
        if count in ("unknown", "?"):
            problem = f"no count for {key}"
            continue
        total += int(count.replace(",", "")) * hours[key]
    return (None, problem) if problem else (total, "")


def price(path, hours, deadlines, now, conc):
    with open(path, encoding="utf-8") as f:
        col, rows = find_table(f.read())
    out, bad, used, lower_bound = [], 0, 0.0, False
    for r in rows:
        def get(k, r=r):
            return r[col[k]] if k in col and col[k] < len(r) else ""
        action = (get("action").split() or ["?"])[0].strip("*:,.").upper()
        paper = paper_of(get("paper"))
        h, problem = price_cost(get("cost"), hours)
        if action in ("DELETE", "MERGE"):
            gpu, finish, check = "-", "-", f"{action.lower()}d"
        elif problem:
            bad += "has no measurement" in problem or "cannot read" in problem
            gpu, finish, check = "?", "unknown", problem
            lower_bound = True
        elif h == 0:
            gpu, finish, check = "0", "no measurement", "not a GPU run"
        else:
            used += h / conc
            t = now + dt.timedelta(hours=used)
            gpu = f"{h:.1f}"
            finish = ("at least " if lower_bound else "") + when(t)
            if paper is None:
                check = "paper unclear"
                bad += 1
            else:
                check = ("fits " if t <= deadlines[paper] else "LATE for ") + paper
        out.append([get("id"), action, paper or get("paper"), get("gain"), get("cost"), gpu, finish, check])
    return out, bad


def check_prompt(prompt_path, d, deadlines):
    with open(prompt_path, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"^## STEP 4.*?(?=^## STEP 5)", text, flags=re.S | re.M)
    if not m:
        sys.exit("FATAL: no '## STEP 4' section before '## STEP 5' in " + prompt_path)
    block, errors = m.group(0), []
    for r in d["run_types"]:
        row = re.search(r"^\|\s*" + re.escape(r["key"]) + r"\s*\|[^|\n]*\|\s*([\d.]+)\s*\|", block, flags=re.M)
        if not row:
            errors.append(f"run type '{r['key']}' missing from the Step 4 table")
        elif abs(float(row.group(1)) - r["median_h"]) > 0.0051:
            errors.append(f"'{r['key']}': prompt says {row.group(1)} h, run_times.json says {r['median_h']}")
    for paper, t in deadlines.items():
        if long_date(t) not in block:
            errors.append(f"{paper} deadline '{long_date(t)}' not written in Step 4")
    for e in errors:
        print("FAIL:", e)
    print(f"check-prompt: {len(errors)} problem(s) in Step 4 of {prompt_path}")
    return 1 if errors else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("answers", nargs="*", help="judge step4.md files")
    ap.add_argument("--now", help="start of the GPU lane, PST, 'YYYY-MM-DD HH:MM' (default: now)")
    ap.add_argument("--concurrency", type=float, default=3.0,
                    help="GPU jobs at once (default 3: watchdog estimate, not a logged series)")
    ap.add_argument("--check-prompt", help="check that prompt.md Step 4 matches run_times.json")
    a = ap.parse_args()
    d, hours, deadlines = load_inputs()
    if a.check_prompt:
        return check_prompt(a.check_prompt, d, deadlines)
    if not a.answers:
        ap.error("give at least one step4.md, or --check-prompt")
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M").replace(tzinfo=PST) if a.now else dt.datetime.now(PST)
    status = 0
    for path in a.answers:
        rows, bad = price(path, hours, deadlines, now, a.concurrency)
        dst = os.path.join(os.path.dirname(path), "step4_priced.md")
        lines = [f"# Step 4 priced: {path}", "",
                 f"GPU lane starts {when(now)} PST and runs the judge's rows in its order, {a.concurrency:g} jobs at once "
                 "(an estimate from the watchdog checks, not a logged series). GPU hours: medians in run_times.json, "
                 "measured from the GPU box job logs of Dec 2 to 6 2026.", "",
                 "| # | Action | Paper | Gain | Cost | GPU h | Finish (PST) | Deadline check |", "|---|---|---|---|---|---|---|---|"]
        lines += ["| " + " | ".join(c.replace("|", "/") for c in r) + " |" for r in rows]
        with open(dst, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        late = sum("LATE" in r[7] for r in rows)
        print(f"{path}: {len(rows)} rows, {late} late, {bad} unreadable -> {dst}")
        status |= 1 if bad else 0
    return status


if __name__ == "__main__":
    sys.exit(main())
