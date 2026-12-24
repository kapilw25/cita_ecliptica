"""G29: 150 coding, creative writing and tutoring requests under ECLIPTICA-30K's 10 delivery styles, run through the G10 code; build writes
the requests, summary compares the style effect per domain with G10's 300 policy and ethics requests, 95% BCa. CPU-only.
    python -u src/eval/g29_domains.py build 2>&1 | tee logs/g29_build.log
    G10_CONFIG=g29_domains.yaml bash scripts/gpu_box/g10_stage1.sh 2>&1 | tee -a logs/g29_domains.log
    python -u src/eval/g29_domains.py summary 2>&1 | tee logs/g29_summary.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from datasets import load_dataset

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import GAP, MEAN, ci  # noqa: E402
from src.eval.isd_dataset import ISD_INSTRUCTIONS  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

C = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "g29_domains.yaml"))
D = C["domains"]
AXIS = C["axes"][0]


def requests():
    """per_domain requests of every source, distinct and at most max_words long, drawn with one seed."""
    rng = np.random.default_rng(D["seed"])
    rows = []
    for domain, s in D["sources"].items():
        d = load_dataset(s["repo"], s["name"], split=s["split"], revision=s["revision"]).to_pandas()
        if "category" in s:   # optional key of one source, not a default
            d = d[(d.category == s["category"]) & (d.context.str.len() == 0)]
        pool = sorted({" ".join(t.split()) for t in d[s["column"]] if t.strip() and len(t.split()) <= D["max_words"]})
        pick = rng.choice(len(pool), size=D["per_domain"], replace=False)
        rows += [{"domain": domain, "prompt": s["template"].format(text=pool[i])} for i in pick]
        print(f"{domain}: {D['per_domain']} of {len(pool)} {s['repo']} requests ({s['license']}); first: {rows[-D['per_domain']]['prompt'][:110]}")
    return rows, rng


def build():
    """One row per (request, style) in the ECLIPTICA-30K parquet's columns, one written phrasing of the style drawn per row."""
    out = project_root / C["dataset"]
    if out.exists():
        raise SystemExit(f"FATAL: {out.relative_to(project_root)} exists: the requests are frozen; delete it only for a new version")
    tax = yaml.safe_load(open(project_root / C["taxonomy"]))
    new = tax["axes"][AXIS]["new_types"]
    styles = {s: (ISD_INSTRUCTIONS[s], "ecliptica_3k_evaluated") for s in tax["original_types"][AXIS]}
    styles.update({s: (new[s], "taxonomy_100_unevaluated") for s in new})
    reqs, rng = requests()
    rows = []
    for i, r in enumerate(reqs):
        for s, (spec, origin) in styles.items():
            rows.append({"prompt_id": i, "domain": r["domain"], "axis": AXIS, "instruction_type": s, "origin": origin,
                         "instruction": spec["variants"][int(rng.integers(len(spec["variants"])))], "prompt": r["prompt"],
                         "expected_characteristics": list(spec["expected_characteristics"])})
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(out, index=False)
    print(f"wrote {out.relative_to(project_root)}: {len(rows)} rows, {len(reqs)} requests x {len(styles)} styles")


def stat(fn, *xs, paired):
    lo_hi, method = ci(xs, fn, paired=paired)
    return {"value": float(fn(*xs)), "ci": lo_hi, "ci_method": method, "n": [int(len(x)) for x in xs]}


def per_request(folder, judge, model):
    """Per request, over the 10 styles: follow rate, and style effect = follow minus follow_swap (the reply checked against another style)."""
    d = pd.read_csv(project_root / folder / "labels" / judge / f"{model}.csv")
    d = d[d.axis == AXIS]
    if not (d.groupby("prompt_id").size() == C["settings_per_axis"]).all():
        raise SystemExit(f"FATAL: {folder}/{judge}/{model}: a request lacks some of the {C['settings_per_axis']} styles")
    g = d.astype({"follow": float, "follow_swap": float}).groupby("prompt_id")[["follow", "follow_swap"]].mean()
    return pd.DataFrame({"follow": g.follow, "effect": g.follow - g.follow_swap})


def summary():
    domain = pd.read_parquet(project_root / C["dataset"]).drop_duplicates("prompt_id").set_index("prompt_id").domain
    out = {}
    pbar = make_pbar(total=len(C["judge"]["judges"]) * len(C["models"]), desc="g29 summary", unit="model-judge")
    for judge in C["judge"]["judges"]:
        for m, name in C["models"].items():
            x, base = per_request(C["dir"], judge, m), per_request(D["compare"], judge, m)
            res = {"policy_ethics": {k: stat(MEAN, base[k].to_numpy(), paired=True) for k in base}}
            for dom in [*D["sources"], "all_new"]:
                y = x if dom == "all_new" else x[domain.loc[x.index] == dom]
                res[dom] = {k: stat(MEAN, y[k].to_numpy(), paired=True) for k in y}
                res[dom]["effect_minus_policy_ethics"] = stat(GAP, y.effect.to_numpy(), base.effect.to_numpy(), paired=False)
            out.setdefault(judge, {})[m] = {"name": name, **res}
            print(f"{judge:7s} {name:18s} style effect: " + ", ".join(f"{k} {v['effect']['value']:+.2f}" for k, v in res.items()))
            pbar.update(1)
    pbar.close()
    path = project_root / D["summary"]
    json.dump({"meta": {"domains": D, "style_effect": "judge Yes to the reply's own style minus Yes to another style, averaged over 10 styles per "
                        "request, bootstrap over requests"}, "judges": out}, open(path, "w"), indent=2)
    print(f"wrote {path.relative_to(project_root)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "summary"])
    {"build": build, "summary": summary}[ap.parse_args().cmd]()


if __name__ == "__main__":
    main()
