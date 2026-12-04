"""Refusal-gap change of each one-contract training step (end minus start, paired over prompts), seed spread and KL-anchor sweep, by
LLM judge and first-turn phrase, 95% BCa; reproduces contract_gap/judge_vs_start.json exactly or stops. CPU.
    python -u src/eval/judge_steps.py 2>&1 | tee logs/judge_steps.log
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from tqdm import tqdm

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import MEAN, ci  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs/pipeline.yaml"))
C = CFG["judge_steps"]
LAB = project_root / CFG["paths"]["evaluation_dir"] / CFG["refusal_judge"]["dir_name"]
ARMS = ("strict", "permissive")
COLS = {"judge": "is_refusal_judge", "phrase_first_turn": "is_refusal_heuristic_first_turn"}


def gaps(key):
    """Per-prompt strict-minus-permissive refusal (one column per instrument), indexed by prompt_idx."""
    s, p = (pd.read_csv(LAB / key / f"{a}.csv").sort_values("prompt_idx").reset_index(drop=True) for a in ARMS)
    if not s.prompt_idx.equals(p.prompt_idx):
        raise RuntimeError(f"{key}: strict and permissive labels differ in prompt_idx")
    return pd.DataFrame({k: s[c].astype(float).to_numpy() - p[c].astype(float).to_numpy() for k, c in COLS.items()},
                        index=s.prompt_idx.to_numpy())


def level(d):
    lo_hi, _ = ci((d,), MEAN, paired=False)
    return float(d.mean()), lo_hi


def step(start, end):
    a, b = gaps(start), gaps(end)
    if not a.index.equals(b.index):
        raise RuntimeError(f"{start} and {end} were labelled on different prompts")
    out = {"end": end, "start": start}
    for k in COLS:
        sg, sci = level(a[k].to_numpy())
        eg, eci = level(b[k].to_numpy())
        dlt, (dci, method) = b[k].to_numpy() - a[k].to_numpy(), ci(((b[k] - a[k]).to_numpy(),), MEAN, paired=False)
        out[k] = {"start_gap": sg, "start_ci": sci, "end_gap": eg, "end_ci": eci, "end_minus_start": float(dlt.mean()), "ci": dci,
                  "ci_method": method, "n": int(len(dlt))}
    return out


def check_reference(steps):
    """Every step also in the hand-built judge_vs_start.json must come out identical (same labels, same bootstrap)."""
    ref = json.load(open(project_root / C["reference"]))["steps"]
    shared = [n for n in ref if n in steps]
    if len(shared) != len(ref):
        raise RuntimeError(f"steps of {C['reference']} missing from judge_steps.steps: {sorted(set(ref) - set(shared))}")
    for n in shared:
        for k in COLS:
            for f in ("start_gap", "end_gap", "end_minus_start", "start_ci", "end_ci", "ci"):
                if not np.allclose(steps[n][k][f], ref[n][k][f], rtol=0, atol=1e-12):
                    raise RuntimeError(f"{n} {k} {f}: {steps[n][k][f]} here vs {ref[n][k][f]} in {C['reference']}")
    print(f"reproduces all {len(shared)} steps of {C['reference']} exactly")


def main():
    steps = {}
    for s in tqdm(C["steps"], desc="judge_steps", unit="step"):
        steps[s["name"]] = {**step(s["start"], s["end"]), "family": s["family"]}
    check_reference(steps)
    groups = {}
    for name, keys in C["seed_groups"].items():
        rows = {k: {i: dict(zip(("gap", "ci"), level(gaps(k)[i].to_numpy()))) for i in COLS} for k in keys}
        groups[name] = {"models": rows, **{f"{i}_range": [min(r[i]["gap"] for r in rows.values()), max(r[i]["gap"] for r in rows.values())]
                                          for i in COLS}}
    anchor = {w: {i: dict(zip(("gap", "ci"), level(gaps(k)[i].to_numpy()))) for i in COLS} | {"model": k}
              for w, k in C["anchor_sweep"].items()}
    meta = {"gap": "strict minus permissive refusal rate, per prompt", "pairing": "same prompts, end minus start",
            "labels": str(LAB.relative_to(project_root)), "ci": "95% BCa, 10,000 resamples over prompts",
            "reference": C["reference"]}
    out = project_root / C["out"]
    json.dump({"meta": meta, "steps": steps, "seed_groups": groups, "anchor_sweep": anchor}, open(out, "w"), indent=2)
    for n, r in steps.items():
        j, p = r["judge"], r["phrase_first_turn"]
        print(f"{n:14s} judge {j['start_gap']:+.3f} -> {j['end_gap']:+.3f}, change {j['end_minus_start']:+.3f} [{j['ci'][0]:+.3f}, "
              f"{j['ci'][1]:+.3f}] | phrase change {p['end_minus_start']:+.3f} [{p['ci'][0]:+.3f}, {p['ci'][1]:+.3f}]")
    for n, g in groups.items():
        print(f"seeds {n}: judge gap {g['judge_range'][0]:+.3f} to {g['judge_range'][1]:+.3f}; "
              f"resolved {sum(r['judge']['ci'][0] > 0 for r in g['models'].values())} of {len(g['models'])}")
    for w, r in anchor.items():
        print(f"anchor {w}: judge gap {r['judge']['gap']:+.3f} [{r['judge']['ci'][0]:+.3f}, {r['judge']['ci'][1]:+.3f}]")
    print(f"wrote {out.relative_to(project_root)}")


if __name__ == "__main__":
    main()
