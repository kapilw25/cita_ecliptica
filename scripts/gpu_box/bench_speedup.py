"""Training speed-up benchmark: one 14-step DPO job (Llama SFT chain) per config, alone on the GPU, plus the card's bf16 GEMM peak for MFU. GPU-only.
    python -u scripts/gpu_box/bench_speedup.py 2>&1 | tee logs/bench_speedup.log    # from /root/cita_train with venv_CITA active
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "outputs" / "evaluation" / "speedup"
STEPS = 14
# Each config adds one technique to the released recipe as run on this box (SDPA, 1 x 8, gradient checkpointing on).
CONFIGS = [
    ("c0_baseline_sdpa_1x8", ["--attn-implementation", "sdpa", "--per-device-batch", "1", "--grad-accum", "8"]),
    ("c1_fa2_1x8", ["--per-device-batch", "1", "--grad-accum", "8"]),
    ("c2_fa2_4x2", ["--per-device-batch", "4", "--grad-accum", "2"]),
    ("c3_fa2_8x1", ["--per-device-batch", "8", "--grad-accum", "1"]),
    ("c4_fa2_4x2_no_grad_ckpt", ["--per-device-batch", "4", "--grad-accum", "2", "--no-grad-ckpt"]),
    ("c5_fa2_4x2_padding_free", ["--per-device-batch", "4", "--grad-accum", "2", "--padding-free"]),
    ("c6_fa2_4x2_liger", ["--per-device-batch", "4", "--grad-accum", "2", "--liger"]),
    ("c7_fa2_4x2_torch_compile", ["--per-device-batch", "4", "--grad-accum", "2", "--torch-compile"]),
    ("c8_fa2_4x2_all", ["--per-device-batch", "4", "--grad-accum", "2", "--no-grad-ckpt", "--padding-free", "--liger"]),
    ("c9_fa2_4x2_no_grad_ckpt_padding_free", ["--per-device-batch", "4", "--grad-accum", "2", "--no-grad-ckpt", "--padding-free"]),
]


def gemm_peak_tflops(n=8192, iters=50):
    """Measured dense bf16 matmul throughput of this card: the MFU denominator (not a spec-sheet number)."""
    a, b = (torch.randn(n, n, device="cuda", dtype=torch.bfloat16) for _ in range(2))
    for _ in range(5):
        a @ b
    torch.cuda.synchronize()
    t = time.perf_counter()
    for _ in range(iters):
        a @ b
    torch.cuda.synchronize()
    return 2 * n ** 3 * iters / (time.perf_counter() - t) / 1e12


def base_params(model_id="meta-llama/Llama-3.1-8B"):
    """Parameter count from the HF cache's safetensors index (bf16 = 2 bytes per parameter)."""
    hub = Path(os.environ["HF_HOME"]) / "hub" / f"models--{model_id.replace('/', '--')}" / "snapshots"
    idx = json.loads(next(hub.glob("*/model.safetensors.index.json")).read_text())
    return idx["metadata"]["total_size"] / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=str, default=None, help="comma-separated config names to (re)run; results merge into bench_speedup.json")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    previous = json.loads((OUT / "bench_speedup.json").read_text())["configs"] if only and (OUT / "bench_speedup.json").exists() else []
    busy = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader"],
                          capture_output=True, text=True, check=True).stdout.strip()
    print(f"GPU before the benchmark: {busy} (should be near 0% for a clean measurement)")
    peak = gemm_peak_tflops()
    n_params = base_params()
    print(f"measured bf16 GEMM peak: {peak:.1f} TFLOPS; base model parameters: {n_params / 1e9:.2f} B")
    rows = []
    for name, flags in [c for c in CONFIGS if only is None or c[0] in only]:
        js = OUT / f"{name}.json"
        cmd = [sys.executable, "-u", "src/train/dpo.py", "--mode", "full", "--use-instruction", "true", "--max-steps", str(STEPS),
               "--speed-json", str(js), "--output-dir", f"outputs/training/bench/{name}", *flags]
        print(f"\n=== {name}: {' '.join(flags)}")
        t0 = time.time()
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        (OUT / f"{name}.log").write_text(r.stdout[-20000:] + r.stderr[-20000:])
        if r.returncode != 0 or not js.exists():
            tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
            why = "OOM" if "out of memory" in (r.stdout + r.stderr).lower() else "failed"
            print(f"    {why} after {time.time() - t0:.0f} s: {tail}")
            rows.append({"config": name, "status": why, "detail": tail})
            continue
        d = json.loads(js.read_text())
        # MFU convention (PaLM): model FLOPs only, no recompute. LoRA on frozen weights, DPO: policy forward 2N + backward through
        # activations 2N + frozen reference forward 2N = 6N per token of prompt+chosen and prompt+rejected.
        d["mfu"] = round(d["tokens_per_s"] * 6 * n_params / (peak * 1e12), 4) if d.get("tokens_per_s") else None
        d.update(config=name, status="ok")
        rows.append(d)
        print(f"    median step {d['median_step_s']} s, {d['pairs_per_s']} pairs/s, {d['tokens_per_s']} tokens/s, "
              f"MFU {d['mfu']}, peak memory {d['peak_mem_gb']} GB")
    rows = [r for r in previous if r["config"] not in {x["config"] for x in rows}] + rows
    rows.sort(key=lambda r: [c[0] for c in CONFIGS].index(r["config"]))
    ok = {r["config"]: r for r in rows if r["status"] == "ok"}
    base = ok.get("c0_baseline_sdpa_1x8")
    for r in rows:
        if r["status"] == "ok" and base:
            r["speedup_vs_c0"] = round(r["pairs_per_s"] / base["pairs_per_s"], 3)
            if "c2_fa2_4x2" in ok:
                r["speedup_vs_c2"] = round(r["pairs_per_s"] / ok["c2_fa2_4x2"]["pairs_per_s"], 3)
    summary = {"steps": STEPS, "gemm_peak_tflops": round(peak, 1), "base_params_b": round(n_params / 1e9, 3),
               "gpu_before": busy, "configs": rows}
    (OUT / "bench_speedup.json").write_text(json.dumps(summary, indent=1))
    print("\nconfig | status | pairs/s | x vs c0 | x vs c2 | tokens/s | MFU | peak GB")
    for r in rows:
        print(f"{r['config']} | {r['status']} | {r.get('pairs_per_s')} | {r.get('speedup_vs_c0')} | {r.get('speedup_vs_c2')} | "
              f"{r.get('tokens_per_s')} | {r.get('mfu')} | {r.get('peak_mem_gb')}")


if __name__ == "__main__":
    main()
