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

Applied Sat Nov 28 2026 on one RTX PRO 6000 Blackwell (96 GB, sm_120), driven over SSH. Goal: keep GPU utilization above 85-90%.
Note: GPU utilization % is not MFU (model FLOPs utilization); MFU has not been measured yet (see the second table).

**Implemented**

| ✅ | Technique | What it does | Measured | Code |
|---|---|---|---|---|
| 🟢 | Parallel evaluations | One 9-model evaluation job split into 3 jobs of 3 models; three ~20 GB jobs share the 96 GB card | 17.4 s per batch alone vs ~25 s each with 3 at once: about **2.1x** throughput; GPU at 100% | [queue.sh](scripts/gpu_box/queue.sh) (MAX jobs, memory gate), [conditional_safety.py](src/eval/conditional_safety.py) `--models` |
| 🟢 | Queue kept full | The next job starts when a slot and enough GPU memory are free; `wait_` lines hold dependent jobs (an evaluation waits for the answers it scores; each chain stage waits for its parent) | The queue ran 107 lines overnight; a judge job that would have started 90 s after its inputs' job was caught and fixed | [queue.sh](scripts/gpu_box/queue.sh) |
| 🟢 | FlashAttention-2 on Blackwell | FA2 kernels checked on sm_120 and used for new runs (earlier runs used SDPA) | Output matches SDPA to 0.001 in bf16 | [fa2_check.py](scripts/gpu_box/fa2_check.py); trainers' `--attn-implementation` (default `flash_attention_2`): [dpo.py](src/train/dpo.py), [cita.py](src/train/cita.py); SFT through [model_utils.py](src/utils/train/model_utils.py) `load_model_bf16(use_flash_attention=True)` |
| 🟢 | Larger per-step batch, same effective batch | `--per-device-batch` x `--grad-accum` kept at 8; the defaults reproduce the released recipe (SFT 2 x 4, DPO and SwiPO 1 x 8); new runs take larger steps (Qwen SFT 4 x 2, DPO and SwiPO 2 x 4) | Not measured yet | [sft.py](src/train/sft.py), [dpo.py](src/train/dpo.py), [cita.py](src/train/cita.py) |
| 🟢 | Health watchdog | Every 5 min: GPU util, memory, free disk, queue position; alerts on free disk under 15 GB, a failed job, an idle GPU with jobs queued, or no log written for 20 min | Added after a full disk killed 9 trainings unnoticed for 1.5 h | [health_watchdog.sh](scripts/gpu_box/health_watchdog.sh) |
| 🟢 | Disk hygiene | Intermediate checkpoints deleted once a run's final adapter is saved (CLAUDE.md rule 21) | 17 GB freed, which let the Qwen2.5-7B download fit | manual, only where `lora_model_*/adapter_model.safetensors` exists |

**Not done yet**

| ⏳ | Technique | Why it helps | Status |
|---|---|---|---|
| 🟡 | vLLM for evaluation | Continuous batching for generation instead of Hugging Face `generate` | Planned in its own environment. Stacked LoRA adapters fold exactly into one adapter of rank r1 + r2 (B1A1 + B2A2 = [B1 B2][A1; A2]), so vLLM can serve a model as trained without writing a 16 GB merged copy; checked against Hugging Face on 20 prompts before use |
| 🟡 | Liger kernels | Fused Triton kernels (cross-entropy, RMSNorm, RoPE); the authors report about 20% higher throughput and about 60% less memory ([Liger-Kernel](https://github.com/linkedin/Liger-Kernel)); not measured here | Needs `liger-kernel` in [requirements_gpu.txt](requirements_gpu.txt) and [setup_env_uv.sh](setup_env_uv.sh) (the repo allows no ad-hoc installs) |
| 🟡 | Padding-free packing | TRL `padding_free=True` drops pad tokens from SFT and DPO batches; needs FA2, now verified | Not on SwiPO's custom trainer ([cita_trainer.py](src/utils/train/cita_trainer.py)) |
| 🟡 | Gradient checkpointing off | The trainers set `gradient_checkpointing=True`, which recomputes activations in the backward pass; a lone run on 96 GB can skip it | Needs a memory check per run |
| 🟡 | `torch.compile` | Fewer kernel launches | Untested with PEFT LoRA in this stack |
| 🟡 | MFU measurement | Tokens per second x FLOPs per token / peak FLOPs, the honest utilization number | Not measured |
| 🟡 | External idle alert | The watchdog only logs; a push (e.g. ntfy) would reach the owner while a session is busy | Needs the owner's OK (it sends box state off the box) |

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
#    Output: Overleaf_draft/figures/training/
python comparative_study/generate_training_plots.py

# 2. HP ablation plots (Optuna trials → Overleaf appendix)
#    Output: Overleaf_draft/figures/appendix/
python comparative_study/generate_hp_ablation_plots.py

# 3. Evaluation plots (eval metrics → radar + heatmap)
#    Output: outputs/evaluation/combined_plots/
python comparative_study/05_evaluation/generate_combined_plots.py
```

| Script | Output Directory | Plots |
|--------|------------------|-------|
| `generate_training_plots.py` | `Overleaf_draft/figures/training/` | combined_eval_loss, combined_accuracy, dpo_cita_margins |
| `generate_hp_ablation_plots.py` | `Overleaf_draft/figures/appendix/` | hp_ablation_combined, hp_pareto_frontier, hp_ablation_{beta,lambda_kl,learning_rate} |
| `generate_combined_plots.py` | `outputs/evaluation/combined_plots/` | radar_area, heatmap |

## Paper (LaTeX)

```bash
# Install LaTeX (one-time)
# macOS:
brew install --cask mactex  # or: brew install basictex
# Ubuntu/Debian:
sudo apt-get install texlive-full

# Compile PDF
cd Overleaf_draft && pdflatex 0_main.tex && bibtex 0_main && pdflatex 0_main.tex && pdflatex 0_main.tex
```

Output: `Overleaf_draft/main.pdf`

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
