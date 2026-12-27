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
CREDIT = 34.42                                           # vast.ai credit the owner showed at 3:25 AM PST that day
CARD_GB, MAX_JOBS, STEPS = 95, 4, 1347
COPY_H = 0.4                                             # two idle checks, last copy to the devbox, stop
# hours beside other jobs; the queue logs of Dec 15 to 18 2026 scaled to these jobs, replaced by the measured value once a job has ended
HOURS = {"train": 2.6, "g31_guard": 0.8, "g38_zephyr": 0.4, "g38_decoding": 0.6, "g38_rate1": 1.2, "wait_translate": 0.5, "g34_g28_a": 2.2,
         "g35_switch": 1.3, "g34_g28_b": 1.7, "g38_rate1_xs": 1.0, "g32_fixed": 0.5, "g37_control_table": 1.2, "g32_k": 0.9, "g27_capability": 0.8,
         "g38_margins": 0.3, "g36_eval_n": 2.6, "g36_eval_p": 2.3, "g30_api": 0.5, "wait_g29": 1.5, "wait_judges": 3.0}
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


def seconds(s):
    v = 0
    for p in s.split(":"):
        v = 60 * v + int(p)
    return v


def simulate(s):
    """Finish time per job (datetime, state): ended jobs from the logs, running and queued ones by replaying the queue's own rules."""
    now = dt.datetime.fromtimestamp(int(s["now"][0]), dt.timezone.utc)
    own = {ln.split()[0]: int(ln.split()[1]) for ln in s["gb"]}
    begun, ended = {}, {}
    for ln in s["log"]:
        m = re.match(r"(\d\d:\d\d) (?:started|holding queue:) (\S+)", ln)
        if m:
            begun[m[2]] = clock(m[1], now)
    for ln in s["done"]:
        _, code, name, at = ln.split()[:4]
        ended[name] = (clock(at, now), "done" if code == "0" else "failed")
    steps = {}
    for ln in s["steps"]:
        m = re.match(r"(\S+)\.log (\d+)/\d+ \[([\d:]+)<", ln)
        if m:
            steps[m[1]] = (int(m[2]), seconds(m[3]))
    measured = [(ended[t][0] - begun[t]).total_seconds() / 3600 for t in T if t in ended and ended[t][1] == "done" and t in begun]
    rates = [sec / n for t, (n, sec) in steps.items() if n > 60 and t not in ended]
    train_h = sum(measured) / len(measured) if measured else (max(rates) * STEPS / 3600 + 0.15 if rates else HOURS["train"])
    hours = lambda j: train_h if j.startswith("train_") else HOURS.get(j, 0)  # noqa: E731
    live = set(s["live"])
    pos = int(s["pos"][0])
    t, run, fin, state = now, {}, {}, {}
    for j, (at, st) in ended.items():
        if j not in live and not (st == "failed" and j in s["jobs"][pos:]):     # a failed job queued again is queued, not failed
            fin[j], state[j] = at, st
    for j in s["jobs"]:
        if j in fin:
            continue
        waits = j in ("wait_eval1", "wait_g36_trained", "wait_lanes")
        if j in live or (j.startswith("wait_") and j in begun and s["jobs"].index(j) == pos and not waits):
            if j in steps and steps[j][0] > 20:
                n, sec = steps[j]
                left = (STEPS - n) * sec / n / 3600 + 0.05
            else:
                left = max(0.1, hours(j) - (now - begun.get(j, now)).total_seconds() / 3600)
            run[j], state[j] = now + dt.timedelta(hours=left), "running"
    gb = lambda j, need: own.get(j, (36 if need else 25) if j.startswith("train_") else (90 if j in ("wait_translate", "wait_g29", "wait_judges") else 38))  # noqa: E731
    fin.update(run)
    active = dict(run)
    for j in s["jobs"]:
        if j in fin:
            continue
        if j in ("wait_eval1", "wait_g36_trained", "wait_lanes"):
            dep = {"wait_eval1": T[:2], "wait_g36_trained": T}.get(j, [x for x in s["jobs"][:s["jobs"].index(j)] if not x.startswith("wait_")])
            t = max([t] + [fin[x] for x in dep if x in fin])
            fin[j], state[j] = t, "queued"
            continue
        while True:
            active = {k: v for k, v in active.items() if v > t}
            if len(active) < MAX_JOBS and sum(gb(k, False) for k in active) + gb(j, True) <= CARD_GB:
                break
            t = min(active.values())
        end = t + dt.timedelta(hours=hours(j))
        fin[j], state[j] = end, "queued"
        active[j] = end
        if j.startswith("wait_"):
            t = end
    return now, fin, state, steps, train_h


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
    now, fin, state, steps, train_h = simulate(s)
    last = max(fin.values())
    stop = last + dt.timedelta(hours=COPY_H)
    util, power, mem = [float(x) for x in s["gpu"][0].split(",")]
    hist = [int(m[1]) for m in (re.search(r"gpu (\d+)%", x) for x in s["health"]) if m]
    hour = sum(hist) / len(hist) if hist else util
    spent, total = [(x - RENTED).total_seconds() / 3600 * RATE for x in (now, stop)]

    F = lambda n, b=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", n)  # noqa: E731
    W, RH, X0, X1 = 2150, 62, 1290, 1800
    H = 270 + RH * (len(TASKS) + len(PEOPLE)) + 120
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    ink, grey, green, blue, orange, red = "#1c1c1c", "#6b6b6b", "#2e8b57", "#2f6fd6", "#d67814", "#c62828"
    d.text((40, 24), f"GPU stops itself: {when(stop)} PST (estimate)", font=F(44, True), fill=ink)
    d.text((40, 86), f"Updated {when(now)} PST.  GPU now {util:.0f}% ({power:.0f} of 300 W, {mem / 1024:.0f} of 96 GB), last hour {hour:.0f}%{" (setup included)" if now < RENTED + dt.timedelta(hours=1.6) else ""}.", font=F(26), fill=grey)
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
            h = (train_h if j.startswith("train_") else HOURS.get(j, 0.2))
            a = px(fin[j] - dt.timedelta(hours=h))
            d.rectangle((a, y + 10, max(a + 3, px(fin[j])), y + 34), fill={"done": green, "running": blue, "failed": red}.get(state[j], "#b9c4d6"))
        d.text((X1 + 30, y + 6), when(end), font=F(27, True), fill=c)
        y += RH
    d.line((px(now), 226, px(now), y - 10), fill=red, width=3)
    d.text((px(now) - 14, 204), "now", font=F(18, True), fill=red)
    d.text((40, y + 14), "Best boost first. Boost = my estimate of percentage points of ACL acceptance chance if the result is good. The boosts do not add up.", font=F(22), fill=grey)
    d.text((40, y + 46), "Timeline: green finished, blue running, grey queued. The box stops only after every result is copied. A failed job holds the stop for 90 minutes.", font=F(22), fill=grey)
    im.save(args.out)
    tr = ", ".join(f"{k.removeprefix('train_g36_')} {100 * n // STEPS}%" for k, (n, _) in steps.items() if state.get(k) == "running")
    bad = [j for j, x in state.items() if x == "failed"]
    print(f"{n_done} of {len(TASKS)} GPU tasks done; training {tr or 'none'} ({train_h:.1f} h each); GPU {util:.0f}% now, {hour:.0f}% last hour; stop {when(stop)} PST; "
          f"${spent:.0f} so far, ${total:.0f} at stop{'; FAILED ' + ' '.join(bad) if bad else ''}")


if __name__ == "__main__":
    main()
