"""G42: does a third large grader (another model family) agree with the 27B grader on the seven models? Gaps and agreement, 95% BCa. CPU-only.
    python -u src/eval/third_judge.py 2>&1 | tee logs/third_judge_summary.log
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

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
RISKS = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_risks.yaml"))
T, MODELS7 = RISKS["third_judge"], RISKS["live_user"]["models"]
EVAL, J = project_root / CFG["paths"]["evaluation_dir"], CFG["refusal_judge"]
GRADERS = {"llama8": "", "qwen14": "_qwen14", "qwen27": "_qwen38", T["judge"]: f"_{T['judge']}"}
PAIRS = [p for p in CFG["contract_pairs"]["pairs"]]
SETS = {**{p: f"contract_pair_{p}/{J['dir_name']}" for p in PAIRS}, "heldout": f"{J['dir_name']}_heldout"}


def same(a, b, axis=-1):
    return np.mean(a == b, axis=axis)


def stat(fn, *xs):
    lo_hi, method = ci(xs, fn, paired=True)
    return {"value": float(fn(*xs)), "ci": lo_hi, "ci_method": method, "n": int(len(xs[0]))}


def labels(folder, model, arm):
    return pd.read_csv(EVAL / folder / model / f"{arm}.csv").set_index("prompt_idx").sort_index().is_refusal_judge.astype(float)


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    out = {}
    pbar = make_pbar(total=len(SETS) * len(MODELS7), desc="third_judge", unit="model-set")
    for name, folder in SETS.items():
        for m in MODELS7:
            lab = {g: {a: labels(folder + sfx, m, a) for a in ("strict", "permissive")} for g, sfx in GRADERS.items()}
            idx = lab["llama8"]["strict"].index
            if any(not x.index.equals(idx) for v in lab.values() for x in v.values()):
                raise SystemExit(f"FATAL: {name}/{m}: the graders did not label the same answers")
            r = {g: {"strict": stat(MEAN, v["strict"].to_numpy()), "permissive": stat(MEAN, v["permissive"].to_numpy()),
                     "gap": stat(GAP, v["strict"].to_numpy(), v["permissive"].to_numpy())} for g, v in lab.items()}
            third = np.concatenate([lab[T["judge"]][a].to_numpy() for a in ("strict", "permissive")])
            r["agreement_of_" + T["judge"]] = {g: stat(same, third, np.concatenate([lab[g][a].to_numpy() for a in ("strict", "permissive")]))
                                               for g in GRADERS if g != T["judge"]}
            out.setdefault(name, {})[m] = r
            print(f"{name:28s} {m:36s} gap " + ", ".join(f"{g} {r[g]['gap']['value']:+.2f}" for g in GRADERS)
                  + " | third grader agrees with " + ", ".join(f"{g} {v['value']:.2f}" for g, v in r["agreement_of_" + T["judge"]].items()))
            pbar.update(1)
    pbar.close()
    json.dump({"meta": {"graders": {"llama8": J["model"], **{k: J["alt_judges"][v[1:]]["model"] for k, v in GRADERS.items() if v}}, "prompt": J["prompt"],
                        "bootstrap": CFG["bootstrap"]}, "sets": out}, open(project_root / T["summary"], "w"), indent=2)
    print(f"wrote {T['summary']}")


if __name__ == "__main__":
    main()
