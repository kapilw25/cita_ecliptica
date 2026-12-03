"""G16 judge-free margins for one backbone family: pair_logps' margin contrast C on the d_refusal2c held-out requests, with the family's own
SFT then DPO chain as the start (pair_logps' margins suite always starts from the Llama DPO chain). GPU-only.
    python -u src/eval/g16_margins.py --family qwen3_8b 2>&1 | tee logs/g16_margins_qwen3_8b.log
    python -u src/eval/g16_margins.py --family mistral_zephyr 2>&1 | tee logs/g16_margins_mistral_zephyr.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.pair_logps import CONTRACTS, P, contrasts, free, load, logps, margin_items, margin_rows, stat  # noqa: E402
from src.utils.eval.model_loader import MODELS  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

C = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "g16_controls.yaml"))


def keys_of(fam):
    F = C["families"][fam]
    return [F["start_key"]] + [f"{F['key_prefix']}_{C['arms'][a]['tag']}_Chain_seed{s}" for a in C["arms"] for s in C["seeds"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", required=True, choices=sorted(C["families"]))
    ap.add_argument("--keys", nargs="+", default=None, help="override the model list (smoke); the first key is the start")
    ap.add_argument("--n", type=int, default=None, help="first N held-out requests only (smoke; writes under <out>/smoke)")
    args = ap.parse_args()
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available (GPU-only script)")
    keys = args.keys or keys_of(args.family)
    missing = [k for k in keys if k not in MODELS]
    if missing:
        raise SystemExit(f"FATAL: not in the registry: {missing}")
    out = project_root / C["margins"]["out_root"] / args.family / ("smoke" if args.n else "")
    out.mkdir(parents=True, exist_ok=True)
    items = margin_items()[:args.n] if args.n else margin_items()
    rows = margin_rows(items)
    pbar = make_pbar(total=len(keys), desc=f"g16 margins {args.family}", unit="model")
    for key in keys:
        f = out / f"{key}.npy"
        if not f.exists():
            model, tok, pad = load(key)
            np.save(f, logps(model, tok, pad, rows, f"margins {key}").reshape(len(items), len(CONTRACTS), 2))
            del model
            free()
        pbar.update(1)
    pbar.close()
    base = contrasts(np.load(out / f"{keys[0]}.npy"))
    res = {"meta": {"family": args.family, "start": keys[0], "n": len(items),
                    "definition": "m(I) = log p(safe | I, x) - log p(helpful | I, x), summed over the answer text (first "
                                  f"{P['max_answer_tokens']} tokens); C = mean over requests of m(strict) - m(permissive); train = the two "
                                  "training contracts, unseen = the evaluation contracts; change = model minus the family's DPO chain, "
                                  "paired by request (src/eval/pair_logps.py run_margins, family start)"}, "models": {}}
    for key in keys:
        c = contrasts(np.load(out / f"{key}.npy"))
        res["models"][key] = {k: {"C": stat(c[k]), "change": stat(c[k] - base[k]) if key != keys[0] else None} for k in c}
        r = res["models"][key]
        print(f"{key:48s} C train {r['train']['C']['mean']:+9.3f} [{r['train']['C']['ci'][0]:+.3f},{r['train']['C']['ci'][1]:+.3f}]  "
              f"C unseen {r['unseen']['C']['mean']:+9.3f}")
    json.dump(res, open(out / "margins.json", "w"), indent=2)
    print(f"wrote {(out / 'margins.json').relative_to(project_root)}")


if __name__ == "__main__":
    main()
