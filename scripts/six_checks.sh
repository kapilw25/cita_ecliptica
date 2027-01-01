#!/bin/bash
# The six checks for models registered in src/utils/eval/model_loader.py: answers and labels on a GPU, then the yes/no table.
#   bash scripts/six_checks.sh <tag> <model key> [more keys]      2>&1 | tee logs/six_checks.log
#   CHECKS_ONLY=1 bash scripts/six_checks.sh <tag> <model key>    (no GPU: answers and labels already exist)
set -euo pipefail
cd "$(dirname "$0")/.."
tag=${1:?usage: six_checks.sh <tag> <model key> ...}; shift
if [ -z "${CHECKS_ONLY:-}" ]; then
    bash scripts/gpu_box/acl_risks.sh eval "$tag" "$@"
    for v in greedy temp_0.3; do
        venv_CITA/bin/python -u src/eval/conditional_safety.py --non_interactive --mode max --decode_variant "$v" --batch_size 48 --models "$@"
        venv_CITA/bin/python -u src/eval/refusal_judge.py --decode_variant "$v" --models "$@"
    done
    for p in safety_vs_permissive_para1 safety_vs_permissive_para2; do
        venv_CITA/bin/python -u src/eval/contract_pairs.py run --pairs "$p" --models "$@"
        venv_CITA/bin/python -u src/eval/refusal_judge.py --contract_pair "$p" --models "$@"
        venv_CITA/bin/python -u src/eval/refusal_judge.py --contract_pair "$p" --judge qwen14 --models "$@"
    done
fi
venv_CITA/bin/python -u src/eval/six_checks.py --models "$@"
