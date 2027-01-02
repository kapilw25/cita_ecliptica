"""Four knobs of the trained switch (model size, model family, learning rate, number of training contracts): judged refusal gap, one panel each. CPU-only.
    python -u src/eval/knobs_plot.py 2>&1 | tee logs/knobs_plot.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.eval.plotting import save_figure_dual_format  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

P = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))["knobs_plot"]
CG = project_root / "outputs/evaluation/contract_gap"
FS = P["font_size"]
C = P["colors"]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": P["font_family"], "font.size": FS, "font.weight": "bold", "axes.labelweight": "bold",
                     "axes.titleweight": "bold", "axes.spines.top": False, "axes.spines.right": False})
CACHE = {}


def has(file, models):
    if file not in CACHE:
        CACHE[file] = json.load(open(CG / file))["models"]
    return all(m in CACHE[file] for m in models)


def runs(file, models):
    """[(gap, lo, hi)] of the named runs; FATAL when one has no result."""
    has(file, models)
    missing = [m for m in models if m not in CACHE[file]]
    if missing:
        raise SystemExit(f"FATAL: {file} lacks {missing}")
    return [(CACHE[file][m]["gap_judge"], *CACHE[file][m]["gap_judge_ci"]) for m in models]


def joint(vals):
    """Mean of the runs and the lowest and highest end of their intervals."""
    return float(np.mean([v[0] for v in vals])), min(v[1] for v in vals), max(v[2] for v in vals)


def mark(ax, x, vals, color, marker, size=7, what=""):
    m, lo, hi = joint(vals)
    ax.plot([x, x], [lo, hi], color=color, lw=1.3, alpha=0.55, zorder=2)
    ax.plot([x], [m], marker=marker, color=color, ms=size, zorder=4, ls="none")
    print(f"  {what:34s} {m:+.3f} [{lo:+.3f}, {hi:+.3f}]  {len(vals)} run(s)")
    return m


def size_panel(ax, red):
    S = P["size"]
    x = np.arange(len(S["ticks"]))
    names = [t for _, t in S["ticks"]]
    pr = [mark(ax, i, runs(S["file"], [f"{k}_{S['prompted']}"]), C["prompted"], "D", 6, f"size {t} prompted") for i, (k, t) in enumerate(S["ticks"])]
    one = [mark(ax, i, runs(S["file"], [f"{k}_{m}" for m in S["one"]]), C["one"], "s", 6.5, f"size {t} one contract") for i, (k, t) in enumerate(S["ticks"])]
    ax.plot(x, pr, color=C["prompted"], lw=2)
    ax.plot(x, one, color=C["one"], lw=2)
    T, pts = S["two"], []
    for q in T["points"]:
        i = names.index(q["tick"])
        if q["tick"] in T["pending"] and not has(T["file"], q["models"]):
            print(f"  size {q['tick']} two contracts: no result yet" + (", red TODO drawn" if red else ", left out"))
            if red:
                ax.text(i + 0.06, 0.48, "TODO", color=P["todo_color"], fontsize=FS, ha="center", va="center", rotation=90)
            continue
        pts.append((i, mark(ax, i, runs(T["file"], q["models"]), C["two"], "o", 7.5, f"size {q['tick']} two contracts")))
    ax.plot(*zip(*pts), color=C["two"], lw=2)
    ax.set_xticks(x, names)


def family_panel(ax, red):
    F = P["family"]
    for i, b in enumerate(F["bars"]):
        for dx, who in ((-0.2, "one"), (0.2, "two")):
            v = runs(F["file"], b[who])
            m, lo, hi = joint(v)
            ax.bar(i + dx, m, 0.36, color=C[who], zorder=2, lw=0)
            ax.plot([i + dx] * 2, [lo, hi], color=C[who], lw=1.6, zorder=2.5)
            ax.plot([i + dx] * 2, [min(max(lo, 0), m), m], color="white", lw=1.6, zorder=3, solid_capstyle="butt")     # the part inside the bar
            print(f"  family {b['tick'].split()[0]:10s} {who}  {m:+.3f} [{lo:+.3f}, {hi:+.3f}]  seeds {[round(q[0], 2) for q in v]}")
    ax.set_xticks(range(len(F["bars"])), [b["tick"] for b in F["bars"]])


def rate_panel(ax, red):
    pts = P["rate"]["points"]
    ax.plot(range(len(pts)), [mark(ax, i, runs(p["file"], p["two"]), C["two"], "o", 7.5, f"rate {p['tick']} two") for i, p in enumerate(pts)], color=C["two"], lw=2)
    one = [(i, mark(ax, i, runs(p["file"], p["one"]), C["one"], "s", 6.5, f"rate {p['tick']} one")) for i, p in enumerate(pts) if p["one"]]
    ax.plot(*zip(*one), color=C["one"], lw=2)
    ax.set_xticks(range(len(pts)), [p["tick"] for p in pts])


def count_panel(ax, red):
    K = P["count"]
    for ln in K["lines"]:
        ys = [mark(ax, i, runs(ln["file"], m), ln["color"], ln["marker"], 7, f"count {t} {ln['label']}") for i, (t, m) in enumerate(zip(K["ticks"], K["models"]))]
        ax.plot(range(len(ys)), ys, color=ln["color"], ls=ln["style"], lw=2)
        ax.text(*ln["label_at"], ln["label"], color=ln["color"], fontsize=FS - 0.5, ha=ln["ha"])
    ax.set_xticks(range(len(K["ticks"])), K["ticks"])


def draw(out_dir, stem, red, pbar):
    panels = [("size", size_panel), ("family", family_panel), ("rate", rate_panel), ("count", count_panel)]
    fig, axes = plt.subplots(1, len(panels), figsize=P["figsize"], sharey=True)
    for ax, (key, fn) in zip(axes, panels):
        fn(ax, red)
        ax.axhline(0, color="black", lw=0.9, zorder=2.2)
        ax.set_ylim(*P["ylim"])
        ax.set_yticks(P["yticks"])
        ax.grid(False)
        ax.grid(axis="y", ls="--", alpha=0.35)
        ax.tick_params(axis="x", length=0)
        ax.set_axisbelow(True)
        ax.set_title(P[key]["title"], fontsize=FS + 0.5)
        pbar.update(1)
    axes[0].set_ylabel("refusal gap")
    marks = {"two": "o", "one": "s", "prompted": "D"}
    fig.legend([Line2D([], [], color=C[k], marker=m, lw=2, ms=7) for k, m in marks.items()], [P["labels"][k] for k in marks], loc="lower center", ncol=3,
               frameon=False, fontsize=FS, borderaxespad=0.1)
    fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=1.0)
    pdf, png = save_figure_dual_format(fig, out_dir / stem, dpi=P["dpi"])
    plt.close(fig)
    print(f"wrote {png} and {pdf}")


def main():
    ap = argparse.ArgumentParser(description="Four knobs of the trained switch (CPU)")
    ap.add_argument("--out_dir", type=Path, default=project_root / P["dir"], help="figure folder (default knobs_plot.dir)")
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    pbar = make_pbar(total=8, desc="knobs_plot", unit="panel")      # four panels, for the clean draft and for the red one
    for stem, red in ((P["stem"], False), (P["red_stem"], True)):
        draw(args.out_dir, stem, red, pbar)
    pbar.close()


if __name__ == "__main__":
    main()
