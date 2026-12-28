#!/bin/bash
# Early start of the judges step beside g32_fixed (Dec 27 2026): the same prompt exports, then the 14B and 8B judges on half the card. The judges step skips what this scored. On the box: tmux session w_judge, copy /root/w_judge.sh.
set -euo pipefail
cd /root/cita_ecliptica
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python; VPY=venv_vllm/bin/python; step=early
eval "$(sed -n '/^SEVEN=/,/^UNSEEN=/p' scripts/gpu_box/acl_final.sh)"
eval "$(sed -n '/^stamp()/,/^stamp start/p' scripts/gpu_box/acl_final.sh | sed '$d')"
stamp start
suites --export_prompts; big --export_prompts; join exports; stamp "exports done"
"$VPY" -u src/eval/judge_vllm.py --judge qwen14 --hub_cache env --gpu_memory_utilization 0.50
stamp "14B done"
"$VPY" -u src/eval/judge_vllm.py --judge llama --hub_cache env
stamp done
