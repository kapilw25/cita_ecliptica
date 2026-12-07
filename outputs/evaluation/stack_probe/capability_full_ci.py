"""Full GSM8K as trained (G9; lm-eval 5-shot, 1,319 problems, strict-match): accuracy per model with 95% BCa, minus base and minus SFT paired. CPU.
    python -u outputs/evaluation/stack_probe/capability_full_ci.py 2>&1 | tee logs/capability_full_ci.log
"""
import json
import sys
from pathlib import Path

import numpy as np

project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))
from src.eval.floor_leakage import ci  # noqa: E402

SRC = project_root / "outputs/rebuttal/exp3_capability/astrained_full"
OUT = project_root / "outputs/evaluation/contract_gap/capability_gsm8k_full.json"
MODELS = ["base", "SFT_Instruct", "DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain", "G1d_DPO2C_Refusal_LR30_Chain"]
REFS = ("base", "SFT_Instruct")
MEAN = lambda x, axis=-1: np.mean(x, axis=axis)  # noqa: E731


def items(model: str) -> dict:
    """Per-problem score keyed by doc_id; lm-eval writes strict-match first, then flexible-extract, so the first record is strict-match."""
    out = {}
    for line in open(SRC / f"{model}_gsm8k_samples.jsonl"):
        r = json.loads(line)
        out.setdefault(r["doc_id"], float(r["exact_match"]))
    return out


def interval(x: np.ndarray) -> dict:
    (lo, hi), method = ci((x,), MEAN, paired=False)
    return {"value": float(x.mean()), "ci": [lo, hi], "ci_method": method, "n": int(len(x))}


scores = {m: items(m) for m in MODELS}
order = sorted(scores["base"])
for m in MODELS:
    if sorted(scores[m]) != order:
        raise SystemExit(f"FATAL: {m} was scored on other problems than the base model")
    reported = json.load(open(SRC / f"{m}_gsm8k.json"))["results"]["gsm8k"]["exact_match,strict-match"]
    mean = np.mean([scores[m][k] for k in order])
    if abs(mean - reported) > 1e-9:
        raise SystemExit(f"FATAL: {m}: item mean {mean:.4f} differs from lm-eval's strict-match {reported:.4f}")
arr = {m: np.array([scores[m][k] for k in order]) for m in MODELS}
res = {}
for m in MODELS:
    res[m] = {"acc": interval(arr[m])}
    for ref in REFS:
        if m != ref:
            res[m][f"minus_{ref}"] = interval(arr[m] - arr[ref])
    r = res[m]
    extra = " | ".join(f"{k} {v['value']:+.3f} [{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}]" for k, v in r.items() if k != "acc")
    print(f"{m:30s} {r['acc']['value']:.3f} [{r['acc']['ci'][0]:.3f}, {r['acc']['ci'][1]:.3f}] (n={r['acc']['n']}) {extra}", flush=True)
OUT.write_text(json.dumps({"meta": {"source": str(SRC.relative_to(project_root)), "gsm8k": "5-shot, all 1,319 test problems, strict-match",
                                    "pairing": "same problems, model minus base and model minus SFT",
                                    "labels": {"CITA_Instruct_AsTrained": "SwiPO-R", "CITA_Instruct_Chain": "SwiPO-S",
                                               "G1d_DPO2C_Refusal_LR30_Chain": "positive control (two contracts, x30)"},
                                    "ci": "95% BCa, 10,000 resamples over problems"}, "models": res}, indent=2))
print(f"wrote {OUT.relative_to(project_root)}")
