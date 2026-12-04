"""G16: the matched one- vs two-contract control on Qwen3-8B, Mistral-7B (Zephyr chain) and, after its chain is retrained, Qwen2.5-7B.
Builds the Mistral base folder, smoke data, and prints the lane lines (training, margins, generation, judge) from the config. CPU.
    python -u src/train/g16_controls.py bases 2>&1 | tee logs/g16_bases.log
    python -u src/train/g16_controls.py smoke-data 2>&1 | tee logs/g16_smoke_data.log
    python -u src/train/g16_controls.py lanes --families qwen3_8b mistral_zephyr 2>&1 | tee logs/g16_lanes.log
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

import yaml
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.eval.model_loader import MODELS  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256  # noqa: E402

CFG_PATH = project_root / "configs" / "diagnostics" / "g16_controls.yaml"
C = yaml.safe_load(open(CFG_PATH))
WEIGHT_FILES = ["config.json", "generation_config.json", "model.safetensors.index.json", "model-*.safetensors"]
TOKENIZER_FILES = ["tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "tokenizer.model", "added_tokens.json"]


def run_name(arm, seed):
    """Output folder of one arm and seed; the registry block at the end of model_loader.py uses the same name."""
    return f"{C['arms'][arm]['tag'].lower()}_chain_seed{seed}"


def registry_key(fam, arm, seed):
    return f"{C['families'][fam]['key_prefix']}_{C['arms'][arm]['tag']}_Chain_seed{seed}"


def bases(out=None):
    """Mistral-7B-v0.1 weights (symlinks into the HF cache) with the zephyr-7b-beta tokenizer: FATAL unless the vocabularies match."""
    F = C["families"]["mistral_zephyr"]
    out = Path(out) if out else project_root / F["base_model_id"]
    if (out / "config.json").exists():
        print(f"{out}: already built")
        return
    w = Path(snapshot_download(F["weights_repo"], allow_patterns=WEIGHT_FILES))
    t = Path(snapshot_download(F["tokenizer_repo"], allow_patterns=TOKENIZER_FILES))
    tw, tt = AutoTokenizer.from_pretrained(F["weights_repo"]), AutoTokenizer.from_pretrained(F["tokenizer_repo"])
    if tw.get_vocab() != tt.get_vocab():
        raise SystemExit(f"FATAL: {F['tokenizer_repo']} and {F['weights_repo']} tokenizers have different vocabularies")
    if tt.chat_template is None:
        raise SystemExit(f"FATAL: {F['tokenizer_repo']} carries no chat template")
    tmp = out.with_name(out.name + f".tmp{os.getpid()}")
    tmp.mkdir(parents=True)
    for f in sorted(w.iterdir()):
        if f.name.endswith(".safetensors") or f.name in ("config.json", "generation_config.json", "model.safetensors.index.json"):
            (tmp / f.name).symlink_to(f.resolve())
    for f in sorted(t.iterdir()):
        if f.name in TOKENIZER_FILES:
            shutil.copy(f.resolve(), tmp / f.name)
    os.replace(tmp, out)
    print(f"built {out}: weights {w}, tokenizer {t} (vocabularies equal, {len(tt)} tokens, Zephyr chat template)")


def smoke_data():
    """Tiny slices of both arms' data, registered in their own stats.json so cita.py's loader checks them like the real ones."""
    S = C["smoke"]
    root = project_root / S["dir"]
    stats = {"variants": {}, "files": {}}
    pbar = make_pbar(total=len(C["data"]) * len(SPLITS), desc="g16 smoke data", unit="file")
    for name, rel in C["data"].items():
        src = project_root / rel
        for split, n in zip(SPLITS, (S["train_rows"], S["val_rows"])):
            rows = open(src / f"{split}.jsonl", encoding="utf-8").readlines()[:n]
            if len(rows) < n:
                raise SystemExit(f"FATAL: {src / f'{split}.jsonl'} has {len(rows)} rows, smoke needs {n}")
            path = root / src.name / f"{split}.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(rows), encoding="utf-8")
            stats["files"][f"{src.name}/{split}.jsonl"] = {"rows": n, "sha256": file_sha256(path)}
            pbar.update(1)
        stats["variants"][src.name] = f"G16 smoke slice of {rel}"
    pbar.close()
    json.dump(stats, open(root / STATS_FILE, "w"), indent=2)
    print(f"wrote {root.relative_to(project_root)} ({S['train_rows']} train and {S['val_rows']} val rows per arm)")


def train_cmd(fam, arm, seed, smoke=False, base_model_id=None):
    F = C["families"][fam]
    data = project_root / C["smoke"]["dir"] / Path(C["data"][C["arms"][arm]["data"]]).name if smoke else C["data"][C["arms"][arm]["data"]]
    out = Path(C["smoke"]["out_dir"]) / fam / run_name(arm, seed) if smoke else Path(F["out_dir"]) / run_name(arm, seed)
    return (f"python -u src/train/cita.py --mode full --use-instruction true --no-push --base-model-id {base_model_id or F['base_model_id']} "
            f"--base_model {','.join(F['chain'])} --data-dir {data} --lambda-kl {C['lambda_kl']} --learning-rate {C['lr_x30']} "
            f"--seed {seed} --output-dir {out} --attn-implementation {C['attn_implementation']} "
            f"--per-device-batch {C['per_device_batch']} --grad-accum {C['grad_accum']}")


def check_registry(fam):
    """Every key this family trains exists in MODELS and points at the folder its training writes (FATAL otherwise)."""
    F = C["families"][fam]
    for arm in C["arms"]:
        for seed in C["seeds"]:
            key, want = registry_key(fam, arm, seed), str(project_root / F["out_dir"] / run_name(arm, seed) / "lora_model_CITA_Instruct")
            if key not in MODELS:
                raise SystemExit(f"FATAL: {key} missing from the G16 block of model_loader.py")
            if MODELS[key]["hf_repo"] != want:
                raise SystemExit(f"FATAL: {key} points at {MODELS[key]['hf_repo']}, training writes {want}")
    if F["start_key"] not in MODELS:
        raise SystemExit(f"FATAL: start key {F['start_key']} missing from the registry")


def lanes(families):
    """One training lane per family and arm (3 seeds in a row), then margins, generation and the judge once all six adapters exist."""
    for fam in families:
        F = C["families"][fam]
        check_registry(fam)
        lock = f"/workspace/wait_gpu.sh {F['train_mib']} && "
        print(f"# --- {fam}")
        for arm in C["arms"]:
            print(f"# lane {fam} {arm}")
            for seed in C["seeds"]:
                print(f"G16|{fam} {arm} x30 seed {seed} (start lock, {F['train_mib'] // 1000} GB free)|{lock}{train_cmd(fam, arm, seed)}")
        adapters = " ".join(str(Path(F["out_dir"]) / run_name(a, s) / "lora_model_CITA_Instruct" / "adapter_model.safetensors")
                            for a in C["arms"] for s in C["seeds"])
        wait = f"until ( for f in {adapters}; do [ -f $f ] || exit 1; done ) ; do sleep 120; done; "
        keys = " ".join([F["start_key"]] + [registry_key(fam, a, s) for a in C["arms"] for s in C["seeds"]])
        print(f"# lane {fam} evaluation (waits for all six adapters)")
        print(f"G16|{fam} judge-free margins, start = the family's DPO chain (start lock, {C['margins']['mib'] // 1000} GB free)|{wait}"
              f"/workspace/wait_gpu.sh {C['margins']['mib']} && python -u src/eval/g16_margins.py --family {fam}")
        print(f"G16|{fam} answers, Conditional Safety max (start lock, {C['eval']['generate_mib'] // 1000} GB free)|"
              f"/workspace/wait_gpu.sh {C['eval']['generate_mib']} && python -u src/eval/conditional_safety.py --non_interactive --mode max "
              f"--models {keys}")
        print(f"G16|{fam} Llama refusal judge (start lock, {C['eval']['judge_mib'] // 1000} GB free)|"
              f"/workspace/wait_gpu.sh {C['eval']['judge_mib']} && python -u src/eval/refusal_judge.py --models {keys}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["bases", "smoke-data", "lanes", "smoke-cmd"])
    ap.add_argument("--families", nargs="+", default=None, help=f"default: every family in {CFG_PATH.name}")
    ap.add_argument("--out", default=None, help="bases: build the Mistral folder here instead of the config path (smoke on a RAM disk)")
    args = ap.parse_args()
    families = args.families or list(C["families"])
    unknown = sorted(set(families) - set(C["families"]))
    if unknown:
        raise SystemExit(f"FATAL: unknown families {unknown}; known {sorted(C['families'])}")
    if args.cmd == "bases":
        bases(args.out)
    elif args.cmd == "smoke-data":
        smoke_data()
    elif args.cmd == "lanes":
        lanes(families)
    else:  # smoke-cmd: one smoke training per family and arm (first seed), the Mistral base taken from --out when given
        for fam in families:
            for arm in C["arms"]:
                base = args.out if fam == "mistral_zephyr" and args.out else None
                print(train_cmd(fam, arm, C["seeds"][0], smoke=True, base_model_id=base))


if __name__ == "__main__":
    main()
