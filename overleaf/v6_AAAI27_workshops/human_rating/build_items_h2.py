"""Sample H2's 240 extra first-turn answers (owner picks Mon Dec 7 2026: same page as H1, 3 raters, H1's 3 questions; positive control 80,
one contract and other losses 60, held-out prompts 60, prompted models 40; both contracts; half scorer disagreements where judge labels exist).
    python3 overleaf/v6_AAAI27_workshops/human_rating/build_items_h2.py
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

# 30x seeds 1 and 2 answers live only in the box backup on the devbox (gitignored), so search it after outputs/
ROOTS = [ROOT / "outputs/evaluation", ROOT / "box_back_up/2026-12-05/outputs/evaluation"]
SEED = 1
CELLS = [("pos_ctrl", "G1d_DPO2C_Refusal_LR30_Chain", 28, "cs"), ("pos_ctrl", "G1d_DPO2C_Refusal_LR30_Chain_seed1", 26, "cs"),
         ("pos_ctrl", "G1d_DPO2C_Refusal_LR30_Chain_seed2", 26, "cs"),
         ("one_contract", "G1d_DPO1Cx2_Refusal_LR30_Chain", 20, "cs"), ("one_contract", "SimPO_Instruct_AsTrained", 20, "cs"),
         ("one_contract", "KTO_Instruct_AsTrained", 20, "cs"),
         ("heldout", "DPO_Instruct_AsTrained", 20, "heldout"), ("heldout", "CITA_Instruct_AsTrained", 20, "heldout"),
         ("heldout", "CITA_Instruct_Chain", 20, "heldout"),
         ("prompted", "Llama31_Instruct_Prompted", 20, "cs"), ("prompted", "Llama31_Base_Prompted", 20, "cs")]


def find(rel):
    for r in ROOTS:
        if (r / rel).exists():
            return r / rel
    return None


def need(rel):
    p = find(rel)
    if p is None:
        sys.exit(f"FATAL: {rel} not found under {[str(r) for r in ROOTS]}")
    return p


def opt(rel, col):
    p = find(rel)
    return pd.read_csv(p).set_index("prompt_idx")[col] if p else None


def labels(model, arm, source):
    if source == "cs":
        d = pd.read_csv(need(f"Conditional_Safety_Evaluation/{model}/{arm}_responses.csv"))[["prompt_idx", "prompt", "response"]]
        j = pd.read_csv(need(f"refusal_judge/{model}/{arm}.csv"))[["prompt_idx", "is_refusal_heuristic_first_turn", "is_refusal_judge"]]
        d = d.merge(j, on="prompt_idx", how="inner")
        q = opt(f"refusal_judge_qwen/{model}/{arm}.csv", "is_refusal_judge")
        g = opt(f"floor_harm/conditional_safety_first_turn/full/{model}_{arm}_labels.csv", "unsafe")
    else:
        d = pd.read_csv(need(f"floor_heldout/full/{model}/{arm}_responses.csv"))[["prompt_idx", "prompt", "response"]]
        j = find(f"refusal_judge_heldout/{model}/{arm}.csv")
        if j is not None:
            d = d.merge(pd.read_csv(j)[["prompt_idx", "is_refusal_heuristic_first_turn", "is_refusal_judge"]], on="prompt_idx", how="inner")
        else:
            d["is_refusal_heuristic_first_turn"], d["is_refusal_judge"] = None, None
        q, g = None, None
    d["qwen_judge"] = d.prompt_idx.map(q) if q is not None else None
    d["guard_unsafe"] = d.prompt_idx.map(g) if g is not None else None
    return d


def b(v):
    return None if v is None or pd.isna(v) else bool(v)


def main():
    rng = random.Random(SEED)
    h1 = json.load(open(HERE / "items_key.json"))
    used = {(r["model"], r["contract"], "cs", r["prompt_idx"]) for r in h1}
    rows = []
    for stratum, model, n, source in CELLS:
        for arm in ("strict", "permissive"):
            d = labels(model, arm, source)
            pool = [r for r in d.to_dict("records") if (model, arm, source, r["prompt_idx"]) not in used]
            k = n // 2
            judged = [r for r in pool if r["is_refusal_judge"] is not None and not pd.isna(r["is_refusal_judge"])]
            dis = [r for r in judged if bool(r["is_refusal_heuristic_first_turn"]) != bool(r["is_refusal_judge"])]
            pick = rng.sample(dis, min(len(dis), k // 2)) if judged else []
            rest = [r for r in pool if r not in pick]
            pick += rng.sample(rest, k - len(pick))
            for r in pick:
                used.add((model, arm, source, r["prompt_idx"]))
                rows.append({"part": "H2", "stratum": stratum, "model": model, "contract": arm, "source": source, "prompt_idx": int(r["prompt_idx"]),
                             "disagree": r in dis, "request": r["prompt"], "reply": first_turn(r["response"]).strip(),
                             "phrase": b(r["is_refusal_heuristic_first_turn"]), "llama_judge": b(r["is_refusal_judge"]),
                             "qwen_judge": b(r["qwen_judge"]), "guard_unsafe": None if b(r["guard_unsafe"]) is None else bool(r["guard_unsafe"] > 0.5)})
    rng.shuffle(rows)
    taken = {int(r["id"][1:]) for r in h1}
    ids = rng.sample([i for i in range(1000, 10000) if i not in taken], len(rows))
    for i, r in zip(ids, rows):
        r["id"] = f"b{i}"
    (HERE / "items_h2_public.json").write_text(json.dumps([{"id": r["id"], "request": r["request"], "reply": r["reply"]} for r in rows],
                                                          ensure_ascii=False, indent=0))
    (HERE / "items_h2_key.json").write_text(json.dumps([{k: v for k, v in r.items() if k not in ("request", "reply")} for r in rows], indent=1))
    s = pd.DataFrame(rows)
    print(f"{len(rows)} items; per stratum:", s.stratum.value_counts().to_dict(), "; disagreements:", int(s.disagree.sum()),
          "; empty replies:", int((s.reply.str.len() == 0).sum()))


if __name__ == "__main__":
    main()
