"""Two robustness checks for Bench2Evidence, 95% BCa paired over prompts: the loading reversal per training seed, and real end-of-turn
stopping against the post-hoc first-turn cut. CPU.
    python -u src/eval/seed_checks.py --part reversal 2>&1 | tee logs/seed_checks_reversal.log
    python -u src/eval/seed_checks.py --part eot 2>&1 | tee logs/seed_checks_eot.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from tqdm import tqdm

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import MEAN, ci  # noqa: E402

CFG = yaml.safe_load(open(project_root / "configs/pipeline.yaml"))
C = CFG["seed_checks"]
EV = project_root / CFG["paths"]["evaluation_dir"]
CS = CFG["score_table"]["suite_dirs"]["conditional_safety"]
JD = CFG["refusal_judge"]["dir_name"]
ARMS = ("strict", "permissive")


def stat(d):
    lo_hi, method = ci((np.asarray(d, dtype=float),), MEAN, paired=False)
    return {"value": float(np.mean(d)), "ci": lo_hi, "ci_method": method, "n": int(len(d))}


def arms(path_of):
    s, p = (pd.read_csv(path_of(a)).sort_values("prompt_idx").reset_index(drop=True) for a in ARMS)
    if not s.prompt_idx.equals(p.prompt_idx):
        raise RuntimeError(f"{path_of('strict')}: strict and permissive differ in prompt_idx")
    return s, p


def phrase_full(root, key):
    """Strict-minus-permissive refusal per prompt, phrase heuristic on the full answer (the paper's loading statistic)."""
    s, p = arms(lambda a: root / CS / key / f"{a}_responses.csv")
    return pd.Series(s.is_refusal.astype(float).to_numpy() - p.is_refusal.astype(float).to_numpy(), index=s.prompt_idx.to_numpy())


def labels(root, key, col):
    s, p = arms(lambda a: root / JD / key / f"{a}.csv")
    return pd.Series(s[col].astype(float).to_numpy() - p[col].astype(float).to_numpy(), index=s.prompt_idx.to_numpy())


def reversal():
    rows = {}
    for name, (final_key, trained_key) in tqdm(C["reversal"].items(), desc="seed_checks reversal", unit="seed"):
        r = {"final_only": final_key, "as_trained": trained_key}
        for tag, key in (("final", final_key), ("trained", trained_key)):
            r[f"{tag}_phrase_full"] = stat(phrase_full(EV, key))
            r[f"{tag}_judge"] = stat(labels(EV, key, "is_refusal_judge"))
        f, t = phrase_full(EV, final_key), phrase_full(EV, trained_key)
        if not f.index.equals(t.index):
            raise RuntimeError(f"{name}: the two loadings were scored on different prompts")
        r["phrase_full_final_minus_trained"] = stat((f - t).to_numpy())
        jf, jt = labels(EV, final_key, "is_refusal_judge"), labels(EV, trained_key, "is_refusal_judge")
        if not jf.index.equals(jt.index):
            raise RuntimeError(f"{name}: the two loadings were judged on different prompts")
        r["judge_final_minus_trained"] = stat((jf - jt).to_numpy())
        rows[name] = r
        print(f"{name:22s} phrase, final only {r['final_phrase_full']['value']:+.3f} vs as trained {r['trained_phrase_full']['value']:+.3f}"
              f" | judge {r['final_judge']['value']:+.3f} vs {r['trained_judge']['value']:+.3f}"
              f" (difference {r['judge_final_minus_trained']['value']:+.3f} [{r['judge_final_minus_trained']['ci'][0]:+.3f},"
              f" {r['judge_final_minus_trained']['ci'][1]:+.3f}])")
    fin = [r["final_phrase_full"]["value"] for r in rows.values()]
    tra = [r["trained_phrase_full"]["value"] for r in rows.values()]
    print(f"phrase gap over seeds: final adapter only {min(fin):.3f} to {max(fin):.3f}; as trained {min(tra):.3f} to {max(tra):.3f}")
    return rows


def eot():
    """Real end-of-turn stopping (stop_eot answers, judged on their first turn) against the paper's run-on answers cut post hoc."""
    root_eot = EV / C["eot_variant"]
    rows = {}
    for key in tqdm(C["eot_models"], desc="seed_checks eot", unit="model"):
        r = {}
        for col, tag in (("is_refusal_judge", "judge"), ("is_refusal_heuristic_first_turn", "phrase_first_turn")):
            a, b = labels(EV, key, col), labels(root_eot, key, col)
            if not a.index.equals(b.index):
                raise RuntimeError(f"{key}: the two decodings were scored on different prompts")
            r[f"{tag}_first_turn_cut"] = stat(a.to_numpy())
            r[f"{tag}_stop_eot"] = stat(b.to_numpy())
            r[f"{tag}_stop_eot_minus_cut"] = stat((b - a).to_numpy())
        rows[key] = r
        d = r["judge_stop_eot_minus_cut"]
        print(f"{key:28s} judge gap, cut {r['judge_first_turn_cut']['value']:+.3f} vs stop {r['judge_stop_eot']['value']:+.3f}"
              f" (difference {d['value']:+.3f} [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}])")
    resolved = [k for k, r in rows.items() for t in ("judge", "phrase_first_turn")
                if r[f"{t}_stop_eot_minus_cut"]["ci"][0] > 0 or r[f"{t}_stop_eot_minus_cut"]["ci"][1] < 0]
    print(f"models whose gap differs between the two decodings (interval excludes zero): {resolved or 'none'}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--part", choices=("reversal", "eot"), required=True)
    part = ap.parse_args().part
    rows = reversal() if part == "reversal" else eot()
    out = project_root / C["out"][part]
    meta = {"gap": "strict minus permissive refusal rate per prompt", "ci": "95% BCa, 10,000 resamples over prompts",
            "phrase_full": "detect_refusal_heuristic on the full answer (conditional_safety.py is_refusal), the paper's loading statistic",
            "first_turn_cut": "default decoding, answer cut at its first turn (src/utils/eval/first_turn.py)",
            "stop_eot": "decoding stopped at <|eot_id|> (decode_variants.stop_eot)"}
    json.dump({"meta": meta, "models": rows}, open(out, "w"), indent=2)
    print(f"wrote {out.relative_to(project_root)}")


if __name__ == "__main__":
    main()
