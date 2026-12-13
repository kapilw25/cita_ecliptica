#!/usr/bin/env python3
"""kb_ablation_tracker.py: writes tracker_ablation.md, the one file that lists every SwiPO ablation and check, its status, and how each
open draft (Bench2Evidence, ACL 2027) and the submitted drafts show it (table, figure, text mention, placeholder, or missing).

Owner Sat Dec 5 2026 ~8:25 PM PST: "similar to dataset-bench-lab/.../p03-spatial-agent-bench/knowledge-base/tracker_ablation.md ... create
cita_ecliptica/knowledge-base/tracker_ablation.md". Ported from the HospitalBench kb_ablation_tracker.py; kb_tracker.py calls it on every
15-minute sync (kb_cron.sh). Source of truth: the audit-ablation-coverage profile (.claude/skill-profiles/audit-ablation-coverage.md:
experiments from overleaf/TODOs_AI_n_official_review.md, overleaf/TODOs_done.md and the workshop Done table) read by research-skills check_coverage.py against every draft PDF.
    python3 kb_ablation_tracker.py      write tracker_ablation.md, print one line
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
OUT_JSON = os.path.join(ROOT, "logs", "ablation_cov.json")
OPEN = [("Bench2Evidence", "Bench2Evidence"), ("ACL", "ACL 2027")]          # (profile draft name, column title)
SUBMITTED = ["MATH4AI", "MultiRobust", "LoyalAgents", "SC4AI"]              # frozen: shown in one column, never rebuilt
TIME = re.compile(r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) \w{3} \d{1,2} \d{4},? \d{1,2}:\d{2} [AP]M P[SD]T")
ACL_TEX = os.path.join(ROOT, "overleaf", "v7_ACL_2027", "draft", "0_main.tex")
SHOW = {"TABLE": "✅ table", "FIGURE": "✅ figure", "MENTION": "✅ text", "MISSED": "❌ missing", "PLACEHOLDER": "🟡 placeholder",
        "EARLY-T": "🟡 early (table)", "EARLY-F": "🟡 early (figure)", "EARLY-M": "🟡 early (text)", "SKIPPED": "⚪ left out",
        "NOT-YET": "⏳ not yet", "UNVERIFIED": "❓ unverified"}
SHORT = {"TABLE": "table", "FIGURE": "figure", "MENTION": "text", "EARLY-T": "early table", "EARLY-F": "early figure", "EARLY-M": "early text"}
STATUS = {"done": "✅ done", "running": "🔧 running", "blocked": "⛔ blocked", "closed": "⚪ closed", "queued": "⏳ queued",
          "planned": "⏳ not started", "registered": "❓ registered"}


def pst(ts=None):
    t = dt.datetime.fromtimestamp(ts, ZoneInfo("America/Los_Angeles")) if ts else dt.datetime.now(ZoneInfo("America/Los_Angeles"))
    return t.strftime("%a %b %-d %Y %-I:%M %p %Z")


def acl_draft_date():
    r = subprocess.run(["git", "log", "-1", "--format=%ct", "--", ACL_TEX], cwd=ROOT, capture_output=True, text=True)
    return pst(int(r.stdout.strip())).rsplit(" ", 3)[0] if r.stdout.strip() else "unknown"


def main():
    cov = sorted(glob.glob("/root/.claude/plugins/cache/research-skills/research-skills/*/skills/audit-ablation-coverage/check_coverage.py"),
                 key=lambda p: [int(x) for x in re.search(r"/(\d+(?:\.\d+)+)/skills/", p).group(1).split(".")])
    if not cov:
        print("ablation tracker: check_coverage.py not found")
        return 1
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    r = subprocess.run(["python3", "-I", cov[-1], "--json", OUT_JSON], cwd=ROOT, capture_output=True, text=True, timeout=900)
    if not os.path.isfile(OUT_JSON) or os.path.getmtime(OUT_JSON) < dt.datetime.now().timestamp() - 900:
        print("ablation tracker: coverage run failed: " + (r.stderr or r.stdout)[-200:])
        return 1
    d = json.load(open(OUT_JSON))
    meta, sect = {}, ""
    for line in r.stdout.splitlines():   # name and status from the text matrix (| ID | Experiment | Status | ...)
        if line.startswith("=="):
            sect = line
            continue
        if "experiment x draft" not in sect:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0] in d["matrix"]:
            meta[cells[0]] = (cells[1], cells[2])
    prof = open(os.path.join(ROOT, ".claude", "skill-profiles", "audit-ablation-coverage.md")).read()
    full = {e["id"]: e["name"] for e in json.loads(prof.split("```json\n", 1)[1].split("\n```", 1)[0])["experiments"]}
    rows, done, shown = [], 0, {n: 0 for n, _ in OPEN}
    missing = []
    for eid, cells in d["matrix"].items():
        name = full.get(eid, meta.get(eid, (eid, "?"))[0])
        st = meta.get(eid, ("", "?"))[1]
        opens = [SHOW.get(cells.get(n, "?"), cells.get(n, "?")) for n, _ in OPEN]
        sub = [f"{s} ({SHORT[cells[s]]})" for s in SUBMITTED if cells.get(s) in SHORT]
        if st == "done":
            done += 1
            for n, _ in OPEN:
                shown[n] += cells.get(n) in ("TABLE", "FIGURE", "MENTION")
        for n, title in OPEN:
            if st == "done" and cells.get(n) == "MISSED":
                missing.append((name, title))
        rows.append(f"| {name} | {STATUS.get(st, st)} | " + " | ".join(opens) + f" | {'✅ ' + ', '.join(sub) if sub else '⚪ none'} |")
    b2e_miss = [m for m, t in missing if t == "Bench2Evidence"]
    acl_miss = [m for m, t in missing if t == "ACL 2027"]
    md = ["# Ablation tracker: every ablation and check, and where each draft shows it", "",
          f"Written by kb_ablation_tracker.py (called by kb_tracker.py on every 15-minute sync, kb_cron.sh), last run {pst()}. Do not edit by "
          "hand. Owner Sat Dec 5 2026 ~8:25 PM PST: the SwiPO copy of the HospitalBench tracker, one file for all ablations covered so far.", "",
          "**Legend:** ✅ done or shown · 🔧 running · ⛔ blocked · ⏳ not yet · 🟡 placeholder or early · ❌ missing · ⚪ closed or left out", "",
          "| 🧪 Ablation | 📍 Status | " + " | ".join(f"📄 {t}" for _, t in OPEN) + " | 🔒 Submitted drafts |",
          "|---|---|" + "---|" * len(OPEN) + "---|"] + rows + [
          "", f"🧒 ELI5: {done} ablations are finished; {shown['Bench2Evidence']} of them appear in the Bench2Evidence draft and {shown['ACL']} in "
          f"the ACL draft. A row marked ❌ is finished but missing from that draft. The ACL draft was last edited {acl_draft_date()}; "
          "the ACL writing task (N7, Dec 28 to Jan 3) fills its ❌ rows.", "",
          "Note: ⚪ left out means the plan keeps it out of that draft (the reason is in the audit-ablation-coverage profile: for "
          "Bench2Evidence, the Dec 3 rewrite to six checks, or a TODO B2E cell of ⬜). A keyword that also names a TODO row of the ACL "
          "skeleton table can count as shown; every keyword is chosen from result wording to avoid that."]
    if b2e_miss:
        md += ["", f"## ❌ Finished, planned for Bench2Evidence, missing ({len(b2e_miss)})", ""] + [f"- {m}" for m in b2e_miss]
    if acl_miss:
        md += ["", f"## ❌ Finished, planned for ACL 2027, not in the ACL draft yet ({len(acl_miss)})", ""] + [f"- {m}" for m in acl_miss]
    path = os.path.join(HERE, "tracker_ablation.md")
    new = "\n".join(md) + "\n"
    if TIME.sub("", open(path).read() if os.path.exists(path) else "") != TIME.sub("", new):   # a new time stamp alone is no change
        open(path, "w").write(new)
    print(f"ablation tracker: {len(rows)} ablations, {done} done, {shown['Bench2Evidence']} in Bench2Evidence, {shown['ACL']} in ACL, "
          f"{len(b2e_miss)} missing from Bench2Evidence, {len(acl_miss)} not yet in ACL")
    return 0


if __name__ == "__main__":
    sys.exit(main())
