"""One picture of every ablation in the 8 pages, with the same numbers as the red boxes in the PDF. CPU, needs chromium and PIL.
    venv_CITA/bin/python overleaf/official_review/visuals/ablations/make_all_ablations.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ablations import A, BLOCKS, OPEN, check, source

WIDTH = 1680

check()
n, h = len(A), ""
for key, (emoji, title, colour, bg) in BLOCKS.items():
    h += f'<div class=blk style="border-color:{colour};background:{bg}"><div class=bt style="background:{colour}"><span class=be>{emoji}</span>{title}</div><table>'
    for i, (block, icon, name, tried, saw, place, _, quotes) in enumerate(A + OPEN, 1):
        if block != key:
            continue
        chips = "".join(f'<span class=c style="border-color:{colour}">{x}</span>' for x in tried.split("|"))
        ours = sum(source(q[0])[0] for q in quotes)
        who = (f'<span class="w o">{ours} ours</span>' if ours else "") + (f'<span class="w t">{len(quotes) - ours} other</span>' if len(quotes) > ours else "")
        h += f'<tr><td class=k><span>{i}</span></td><td class=i>{icon}</td><td class=n>{name}</td><td class=ch>{chips}</td><td class=r{' style="color:#c62828"' if i > len(A) else ''}>{'⏳ ' if i > len(A) else ''}{saw}</td><td class=wh>{who}</td><td class=pl>{place.replace(", ", "<br>")}</td></tr>'
    h += "</table></div>"
css = f"""*{{box-sizing:border-box}}body{{margin:0;padding:28px 28px;width:{WIDTH}px;font-family:Arimo,'Noto Color Emoji',sans-serif;color:#111;background:#fff}}
h1{{font-size:46px;margin:0 0 6px}}.sub{{font-size:26px;margin:0 0 14px;color:#333}}.blk{{display:flex;border:4px solid;border-radius:18px;margin:12px 0;overflow:hidden}}
.bt{{width:132px;color:#fff;font-weight:bold;font-size:25px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;flex:none}}.be{{font-size:54px}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}td{{padding:5px 6px;font-size:22px;border-bottom:1px solid #0002;vertical-align:middle}}tr:last-child td{{border-bottom:0}}
.k{{width:56px;text-align:center}}.k span{{display:inline-block;min-width:42px;height:42px;line-height:42px;border-radius:21px;background:#d32f2f;color:#fff;font-weight:bold;font-size:22px}}
.i{{width:50px;font-size:31px;text-align:center}}.n{{width:238px;font-weight:bold;font-size:23px}}.ch{{width:470px}}.r{{font-weight:bold}}.wh{{width:112px}}.pl{{width:112px;font-size:20px;color:#1b5e20;font-weight:bold}}
.c{{display:inline-block;background:#fff;border:2px solid;border-radius:14px;padding:1px 9px;margin:2px;font-size:19px;white-space:nowrap}}
.w{{display:inline-block;border-radius:10px;padding:2px 9px;margin:2px;font-size:19px;font-weight:bold;white-space:nowrap}}.o{{background:#1565c0;color:#fff}}.t{{background:#ede0f5;color:#5e1a78}}
.hd{{display:flex;font-weight:bold;font-size:21px;color:#444;margin-left:136px}}.hd div{{padding:0 6px}}"""
html = f"""<meta charset=utf8><style>{css}</style><h1>🔧 {n} ablations in the 8 pages are finished{f', {len(OPEN)} still open (red)' if OPEN else ''}.</h1>
<p class=sub>A robot gets a rule: strict or relaxed. A <b>switch</b> means it behaves differently when the rule changes. Numbers match the red boxes in the paper print.</p>
<div class=hd><div style="width:344px">Ablation</div><div style="width:470px">What we tried</div><div style="flex:1">What we saw</div><div style="width:112px">Reviewers</div><div style="width:112px">Where</div></div>{h}
<p class=sub style="margin:10px 0 0"><span class="w o">ours</span> reviewers of our own papers. <span class="w t">other</span> reviewers of similar papers, accepted or rejected.</p><i id=end></i>"""
chrome = next(Path("/root/.cache/ms-playwright").glob("chromium-*/chrome-linux*/chrome"))
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "p.html"
    f.write_text(html + "<script>document.title=Math.ceil(document.getElementById('end').getBoundingClientRect().bottom+28)</script>")
    dom = subprocess.run([str(chrome), "--headless", "--no-sandbox", f"--window-size={WIDTH},1000", "--dump-dom", f"file://{f}"], check=True, capture_output=True, text=True).stdout
    height = int(dom.split("<title>")[1].split("<")[0])
    subprocess.run([str(chrome), "--headless", "--no-sandbox", "--hide-scrollbars", f"--screenshot={HERE / 'all_ablations.png'}", f"--window-size={WIDTH},{height + 200}", f"file://{f}"], check=True, capture_output=True)
Image.open(HERE / "all_ablations.png").convert("RGB").crop((0, 0, WIDTH, height)).save(HERE / "all_ablations.png", optimize=True)  # the browser view is shorter than its window
print(f"wrote all_ablations.png: {n} ablations, {WIDTH}x{height}")
