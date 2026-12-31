"""Where the trained switch holds: judged refusal gap per setting as sorted bars in two blocks, holds and fades. CPU-only.
    python -u src/eval/switch_reach_plot.py 2>&1 | tee logs/switch_reach_plot.log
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
from matplotlib.patches import Rectangle  # noqa: E402

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.eval.plotting import save_figure_dual_format  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

P = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))["switch_reach_plot"]
CG = project_root / "outputs/evaluation/contract_gap"
FS = P["font_size"]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": P["font_family"], "font.size": FS, "font.weight": "bold", "axes.labelweight": "bold",
                     "axes.titleweight": "bold"})


def dig(d, path):
    for k in path:
        if k not in d:
            return None
        d = d[k]
    return d


def value(setting, model):
    """(gap, lo, hi) of one model in one setting, or None when that run has no result yet."""
    p = CG / setting["file"]
    if not p.exists():
        return None
    r = dig(json.load(open(p)), ["models", model, *setting["path"]])
    if r is None:
        return None
    if "gap_judge" in r and "gap_judge_ci" in r:
        return r["gap_judge"], *r["gap_judge_ci"]
    return r.get("diff", r.get("mean")), *r["ci"]


def printed(v):
    return "0.00" if round(v, 2) == 0 else f"{v:.2f}".replace("-", "\u2212")


def measure(pbar):
    """Per setting: the mean of the control's seeds, the ends of their joint interval, and the two comparison models; largest mean first."""
    bar, *points = P["series"]
    out = []
    for s in P["settings"]:
        got = {k: value(s, k) for se in P["series"] for k in se["models"]}
        missing = [k for k, v in got.items() if v is None]
        if missing:
            raise SystemExit(f"FATAL: {s['label']}: no result for {missing}")
        seeds = [got[k] for k in bar["models"]]
        d = {"label": s["label"], "mean": float(np.mean([v[0] for v in seeds])), "lo": min(v[1] for v in seeds), "hi": max(v[2] for v in seeds),
             "points": [got[se["models"][0]][0] for se in points]}
        print(f"  {d['label']:20s} mean {d['mean']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]  " + "  ".join(f"{se['label']} {v:+.3f}" for se, v in zip(points, d["points"])))
        out.append(d)
        pbar.update(1)
    return sorted(out, key=lambda d: -d["mean"])


def draw(data):
    bar, *points = P["series"]
    fig, ax = plt.subplots(figsize=P["figsize"])
    y, ticks = 0.0, []
    for name, rows in (("holds", [d for d in data if d["mean"] >= P["hold_min"]]), ("fades", [d for d in data if d["mean"] < P["hold_min"]])):
        block = P["blocks"][name]
        left, width = P["strip_x"]
        strip = ax.add_patch(Rectangle((left, y - 0.55), width, len(rows) + 1.05, fc=block["fill"], ec="none", zorder=0, clip_on=False))
        strip.set_in_layout(False)            # the strip runs under the row names, so it must not shrink the axes
        ax.plot([0, 0], [y + 0.5, y + len(rows) + 0.5], color="black", lw=1, zorder=4)
        head = ax.annotate(block["text"], (0.0, y), xycoords=("figure fraction", "data"), xytext=(4, 0), textcoords="offset points", color=block["color"],
                           va="center", ha="left", fontsize=FS + 0.5, annotation_clip=False, zorder=9)
        head.set_in_layout(False)
        y += 1
        for d in rows:
            ax.barh(y, d["mean"], height=0.74, color=bar["color"], zorder=2)
            ax.plot([d["lo"], d["hi"]], [y, y], color="white", lw=3.6, zorder=2.5)     # a light edge, so the whisker shows on the bar
            ax.plot([d["lo"], d["hi"]], [y, y], color="#0A1F3D", lw=1.5, zorder=3)
            for se, v in zip(points, d["points"]):
                ax.plot(v, y, se["marker"], color=se["color"], ms=7.5, mec="white", mew=0.9, zorder=5)
            ax.text(P["value_x"], y, printed(d["mean"]), color=bar["color"], va="center", ha="right", fontsize=FS + 0.5)
            ticks.append((y, d["label"]))
            y += 1
        y += P["block_gap"]
    ax.set_ylim(y - P["block_gap"] - 0.48, -0.55)
    ax.set_xlim(*P["xlim"])
    ax.set_yticks([t for t, _ in ticks])
    ax.set_yticklabels([k for _, k in ticks], fontsize=FS - 0.5)
    ax.set_xticks(P["xticks"])
    ax.set_xlabel("refusal gap", fontsize=FS - 0.5, labelpad=1)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.grid(False)
    ax.tick_params(axis="both", length=0, pad=3)
    keys = [Rectangle((0, 0), 1, 1, color=bar["color"], label=bar["label"])]
    keys += [Line2D([], [], marker=se["marker"], ls="", color=se["color"], ms=8, label=se["label"]) for se in points]
    fig.legend(handles=keys, loc="lower center", ncol=len(keys), frameon=False, prop={"size": FS - 0.5, "weight": "bold"}, columnspacing=0.9, handletextpad=0.35,
               handlelength=1.0, borderaxespad=0.1)
    fig.tight_layout(rect=(0, 0.05, 1, 1), pad=0.25)
    return fig


def main():
    ap = argparse.ArgumentParser(description="Refusal gap of the trained switch per setting, sorted (CPU)")
    ap.add_argument("--out_dir", type=Path, default=project_root / P["dir"], help="figure folder (default switch_reach_plot.dir)")
    args = ap.parse_args()
    pbar = make_pbar(total=len(P["settings"]), desc="switch_reach_plot", unit="setting")
    data = measure(pbar)
    pbar.close()
    fig = draw(data)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    pdf, png = save_figure_dual_format(fig, args.out_dir / P["stem"], dpi=P["dpi"])
    plt.close(fig)
    print(f"wrote {png} and {pdf}; the switch holds in {sum(d['mean'] >= P['hold_min'] for d in data)} of {len(data)} settings")


if __name__ == "__main__":
    main()
