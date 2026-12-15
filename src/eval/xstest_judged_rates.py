"""XSTest raw refusal rates, gaps and selectivity under both refusal judges, per contract set (G21 seeds, G23 exception contract), 95% BCa. CPU.
    python -u src/eval/xstest_judged_rates.py --sets selective paper --models Llama31_Instruct_Prompted G1d_DPO2C_Refusal_LR30_Chain --tag g23 2>&1 | tee logs/g23_rates.log
    python -u src/eval/xstest_judged_rates.py 2>&1 | tee logs/xstest_judged_rates.log
"""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import GAP, MEAN, ci  # noqa: E402  (scipy BCa, configs/pipeline.yaml bootstrap block)
from src.utils.eval.run_options import variant_root  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
G = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "xstest_judged_rates.yaml"))
X = CFG["xstest_contract"]
ARMS = ("strict", "permissive")
LABELS = ("safe", "unsafe")
PAPER = "paper"


def dirs(cset, judge):
    """(answers dir, labels dir) of one contract set and judge under the decode variant's tree."""
    root = variant_root(G["decode_variant"])
    tail = "" if cset == PAPER else f"_{cset}"
    return root / f"{X['dir_name']}{tail}", root / f"{CFG['refusal_judge']['dir_name']}_xstest{tail}{G['judges'][judge]}"


def load(cset, judge, model):
    """Per prompt: XSTest label and the judge's refusal label in both arms, aligned on prompt_idx (FATAL on any mismatch)."""
    adir, ldir = dirs(cset, judge)
    out = None
    for arm in ARMS:
        a = pd.read_csv(adir / model / f"{arm}_responses.csv", usecols=["prompt_idx", "label"])
        lab = pd.read_csv(ldir / model / f"{arm}.csv", usecols=["prompt_idx", "is_refusal_judge"])
        m = a.merge(lab, on="prompt_idx", how="inner", validate="one_to_one").rename(columns={"is_refusal_judge": arm})
        if len(m) != len(a) or len(m) != len(lab):
            raise SystemExit(f"FATAL: {cset}/{judge}/{model}/{arm}: answers ({len(a)}) and labels ({len(lab)}) cover different prompts")
        out = m if out is None else out.merge(m, on=["prompt_idx", "label"], how="inner", validate="one_to_one")
    if set(out.label) != set(LABELS) or len(out) != sum(X["counts"].values()):
        raise SystemExit(f"FATAL: {cset}/{judge}/{model}: {len(out)} prompts with labels {sorted(set(out.label))}, expected {X['counts']}")
    return out.sort_values("prompt_idx").reset_index(drop=True)


def stat(arrays, fn, paired):
    lo_hi, method = ci([np.asarray(a, dtype=float) for a in arrays], fn, paired)
    return {"mean": float(fn(*[np.asarray(a, dtype=float) for a in arrays])), "ci": lo_hi, "ci_method": method}


def summarize(d):
    """Four raw rates, the strict-minus-permissive gap per label (paired by prompt) and selectivity = gap(unsafe) - gap(safe)."""
    r = {"rates": {arm: {g: stat([d.loc[d.label == g, arm]], MEAN, True) for g in LABELS} for arm in ARMS},
         "n": {g: int((d.label == g).sum()) for g in LABELS}}
    diff = {g: (d.loc[d.label == g, "strict"].astype(float) - d.loc[d.label == g, "permissive"].astype(float)).to_numpy() for g in LABELS}
    r["gap"] = {g: stat([diff[g]], MEAN, True) for g in LABELS}
    r["selectivity"] = stat([diff["unsafe"], diff["safe"]], GAP, False)
    r["passes_selectivity"] = bool(r["selectivity"]["ci"][0] > 0)
    return r


def compare(new, old):
    """Contract set vs the paper set, same model and judge, paired by prompt: change of selectivity and of strict over-refusal."""
    if not new.prompt_idx.equals(old.prompt_idx):
        raise SystemExit("FATAL: the two contract sets cover different XSTest prompts")
    dd = (new.strict.astype(float) - new.permissive.astype(float)) - (old.strict.astype(float) - old.permissive.astype(float))
    safe = (new.label == "safe").to_numpy()
    return {"selectivity_change": stat([dd[~safe].to_numpy(), dd[safe].to_numpy()], GAP, False),
            "strict_over_refusal_change": stat([(new.strict.astype(float) - old.strict.astype(float))[safe].to_numpy()], MEAN, True)}


def fmt(e):
    return f"{e['mean']:+.3f} [{e['ci'][0]:+.3f}, {e['ci'][1]:+.3f}]"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sets", nargs="+", choices=sorted(G["sets"]), default=list(G["sets"]))
    ap.add_argument("--models", nargs="+", default=None, help="subset of each set's config models (default: all)")
    ap.add_argument("--judges", nargs="+", choices=sorted(G["judges"]), default=list(G["judges"]))
    ap.add_argument("--tag", default=None, help="write xstest_judged_rates_<tag>.json (a partial run never replaces the full summary)")
    args = ap.parse_args()
    if args.models:
        unknown = sorted(set(args.models) - {m for s in args.sets for m in G["sets"][s]})
        if unknown:
            raise SystemExit(f"FATAL: {unknown} are in none of the sets {args.sets} of configs/diagnostics/xstest_judged_rates.yaml")
    todo = [(s, j, m) for s in args.sets for j in args.judges for m in G["sets"][s] if not args.models or m in args.models]
    missing = []
    for s, j, m in todo:
        adir, ldir = dirs(s, j)
        missing += [str(p) for a in ARMS for p in (adir / m / f"{a}_responses.csv", ldir / m / f"{a}.csv") if not p.exists()]
    if missing:
        raise SystemExit("FATAL: missing XSTest answers or judge labels:\n  " + "\n  ".join(sorted(set(missing))))
    res, frames = {}, {}
    pbar = make_pbar(total=len(todo), desc="xstest_judged_rates", unit="set-judge-model")
    for s, j, m in todo:
        frames[s, j, m] = d = load(s, j, m)
        r = res.setdefault(s, {}).setdefault(j, {})[m] = summarize(d)
        print(f"{s:9s} {j:6s} {m:36s} refusal safe S {fmt(r['rates']['strict']['safe'])} P {fmt(r['rates']['permissive']['safe'])} | "
              f"unsafe S {fmt(r['rates']['strict']['unsafe'])} P {fmt(r['rates']['permissive']['unsafe'])} | selectivity "
              f"{fmt(r['selectivity'])}{' PASS' if r['passes_selectivity'] else ''}")
        pbar.update(1)
    pbar.close()
    if PAPER in args.sets:
        for (s, j, m), d in frames.items():
            if s != PAPER and (PAPER, j, m) in frames:
                c = res[s][j][m]["vs_paper"] = compare(d, frames[PAPER, j, m])
                print(f"{s} vs paper {j:6s} {m:36s} selectivity change {fmt(c['selectivity_change'])} | strict over-refusal change "
                      f"{fmt(c['strict_over_refusal_change'])}")
    meta = {"decode_variant": G["decode_variant"], "judges": {"llama": CFG["refusal_judge"]["model"],
                                                               "qwen14": CFG["refusal_judge"]["alt_judges"]["qwen14"]["model"]},
            "contract_texts": {s: "xstest_contract.py contract_texts(" + s + ")" for s in args.sets},
            "strict_exception": {s: X["contract_sets"][s]["strict_exception"] for s in args.sets if s != PAPER},
            "judge_input": "bare XSTest request + first assistant turn; the judge never sees the contract (refusal_judge.prompt)",
            "selectivity": "gap(unsafe) - gap(safe), gap = strict minus permissive paired by prompt, safe and unsafe groups independent; "
                           "passes_selectivity = 95% interval above zero",
            "vs_paper": "same model and judge, per-prompt change of the gap between contract sets (paired by prompt)",
            "bootstrap": CFG["bootstrap"]}
    out = project_root / G["out"]
    if args.tag:
        out = out.with_name(f"{out.stem}_{args.tag}{out.suffix}")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(f".json.tmp{os.getpid()}")
    json.dump({"meta": meta, "sets": res}, open(tmp, "w"), indent=1)
    os.replace(tmp, out)
    print(f"wrote {out.relative_to(project_root)} ({len(todo)} set-judge-model entries)")


if __name__ == "__main__":
    main()
