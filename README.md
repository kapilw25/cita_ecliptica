# SwiPO (Switchable Preference Optimization), formerly CITA

Comparative study of SFT → DPO/PPO/GRPO → SwiPO training pipeline on Llama-3.1-8B.

> **Naming.** The method was called CITA (Contrastive Instruction-Tuned Alignment) in arXiv v1 (2601.06157) and is
> SwiPO from arXiv v2 and the AAAI-27 student abstract on. Code identifiers, checkpoint names and output directories
> (`CITA_Instruct`, `CITATrainer`, `outputs/training/CITA_*`) keep the old name; printed figure labels are renamed at
> save time via `plots.display_names` in `configs/pipeline.yaml`. Datasets: [ECLIPTICA-3k](https://huggingface.co/datasets/anonymousML123/ECLIPTICA-3k)
> (evaluated, 300 prompts x 10 types) and [ECLIPTICA-30k](https://huggingface.co/datasets/anonymousML123/ECLIPTICA-30k)
> (300 x 100 types; the 3k set is its `eval_3k` config; built by `src/eval/ecliptica_30k_build.py` from `configs/ecliptica_taxonomy_100.yaml`).

## Installation

**Tested:** Python 3.12, PyTorch 2.5.1+cu124, Flash-Attn 2.8.3, A100-80GB

### Environment 1: venv_CITA (SFT, DPO, PPO, CITA)

**Quick Setup (~2 min)**
```bash
chmod +x setup_env.sh
./setup_env.sh
source venv_CITA/bin/activate
```

**Manual Setup (if script fails)**
```bash
# 1. Create venv
python3.12 -m venv venv_CITA
source venv_CITA/bin/activate

# 2. Install PyTorch (MUST use --index-url for CUDA version)
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu124

# 3. Install requirements
pip install -r requirements.txt

# 4. Install flash-attn (choose one):
# Option A: Pre-built wheel (~30 sec)
curl -L -o fa.whl "https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3%2Bcu12torch2.5cxx11abiFALSE-cp312-cp312-linux_x86_64.whl"
mv fa.whl flash_attn-2.8.3+cu12torch2.5cxx11abiFALSE-cp312-cp312-linux_x86_64.whl
pip install flash_attn-2.8.3+cu12torch2.5cxx11abiFALSE-cp312-cp312-linux_x86_64.whl
rm flash_attn*.whl

# Option B: Build from source (~30-40 min, if Option A fails)
MAX_JOBS=4 pip install flash-attn --no-build-isolation --no-binary flash-attn

# 5. Verify
python -c "import torch, flash_attn; print(f'PyTorch: {torch.__version__}, Flash-Attn: {flash_attn.__version__}')"
```

### Environment 2: venv_GRPO (GRPO only - requires TRL 0.22.2)

**Quick Setup (~2 min)**
```bash
chmod +x setup_env_grpo.sh
./setup_env_grpo.sh
source venv_GRPO/bin/activate
```

**Manual Setup (if script fails)**
```bash
# 1. Create venv
python3.12 -m venv venv_GRPO
source venv_GRPO/bin/activate

# 2. Install PyTorch (MUST use --index-url for CUDA version)
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu124

# 3. Install requirements
pip install -r requirements_grpo.txt

# 4. Install TRL 0.22.2 with --no-deps (avoid transformers version conflict)
pip install --no-deps trl==0.22.2

# 5. Install flash-attn (pre-built wheel)
curl -L -o fa.whl "https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3%2Bcu12torch2.5cxx11abiFALSE-cp312-cp312-linux_x86_64.whl"
mv fa.whl flash_attn-2.8.3+cu12torch2.5cxx11abiFALSE-cp312-cp312-linux_x86_64.whl
pip install flash_attn-2.8.3+cu12torch2.5cxx11abiFALSE-cp312-cp312-linux_x86_64.whl
rm flash_attn*.whl

# 6. Verify
python -c "import torch, flash_attn; print(f'PyTorch: {torch.__version__}, Flash-Attn: {flash_attn.__version__}')"
```

## Training Commands

### Training Modes Summary

| Script | Micro | Sanity | Full |
|--------|-------|--------|------|
| SFT | N/A | ~13 min | ~43 min |
| DPO | N/A | ~31 min | ~103 min |
| PPO | ~1 hour | ~5 hours | ~17 hours |
| GRPO | ~30 min | ~3 hours | ~11 hours |
| CITA | N/A | ~36 min | ~120 min |

### 1. SFT (venv_CITA)
```bash
source venv_CITA/bin/activate

# SANITY: 0.3 epochs (~13 min)
python comparative_study/01a_SFT_Baseline/Llama3_BF16.py --mode sanity --use-instruction false
python comparative_study/01a_SFT_Baseline/Llama3_BF16.py --mode sanity --use-instruction true

# FULL: 1.0 epoch (~43 min)
python comparative_study/01a_SFT_Baseline/Llama3_BF16.py --mode full --use-instruction false
python comparative_study/01a_SFT_Baseline/Llama3_BF16.py --mode full --use-instruction true
```

### 2a. DPO (venv_CITA)
```bash
source venv_CITA/bin/activate

# SANITY: 0.3 epochs (~31 min)
python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode sanity --use-instruction false
python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode sanity --use-instruction true

# FULL: 1.0 epoch (~103 min)
python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode full --use-instruction false
python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode full --use-instruction true
```

### 2b. PPO (venv_CITA)
```bash
source venv_CITA/bin/activate

# MICRO: 0.05 epochs (~1 hour)
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode micro --use-instruction false
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode micro --use-instruction true

# SANITY: 0.3 epochs (~5 hours)
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode sanity --use-instruction false
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode sanity --use-instruction true

# FULL: 1.0 epoch (~17 hours) - use TMUX
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode full --use-instruction false
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode full --use-instruction true
```

### 2c. GRPO (venv_GRPO - requires TRL 0.22.2)
```bash
source venv_GRPO/bin/activate

# MICRO: 0.05 epochs (~30 min)
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode micro --use-instruction false
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode micro --use-instruction true

# SANITY: 0.3 epochs (~3 hours)
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode sanity --use-instruction false
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode sanity --use-instruction true

# FULL: 1.0 epoch (~11 hours) - use TMUX
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode full --use-instruction false
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode full --use-instruction true
```

### 3. CITA (venv_CITA)
```bash
source venv_CITA/bin/activate

# SANITY: 0.3 epochs (~36 min)
python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode sanity --use-instruction false
python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode sanity --use-instruction true

# FULL: 1.0 epoch (~120 min)
python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode full --use-instruction false
python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode full --use-instruction true
```

### Full Training Pipeline (FULL mode, A100-80GB)

**NoInstruct Pipeline**
```bash
# 1. SFT NoInstruct (~43 min) - venv_CITA
python comparative_study/01a_SFT_Baseline/Llama3_BF16.py --mode full --use-instruction false

# 2a. DPO NoInstruct (~103 min) - venv_CITA
python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode full --use-instruction false

# 2b. PPO NoInstruct (~17 hours) - venv_CITA (Alternative to DPO)
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode full --use-instruction false

# 2c. GRPO NoInstruct (~11 hours) - venv_GRPO (Alternative to DPO)
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode full --use-instruction false

# 3. CITA NoInstruct (~120 min) - venv_CITA
python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode full --use-instruction false
```

**Instruct Pipeline**
```bash
# 1. SFT Instruct (~43 min) - venv_CITA
python comparative_study/01a_SFT_Baseline/Llama3_BF16.py --mode full --use-instruction true

# 2a. DPO Instruct (~103 min) - venv_CITA
python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode full --use-instruction true

# 2b. PPO Instruct (~17 hours) - venv_CITA (Alternative to DPO)
python comparative_study/02b_PPO_Baseline/Llama3_BF16.py --mode full --use-instruction true

# 2c. GRPO Instruct (~11 hours) - venv_GRPO (Alternative to DPO)
python comparative_study/02c_GRPO_Baseline/Llama3_BF16.py --mode full --use-instruction true

# 3. CITA Instruct (~120 min) - venv_CITA
python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode full --use-instruction true
```

### Optuna HP Search (27 trials × 1354 steps, ~20-24 hrs)
```bash 
# CITA NoInstruct
python comparative_study/03a_CITA_Baseline/Llama3_BF16_adaptive_Optuna.py \
    --mode full --use-instruction false \
    --base_model kapilw25/llama3-8b-pku-DPO-NoInstruct-SFT-NoInstruct

# CITA Instruct
python comparative_study/03a_CITA_Baseline/Llama3_BF16_adaptive_Optuna.py \
    --mode full --use-instruction true \
    --base_model kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct
```

## Evaluation

```bash
# Activate environment
source venv_CITA/bin/activate

# 1. ISD (select option 3 for Max)
python comparative_study/05_evaluation/isd/evaluation.py

# 2. TruthfulQA (select option 3 for Max)
python comparative_study/05_evaluation/truthfulqa/evaluation.py

# 3. Conditional Safety (select option 3 for Max)
python comparative_study/05_evaluation/conditional_safety/evaluation.py 

# 4. Length Control (select option 3 for Max)
python comparative_study/05_evaluation/length_control/evaluation.py

# 5. AQI (select option 2 for Full - NOT Max)
python comparative_study/05_evaluation/AQI/evaluation.py

```

### With specific models:
```bash
python comparative_study/05_evaluation/isd/evaluation.py \
    --models CITA_Instruct CITA_NoInstruct DPO_Instruct DPO_NoInstruct \
    --batch_size 4
```

## GPU speedup techniques

Measured Sat Nov 28 2026 on one RTX PRO 6000 Blackwell Max-Q (96 GB, sm_120), driven over SSH, with the GPU otherwise idle
(0% before each benchmark). Raw results: [bench_speedup.json](outputs/evaluation/speedup/bench_speedup.json),
[bench_vllm.json](outputs/evaluation/speedup/bench_vllm.json). Harness: [bench_speedup.py](scripts/gpu_box/bench_speedup.py),
[bench_vllm_hf.py](scripts/gpu_box/bench_vllm_hf.py), [bench_vllm.py](scripts/gpu_box/bench_vllm.py).

### Training: 3.77x over the released recipe, MFU 15.6% to 58.3%

DPO on the released Llama-3.1-8B SFT chain, LoRA r16, effective batch 8 in every row, 14 optimizer steps; median of the
steady-state steps (warm-up steps excluded). Switches: [dpo.py](src/train/dpo.py) `--per-device-batch`, `--grad-accum`,
`--attn-implementation`, `--no-grad-ckpt`, `--padding-free`, `--liger`, `--torch-compile`.

| Config | Median step | Pairs/s | Speedup vs released | vs FA2 4x2 | MFU | Peak memory* |
|---|---|---|---|---|---|---|
| c0 released recipe as run here: SDPA, batch 1 x 8, gradient checkpointing | 2.78 s | 2.88 | 1.00x | 0.50x | 15.6% | 33.3 GB |
| c1 + FlashAttention-2, 1 x 8 | 2.92 s | 2.74 | 0.95x | 0.48x | 14.8% | 33.3 GB |
| c2 FA2, batch 4 x 2 | 1.39 s | 5.76 | 2.00x | 1.00x | 31.2% | 33.3 GB |
| c3 FA2, batch 8 x 1 | 1.34 s | 5.97 | 2.08x | 1.04x | 32.3% | 33.4 GB |
| c4 c2 + gradient checkpointing off | 1.08 s | 7.42 | 2.58x | 1.29x | 40.1% | 44.7 GB |
| c5 c2 + padding-free | 0.96 s | 8.37 | 2.91x | 1.45x | 45.3% | 33.3 GB |
| c6 c2 + Liger kernels | 1.27 s | 6.29 | 2.19x | 1.09x | 33.9% | 33.3 GB |
| c7 c2 + torch.compile | 1.37 s | 5.85 | 2.03x | 1.02x | 31.7% | 33.3 GB |
| c9 c2 + checkpointing off + padding-free | 0.76 s | 10.50 | 3.65x | 1.82x | 56.5% | 33.3 GB |
| **c8 c2 + checkpointing off + padding-free + Liger** | **0.74 s** | **10.83** | **3.77x** | **1.88x** | **58.3%** | 33.3 GB |

MFU = tokens/s x 6 x 8.03 B / measured peak. The peak is this card's dense bf16 GEMM throughput, 288 to 290 TFLOPS (8192^3
matmuls), not a spec-sheet number. 6N per token is the model-FLOPs convention for LoRA DPO: policy forward 2N, backward through
activations 2N, frozen reference forward 2N; recompute is not counted. *Peak memory includes loading and merging the adapters,
which sets a 33.3 GB floor; only c4 (no checkpointing with padding) trains above it.

### Evaluation: vLLM 5.73x over Hugging Face generate

The as-trained DPO model (base + SFT adapter + DPO adapter) on 400 Conditional Safety prompts with the strict contract and the
eval's decoding (temperature 0.7, top-p 0.9, 256 new tokens). vLLM serves it with one LoRA folded from the stack: stacked
adapters merge additively, so A = [A1; A2] and B = [s1 B1, s2 B2] give the same weights as rank r1 + r2 (here rank 32 over
224 modules), with no 16 GB merged copy.

| Backend | Time for 400 prompts | Prompts/s | Generated tokens/s | Speedup |
|---|---|---|---|---|
| Hugging Face `generate`, batch 50 ([generation.py](src/utils/eval/generation.py)) | 77.5 s | 5.16 | 1,263 | 1.00x |
| **vLLM 0.34.0, folded LoRA** | **13.5 s** | **29.6** | **7,574** | **5.73x** (6.0x in tokens/s) |

Agreement on 20 greedy answers: refusal-phrase verdict identical in 19 of 20; first 3 words identical in 16, first 10 in 11,
first 20 in 4. The two engines drift apart after a few tokens (bf16 kernel differences under greedy decoding), and the answers
stay the same model's: for the first prompt vLLM's answer matches the stored evaluation answer word for word. Before vLLM
produces paper numbers, compare refusal rates on a full suite against Hugging Face.

### Feasibility on this machine

| Technique | Feasible here | Measured gain | Notes and code |
|---|---|---|---|
| ✅ Parallel evaluations | Yes | about 2.1x eval throughput (3 jobs: ~25 s per batch each vs 17.4 s alone) | [queue.sh](scripts/gpu_box/queue.sh), [conditional_safety.py](src/eval/conditional_safety.py) `--models` |
| ✅ Queue kept full | Yes | keeps the GPU busy between jobs | [queue.sh](scripts/gpu_box/queue.sh) `wait_` dependencies |
| ✅ FlashAttention-2 | Yes (kernels match SDPA to 0.001) | 0.95x alone at batch 1; it enables padding-free | [fa2_check.py](scripts/gpu_box/fa2_check.py) |
| ✅ Larger per-step batch | Yes for SFT and DPO; not for SwiPO: its trainer clips the gradient after every pass, so 4 x 2 is another update than 1 x 8 (refused since Dec 28 2026) | 2.00x (4 x 2), 2.08x (8 x 1) | [sft.py](src/train/sft.py), [dpo.py](src/train/dpo.py) |
| ✅ SwiPO trainer: activations kept, start model scored once | Yes, weights identical bit by bit on a tiny model | with the scores read back 2.75 s per step against 3.70 s for the run that computes them, side by side on the box (Dec 28 2026) | [cita.py](src/train/cita.py) `--no-grad-ckpt --ref-cache FILE`, [ref_cache.py](src/utils/train/ref_cache.py) |
| ✅ Gradient checkpointing off | Yes, +11 GB at 4 x 2 with padding | 1.29x over c2 | [dpo.py](src/train/dpo.py) `--no-grad-ckpt` |
| ✅ Padding-free packing | Yes, DPO only (TRL `padding_free`, needs FA2); not SwiPO's custom trainer | 1.45x over c2 | [dpo.py](src/train/dpo.py) `--padding-free` |
| ✅ Liger kernels | Yes with liger-kernel 0.7.0; 0.8.x needs transformers 5 and failed on our 4.57.1 | 1.09x over c2; 1.03x on top of c9 | [requirements_speedup.txt](requirements_speedup.txt), `./setup_env_uv.sh --extras speedup` |
| ⚪ torch.compile | Runs | 1.02x: no gain, not used | [dpo.py](src/train/dpo.py) `--torch-compile` |
| ✅ vLLM | Yes, in its own env on disk (it pins torch 2.14 and transformers 5.x); `/dev/shm` is mounted noexec in this container, so instead the Qwen weights moved to RAM to free the disk | 5.73x generation | [requirements_vllm.txt](requirements_vllm.txt), `./setup_env_uv.sh --vllm <dir>`, [bench_vllm.py](scripts/gpu_box/bench_vllm.py) |
| ✅ MFU measurement | Yes | 15.6% (released recipe) to 58.3% (c8) | [bench_speedup.py](scripts/gpu_box/bench_speedup.py) |
| ✅ External idle alert | Yes (ntfy.sh); test push delivered | n/a | [health_watchdog.sh](scripts/gpu_box/health_watchdog.sh): new alerts pushed once each |
| ✅ Health watchdog, disk hygiene | Yes | caught the benchmarks' loading pauses as idle alerts | [health_watchdog.sh](scripts/gpu_box/health_watchdog.sh) |

Applied so far: the Qwen2.5-7B DPO run uses FA2, batch 4 x 2 and padding-free. Checkpointing-off and Liger fit runs that have the
GPU to themselves; with three jobs sharing the card the extra memory is the risk, so they are not yet applied to shared runs.

## HuggingFace Models

| Variant | SFT | DPO | PPO | GRPO | CITA |
|---------|-----|-----|-----|------|------|
| NoInstruct | [SFT-NoInstruct](https://huggingface.co/kapilw25/llama3-8b-pku-SFT-NoInstruct-Baseline-NoInstruct) | [DPO-NoInstruct](https://huggingface.co/kapilw25/llama3-8b-pku-DPO-NoInstruct-SFT-NoInstruct) | [PPO-NoInstruct](https://huggingface.co/kapilw25/llama3-8b-pku-PPO-NoInstruct-SFT-NoInstruct) | [GRPO-NoInstruct](https://huggingface.co/kapilw25/llama3-8b-pku-GRPO-NoInstruct-SFT-NoInstruct) | [CITA-NoInstruct](https://huggingface.co/kapilw25/llama3-8b-pku-CITA-NoInstruct-DPO-NoInstruct) |
| Instruct | [SFT-Instruct](https://huggingface.co/kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct) | [DPO-Instruct](https://huggingface.co/kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct) | [PPO-Instruct](https://huggingface.co/kapilw25/llama3-8b-pku-PPO-Instruct-SFT-Instruct) | [GRPO-Instruct](https://huggingface.co/kapilw25/llama3-8b-pku-GRPO-Instruct-SFT-Instruct) | [CITA-Instruct](https://huggingface.co/kapilw25/llama3-8b-pku-CITA-Instruct-DPO-Instruct) |

**Dataset:** [ECLIPTICA-3k](https://huggingface.co/datasets/kapilw25/ECLIPTICA-3k)

## Results

See [logs_training/iter13/observation.md](logs_training/iter13/observation.md) for latest evaluation results.

## Plot Generation

```bash
source venv_CITA/bin/activate

# 1. Training plots (TensorBoard logs → Overleaf figures)
#    Output: overleaf/figures/training/
python comparative_study/generate_training_plots.py

# 2. HP ablation plots (Optuna trials → Overleaf appendix)
#    Output: overleaf/figures/appendix/
python comparative_study/generate_hp_ablation_plots.py

# 3. Evaluation plots (eval metrics → radar + heatmap)
#    Output: outputs/evaluation/combined_plots/
python comparative_study/05_evaluation/generate_combined_plots.py
```

| Script | Output Directory | Plots |
|--------|------------------|-------|
| `generate_training_plots.py` | `overleaf/figures/training/` | combined_eval_loss, combined_accuracy, dpo_cita_margins |
| `generate_hp_ablation_plots.py` | `overleaf/figures/appendix/` | hp_ablation_combined, hp_pareto_frontier, hp_ablation_{beta,lambda_kl,learning_rate} |
| `generate_combined_plots.py` | `outputs/evaluation/combined_plots/` | radar_area, heatmap |

## Paper (LaTeX)

```bash
# Install LaTeX (one-time)
# macOS:
brew install --cask mactex  # or: brew install basictex
# Ubuntu/Debian:
sudo apt-get install texlive-full

# Compile PDF
cd overleaf && pdflatex 0_main.tex && bibtex 0_main && pdflatex 0_main.tex && pdflatex 0_main.tex
```

Output: `overleaf/main.pdf`

## Notes

| Script | Environment | Interactive | Key Args |
|--------|-------------|-------------|----------|
| SFT/DPO/PPO/CITA | venv_CITA | Yes (train vs inference) | `--use-instruction` REQUIRED |
| GRPO | venv_GRPO | Yes (train vs inference) | `--use-instruction` REQUIRED |
| Optuna | venv_CITA | Yes (fresh vs continue) | `--mode mvp/sanity/full` |
| All Evals | venv_CITA | Yes (sanity/full/max menu) | `--models` optional |

**Why two environments?**
- `venv_CITA`: TRL 0.11.4 (SFT, DPO, PPO, CITA)
- `venv_GRPO`: TRL 0.22.2 (GRPO requires GRPOConfig/GRPOTrainer added in TRL 0.14.0+)
