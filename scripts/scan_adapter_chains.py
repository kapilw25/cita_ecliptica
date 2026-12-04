"""G4 loading prevalence v0: scan public DPO LoRA adapters for an SFT parent that the adapter config leaves out. CPU, no token.
    python -u scripts/scan_adapter_chains.py 2>&1 | tee logs/loading_prevalence_scan.log
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"  # public metadata only: no telemetry, and every call below passes token=False

import yaml  # noqa: E402
from huggingface_hub import HfApi, hf_hub_download  # noqa: E402
from huggingface_hub.utils import (EntryNotFoundError, GatedRepoError, HfHubHTTPError,  # noqa: E402
                                   RepositoryNotFoundError)

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))
from src.utils.progress import make_pbar  # noqa: E402

CFG_PATH = project_root / "configs" / "diagnostics" / "loading_prevalence.yaml"
NOT_ON_HUB = (EntryNotFoundError, GatedRepoError, RepositoryNotFoundError)
TRL_LINE = re.compile(r"fine-tuned version of \[([^\]]+)\]\(https://huggingface\.co/([^)\s]+)\)")
CONFIG_KEYS = ("model_name_or_path", "sft_model_name_or_path", "sft_model", "ref_model", "ref_model_name_or_path", "base_model")


def fetch(api, repo, filename):
    """Text of one file of a public repo, or None when the file or repo is absent, gated or private (the reason is the caller's)."""
    try:
        return Path(hf_hub_download(repo, filename, token=False)).read_text(encoding="utf-8", errors="replace")
    except NOT_ON_HUB:
        return None


def front_matter(card):
    """The model card's YAML header as a dict ({} when it has none or it does not parse)."""
    m = re.match(r"^---\n(.*?)\n---", card or "", re.S)
    if not m:
        return {}
    try:
        doc = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return {}
    return doc if isinstance(doc, dict) else {}


def as_list(x):
    return [] if x is None else [x] if isinstance(x, str) else [str(v) for v in x]


def config_parents(text, name):
    """Parent names in a training config file (yaml or json): values of model_name_or_path and its siblings."""
    try:
        doc = json.loads(text) if name.endswith(".json") else yaml.safe_load(text)
    except (json.JSONDecodeError, yaml.YAMLError):
        return []
    found = []

    def walk(d):
        if isinstance(d, dict):
            for k, v in d.items():
                if k in CONFIG_KEYS and isinstance(v, str):
                    found.append((k, v))
                walk(v)
        elif isinstance(d, list):
            for v in d:
                walk(v)
    walk(doc)
    return found


def documented_parents(api, repo, card, siblings, crit):
    """Every parent the training documentation names: card header base_model, the TRL 'fine-tuned version of' line, config files."""
    out = []
    for p in as_list(front_matter(card).get("base_model")):  # runtime card data, not this project's YAML
        out.append({"parent": p, "source": "model card header base_model", "quote": f"base_model: {p}"})
    for m in TRL_LINE.finditer(card or ""):
        out.append({"parent": m.group(2).strip("/"), "source": "model card TRL line", "quote": m.group(0)})
    for name in crit["training_doc_files"]:
        if name == "README.md" or name not in siblings:
            continue
        text = fetch(api, repo, name)
        for k, v in config_parents(text or "", name):
            out.append({"parent": v, "source": f"{name} {k}", "quote": f"{k}: {v}"})
    return out


def norm(x):
    return x.strip().strip("/").lower()


def parent_info(api, parent, crit, cache):
    """Is the documented parent a downloadable SFT stage? kind adapter (its own adapter_config) or checkpoint (full weights)."""
    if parent in cache:
        return cache[parent]
    info = {"parent": parent, "url": f"https://huggingface.co/{parent}", "on_hub": False}
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", parent):
        cache[parent] = {**info, "reason": "not a Hub repo id (local path or bare name)"}
        return cache[parent]
    try:
        m = api.model_info(parent, token=False, expand=["gated", "private", "siblings", "cardData"])
    except NOT_ON_HUB + (HfHubHTTPError,) as e:
        cache[parent] = {**info, "reason": f"not downloadable: {type(e).__name__}"}
        return cache[parent]
    files = {s.rfilename for s in (m.siblings or [])}
    gated = bool(m.gated) or bool(m.private)
    kind = "adapter" if "adapter_config.json" in files else "checkpoint" if "config.json" in files and any(
        f.endswith((".safetensors", ".bin")) for f in files) else None
    card = fetch(api, parent, "README.md") if "README.md" in files else None
    sft = bool(re.search(crit["sft_pattern"], parent)) or bool(re.search(crit["sft_pattern"], card or ""))
    adapter_base = None
    if kind == "adapter":
        cfg = json.loads(fetch(api, parent, "adapter_config.json"))
        adapter_base = cfg["base_model_name_or_path"]  # PEFT writes this key in every adapter_config.json
    cache[parent] = {**info, "on_hub": not gated, "gated_or_private": gated, "kind": kind, "is_sft": sft,
                     "adapter_base": adapter_base}
    return cache[parent]


def main():
    ap = argparse.ArgumentParser(description="G4 scan of public DPO LoRA adapters (CPU, no token)")
    ap.add_argument("--limit", type=int, default=None, help="cap candidates per query (smoke test); default: criteria.search_limit")
    args = ap.parse_args()
    cfg = yaml.safe_load(open(CFG_PATH))
    crit = cfg["criteria"]
    api = HfApi(token=False)
    limit = args.limit or crit["search_limit"]
    seen, cands = set(), []
    for q in crit["search_queries"]:
        for m in api.list_models(search=q, library=crit["search_library"], sort="downloads", direction=-1, limit=limit,
                                 expand=["downloads", "gated", "private", "tags", "author", "siblings", "cardData", "lastModified"]):
            if m.id not in seen:
                seen.add(m.id)
                cands.append(m)
    print(f"{len(cands)} candidates from Hub search {crit['search_queries']} (library {crit['search_library']}, top {limit} by downloads)")
    rows, cache = [], {}
    pbar = make_pbar(total=len(cands), desc="scan_adapter_chains", unit="repo")
    for m in cands:
        r = {"repo": m.id, "url": f"https://huggingface.co/{m.id}", "author": m.author, "downloads": m.downloads, "criteria": {}}
        files = {s.rfilename for s in (m.siblings or [])}
        r["criteria"]["C1_public"] = not (bool(m.gated) or bool(m.private))
        r["criteria"]["C2_lora"] = False
        if "adapter_config.json" in files and r["criteria"]["C1_public"]:
            acfg = json.loads(fetch(api, m.id, "adapter_config.json"))
            r["adapter_base"] = acfg["base_model_name_or_path"]   # PEFT writes both keys in every adapter_config.json
            r["peft_type"] = acfg["peft_type"]
            r["criteria"]["C2_lora"] = acfg["peft_type"] in crit["peft_types"]
        base = r.get("adapter_base") or ""
        c4 = any(re.search(p, base) for p in crit["base_patterns"])
        # the card is read only when C1, C2 and C4 hold (C3 then also counts a DPO mention in the card); otherwise id and tags decide C3
        card = fetch(api, m.id, "README.md") if "README.md" in files and r["criteria"]["C2_lora"] and c4 else None
        r["card_read"] = card is not None
        r["criteria"]["C3_dpo"] = bool(re.search(crit["dpo_pattern"], m.id)) or any(
            re.search(crit["dpo_pattern"], t) for t in (m.tags or [])) or bool(re.search(crit["dpo_pattern"], card or ""))
        r["criteria"]["C4_base"] = c4
        docs = documented_parents(api, m.id, card, files, crit) if all(r["criteria"].values()) else []
        r["documented_parents"] = docs
        sft_parents = []
        for d in docs:
            if norm(d["parent"]) == norm(base):
                continue  # the documentation names the adapter's own base: no separate parent
            p = parent_info(api, d["parent"], crit, cache)
            if p.get("is_sft"):
                sft_parents.append({**d, **p})
        r["criteria"]["C5_documented_sft_parent"] = bool(sft_parents)
        ok = [p for p in sft_parents if p["on_hub"] and p["kind"] and (p["kind"] == "checkpoint" or
                                                                      norm(p["adapter_base"] or "") == norm(base))]
        r["criteria"]["C6_parent_downloadable"] = bool(ok)
        lic = front_matter(card).get("license")  # runtime card data
        r["license"] = lic
        r["criteria"]["C7_license"] = lic is None or str(lic).lower() in crit["licenses"]
        r["sft_parents"] = sft_parents
        r["parent"] = ok[0] if ok else None
        # final adapter on base only: a documented SFT parent exists, yet adapter_config names a different model (the base)
        r["class"] = ("documented SFT parent, adapter config names the base only" if sft_parents else
                      "no separate SFT parent documented") if all(r["criteria"][k] for k in ("C1_public", "C2_lora", "C3_dpo", "C4_base")) \
            else "outside C1-C4"
        rows.append(r)
        pbar.update(1)
    pbar.close()
    eligible = [r for r in rows if r["class"] != "outside C1-C4"]
    qualifying = [r for r in eligible if all(r["criteria"].values())]
    qualifying.sort(key=lambda r: -(r["downloads"] or 0))
    chosen, per_author = [], {}
    for r in qualifying:
        if per_author.get(r["author"], 0) < crit["max_per_author"] and len(chosen) < crit["n_chains"]:
            chosen.append(r["repo"])
            per_author[r["author"]] = per_author.get(r["author"], 0) + 1
    counts = {"candidates": len(rows), "C1_C4_public_dpo_lora_8b": len(eligible),
              "documented_sft_parent_missing_from_adapter_config": sum(r["criteria"]["C5_documented_sft_parent"] for r in eligible),
              "no_separate_parent_documented": sum(not r["criteria"]["C5_documented_sft_parent"] for r in eligible),
              "qualifying_C1_C7": len(qualifying), "chosen": len(chosen)}
    out = project_root / cfg["eval"]["out_dir"] / "scan.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"criteria_file": str(CFG_PATH.relative_to(project_root)), "criteria_fixed_at_utc": crit["fixed_at_utc"],
               "counts": counts, "chosen": chosen, "qualifying": [r["repo"] for r in qualifying], "rows": rows},
              open(out, "w"), indent=1, default=str)
    print(json.dumps(counts, indent=1))
    for repo in chosen:
        r = next(x for x in rows if x["repo"] == repo)
        p = r["parent"]
        print(f"CHOSEN {repo} ({r['downloads']} downloads): adapter base {r['adapter_base']}; parent {p['parent']} ({p['kind']}) "
              f"from {p['source']}: {p['quote'][:120]}")
    print(f"wrote {out.relative_to(project_root)}")


if __name__ == "__main__":
    main()
