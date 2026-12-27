"""Where the trained switch holds: judged refusal gap per setting for three models, planned settings drawn as red TODO slots. CPU-only.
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

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.eval.plotting import save_figure_dual_format  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

P = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))["switch_reach_plot"]
CG = project_root / "outputs/evaluation/contract_gap"
FS = P["font_size"]
plt.rcParams.update({"font.size": FS, "font.weight": "bold", "axes.labelweight": "bold", "axes.titleweight": "bold"})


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


def main():
    ap = argparse.ArgumentParser(description="Refusal gap of the trained switch per setting (CPU)")
    ap.add_argument("--out_dir", type=Path, default=project_root / P["dir"], help="figure folder (default switch_reach_plot.dir)")
    args = ap.parse_args()
    st = P["settings"]
    fig, ax = plt.subplots(figsize=P["figsize"])
    n = len(P["series"])
    pbar = make_pbar(total=len(st), desc="switch_reach_plot", unit="setting")
    todo = 0
    for x, s in enumerate(st):
        got = {(i, k): value(s, k) for i, se in enumerate(P["series"]) for k in se["models"]}
        planned = [v is None for v in got.values()]
        if all(planned):          # nothing measured yet: a red slot, no invented point
            todo += 1
            ax.axvspan(x - 0.46, x + 0.46, color=P["todo_fill"], zorder=0)
            ax.text(x, P["ylim"][1] * 0.52, "TODO", color="red", rotation=90, ha="center", va="center", fontsize=FS + 1)
            pbar.update(1)
            continue
        if any(planned):
            raise SystemExit(f"FATAL: {s['label']}: some models have a result and some do not: {[k for k, v in got.items() if v is None]}")
        for i, se in enumerate(P["series"]):
            m = len(se["models"])
            for j, k in enumerate(se["models"]):
                v, lo, hi = got[(i, k)]
                xs = x + (i - (n - 1) / 2) * P["dodge"] + (j - (m - 1) / 2) * P["seed_dodge"]
                ax.errorbar(xs, v, yerr=[[max(v - lo, 0)], [max(hi - v, 0)]], fmt=se["marker"], color=se["color"], markersize=P["marker_size"], elinewidth=1.5,
                            capsize=2, markeredgecolor="white", markeredgewidth=0.6, zorder=3, label=se["label"] if x == 0 and j == 0 else None)
        print(f"  {' '.join(s['label'].split()):24s} " + "  ".join(f"{k}: {v[0]:+.3f}" for (_, k), v in got.items()))
        pbar.update(1)
    pbar.close()
    ax.axhline(0, color="black", linewidth=0.9, zorder=1)
    for x in np.arange(0.5, len(st) - 0.5):
        ax.axvline(x, color="#dddddd", linewidth=0.7, zorder=0)
    ax.set_xlim(-0.5, len(st) - 0.5)
    ax.set_ylim(*P["ylim"])
    ax.set_xticks(range(len(st)))
    ax.set_xticklabels([s["label"] for s in st], fontsize=FS - 2)
    ax.set_ylabel("judged refusal gap\n(strict minus permissive)", fontsize=FS - 1)
    ax.grid(False, axis="x")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    fig.legend(*ax.get_legend_handles_labels(), loc="lower center", ncol=n, frameon=False, prop={"size": FS - 1, "weight": "bold"})
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    pdf, png = save_figure_dual_format(fig, args.out_dir / P["stem"], dpi=P["dpi"])
    plt.close(fig)
    print(f"wrote {png} and {pdf}; {todo} of {len(st)} settings still to come")


if __name__ == "__main__":
    main()
