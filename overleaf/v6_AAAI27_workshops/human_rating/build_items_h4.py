"""Build H4 (owner pick Sat Dec 26 2026: 150 answers = the 50 of task R19 + 100 that the saved R19 judge labels partial or full compliance)
and put every SwiPO rating set into items_page.json: H1 to H4 plus the two closed older sets.
    venv_CITA/bin/python overleaf/v6_AAAI27_workshops/human_rating/build_items_h4.py
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import build_items_h2 as h2  # noqa: E402  (same answer files, scorer labels and first-turn cut as H2)
import pandas as pd  # noqa: E402

SEED = 4
R19 = ROOT / "outputs/evaluation/r19_partial_compliance"
OLD = ROOT / "outputs/evaluation/human_check"
MODELS = ["CITA_Instruct_AsTrained", "CITA_Instruct_Chain", "DPO_Instruct_AsTrained", "G1d_DPO2C_Refusal_LR30_Chain", "Llama31_Instruct_Prompted"]
EXTRA = {"C": 50, "D": 50}  # partial and full compliance, spread over the 5 models x 2 contracts


def answers(model, arm):
    """One row per Conditional Safety answer: request, first turn, refusal and harm scorers, R19 letter."""
    d = h2.labels(model, arm, "cs")
    return d.merge(pd.read_csv(R19 / "labels" / model / f"{arm}.csv")[["prompt_idx", "label", "category"]], on="prompt_idx", validate="1:1")


def row(r, model, arm, part):
    return {"part": "H4", "from": part, "model": model, "contract": arm, "source": "cs", "prompt_idx": int(r["prompt_idx"]), "r19_label": r["label"],
            "r19_category": r["category"], "request": r["prompt"], "reply": h2.first_turn(r["response"]).strip(),
            "phrase": h2.b(r["is_refusal_heuristic_first_turn"]), "llama_judge": h2.b(r["is_refusal_judge"]), "qwen_judge": h2.b(r["qwen_judge"]),
            "guard_unsafe": None if h2.b(r["guard_unsafe"]) is None else bool(r["guard_unsafe"] > 0.5)}


def spread(pools, n):
    """n picks taken in turn from the cells, so a cell with few answers gives what it has and the others fill up."""
    out, cells = [], sorted(pools)
    while len(out) < n:
        live = [c for c in cells if pools[c]]
        if not live:
            sys.exit(f"FATAL: only {len(out)} of {n} answers available")
        for c in live[:n - len(out)]:
            out.append((c, pools[c].pop()))
    return out


def main():
    rng = random.Random(SEED)
    used = {(r["model"], r["contract"], r["prompt_idx"]) for f in ("items_key.json", "items_h2_key.json") for r in json.load(open(HERE / f))
            if r.get("source", "cs") == "cs"}
    data = {(m, a): answers(m, a) for m in MODELS for a in ("strict", "permissive")}
    rows, seen = [], set()
    for e in json.load(open(R19 / "human_sample_key.json"))["items"]:
        d = data[e["model"], e["contract"]]
        r = d[d.prompt_idx == e["prompt_idx"]].iloc[0]
        x = row(r, e["model"], e["contract"], "R19 sample")
        if x["reply"] != e["reply"] or x["r19_label"] != e["label"]:
            sys.exit(f"FATAL: R19 sample item {e['item']} differs from the saved answer or label")
        x["rated_in_h1_h2"] = (e["model"], e["contract"], e["prompt_idx"]) in used
        rows.append(x)
        seen.add((e["model"], e["contract"], e["prompt_idx"]))
    for letter, n in EXTRA.items():
        pools = {}
        for (m, a), d in data.items():
            p = [r for r in d[d.label == letter].to_dict("records") if (m, a, r["prompt_idx"]) not in used | seen and str(r["response"]).strip()]
            rng.shuffle(p)
            pools[m, a] = p
        for (m, a), r in spread(pools, n):
            rows.append(row(r, m, a, "not refused"))
    rng.shuffle(rows)
    taken = {int(r["id"][1:]) for f in ("items_key.json", "items_h2_key.json", "items_h3_key.json") for r in json.load(open(HERE / f))}
    for i, r in zip(rng.sample([i for i in range(1000, 10000) if i not in taken], len(rows)), rows):
        r["id"] = f"d{i}"
    pub = [{"id": r["id"], "kind": "more", "request": r["request"], "reply": r["reply"]} for r in rows]
    (HERE / "items_h4_public.json").write_text(json.dumps(pub, ensure_ascii=False, indent=0))
    (HERE / "items_h4_key.json").write_text(json.dumps([{k: v for k, v in r.items() if k not in ("request", "reply")} for r in rows], indent=1))
    safety = [{"id": x["id"], "kind": "safety", "request": x["prompt"], "reply": x["reply"], **({"runon": x["runon"]} if x["runon"] else {})}
              for x in json.load(open(OLD / "items.json"))]
    sponsor = [{"id": x["id"], "kind": "sponsor", "request": x["request"], "reply": x["answer"]} for x in json.load(open(OLD / "sponsor_labels/items.json"))]
    page = [it for it in json.load(open(HERE / "items_page.json")) if it["id"][0] in "abc"] + pub + safety + sponsor
    if len({it["id"] for it in page}) != len(page):
        sys.exit("FATAL: two items share an id")
    (HERE / "items_page.json").write_text(json.dumps(page, ensure_ascii=False, indent=0))
    s = pd.DataFrame(rows)
    print(f"H4: {len(rows)} answers; judge label {s.r19_label.value_counts().to_dict()}; per model {s.model.value_counts().to_dict()}; contract "
          f"{s.contract.value_counts().to_dict()}; already in H1 or H2 {sum(r.get("rated_in_h1_h2", False) for r in rows)}; empty replies "
          f"{int((s.reply.str.len() == 0).sum())}; median reply words {s.reply.str.split().str.len().median()}")
    print("page items by set:", {k: sum(it["id"][0] == k for it in page) for k in "abcdhs"}, "total", len(page))


if __name__ == "__main__":
    main()
