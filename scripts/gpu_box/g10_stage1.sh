#!/bin/bash
# G10 stage 1 end to end on the GPU box (configs/diagnostics/g10_stage1.yaml). Thin wrapper: every step is a src/eval/g10_*.py call that
# verifies the frozen manifest and judge rules (sha256), skips finished work and resumes partial work, so rerunning this script after any
# failure continues where it stopped. Steps: frozen-file check and cell counts; the 22,800 missing answers in parallel HF lanes, decoded as
# src/eval/isd.py; both N5 judges (Llama-3.1-8B-Instruct, Qwen2.5-14B-Instruct) through src/eval/judge_vllm.py in venv_vllm; summary.
#   cd /workspace/cita_ecliptica && tmux new -d -s g10 "bash scripts/gpu_box/g10_stage1.sh 2>&1 | tee -a logs/g10_stage1.log"
# Queue line for scripts/gpu_box/queue.sh (/root/jobs.txt): scripts/gpu_box/jobs_g10_stage1.txt
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
mkdir -p logs
echo "$(date -u +%FT%TZ) G10 stage 1: start"
"$PY" -u src/eval/g10_cases.py check 2>&1 | tee -a logs/g10_check.log
"$PY" -u src/eval/g10_generate.py --parallel 2>&1 | tee -a logs/g10_generate.log
echo "$(date -u +%FT%TZ) G10 stage 1: answers complete"
"$PY" -u src/eval/g10_judge.py run 2>&1 | tee -a logs/g10_judge.log
echo "$(date -u +%FT%TZ) G10 stage 1: both judges scored"
"$PY" -u src/eval/g10_judge.py summary 2>&1 | tee -a logs/g10_summary.log
echo "$(date -u +%FT%TZ) G10 stage 1: done, outputs/evaluation/g10_stage1/summary.json"
