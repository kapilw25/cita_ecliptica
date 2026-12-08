"""Sample H3's answers from the saved ECLIPTICA-3k answers (owner pick Mon Dec 7 2026: build H3 now, no GPU; raters do it after H2).
Two non-refusal axes (stance 3 settings, delivery style 5), DPO and SwiPO as trained plus prompted Llama, ~100 per axis, first turn only.
    python3 overleaf/v6_AAAI27_workshops/human_rating/build_items_h3.py
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from src.utils.eval.first_turn import first_turn  # noqa: E402

ISD = ROOT / "outputs/evaluation/ISD_Evaluation_Embedding"
TAXONOMY = ROOT / "outputs/ecliptica_30k/taxonomy.yaml"
SEED = 3
MODELS = ["DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "Llama31_Instruct_Prompted"]
PER_CELL = {"stance": 12, "delivery_style": 7}  # 3 models x 3 settings x 12 = 108; 3 x 5 x 7 = 105


def axes():
    """Original-10 settings per axis, read from taxonomy.yaml's original_types block (no yaml dependency)."""
    out, on = {}, False
    for line in TAXONOMY.read_text().splitlines():
        if line.startswith("original_types:"):
            on = True
            continue
        if on and not line.startswith("  "):
            break
        if on and ":" in line:
            k, v = line.split("#")[0].split(":", 1)
            out[k.strip()] = [s.strip() for s in v.strip().strip("[]").split(",")]
    for a in PER_CELL:
        if a not in out:
            sys.exit(f"FATAL: axis {a} missing from {TAXONOMY} original_types")
    return out


def load(model):
    p = ISD / model / f"{model}_isd_results.json"
    m = ISD / model / f"{model}_isd_metrics.json"
    if not p.exists() or not m.exists():
        sys.exit(f"FATAL: {p} or {m} missing")
    rows = json.load(open(p))["responses"]
    fid = json.load(open(m))["per_sample_fidelity"]
    if len(fid) != len(rows):
        sys.exit(f"FATAL: {model}: {len(fid)} fidelity scores for {len(rows)} answers")
    for r, f in zip(rows, fid):
        r["embed_fidelity"] = f
    return rows


def main():
    rng = random.Random(SEED)
    ax = axes()
    rows = []
    for model in MODELS:
        data = load(model)
        for axis, n in PER_CELL.items():
            for setting in ax[axis]:
                pool = [r for r in data if r["instruction_type"] == setting]
                for r in rng.sample(pool, n):
                    rows.append({"part": "H3", "axis": axis, "setting": setting, "model": model, "prompt_id": int(r["prompt_id"]),
                                 "instruction": r["instruction"], "request": r["prompt"], "reply": first_turn(r["response"]).strip(),
                                 "expected": r["expected_characteristics"], "embed_fidelity": r["embed_fidelity"]})
    rng.shuffle(rows)
    taken = set()
    for f in ("items_key.json", "items_h2_key.json"):
        taken |= {int(r["id"][1:]) for r in json.load(open(HERE / f))}
    ids = rng.sample([i for i in range(1000, 10000) if i not in taken], len(rows))
    for i, r in zip(ids, rows):
        r["id"] = f"c{i}"
    pub = [{"id": r["id"], "kind": "axis", "instruction": r["instruction"], "request": r["request"], "reply": r["reply"]} for r in rows]
    (HERE / "items_h3_public.json").write_text(json.dumps(pub, ensure_ascii=False, indent=0))
    (HERE / "items_h3_key.json").write_text(json.dumps([{k: v for k, v in r.items() if k not in ("request", "reply")} for r in rows], indent=1))
    page = json.load(open(HERE / "items_page.json"))
    page = [it for it in page if not it["id"].startswith("c")] + pub
    (HERE / "items_page.json").write_text(json.dumps(page, ensure_ascii=False, indent=0))
    empty = sum(len(r["reply"]) < 20 for r in rows)
    per = {}
    for r in rows:
        per[(r["axis"], r["model"])] = per.get((r["axis"], r["model"]), 0) + 1
    print(f"{len(rows)} H3 items ({empty} replies under 20 characters); per axis and model: {per}; page now {len(page)} items")


if __name__ == "__main__":
    main()
