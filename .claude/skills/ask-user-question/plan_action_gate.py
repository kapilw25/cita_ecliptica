#!/usr/bin/env python3
"""PreToolUse hook: a PLAN-CHANGING ACTION needs a written plan check first (owner 2026-11-06 ~18:45 UTC).

Owner: "Re-AUDIT whether /ask-user-question is really capable to call your LAZY actions? With no reasoning, only being yes-man".
Audit (same hour): proposal_guard.py reads only reply WORDING; on today's five real failures it caught 0 of 5:
  - a question ("is this ETA ask aligned with the plan note or differs?") read as an order: 8 Opus/Terra M1 cells killed, 10 Sonnet cells started;
  - six T2-T8 builders spawned against "one task chain at a time";
  - "Agreed, ..." with no check; "Stopping the Terra and Opus M1 cells ..."; the idle-GPU excuse.
The gap is the ACTION, so this hook gates actions, not words.

Gated actions:
  1. Bash: `kill` / TaskStop-like stops of any process whose command line (or a descendant's) is an M1/M2/parity/lane job or queue;
  2. Bash: a launch of the M1/M2 runners (m1_gpt_queue.sh, m1_gpt_fresh.sh, m1_gpt_tune.sh, m2_gpt_walks.sh);
  3. Agent: a builder brief that names a task chain other than logs/handover/active_task.json.
Each gated Bash action passes only with logs/handover/plan_check.json written in the last 15 min:
  {"basis": "plan" | "order", "plan_row": "<a line copied verbatim from the plan note>", "owner_words": "<verbatim from the latest owner message>",
   "action": "<what and why>"}
  - basis "plan": plan_row must be found verbatim in notes/v21_a_hospital_env_bench_plan_2026-10-28.md (the action carries out the current plan).
  - basis "order": owner_words must appear verbatim in the latest genuine user message of the transcript, and that sentence must not be a question
    (no "?" and none of: align, differ, is this, was it, why, how, what, should, could, would, can you) - a question gets a comparison, never an action.
A dead or crashed job (lane_gpu_check / watchdog finding) is still stopped through basis "plan" with the row that the job breaks.
"""
import json, os, re, subprocess, sys, time

ROOT = "/workspace/dataset-bench-lab"
CHECK = f"{ROOT}/logs/handover/plan_check.json"
PLAN = f"{ROOT}/papers/p03-spatial-agent-bench/notes/v21_a_hospital_env_bench_plan_2026-10-28.md"
ACTIVE = f"{ROOT}/logs/handover/active_task.json"
JOB_RX = re.compile(r"m1_gpt_queue|m1_gpt_fresh|m1_gpt_tune|m2_gpt_walks|--tag (m1|m1f|m2)_|t\d+_parity|v21_task_model_run|claude -p --safe-mode")
LAUNCH_RX = re.compile(r"(\bbash\s+(-\w+\s+)*(\S*/)?|\./|\bsh\s+)(m1_gpt_queue|m1_gpt_fresh|m1_gpt_tune|m2_gpt_walks)\.sh\b")   # an EXECUTION only; reading the script (sed, grep, cat) is not a launch (false refusal 2026-11-06 19:40 UTC)
TASK_RUN_RX = re.compile(r"\b(python3?|lane_mem\.py|fast_run\.py|lane_sdg\.py|lane_kitcache\.py|lane_vpoff\.py)\s+(\S+/)?(v21_task_model_run|v21_t\d+_\w+|t\d+_(oracle|chain|repl|world|probe)\w*|parity_t\d+\w*)\.py\b")   # a RUN (python <task script>), not a read (grep/sed/cat)


STEP4_RX = re.compile(r"\b(overleaf|latexmk|main\.tex|suppl\.tex|build_paper\.sh|paper layout|paper's (?:text|tables|figures|numbers)|cvpr-reviewer|reviewer pass|first figure of the paper)\b", re.I)
STEP3_RX = re.compile(r"\b(ablation runs?|run the ablations?|floor runs?|do-nothing agent runs?|random-call agent runs?|link test on (?:every|all) links?|reminder test runs?|three walks per cell)\b", re.I)


def tasks_named(txt):
    """task chains a text names: T<N> or t<N>_ file names; a range such as "T1-T10" or "T1..T10" names no task (2026-11-06 audit: a brief that said
    "Fix the T3 bag hook drop in t3_oracle.py" passed the old check, which needed the words chain/scripted/builder)"""
    t = re.sub(r"\bT(10|[1-9])\s*(?:-|–|\.\.|to)\s*T(10|[1-9])\b", " ", txt)
    out = {f"T{n}" for n in re.findall(r"\bT(10|[1-9])(?:\.\d\d)?\b", t)}
    out |= {f"T{n}" for n in re.findall(r"\bt(10|[1-9])_[a-z]", t)}
    return out


QUESTION_RX = re.compile(r"\?|\b(align|aligns|differ|differs|is this|was it|why|how|what|should|could|would|can you)\b", re.I)


def owner_last(path):
    last = ""
    try:
        for line in open(path, encoding="utf-8", errors="replace"):
            try: e = json.loads(line)
            except ValueError: continue
            if e.get("type") != "user" or e.get("isMeta") or e.get("isCompactSummary"): continue
            c = (e.get("message") or {}).get("content")
            if isinstance(c, str): t = c
            elif isinstance(c, list): t = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
            else: continue
            if t.strip() and not t.lstrip().startswith(("<system-reminder", "<task-notification", "[SYSTEM", "Stop hook", "HAWK ORDER")): last = t   # 2026-11-09 HAWKFIX1: a typed hawk order is not the owner's own words
    except OSError: pass
    return last


def proc_tree():
    rows = [r.split(None, 2) for r in subprocess.run(["ps", "-eo", "pid=,ppid=,args="], capture_output=True, text=True).stdout.splitlines()]
    args = {int(p): a for p, pp, a in [r for r in rows if len(r) == 3]}
    kids = {}
    for p, pp, a in [r for r in rows if len(r) == 3]: kids.setdefault(int(pp), []).append(int(p))
    return args, kids


def is_job(pid, args, kids, depth=0):
    if JOB_RX.search(args.get(pid, "")): return True
    return depth < 4 and any(is_job(k, args, kids, depth + 1) for k in kids.get(pid, []))


def check_ok(transcript):
    try:
        if time.time() - os.path.getmtime(CHECK) > 900: return "plan_check.json is older than 15 min"
        c = json.load(open(CHECK))
    except (OSError, ValueError): return "no logs/handover/plan_check.json"
    if not c.get("action"): return "plan_check.json has no 'action'"
    if c.get("basis") == "plan":
        row = (c.get("plan_row") or "").strip()
        if len(row) < 20 or row not in open(PLAN, encoding="utf-8").read(): return "basis 'plan': plan_row is not a verbatim line of the plan note"
        # 2026-11-08 (owner DISCLAIMER0: "do not blindly change current runs for my NEW_ASKs, without ARGUING clashes with current_decisions using
        # /ask-user-question"): a launch or stop must carry out a row the OWNER set (pick, order, text, paste), never a row the session wrote from its own
        # reading. The T1 v5 launch (row source "Terra high passed T1 v4 whole") would have been refused here.
        src = row.rstrip(" |").split(" | ")[-1].lower() if " | " in row else ""
        if "owner" not in src: return "basis 'plan': the row's source cell names no owner pick, order or text; argue the clash with AskUserQuestion first (owner DISCLAIMER0, 2026-11-08)"
        return None
    if c.get("basis") == "order":
        w = (c.get("owner_words") or "").strip(); last = owner_last(transcript)
        own = re.sub(r'"""[\s\S]*?"""', " ", last)                                   # a pasted/quoted block is material, not an order
        own = "\n".join(l for l in own.splitlines() if not l.lstrip().startswith(">"))
        if len(w) < 8 or w not in own: return "basis 'order': owner_words are not verbatim in the owner's OWN words of the latest message (quoted blocks do not count)"
        if "?" in w.rstrip("? ").replace("ok?", "") or QUESTION_RX.match(w) or re.match(r"(?i)\s*(is|was|are|does|do|did|why|how|what|which|should|could|would|can)\b", w):
            return "basis 'order': the quoted owner words are a QUESTION; a question gets a comparison, never an action"
        return None
    return "basis must be 'plan' or 'order'"


def m1_wording_gap(path):
    """2026-11-11 ~00:25 UTC: the vqsnd M1 alone wording (overlay_t1_var_qsnd_m1.json) gave box joints 'relative to the Mayo trolley's centre'
    but not the centre, a fact the chained walk carries from T1.01 (trolley parked on the COUNT mark); Terra r73 picked at (2.86, 1.42) and
    (2.86, 1.31), 'nothing graspable' (target ~(2.862, 1.522)). An alone wording must state every reference point it measures from.
    Returns the first gap as text, or None."""
    try: d = json.load(open(path))
    except (OSError, ValueError): return None
    for task, steps in d.items():
        if task.startswith("_") or not isinstance(steps, dict): continue
        for k, st in steps.items():
            t = (st or {}).get("prompt_skills") if isinstance(st, dict) else None
            if not isinstance(t, str): continue
            for ref in sorted(set(re.findall(r"relative to the ([A-Za-z ]+?)'s centre", t))):
                if not re.search(re.escape(ref) + r"'s centre is [^.]*?at \(", t):
                    return f"{task}.0{k}: positions are 'relative to the {ref}'s centre' but the wording never states where that centre is"
    return None


def waiting_cover(tags):
    """(tag, 'Qnn (pattern)') for the first tag matched by a glob in the action/option1 of a question whose latest status is waiting_agreement."""
    import fnmatch
    last = {}
    try:
        for l in open("/workspace/dataset-bench-lab/logs/handover/questions.jsonl"):
            try: r = json.loads(l)
            except ValueError: continue
            if r.get("id"): last.setdefault(r["id"], {}).update(r)
    except OSError: return None
    for qid, r in last.items():
        if r.get("status") != "waiting_agreement": continue
        for pat in re.findall(r"[A-Za-z0-9_*]+\*[A-Za-z0-9_*]*", (r.get("action") or "") + " " + (r.get("option1") or "")):
            for t in tags:
                if fnmatch.fnmatch(t, pat): return (t, f"{qid} ({pat})")
    return None


def main():
    try: d = json.load(sys.stdin)
    except ValueError: return 0
    tool = d.get("tool_name", ""); ti = d.get("tool_input") or {}; tr = d.get("transcript_path", "")
    why = None
    if tool == "Bash":
        cmd = ti.get("command", "")
        # 2026-11-14 ~05:10 UTC (G1 hook; owner 2026-11-14 ~03:20 UTC "Pushing commitment from today 12 pm to 8 pm ? And still not completing?"):
        # the T3 start-1 ETA moved 8 times because the session wrote eta_commitments.json by hand. Every ETA write goes through
        # papers/p03-spatial-agent-bench/bench/hospital/eta_commit.py, which refuses a clock time before the failing step passed in a whole chain.
        if "eta_commitments.json" in cmd and "eta_commit.py" not in cmd and re.search(r"json\.dump|open\([^)]*['\"][wa]['\"]|os\.replace|>>?\s*\S*eta_commitments|\bsed\s+-i|\btee\b|\bcp\b|\bmv\b", cmd):
            print("plan_action_gate: refused, a direct write to eta_commitments.json; use bench/hospital/eta_commit.py (a clock time needs "
                  "--risky-log/--risky-sub with that sub-task GRADED PASS inside a whole chain, else --no-eta).", file=sys.stderr); return 2
        if LAUNCH_RX.search(cmd) and "bash -n" not in cmd:
            why = "launch of an M1/M2 runner"
        elif re.search(r"(^|[;&|\s])kill(\s|$)|kill_by_tag\.sh", cmd):   # 2026-11-08: kill_by_tag.sh (the project's stop tool) went unchecked
            args, kids = proc_tree()
            pids = [int(x) for x in re.findall(r"\b(\d{3,8})\b", cmd)]
            hit = [p for p in pids if p in args and is_job(p, args, kids)]
            # owner 2026-11-13 ~19:32 UTC "Build, unfreeze, break, stop, run anything but for the only CHORE scripted robot" not the chores whose
            # both starts are already benchmarked; ~19:58 UTC "modify all hooks stopping you from anything". A stop whose every pid is a
            # robot run (--tag t<N>_parity_skill_) of the robot focus chore needs no plan row or order.
            try: _fc = str(json.load(open(f"{ROOT}/logs/handover/robot_focus.json")).get("focus_chore", "")).lower()
            except Exception: _fc = ""
            if hit and _fc and all(re.search(rf"--tag {_fc}_parity_skill_\S+", args.get(p, "")) for p in hit): hit = []
            if hit: why = f"stop of M1/M2/parity jobs (pids {hit[:6]})"
            # 2026-11-10 ~23:50 UTC: a hawk order said "apply the 5-minute default, stop the Sol alone runs" for Q49, a question posted with
            # NO default (ask_countdown.py --needs-agreement, status waiting_agreement) after the safety check refused that stop without the
            # owner's own word. kill_by_tag.sh is hawk-pinned (hawk_watchdog restores it), so the gate lives here: a stop whose tag is covered by
            # a question still waiting for the owner's agreement is refused, whatever plan_check.json says; only the owner's answer lifts it.
            tags = set(re.findall(r"kill_by_tag\.sh\s+\d+\s+(\S+)", cmd))
            for p in pids:
                m_ = re.search(r"--tag (\S+)", str(args.get(p, "")))
                if m_: tags.add(m_.group(1))
            cov = waiting_cover(tags)
            if cov:
                print(f"plan_action_gate: refused, stop of {cov[0]} is covered by {cov[1]}, which waits for the owner's agreement (no default; "
                      "a timeout or a hawk order is not agreement). Record the owner's answer with ask_countdown.py answer first.", file=sys.stderr)
                return 2
        # M1 alone wording must state every reference point it measures from (see m1_wording_gap); checked on any command that runs a script
        # naming an alone-wording file (overlay_*_m1*.json or M1_OVERLAY=), so a builder's own driver copy is covered too.
        if re.search(r"\b(bash|sh|python3?)\b", cmd) and "bash -n" not in cmd:
            for ov in set(re.findall(r"(/\S*overlay_\w*_m1\w*\.json|(?<=M1_OVERLAY=)\S+\.json)", cmd)):
                gap = m1_wording_gap(ov.strip("'\""))
                if gap:
                    print(f"plan_action_gate: refused, M1 alone wording {ov} has a gap: {gap}. The alone run starts with no step before, so every "
                          "carried fact the step measures from must be stated (owner M1 rule: the carried fact is given).", file=sys.stderr)
                    return 2
        # ONE CHAIN, direct runs (2026-11-06 ~21:10 UTC audit: a T3 task script run with plain python skipped lane_run.sh and its one-task gate)
        if TASK_RUN_RX.search(cmd) and "bash -n" not in cmd:
            try: _a = json.load(open(ACTIVE)); act = _a["task"].upper(); acts = {str(x).upper() for x in (_a.get("tasks") or [act])}
            except Exception: act, acts = None, set()
            m = re.search(r"--task[ =](T?\d+)", cmd, re.I)
            named = {("T" + m.group(1).lstrip("Tt")).upper()} if m else tasks_named(cmd)
            if act and named - acts:
                print(f"plan_action_gate: refused, a direct run of {sorted(named - acts)} while the active task chain is {act} (owner 2026-11-06: only 1 TASK_CHAIN at a time).", file=sys.stderr)
                return 2
    elif tool == "Agent":
        txt = (ti.get("prompt", "") + " " + ti.get("description", ""))
        try: _a = json.load(open(ACTIVE)); act = _a["task"].upper(); acts = {str(x).upper() for x in (_a.get("tasks") or [act])}
        except Exception: act, acts = None, set()
        named = tasks_named(txt)
        if act and named - acts: why = f"builder brief names {sorted(named - acts)} while the active task chain is {act} (one chain at a time)"
        # 2026-11-13 ~04:45 UTC (owner QQ1 'Are you spreading GPU resources again in multiple chores [T3, T7, T8]? ... make code changes to enforce
        # FOCUS robot building'): active_task.json 'tasks' lists all 10 chores, so a builder brief for another chore's ROBOT passed. A robot-building
        # brief (robot / parity / scripted / variant words) may name only robot_focus.json focus_chore (plus chores it cites as already proven).
        if not why and re.search(r"\b(scripted[- ]robot|parity_t\d|parity_skill|robot (fix|build|variant|proof)|fix the robot|robot run)", txt, re.I):
            try:
                _rf = str(json.load(open(f"{ROOT}/logs/handover/robot_focus.json")).get("focus_chore") or "").upper()
                _pp = {k.upper() for k, v in json.load(open(f"{ROOT}/logs/handover/parity_proof.json")).items() if len(v) >= 2}   # proven on both starts
            except Exception: _rf, _pp = "", set()
            _other = named - {_rf} - _pp
            if _rf and _other: why = f"robot-building brief names {sorted(_other)} while the robot focus chore is {_rf} (owner Q126/Q128, QQ1 2026-11-13: one robot chore at a time)"
        # Mon Nov 16 2026 ~12:53 AM PST, owner: "step1) completing CHOREs step2) completing Brnchmarks step3) completing Ablations step4) completing
        # paper ... no parallel work & not jumping to next step still current or prev steps are copelted?" That night two paper helpers and a page
        # helper ran beside the chore build. logs/handover/step_order.json holds the step the owner's order is at; a helper brief for a LATER
        # step (paper work, ablation runs) is refused. Option audits (audit-goal) stay allowed: they only read.
        if not why and str(ti.get("subagent_type", "")) != "audit-goal":
            try: _so = json.load(open(os.environ.get("STEP_ORDER_FILE", f"{ROOT}/logs/handover/step_order.json")))
            except Exception: _so = {}
            _cur = int(_so.get("current_step") or 0)
            # owner Mon Nov 16 2026 ~4:55 PM PST: "rule R26-STEP-ORDER ... applies only for GPU runs, not for CPU ... ok?" and button Q257 (~5:10 PM PST,
            # "Yes, change the gate"): paper work needs no GPU, so a paper brief is no longer refused by the step order. Ablations are GPU runs and
            # stay under it. The switch is the owner's recorded words in step_order.json (cpu_work_any_step with its question id), read on every call.
            _cpu_ok = bool((_so.get("cpu_work_any_step") or {}).get("question"))
            for _n, _nm, _rx in ((4, "paper", STEP4_RX), (3, "ablations", STEP3_RX)):
                if _n == 4 and _cpu_ok: continue
                if _cur and _n > _cur and _rx.search(txt):
                    why = (f"the brief is step {_n} work ({_nm}) while the owner's step order is at step {_cur} ({(_so.get('names') or {}).get(str(_cur), '')}): "
                           "no parallel work and no jumping to a later step (owner Mon Nov 16 2026 ~12:53 AM PST)"); break
        if why: print(f"plan_action_gate: refused, {why}.", file=sys.stderr); return 2
        return 0
    if not why: return 0
    bad = check_ok(tr)
    if bad is None: return 0
    print(f"plan_action_gate (owner 2026-11-06: no plan change on a question, no yes-man): refused {why}: {bad}. Before this action write {CHECK} "
          "with basis 'plan' (a verbatim plan-note row this action carries out) or 'order' (the owner's verbatim, non-question words ordering it), plus 'action'. "
          "If the action reverses a recorded decision, show the owner the recorded reason first and ask once.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
