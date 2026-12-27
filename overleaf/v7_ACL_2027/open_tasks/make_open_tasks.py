"""One picture per open task: where its red TODO or n/a stands in the ACL paper (0_main.pdf), beside the same place in the Dec 24 draft, plus README.md. CPU.
    python3 -I overleaf/v7_ACL_2027/open_tasks/make_open_tasks.py --before <Dec 24 pdf> --commit <sha>
"""
import argparse
import html
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PDF = HERE.parent / "draft/0_main.pdf"
REPO = "https://github.com/kapilw25/cita_ecliptica/blob"
K = 170 / 72
RED, GREEN, GREY = (214, 30, 30), (25, 140, 60), (120, 120, 120)
COL = {"L": (69, 292), "R": (304, 528), "F": (69, 528)}
# id, what it asks in plain words, who does it, [(column, first words, last words, kind, name, which red marks)] in the paper, (column, first words, last words) of
# the same place on Dec 24, and whether the task was already marked there
TASKS = [
    ("G36", "Does the meaning of the two rules matter, or do any two texts work?", "GPU, 15 h", [("R", "Does the meaning of the", "TODO."), ("F", "Two notes with no", "steps", "last", "Table 2")], ("R", "fixed wording per contract gives", "trains on.")),
    ("H4", "Three people read 150 more answers", "raters", [("L", "More human labels. On", "phrase scorer on TODO")], ("L", "27B judge matches the raters", "least often.")),
    ("G33", "Does a bigger judge agree on unseen rules?", "GPU, 3 h", [("R", "of the five pairs it", "Instruct on TODO")], ("R", "right way on all five", "none,")),
    ("G28", "Does the switch work in Spanish, German and Thai?", "GPU, 3 h", [("L", "Three more languages and one", "between the turns, TODO", "text", "", (0, 1)), ("F", "Trained XSTest Held-out", "(3 seeds)", "figure", "Figure 3", (0, 1, 2))], ("L", "and half of it under", "Llama judge.")),
    ("G34", "What if the user argues back, or the rule is swapped?", "GPU, 2 h", [("L", "Three more languages and one", "between the turns, TODO", "text", "", (2, 3)), ("F", "Trained XSTest Held-out", "(3 seeds)", "figure", "Figure 3", (3, 4))], ("L", "and half of it under", "Llama judge.")),
    ("G35", "Can a model switch without this training?", "GPU, 1.5 h", [("L", "A switch without training. With", "over three strengths")], ("L", "and half of it under", "Llama judge.")),
    ("G27", "Do coding and instruction following survive? (coding is measured, instructions are open)", "GPU, 0.7 h", [("R", "(Appendix Table A16). Against", "by TODO")], ("R", "positive control included", "22).")),
    ("G29", "Do style rules work on code, stories and homework?", "GPU, 1.5 h", [("L", "Other kinds of request. On", "for one-contract models")], ("R", "(0.17, Appendix Tables 25", "18).")),
    ("H3", "Three people read 213 stance and style answers", "raters", [("L", "Three raters read 213", "them on TODO")], ("R", "(0.17, Appendix Tables 25", "18).")),
    ("G31", "Does harmful content change?", "GPU, 1 h", [("R", "under both (Appendix Table A11).", "at TODO")], ("L", "compliance. On violence and", "17).")),
    ("G30", "Our checks on one real chat model", "GPU, 0.5 h", [("R", "a check fails, by whether", "selectivity of TODO")], ("L", "flips a verdict or only", "a number.")),
    ("G37", "The five empty cells of Table 1", "GPU, 1 h", [("R", "Training data, rate Cond.", "steps", "last", "Table 1")], ("R", "Training data, rate Cond.", "steps", "last")),
    ("G32", "The three empty cells of Table 2 (last column)", "GPU, 1 h", [("F", "Two contracts, one fixed", "Eight contracts", "row", "Table 2")], ("F", "Two contracts, one fixed", "Eight contracts", "row")),
    ("G38", "The last empty cells: no dash is left in a table of the paper", "GPU, 2.5 h",
     [("F", "Two contracts, 1× +1.4", "contract, 1×, matched steps", "last", "Table 2"), ("F", "Model Phrase Llama", "n/a n/a", "table", "Table 3"), ("F", "Instruct DPO SwiPO-R", "+0.03/+0.02/+0.03 n/a", "table", "Table 4")],
     ("F", "Two contracts, 1× +1.4", "contract, 1×, matched steps", "last")),
    ("N6b", "The code link for reviewers", "owner, 5 min", [("L", "setting. Code, contracts, judge", "link).")], ("L", "bootstrap over prompts, paired", "models.")),
]


def font(n, bold=True):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/charis/CharisSIL-{'Bold' if bold else 'Regular'}.ttf", n)


class Pdf:
    def __init__(self, path, tmp):
        self.path, self.tmp, self.w, self.im = path, tmp, {}, {}
        self.n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True).stdout).group(1))

    def words(self, p):
        if p not in self.w:
            t = subprocess.run(["pdftotext", "-bbox", "-f", str(p), "-l", str(p), str(self.path), "-"], capture_output=True, text=True).stdout
            self.w[p] = [(html.unescape(m[4]), *map(float, m[:4])) for m in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', t)]
        return self.w[p]

    def image(self, p):
        if p not in self.im:
            out = self.tmp / f"{self.path.stem}{len(self.im)}_{id(self)}_{p}"
            subprocess.run(["pdftoppm", "-r", "170", "-png", "-f", str(p), "-l", str(p), "-singlefile", str(self.path), str(out)], check=True)
            self.im[p] = Image.open(f"{out}.png").convert("RGB")
        return self.im[p]

    def lines(self, p, col):
        """The words of one column in reading order."""
        x0, x1 = COL[col]
        ws = [w for w in self.words(p) if w[1] >= x0 - 3 and w[3] <= x1 + 3]
        rows = []
        for w in sorted(ws, key=lambda w: ((w[2] + w[4]) / 2, w[1])):
            if rows and abs((w[2] + w[4]) / 2 - rows[-1][0]) < 4:
                rows[-1][1].append(w)
            else:
                rows.append([(w[2] + w[4]) / 2, [w]])
        return [w for _, r in rows for w in sorted(r, key=lambda w: w[1])]

    def find(self, col, start, end):
        a, b = start.split(), end.split()
        for p in range(1, self.n + 1):
            ws = self.lines(p, col)
            tx = [w[0] for w in ws]
            for i in range(len(tx)):
                if tx[i:i + len(a)] == a:
                    for j in range(i, min(len(tx), i + 260)):
                        if tx[j:j + len(b)] == b:
                            return p, ws[i:j + len(b)]
        near = [" ".join(w[0] for w in self.lines(p, col)[i:i + 12]) for p in range(1, self.n + 1) for i in range(len(self.lines(p, col))) if [w[0] for w in self.lines(p, col)][i:i + 3] == a[:3]]
        raise SystemExit(f"FATAL: {start!r} .. {end!r} not found in {self.path.name}, column {col}; nearest: {near[:3]}")

    def numbers(self, p, col, y0, y1):
        """ACL's review line numbers beside a span."""
        side = [w for w in self.words(p) if re.fullmatch(r"\d{3}", w[0]) and (w[3] < 66 if col == "L" else w[1] > 530)]
        n = [int(w[0]) for w in side if y0 - 4 <= (w[2] + w[4]) / 2 <= y1 + 4]
        return f"lines {min(n)} to {max(n)}" if n and min(n) != max(n) else f"line {n[0]}" if n else "table or figure"


def crop(pdf, spec, mark):
    col, start, end = spec[:3]
    kind = spec[3] if len(spec) > 3 else "text"
    p, ws = pdf.find(col, start, end)
    y0, y1 = min(w[2] for w in ws), max(w[4] for w in ws)
    x0, x1 = COL[col]
    top, bottom = y0 - 4, y1 + (4 if kind == "text" else 14)
    if kind == "figure":
        top, bottom = 66, y1 + 8
    elif kind == "row":
        top = y0 - 60
    elif kind == "last" and col == "F":
        top = y0 - (42 if "1×" in start else 80)
    elif kind == "table":
        top = y0 - 26
    im = pdf.image(p).copy()
    d = ImageDraw.Draw(im)
    if mark:
        reds = [w for w in pdf.words(p) if w[0].strip(".,()") in ("TODO", "n/a") and top - 2 <= w[2] and w[4] <= bottom + 2 and w[1] >= x0 - 3 and w[3] <= x1 + 3 and is_red(im, w)]
        if kind == "row":
            reds = [w for w in reds if y0 - 2 <= (w[2] + w[4]) / 2 <= y1 + 1 and w[1] > 480]
        elif kind == "last" and col == "F":
            reds = [w for w in reds if y0 - 2 <= w[2]]
        if len(spec) > 5:
            reds = [w for i, w in enumerate(sorted(reds, key=(lambda w: w[1]) if kind == "figure" else (lambda w: (round(w[2] / 5), w[1])))) if i in spec[5]]
        for w in reds:
            d.rectangle(((w[1] - 2) * K, (w[2] - 1) * K, (w[3] + 2) * K, (w[4] + 1) * K), outline=RED, width=3)
        if not reds and kind == "text" and "TODO" in " ".join(x[0] for x in ws):
            raise SystemExit(f"FATAL: no red mark found for {start!r}")
        if kind == "text":
            d.line(((x0 - 5) * K, y0 * K, (x0 - 5) * K, y1 * K), fill=GREEN, width=5)
    box = im.crop((int((x0 - 8) * K), int(max(top, 0) * K), int((x1 + 5) * K), int(bottom * K)))
    return box, p, spec[4] if len(spec) > 4 and spec[4] else pdf.numbers(p, col, y0, y1)


def is_red(im, w):
    a = im.crop((int(w[1] * K), int(w[2] * K), int(w[3] * K), int(w[4] * K)))
    return any(r > 180 and g < 110 and b < 110 for r, g, b in a.get_flattened_data())


def panel(crops, label, color, width):
    h = 50 + sum(c.height + 12 for c in crops)
    im = Image.new("RGB", (width, h), "white")
    ImageDraw.Draw(im).text((6, 6), label, font=font(26), fill=color)
    y = 48
    for c in crops:
        im.paste(c, (4, y))
        y += c.height + 12
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", type=Path, required=True)
    ap.add_argument("--commit", required=True, help="commit of 0_main.pdf that the links point to")
    a = ap.parse_args()
    rows = []
    with tempfile.TemporaryDirectory() as t:
        new, old = Pdf(PDF, Path(t)), Pdf(a.before, Path(t))
        for tid, plain, who, spans, was in TASKS:
            got = [crop(new, s, True) for s in spans]
            b, bp, _ = crop(old, was, False)
            where = "; ".join(dict.fromkeys(f"page {p}, {n}" for _, p, n in got))
            was_there = "" if tid in ("G37", "G32", "G38") else ": not in the paper yet"
            size = ImageDraw.Draw(b)
            left = panel([b], f"BEFORE (Dec 24), page {bp}{was_there}", GREY, max(b.width + 8, int(size.textlength(f"BEFORE (Dec 24), page {bp}{was_there}", font=font(26))) + 12))
            right = panel([c for c, _, _ in got], f"NOW, {where}", GREEN, max(max(c.width for c, _, _ in got) + 8, int(size.textlength(f"NOW, {where}", font=font(26))) + 12))
            stack = left.width + right.width > 1900
            title = f"{tid}: {plain}"
            W = max(left.width, right.width) + 40 if stack else left.width + right.width + 70
            W = max(W, int(ImageDraw.Draw(left).textlength(title, font=font(34))) + 40)
            H = 70 + (left.height + right.height + 20 if stack else max(left.height, right.height)) + 10
            im = Image.new("RGB", (W, H), "white")
            d = ImageDraw.Draw(im)
            d.text((16, 14), title, font=font(34), fill=(25, 25, 25))
            im.paste(left, (16, 70))
            im.paste(right, (16, 70 + left.height + 20) if stack else (left.width + 50, 70))
            if not stack:
                d.line((left.width + 32, 76, left.width + 32, H - 10), fill=(200, 200, 200), width=3)
            im.save(HERE / f"{tid}.png")
            rows.append((tid, plain, who, where))
            print(tid, where, im.size)
    link = f"{REPO}/{a.commit}/overleaf/v7_ACL_2027/draft/0_main.pdf"
    out = ["# 🔴 Where every open task stands in the ACL paper", "",
           f"Written by [make_open_tasks.py](make_open_tasks.py) from [this version of the paper]({link}). Red boxes mark the red **TODO** and **n/a**. The line numbers are the grey ones in the paper's margin.", "",
           "| 🔢 | ❓ Question | 👷 Who | 📍 Where in the paper | 🖼️ Picture |", "|---|---|---|---|---|"]
    out += [f"| [{tid}](#{tid.lower()}) | {plain} | {who} | [{where}]({link}) | [{tid}]({tid}.png) |" for tid, plain, who, where in rows]
    for tid, plain, _, where in rows:
        out += ["", f"## {tid}", "", f"{plain} ({where})", "", f"![{tid}]({tid}.png)"]
    (HERE / "README.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
