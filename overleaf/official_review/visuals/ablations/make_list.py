"""The list of every ablation as a page with short cells, from ablations.py. CPU.
    python3 -I overleaf/official_review/visuals/ablations/make_list.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ablations import A, BLOCKS, OPEN, check, source

check()
out = [f"# 🔧 All {len(A)} ablations in the 8 pages", "", *([f"- ⏳ {len(OPEN)} more still open: the last numbers, in red."] if OPEN else []), "- 🔴 The number is the red box in the [paper print](paper_ablations_boxed.pdf).",
       "- 🖼️ The same list as one picture: [all ablations](all_ablations.png).", "- 💬 Every reviewer quote is in the print, checked word for word.", ""]
for key, (emoji, title, _, _) in BLOCKS.items():
    out += [f"## {emoji} {title}", "", "| 🔴 No. | 🔧 Ablation | 🧪 What we tried | 👀 What we saw | 📍 Where | 💬 Ours | 💬 Others |", "|---|---|---|---|---|---|---|"]
    for i, (block, icon, name, tried, saw, place, _, quotes) in enumerate(A + OPEN, 1):
        if block == key:
            ours = sum(source(q[0])[0] for q in quotes)
            out.append(f"| {i} | {icon} {name} | {tried.replace('|', ', ')} | {saw} | {place} | {ours} | {len(quotes) - ours} |")
    out.append("")
(HERE / "README.md").write_text("\n".join(out))
print(f"wrote README.md: {len(A)} rows")
