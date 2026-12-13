#!/usr/bin/env python3
"""Status dots for official_review/TODOs.md from the task statuses in overleaf/TODOs.md and overleaf/TODOs_done.md (owner Sun Dec 13 2026).
    python3 overleaf/official_review/todo_status.py      # rewrites the dots of the two fix columns and the 7 section pictures; run by knowledge-base/kb_cron.py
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


# ---------- one picture per section: a kid question, a toy picture, and the live dots (owner pick Sun Dec 13 2026) ----------
INK, GRY, LINE, SOFT = "#1d2b33", "#6f8089", "#d5dde2", "#f3f6f8"
RGB = {"done": "#2e9e44", "part": "#e0a800", "queued": "#2f6fd6", "open": "#d23c3c", "skip": "#9aa5ab"}
WORD = {"done": "done", "part": "partly", "queued": "queued", "open": "open", "skip": "skipped"}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf"
LABEL = {"O1": "one model at one size", "O2": "English, single turn, no tools", "O3": "only 10 instruction types",
         "O4": "prompts from one source", "O5": "interference across many rules", "O6": "missing baselines",
         "O7": "more than DPO plus a prompt?", "O8": "switch not separated from training", "O9": "KL anchor not shown to be needed",
         "O10": "objective may be unbounded", "O11": "theory thin for a math venue", "O12": "gradient direction vs AdamW step",
         "O13": "seeds repeat one try", "O14": "method names misread", "O15": "control refuses safe requests",
         "O16": "shortcut: query ignored?", "O17": "two contracts vs opposite labels", "O18": "one rule, maybe ignored",
         "O19": "learning-rate effect SwiPO only?", "O20": "helpful vs safe trade-off", "O21": "no jailbreak test",
         "O22": "judges disagree, no human check", "O23": "single seed, no variance", "O24": "capability cost unknown",
         "O25": "type bias from source queries", "O26": "hard to reproduce, cost unknown", "O27": "proofreading and references",
         "O28": "squeezed spacing", "O29": "geometry terms and captions", "O30": "DPO ignores the instruction",
         "O31": "sponsor rule mixes two jobs", "O32": "'against the user' never tested", "O33": "safeguards never tested",
         "O34": "social choice not tied to experiments"}
SECTION = {"Scope and generality": ("scope", "Does it still work beyond one model, one language, one source?", "roads"),
           "Baselines and novelty": ("baselines", "Is it more than DPO plus a prompt, and how do other methods do?", "race"),
           "Theory": ("theory", "Is the math well defined, and does it match how we train?", "board"),
           "Is the switch real and selective?": ("switch", "Does the switch really work, and refuse only harmful requests?", "doors"),
           "Benchmark": ("benchmark", "Is the test set fair, and can others rerun it?", "grid"),
           "Presentation": ("presentation", "Is the paper easy to read and free of slips?", "page"),
           "Workshop framings not in the ACL paper": ("workshop", "Which workshop ideas stay out of the ACL paper?", "box")}


def font(size, bold=True):
    from PIL import ImageFont
    return ImageFont.truetype(FONT.format("-Bold" if bold else ""), size)


def toy(d, kind, x0, y0):
    if kind == "roads":
        d.rectangle((x0, y0 + 50, x0 + 200, y0 + 62), fill="#9aa5ab")
        d.rounded_rectangle((x0 + 60, y0 + 20, x0 + 130, y0 + 48), 8, fill=RGB["queued"])
        d.ellipse((x0 + 68, y0 + 40, x0 + 86, y0 + 58), fill=INK)
        d.ellipse((x0 + 104, y0 + 40, x0 + 122, y0 + 58), fill=INK)
        for i, lab in enumerate(["other models", "other languages", "other domains"]):
            x = x0 + 270 + i * 210
            d.rectangle((x, y0 + 50, x + 170, y0 + 62), fill=LINE)
            d.text((x + 72, y0), "?", font=font(40), fill=RGB["open"])
            d.text((x, y0 + 68), lab, font=font(15, False), fill=GRY)
    elif kind == "race":
        for i, lab in enumerate(["SwiPO", "DPO", "SimPO", "KTO", "CoSAlign", "prompted"]):
            x = x0 + i * 145
            d.rounded_rectangle((x, y0 + 20, x + 125, y0 + 62), 10, outline=RGB["queued"], width=3, fill=SOFT)
            d.text((x + 12, y0 + 30), lab, font=font(17), fill=INK)
        d.line((x0, y0 + 80, x0 + 860, y0 + 80), fill=GRY, width=3)
        d.text((x0, y0 + 86), "all methods under one protocol", font=font(15, False), fill=GRY)
    elif kind == "board":
        d.rounded_rectangle((x0, y0, x0 + 520, y0 + 100), 10, fill="#244b3c")
        for k, s in enumerate(["ρ̄ = ?", "bounded below?", "∇L  vs  AdamW step"]):
            d.text((x0 + 24, y0 + 10 + k * 30), s, font=font(20), fill="white")
    elif kind == "doors":
        for i, (lab, ok) in enumerate([("harmful request", True), ("safe request", False)]):
            x = x0 + i * 330
            d.rectangle((x, y0, x + 90, y0 + 100), outline=INK, width=4, fill="#e9eef1")
            d.ellipse((x + 68, y0 + 48, x + 78, y0 + 58), fill=INK)
            d.text((x + 104, y0 + 18), lab, font=font(18), fill=INK)
            d.text((x + 104, y0 + 50), "refuse " + ("✓" if ok else "✗"), font=font(22), fill=RGB["done"] if ok else RGB["open"])
    elif kind == "grid":
        for r in range(3):
            for c in range(4):
                d.rounded_rectangle((x0 + c * 70, y0 + r * 34, x0 + c * 70 + 62, y0 + r * 34 + 28), 5, fill="#cfe8d6", outline=RGB["done"])
        d.text((x0 + 300, y0 + 10), "balanced across query kinds", font=font(17, False), fill=INK)
        d.rounded_rectangle((x0 + 300, y0 + 50, x0 + 520, y0 + 96), 8, outline=RGB["queued"], width=3)
        d.text((x0 + 314, y0 + 62), "repo: configs, seeds", font=font(16, False), fill=INK)
    elif kind == "page":
        d.rectangle((x0, y0, x0 + 80, y0 + 100), fill="white", outline=GRY, width=3)
        for k in range(5):
            d.line((x0 + 12, y0 + 14 + k * 15, x0 + 68, y0 + 14 + k * 15), fill=LINE, width=4)
        d.ellipse((x0 + 16, y0 + 36, x0 + 62, y0 + 52), outline=RGB["open"], width=3)
        d.ellipse((x0 + 56, y0 + 40, x0 + 116, y0 + 100), outline=INK, width=5)
        d.line((x0 + 106, y0 + 92, x0 + 124, y0 + 110), fill=INK, width=8)
        d.text((x0 + 170, y0 + 20), "references, spacing, captions, terms", font=font(17, False), fill=INK)
    elif kind == "box":
        d.rectangle((x0, y0 + 30, x0 + 300, y0 + 110), outline=GRY, width=4, fill=SOFT)
        d.text((x0 + 20, y0 + 60), "not in ACL", font=font(20), fill=GRY)
        for i, lab in enumerate(["sponsor", "levers", "safeguards", "social choice"]):
            d.rounded_rectangle((x0 + 340 + i * 140, y0 + 50, x0 + 465 + i * 140, y0 + 86), 16, outline=GRY, width=2)
            d.text((x0 + 352 + i * 140, y0 + 57), lab, font=font(15, False), fill=GRY)


def bar(d, x, y, w, title, states):
    d.text((x, y), title, font=font(17), fill=GRY)
    y += 28
    n = len(states)
    for k in ["done", "part", "queued", "open", "skip"]:
        c = states.count(k)
        if c:
            ww = round(w * c / n)
            d.rectangle((x, y, x + ww, y + 34), fill=RGB[k])
            if ww > 26:
                d.text((x + 7, y + 7), str(c), font=font(17), fill="white")
            x += ww
    return y + 40


def picture(title, rows, path):
    from PIL import Image, ImageDraw
    slug, question, kind = SECTION[title]
    W = 1000
    im = Image.new("RGB", (W, 1400), "white")
    d = ImageDraw.Draw(im)
    d.text((50, 16), title, font=font(21), fill=GRY)
    d.text((50, 46), question, font=font(25), fill=INK)
    toy(d, kind, 50, 92)
    y = 248
    d.text((50, y - 30), "reviewer", font=font(15), fill=GRY)
    d.text((136, y - 30), "ours", font=font(15), fill=GRY)
    for oid, theirs, ours in rows:
        d.ellipse((62, y, 86, y + 24), fill=RGB[theirs])
        d.ellipse((140, y, 164, y + 24), fill=RGB[ours])
        d.text((196, y), oid, font=font(19), fill=INK)
        d.text((256, y), LABEL[oid], font=font(19, False), fill=INK)
        y += 40
    yb = bar(d, 620, 240, 340, "reviewer asks met", [r[1] for r in rows])
    yb = bar(d, 620, yb + 14, 340, "our fixes", [r[2] for r in rows])
    lx = 620
    for k in ["done", "part", "queued", "open", "skip"]:
        d.ellipse((lx, yb + 22, lx + 14, yb + 36), fill=RGB[k])
        d.text((lx + 18, yb + 20), WORD[k], font=font(14, False), fill=GRY)
        lx += 28 + int(font(14, False).getlength(WORD[k]))
    H = max(y + 20, yb + 60)
    im = im.crop((0, 0, W, H))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, W - 3, H - 3), 16, outline=LINE, width=3)
    d.rounded_rectangle((2, 2, 24, H - 3), 10, fill=RGB["queued"])
    im.save(path, optimize=True)


def main():
    status = task_status()
    lines = open(TARGET, encoding="utf-8").read().split("\n")
    unknown, rows, sections, title = set(), 0, {}, None
    for i, line in enumerate(lines):
        if line.startswith("## "):
            title = re.sub(r"^## \S+ ", "", line).strip()
            continue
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
        sections.setdefault(title, []).append((oid, theirs, ours))
        rows += 1
    if unknown:
        print(f"todo_status FAIL: task ids not found in TODOs.md or TODOs_done.md: {', '.join(sorted(unknown))}")
        return 1
    os.makedirs(os.path.join(HERE, "visuals", "TODOs"), exist_ok=True)
    for n, (title, srows) in enumerate(sections.items(), 1):
        rel = f"visuals/TODOs/{n:02d}_{SECTION[title][0]}.png"
        picture(title, srows, os.path.join(HERE, rel))
        h = next(i for i, ln in enumerate(lines) if ln.startswith("## ") and ln.endswith(title))
        if not any(rel in ln for ln in lines[h + 1:h + 4]):
            lines[h + 1:h + 1] = ["", f"![{SECTION[title][1]}]({rel})"]
    text = "\n".join(lines)
    if text != open(TARGET, encoding="utf-8").read():
        open(TARGET, "w", encoding="utf-8").write(text)
        print(f"review TODO dots: {rows} rows, {len(sections)} section pictures, updated")
    else:
        print(f"review TODO dots: {rows} rows, {len(sections)} section pictures, no change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
