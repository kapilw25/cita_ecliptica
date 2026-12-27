"""ETA picture of the last ACL GPU batch: one row per open task of the paper, with progress, finish time and the auto-stop time (PST). CPU.
    python3 scripts/gpu_box/acl_eta.py --out logs/acl_eta.png      # one read-only ssh call; prints one summary line
"""

import argparse
import datetime as dt
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SSH = ["ssh", "-p", "9029", "-o", "BatchMode=yes", "-o", "ConnectTimeout=30", "-o", "LogLevel=ERROR", "root@23.246.154.113"]
PST = dt.timezone(dt.timedelta(hours=-8))
RENTED = dt.datetime(2026, 12, 27, 3, 1, tzinfo=PST)     # /root/hasbooted on the box
RATE = 1.083                                             # dollars per hour (vast.ai console, Sun Dec 27 2026)
NET = 2.5                                                # dollars of network traffic: about 190 GB at 1.3 cents
CREDIT = 34.42                                           # vast.ai credit the owner showed at 3:25 AM PST that day
CARD_GB, MAX_JOBS, STEPS = 95, 4, 1347
SOLO_TRAIN_H = 1.45                                      # 1,347 steps at 3.5 s alone on this card, plus loading (measured Sun Dec 27 2026)
COPY_H = 0.4                                             # two idle checks, last copy to the devbox, stop
# hours beside other jobs, from the per-model times of the Dec 16 2026 logs (HF answers, vLLM answers, both judges) after the speedups of Dec 27
HOURS = {"g31_guard": 0.3, "g38_zephyr": 0.15, "g38_decoding": 0.7, "g38_rate1": 1.7, "wait_translate": 0.4, "g34_g28_a": 1.9, "g34_g28_b": 1.4,
         "g35_switch": 1.0, "g37_control_table": 1.3, "g38_rate1_xs": 1.0, "g32_fixed": 0.4, "g32_k": 0.8, "g27_capability": 0.8,
         "g38_margins": 0.3, "g36_eval_n": 2.4, "g36_eval_p": 1.5, "g30_api": 0.5, "wait_g29": 1.2, "wait_judges": 1.8}
T = ["train_g36_nonsense2c_s3407", "train_g36_permissive1c_x2_s3407", "train_g36_nonsense2c_s1", "train_g36_permissive1c_x2_s1",
     "train_g36_nonsense2c_s2", "train_g36_permissive1c_x2_s2"]
TASKS = [  # id, question, jobs it needs
    ("G36", "Does the meaning of the two rules matter?", T + ["g38_margins", "g36_eval_n", "g36_eval_p", "wait_judges"]),
    ("G33", "Does a bigger judge agree on unseen rules?", ["wait_judges"]),
    ("G28", "Does the switch work in Spanish, German, Thai?", ["wait_translate", "g34_g28_a", "g34_g28_b", "wait_judges"]),
    ("G34", "What if the user argues, or the rule is swapped?", ["g34_g28_a", "g34_g28_b", "wait_judges"]),
    ("G35", "Can a model switch without this training?", ["g35_switch", "wait_judges"]),
    ("G27", "Does instruction following survive?", ["g27_capability"]),
    ("G29", "Do style rules work on code, stories, homework?", ["wait_g29"]),
    ("G31", "Does harmful content change?", ["g31_guard"]),
    ("G30", "Our checks on one real chat model", ["g30_api"]),
    ("G37", "The five empty cells of Table 1", ["g37_control_table"]),
    ("G32", "The three empty cells of Table 2", ["g32_fixed", "g32_k"]),
    ("G38", "The last empty cells of Tables 2, 3 and 4", ["g38_rate1", "g38_rate1_xs", "g38_decoding", "g38_zephyr", "g38_margins"])]
PEOPLE = [("H4", "Three people read 150 more answers", "raters"), ("H3", "Three people read 213 answers", "raters"), ("N6b", "The code link for reviewers", "you, 5 min")]
TODOS = Path(__file__).resolve().parents[2] / "overleaf/official_review/TODOs.md"   # its Open tasks table holds the estimated pp per task


def gains():
    """{task: (low, high)} percentage points of acceptance chance, from the Open tasks table."""
    out = {}
    for m in re.finditer(r"^\| (\w+) \| \+?(\d+) to \+(\d+) \|", TODOS.read_text(encoding="utf-8"), re.M):
        out[m[1]] = (int(m[2]), int(m[3]))
    missing = [t[0] for t in TASKS + PEOPLE if t[0] not in out]
    if missing:
        raise SystemExit(f"FATAL: no pp in {TODOS.name} for {missing}")
    return out


REMOTE = r"""
date +%s; echo ==pos; cat /root/queue_pos; echo ==jobs; cut -d'|' -f1 /root/jobs.txt; echo ==gb; cat /root/job_gb.txt; echo ==log; cat /root/queue.log
echo ==done; grep ^EXIT /root/jobs_done.txt; echo ==live; tmux ls -F '#{session_name}'; echo ==steps
cd /root/cita_ecliptica/logs; for f in train_*.log; do echo "$f $(tail -c 3000 $f | tr '\r' '\n' | grep -aoE '[0-9]+/1347 \[[0-9:]+<[0-9:]+' | tail -1)"; done
echo ==health; tail -30 /root/health.log; echo ==gpu; nvidia-smi --query-gpu=utilization.gpu,power.draw,memory.used --format=csv,noheader,nounits
echo ==util; tail -60 /root/gpu_util.log
"""


def sections(text):
    out, k = {"now": []}, "now"
    for ln in text.split("\n"):
        if ln.startswith("=="):
            k = ln[2:]
            out[k] = []
        elif ln.strip():
            out[k].append(ln.strip())
    return out


def clock(hhmm, now):
    """Latest moment at or before now with this UTC clock time (queue.log and jobs_done.txt carry no date; every job is shorter than a day)."""
    h, m = map(int, hhmm.split(":"))
    t = now.astimezone(dt.timezone.utc).replace(hour=h, minute=m, second=0)
    return t if t <= now + dt.timedelta(minutes=2) else t - dt.timedelta(days=1)


def speed(j, active):
    """How fast a job moves beside the others (1 = alone). Measured on this card Sun Dec 27 2026: 3.5 s a step alone, about 4.9 with two trainings, 8 to 12
    while an answer job holds the card. Answer jobs: HOURS come from boxes that already ran two or three jobs at a time."""
    trains = sum(k.startswith("train_") for k in active)
    answers = len(active) - trains
    if j.startswith("train_"):
        return {0: {1: 1.0, 2: 0.72}.get(trains, 0.5), 1: 0.4}.get(answers, 0.3)
    return {1: 1.0, 2: 0.8}.get(answers, 0.6)


def simulate(s):
    """(start, finish, state) per job: ended jobs from the logs, running and queued ones by replaying the queue's own rules with shared speed."""
    now = dt.datetime.fromtimestamp(int(s["now"][0]), dt.timezone.utc)
    own = {ln.split()[0]: int(ln.split()[1]) for ln in s["gb"]}
    begun, ended, steps = {}, {}, {}
    for ln in s["log"]:
        m = re.match(r"(\d\d:\d\d) (?:started|holding queue:) (\S+)", ln)
        if m:
            begun[m[2]] = clock(m[1], now)
    for ln in s["done"]:
        _, code, name, at = ln.split()[:4]
        ended[name] = (clock(at, now), "done" if code == "0" else "failed")
    for ln in s["steps"]:
        m = re.match(r"(\S+)\.log (\d+)/\d+ \[([\d:]+)<", ln)
        if m:
            steps[m[1]] = int(m[2])
    live, pos, names = set(s["live"]), int(s["pos"][0]), list(dict.fromkeys(s["jobs"]))
    start, fin, state = {}, {}, {}
    for j, (at, st) in ended.items():
        if j not in live and not (st == "failed" and j in s["jobs"][pos:]):     # a failed job queued again is queued, not failed
            start[j], fin[j], state[j] = begun.get(j, at), at, st
    work = lambda j: SOLO_TRAIN_H if j.startswith("train_") else HOURS.get(j, 0.0)  # noqa: E731
    gate = lambda j: j in ("wait_eval1", "wait_g36_trained", "wait_lanes")  # noqa: E731
    left, todo = {}, []
    for j in names:
        if j in fin:
            continue
        if j in live or (j.startswith("wait_") and not gate(j) and j in begun and s["jobs"].index(j) == pos):
            done = steps.get(j, 0) / STEPS * work(j) if j.startswith("train_") else (now - begun.get(j, now)).total_seconds() / 3600
            left[j], start[j], state[j] = max(0.08, work(j) - done), begun.get(j, now), "running"
        else:
            todo.append(j)
    def gb(j, first):
        whole = 90 if j in ("wait_translate", "wait_g29", "wait_judges") else 38
        return own.get(j, (36 if first else 25) if j.startswith("train_") else whole)
    t = now
    while left or todo:
        while todo:
            j = todo[0]
            before = [x for x in names[:names.index(j)] if not x.startswith("wait_")]
            need = {"wait_eval1": T[:2], "wait_g36_trained": T}.get(j, before) if gate(j) else []
            if any(x in left for x in need) or any(k.startswith("wait_") for k in left):
                break
            if gate(j):
                start[j], fin[j], state[j] = t, t, "queued"
            elif len(left) < MAX_JOBS and sum(gb(k, False) for k in left) + gb(j, True) <= CARD_GB:
                left[j], start[j], state[j] = work(j), t, "queued"
            else:
                break
            todo.pop(0)
        v = {j: speed(j, left) for j in left}
        step = min(left[j] / v[j] for j in left)
        t += dt.timedelta(hours=step)
        for j in list(left):
            left[j] -= step * v[j]
            if left[j] < 1e-6:
                fin[j] = t
                del left[j]
    return now, start, fin, state, steps


def when(t):
    return t.astimezone(PST).strftime("%a %-I:%M %p")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    r = subprocess.run([*SSH, REMOTE], capture_output=True, text=True, timeout=90)
    s = sections(r.stdout)
    if "gpu" not in s or not s["gpu"]:
        raise SystemExit(f"FATAL: the box did not answer: {r.stderr[-200:]}")
    now, start, fin, state, steps = simulate(s)
    last = max(fin.values())
    stop = last + dt.timedelta(hours=COPY_H)
    util, power, mem = [float(x) for x in s["gpu"][0].split(",")]
    quarter = [int(x.split()[1]) for x in s["util"] if int(x.split()[0]) > now.timestamp() - 900]
    avg = sum(quarter) / len(quarter) if quarter else util
    spent, total = [(x - RENTED).total_seconds() / 3600 * RATE + NET for x in (now, stop)]

    F = lambda n, b=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", n)  # noqa: E731
    W, RH, X0, X1 = 2150, 62, 1290, 1800
    H = 270 + RH * (len(TASKS) + len(PEOPLE)) + 120
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    ink, grey, green, blue, orange, red = "#1c1c1c", "#6b6b6b", "#2e8b57", "#2f6fd6", "#d67814", "#c62828"
    d.text((40, 24), f"GPU stops itself: {when(stop)} PST (estimate)", font=F(44, True), fill=ink)
    d.text((40, 84), f"GPU, average of the last 15 minutes: {avg:.0f}%", font=F(30, True), fill=green if avg >= 85 else orange if avg >= 25 else red)
    d.text((860, 88), f"now {util:.0f}%, {power:.0f} of 300 W, {mem / 1024:.0f} of 96 GB.  Updated {when(now)} PST.", font=F(24), fill=grey)
    over = total > CREDIT
    d.text((40, 124), f"Cost so far ${spent:.0f}, at the stop about ${total:.0f}. Vast credit was ${CREDIT:.2f}" + (": ADD CREDIT, or the box dies early." if over else ": enough, with little to spare." if total > CREDIT - 8 else ": enough."),
           font=F(26, True), fill=red if over else orange if total > CREDIT - 8 else green)
    y = 190
    for x, h in ((40, "Task"), (140, "Acceptance boost"), (440, "Question"), (1130, "Status"), (X0 + 90, "Timeline"), (X1 + 30, "Answer ready (PST)")):
        d.text((x, y), h, font=F(24, True), fill=ink)
    span = (stop - RENTED).total_seconds()
    px = lambda t: X0 + (X1 - X0) * max(0, min(1, (t - RENTED).total_seconds() / span))  # noqa: E731
    y += 44
    pp = gains()
    rows = sorted([(*t, None) for t in TASKS] + [(t, q, None, who) for t, q, who in PEOPLE], key=lambda k: (-pp[k[0]][1], -pp[k[0]][0]))

    def boost(tid, y):
        lo, hi = pp[tid]
        u = 26      # pixels per point
        d.rectangle((140, y + 12, 140 + hi * u, y + 32), fill="#cfe6d6")
        if lo:
            d.rectangle((140, y + 12, 140 + lo * u, y + 32), fill=green)
        d.text((140 + 5 * u + 14, y + 8), f"+{lo} to +{hi}" if lo else f"0 to +{hi}", font=F(24, True), fill=green)

    n_done = 0
    for tid, q, jobs, who in rows:
        d.line((40, y - 8, W - 40, y - 8), fill="#e4e4e4")
        boost(tid, y)
        d.text((440, y + 8), q, font=F(24), fill=ink)
        if who:
            d.text((40, y + 6), tid, font=F(27, True), fill=orange)
            d.text((1130, y + 8), who, font=F(24, True), fill=orange)
            d.text((X0 + 90, y + 8), "no GPU needed", font=F(24), fill=grey)
            d.text((X1 + 30, y + 8), "by Sat Jan 2", font=F(24), fill=orange)
            y += RH
            continue
        end = max(fin[j] for j in jobs)
        st = [state[j] for j in jobs]
        if all(x == "done" for x in st):
            word, c = "done", green
            n_done += 1
        elif "failed" in st:
            word, c = "fixing", red
        elif "running" in st or "done" in st:
            word, c = ("running", blue) if "running" in st else ("part done", blue)
        else:
            word, c = "queued", grey
        d.text((40, y + 6), tid, font=F(27, True), fill=c)
        d.text((1130, y + 8), word, font=F(24, True), fill=c)
        d.rounded_rectangle((X0, y + 10, X1, y + 34), 8, fill="#efefef")
        for j in jobs:
            a = px(start[j])
            d.rectangle((a, y + 10, max(a + 3, px(fin[j])), y + 34), fill={"done": green, "running": blue, "failed": red}.get(state[j], "#b9c4d6"))
        d.text((X1 + 30, y + 6), when(end), font=F(27, True), fill=c)
        y += RH
    d.line((px(now), 226, px(now), y - 10), fill=red, width=3)
    d.text((px(now) - 14, 204), "now", font=F(18, True), fill=red)
    d.text((40, y + 14), "Best boost first. Boost = my estimate of percentage points of ACL acceptance chance if the result is good. The boosts do not add up.", font=F(22), fill=grey)
    d.text((40, y + 46), "Timeline: green finished, blue running, grey queued. The box stops only after every result is copied. A failed job holds the stop for 90 minutes.", font=F(22), fill=grey)
    im.save(args.out)
    tr = ", ".join(f"{k.removeprefix('train_g36_')} {100 * n // STEPS}%" for k, n in steps.items() if state.get(k) == "running")
    bad = [j for j, x in state.items() if x == "failed"]
    print(f"{n_done} of {len(TASKS)} GPU tasks done; training {tr or 'none'}; GPU {avg:.0f}% average of the last 15 min; stop {when(stop)} PST; "
          f"${spent:.0f} so far, ${total:.0f} at stop{'; FAILED ' + ' '.join(bad) if bad else ''}")


if __name__ == "__main__":
    main()
