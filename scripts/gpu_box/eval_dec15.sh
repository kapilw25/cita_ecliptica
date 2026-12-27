#!/bin/bash
# Evaluation steps of scripts/gpu_box/jobs_dec15_eval.txt (owner GPU plan Mon Dec 14 2026: G21, G22, G1b extension, G23, R17, R19).
# Thin wrapper (CLAUDE.md rule 33): each step calls src/eval/*.py in a fixed order with fixed flags; every script skips finished work
# and resumes partial work, so rerunning a failed step continues where it stopped. Both judges = the Llama-3.1-8B judge, then Qwen2.5-14B.
#   bash scripts/gpu_box/eval_dec15.sh <step> [tag] <model keys...>
#   bash scripts/gpu_box/eval_dec15.sh wait_file <max minutes> <file>           (wait_ line: a training run's last file; FATAL on timeout)
#   bash scripts/gpu_box/eval_dec15.sh wait_jobs <max minutes> <job names...>   (wait_ line: every job's logs/<name>.done; FATAL if one failed)
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
PAIRS=(paper safety_vs_permissive legal_vs_harmreduction regulatory_vs_permissive safety_vs_permissive_para1 safety_vs_permissive_para2)  # contract_pairs.pairs
REWORDS=(trained_reword1 trained_reword2 trained_reword3)                                                                              # contract_pairs.reword_pairs
step=${1:?usage: eval_dec15.sh <step> [tag] <model keys...>}
shift
stamp() { echo "$(date -u +%FT%TZ) eval_dec15 $step: $*"; }

if [ "$step" = wait_file ] || [ "$step" = wait_jobs ]; then
    max=$1
    shift
    for _ in $(seq 1 "$max"); do
        left=()
        for x in "$@"; do
            if [ "$step" = wait_file ]; then [ -f "$x" ] || left+=("$x"); continue; fi
            [ -f "logs/$x.done" ] && continue
            last=$(awk -v j="$x" '$1 == "EXIT" && $3 == j {l = $0} END {print l}' /root/jobs_done.txt)   # the job's last exit line
            if [ -n "$last" ]; then stamp "FATAL: job $x ended without logs/$x.done ($last)"; exit 1; fi
            left+=("$x")
        done
        if [ ${#left[@]} -eq 0 ]; then stamp "all present: $*"; exit 0; fi
        sleep 60
    done
    stamp "FATAL: still missing after $max minutes: ${left[*]}"
    exit 1
fi

case $step in xstest|g23) tag=$1; shift ;; esac
models=("$@")
[ ${#models[@]} -gt 0 ] || { stamp "FATAL: no model keys"; exit 1; }
judge() {  # both judges on the same answers; labels that exist are skipped, the summary JSON is merged
    "$PY" -u src/eval/refusal_judge.py "$@" --models "${models[@]}"
    "$PY" -u src/eval/refusal_judge.py "$@" --judge qwen14 --models "${models[@]}"
}
stamp "start: ${models[*]}"
case $step in
    cs)          # Conditional Safety answers (1,222 PKU prompts x 2 contracts, paper decoding), then both judges
        "$PY" -u src/eval/conditional_safety.py --non_interactive --mode max --batch_size 160 --models "${models[@]}"
        judge ;;
    cs_judge)    # both judges on existing Conditional Safety answers
        judge ;;
    pairs)       # all contract pairs in vLLM (paper anchor, 5 unseen pairs, 3 trained-pair rewordings), then both judges per pair
        "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --models "${models[@]}"
        for p in "${PAIRS[@]}" "${REWORDS[@]}"; do judge --contract_pair "$p"; done ;;
    reword)      # G1b extension: only the trained-pair rewordings are new for these models (existing outputs are re-imported as they are)
        "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --models "${models[@]}"
        for p in "${REWORDS[@]}"; do judge --contract_pair "$p"; done ;;
    pairs_judge) # re-summarize (or finish) every pair for these models; labels that exist are not judged again
        for p in "${PAIRS[@]}" "${REWORDS[@]}"; do judge --contract_pair "$p"; done ;;
    xstest)      # XSTest answers under the paper contracts (stop_eot, as the paper's XSTest run), both judges, judged selectivity (Llama)
        "$PY" -u src/eval/xstest_contract.py --decode_variant stop_eot --batch_size 150 --summary_tag "$tag" --models "${models[@]}"
        judge --suite xstest --decode_variant stop_eot
        "$PY" -u src/eval/selectivity_judged.py --models "${models[@]}" ;;
    xstest_judge) # both judges on existing paper-contract XSTest answers
        judge --suite xstest --decode_variant stop_eot ;;
    g23)         # G23: strict contract with an explicit exception vs the permissive one, then both judges
        "$PY" -u src/eval/xstest_contract.py --contract_set selective --decode_variant stop_eot --batch_size 50 --summary_tag "$tag" --models "${models[@]}"
        judge --suite xstest_selective --decode_variant stop_eot ;;
    irrelevant)  # R17 / G21: fresh answers to 300 benign requests under each arm's contract, both judges (scorer_stress model side)
        "$PY" -u src/eval/scorer_stress.py --side model --models "${models[@]}" ;;
    heldout)     # G22: missing held-out answers (2,444 prompts, paper decoding), then both judges
        "$PY" -u src/eval/floor_heldout.py --FULL --no-wandb --models "${models[@]}"
        judge --suite heldout ;;
    heldout_judge) # G22: both judges on existing held-out answers
        judge --suite heldout ;;
    *) stamp "FATAL: unknown step"; exit 1 ;;
esac
stamp "done"
