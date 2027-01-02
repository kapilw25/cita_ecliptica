"""Print the paper's 8 pages with a numbered red box on every ablation and the reviewers' exact words under each page. CPU, needs poppler, PIL, numpy.
    venv_CITA/bin/python overleaf/official_review/visuals/ablations/make_paper_print.py [--out DIR]
"""
import argparse
import html
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ablations import A, FLOATS, OPEN, check, source

DRAFT = HERE.parents[2] / "v7_ACL_2027" / "draft"
PDF = DRAFT / ("acl_red.pdf" if OPEN else "0_main.pdf")   # while a task is open: the draft with its red TODO and n/a (build.sh --red)
ROWS = A + OPEN
DPI, PAGES = 200, 8
S = DPI / 72
RED, INK, BLUE, PURPLE = (211, 32, 32), (28, 28, 28), (13, 71, 161), (94, 26, 120)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
B = lambda n: ImageFont.truetype(FONT + "-Bold.ttf", n)
N = lambda n: ImageFont.truetype(FONT + ".ttf", n)
key = lambda t: re.sub(r"[^a-z0-9.+,λ]", "", t.lower())


def words(page: int) -> tuple[list, list]:
    """Words with pixel boxes, and the margin line numbers apart from them."""
    x = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), "-bbox", str(PDF), "-"], capture_output=True, text=True, check=True).stdout
    w = [(html.unescape(m[5]), *(float(m[i]) * S for i in range(1, 5))) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', x)]
    number = lambda q: bool(re.fullmatch(r"\d{3}", q[0])) and (q[1] < 62 * S or 290 * S < q[1] < 304 * S or q[1] > 531 * S) and q[4] - q[2] < 9.5 * S
    return [q for q in w if not number(q)], [q for q in w if number(q)]


def find(w: list, first: str, last: str, page: int, must: bool = True) -> list:
    """Words from the first phrase to the next hit of the last phrase; hyphens at line ends do not matter. must=False: empty when absent."""
    parts = [key(q[0]) for q in w]
    text, start = "".join(parts), np.cumsum([0] + [len(x) for x in parts])
    i = text.find("".join(key(x) for x in first.split()))
    z = "".join(key(x) for x in last.split())
    j = text.find(z, i) if i >= 0 else -1
    if j < 0 and not must:
        return []
    if j < 0:
        raise SystemExit(f"FATAL page {page}: not found: {first!r} to {last!r}")
    return w[int(np.searchsorted(start, i, "right")) - 1:int(np.searchsorted(start, j + len(z) - 1, "right"))]


def place(pages: dict, first: str, last: str, p: int) -> list:
    """[(page, words)] of a passage: on its listed page, else on the nearest one that holds it, else over a page break. The text moves with every edit."""
    for q in sorted(pages, key=lambda q: abs(q - p)):
        if hit := find(pages[q], first, last, q, must=False):
            return [(q, hit)]
    for q in sorted(pages, key=lambda q: abs(q - p)):
        both = [(x, 0) for x in pages[q]] + [(x, 1) for x in pages.get(q + 1, [])]
        if hit := find([x for x, _ in both], first, last, q, must=False):
            n = next(i for i, (x, _) in enumerate(both) if x is hit[0])
            cut = len(pages[q]) - n
            return [(q, hit[:cut]), (q + 1, hit[cut:])]
    raise SystemExit(f"FATAL: on no page: {first!r} to {last!r}")


def wrap(d: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, width: int) -> list:
    """Break text into lines that fit."""
    out, line = [], ""
    for x in text.split():
        if d.textlength(f"{line} {x}".strip(), font=font) <= width:
            line = f"{line} {x}".strip()
        else:
            out.append(line)
            line = x
    return out + [line]


def badge(d: ImageDraw.ImageDraw, x: float, y: float, n: int, r: int = 21) -> None:
    """A red circle with the ablation number."""
    d.ellipse((x - r, y - r, x + r, y + r), fill=RED, outline="white", width=3 if r > 16 else 2)
    d.text((x, y), str(n), font=B(int(r * 1.15)), fill="white", anchor="mm")


def card(width: int, n: int) -> Image.Image:
    """One comment card: number, name, what we saw, then each reviewer's words."""
    _, _, name, _, saw, _, _, quotes = ROWS[n - 1]
    still = n > len(A)
    im = Image.new("RGB", (width, 2600), (255, 250, 250))
    d = ImageDraw.Draw(im)
    badge(d, 42, 40, n, 26)
    y = 14
    for x in wrap(d, name, B(29), width - 100):
        d.text((84, y), x, font=B(29), fill=INK)
        y += 36
    for x in wrap(d, f"{'STILL OPEN' if still else 'We saw'}: {saw}", B(24) if still else N(24), width - 100):
        d.text((84, y), x, font=B(24) if still else N(24), fill=RED if still else (20, 110, 45))
        y += 31
    y += 8
    for src, who, text in quotes:
        ours, label, _ = source(src)
        c = BLUE if ours else PURPLE
        for x in wrap(d, ("OUR REVIEW: " if ours else "OTHER PAPER: ") + label + (f", {'reviewer ' if who not in ('chairs', 'area chair') else ''}{who}" if who else ""), B(20), width - 48):
            d.text((26, y), x, font=B(20), fill=(105, 105, 105))
            y += 26
        for x in wrap(d, f"“{text}”", B(25), width - 48):
            d.text((26, y), x, font=B(25), fill=c)
            y += 33
        y += 10
    d.rectangle((0, 0, width - 1, y + 2), outline=(235, 170, 170), width=2)
    d.rectangle((0, 0, 8, y + 2), fill=RED)
    return im.crop((0, 0, width, y + 4))


def areas(w: list, page: int, floats: dict) -> dict:
    """Pixel box of each result table and figure on a page."""
    side = {"full": (64, 531), "left": (64, 296), "right": (300, 531)}
    out = {}
    for name, (_, col, first, last, _) in FLOATS.items():
        if floats[name] == page:
            x0, x1 = (v * S for v in side[col])
            out[name] = (x0, find(w, first, first, page)[0][2] - 12, x1, find(w, last, last, page)[-1][4] + 7)
    return out


def page_image(page: int, tmp: Path, spots: dict, where: dict) -> tuple[Image.Image, list]:
    """The page with red boxes and badges, and the numbers shown on it."""
    subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(page), "-l", str(page), "-png", "-singlefile", str(PDF), str(tmp / f"p{page}")], check=True)
    im = Image.open(tmp / f"p{page}.png").convert("RGB")
    d = ImageDraw.Draw(im)
    w, numbers = words(page)
    for q in numbers:  # the margin line numbers make room for the badges
        d.rectangle((q[1] - 2, q[2] - 1, q[3] + 2, q[4] + 1), fill="white")
    a, floats, marks = np.asarray(im).astype(float).copy(), areas(w, page, where), []
    full = [v for k, v in floats.items() if FLOATS[k][1] == "full"]
    for n in spots:
        for p, hit in spots[n]:
            if p != page:
                continue
            lines = {}
            for q in hit:
                wide = any(v[1] <= q[2] <= v[3] for v in full)
                lines.setdefault((not wide and q[1] > im.width / 2, round((q[2] + q[4]) / 20)), []).append(q)
            for right in {k[0] for k in lines}:
                rows = sorted([min(q[1] for q in l) - 6, min(q[2] for q in l) - 2, max(q[3] for q in l) + 6, max(q[4] for q in l) + 2] for (c, _), l in lines.items() if c == right)
                rows.sort(key=lambda v: v[1])
                mask = Image.new("L", im.size, 0)
                for i, v in enumerate(rows):  # each line reaches down to the next, so a passage is one box
                    down = rows[i + 1][1] if i + 1 < len(rows) and rows[i + 1][1] - v[3] < 30 else v[3]
                    ImageDraw.Draw(mask).rectangle((v[0], v[1], v[2], max(down, v[3] if i + 1 == len(rows) else down)), fill=255)
                m = np.asarray(mask) > 0
                edge = (np.asarray(mask.filter(ImageFilter.MaxFilter(7))) > 0) & ~m
                a = np.where(m[..., None], a * np.array((1, .925, .925)), a)
                a = np.where(edge[..., None], np.array(RED, float), a)
                marks.append((n, "right" if right else "left", (rows[0][1] + rows[0][3]) / 2))
    num = {r[2]: i for i, r in enumerate(ROWS, 1)}
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    d, small = ImageDraw.Draw(im), []
    for name, (x0, y0, x1, y1) in floats.items():
        d.rounded_rectangle((x0, y0, x1, y1), 10, outline=RED, width=5)
        for what, anchor in FLOATS[name][4].items():  # a small badge beside the row or panel that shows it
            if what not in num:
                continue   # an open task that has landed
            q = find(w, anchor, anchor, page)[0]
            small.append((q[1] - 19, (q[2] + q[4]) / 2, num[what]))
    marks = [m for m in marks if not any(m[0] == n and abs(m[2] - y) < 30 for _, y, n in small)]
    for col, x in (("left", 47), ("right", 295.5)):  # badges stand in the margins, moved down when two would touch
        y = 0.0
        for n, _, yy in sorted((m for m in marks if m[1] == col), key=lambda m: m[2]):
            y = max(yy, y + 44)
            badge(d, x * S, y, n)
    for x, y, n in small:
        badge(d, x, y, n, 15)
    return im.crop((int(24 * S), int(56 * S), int(571 * S), int(783 * S))), sorted({m[0] for m in marks} | {v[2] for v in small})


def sheet(job: tuple) -> tuple[int, list, Image.Image]:
    """One finished page: the boxed page on top, the new comment cards below it in two columns."""
    page, new, tmp, spots, where = job
    im, here = page_image(page, tmp, spots, where)
    width, head = im.width, 84
    half = (width - 60) // 2
    cols, heights = ([], []), [0, 0]
    for c in (card(half, n) for n in new):
        i = heights.index(min(heights))
        cols[i].append((heights[i], c))
        heights[i] += c.height + 18
    out = Image.new("RGB", (width, head + im.height + (70 + max(heights) if new else 0) + 24), "white")
    d = ImageDraw.Draw(out)
    d.rectangle((0, 0, width, head - 1), fill=(253, 232, 232))
    d.text((28, head // 2), f"Page {page} of {PAGES}: {len(here)} ablation{'s' * (len(here) != 1)} in red boxes", font=B(36), fill=(170, 0, 0), anchor="lm")
    out.paste(im, (0, head))
    if new:
        y = head + im.height
        d.text((28, y + 14), "What the reviewers wrote, word for word", font=B(33), fill=INK)
        for i in (0, 1):
            for yy, c in cols[i]:
                out.paste(c, (20 + i * (half + 20), y + 68 + yy))
    return page, here, out


def main() -> None:
    """Render every page, then one PDF."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE)
    out = ap.parse_args().out
    check()
    pages = {p: words(p)[0] for p in range(1, PAGES + 1)}
    half = 297.6 * S                 # A4: the left column first, then the right one, whatever order the PDF stores them in
    flow = {p: [q for q in w if q[1] < half] + [q for q in w if q[1] >= half] for p, w in pages.items()}
    spots = {n: [h for p, a, z in r[6] for h in place(flow, a, z, p)] for n, r in enumerate(ROWS, 1)}
    where = {k: place(pages, v[2], v[2], v[0])[0][0] for k, v in FLOATS.items()}
    first = {n: min(p for p, _ in v) for n, v in spots.items()}  # the page whose cards carry this ablation
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(4) as pool:
        sheets = []
        for page, here, im in pool.map(sheet, [(p, sorted(n for n in first if first[n] == p), Path(tmp), spots, where) for p in range(1, PAGES + 1)]):
            im.save(out / f"page_{page}.png")
            sheets.append(im)
            print(f"page {page}: boxes {here}, {im.size}")
    sheets[0].save(out / "paper_ablations_boxed.pdf", save_all=True, append_images=sheets[1:], resolution=DPI, quality=88)
    print(f"wrote {out}/paper_ablations_boxed.pdf from {PDF.name}: {len(A)} finished ablations and {len(OPEN)} open tasks boxed")


if __name__ == "__main__":
    main()
