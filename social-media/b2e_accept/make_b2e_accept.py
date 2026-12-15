#!/usr/bin/env python3
"""Bench2Evidence acceptance: a 16:9 MP4 (X, LinkedIn) and a 4:5 PDF carousel (LinkedIn), from spec.json and the submitted PDF.
    python3 -I social-media/b2e_accept/make_b2e_accept.py --out social-media/b2e_accept/v1
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAPER = os.path.join(ROOT, "overleaf", "official_review", "AAAI_2027_Bridge_Bench2Evidence_submitted_frozen.pdf")
SERIF = "/usr/share/fonts/truetype/charis/CharisSIL-%s.ttf"
W, H, FPS = 1920, 1080, 30
PW, PH = 1080, 1350                                   # PDF page, LinkedIn portrait document
BG, CARD, INK, MUTED, ACCENT, LINE = (251, 251, 249), (255, 255, 255), (30, 30, 30), (110, 110, 110), (184, 50, 63), (205, 205, 205)
CHIP = [(47, 111, 214), (107, 63, 212), (46, 158, 68), (184, 50, 63)]
DPI = 600
PT = DPI / 72.0
FIG_PT = (314, 210, 562, 400)                         # Figure 1 on page 1, in PDF points
TAB_PT = (52, 54, 560, 166)                           # Table 1 with its first caption line, page 3
MIN_VIDEO_PX, MIN_PDF_PX = 45, 38                     # smallest text we draw: readable on a phone
_fonts = {}


def font(size, bold=False, floor=MIN_VIDEO_PX):
    if size < floor:
        raise SystemExit(f"REFUSED: {size} px text is under {floor} px (unreadable on a phone)")
    k = (size, bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(SERIF % ("Bold" if bold else "Regular"), size)
    return _fonts[k]


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def chip_text(d, x, y, h, text, f, fill, padx):
    """Text centred inside a chip of height h, from the glyphs' real ink box (Charis has a tall ascent)."""
    b = d.textbbox((0, 0), text, font=f)
    d.text((x + padx, y + (h - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=fill)


def parts(text, accent):
    out, rest = [], text
    for a in accent or []:
        i = rest.find(a)
        if i >= 0:
            out += [(rest[:i], INK), (a, ACCENT)]
            rest = rest[i + len(a):]
    return out + [(rest, INK)]


def line(d, y, text, f, width, accent=None, alpha=1.0, x0=0, fill=INK):
    """One centred line; accent words in the accent colour; refuses a line wider than the frame allows."""
    ps = [(p, fill if c == INK else c) for p, c in parts(text, accent)]
    total = sum(d.textlength(p, font=f) for p, _ in ps)
    if total > width - 120:
        raise SystemExit(f"REFUSED: '{text}' is {total:.0f} px wide, over {width - 120}; shorten it")
    x = x0 + (width - total) / 2
    for p, c in ps:
        col = tuple(int(BG[i] + (c[i] - BG[i]) * alpha) for i in range(3))
        d.text((x, y), p, font=f, fill=col)
        x += d.textlength(p, font=f)


def render_pages(tmp):
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-f", "1", "-l", "1", PAPER, os.path.join(tmp, "p1")], check=True)
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-f", "3", "-l", "3", PAPER, os.path.join(tmp, "p3")], check=True)
    p1 = Image.open(next(os.path.join(tmp, f) for f in sorted(os.listdir(tmp)) if f.startswith("p1"))).convert("RGB")
    p3 = Image.open(next(os.path.join(tmp, f) for f in sorted(os.listdir(tmp)) if f.startswith("p3"))).convert("RGB")
    crop = lambda im, b: im.crop(tuple(int(v * PT) for v in b))
    return crop(p1, FIG_PT), crop(p3, TAB_PT)


def to_box(b, origin, scale, off):
    """PDF-point box -> pixel box of a crop that was scaled by `scale` and pasted at `off`."""
    return tuple(off[i % 2] + (b[i] - origin[i % 2]) * PT * scale for i in range(4))


# ---------------------------------------------------------------- video scenes: each returns a frame for local time t (seconds)
class Video:
    def __init__(self, spec, fig, tab):
        self.s = spec
        shot = Image.open(os.path.join(HERE, spec["screenshot"])).convert("RGB")
        self.shot = shot
        pad = 1400
        self.pad, self.padded = pad, Image.new("RGB", (shot.width + 2 * pad, shot.height + 2 * pad), BG)
        self.padded.paste(shot, (pad, pad))
        self.fit = min(W / shot.width, H / shot.height)
        sc = min(1500 / fig.width, 800 / fig.height)
        self.fig_scale, self.fig = sc, fig.resize((int(fig.width * sc), int(fig.height * sc)), Image.LANCZOS)
        self.fig_off = ((W - self.fig.width) // 2, 70)
        sc = 1760 / tab.width
        self.tab_scale, self.tab = sc, tab.resize((int(tab.width * sc), int(tab.height * sc)), Image.LANCZOS)
        self.tab_off = ((W - self.tab.width) // 2, 250)
        fs = len(spec["fig_steps"])
        self.scenes = [(4.5, self.s0), (6.0, self.s1), (3.3 * fs, self.s2), (4.6 * len(spec["findings"]), self.s3),
                       (4.8 * len(spec["checks"]), self.s4), (8.0, self.s5)]

    def caption_band(self, im, lines, alpha=1.0, accent=None, y=930):
        d = ImageDraw.Draw(im)
        f = font(52)
        y = y - 30 * (len(lines) - 1)
        for k, ln in enumerate(lines):
            line(d, y + k * 66, ln, f, W, accent=accent, alpha=alpha)

    def s0(self, t):
        if t < 1 / FPS:                                   # frame 0: the owner's screenshot, untouched, scaled to fit
            im = Image.new("RGB", (W, H), BG)
            sh = self.shot.resize((int(self.shot.width * self.fit), int(self.shot.height * self.fit)), Image.LANCZOS)
            im.paste(sh, ((W - sh.width) // 2, (H - sh.height) // 2))
            return im
        z = 1 + 1.6 * ease((t - 0.6) / 2.0)
        ax = (self.s["accept_box"][0] + self.s["accept_box"][2]) / 2
        ay = (self.s["accept_box"][1] + self.s["accept_box"][3]) / 2
        k = ease((t - 0.6) / 2.0)
        cx = self.shot.width / 2 + (ax - self.shot.width / 2) * k
        cy = self.shot.height / 2 + (ay - self.shot.height / 2) * k - 60 * k
        s = self.fit * z
        box = (cx - W / 2 / s + self.pad, cy - H / 2 / s + self.pad, cx + W / 2 / s + self.pad, cy + H / 2 / s + self.pad)
        im = self.padded.resize((W, H), Image.LANCZOS, box=box)
        d = ImageDraw.Draw(im)
        if t > 2.4:
            b = self.s["accept_box"]
            p = [((b[i] - (cx if i % 2 == 0 else cy)) * s + (W / 2 if i % 2 == 0 else H / 2)) for i in range(4)]
            a = ease((t - 2.4) / 0.5)
            d.rounded_rectangle((p[0] - 14, p[1] - 10, p[2] + 14, p[3] + 10), 12, outline=ACCENT, width=max(1, int(7 * a)))
        if t > 1.2:
            a = ease((t - 1.2) / 0.6)
            ov = Image.new("RGB", (W, 190), BG)
            im.paste(Image.blend(im.crop((0, H - 190, W, H)), ov, a), (0, H - 190))
            self.caption_band(im, [self.s["shot_caption"]], alpha=a, accent=[self.s["shot_accent"]], y=950)
        return im

    def s1(self, t):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        line(d, 120, self.s["badge"], font(46), W, alpha=ease(t / 0.6), fill=MUTED)
        line(d, 220, self.s["title"], font(124, True), W, alpha=ease((t - 0.2) / 0.6))
        line(d, 390, self.s["subtitle"], font(56), W, alpha=ease((t - 0.5) / 0.6))
        f = font(50, True)
        kws = self.s["keywords"]
        widths = [d.textlength(k, font=f) + 70 for k in kws]
        rows = [kws[:2], kws[2:]]
        y = 520
        i = 0
        for r in rows:
            tw = sum(widths[kws.index(k)] for k in r) + 40 * (len(r) - 1)
            x = (W - tw) / 2
            for k in r:
                a = ease((t - 1.2 - 0.45 * i) / 0.4)
                if a > 0:
                    c = tuple(int(BG[j] + (CHIP[i][j] - BG[j]) * a) for j in range(3))
                    w = widths[kws.index(k)]
                    d.rounded_rectangle((x, y, x + w, y + 84), 42, outline=c, width=5)
                    chip_text(d, x, y, 84, k, f, c, 35)
                x += widths[kws.index(k)] + 40
                i += 1
            y += 112
        line(d, 800, self.s["where_when"], font(48), W, alpha=ease((t - 3.3) / 0.6), fill=MUTED)
        return im

    def s2(self, t):
        steps = self.s["fig_steps"]
        k = min(len(steps) - 1, int(t / 3.3))
        tl = t - 3.3 * k
        st = steps[k]
        im = Image.new("RGB", (W, H), BG)
        ox, oy = self.fig_off
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((ox - 24, oy - 20, ox + self.fig.width + 24, oy + self.fig.height + 20), 16, fill=CARD, outline=LINE, width=3)
        im.paste(self.fig, (ox, oy))
        prev = steps[k - 1]["reveal_to_pt"] if k else FIG_PT[1]
        cut = prev + (st["reveal_to_pt"] - prev) * ease(tl / 0.8)
        ycut = oy + (cut - FIG_PT[1]) * PT * self.fig_scale
        if ycut < oy + self.fig.height:
            d.rectangle((ox - 2, ycut, ox + self.fig.width + 2, oy + self.fig.height + 2), fill=CARD)
        if st["box_pt"]:
            b = to_box(st["box_pt"], FIG_PT[:2], self.fig_scale, self.fig_off)
            a = ease((tl - 0.6) / 0.5) * (0.75 + 0.25 * math.sin(tl * 4))
            if a > 0:
                d.rounded_rectangle((b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8), 10, outline=ACCENT, width=max(1, int(8 * a)))
        a = ease(tl / 0.5) if k else ease(t / 0.5)
        self.caption_band(im, st["lines"], alpha=a, accent=st.get("accent"), y=960)
        return im

    def s3(self, t):
        fs = self.s["findings"]
        k = min(len(fs) - 1, int(t / 4.6))
        tl = t - 4.6 * k
        a = ease(tl / 0.5) * (1 - ease((tl - 4.2) / 0.4))
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        line(d, 190, fs[k]["big"], font(190, True), W, alpha=a, fill=ACCENT)
        for j, ln in enumerate(fs[k]["lines"]):
            line(d, 520 + j * 90, ln, font(62), W, alpha=a)
        for j in range(len(fs)):
            c = ACCENT if j == k else LINE
            d.ellipse((W / 2 - 50 + j * 40, 900, W / 2 - 30 + j * 40, 920), fill=c)
        return im

    def s4(self, t):
        cs = self.s["checks"]
        k = min(len(cs) - 1, int(t / 4.8))
        tl = t - 4.8 * k
        c = cs[k]
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        line(d, 36, self.s["checks_title"], font(48), W, fill=MUTED)
        name_f = font(78, True)
        label = f"{k + 1}. {c['name']}"
        grp = f"  ({c['group']})"
        gf = font(46)
        tw = d.textlength(label, font=name_f) + d.textlength(grp, font=gf)
        x = (W - tw) / 2
        d.text((x, 112), label, font=name_f, fill=ACCENT)
        d.text((x + d.textlength(label, font=name_f), 138), grp, font=gf, fill=MUTED)
        ox, oy = self.tab_off
        d.rounded_rectangle((ox - 20, oy - 16, ox + self.tab.width + 20, oy + self.tab.height + 16), 14, fill=CARD, outline=LINE, width=3)
        im.paste(self.tab, (ox, oy))
        a = ease((tl - 0.4) / 0.5)
        if c.get("row_pt"):
            b = to_box((TAB_PT[0] + 2, c["row_pt"][0], TAB_PT[2] - 2, c["row_pt"][1]), TAB_PT[:2], self.tab_scale, self.tab_off)
        else:
            b = to_box(c["word_pt"], TAB_PT[:2], self.tab_scale, self.tab_off)
        if a > 0:
            ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.rounded_rectangle((b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4), 8, fill=ACCENT + (int(48 * a),), outline=ACCENT + (int(255 * a),), width=5)
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
            d = ImageDraw.Draw(im)
        line(d, 720, c["test"], font(56), W, alpha=ease((tl - 0.3) / 0.5))
        line(d, 830, c["found"], font(56, True), W, alpha=ease((tl - 1.2) / 0.5), fill=ACCENT)
        for j in range(len(cs)):
            col = ACCENT if j == k else LINE
            d.ellipse((W / 2 - 110 + j * 40, 980, W / 2 - 90 + j * 40, 1000), fill=col)
        return im

    def s5(self, t):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        for j, ln in enumerate(self.s["end_lines"]):
            line(d, 170 + j * 92, ln, font(66, True), W, alpha=ease((t - 0.2 * j) / 0.7))
        line(d, 430, self.s["end_counts"], font(58), W, alpha=ease((t - 1.0) / 0.6), fill=ACCENT)
        f = font(46, True)
        kws = self.s["keywords"]
        widths = [d.textlength(k, font=f) + 56 for k in kws]
        a = ease((t - 1.8) / 0.6)
        y = 560
        for row in (range(0, 2), range(2, len(kws))):
            tw = sum(widths[i] for i in row) + 30 * (len(row) - 1)
            x = (W - tw) / 2
            for i in row:
                c = tuple(int(BG[j] + (CHIP[i][j] - BG[j]) * a) for j in range(3))
                d.rounded_rectangle((x, y, x + widths[i], y + 72), 36, outline=c, width=4)
                chip_text(d, x, y, 72, kws[i], f, c, 28)
                x += widths[i] + 30
            y += 96
        line(d, 830, self.s["end_venue"], font(52), W, alpha=ease((t - 2.6) / 0.6), fill=MUTED)
        return im

    def frames(self):
        for dur, fn in self.scenes:
            n = int(round(dur * FPS))
            for i in range(n):
                yield fn(i / FPS)

    def duration(self):
        return sum(d for d, _ in self.scenes)


def write_mp4(video, path):
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = 0
    sheet = []
    for im in video.frames():
        p.stdin.write(im.tobytes())
        if n % (FPS * 2) == 0:
            sheet.append(im.resize((480, 270)))
        n += 1
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg failed")
    return n, sheet


# ---------------------------------------------------------------- PDF carousel: one 1080x1350 page per scene
def pwrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + ([cur] if cur else [])


def ptext(d, y, text, size, bold=False, fill=INK, accent=None, maxw=PW - 140, gap=1.28):
    f = font(size, bold, MIN_PDF_PX)
    for ln in pwrap(d, text, f, maxw):
        if y + size > PH - 110:
            raise SystemExit(f"REFUSED: PDF text '{ln}' runs into the footer (y {y}); shorten the page")
        line(d, y, ln, f, PW, accent=accent, fill=fill)
        y += int(size * gap)
    return y


def page():
    im = Image.new("RGB", (PW, PH), BG)
    return im, ImageDraw.Draw(im)


def footer(d, n, total):
    f = font(38, False, MIN_PDF_PX)
    t = f"{n} / {total}"
    d.text((PW - 70 - d.textlength(t, font=f), PH - 80), t, font=f, fill=MUTED)
    d.text((70, PH - 80), "Bench2Evidence · AAAI-27", font=f, fill=MUTED)


def build_pdf(spec, fig, tab, path):
    pages = []
    shot = Image.open(os.path.join(HERE, spec["screenshot"])).convert("RGB")
    im, d = page()
    ptext(d, 120, spec["shot_caption"], 64, True, accent=[spec["shot_accent"]])
    sc = (PW - 80) / shot.width
    s = shot.resize((PW - 80, int(shot.height * sc)), Image.LANCZOS)
    im.paste(s, (40, 330))
    b = spec["accept_box"]
    d.rounded_rectangle((40 + b[0] * sc - 10, 330 + b[1] * sc - 8, 40 + b[2] * sc + 10, 330 + b[3] * sc + 8), 8, outline=ACCENT, width=5)
    ptext(d, 330 + s.height + 90, spec["title"], 76, True)
    ptext(d, 330 + s.height + 200, spec["subtitle"], 48, fill=MUTED)
    pages.append(im)

    im, d = page()
    y = ptext(d, 130, spec["badge"], 40, fill=MUTED)
    y = ptext(d, y + 40, spec["title"], 104, True, gap=1.1)
    y = ptext(d, y + 20, spec["subtitle"], 52)
    f = font(46, True, MIN_PDF_PX)
    y += 50
    for i, k in enumerate(spec["keywords"]):
        w = d.textlength(k, font=f) + 70
        x = (PW - w) / 2
        d.rounded_rectangle((x, y, x + w, y + 80), 40, outline=CHIP[i], width=5)
        chip_text(d, x, y, 80, k, f, CHIP[i], 35)
        y += 100
    ptext(d, y + 30, spec["where_when"], 44, fill=MUTED)
    pages.append(im)

    im, d = page()
    y = ptext(d, 90, "Same model, two loadings", 62, True)
    sc = (PW - 160) / fig.width
    fg = fig.resize((PW - 160, int(fig.height * sc)), Image.LANCZOS)
    d.rounded_rectangle((64, y + 20, PW - 64, y + 52 + fg.height), 14, fill=CARD, outline=LINE, width=3)
    im.paste(fg, (80, y + 36))
    y += 90 + fg.height
    for ln, acc in spec["fig_page_lines"]:
        y = ptext(d, y, ln, 42, accent=acc, gap=1.25) + 18
    pages.append(im)

    im, d = page()
    y = 130
    for fnd in spec["findings"]:
        y = ptext(d, y, fnd["big"], 120, True, fill=ACCENT, gap=1.1)
        y = ptext(d, y + 4, " ".join(fnd["lines"]), 46, gap=1.25) + 70
    pages.append(im)

    sct = (PW - 60) / tab.width
    tb = tab.resize((PW - 60, int(tab.height * sct)), Image.LANCZOS)
    for half in (spec["checks"][0:2], spec["checks"][2:4], spec["checks"][4:6]):
        im, d = page()
        y = ptext(d, 80, spec["checks_title"], 50, True)
        d.rounded_rectangle((20, y + 16, PW - 20, y + 40 + tb.height), 12, fill=CARD, outline=LINE, width=3)
        im.paste(tb, (30, y + 28))
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for c in half:
            bb = (TAB_PT[0] + 2, c["row_pt"][0], TAB_PT[2] - 2, c["row_pt"][1]) if c.get("row_pt") else c["word_pt"]
            r = to_box(bb, TAB_PT[:2], sct, (30, y + 28))
            od.rounded_rectangle((r[0] - 4, r[1] - 2, r[2] + 4, r[3] + 2), 6, fill=ACCENT + (40,), outline=ACCENT + (255,), width=3)
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(im)
        y += 90 + tb.height
        for c in half:
            n = spec["checks"].index(c) + 1
            y = ptext(d, y, f"{n}. {c['name']}", 58, True, fill=ACCENT, gap=1.2)
            y = ptext(d, y, "(" + c["group"] + ")", 38, fill=MUTED, gap=1.3)
            y = ptext(d, y + 6, c["test"], 44, gap=1.24)
            y = ptext(d, y + 6, c["found"], 44, True, gap=1.24) + 56
        pages.append(im)

    im, d = page()
    y = ptext(d, 170, " ".join(spec["end_lines"]), 64, True, gap=1.25)
    y = ptext(d, y + 60, spec["end_counts"], 52, fill=ACCENT)
    f = font(40, True, MIN_PDF_PX)
    y += 60
    kws = spec["keywords"]
    for row in (range(0, 2), range(2, len(kws))):
        ws = [d.textlength(kws[i], font=f) + 50 for i in row]
        x = (PW - sum(ws) - 20 * (len(ws) - 1)) / 2
        for i, w in zip(row, ws):
            d.rounded_rectangle((x, y, x + w, y + 70), 35, outline=CHIP[i], width=4)
            chip_text(d, x, y, 70, kws[i], f, CHIP[i], 25)
            x += w + 20
        y += 90
    ptext(d, y + 50, spec["end_venue"], 42, fill=MUTED)
    pages.append(im)

    for n, im in enumerate(pages, 1):
        footer(ImageDraw.Draw(im), n, len(pages))
    pages[0].save(path, save_all=True, append_images=pages[1:], resolution=144)
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.load(open(os.path.join(HERE, "spec.json"), encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    name = os.path.basename(os.path.normpath(a.out))
    with tempfile.TemporaryDirectory() as tmp:
        fig, tab = render_pages(tmp)
    pdf_path = os.path.join(a.out, f"b2e_accept_{name}.pdf")
    pages = build_pdf(spec, fig, tab, pdf_path)
    v = Video(spec, fig, tab)
    mp4 = os.path.join(a.out, f"x01_b2e_accept_{name}.mp4")
    n, sheet = write_mp4(v, mp4)
    cols = 4
    rows = (len(sheet) + cols - 1) // cols
    sh = Image.new("RGB", (cols * 480, rows * 270), "white")
    for i, im in enumerate(sheet):
        sh.paste(im, ((i % cols) * 480, (i // cols) * 270))
    sh.save(os.path.join(a.out, "frame_sheet.png"))
    pv = Image.new("RGB", (len(pages) * 360, 450), "white")
    for i, im in enumerate(pages):
        pv.paste(im.resize((360, 450)), (i * 360, 0))
    pv.save(os.path.join(a.out, "pdf_pages.png"))
    print(json.dumps({"mp4": mp4, "frames": n, "seconds": round(n / FPS, 1), "pdf": pdf_path, "pdf_pages": len(pages)}))


if __name__ == "__main__":
    sys.exit(main())
