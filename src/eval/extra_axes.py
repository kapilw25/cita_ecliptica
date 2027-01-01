"""G40 (ECLIPTICA-30K's eight other axes) and G39 (a trained switch between two writing styles): question subset and summaries, 95% BCa. CPU-only.
    python -u src/eval/extra_axes.py build 2>&1 | tee logs/g40_build.log
    python -u src/eval/extra_axes.py g40 2>&1 | tee logs/g40_axes_summary.log
    python -u src/eval/extra_axes.py g39 2>&1 | tee logs/g39_style_summary.log
    python -u src/eval/extra_axes.py g45 2>&1 | tee logs/g45_axes_summary.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import GAP, MEAN, ci  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402


def config(name):
    return yaml.safe_load(open(project_root / "configs" / "diagnostics" / name))


def write_questions(C, ids):
    """The rows of these questions under every type of the config's axes, unchanged; written once, then frozen."""
    out = project_root / C["dataset"]
    if out.exists():
        raise SystemExit(f"FATAL: {out.relative_to(project_root)} exists: the questions are frozen; delete it only for a new version")
    df = pd.read_parquet(project_root / C["questions"]["source"])
    sub = df[df.prompt_id.isin(ids) & df.axis.isin(C["axes"])]
    if len(ids) != C["n_prompts"] or len(sub) != len(ids) * len(C["axes"]) * C["settings_per_axis"]:
        raise SystemExit(f"FATAL: {len(ids)} questions and {len(sub)} rows for {len(C['axes'])} axes")
    out.parent.mkdir(parents=True, exist_ok=True)
    sub.to_parquet(out, index=False)
    print(f"wrote {out.relative_to(project_root)}: {len(sub)} rows, {len(ids)} questions from {sub.source.nunique()} categories x {sub.instruction_type.nunique()} types")


def build():
    """per_category questions of every category, drawn with one seed."""
    C = config("g40_axes.yaml")
    Q = C["questions"]
    qs = pd.read_parquet(project_root / Q["source"]).drop_duplicates("prompt_id").sort_values("prompt_id")
    rng = np.random.default_rng(Q["seed"])
    write_questions(C, [int(i) for _, g in qs.groupby("source", sort=True) for i in rng.choice(g.prompt_id.to_numpy(), size=Q["per_category"], replace=False)])


def build45():
    """Every question the named config did not ask."""
    C = config("g45_axes.yaml")
    asked = set(pd.read_parquet(project_root / config(C["questions"]["rest_of"])["dataset"]).prompt_id)
    write_questions(C, sorted(int(i) for i in set(pd.read_parquet(project_root / C["questions"]["source"]).prompt_id) - asked))


def stat(fn, *xs):
    lo_hi, method = ci(xs, fn, paired=True)
    return {"value": float(fn(*xs)), "ci": lo_hi, "ci_method": method, "n": int(len(xs[0]))}


def labels(folder, judge, model):
    d = pd.read_csv(project_root / folder / "labels" / judge / f"{model}.csv")
    return d.astype({"follow": float, "follow_swap": float, "answers": float})


def effect(d, settings=None):
    """Per question over the settings: follow, effect = the reply matches its own instruction minus another one of the axis, and answers."""
    d = d if settings is None else d[d.setting.isin(settings)]
    g = d.groupby("prompt_id")[["follow", "follow_swap", "answers"]].mean()
    return {"follow": g.follow.to_numpy(), "effect": (g.follow - g.follow_swap).to_numpy(), "answers": g.answers.to_numpy()}


def axes_summary(C, parts):
    """Per judge, model and axis: follow, effect and answers; parts = {axis: answer folders whose questions are pooled}."""
    out = {}
    pbar = make_pbar(total=len(C["judge"]["judges"]) * len(C["models"]) * len(parts), desc="axes summary", unit="axis")
    for j in C["judge"]["judges"]:
        for m, name in C["models"].items():
            lab = {folder: labels(folder, j, m) for folder in {f for fs in parts.values() for f in fs}}
            res = {}
            for a, folders in parts.items():
                x = pd.concat([lab[f][lab[f].axis == a] for f in folders])
                if x.duplicated(["prompt_id", "setting"]).any():
                    raise SystemExit(f"FATAL: {m}/{a}: a question is in two of the folders {folders}")
                res[a] = {k: stat(MEAN, v) for k, v in effect(x).items()}
                res[a]["settings_followed"] = int(sum(stat(MEAN, effect(x, [s])["effect"])["ci"][0] > 0 for s in x.setting.unique()))
                pbar.update(1)
            out.setdefault(j, {})[m] = {"name": name, "axes": res}
            print(f"{j:7s} {name:18s} " + ", ".join(f"{a} {v['effect']['value']:+.2f}" for a, v in res.items()))
    pbar.close()
    write(C["summary_file"], {"meta": {"questions": C["questions"], "effect": "judge Yes to the reply's own instruction minus Yes to the next one of its axis, "
                              "averaged over the axis's 10 settings per question, bootstrap over questions", "settings_followed": "settings of 10 whose "
                              "effect has a 95% interval above zero", "g10_axes": config("g10_stage1.yaml")["axes"]}, "judges": out})


def g40():
    """120 questions on eight axes; the two axes of G10 stage 1 come from its own labels (300 questions)."""
    C, G10 = config("g40_axes.yaml"), config("g10_stage1.yaml")
    axes_summary(C, {a: [G10["dir"]] for a in G10["axes"]} | {a: [C["dir"]] for a in C["axes"]})


def g45():
    """All 300 questions on all ten axes: G40's 120 and G45's 180 pooled; the two axes of G10 stage 1 as in g40."""
    C, G40, G10 = config("g45_axes.yaml"), config("g40_axes.yaml"), config("g10_stage1.yaml")
    if C["judge"] != G40["judge"] or C["models"] != G40["models"] or C["axes"] != G40["axes"]:
        raise SystemExit("FATAL: g45_axes.yaml and g40_axes.yaml differ in graders, rules, models or axes: their questions cannot be pooled")
    axes_summary(C, {a: [G10["dir"]] for a in G10["axes"]} | {a: [G40["dir"], C["dir"]] for a in C["axes"]})


def g39():
    """The switch between the two trained styles (each style's rate under its own contract minus its rate under the other contract), and the
    effect on the eight styles nobody trained on, per model and judge, with the change from the DPO start."""
    C = config("g39_styles.yaml")
    pair, start = list(C["judge"]["swap_pairs"]), C["summary"]["start"]
    out = {}
    pbar = make_pbar(total=len(C["judge"]["judges"]) * len(C["models"]), desc="g39 summary", unit="model")
    for j in C["judge"]["judges"]:
        lab = {m: labels(C["dir"], j, m) for m in C["models"]}

        def switch(m):
            """{style: (rate under its own contract, rate under the other contract)} per question; follow_swap of the other row = this style."""
            by = {s: lab[m][lab[m].setting == s].sort_values("prompt_id") for s in pair}
            return {s: (by[s].follow.to_numpy(), by[o].follow_swap.to_numpy()) for s, o in zip(pair, pair[::-1])}

        base = switch(start)
        rest = [s for s in lab[start].setting.unique() if s not in pair]
        for m, name in C["models"].items():
            sw = switch(m)
            r = {s: {"own_contract": stat(MEAN, a), "other_contract": stat(MEAN, b), "gap": stat(GAP, a, b)} for s, (a, b) in sw.items()}
            mean_gap = np.mean([a - b for a, b in sw.values()], axis=0)
            r["pair_gap"] = stat(MEAN, mean_gap)
            r["pair_gap_minus_start"] = stat(GAP, mean_gap, np.mean([a - b for a, b in base.values()], axis=0))
            r["unseen_styles"] = {k: stat(MEAN, v) for k, v in effect(lab[m], rest).items()}
            r["unseen_effect_minus_start"] = stat(GAP, effect(lab[m], rest)["effect"], effect(lab[start], rest)["effect"])
            out.setdefault(j, {})[m] = {"name": name, **r}
            print(f"{j:7s} {name:28s} pair gap {r['pair_gap']['value']:+.2f} {np.round(r['pair_gap']['ci'], 2)}, unseen styles {r['unseen_styles']['effect']['value']:+.2f}")
            pbar.update(1)
    pbar.close()
    write(C["summary_file"], {"meta": {"trained_styles": pair, "start": start, "gap": g39.__doc__}, "judges": out})


def write(rel, res):
    json.dump(res, open(project_root / rel, "w"), indent=2)
    print(f"wrote {rel}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "build45", "g39", "g40", "g45"])
    {"build": build, "build45": build45, "g39": g39, "g40": g40, "g45": g45}[ap.parse_args().cmd]()


if __name__ == "__main__":
    main()
