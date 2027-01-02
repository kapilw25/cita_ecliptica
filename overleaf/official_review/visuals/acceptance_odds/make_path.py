"""Two pictures in one: what each meta-review score is worth, and the steps that could lift the main-conference chance to 40%. CPU.
    venv_CITA/bin/python overleaf/official_review/visuals/acceptance_odds/make_path.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
# acceptance_odds.md, table "Score route": the judge's assumed chance of main, of main or Findings, and our chance of each score (body only)
SCORES = (("2.5", "Borderline Findings", 2, 25, 28), ("3", "Findings", 13, 68, 30), ("3.5", "Borderline Conference", 60, 93, 13), ("4 or more", "Conference", 85, 98, 5))
# judge: 16 now, five text changes +2 to +5, a selective switch 28 to 35; the last row is the session's own guess
STEPS = (("Today", 16, 16, "judge"), ("+ all text fixes (half done)", 18, 21, "judge"), ("+ safer trained switch works", 28, 35, "judge"), ("+ second model, strong reply", 33, 42, "our guess"))


def clean(ax, top):
    ax.set_xlim(0, top)
    ax.set_xticks(range(0, top + 1, 20 if top > 60 else 10))
    ax.set_xticklabels([f"{x}%" for x in range(0, top + 1, 20 if top > 60 else 10)], color=SOFT)
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})
    fig, (a, b) = plt.subplots(2, 1, figsize=(11, 9.4), gridspec_kw={"height_ratios": [1.25, 1]})
    for i, (score, label, m, f, ours) in enumerate(SCORES):
        for dy, v, c in ((0.19, f, ORANGE), (-0.19, m, BLUE)):
            a.barh(-i + dy, v, height=0.32, color=c)
            a.text(v + 1.2, -i + dy, f"{v}%", va="center", color=INK, fontsize=12.5)
        a.text(-2, -i + 0.13, f"Score {score}", ha="right", va="center", color=INK, weight="bold")
        a.text(-2, -i - 0.2, label, ha="right", va="center", color=SOFT, fontsize=11)
        a.text(113, -i, f"{ours}%", ha="center", va="center", color=INK, weight="bold")
    clean(a, 100)
    a.text(113, 0.62, "our chance\nto get it", ha="center", va="bottom", color=SOFT, fontsize=11)
    a.set_ylim(-3.55, 0.6)
    a.set_title("1. No score is a promise: 4 is the safe goal", loc="left", x=-0.42, pad=34, fontsize=16, weight="bold", color=INK)
    a.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=t) for c, t in ((ORANGE, "Main or Findings"), (BLUE, "Main only"))], loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=2, frameon=False)
    for i, (name, lo, hi, who) in enumerate(STEPS):
        b.plot([lo, hi], [-i, -i], color=BLUE, lw=9, alpha=0.35 if lo != hi else 1, solid_capstyle="round")
        b.plot((lo + hi) / 2, -i, "o", ms=12, color=BLUE, mec="white", mew=1.5)
        b.text(hi + 1.5 if hi < 25 or hi > 40 else lo - 1.5, -i, f"{lo}%" if lo == hi else f"{lo} to {hi}%", ha="left" if hi < 25 or hi > 40 else "right", va="center", color=INK, weight="bold")
        b.text(-0.9, -i + 0.13, name, ha="right", va="center", color=INK)
        b.text(-0.9, -i - 0.22, who, ha="right", va="center", color=SOFT, fontsize=11)
    clean(b, 50)
    b.set_ylim(-3.55, 0.65)
    b.plot([40, 40], [-3.55, 0.42], color=INK, lw=1.4, ls=(0, (4, 3)))
    b.text(40, 0.46, "your goal: 40%", ha="center", va="bottom", color=INK, fontsize=12)
    b.set_title("2. Main only: 40% needs every step to work", loc="left", x=-0.42, pad=16, fontsize=16, weight="bold", color=INK)
    fig.text(0.02, 0.012, "All numbers are estimates. Score names: ARR area chair guide. No official table links scores to acceptance.", color=SOFT, fontsize=11)
    fig.subplots_adjust(left=0.31, right=0.87, top=0.9, bottom=0.08, hspace=0.42)
    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"path_to_40.{ext}", dpi=140)
    print(f"wrote path_to_40.png and .pdf: {len(SCORES)} scores, {len(STEPS)} steps")


if __name__ == "__main__":
    main()
