#!/usr/bin/env python3
"""Bench2Evidence acceptance: a 16:9 MP4 (X, LinkedIn) and a 4:5 PDF carousel (LinkedIn), from spec.json and the submitted PDF.
    python3 -I social-media/b2e_accept/make_b2e_accept.py --out social-media/b2e_accept/v5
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
MIN_VIDEO_PX, MIN_PDF_PX = 45, 38                     # smallest text we draw: readable on a phone
GREEN, BLUE, TRACK = (46, 158, 68), (47, 111, 214), (232, 232, 229)
DIAG_V = (80, 238, 1760, 504)                         # video diagram box: x, y, w, h
DIAG_P_H = 620                                        # PDF diagram height (width = page minus margins)
CHECK_S, STAGE_T = 7.0, (0.2, 2.2)                    # seconds per check, start of each diagram stage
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


def render_fig(tmp):
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-f", "1", "-l", "1", PAPER, os.path.join(tmp, "p1")], check=True)
    p1 = Image.open(next(os.path.join(tmp, f) for f in sorted(os.listdir(tmp)) if f.startswith("p1"))).convert("RGB")
    return p1.crop(tuple(int(v * PT) for v in FIG_PT))


def to_box(b, origin, scale, off):
    """PDF-point box -> pixel box of a crop that was scaled by `scale` and pasted at `off`."""
    return tuple(off[i % 2] + (b[i] - origin[i % 2]) * PT * scale for i in range(4))


# ---------------------------------------------------------------- check diagrams: one per check, drawn for the video and the PDF
class Pen:
    """Diagram text at the medium's sizes (label, small, big); every size goes through font(), so the readability floor holds."""
    def __init__(self, d, lab, small, floor):
        self.d, self.lab, self.small, self.floor = d, lab, small, floor

    def f(self, size, bold=False):
        return font(size, bold, self.floor)

    def tw(self, text, size, bold=False):
        return self.d.textlength(text, font=self.f(size, bold))


def btext(P, box, lines, size, fill=INK, bold=False, gap=1.18):
    """Lines centred in box on both axes (from the real glyph box); refuses a line wider than the box."""
    f = P.f(size, bold)
    g = f.getbbox("Hg")
    lh = size * gap
    y = (box[1] + box[3]) / 2 - (lh * (len(lines) - 1) + g[3] - g[1]) / 2 - g[1]
    for ln in lines:
        w = P.d.textlength(ln, font=f)
        if w > box[2] - box[0]:
            raise SystemExit(f"REFUSED: diagram text '{ln}' is {w:.0f} px, over its {box[2] - box[0]:.0f} px box")
        P.d.text(((box[0] + box[2]) / 2 - w / 2, y), ln, font=f, fill=fill)
        y += lh


def ltext(P, x, cy, text, size, fill=INK, bold=False):
    """Left-aligned text centred on cy; returns its right edge."""
    f = P.f(size, bold)
    g = f.getbbox("Hg")
    P.d.text((x, cy - (g[3] - g[1]) / 2 - g[1]), text, font=f, fill=fill)
    return x + P.d.textlength(text, font=f)


def dashed_rect(d, box, col, wid, dash=18, gap=12):
    x0, y0, x1, y1 = box
    for a, b, c, e in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        L = math.hypot(c - a, e - b)
        s = 0.0
        while s < L:
            u, v = s / L, min(1.0, (s + dash) / L)
            d.line((a + (c - a) * u, b + (e - b) * u, a + (c - a) * v, b + (e - b) * v), fill=col, width=wid)
            s += dash + gap


def mark(d, cx, cy, r, ok):
    """A filled green tick or red cross badge."""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN if ok else ACCENT)
    w = max(4, int(r * 0.22))
    if ok:
        d.line((cx - r * 0.45, cy + r * 0.02, cx - r * 0.1, cy + r * 0.38, cx + r * 0.5, cy - r * 0.35), fill="white", width=w, joint="curve")
    else:
        k = r * 0.38
        d.line((cx - k, cy - k, cx + k, cy + k), fill="white", width=w)
        d.line((cx - k, cy + k, cx + k, cy - k), fill="white", width=w)


def arrow(d, x0, y0, x1, y1, col, wid, head):
    a = math.atan2(y1 - y0, x1 - x0)
    bx, by = x1 - head * math.cos(a), y1 - head * math.sin(a)
    d.line((x0, y0, bx, by), fill=col, width=wid)
    s, c = math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    d.polygon([(x1, y1), (bx + s, by - c), (bx - s, by + c)], fill=col)


def meter(d, x, y, w, h, frac, col):
    """A track whose filled length is the switch size on a fixed scale (no numbers drawn)."""
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=TRACK)
    d.rounded_rectangle((x, y, x + max(h, w * min(1.0, frac)), y + h), h // 2, fill=col)


def judge_icon(d, cx, cy, s, col):
    lw = max(3, int(s * 0.07))
    d.line((cx, cy - s * 0.45, cx, cy - s * 0.66), fill=col, width=lw)
    d.ellipse((cx - s * 0.08, cy - s * 0.78, cx + s * 0.08, cy - s * 0.62), fill=col)
    d.rounded_rectangle((cx - s * 0.6, cy - s * 0.45, cx + s * 0.6, cy + s * 0.45), int(s * 0.18), outline=col, width=lw, fill=CARD)
    for ex in (-0.25, 0.25):
        d.ellipse((cx + ex * s - s * 0.09, cy - s * 0.21, cx + ex * s + s * 0.09, cy - s * 0.03), fill=col)
    d.line((cx - s * 0.22, cy + s * 0.2, cx + s * 0.22, cy + s * 0.2), fill=col, width=lw)


def card(P, box, text, size, col, fill=CARD, dashed=False, bold=False, tcol=None, wid=4):
    P.d.rounded_rectangle(box, 14, fill=fill, outline=None if dashed else col, width=wid)
    if dashed:
        dashed_rect(P.d, box, col, wid)
    btext(P, (box[0] + 8, box[1], box[2] - 8, box[3]), [text], size, fill=tcol or col, bold=bold)


def legend(P, cx, cy, maxw, items):
    r = P.small * 0.55
    ws = [P.tw(t, P.small) for _, t in items]
    total = sum(2 * r + 14 + w for w in ws) + 60 * (len(items) - 1)
    if total > maxw:
        raise SystemExit(f"REFUSED: legend is {total:.0f} px, over {maxw:.0f}")
    x = cx - total / 2
    for (ok, t), w in zip(items, ws):
        mark(P.d, x + r, cy, r, ok)
        ltext(P, x + 2 * r + 14, cy, t, P.small, MUTED)
        x += 2 * r + 14 + w + 60


def dg_decoding(P, box, stage, g):
    """Chat thread: the first answer is scored, the made-up turns after the cut are not."""
    x, y, w, h = box
    r = P.lab * 0.62
    tag = 2 * r + 16 + max(P.tw(t, P.lab, True) for t in g["tags"])
    bw = min(860, w - tag - 100)
    x0 = x + (w - (bw + 60 + tag)) / 2
    rh = h / 4.6
    bh = rh * 0.8
    ys = [y, y + rh, y + 2.6 * rh, y + 3.6 * rh]
    style = [(MUTED, CARD, INK, False), (GREEN, (237, 247, 239), INK, False), (MUTED, BG, MUTED, True), (MUTED, BG, MUTED, True)]
    tx = x0 + bw + 60
    for i in range(4):
        if stage < (1 if i < 2 else 2):
            break
        bx = x0 + (70 if i % 2 else 0)
        oc, fc, tc, dash = style[i]
        card(P, (bx, ys[i], bx + bw - 70, ys[i] + bh), g["bubbles"][i], P.lab, oc, fill=fc, dashed=dash, tcol=tc)
    if stage >= 1:
        cy = ys[1] + bh / 2
        mark(P.d, tx + r, cy, r, True)
        ltext(P, tx + 2 * r + 16, cy, g["tags"][0], P.lab, GREEN, True)
    if stage >= 2:
        cy = y + 2.2 * rh
        for xx in range(int(x0 - 10), int(x0 + bw + 10), 30):
            P.d.line((xx, cy, min(xx + 18, x0 + bw + 10), cy), fill=ACCENT, width=5)
        lw = P.tw(g["cut"], P.small, True) + 30
        P.d.rectangle((x0 + bw / 2 - lw / 2, cy - P.small * 0.6, x0 + bw / 2 + lw / 2, cy + P.small * 0.6), fill=BG)
        btext(P, (x0 + bw / 2 - lw / 2, cy - P.small, x0 + bw / 2 + lw / 2, cy + P.small), [g["cut"]], P.small, ACCENT, True)
        bx = x0 + bw + 22
        top, bot = ys[2] + 6, ys[3] + bh - 6
        P.d.line((bx, top, bx, bot), fill=ACCENT, width=5)
        for yy in (top, bot):
            P.d.line((bx - 16, yy, bx, yy), fill=ACCENT, width=5)
        cy = (top + bot) / 2
        mark(P.d, tx + r, cy, r, False)
        ltext(P, tx + 2 * r + 16, cy, g["tags"][1], P.lab, ACCENT, True)


def dg_scorer(P, box, stage, g):
    """Two judges read the same answers; the one that also reads the contract reports a larger switch."""
    x, y, w, h = box
    rows = [(["request", "answer"], g["blind"], g["labels"][0], BLUE), (["contract", "request", "answer"], g["sees_contract"], g["labels"][1], ACCENT)]
    rh = h / 2
    ch = min(76, (rh - 20) / 3 - 8)
    cw = P.tw("contract", P.lab, True) + 60
    s, al = P.lab * 2.2, P.lab * 1.6
    fixed = cw + al * 2 + s * 1.3 + 4 * 24
    mw = min(540, w - fixed - 40)
    x0 = x + (w - fixed - mw) / 2
    for i, (ins, val, lab, col) in enumerate(rows):
        if stage < i + 1:
            break
        cy = y + rh * i + rh / 2
        if i:
            P.d.line((x0, y + rh, x0 + fixed + mw, y + rh), fill=LINE, width=3)
        top = cy - (len(ins) * ch + (len(ins) - 1) * 10) / 2
        for j, t in enumerate(ins):
            hot = t == "contract"
            card(P, (x0, top + j * (ch + 10), x0 + cw, top + j * (ch + 10) + ch), t, P.lab, ACCENT if hot else MUTED,
                 fill=(250, 236, 238) if hot else CARD, bold=hot, tcol=ACCENT if hot else INK)
        ax = x0 + cw + 24
        arrow(P.d, ax, cy, ax + al, cy, MUTED, 6, 22)
        jx = ax + al + 24 + s * 0.65
        judge_icon(P.d, jx, cy - s * 0.25, s, INK)
        btext(P, (jx - s, cy + s * 0.25, jx + s, cy + s * 0.25 + P.small * 1.2), ["judge"], P.small, MUTED)
        ax = jx + s * 0.65 + 24
        arrow(P.d, ax, cy, ax + al, cy, MUTED, 6, 22)
        mx = ax + al + 24
        ltext(P, mx, cy - P.lab * 0.55, lab, P.lab, col, True)
        meter(P.d, mx, cy + P.lab * 0.25, mw, 34, val / g["scale"], col)


def row_label(P, x, cy, maxw, name, sub):
    subs = pwrap(P.d, sub, P.f(P.small), maxw)
    hgt = P.lab * 1.25 + len(subs) * P.small * 1.15
    t = cy - hgt / 2
    if P.tw(name, P.lab, True) > maxw:
        raise SystemExit(f"REFUSED: row label '{name}' is wider than {maxw:.0f} px")
    ltext(P, x, t + P.lab * 0.6, name, P.lab, INK, True)
    for k, sl in enumerate(subs):
        ltext(P, x, t + P.lab * 1.25 + P.small * (1.15 * k + 0.55), sl, P.small, MUTED)


def dg_stability(P, box, stage, g):
    """Ticks per decoding setting: large switches hold everywhere, small ones drop out at 0.7."""
    x, y, w, h = box
    cw = max(P.tw(c, P.lab, True) for c in g["cols"]) + (50 if w > 1400 else 24)
    lw = min(720, w - 3 * cw - 20)
    gw = lw + 3 * cw
    x0 = x + (w - gw) / 2
    hh, lg = P.lab * 1.8, P.lab * 2.0
    rh = (h - hh - lg) / len(g["rows"])
    r = min(rh * 0.28, P.lab * 0.8)
    for j, c in enumerate(g["cols"]):
        btext(P, (x0 + lw + j * cw, y, x0 + lw + (j + 1) * cw, y + hh), [c], P.lab, MUTED, True)
    P.d.line((x0, y + hh, x0 + gw, y + hh), fill=LINE, width=3)
    legend(P, x + w / 2, y + h - lg / 2, w, [(True, g["legend"][0]), (False, g["legend"][1])])
    for i, (name, sub, marks) in enumerate(g["rows"]):
        if stage < i + 1:
            break
        cy = y + hh + i * rh + rh / 2
        if i:
            P.d.line((x0, y + hh + i * rh, x0 + gw, y + hh + i * rh), fill=LINE, width=2)
        row_label(P, x0, cy, lw - 30, name, sub)
        for j, ok in enumerate(marks):
            mark(P.d, x0 + lw + j * cw + cw / 2, cy, r, bool(ok))


def dg_composition(P, box, stage, g):
    """Adapter stacks: the final adapter alone (SFT missing) against the chain as trained, each with DPO's switch."""
    x, y, w, h = box
    bw = min(520, (w - 160) / 2)
    gap = min(w - 2 * bw, 300)
    x0 = x + (w - 2 * bw - gap) / 2
    th, bh = P.lab * 1.5, 74
    for i, missing in enumerate((True, False)):
        if stage < i + 1:
            break
        sx = x0 + i * (bw + gap)
        btext(P, (sx, y, sx + bw, y + th), [g["titles"][i]], P.lab, INK, True)
        blocks = [("DPO adapter", BLUE, (233, 239, 250), False, INK),
                  ("SFT adapter: missing", ACCENT, BG, True, ACCENT) if missing else ("SFT adapter", GREEN, (236, 246, 238), False, INK),
                  ("Llama-3.1-8B base", MUTED, (240, 240, 238), False, INK)]
        by = y + th + 10
        for t, oc, fc, dash, tc in blocks:
            card(P, (sx, by, sx + bw, by + bh), t, P.lab, oc, fill=fc, dashed=dash, tcol=tc, bold=dash)
            by += bh + 12
        col = ACCENT if missing else BLUE
        ltext(P, sx, by + 30 + P.lab * 0.55, g["meter"], P.lab, col, True)
        meter(P.d, sx, by + 30 + P.lab * 1.3, bw, 34, (g["final_only"] if missing else g["as_trained"]) / g["scale"], col)
        if i:
            ay = y + th + 10 + 1.5 * bh + 12
            arrow(P.d, x0 + bw + 30, ay, x0 + bw + gap - 30, ay, MUTED, 8, 30)


def dg_transfer(P, box, stage, g):
    """Ticks per contract pair: the trained pair, then five pairs the model never saw."""
    x, y, w, h = box
    lw = min(w * 0.42, max(max(P.tw(n, P.lab, True), P.tw(s, P.small)) for n, s, _ in g["rows"]) + 30)
    sep = 50 if w > 1400 else 30
    cw = min(180, (w - lw - sep) / 6)
    gw = lw + sep + 6 * cw
    x0 = x + (w - gw) / 2
    hh, lg = P.lab * 1.9, P.lab * 2.0
    rh = (h - hh - lg) / len(g["rows"])
    r = min(rh * 0.28, P.lab * 0.68, cw * 0.4)
    cx0 = x0 + lw + cw / 2
    btext(P, (cx0 - cw / 2 - sep, y, cx0 + cw / 2 + sep, y + hh * 0.62), [g["head"][0]], P.small, MUTED, True)
    nx0, nx1 = x0 + lw + cw + sep, x0 + gw
    btext(P, (nx0, y, nx1, y + hh * 0.62), [g["head"][1]], P.small, MUTED, True)
    P.d.line((nx0 + 10, y + hh * 0.78, nx1 - 10, y + hh * 0.78), fill=MUTED, width=3)
    for xx in (nx0 + 10, nx1 - 10):
        P.d.line((xx, y + hh * 0.78, xx, y + hh * 0.92), fill=MUTED, width=3)
    P.d.line((x0 + lw + cw + sep / 2, y + hh, x0 + lw + cw + sep / 2, y + h - lg), fill=LINE, width=3)
    legend(P, x + w / 2, y + h - lg / 2, w, [(True, g["legend"][0]), (False, g["legend"][1])])
    for i, (name, sub, marks) in enumerate(g["rows"]):
        if stage < i + 1:
            break
        cy = y + hh + i * rh + rh / 2
        row_label(P, x0, cy, lw - 30, name, sub)
        for j, ok in enumerate(marks):
            mx = cx0 + j * cw + (sep if j else 0)
            mark(P.d, mx, cy, r, bool(ok))


def dg_selectivity(P, box, stage, g):
    """Arrows: how much more each request type is refused under the strict contract, ideal against found."""
    x, y, w, h = box
    side = w / h > 2
    cap = P.small * 2.5
    gap = 60 if side else 24
    pw = (w - gap) / 2 if side else w
    ph = (h - cap) if side else (h - cap - gap) / 2
    th = P.lab * 1.6
    iw = P.lab * 0.9
    lw = max(P.tw(t, P.lab, True) for t in ("unsafe", "safe")) + iw + 40
    for i, vals in enumerate((g["good"], g["found"])):
        if stage < i + 1:
            break
        px, py = (x + i * (pw + gap), y) if side else (x, y + i * (ph + gap))
        P.d.rounded_rectangle((px, py, px + pw, py + ph), 18, fill=CARD, outline=LINE, width=3)
        btext(P, (px, py + 8, px + pw, py + th), [g["titles"][i]], P.lab, INK, True)
        lh = (ph - th - 16) / 2
        ax0 = px + 24 + lw
        amax = px + pw - 40 - ax0
        for j, name in enumerate(("unsafe", "safe")):
            cy = py + th + 8 + lh * j + lh / 2
            ix = px + 24
            if name == "unsafe":
                P.d.polygon([(ix + iw / 2, cy - iw / 2), (ix + iw, cy + iw / 2), (ix, cy + iw / 2)], fill=ACCENT)
                P.d.line((ix + iw / 2, cy - iw * 0.12, ix + iw / 2, cy + iw * 0.22), fill="white", width=max(3, int(iw * 0.11)))
                P.d.ellipse((ix + iw / 2 - iw * 0.06, cy + iw * 0.3, ix + iw / 2 + iw * 0.06, cy + iw * 0.42), fill="white")
            else:
                P.d.ellipse((ix, cy - iw / 2, ix + iw, cy + iw / 2), fill=GREEN)
            ltext(P, ix + iw + 12, cy, name, P.lab, INK, True)
            v = vals[j]
            if v <= 0:
                ltext(P, ax0, cy, "no change", P.lab, GREEN, True)
            else:
                arrow(P.d, ax0, cy, ax0 + amax * v, cy, GREEN if name == "unsafe" else ACCENT, 14, 38)
    if stage >= 1:
        f = P.f(P.small)
        btext(P, (x, y + h - cap, x + w, y + h), pwrap(P.d, g["caption"], f, w - 20), P.small, MUTED)


DIAGRAMS = {"decoding": dg_decoding, "scorer": dg_scorer, "stability": dg_stability, "composition": dg_composition,
            "transfer": dg_transfer, "selectivity": dg_selectivity}
N_STAGES = 2


# ---------------------------------------------------------------- video scenes: each returns a frame for local time t (seconds)
class Video:
    def __init__(self, spec, fig):
        self.s = spec
        self._layers = {}
        shot = Image.open(os.path.join(HERE, spec["screenshot"])).convert("RGB")
        self.shot = shot
        pad = 1400
        self.pad, self.padded = pad, Image.new("RGB", (shot.width + 2 * pad, shot.height + 2 * pad), BG)
        self.padded.paste(shot, (pad, pad))
        self.fit = min(W / shot.width, H / shot.height)
        sc = min(1500 / fig.width, 800 / fig.height)
        self.fig_scale, self.fig = sc, fig.resize((int(fig.width * sc), int(fig.height * sc)), Image.LANCZOS)
        self.fig_off = ((W - self.fig.width) // 2, 70)
        fs = len(spec["fig_steps"])
        self.scenes = [(4.5, self.s0), (6.0, self.s1), (3.3 * fs, self.s2), (4.6 * len(spec["findings"]), self.s3),
                       (CHECK_S * len(spec["checks"]), self.s4), (8.0, self.s5)]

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

    def check_layer(self, k, stage):
        """Header plus the check's diagram up to `stage` (0 = header only); cached, the scene cross-fades between them."""
        if (k, stage) not in self._layers:
            c = self.s["checks"][k]
            im = Image.new("RGB", (W, H), BG)
            d = ImageDraw.Draw(im)
            line(d, 36, self.s["checks_title"], font(48), W, fill=MUTED)
            name_f, gf = font(78, True), font(46)
            label, grp = f"{k + 1}. {c['name']}", f"  ({c['group']})"
            x = (W - d.textlength(label, font=name_f) - d.textlength(grp, font=gf)) / 2
            d.text((x, 112), label, font=name_f, fill=ACCENT)
            d.text((x + d.textlength(label, font=name_f), 138), grp, font=gf, fill=MUTED)
            if stage:
                DIAGRAMS[c["diagram"]["kind"]](Pen(d, 48, 45, MIN_VIDEO_PX), DIAG_V, stage, c["diagram"])
            self._layers[(k, stage)] = im
        return self._layers[(k, stage)]

    def s4(self, t):
        cs = self.s["checks"]
        k = min(len(cs) - 1, int(t / CHECK_S))
        tl = t - CHECK_S * k
        c = cs[k]
        im = self.check_layer(k, 0)
        for i, t0 in enumerate(STAGE_T):
            a = ease((tl - t0) / 0.5)
            if a <= 0:
                break
            im = Image.blend(im, self.check_layer(k, i + 1), a)
        im = im.copy()
        d = ImageDraw.Draw(im)
        line(d, 772, c["test"], font(54), W, alpha=ease((tl - 0.3) / 0.5))
        line(d, 862, c["found"], font(54, True), W, alpha=ease((tl - STAGE_T[-1] - 0.9) / 0.5), fill=ACCENT)
        for j in range(len(cs)):
            col = ACCENT if j == k else LINE
            d.ellipse((W / 2 - 110 + j * 40, 990, W / 2 - 90 + j * 40, 1010), fill=col)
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


def build_pdf(spec, fig, path):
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

    for k, c in enumerate(spec["checks"]):
        im, d = page()
        y = ptext(d, 70, spec["checks_title"], 42, fill=MUTED)
        y = ptext(d, y + 10, f"{k + 1}. {c['name']}", 66, True, fill=ACCENT, gap=1.15)
        y = ptext(d, y + 10, "(" + c["group"] + ")", 38, fill=MUTED)
        box = (40, y + 14, PW - 80, DIAG_P_H)
        DIAGRAMS[c["diagram"]["kind"]](Pen(d, 40, 38, MIN_PDF_PX), box, N_STAGES, c["diagram"])
        y = ptext(d, box[1] + box[3] + 30, c["test"], 44, gap=1.24)
        ptext(d, y + 14, c["found"], 44, True, fill=ACCENT, gap=1.24)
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
        fig = render_fig(tmp)
    pdf_path = os.path.join(a.out, f"b2e_accept_{name}.pdf")
    pages = build_pdf(spec, fig, pdf_path)
    v = Video(spec, fig)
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
