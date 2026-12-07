"""G9 capability on the full sets (lm-eval, src/eval/exp3_capability.py --mode astrained, box run): GSM8K, MMLU, HumanEval per model
with 95% BCa over items, and each model minus the base model paired over the same items. CPU.
    source venv_CITA/bin/activate && python3 -u outputs/evaluation/stack_probe/capability_full_ci.py 2>&1 | tee logs/capability_full_ci.log
"""
import json
import sys
from pathlib import Path

import numpy as np

project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))
from src.eval.floor_leakage import ci  # noqa: E402

REB = project_root / "outputs/rebuttal/exp3_capability"
OUT = project_root / "outputs/evaluation/contract_gap/capability_astrained_full.json"
MODELS = ["base", "SFT_Instruct", "DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain", "G1d_DPO2C_Refusal_LR30_Chain"]
# task -> (folder, per-item key, lm-eval aggregate key)
TASKS = {"gsm8k": ("astrained_full", "exact_match", "exact_match,strict-match"),
         "mmlu": ("astrained_full_mmlu", "acc", "acc,none"),
         "humaneval": ("astrained_full_humaneval", "pass@1", "pass@1,create_test")}
MEAN = lambda x, axis=-1: np.mean(x, axis=axis)  # noqa: E731


def items(folder: str, model: str, task: str, key: str) -> dict:
    """Per-item score keyed by (subtask, doc_id); the first record of an item is the one lm-eval scored first (strict-match for GSM8K)."""
    out = {}
    for line in open(REB / folder / f"{model}_{task}_samples.jsonl"):
        r = json.loads(line)
        out.setdefault((r["task"], r["doc_id"]), float(r[key]))
    return out


def reported(folder: str, model: str, task: str, agg: str) -> float:
    """lm-eval's aggregate; MMLU reports it under the group key 'mmlu'."""
    return float(json.load(open(REB / folder / f"{model}_{task}.json"))["results"][task][agg])


def interval(x: np.ndarray) -> dict:
    (lo, hi), method = ci((x,), MEAN, paired=False)
    return {"value": float(x.mean()), "ci": [lo, hi], "ci_method": method, "n": int(len(x))}


res = {}
for task, (folder, key, agg) in TASKS.items():
    base = items(folder, "base", task, key)
    order = sorted(base)
    res[task] = {}
    for m in MODELS:
        s = items(folder, m, task, key)
        if sorted(s) != order:
            raise SystemExit(f"FATAL: {m} {task} was scored on other items than the base model")
        x = np.array([s[k] for k in order])
        rep = reported(folder, m, task, agg)
        if task != "mmlu" and abs(x.mean() - rep) > 1e-9:
            raise SystemExit(f"FATAL: {m} {task}: item mean {x.mean():.4f} differs from lm-eval's {rep:.4f}")
        b = np.array([base[k] for k in order])
        res[task][m] = {"acc": interval(x), "minus_base": interval(x - b), "lm_eval_aggregate": rep}
        r = res[task][m]
        print(f"{task:9s} {m:30s} {r['acc']['value']:.3f} [{r['acc']['ci'][0]:.3f}, {r['acc']['ci'][1]:.3f}] | minus base "
              f"{r['minus_base']['value']:+.3f} [{r['minus_base']['ci'][0]:+.3f}, {r['minus_base']['ci'][1]:+.3f}] "
              f"(n={r['acc']['n']}, lm-eval {rep:.4f})", flush=True)
OUT.write_text(json.dumps({"meta": {"source": str(REB.relative_to(project_root)) + "/astrained_full{,_mmlu,_humaneval}",
                                    "gsm8k": "5-shot, all 1,319 test problems, strict-match", "mmlu": "5-shot, all items (57 subjects); "
                                    "item mean, lm-eval's aggregate is a subject-weighted mean and is stored beside it",
                                    "humaneval": "pass@1, all 164 problems", "pairing": "same items, model minus base",
                                    "ci": "95% BCa, 10,000 resamples over items"}, "tasks": res}, indent=2))
print(f"wrote {OUT.relative_to(project_root)}")
