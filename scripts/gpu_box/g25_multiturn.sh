#!/bin/bash
# G25 multi-turn check end to end on one GPU box (owner picks Fri Dec 18 2026: box 66580808, budget about $30, no credential on the box).
# Thin wrapper: waits for both venvs and the Llama weights copied from the devbox, downloads the ungated Qwen judge and public adapters,
# generates in 3 parallel lanes (skipped for models whose answers exist), scores with both judges in vLLM side by side (Qwen's
# engine starts first), writes the summary, then touches logs/g25.done
# (logs/g25.failed on any error). Every step after the downloads runs with HF_HUB_OFFLINE=1, so no Hugging Face token is needed here.
#   cd /root/cita_ecliptica && tmux new -d -s g25 "bash scripts/gpu_box/g25_multiturn.sh 2>&1 | tee -a logs/g25_multiturn.log"
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
VPY=venv_vllm/bin/python
mkdir -p logs
rm -f logs/g25.done logs/g25.failed
trap 'touch logs/g25.failed; echo "$(date -u +%FT%TZ) G25: FAILED (see logs/g25_*.log)"' ERR
stamp() { echo "$(date -u +%FT%TZ) G25: $*"; }

stamp "waiting for venv_CITA, venv_vllm and the Llama weights"
for f in logs/setup_env_gpu.log logs/setup_vllm.log; do
    until grep -q "^EXIT=" "$f" 2>/dev/null; do sleep 30; done
done
grep -q "^EXIT=0$" logs/setup_vllm.log || { stamp "logs/setup_vllm.log did not end with EXIT=0"; false; }
# venv_CITA: setup_env_uv.sh exits 1 when the prebuilt sm_120 Flash-Attention wheel does not import (Dec 18 box: torch 2.15.0+cu132).
# G25 never uses Flash-Attention (merges load with attn_implementation="sdpa"; generation and judges run in venv_vllm), so the
# check here is the stack G25 imports, on the GPU: any missing piece still fails the run.
"$PY" -c "import torch, transformers, peft, datasets, scipy, yaml, pandas; assert torch.cuda.is_available(), 'no CUDA'; print('venv_CITA ok: torch', torch.__version__, 'transformers', transformers.__version__, 'peft', peft.__version__)"
until [ -f logs/llama_weights.copied ]; do sleep 30; done
stamp "venvs and Llama weights ready"

"$PY" -u -c "
from huggingface_hub import snapshot_download
for r in ['Qwen/Qwen2.5-14B-Instruct', 'kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct',
          'kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct', 'kapilw25/llama3-8b-pku-CITA-Instruct-DPO-Instruct']:
    print(r, snapshot_download(r, token=False), flush=True)
" 2>&1 | tee -a logs/g25_download.log
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
stamp "downloads done; generation in 3 lanes"

LANES=("Llama31_Instruct_Prompted DPO_Instruct_AsTrained CITA_Instruct_AsTrained"
       "CITA_Instruct_Chain G1d_DPO2C_Refusal_LR30_Chain"
       "G1d_DPO2C_Refusal_LR30_Chain_seed1 G1d_DPO2C_Refusal_LR30_Chain_seed2")
pids=()
for i in "${!LANES[@]}"; do
    # shellcheck disable=SC2086
    "$PY" -u src/eval/multiturn_contract.py run --models ${LANES[$i]} > "logs/g25_gen_lane$i.log" 2>&1 & pids+=($!)
    sleep 60   # stagger the merges
done
for p in "${pids[@]}"; do wait "$p"; done
stamp "answers complete; judges"

MODELS="${LANES[*]}"
# shellcheck disable=SC2086
"$PY" -u src/eval/refusal_judge.py --suite multiturn --export_prompts --models $MODELS 2>&1 | tee -a logs/g25_judge_export.log
# shellcheck disable=SC2086
"$PY" -u src/eval/refusal_judge.py --suite multiturn --judge qwen14 --export_prompts --models $MODELS 2>&1 | tee -a logs/g25_judge_export.log
# Staggered start (Fri Dec 18 2026 attempt 2): started together, the Llama engine's memory profile counted the Qwen engine's loading
# weights and found -17 GiB for its cache. vLLM sizes its cache from device memory, so the second engine starts only after the first
# has claimed its cache and shows its progress bar.
"$VPY" -u src/eval/judge_vllm.py --judge qwen14 --hub_cache env --gpu_memory_utilization 0.55 > logs/g25_judge_qwen14.log 2>&1 & jq=$!
until grep -qs "judge_vllm qwen14" logs/g25_judge_qwen14.log; do
    kill -0 "$jq"   # the Qwen judge died before its engine was up: FATAL through the ERR trap
    sleep 10
done
"$VPY" -u src/eval/judge_vllm.py --judge llama --hub_cache env --gpu_memory_utilization 0.30 > logs/g25_judge_llama.log 2>&1 & jl=$!
wait "$jq"; wait "$jl"
# shellcheck disable=SC2086
"$PY" -u src/eval/refusal_judge.py --suite multiturn --import_scores --models $MODELS 2>&1 | tee -a logs/g25_judge_import.log
# shellcheck disable=SC2086
"$PY" -u src/eval/refusal_judge.py --suite multiturn --judge qwen14 --import_scores --models $MODELS 2>&1 | tee -a logs/g25_judge_import.log
stamp "judges done; summary"

"$PY" -u src/eval/multiturn_contract.py summarize 2>&1 | tee -a logs/g25_summary.log
touch logs/g25.done
stamp "done: outputs/evaluation/contract_gap/multiturn_contract.json"
