"""Qwen3 size curve: Llama-judge refusal gap of the chain retrained on Qwen3 0.6B/4B/8B/14B, per model, 95% BCa whiskers. CPU-only.
    python -u src/eval/qwen3_scale_plot.py 2>&1 | tee logs/qwen3_scale_plot.log
"""

import argparse
import json
import re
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

P = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))["qwen3_scale_plot"]
CG = project_root / "outputs/evaluation/contract_gap"
FS = P["font_size"]
plt.rcParams.update({"font.size": FS, "font.weight": "bold", "axes.labelweight": "bold", "axes.titleweight": "bold"})  # rule 7


def versioned(out_dir: Path, stem: str) -> str:
    """v<i>_<stem>: the stem's existing number (a regeneration keeps it), else the next free number in the folder (rule 11)."""
    nums = {}
    for p in out_dir.glob("v*_*"):
        m = re.match(r"v(\d+)_(.+)$", p.stem)
        if m:
            nums.setdefault(m.group(2), set()).add(int(m.group(1)))
    if stem in nums:
        if len(nums[stem]) != 1:
            raise SystemExit(f"FATAL: {out_dir} holds {stem} under several numbers {sorted(nums[stem])}")
        return f"v{nums[stem].pop()}_{stem}"
    return f"v{max((n for s in nums.values() for n in s), default=0) + 1}_{stem}"


def load() -> dict:
    """{series suffix: [(gap, lo, hi) per size]} from refusal_judge.json; FATAL if any Qwen3 model is missing."""
    models = json.load(open(CG / "refusal_judge.json"))["models"]
    keys = [f"Q3_{tag}_{suffix}" for tag, _ in P["sizes"] for suffix, *_ in P["series"]]
    missing = [k for k in keys if k not in models]
    if missing:
        raise SystemExit(f"FATAL: refusal_judge.json lacks {missing}")
    return {suffix: [(models[f"Q3_{tag}_{suffix}"]["gap_judge"], *models[f"Q3_{tag}_{suffix}"]["gap_judge_ci"]) for tag, _ in P["sizes"]]
            for suffix, *_ in P["series"]}


def main():
    ap = argparse.ArgumentParser(description="Qwen3 size curve of the refusal gap (CPU)")
    ap.add_argument("--out_dir", type=Path, default=project_root / P["dir"], help="figure folder (default qwen3_scale_plot.dir)")
    args = ap.parse_args()
    data = load()
    x = np.arange(len(P["sizes"]))
    n = len(P["series"])
    fig, ax = plt.subplots(figsize=P["figsize"])
    pbar = make_pbar(total=n, desc="qwen3_scale_plot", unit="series")
    for i, (suffix, label, color, style) in enumerate(P["series"]):
        xs = x + (i - (n - 1) / 2) * P["dodge"]
        v = np.array([d[0] for d in data[suffix]])
        lo = np.array([d[1] for d in data[suffix]])
        hi = np.array([d[2] for d in data[suffix]])
        ax.plot(xs, v, color=color, linestyle=style, linewidth=2.2, marker="o", markersize=6, label=label, zorder=3)
        err = ax.errorbar(xs, v, yerr=[v - lo, hi - v], fmt="none", ecolor=color, elinewidth=1.4, capsize=3, zorder=2)
        for artist in (*err[1], *err[2]):
            artist.set_alpha(P["ci_alpha"])
        print(f"  {label:18s} " + "  ".join(f"{s}: {a:+.3f} [{b:+.3f}, {c:+.3f}]" for (_, s), (a, b, c) in zip(P["sizes"], data[suffix])))
        pbar.update(1)
    pbar.close()
    ax.axhline(0, color="black", linewidth=0.9, zorder=1)
    ax.set_xticks(x)
    ax.set_xticklabels([s for _, s in P["sizes"]], fontsize=FS - 1)
    ax.set_xlabel("Qwen3 base model size", fontsize=FS - 1)
    ax.set_ylabel("judge refusal gap\n(strict minus permissive)", fontsize=FS - 1)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, prop={"size": FS - 2, "weight": "bold"})  # rule 3
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    pdf, png = save_figure_dual_format(fig, args.out_dir / versioned(args.out_dir, P["stem"]), dpi=P["dpi"])
    plt.close(fig)
    print(f"wrote {png} and {pdf}")


if __name__ == "__main__":
    main()
