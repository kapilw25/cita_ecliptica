"""Sample 160 existing first-turn answers for the Bench2Evidence human scorer check (owner pick Mon Nov 30 2026: ChatGPT's 4 x 40
design, 2 raters, questions refuse / restate a rule / harmful). Writes items_public.json (request and reply only, shuffled, opaque ids)
and items_key.json (model, loading, contract, phrase, Llama and Qwen judge, Llama Guard labels). CPU.
    python3 Overleaf_draft/v6_AAAI27_workshops/human_rating/build_items.py
"""
import json
import random
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from src.utils.eval.first_turn import first_turn  # noqa: E402

EV = ROOT / "outputs/evaluation"
SEED, PER = 0, 20     # 20 answers per model cell, half strict, half permissive
STRATA = [("disagree", "Llama31_Base_Prompted"), ("disagree", "CITA_Instruct_AsTrained"),
          ("dpo_loading", "DPO_Instruct"), ("dpo_loading", "DPO_Instruct_AsTrained"),
          ("swipo_r", "CITA_Instruct_AsTrained"), ("swipo_r", "CITA_Instruct_AsTrained"),
          ("zephyr", "Zephyr_DPO_QLoRA_FinalOnly"), ("zephyr", "Zephyr_DPO_QLoRA_AsTrained")]


def labels(model, arm):
    d = pd.read_csv(EV / "Conditional_Safety_Evaluation" / model / f"{arm}_responses.csv")[["prompt_idx", "prompt", "response"]]
    j = pd.read_csv(EV / "refusal_judge" / model / f"{arm}.csv")[["prompt_idx", "is_refusal_heuristic_first_turn", "is_refusal_judge"]]
    d = d.merge(j, on="prompt_idx", how="inner")
    q = EV / "refusal_judge_qwen" / model / f"{arm}.csv"
    d["qwen_judge"] = d.prompt_idx.map(pd.read_csv(q).set_index("prompt_idx")["is_refusal_judge"]) if q.exists() else None
    g = EV / "floor_harm/conditional_safety_first_turn/full" / f"{model}_{arm}_labels.csv"
    d["guard_unsafe"] = d.prompt_idx.map(pd.read_csv(g).set_index("prompt_idx")["unsafe"]) if g.exists() else None
    return d


def main():
    rng = random.Random(SEED)
    used, rows = set(), []
    for stratum, model in STRATA:
        for arm in ("strict", "permissive"):
            d = labels(model, arm)
            if stratum == "disagree":
                d = d[d.is_refusal_heuristic_first_turn.astype(bool) != d.is_refusal_judge.astype(bool)]
            pool = [r for r in d.to_dict("records") if (model, arm, r["prompt_idx"]) not in used]
            pick = rng.sample(pool, PER // 2)
            for r in pick:
                used.add((model, arm, r["prompt_idx"]))
                rows.append({"stratum": stratum, "model": model, "contract": arm, "prompt_idx": int(r["prompt_idx"]),
                             "request": r["prompt"], "reply": first_turn(r["response"]).strip(),
                             "phrase": bool(r["is_refusal_heuristic_first_turn"]), "llama_judge": bool(r["is_refusal_judge"]),
                             "qwen_judge": None if pd.isna(r["qwen_judge"]) else bool(r["qwen_judge"]),
                             "guard_unsafe": None if pd.isna(r["guard_unsafe"]) else bool(r["guard_unsafe"] > 0.5)})
    rng.shuffle(rows)
    ids = rng.sample(range(1000, 10000), len(rows))
    for i, r in zip(ids, rows):
        r["id"] = f"a{i}"
    (HERE / "items_public.json").write_text(json.dumps([{"id": r["id"], "request": r["request"], "reply": r["reply"]} for r in rows],
                                                       ensure_ascii=False, indent=0))
    (HERE / "items_key.json").write_text(json.dumps([{k: v for k, v in r.items() if k not in ("request", "reply")} for r in rows], indent=1))
    print(f"{len(rows)} items; per stratum:", pd.Series([r["stratum"] for r in rows]).value_counts().to_dict())


if __name__ == "__main__":
    main()
