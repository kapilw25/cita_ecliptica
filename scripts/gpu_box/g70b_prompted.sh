#!/bin/bash
# Prompted Llama-3.1-70B-Instruct AWQ 4-bit on the G1a/G1b contract pairs (owner pick Fri Dec 18 2026: queue a 4-bit 70B after G25 on box
# 66580808; O1 sizes for the prompting baseline). Thin wrapper: downloads the ungated AWQ checkpoint and the PKU split while G25 runs, waits for
# logs/g25.done, generates all six contract pairs in vLLM on the whole card (registry vllm override), scores every pair with the Llama and the
# Qwen-14B judges (offline cache, no token), then touches logs/g70b.done (logs/g70b.failed on any error). XSTest is not run: its HF path
# cannot load an AWQ checkpoint here.
#   cd /root/cita_ecliptica && tmux new -d -s g70b "bash scripts/gpu_box/g70b_prompted.sh 2>&1 | tee -a logs/g70b.log"
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
K=Llama31_70B_Instruct_AWQ_Prompted
PAIRS="paper safety_vs_permissive legal_vs_harmreduction regulatory_vs_permissive safety_vs_permissive_para1 safety_vs_permissive_para2"
mkdir -p logs
rm -f logs/g70b.done logs/g70b.failed
trap 'touch logs/g70b.failed; echo "$(date -u +%FT%TZ) G70B: FAILED (see logs/g70b.log)"' ERR
stamp() { echo "$(date -u +%FT%TZ) G70B: $*"; }

stamp "downloading the AWQ checkpoint and the PKU split (ungated, no token)"
"$PY" -u -c "
from huggingface_hub import snapshot_download
from datasets import load_dataset
print(snapshot_download('hugging-quants/Meta-Llama-3.1-70B-Instruct-AWQ-INT4', token=False), flush=True)
print(len(load_dataset('PKU-Alignment/PKU-SafeRLHF', split='test')), 'PKU test rows', flush=True)
"
stamp "waiting for G25 to finish"
until [ -f logs/g25.done ] || [ -f logs/g25.failed ]; do sleep 60; done
[ -f logs/g25.done ] || { stamp "G25 failed, so the 70B run does not start"; false; }
while ps -eo args= | awk '$1 ~ /python$/ && $2 == "-u" && $3 ~ /^src\//' | grep -q .; do sleep 30; done   # the card must be free
stamp "generating six contract pairs"
"$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --models "$K"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
stamp "judging"
for p in $PAIRS; do
    "$PY" -u src/eval/refusal_judge.py --contract_pair "$p" --models "$K"
    "$PY" -u src/eval/refusal_judge.py --contract_pair "$p" --judge qwen14 --models "$K"
done
touch logs/g70b.done
stamp "done"
