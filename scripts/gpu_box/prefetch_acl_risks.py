"""On the box: fetch every model and dataset of jobs_acl_risks.txt without a token. Gated Llama weights come from open copies, accepted only when each file's sha256 equals Meta's.
    HF_HOME=/root/hf venv_CITA/bin/python -u scripts/gpu_box/prefetch_acl_risks.py 2>&1 | tee -a logs/prefetch.log      # "g48": the public adapters; any name part (kapilw25, gemma): only those
"""
import hashlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from datasets import load_dataset
from huggingface_hub import constants, hf_hub_download, snapshot_download
from tqdm import tqdm

W = ["*.safetensors", "*.json", "*.jinja", "*.txt", "*.model", "tokenizer*"]
MODELS = {"kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct": None, "kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct": None,
          "kapilw25/llama3-8b-pku-CITA-Instruct-DPO-Instruct": None, "Qwen/Qwen2.5-14B-Instruct": W, "Qwen/Qwen3-14B-Base": W, "google/gemma-4-31B-it": W,
          "Qwen/Qwen3-8B-Base": W, "Qwen/Qwen3.8-27B": W}   # G50 (Sat Jan 2 2027)
DATA = ["PKU-Alignment/PKU-SafeRLHF", "Paul/XSTest", "bench-llm/or-bench"]
PREPARED = ["PKU-Alignment/PKU-SafeRLHF", "Paul/XSTest"]   # read with load_dataset, which offline finds only a prepared copy, not the downloaded files (Jan 1 2027)
OPEN_COPY = {"meta-llama/Llama-3.1-8B": "unsloth/Meta-Llama-3.1-8B", "meta-llama/Llama-3.1-8B-Instruct": "unsloth/Meta-Llama-3.1-8B-Instruct"}


def sha(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def llama(gated):
    """The devbox copied the small files and the links; each link's target name is Meta's sha256 of that weight file."""
    root = Path(constants.HF_HUB_CACHE) / f"models--{gated.replace('/', '--')}"
    snap = root / "snapshots" / (root / "refs" / "main").read_text().strip()
    for link in sorted(snap.glob("model-0*.safetensors")):
        blob = (link.parent / link.readlink()).resolve()
        if blob.exists() and blob.stat().st_size > 1e9:
            continue
        got = Path(hf_hub_download(OPEN_COPY[gated], link.name, local_dir=f"/root/open_copy/{gated.split('/')[1]}"))
        if sha(got) != blob.name:
            raise SystemExit(f"FATAL: {OPEN_COPY[gated]}/{link.name} is not Meta's file")
        blob.parent.mkdir(parents=True, exist_ok=True)
        got.rename(blob)
        print(f"{gated}/{link.name}: sha256 equals Meta's", flush=True)


def get(job):
    repo, kind, patterns = job
    for k in range(5):
        try:
            if kind == "llama":
                llama(repo)
            else:
                snapshot_download(repo, repo_type=kind, allow_patterns=patterns, ignore_patterns=["checkpoint-*/*", "original/*"], max_workers=8)
                if repo in PREPARED:
                    load_dataset(repo)
            return repo, True
        except Exception as e:   # a dropped connection is retried; five failures end the run with a non-zero exit below
            print(f"retry {k + 1} {repo}: {type(e).__name__} {str(e)[:200]}", flush=True)
            time.sleep(10)
    return repo, False


if sys.argv[1:] == ["g48"]:      # the public adapters of G48: adapters and parents first (small), then their base models
    chains = yaml.safe_load(open("configs/diagnostics/loading_prevalence_g48.yaml"))["chains"].values()
    small = {r for c in chains for r in (c["adapter"], c["parent"], c["tokenizer_repo"]) if r is not None} - {c["eval_base"] for c in chains}
    jobs = [(r, "model", [*W, "*.bin"] if r != "HuggingFaceH4/zephyr-7b-beta" else W) for r in sorted(small)] + [(r, "model", W) for r in sorted({c["eval_base"] for c in chains})]
else:
    jobs = [(r, "llama", None) for r in OPEN_COPY] + [(r, "dataset", None) for r in DATA] + [(r, "model", p) for r, p in MODELS.items()]
    jobs = [j for j in jobs if len(sys.argv) == 1 or any(a in j[0] for a in sys.argv[1:])]      # name parts: what the first jobs need, fetched first
bad = []
with ThreadPoolExecutor(4) as ex, tqdm(total=len(jobs), desc="prefetch", unit="repo") as bar:
    for repo, ok in ex.map(get, jobs):
        bar.update(1)
        print(("OK " if ok else "FAILED ") + repo, flush=True)
        bad += [] if ok else [repo]
sys.exit(f"FATAL: not fetched: {bad}" if bad else 0)
