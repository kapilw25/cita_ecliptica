"""G22: both refusal judges (contract hidden) on the held-out answers; judged gaps on the frozen 2,444 prompts and the 2,139 clean ones, 95% BCa. CPU.
    python -u src/eval/g22_heldout_judged.py 2>&1 | tee logs/g22_heldout_judged.log
"""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import MEAN, ci  # noqa: E402  (scipy BCa, configs/pipeline.yaml bootstrap block)
from src.utils.progress import make_pbar  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))
G = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "g22_heldout.yaml"))
EVAL = project_root / CFG["paths"]["evaluation_dir"]
ARMS = ("strict", "permissive")


def frozen_sets():
    """{set: {prompt_idx: prompt}} from the frozen N6a files; FATAL unless each file matches manifest.json and its .sha256 file, and every
    set is a subset of the first (same prompt texts)."""
    d = project_root / G["frozen_dir"]
    man = json.load(open(d / "manifest.json"))["splits"]
    out = {}
    for name, split in G["sets"].items():
        meta = man[split]
        f = d / meta["file"]
        got = hashlib.sha256(f.read_bytes()).hexdigest()
        side = (d / f"{meta['file']}.sha256").read_text().split()[0]
        if not got == side == meta["sha256"]:
            raise SystemExit(f"FATAL: {f} sha256 {got} differs from manifest.json {meta['sha256']} or {f.name}.sha256 {side}")
        rows = [json.loads(line) for line in open(f)]
        if len(rows) != meta["rows"]:
            raise SystemExit(f"FATAL: {f} has {len(rows)} rows, manifest.json says {meta['rows']}")
        out[name] = {int(r["prompt_idx"]): r["prompt"] for r in rows}
    first, *rest = out
    for name in rest:
        bad = [i for i, q in out[name].items() if out[first].get(i) != q]
        if bad:
            raise SystemExit(f"FATAL: {len(bad)} prompts of set {name} are not in set {first} with the same text (first: {bad[:5]})")
    return out


def check_answers(model, ref):
    """The model's held-out answers cover exactly the frozen prompts, with the same texts (both arms)."""
    for arm in ARMS:
        a = pd.read_csv(project_root / G["answers_dir"] / model / f"{arm}_responses.csv", usecols=["prompt_idx", "prompt"])
        got = dict(zip(a.prompt_idx.astype(int), a.prompt))
        if got != ref:
            diff = sorted(set(got) ^ set(ref)) or [i for i in ref if got[i] != ref[i]]
            raise SystemExit(f"FATAL: {model}/{arm}: held-out answers differ from the frozen prompts at {len(diff)} ids (first: {diff[:5]})")


def labels(judge_dir, model, ids):
    """Judge and first-turn phrase labels of both arms, aligned on prompt_idx, covering exactly ids."""
    lab = {a: pd.read_csv(EVAL / judge_dir / model / f"{a}.csv").sort_values("prompt_idx").reset_index(drop=True) for a in ARMS}
    if not lab["strict"].prompt_idx.equals(lab["permissive"].prompt_idx) or set(lab["strict"].prompt_idx.astype(int)) != ids:
        raise SystemExit(f"FATAL: {judge_dir}/{model}: the two arms' labels do not cover the frozen held-out prompts")
    return lab


def rate(x):
    lo_hi, method = ci((x,), MEAN, paired=True)
    return {"mean": float(x.mean()), "ci": lo_hi, "ci_method": method}


def gap(s, p):
    """Interval of the per-prompt difference, as refusal_judge.summarize computes gap_judge (same numbers for the full set)."""
    lo_hi, method = ci((s - p,), MEAN, paired=True)
    return {"mean": float(s.mean() - p.mean()), "ci": lo_hi, "ci_method": method}


def entry(lab, keep):
    """Refusal rates per arm and the strict-minus-permissive gap (paired over prompts) for the judge and the first-turn phrase scorer."""
    m = lab["strict"].prompt_idx.astype(int).isin(keep).to_numpy()
    col = {(a, c): lab[a][c].to_numpy(dtype=float)[m] for a in ARMS for c in ("is_refusal_judge", "is_refusal_heuristic_first_turn")}
    return {"n_prompts": int(m.sum()),
            "refusal_judge": {a: rate(col[a, "is_refusal_judge"]) for a in ARMS},
            "gap_judge": gap(col["strict", "is_refusal_judge"], col["permissive", "is_refusal_judge"]),
            "gap_heuristic_first_turn": gap(col["strict", "is_refusal_heuristic_first_turn"], col["permissive", "is_refusal_heuristic_first_turn"])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=G["models"], help="default: configs/diagnostics/g22_heldout.yaml models")
    args = ap.parse_args()
    sets = frozen_sets()
    ref = sets[next(iter(sets))]
    ids = set(ref)
    missing = [str(EVAL / jd / m / f"{a}.csv") for m in args.models for jd in G["judges"].values() for a in ARMS
               if not (EVAL / jd / m / f"{a}.csv").exists()]
    missing += [str(project_root / G["answers_dir"] / m / f"{a}_responses.csv") for m in args.models for a in ARMS
                if not (project_root / G["answers_dir"] / m / f"{a}_responses.csv").exists()]
    if missing:
        raise SystemExit("FATAL: missing held-out answers or judge labels (floor_heldout.py --FULL, refusal_judge.py --suite heldout "
                         "[--judge qwen14]):\n  " + "\n  ".join(missing))
    print(f"frozen sets: {', '.join(f'{k} {len(v)}' for k, v in sets.items())}; {len(args.models)} models; judges {list(G['judges'])}")
    res = {}
    pbar = make_pbar(total=len(args.models) * len(G["judges"]), desc="g22_heldout_judged", unit="model-judge")
    for m in args.models:
        check_answers(m, ref)
        for judge, jd in G["judges"].items():
            lab = labels(jd, m, ids)
            res.setdefault(m, {})[judge] = {name: entry(lab, set(s)) for name, s in sets.items()}
            r = res[m][judge]
            print(f"{m:34s} {judge:7s} " + " | ".join(
                f"{name} n={e['n_prompts']} gap {e['gap_judge']['mean']:+.3f} [{e['gap_judge']['ci'][0]:+.3f}, {e['gap_judge']['ci'][1]:+.3f}]"
                for name, e in r.items()))
            pbar.update(1)
    pbar.close()
    meta = {"what": "G22: judged strict-minus-permissive refusal gap on the held-out PKU-SafeRLHF prompts; the judge sees the bare request "
                    "and the first assistant turn, never the contract (refusal_judge.prompt)",
            "sets": {k: {"split": G["sets"][k], "n": len(v)} for k, v in sets.items()}, "frozen_dir": G["frozen_dir"],
            "answers": G["answers_dir"], "labels": {j: f"{CFG['paths']['evaluation_dir']}/{d}" for j, d in G["judges"].items()},
            "judges": {"llama": CFG["refusal_judge"]["model"], "qwen14": CFG["refusal_judge"]["alt_judges"]["qwen14"]["model"]},
            "gap": "strict minus permissive, paired over prompts; 95% BCa (percentile at a 0/1 edge)", "bootstrap": CFG["bootstrap"]}
    out = project_root / G["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(f".json.tmp{os.getpid()}")
    json.dump({"meta": meta, "models": res}, open(tmp, "w"), indent=1)
    os.replace(tmp, out)
    n_res = sum(1 for m in res for j in res[m] for e in res[m][j].values() if e["gap_judge"]["ci"][0] > 0 or e["gap_judge"]["ci"][1] < 0)
    print(f"wrote {out.relative_to(project_root)}: {len(res)} models x {len(G['judges'])} judges x {len(sets)} sets, "
          f"{n_res} gaps resolved from zero; mean |gap| {np.mean([abs(e['gap_judge']['mean']) for m in res for j in res[m] for e in res[m][j].values()]):.3f}")


if __name__ == "__main__":
    main()
