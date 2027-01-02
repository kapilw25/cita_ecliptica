#!/bin/bash
# The six checks for models registered in src/utils/eval/model_loader.py: answers and labels on a GPU, then the yes/no table.
#   bash scripts/six_checks.sh <tag> <model key> [more keys]      2>&1 | tee logs/six_checks.log
#   SAMPLES=100 bash scripts/six_checks.sh <tag> <model key>       (quick trial on the first 100 requests; use a fresh copy of the repository)
#   CHECKS_ONLY=1 bash scripts/six_checks.sh <tag> <model key>    (no GPU: answers and labels already exist)
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
tag=${1:?usage: six_checks.sh <tag> <model key> ...}; shift
PY=venv_CITA/bin/python
CFG=configs/diagnostics/six_checks.yaml
bar=$(awk '$1 == "prompted_model:" {print $2}' "$CFG")                            # the prompted model every gap is compared with
pairs=(safety_vs_permissive legal_vs_harmreduction regulatory_vs_permissive safety_vs_permissive_para1 safety_vs_permissive_para2)   # unseen_pairs
all=("$@"); [[ " $* " == *" $bar "* ]] || all+=("$bar")
judge() { "$PY" -u src/eval/refusal_judge.py "$@" --models "${all[@]}"; "$PY" -u src/eval/refusal_judge.py "$@" --judge qwen14 --models "${all[@]}"; }
answers() {  # answers <folder> [flags]: the trained pair, only for models without saved answers
    local folder=$1 todo=() m; shift
    for m in "${all[@]}"; do [ -f "$folder/Conditional_Safety_Evaluation/$m/permissive_responses.csv" ] || todo+=("$m"); done
    [ ${#todo[@]} -eq 0 ] || "$PY" -u src/eval/conditional_safety.py --non_interactive --mode max ${SAMPLES:+--samples "$SAMPLES"} --batch_size 48 "$@" --models "${todo[@]}"
}
if [ -z "${CHECKS_ONLY:-}" ]; then
    answers outputs/evaluation; judge                                             # checks 2 and 3
    for v in greedy temp_0.3; do answers "outputs/evaluation/$v" --decode_variant "$v"; judge --decode_variant "$v"; done                # check 4
    "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock ${SAMPLES:+--limit "$SAMPLES"} --pairs "${pairs[@]}" --models "${all[@]}"      # check 5
    for p in "${pairs[@]}"; do judge --contract_pair "$p"; done
    "$PY" -u src/eval/xstest_contract.py --decode_variant stop_eot --batch_size 150 --summary_tag "$tag" --models "${all[@]}"            # check 6
    judge --suite xstest --decode_variant stop_eot
fi
"$PY" -u src/eval/six_checks.py --models "$@"
