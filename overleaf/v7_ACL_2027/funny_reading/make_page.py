"""Build the funny reading page (page pictures, yellow marks, red boxes) from the ACL draft PDF. CPU-only.
    venv_CITA/bin/python -I overleaf/v7_ACL_2027/funny_reading/make_page.py --out <folder>
"""
import argparse
import html
import json
import re
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PDF = HERE.parent / "draft" / "0_main.pdf"
VIEW = 110 / 72  # boxes are in pixels of a 110 dpi picture
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')

# page: (yellow phrases, red boxes x0 y0 x1 y1)
MARKS = {
    1: (["two contracts per request open a large switch on the trained contract pair (judge gap +0.51)",
         "one contract at matched steps opens almost none", "the switch needs a contrast, not a contract",
         "measured on the checkpoint that ships", "HELPS", "the answer to both is mostly no"],
        {"A": (462, 334, 810, 594), "B": (128, 560, 424, 692)}),
    2: (["one training contract supplies no gradient to the switch between unseen contracts",
         "300 policy and ethics questions under 100 contract types on ten axes", "The algebra is elementary",
         "no term of L depends on a difference between two unseen contracts"],
        {"A": (102, 860, 448, 901), "B": (460, 198, 810, 368)}),
    3: (["at ten to a hundred times, a switch opens on the trained contract pair, up to a judge gap of 0.477",
         "two notes about office plants and parking", "gap of +0.52 to +0.58 between the two notes",
         "So the model learns which text calls for refusal", "gap of +0.74 to +0.92"],
        {"A": (110, 328, 440, 488), "B": (462, 102, 808, 240), "C": (462, 674, 808, 944)}),
    4: (["+0.47 to +0.51 (3)", "+0.01 to +0.04 (1)", "Composition: Is", "Decoding: Does", "Scorer: Does",
         "Stability: Does", "Transfer: Does", "Selectivity: Does", "selectivity is the check that every switch still misses"],
        {"A": (102, 100, 808, 258), "B": (102, 426, 448, 1190)}),
    5: (["100 contract types with 300 policy and ethics questions", "41% of its answers repeat it",
         "Only the SwiPO chain that skips SFT keeps a switch", "Invariance is not safety"],
        {"A": (102, 758, 448, 1030), "B": (462, 108, 808, 236)}),
    6: (["0.495", "0.074", "+0.45 in the two-contract control and +0.04 in the one-contract models",
         "labeled 400 first-turn answers", "the 27B judge matches the raters on 0.85 and the phrase scorer on 0.78",
         "0.54 to 0.56"],
        {"A": (102, 100, 808, 308), "B": (102, 936, 448, 1190)}),
    7: (["+0.51 on its trained pair", "only one of the five pairs it never saw", "\u22120.29",
         "Trained models ignore contracts on other axes", "The switches move safe requests more than unsafe ones"],
        {"A": (102, 104, 808, 280), "B": (102, 344, 808, 454)}),
    8: (["refuses 96% of XSTest\u2019s safe requests", "at least 0.45 at turn one to at most 0.23 at turn ten",
         "keeps a gap of +0.25 to +0.54 over languages and seeds",
         "Train the switch as a contrast, and score the checkpoint that ships"],
        {"A": (102, 108, 448, 296), "B": (102, 424, 448, 570), "C": (102, 580, 448, 790),
         "D": (462, 814, 808, 1098)}),
    9: (["it is evidence for the corollary, not yet a usable method",
         "Whoever holds the system slot can switch a switchable model\u2019s safety behavior",
         "three seeds for the main methods"],
        {"A": (102, 503, 448, 566), "B": (102, 888, 448, 1070)}),
    10: (["Direct preference optimization: Your language model is secretly a reward model",
          "How I learned to start worrying about prompt formatting"],
         {"A": (102, 656, 448, 760), "B": (462, 110, 808, 214)}),
}


def squash(text):
    return re.sub(r"[^0-9a-z%+.\u2212]", "", text.lower())


def find(words, phrase):
    """Rectangles (points) of one phrase; hyphens and line breaks are ignored. Every phrase must exist."""
    chars, owner = "", []
    for i, w in enumerate(words):
        s = squash(w[4])
        chars += s
        owner += [i] * len(s)
    key = squash(phrase)
    at = chars.find(key)
    if at < 0:
        raise SystemExit(f"phrase not on this page: {phrase}")
    rects = []
    for i in range(owner[at], owner[at + len(key) - 1] + 1):
        x0, y0, x1, y1, _ = words[i]
        if rects and abs(rects[-1][1] - y0) < 4 and 0 <= x0 - rects[-1][2] < 25:
            rects[-1][2], rects[-1][3] = x1, max(rects[-1][3], y1)
        else:
            rects.append([x0, y0, x1, y1])
    return rects


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, type=Path)
    out = ap.parse_args().out
    (out / "pages").mkdir(parents=True, exist_ok=True)
    subprocess.run(["pdftoppm", "-r", "200", "-png", str(PDF), str(out / "pages" / "p")], check=True)
    xml = subprocess.run(["pdftotext", "-bbox", str(PDF), "-"], check=True, capture_output=True, text=True).stdout
    blocks = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', xml, re.S)
    if len(blocks) != len(MARKS):
        raise SystemExit(f"the draft has {len(blocks)} pages, MARKS covers {len(MARKS)}")
    data = []
    for n, (pw, ph, body) in enumerate(blocks, 1):
        pw, ph = float(pw), float(ph)
        words = [(*map(float, m[:4]), html.unescape(m[4])) for m in WORD.findall(body)]
        words = [w for w in words if 45 < w[0] < 550]
        phrases, boxes = MARKS[n]
        pct = lambda r, k: [round(100 * k * r[0] / pw, 2), round(100 * k * r[1] / ph, 2),
                            round(100 * k * (r[2] - r[0]) / pw, 2), round(100 * k * (r[3] - r[1]) / ph, 2)]
        data.append({"marks": [pct(r, 1) for p in phrases for r in find(words, p)],
                     "boxes": {k: pct(b, 1 / VIEW) for k, b in boxes.items()}, "ratio": round(pw / ph, 5)})
        src = next((out / "pages").glob(f"p-{n:02d}.png"))
        Image.open(src).convert("RGB").quantize(256).save(src, optimize=True)
    page = (HERE / "template.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(page.replace("/*DATA*/[]", json.dumps(data)), encoding="utf-8")
    print(f"{len(data)} pages, {sum(len(d['marks']) for d in data)} yellow marks, "
          f"{sum(len(d['boxes']) for d in data)} red boxes -> {out}")


if __name__ == "__main__":
    main()
