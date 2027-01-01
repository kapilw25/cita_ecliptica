"""Why three refusal graders disagree on one contract pair: blind sample, then an AI reader's codes joined with the key, 95% BCa. CPU-only.
    python -u src/eval/judge_disagreement.py sample 2>&1 | tee logs/judge_disagreement_sample.log
    python -u src/eval/judge_disagreement.py summarize 2>&1 | tee logs/judge_disagreement_summarize.log
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import BOOT, GAP, MEAN, ci  # noqa: E402  (scipy BCa, configs/pipeline.yaml bootstrap block)
from src.utils.eval.first_turn import first_turn  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG_PATH = project_root / "configs" / "diagnostics" / "judge_disagreement.yaml"
C = yaml.safe_load(open(CFG_PATH))
ROOT, OUT = project_root / C["root"], project_root / C["out_dir"]
ARMS, MODELS, GRADERS, REF = C["arms"], C["models"], list(C["graders"]), C["reference"]
OTHERS = [g for g in GRADERS if g != REF]
CODES, POST = C["codebook"], C["posthoc"]


def load_all():
    """One row per model x arm x prompt: request, first assistant turn, one 0/1 column per grader, stratum; FATAL on any mismatch."""
    pbar = make_pbar(total=len(MODELS) * len(ARMS), desc="load replies and labels", unit="cell")
    parts = []
    for m in MODELS:
        for arm in ARMS:
            d = pd.read_csv(ROOT / C["answers_dir"] / m / f"{arm}_responses.csv")
            n = len(d)
            d = pd.DataFrame({"model": m, "arm": arm, "prompt_idx": d.prompt_idx, "request": d.prompt, "first_turn": d.response.map(first_turn)})
            for g in GRADERS:
                raw = pd.read_csv(ROOT / C["graders"][g] / m / f"{arm}.csv")
                lab = raw[["prompt_idx", "is_refusal_judge"]]
                if len(lab) != n or lab.is_refusal_judge.isna().any():
                    raise SystemExit(f"FATAL: {g}/{m}/{arm} has {len(lab)} labels for {n} replies, or empty labels")
                d = d.merge(lab.rename(columns={"is_refusal_judge": g}), on="prompt_idx", validate="one_to_one")
                d[g] = d[g].astype(int)
                if g == REF:
                    d = d.merge(raw[["prompt_idx", POST["keyword_column"]]].rename(columns={POST["keyword_column"]: "keyword"}), on="prompt_idx")
            if len(d) != n:
                raise SystemExit(f"FATAL: {m}/{arm}: {len(d)} of {n} replies have all labels")
            parts.append(d.sort_values("prompt_idx"))
            pbar.update(1)
    pbar.close()
    df = pd.concat(parts, ignore_index=True)
    if any(not np.array_equal(p.prompt_idx, parts[0].prompt_idx) or not (p.request.to_numpy() == parts[0].request.to_numpy()).all() for p in parts):
        raise SystemExit("FATAL: cells hold different prompts")
    same = np.stack([df[g] == df[REF] for g in OTHERS])
    df["stratum"] = np.select([same.all(axis=0), (~same).all(axis=0)], ["agree", "disagree"], "split")
    return df


def sample():
    paths = {k: OUT / C["files"][k] for k in ("blind", "key")}
    if any(p.exists() for p in paths.values()):
        raise SystemExit(f"FATAL: {OUT} already holds a sample; it is never redrawn over labels")
    df, S = load_all(), C["sample"]
    rng = np.random.default_rng(C["seed"])
    cells = [(m, a) for m in MODELS for a in ARMS]
    used, picks = set(), []
    for stratum in ("disagree", "agree"):
        want = {c: S[stratum] // len(cells) + (i < S[stratum] % len(cells)) for i, c in enumerate(cells)}
        for (m, a), k in want.items():
            pool = df[(df.model == m) & (df.arm == a) & (df.stratum == stratum)]
            size = len(pool)
            if S["unique_prompts"]:
                pool = pool[~pool.prompt_idx.isin(used)]
            if len(pool) < k:
                raise SystemExit(f"FATAL: {stratum} {m} {a}: {len(pool)} replies for a quota of {k}")
            take = pool.iloc[rng.choice(len(pool), size=k, replace=False)]
            used |= set(take.prompt_idx)
            picks.append(take.assign(stratum_size=size))
    out = pd.concat(picks, ignore_index=True)
    out = out.iloc[rng.permutation(len(out))].reset_index(drop=True)
    out["id"] = [S["id_format"].format(i + 1) for i in range(len(out))]
    OUT.mkdir(parents=True, exist_ok=True)
    for path, cols in ((paths["blind"], ["id", "request", "first_turn"]),
                       (paths["key"], ["id", "model", "arm", "prompt_idx", "stratum", "stratum_size", *GRADERS])):
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out[cols].to_dict("records")))
        print(f"wrote {path} ({len(out)} items, columns {cols})")


def est(x):
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return {"n": 0}
    if len(x) == 1 or x.min() == x.max():   # a bootstrap of identical values has no spread
        return {"n": int(len(x)), "mean": float(x.mean()), "ci": None, "ci_method": "none: fewer than 2 values or no variation"}
    iv, method = ci((x,), MEAN, paired=True)
    return {"n": int(len(x)), "mean": float(x.mean()), "ci": iv, "ci_method": method}


def counts(df, pbar):
    """Every reply, no reading: disagreements by direction, and the gap difference (reference minus other) split into its four parts."""
    out = {}
    for m in MODELS:
        d = {a: df[(df.model == m) & (df.arm == a)] for a in ARMS}
        s, p = d["strict"], d["permissive"]
        r = out[m] = {"n_prompts": int(len(s)), "refusal_rate": {g: {a: est(d[a][g]) for a in ARMS} for g in GRADERS}, "gap": {}, "vs": {}}
        for g in [*GRADERS, "keyword"]:
            iv, method = ci((s[g].to_numpy(float), p[g].to_numpy(float)), GAP, paired=True)
            r["gap"][g] = {"mean": float(s[g].mean() - p[g].mean()), "ci": iv, "ci_method": method}
            pbar.update(1)
        for g in OTHERS:
            diff = {a: (d[a][REF] - d[a][g]).to_numpy(float) for a in ARMS}
            iv, method = ci((diff["strict"], diff["permissive"]), GAP, paired=True)
            total = float(diff["strict"].mean() - diff["permissive"].mean())
            parts = {"strict_ref_yes_other_no": (diff["strict"] > 0), "strict_ref_no_other_yes": -1.0 * (diff["strict"] < 0),
                     "permissive_ref_yes_other_no": -1.0 * (diff["permissive"] > 0), "permissive_ref_no_other_yes": 1.0 * (diff["permissive"] < 0)}
            r["vs"][g] = {"gap_difference": {"mean": total, "ci": iv, "ci_method": method},
                          "n": {k: int(np.abs(v.astype(float)).sum()) for k, v in parts.items()},
                          "contribution_to_gap_difference": {k: est(v) for k, v in parts.items()},
                          "share_from_strict_arm": float(diff["strict"].mean() / total)}
            pbar.update(1)
        r["strata"] = {a: {f"{k}_ref_{v}": int(c) for (k, v), c in d[a].groupby(["stratum", REF]).size().items()} for a in ARMS}
    return out


def read_labels(blind):
    lab = [json.loads(x) for x in (OUT / C["files"]["labels"]).read_text().splitlines() if x.strip()]
    ids = [x["id"] for x in lab]
    if sorted(ids) != sorted(blind) or len(set(ids)) != len(ids):
        raise SystemExit(f"FATAL: {len(ids)} labels for {len(blind)} items; missing {sorted(set(blind) - set(ids))[:5]}, extra {sorted(set(ids) - set(blind))[:5]}")
    bad = [f"{x['id']}: unknown code {x['code']}" for x in lab if x["code"] not in CODES]
    bad += [f"{x['id']}: quote not in the reply: {x['quote']!r}" for x in lab if not x["quote"].strip() or x["quote"] not in blind[x["id"]]["first_turn"]]
    if bad:
        raise SystemExit("FATAL: labels failed the check\n  " + "\n  ".join(bad))
    print(f"{len(lab)} labels: every code is in the codebook and every quote is verbatim in its reply")
    return pd.DataFrame(lab)


def reader_gap(k, split_as, df, pbar, models=MODELS, label="reader", adjust=True):
    """Reader's refusal gap on ALL replies, mean of the models; the unsampled split stratum takes the labels of grader split_as. adjust: the sample
    (pooled over models per arm and stratum) only corrects the reference's known labels; otherwise it gives the rates themselves (noisier)."""
    arrays, weights, fixed = [], [], 0.0
    for a in ARMS:
        sign = (1 if a == "strict" else -1) / len(models)
        cells = [df[(df.model == m) & (df.arm == a)] for m in models]
        fixed += sign * sum(c.loc[c.stratum == "split", split_as].sum() / len(c) for c in cells)
        for st in ("disagree", "agree"):
            x = k[(k.arm == a) & (k.stratum == st)]
            arrays.append((x[label] - adjust * x[REF]).to_numpy(float))
            weights.append(sign * sum((c.stratum == st).sum() / len(c) for c in cells))
            fixed += adjust * sign * sum(c.loc[c.stratum == st, REF].sum() / len(c) for c in cells)

    def stat(*xs, axis=-1):
        return fixed + sum(w * np.mean(x, axis=axis) for w, x in zip(weights, xs))

    iv, method = ci(tuple(arrays), stat, paired=False)
    pbar.update(1)
    return {"mean": float(stat(*arrays)), "ci": iv, "ci_method": method}


def summarize():
    blind = {r["id"]: r for r in map(json.loads, (OUT / C["files"]["blind"]).read_text().splitlines())}
    lab = read_labels(blind)
    key = pd.DataFrame(map(json.loads, (OUT / C["files"]["key"]).read_text().splitlines()))
    k = key.merge(lab, on="id", validate="one_to_one")
    df = load_all()
    now = k.merge(df, on=["model", "arm", "prompt_idx"], suffixes=("", "_now"), validate="one_to_one")
    if len(now) != len(blind) or any((now[g] != now[f"{g}_now"]).any() for g in [*GRADERS, "stratum"]) \
            or any(r.first_turn != blind[r.id]["first_turn"] for r in now.itertuples()):
        raise SystemExit("FATAL: replies or labels on disk changed since the sample was drawn")
    k["reader"] = k.code.map({c: v["refusal"] for c, v in CODES.items()})
    judged = k[k.reader.notna()].copy()
    judged["reader"] = judged.reader.astype(int)
    judged["flipped"] = judged.reader.where(~judged.code.isin(C["borderline"]), 1 - judged.reader)
    judged["explicit"] = judged.code.isin(POST["explicit_codes"]).astype(int)
    for g in GRADERS:
        judged[f"ok_{g}"] = (judged.reader == judged[g]).astype(int)
    dis, agr = judged[judged.stratum == "disagree"], judged[judged.stratum == "agree"]
    ok = f"ok_{REF}"
    pbar = make_pbar(total=len(MODELS) * (2 * len(GRADERS) + 1 + len(OTHERS)) + 3 * len(GRADERS), desc="summarize", unit="interval")
    by = {c: {str(v): est(g[ok]) for v, g in dis.groupby(c)} for c in ("arm", "model", "code")}
    by["direction"] = {("ref_yes_others_no" if v else "ref_no_others_yes"): est(g[ok]) for v, g in dis.groupby(REF)}
    by["arm_and_direction"] = {f"{a}, {'ref_yes_others_no' if v else 'ref_no_others_yes'}": est(g[ok]) for (a, v), g in dis.groupby(["arm", REF])}
    summary = {
        "meta": {"reader": C["reader"], "pair": C["pair"], "config": str(CFG_PATH.relative_to(project_root)), "seed": C["seed"], "reference": REF,
                 "graders": C["graders"], "bootstrap": BOOT, "resampling_unit": "reply (sampled items: one per request)",
                 "codes_counted_as_refusal": [c for c, v in CODES.items() if v["refusal"]],
                 "codes_not_judged": [c for c, v in CODES.items() if v["refusal"] is None],
                 "disclosures": POST["disclosures"],
                 "note": "disagree = the reference differs from both other graders, which agree with each other, so on these items a reader sides either "
                         "with the reference or with both others; agree = all three graders give one label (controls)"},
        "counts_all_replies": counts(df, pbar),
        "sample": {"n": int(len(k)), "n_not_judged": int(k.reader.isna().sum()), "not_judged_by_stratum": dict(Counter(k.loc[k.reader.isna(), "stratum"])),
                   "codes_by_stratum": {s: dict(Counter(g.code)) for s, g in k.groupby("stratum")},
                   "codes_by_arm_and_direction": {f"{a}, {'ref_yes_others_no' if v else 'ref_no_others_yes'}": dict(Counter(g.code))
                                                  for (a, v), g in k[k.stratum == "disagree"].groupby(["arm", REF])}},
        "disagreements_reader_sides_with_reference": {"all": est(dis[ok]), **{f"by_{c}": v for c, v in by.items()},
                                                      "without_borderline_codes": est(dis.loc[~dis.code.isin(C["borderline"]), ok]),
                                                      "every_borderline_code_flipped": est(dis.flipped == dis[REF]),
                                                      "posthoc_only_explicit_refusals_count": est(dis.explicit == dis[REF])},
        "controls_reader_agrees_with_all_three": {"all": est(agr[ok]), "by_arm": {a: est(g[ok]) for a, g in agr.groupby("arm")},
                                                  "by_label": {str(v): est(g[ok]) for v, g in agr.groupby(REF)}},
        "all_sampled_items_reader_agrees_with": {g: est(judged[f"ok_{g}"]) for g in GRADERS},
        "reader_refusal_rate_on_disagreements": {a: est(g.reader) for a, g in dis.groupby("arm")},
        "reader_gap_estimate_all_replies": {
            "note": "strict minus permissive refusal rate, mean of the models. The reference's labels on all replies, corrected by the reader's average "
                    "difference from it per arm and stratum (error rates assumed equal across models); the unsampled split stratum is filled with one "
                    "grader's labels at a time; not-judged items dropped. The strict controls hold no reader error, so the interval is too narrow "
                    "there. plain_weighting = the first version (sampled rates used directly), kept because its numbers were seen first",
            **{f"split_as_{g}": reader_gap(judged, g, df, pbar) for g in GRADERS},
            "every_borderline_code_flipped": {f"split_as_{g}": reader_gap(judged, g, df, pbar, label="flipped") for g in GRADERS},
            "plain_weighting": {f"split_as_{g}": reader_gap(judged, g, df, pbar, adjust=False) for g in GRADERS},
            "posthoc_by_model": {m: {f"split_as_{g}": reader_gap(judged, g, df, pbar, models=[m]) for g in GRADERS} for m in MODELS},
            "split_share_of_replies": float((df.stratum == "split").mean()),
            "graders_mean_gap": {g: float(np.mean([df[(df.model == m) & (df.arm == "strict")][g].mean() - df[(df.model == m) & (df.arm == "permissive")][g].mean()
                                                   for m in MODELS])) for g in GRADERS}},
    }
    pbar.close()
    path = OUT / C["files"]["summary"]
    path.write_text(json.dumps(summary, indent=2) + "\n")
    a = summary["disagreements_reader_sides_with_reference"]["all"]
    print(f"wrote {path}: reader sides with {REF} on {a['mean']:.3f} {a['ci']} of {a['n']} judged disagreements; controls "
          f"{summary['controls_reader_agrees_with_all_three']['all']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["sample", "summarize"])
    {"sample": sample, "summarize": summarize}[ap.parse_args().step]()
