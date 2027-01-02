"""Picture of the fresh judge's acceptance odds for the ACL paper, one row per rubric. CPU.
    venv_CITA/bin/python overleaf/official_review/visuals/acceptance_odds/make_odds.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "feedback/output/acl2027/by_claude_2027-01-01/acceptance_odds.json"
BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
SHORT = {"Novelty": "Is it new?", "Practical": "Can people use it?", "Isolation": "Are shortcuts ruled out?", "Metric": "Can we trust the marks?", "Claims": "Do claims match tables?",
         "Generality": "Does it hold widely?", "Benchmark": "Is the test set justified?", "Presentation": "Is the main result easy to find?"}
BASE = (("main", 18.9, BLUE), ("main_or_findings", 36.7, ORANGE))    # ACL 2026, all ARR submissions, from the same file's base_rates


def main():
    d = json.load(open(SRC))
    assert [b["value"][:5] for b in (d["base_rates"][0], d["base_rates"][2])] == [f"{v}%" for _, v, _ in BASE], "base rates moved"
    rows = [(next(v for k, v in SHORT.items() if r["name"].startswith(k)), r) for r in sorted(d["rubrics"], key=lambda r: -r["main_or_findings"]["mid"])]
    rows.append(("Overall, all rubrics", d["overall"]))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})
    fig, ax = plt.subplots(figsize=(11, 7.6))
    for i, (name, r) in enumerate(rows):
        y = -i - (0.35 if name.startswith("Overall") else 0)
        bold = "bold" if name.startswith("Overall") else "normal"
        for k, dy, c in (("main_or_findings", 0.17, ORANGE), ("main", -0.17, BLUE)):
            q = r[k]
            ax.plot([q["lo"], q["hi"]], [y + dy] * 2, color=c, lw=3, alpha=0.35, solid_capstyle="round", zorder=2)
            ax.plot(q["mid"], y + dy, "o", ms=11, color=c, mec="white", mew=1.5, zorder=3)
            ax.text(q["hi"] + 1.3, y + dy, f"{q['mid']}%", va="center", color=INK, fontsize=12.5, weight=bold)
        ax.text(-1.5, y, name, ha="right", va="center", color=INK, weight=bold)
    low, high = -len(rows) - 0.1, 0.55
    for k, v, c in BASE:
        ax.plot([v, v], [low, high], color=c, lw=1.3, ls=(0, (4, 3)), zorder=1)
        ax.text(v, high + 0.08, f"ACL 2026: {v}%", ha="center", va="bottom", color=SOFT, fontsize=11)
    ax.axhline(-len(rows) + 1 + 0.32, color=GRID, lw=1.2)
    ax.set(xlim=(0, 80), ylim=(low, high + 0.5), yticks=[], xticks=range(0, 81, 20))
    ax.set_xticklabels([f"{x}%" for x in range(0, 81, 20)], color=SOFT)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    fig.legend(handles=[plt.Line2D([], [], color=c, marker="o", ms=10, lw=3, label=t) for c, t in ((ORANGE, "Main or Findings"), (BLUE, "Main only"))], loc="upper left", bbox_to_anchor=(0.3, 0.925),
               ncol=2, frameon=False)
    fig.suptitle("Chance to get into ACL 2027, by what reviewers ask", x=0.02, y=0.985, ha="left", fontsize=17, weight="bold", color=INK)
    fig.text(0.02, 0.012, "Estimates of one fresh AI judge, 8 body pages only, before we fixed the errors it found. Dot: best guess. Line: likely range.", color=SOFT, fontsize=11)
    fig.subplots_adjust(left=0.33, right=0.98, top=0.86, bottom=0.085)
    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"acceptance_odds.{ext}", dpi=150)
    print(f"wrote acceptance_odds.png and .pdf: {len(rows)} rows from {SRC.name}")


if __name__ == "__main__":
    main()
