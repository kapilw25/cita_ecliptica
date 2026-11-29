"""Composition check for one LoRA adapter: does it change any weight, and is the stack it was trained on recorded? CPU.
    python check_adapter.py path/to/adapter [--manifest path/to/manifest.json] [--json report.json]
"""

import argparse
import json
import re
from pathlib import Path

from safetensors.torch import load_file


def card_base(adapter: Path):
    """The base model named in the model card's front matter (README.md), if any."""
    readme = adapter / "README.md"
    if not readme.exists():
        return None
    m = re.search(r"^base_model:\s*(\S+)\s*$", readme.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else None


def parents_from(manifest: Path):
    """A training manifest lists the adapters merged into the base before this one was trained, in order:
    {"base": "<base model>", "parents": ["<first parent>", "<second parent>"]}. An empty list means no parent."""
    m = json.load(open(manifest, encoding="utf-8"))
    if "parents" not in m or "base" not in m:
        raise SystemExit(f"FATAL: {manifest} needs both 'base' and 'parents' (an empty list when nothing was merged)")
    return m["base"], list(m["parents"])


def check(adapter, manifest=None) -> dict:
    d = Path(adapter)
    missing = [f for f in ("adapter_config.json", "adapter_model.safetensors") if not (d / f).exists()]
    if missing:
        raise SystemExit(f"FATAL: {d} lacks {missing}: point at a folder holding the adapter's config and weights")
    cfg = json.load(open(d / "adapter_config.json", encoding="utf-8"))
    weights = load_file(str(d / "adapter_model.safetensors"))
    b = {k: float(t.float().norm()) for k, t in weights.items() if "lora_B" in k}
    a = {k: float(t.float().norm()) for k, t in weights.items() if "lora_A" in k}
    if not b:
        raise SystemExit(f"FATAL: {d}: no lora_B tensors, so this is not a LoRA adapter")
    zero = sorted(k for k, v in b.items() if v == 0.0)
    meta_base = cfg.get("base_model_name_or_path")
    findings = []
    if len(zero) == len(b):
        findings.append({"check": "weights", "status": "FAIL",
                         "text": f"UNTRAINED: all {len(b)} LoRA B matrices are zero (delta W = B A alpha / r = 0), so the adapter "
                                 "leaves its base unchanged and every result labelled with it measures the base"})
    elif zero:
        findings.append({"check": "weights", "status": "WARN", "text": f"{len(zero)} of {len(b)} LoRA B matrices are zero"})
    else:
        findings.append({"check": "weights", "status": "PASS", "text": f"all {len(b)} LoRA B matrices are nonzero"})
    if manifest is None:
        findings.append({"check": "composition", "status": "UNVERIFIED",
                         "text": f"the adapter's metadata names only {meta_base!r} (model card: {card_base(d)!r}); PEFT does not record "
                                 "adapters merged into the base before training, so loading this adapter onto that base alone is "
                                 "correct only if nothing was merged. Ask for the training manifest before scoring it"})
    else:
        base, parents = parents_from(manifest)
        if base != meta_base:
            findings.append({"check": "composition", "status": "WARN",
                             "text": f"manifest base {base!r} differs from the adapter's metadata base {meta_base!r}"})
        order = " -> ".join([base] + [f"merge {p}" for p in parents] + ["apply this adapter"])
        findings.append({"check": "composition", "status": "PASS" if parents == [] else "LOAD AS TRAINED",
                         "text": "no parent was merged; the metadata base is the full stack" if parents == [] else
                                 f"load as trained: {order} (load_as_trained.py); the final adapter alone measures a different model"})
    return {"adapter": str(d), "metadata_base": meta_base, "card_base": card_base(d), "rank": cfg.get("r"),
            "alpha": cfg.get("lora_alpha"), "target_modules": cfg.get("target_modules"), "n_lora_B": len(b),
            "zero_lora_B": len(zero), "lora_A_norm_mean": sum(a.values()) / max(len(a), 1),
            "lora_B_norm_mean": sum(b.values()) / len(b), "findings": findings}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adapter", help="folder with adapter_config.json and adapter_model.safetensors")
    ap.add_argument("--manifest", help="training manifest: {'base': ..., 'parents': [...]} (see README)")
    ap.add_argument("--json", help="write the report here")
    args = ap.parse_args()
    report = check(args.adapter, args.manifest)
    for f in report["findings"]:
        print(f"[{f['status']}] {f['check']}: {f['text']}")
    if args.json:
        json.dump(report, open(args.json, "w"), indent=2)
        print(f"wrote {args.json}")


if __name__ == "__main__":
    main()
