"""G25 hourly status table as a picture for the owner's phone (owner Fri Dec 18 2026: hourly table of every GPU job with status and ETA). CPU.
    python3 scripts/gpu_box/g25_status_png.py --out /tmp/g25_status.png      # one ssh call, read-only; prints the one-line summary
"""

import argparse
import datetime as dt
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont

SSH = ["ssh", "-p", "20050", "-o", "BatchMode=yes", "-o", "ConnectTimeout=30", "root@38.135.35.197"]
START = dt.datetime(2026, 12, 18, 8, 43, tzinfo=dt.timezone.utc)     # box ready for work (owner rental shortly before)
RATE, BUDGET = 1.269, 30.0
LANES = [("Generation lane 0: prompted Instruct, DPO, SwiPO-R", 3), ("Generation lane 1: SwiPO-S, 30x control", 2),
         ("Generation lane 2: 30x control seeds 1, 2", 2)]
GEN_START = dt.datetime(2026, 12, 18, 9, 4, tzinfo=dt.timezone.utc)
PLAN_GEN_H, PLAN_JUDGE_H, TAIL_H = (3.3, 6.5), (3.0, 5.5), 0.3
CMD = ("cd /root/cita_ecliptica; date -u +%s; for i in 0 1 2; do echo \"== lane$i\"; f=logs/g25_gen_lane$i.log; [ -f $f ] && "
       "{ grep -o 'answered in [0-9]*s' $f; grep -o 'answers, [0-9]* tokens in [0-9]*s' $f; tail -c 2000 $f | tr '\\r' '\\n' | grep -o 'vllm [A-Za-z0-9_]*:[^|]*|[^|]*| *[0-9]*/[0-9]*' | tail -1; }; done; "
       "for j in llama qwen14; do echo \"== judge_$j\"; f=logs/g25_judge_$j.log; [ -f $f ] && tr '\\r' '\\n' < $f | "
       "grep -ao 'judge_vllm [a-z0-9]*: *[0-9]*%|[^|]*| *[0-9]*/[0-9]* \\[[^]]*\\]' | tail -1; done; echo '== flags'; ls logs/g25.done logs/g25.failed "
       "2>/dev/null; grep -c 'G25: judges done' logs/g25_multiturn.log; grep -c 'answers complete' logs/g25_multiturn.log; tail -1 /root/autostop.log; "
       "echo '== g70b'; grep 'G70B:' logs/g70b.log 2>/dev/null | tail -1; ls logs/g70b.done logs/g70b.failed 2>/dev/null; echo '== gpu'; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader")
PST = dt.timezone(dt.timedelta(hours=-8))


def when(t):
    return f"{t.astimezone(PST):%a %-I:%M %p} PST"   # owner Fri Dec 18 2026: PST only, no UTC


def span(a, b):
    return f"{when(a)} to {when(b)}" if abs((b - a).total_seconds()) > 300 else when(a)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True)
    out = subprocess.run(SSH + [CMD], capture_output=True, text=True, timeout=120).stdout
    sec = {}
    cur = None
    for line in out.splitlines():
        if line.startswith("== "):
            cur = line[3:].strip()
            sec[cur] = []
        elif cur:
            sec[cur].append(line.strip())
        elif line.strip().isdigit():
            now = dt.datetime.fromtimestamp(int(line.strip()), dt.timezone.utc)
    flags = sec.get("flags", [])
    done, failed = any("g25.done" in x for x in flags), any("g25.failed" in x for x in flags)
    nums = [x for x in flags if x.isdigit()]
    judges_done, gen_done = (nums + ["0", "0"])[0] != "0", (nums + ["0", "0"])[1] != "0"
    rows, lane_ends = [("Setup: envs, Llama copy, downloads", "done", "Fri 1:03 AM PST")], []
    arms_all = [tuple(int(v) for v in re.search(r"answers, (\d+) tokens in (\d+)s", x).groups()) for i in range(3) for x in sec.get(f"lane{i}", []) if x.startswith("answers,")]
    for i, (name, n) in enumerate(LANES):
        lines = sec.get(f"lane{i}", [])
        secs = [int(re.search(r"(\d+)s", x).group(1)) for x in lines if x.startswith("answered in")]
        prog = next((x for x in lines if x.startswith("vllm")), "")
        k = len(secs)
        if k == n or gen_done:   # a rerun finds every answer saved and logs no timings
            rows.append((name, f"done ({n} of {n} models)", "done"))
            lane_ends.append((now, now))
            continue
        pm = re.search(r"(\d+)/(\d+)\s*$", prog)
        status = f"running, model {k + 1} of {n}" + (f", {int(pm.group(1)):,} of {int(pm.group(2)):,} answers" if pm else "")
        trained = sorted(sec_ for tok, sec_ in arms_all if tok > 1_000_000)   # trained models run to the 256-token cap
        if trained:
            per = 2 * trained[len(trained) // 2] + 180          # two contract arms plus a merge, measured on this box
            end = GEN_START + dt.timedelta(minutes=i, seconds=sum(secs) + per * (n - k))
            note = f" (measured, {per / 60:.0f} min per trained model)"
            if end < now:
                end, note = now + dt.timedelta(minutes=10), " (running past the measured pace)"
            lane_ends.append((end, end))
            rows.append((name, status, when(end) + note))
            continue
        f = n / 3
        a, b = (GEN_START + dt.timedelta(hours=h * f) for h in PLAN_GEN_H)
        lane_ends.append((a, b))
        rows.append((name, status, span(a, b) + " (plan, no rate yet)"))
    g_a = max(a for a, _ in lane_ends)
    g_b = max(b for _, b in lane_ends)
    judge_ends = []
    for j, label in (("judge_llama", "Llama judge"), ("judge_qwen14", "Qwen-14B judge")):
        t = sec.get(j, [])
        m = re.search(r"(\d+)/(\d+) \[[^<]*<([0-9:]+), *([0-9.]+)s/arm", t[0]) if t else None
        if judges_done or (m and m.group(1) == m.group(2)):
            rows.append((label, f"done ({m.group(2)} of {m.group(2)} arms)" if m else "done", "done"))
            judge_ends.append((now, now))
        elif m:
            h, mm, s = ([0] * 3 + [int(x) for x in m.group(3).split(":")])[-3:]
            end = now + dt.timedelta(hours=h, minutes=mm, seconds=s)   # tqdm's estimate at its last arm, at most one arm ago
            a = max(now, end - dt.timedelta(seconds=float(m.group(4))))
            judge_ends.append((a, end))
            rows.append((label, f"running, {m.group(1)} of {m.group(2)} arms", span(a, end) + " (measured)"))
        else:
            rows.append((label, "queued" if not gen_done else "starting", span(g_a + dt.timedelta(hours=PLAN_JUDGE_H[0]),
                                                                              g_b + dt.timedelta(hours=PLAN_JUDGE_H[1])) + " (plan)"))
    j_a, j_b = g_a + dt.timedelta(hours=PLAN_JUDGE_H[0]), g_b + dt.timedelta(hours=PLAN_JUDGE_H[1])
    if len(judge_ends) == 2:   # both judges measured or done: the rest of the timeline follows them
        j_a, j_b = max(a for a, _ in judge_ends), max(b for _, b in judge_ends)
    rows.append(("Summary", "done" if done else "queued", "done" if done else span(j_a + dt.timedelta(hours=0.1), j_b + dt.timedelta(hours=0.1))))
    g70 = sec.get("g70b", [])
    g70_done = any("g70b.done" in x for x in g70)
    failed = failed or any("g70b.failed" in x for x in g70)
    last = next((x.split("G70B: ", 1)[1] for x in g70 if "G70B:" in x), "queued")
    s_a, s_b = j_a + dt.timedelta(hours=0.1), j_b + dt.timedelta(hours=0.1)
    gen70 = (s_a + dt.timedelta(hours=0.7), s_b + dt.timedelta(hours=1.2))
    jud70 = (gen70[0] + dt.timedelta(hours=0.8), gen70[1] + dt.timedelta(hours=1.3))
    rows.append(("70B AWQ prompted: 6 contract pairs", "done" if g70_done else last[:38], "done" if g70_done else span(*gen70) + " (plan)"))
    rows.append(("70B AWQ prompted: both judges", "done" if g70_done else "queued", "done" if g70_done else span(*jud70) + " (plan)"))
    rows.append(("Copy to devbox, then box stops itself", "queued" if not g70_done else "copying / stopping",
                 span(jud70[0] + dt.timedelta(hours=TAIL_H), jud70[1] + dt.timedelta(hours=TAIL_H))))
    if failed:
        rows.append(("RUN", "FAILED: see logs/g25_*.log", "fixing; self-stop paused with /root/autostop_hold"))
    gpu = (sec.get("gpu") or ["unknown"])[0]
    hours = (now - START).total_seconds() / 3600
    foot = f"GPU {gpu} | {hours:.1f} h since 12:43 AM PST | ${hours * RATE:.2f} spent of ${BUDGET:.0f} at ${RATE}/hr"
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf"
    T, fb, f = (ImageFont.truetype(F.format(s), n) for s, n in (("-Bold", 24), ("-Bold", 18), ("", 17)))
    W, H = 1760, 140 + 50 * len(rows) + 60
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.text((30, 18), f"G25 on box 66580808 at {when(now)}", font=T, fill="#1d2b33")
    xs = [30, 520, 1010]
    for x, h in zip(xs, ["Job", "Status", "Estimated completion"]):
        d.text((x, 70), h, font=fb, fill="#6f8089")
    col = {"done": "#2e9e44", "runn": "#e0a800", "queu": "#2f6fd6", "star": "#2f6fd6", "FAIL": "#d23c3c", "copy": "#e0a800"}
    for i, (a, b, c) in enumerate(rows):
        y = 105 + 50 * i
        d.rounded_rectangle([20, y, W - 20, y + 42], 8, outline=col.get(b[:4], "#9aa5ab"), width=2)
        for x, v in zip(xs, (a, b, c)):
            d.text((x, y + 11), v, font=f, fill="#1d2b33")
    d.text((30, H - 55), foot, font=fb, fill="#1d2b33")
    im.save(ap.parse_args().out)
    phase = "FAILED" if failed else "G25 done, 70B running" if done else "judging" if gen_done else "generating"
    print(f"G25 {now.astimezone(PST):%-I:%M %p} PST: {phase}; ETA {rows[-1][2] if not failed else 'paused'}; {foot}")


if __name__ == "__main__":
    main()
