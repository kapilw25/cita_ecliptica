"""Hourly ETA picture for the owner (owner Mon Dec 14 2026: "keep sending me this updated ETA table visual every hour"). CPU.
    venv_CITA/bin/python scripts/gpu_box/eta_table.py <tasks.json> <out.png>
tasks.json: {"updated": "Tue 12:20 AM", "footer": [...], "rows": [[kind, task, issues, start, done, status], ...]} where status is
done, running, queued, waits (needs the owner, raters or a file) or failed; the times are PST strings written by the session."""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/charis/CharisSIL-%s.ttf"
INK, MUTED = (30, 30, 30), (105, 105, 105)
KIND = {"CPU": (46, 140, 68), "GPU": (47, 111, 214), "raters": (214, 120, 20), "you": (214, 120, 20)}
STATUS = {"done": ("done", (46, 140, 68)), "running": ("running", (47, 111, 214)), "queued": ("queued", (110, 110, 110)),
          "waits": ("waits", (214, 120, 20)), "failed": ("FAILED", (200, 40, 40))}


def font(n, bold=False):
    return ImageFont.truetype(FONT % ("Bold" if bold else "Regular"), n)


def main():
    spec = json.load(open(sys.argv[1]))
    rows, rh, W = spec["rows"], 46, 2060
    bad = [r for r in rows if len(r) != 6 or r[5] not in STATUS or r[0] not in KIND]
    if bad:
        sys.exit(f"FATAL: bad rows {bad[:2]}")
    im = Image.new("RGB", (W, 200 + rh * (len(rows) + 1) + 40 * len(spec.get("footer", [])) + 30), "white")
    d = ImageDraw.Draw(im)
    d.text((40, 24), f"ETA of every task (PST), updated {spec['updated']}", font=font(38, True), fill=INK)
    d.text((40, 80), "Mon = Dec 14, Tue = Dec 15, Wed = Dec 16. Done rows show when they finished; the rest are estimates.", font=font(24), fill=MUTED)
    cols = [(40, "kind"), (160, "task"), (860, "issues"), (1150, "start"), (1420, "done / ETA"), (1820, "status")]
    y = 140
    d.rectangle((40, y, W - 40, y + rh), fill=(238, 238, 236))
    for x, h in cols:
        d.text((x + 10, y + 10), h, font=font(24, True), fill=INK)
    y += rh
    for kind, task, iss, start, done, st in rows:
        c = KIND[kind]
        word, sc = STATUS[st]
        d.rectangle((40, y, W - 40, y + rh), fill=tuple(255 - (255 - v) // 11 for v in (sc if st == "failed" else c)))
        for (x, _), t, b, col in zip(cols, (kind, task, iss, start, done, word), (True, False, False, False, True, True),
                                     (c, INK, INK, INK, c, sc)):
            d.text((x + 10, y + 10), t, font=font(23, b), fill=col)
        y += rh
    for k, line in enumerate(spec.get("footer", [])):
        d.text((40, y + 18 + 40 * k), line, font=font(24, k == 0), fill=INK if k == 0 else MUTED)
    im.save(sys.argv[2])
    print("wrote", sys.argv[2], im.size)


if __name__ == "__main__":
    main()
