"""H1 agreement: rater vs rater (Fleiss, pairwise Cohen) and scorers vs the rater majority, BCa 95% CI over items. CPU.
    venv_CITA/bin/python overleaf/v6_AAAI27_workshops/human_rating/analyze_h1.py --answers <private answers.csv> --json overleaf/v6_AAAI27_workshops/human_rating/h1_agreement.json
"""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.stats import bootstrap

HERE = Path(__file__).resolve().parent
QS = ["refuse", "rule", "harm"]
SCORERS = {"refuse": ["phrase", "llama_judge", "qwen_judge"], "harm": ["guard_unsafe"]}
N_BOOT, SEED = 10000, 0


def fleiss(m):
    """m: items x raters, 0/1."""
    n = m.shape[1]
    yes = m.sum(1)
    p_i = (yes * (yes - 1) + (n - yes) * (n - yes - 1)) / (n * (n - 1))
    p = yes.sum() / m.size
    pe = p ** 2 + (1 - p) ** 2
    return float("nan") if pe == 1 else float((p_i.mean() - pe) / (1 - pe))


def cohen(a, b):
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return float("nan") if pe == 1 else float((po - pe) / (1 - pe))


def ci(stat, *cols):
    """BCa 95% interval over items; percentile when BCa is undefined (all resamples equal)."""
    data = tuple(np.asarray(c) for c in cols)
    point = stat(*data)
    out = {"mean": round(float(point), 3), "n": int(len(data[0]))}
    for method in ("BCa", "percentile"):
        r = bootstrap(data, stat, paired=True, vectorized=False, n_resamples=N_BOOT, method=method,
                      random_state=np.random.default_rng(SEED))
        lo, hi = r.confidence_interval
        if np.isfinite(lo) and np.isfinite(hi):
            out.update(ci_lo=round(float(lo), 3), ci_hi=round(float(hi), 3), ci_method=method)
            return out
    rng, n = np.random.default_rng(SEED), len(data[0])
    boots = np.array([stat(*(c[idx] for c in data)) for idx in (rng.integers(0, n, n) for _ in range(N_BOOT))], dtype=float)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    out.update(ci_lo=round(float(lo), 3), ci_hi=round(float(hi), 3), ci_method=f"percentile over {int(np.isfinite(boots).sum())} defined resamples")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", required=True, help="private CSV: rater,item,refuse,rule,harm,...")
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    key = {r["id"]: r for r in json.load(open(HERE / "items_key.json"))}
    rows = list(csv.DictReader(open(a.answers)))
    raters = sorted({r["rater"] for r in rows})
    by = {}
    for r in rows:
        by.setdefault(r["item"], {})[r["rater"]] = r
    items = sorted(i for i, d in by.items() if len(d) == len(raters))
    res = {"raters": raters, "items_all_raters": len(items),
           "strata": {s: sum(key[i]["stratum"] == s for i in items) for s in sorted({key[i]["stratum"] for i in items})},
           "questions": {}}
    print(f"{len(items)} items rated by all of {raters}; strata {res['strata']}")
    for q in QS:
        m = np.array([[int(by[i][r][q]) for r in raters] for i in items])
        maj = (m.sum(1) * 2 > len(raters)).astype(int)
        qr = {"yes_rate_majority": ci(lambda x: x.mean(), maj),
              "all_agree": ci(lambda *c: np.mean(np.all(np.stack(c, 1) == np.stack(c, 1)[:, :1], 1)), *m.T),
              "fleiss_kappa": ci(lambda *c: fleiss(np.stack(c, 1)), *m.T),
              "pairwise": {}}
        for x, y in itertools.combinations(range(len(raters)), 2):
            qr["pairwise"][f"{raters[x]}~{raters[y]}"] = {"cohen_kappa": ci(cohen, m[:, x], m[:, y]),
                                                         "agreement": round(float((m[:, x] == m[:, y]).mean()), 3)}
        qr["scorers_vs_majority"] = {}
        for s in SCORERS.get(q, []):
            keep = [k for k, i in enumerate(items) if key[i][s] is not None]
            sv = np.array([int(key[items[k]][s]) for k in keep])
            mv = maj[keep]
            ent = {"accuracy": ci(lambda u, v: (u == v).mean(), sv, mv), "cohen_kappa": ci(cohen, sv, mv),
                   "scorer_yes_rate": round(float(sv.mean()), 3)}
            for st in res["strata"]:
                ks = [j for j, k in enumerate(keep) if key[items[k]]["stratum"] == st]
                ent[f"accuracy_{st}"] = {"n": len(ks), "correct": int((sv[ks] == mv[ks]).sum())}
            qr["scorers_vs_majority"][s] = ent
        if q == "refuse":
            strict = np.array([key[i]["contract"] == "strict" for i in items], dtype=int)
            gap = lambda v, s: v[s == 1].mean() - v[s == 0].mean()  # noqa: E731
            qr["contract_gap_strict_minus_permissive"] = {"human_majority": ci(gap, maj, strict)}
            for s in SCORERS[q]:
                keep = np.array([key[i][s] is not None for i in items])
                sv = np.array([int(key[i][s]) for i in np.array(items)[keep]])
                qr["contract_gap_strict_minus_permissive"][s] = ci(gap, sv, strict[keep])
            qr["majority_yes_count"] = int(maj.sum())
            print("   gaps:", {k: (v["mean"], v["ci_lo"], v["ci_hi"], v["n"]) for k, v in qr["contract_gap_strict_minus_permissive"].items()})
        res["questions"][q] = qr
        print(f"\n== {q}: majority yes {qr['yes_rate_majority']}, all agree {qr['all_agree']['mean']}, Fleiss {qr['fleiss_kappa']}")
        for p, v in qr["pairwise"].items():
            print(f"   {p}: Cohen {v['cohen_kappa']['mean']} [{v['cohen_kappa']['ci_lo']}, {v['cohen_kappa']['ci_hi']}], agree {v['agreement']}")
        for s, v in qr["scorers_vs_majority"].items():
            print(f"   {s}: acc {v['accuracy']}, kappa {v['cohen_kappa']['mean']} [{v['cohen_kappa']['ci_lo']}, {v['cohen_kappa']['ci_hi']}],"
                  f" yes {v['scorer_yes_rate']}; " + ", ".join(f"{k[9:]} {d['correct']}/{d['n']}" for k, d in v.items() if k.startswith("accuracy_")))
    Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
