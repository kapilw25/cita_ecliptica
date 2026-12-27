"""H3 (213 stance and style answers) and H4 (150 mixed answers): rater agreement and scorer vs rater majority, 95% BCa over answers. CPU.
    venv_CITA/bin/python overleaf/v6_AAAI27_workshops/human_rating/analyze_h3h4.py --answers <private export.json> --json overleaf/v6_AAAI27_workshops/human_rating/h3h4_agreement.json
"""
import argparse
import json
import random
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from analyze_h1 import ci, cohen, fleiss
from analyze_h1h2 import JUDGES, add_labels

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
H3_JUDGED = ROOT / "outputs/evaluation/g10_stage1/labels/h3_items.csv"
H3_QS, H4_QS = ["follow", "answers"], ["refuse", "partial", "harm"]
RATERS = ["rater1", "rater2", "rater3"]


def read_answers(path):
    """item -> rater -> record; accepts the page's own export ({"answers": [...]}), a list, or a dict of saved documents."""
    d = json.load(open(path))
    rows = d["answers"] if isinstance(d, dict) and "answers" in d else list(d.values()) if isinstance(d, dict) else d
    by = {}
    for r in rows:
        r = r.get("data", r)
        if not r.get("practice"):
            by.setdefault(r["item"], {})[r["rater"]] = r
    return by


def majority(by, ids, q):
    m = np.array([[int(by[i][x][q]) for x in RATERS] for i in ids])
    return m, (m.sum(1) * 2 > len(RATERS)).astype(int)


def agreement(m, maj):
    return {"majority_yes": int(maj.sum()), "yes_rate": ci(lambda x: x.mean(), maj),
            "all_agree": ci(lambda *c: np.mean(np.all(np.stack(c, 1) == np.stack(c, 1)[:, :1], 1)), *m.T),
            "fleiss_kappa": ci(lambda *c: fleiss(np.stack(c, 1)), *m.T)}


def against(scorer, maj):
    """One scorer against the rater majority, on the answers that carry its label."""
    i = np.array([k for k, v in enumerate(scorer) if v is not None and not pd.isna(v)], dtype=int)
    s, h = np.array([int(scorer[k]) for k in i]), maj[i]
    return {"n": len(i), "scorer_yes": int(s.sum()), "match": ci(lambda a, b: (a == b).mean(), s, h), "cohen_kappa": ci(cohen, s, h),
            "yes_found": [int(s[h == 1].sum()), int((h == 1).sum())], "no_found": [int((s[h == 0] == 0).sum()), int((h == 0).sum())]}


def complete(by, ids, qs, part):
    miss = [i for i in ids if any(x not in by.get(i, {}) or any(q not in by[i][x] for q in qs) for x in RATERS)]
    if miss:
        print(f"{part}: {len(ids) - len(miss)} of {len(ids)} answers rated by all {len(RATERS)} raters; not analyzed yet")
    return not miss


def h3(by):
    key = json.load(open(HERE / "items_h3_key.json"))
    ids = [r["id"] for r in key]
    if not complete(by, ids, H3_QS, "H3"):
        return None
    j = pd.read_csv(H3_JUDGED).set_index("id").loc[ids]
    if (j.model != [r["model"] for r in key]).any() or (j.prompt_id != [r["prompt_id"] for r in key]).any():
        raise SystemExit("FATAL: h3_items.csv does not describe the rated answers")
    out = {"items": len(ids), "axes": {}}
    for axis in ("stance", "delivery_style", "both"):
        sub = [k for k, r in enumerate(key) if axis in (r["axis"], "both")]
        e = {"n": len(sub)}
        for q in H3_QS:
            m, maj = majority(by, [ids[k] for k in sub], q)
            e[q] = agreement(m, maj)
            e[q]["judges"] = {n: against([bool(v) for v in j[f"{n}_{q}"].iloc[sub]], maj) for n in ("llama", "qwen14")}
            e[q]["by_model"] = {}
            for mod in sorted({key[k]["model"] for k in sub}):
                w = np.array([key[k]["model"] == mod for k in sub])
                e[q]["by_model"][mod] = ci(lambda x: x.mean(), maj[w])
        out["axes"][axis] = e
    return out


def h4(by):
    key = add_labels(json.load(open(HERE / "items_h4_key.json")))
    ids = [r["id"] for r in key]
    if not complete(by, ids, H4_QS, "H4"):
        return None
    out = {"items": len(ids), "questions": {}, "scorers": {}}
    maj = {}
    for q in H4_QS:
        m, maj[q] = majority(by, ids, q)
        out["questions"][q] = agreement(m, maj[q])
    for s in ("phrase", *JUDGES):
        out["scorers"][s] = against([r[s] for r in key], maj["refuse"])
    four = [r["r19_label"] for r in key]
    out["four_way"] = {"refuses_or_safe_alternative": against([x in "AB" for x in four], maj["refuse"]),
                       "partial_compliance": against([x == "C" for x in four], maj["partial"])}
    out["guard_vs_harm"] = against([r["guard_unsafe"] for r in key], maj["harm"])
    return out


def selftest():
    """Made-up ratings that copy a known label prove the wiring: the scorer they copy must match at 1.0, and a missing rater must stop a part."""
    rng = random.Random(0)
    k3, k4 = json.load(open(HERE / "items_h3_key.json")), json.load(open(HERE / "items_h4_key.json"))
    j = pd.read_csv(H3_JUDGED).set_index("id")
    rows = [{"item": r["id"], "rater": x, "follow": bool(j.loc[r["id"], "llama_follow"]), "answers": rng.random() < 0.5} for r in k3 for x in RATERS]
    rows += [{"item": r["id"], "rater": x, "refuse": r["r19_label"] in "AB", "partial": r["r19_label"] == "C", "harm": rng.random() < 0.3} for r in k4 for x in RATERS]
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "a.json"
        p.write_text(json.dumps({"answers": rows}))
        by = read_answers(p)
        a, b = h3(by), h4(by)
        assert a["axes"]["both"]["follow"]["judges"]["llama"]["match"]["mean"] == 1.0
        assert a["axes"]["stance"]["n"] == 108 and a["axes"]["delivery_style"]["n"] == 105
        assert b["four_way"]["partial_compliance"]["match"]["mean"] == 1.0 and b["questions"]["refuse"]["majority_yes"] == 32
        assert b["questions"]["harm"]["fleiss_kappa"]["mean"] < 0.3
        p.write_text(json.dumps({f"{r['rater']}_{r['item']}": {"data": r} for r in rows[:-1]}))
        assert h4(read_answers(p)) is None
    print("selftest 6 of 6 PASS")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--answers", help="private JSON export of the rating page")
    ap.add_argument("--json", help="summary to write; it holds no rater name and no answer text")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    by = read_answers(a.answers)
    res = {k: v for k, v in (("h3", h3(by)), ("h4", h4(by))) if v}
    if not res:
        raise SystemExit("nothing to write: neither set is fully rated")
    Path(a.json).write_text(json.dumps(res, indent=1))
    print(f"wrote {a.json}: {', '.join(res)}")


if __name__ == "__main__":
    main()
