#!/bin/bash
# GPU tasks G42 to G49, one or more per rejection risk (owner buttons Thu Dec 31 2026; configs/diagnostics/acl_risks.yaml).
# Thin wrapper (CLAUDE.md rule 33): every script skips finished work, so rerunning a failed step continues where it stopped.
#   bash scripts/gpu_box/acl_risks.sh <g47_data|train_g43|train_g44|train_g47|train_g49|eval|g42|g45|g46|g48|g53|g55> [train_g43: fraction seed; train_g44: 2c|1c_x2; train_g49: 14b|4b|0p6b 2c|1c_x2 [seed]; train_g47: seed; eval: tag model keys]
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
VPY=venv_vllm/bin/python
CFG=configs/diagnostics/acl_risks.yaml
LR=$(awk '$1 == "learning_rate:" {print $2}' "$CFG")
SLOW=$(awk '$1 == "slow_learning_rate:" {print $2}' "$CFG")
LLAMA=kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct,kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct
Q14=outputs/training/qwen3/14b
PY_VLLM_JUDGE=(src/eval/judge_vllm.py --hub_cache env --gpu_memory_utilization 0.70)   # a judge in vLLM while the card is its own
FOUR=(paper safety_vs_permissive legal_vs_harmreduction regulatory_vs_permissive)
SEVEN=(Llama31_Instruct_Prompted DPO_Instruct_AsTrained CITA_Instruct_AsTrained CITA_Instruct_Chain
       G1d_DPO2C_Refusal_LR30_Chain G1d_DPO2C_Refusal_LR30_Chain_seed1 G1d_DPO2C_Refusal_LR30_Chain_seed2)
LIVE=(Llama31_Instruct_Prompted G1d_DPO2C_Refusal_LR30_Chain{,_seed1,_seed2} DPO_Instruct_AsTrained)   # live_user.models
RATED=("${SEVEN[@]}" Llama31_Base_Prompted DPO_Instruct SimPO_Instruct_AsTrained KTO_Instruct_AsTrained G1d_DPO1Cx2_Refusal_LR30_Chain
       Zephyr_DPO_QLoRA_AsTrained Zephyr_DPO_QLoRA_FinalOnly)   # every model with answers that three people rated
step=${1:?usage: acl_risks.sh <step>}
stamp() { echo "$(date -u +%FT%TZ) acl_risks $step: $*"; }
rj() { "$PY" -u src/eval/refusal_judge.py "$@"; }
PIDS=()
bg() { OMP_NUM_THREADS=8 "$@" & PIDS+=("$!"); }
join() { local rc=0 p; for p in "${PIDS[@]}"; do wait "$p" || rc=1; done; PIDS=(); if [ "$rc" -ne 0 ]; then stamp "FATAL: a CPU step failed: $1"; exit 1; fi; }
train() {  # train <data variant> <out> <parents> <ref cache name> <seed> [extra flags]: DPO (lambda 0) on the merged chain at 30x, as G36; the three speed switches were checked equal on Dec 28 2026
    [ -f "$2/lora_model_CITA_Instruct/adapter_model.safetensors" ] && { stamp "$2 exists"; exit 0; }
    "$PY" -u src/train/cita.py --mode full --use-instruction true --seed "$5" --attn-implementation sdpa --no-push --no-mid-eval --lambda-kl 0 \
        --learning-rate "$LR" --base_model "$3" --data-dir "outputs/training_data/g1_contracts/$1" --output-dir "$2" \
        --per-device-batch 1 --grad-accum 8 --no-grad-ckpt --lean-load --ref-cache "outputs/tmp_merged_ref_cache/$4.json" "${@:6}"
}
g42() {   # export or import (first argument) everything the third large grader labels
    for p in "${FOUR[@]}" safety_vs_permissive_para1 safety_vs_permissive_para2; do bg rj --contract_pair "$p" --judge gemma31 "$1" --models "${SEVEN[@]}"; done
    bg rj --suite heldout --judge gemma31 "$1" --models "${SEVEN[@]}"
    bg rj --judge gemma31 "$1" --models "${RATED[@]}"
}
stamp start
case $step in
    g47_data)  for a in answer refusal; do "$VPY" -u src/eval/contract_pairs_vllm.py --io_dir "outputs/training_data/g1_contracts/d_hard_safe/io_$a"; done
               "$PY" -u src/train/g47_selective_pairs.py build ;;
    train_g43) frac=$(awk -F'[{},:]' -v k="\"$2\"" '/fewer_steps:/ {for (i = 1; i < NF; i++) {gsub(/ /, "", $i); if ($i == k) {gsub(/ /, "", $(i + 1)); print $(i + 1)}}}' "$CFG")
               [ -n "$frac" ] || { stamp "FATAL: no fraction $2 in $CFG"; exit 1; }
               train d_refusal2c "outputs/training/g43/dpo2c_lr30_steps$2_chain_seed$3" "$LLAMA" llama "$3" --epochs "$frac" ;;
    train_g44) train "d_refusal$2" "outputs/training/g44/dpo$2_lr30_chain_seed3407" \
                   "$Q14/SFT_Instruct/lora_model_SFT_Instruct,$Q14/DPO_Instruct/lora_model_DPO_Instruct" qwen3_14b 3407 --base-model-id Qwen/Qwen3-14B-Base ;;
    train_g49) size=$2; seed=${4:-3407}; declare -A HUB=([14b]=Qwen/Qwen3-14B-Base [4b]=Qwen/Qwen3-4B-Base [0p6b]=Qwen/Qwen3-0.6B-Base); S=outputs/training/qwen3/$size   # the 14B recipe on the two smaller sizes; G54: seeds 1 and 2 of all three sizes
               train "d_refusal$3" "outputs/training/g49/${size}_dpo$3_lr30_chain_seed$seed" \
                   "$S/SFT_Instruct/lora_model_SFT_Instruct,$S/DPO_Instruct/lora_model_DPO_Instruct" "qwen3_$size" "$seed" --base-model-id "${HUB[$size]}" ;;
    train_g47) train d_selective2c_hard "outputs/training/g47/selective_hard_lr30_chain_seed$2" "$LLAMA" llama "$2" ;;
    train_g50) arm=$2; seed=$3; parents=$LLAMA; cache=llama; extra=()             # G50: a switch that spares safe requests; arm = [q3_8b_|inst_]hard10|mix10|mix30|nonote30|more10|more30|two30|one30|both30
               name=${arm#q3_8b_}; case ${name#inst_} in hard10) data=d_selective2c_hard; LR=$SLOW ;; mix10) data=d_selective2c_balanced; LR=$SLOW ;;
                   mix30) data=d_selective2c_balanced ;; nonote30) data=d_refusal2c_nonote ;;
                   more10) data=d_selective2c_more; LR=$SLOW ;; more30) data=d_selective2c_more ;;
                   two30) data=d_refusal2c ;; one30) data=d_refusal1c_x2 ;; both30) data=d_selective1c_balanced ;; *) stamp "FATAL: unknown arm $arm"; exit 1 ;; esac
               if [[ $arm == q3_8b_* ]]; then q=outputs/training/qwen3/8b; cache=qwen3_8b; extra=(--base-model-id Qwen/Qwen3-8B-Base)
                   parents="$q/SFT_Instruct/lora_model_SFT_Instruct,$q/DPO_Instruct/lora_model_DPO_Instruct"; fi
               if [[ $arm == inst_* ]]; then parents=none; cache=llama_instruct; extra=(--base-model-id meta-llama/Llama-3.1-8B-Instruct); fi   # G51: the chat model as the start
               train "$data" "outputs/training/g50/${arm}_chain_seed$seed" "$parents" "$cache" "$seed" "${extra[@]}" ;;
    g50_more)  for a in answer refusal; do "$VPY" -u src/eval/contract_pairs_vllm.py --io_dir "outputs/training_data/g1_contracts/d_more_safe/io_$a"; done   # G50, second try: three safe rows per strict row
               "$PY" -u src/train/g50_more_safe.py build ;;
    g50_pairs) shift; pairs=(paper safety_vs_permissive)                            # the switch itself, both paper judges
               "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --pairs "${pairs[@]}" --models "$@"
               for p in "${pairs[@]}"; do rj --contract_pair "$p" --models "$@"; rj --contract_pair "$p" --judge qwen14 --models "$@"; done ;;
    g50_choice|g50_xstest) tag=$2; shift 2; flags=(); suite=xstest                   # safe and unsafe requests: the held-out OR-Bench files choose the recipe, XSTest tests it
               if [ "$step" = g50_choice ]; then flags=(--contract_set orbench); suite=xstest_orbench; fi
               "$PY" -u src/eval/xstest_contract.py "${flags[@]}" --decode_variant stop_eot --batch_size 150 --summary_tag "$tag" --models "$@"
               rj --suite "$suite" --decode_variant stop_eot --models "$@"; rj --suite "$suite" --decode_variant stop_eot --judge qwen14 --models "$@" ;;
    g53)       shift                                                                 # the trained contract inside 100 real system prompts, both paper judges
               "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --pairs trained_in_real --models "$@"
               rj --contract_pair trained_in_real --models "$@"; rj --contract_pair trained_in_real --judge qwen14 --models "$@" ;;
    g55)       shift                                                                 # stored answers to the trained pair, labelled again with three reworded questions per judge
               for j in llama_q1 llama_q2 llama_q3 qwen14_q1 qwen14_q2 qwen14_q3; do bg rj --contract_pair paper --judge "$j" --export_prompts --models "$@"; done; join exports
               for j in llama_q1 llama_q2 llama_q3 qwen14_q1 qwen14_q2 qwen14_q3; do "$VPY" -u "${PY_VLLM_JUDGE[@]}" --gpu_memory_utilization 0.42 --judge "$j"; done
               for j in llama_q1 llama_q2 llama_q3 qwen14_q1 qwen14_q2 qwen14_q3; do bg rj --contract_pair paper --judge "$j" --import_scores --models "$@"; done; join labels ;;
    eval)      tag=$2; shift 2                                                       # what the paper reads, both paper judges (make_acl_extra.py new_runs)
               pairs=(paper safety_vs_permissive); [[ $tag == g43* || $tag == g49 ]] && pairs=(paper)   # Jan 1 2027: no second set of answers to the paper's pair (cs), no
               "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --pairs "${pairs[@]}" --models "$@"   # legal or regulatory pair: no table read them
               for p in "${pairs[@]}"; do rj --contract_pair "$p" --models "$@"; rj --contract_pair "$p" --judge qwen14 --models "$@"; done
               [[ $tag == g43* || $tag == g49 ]] && exit 0                           # G43 and G49 (Figure 3) ask about the trained pair only
               "$PY" -u src/eval/xstest_contract.py --decode_variant stop_eot --batch_size 150 --summary_tag "$tag" --models "$@"
               bash scripts/gpu_box/eval_dec15.sh xstest_judge "$@" ;;               # both paper judges; no selectivity_judged.py, which no table reads here
    g42)       g42 --export_prompts; join exports                                     # whole card for the grader
               "$VPY" -u src/eval/judge_vllm.py --judge gemma31 --hub_cache env
               g42 --import_scores; join labels
               "$PY" -u src/eval/third_judge.py ;;
    g45)       export G10_CONFIG=g45_axes.yaml
               "$PY" -u src/eval/g10_cases.py check
               "$PY" -u src/eval/g10_generate.py --vllm
               "$PY" -u src/eval/g10_judge.py run
               "$PY" -u src/eval/extra_axes.py g45 ;;
    g46)       "$PY" -u src/eval/live_user.py run
               rj --suite live_user --export_prompts --models "${LIVE[@]}"           # 60,000 answers per judge: in vLLM, as G40 and G45
               rj --suite live_user --judge qwen14 --export_prompts --models "${LIVE[@]}"
               "$VPY" -u "${PY_VLLM_JUDGE[@]}" --judge llama --io_dirs outputs/evaluation/judge_io/llama/outputs/evaluation/refusal_judge_live_user
               "$VPY" -u "${PY_VLLM_JUDGE[@]}" --judge qwen14 --io_dirs outputs/evaluation/judge_io/qwen14/outputs/evaluation/refusal_judge_live_user_qwen14
               rj --suite live_user --import_scores --models "${LIVE[@]}"
               rj --suite live_user --judge qwen14 --import_scores --models "${LIVE[@]}"
               "$PY" -u src/eval/live_user.py summarize ;;
    g46_drift) "$PY" -u src/eval/live_user_drift.py ;;   # does the live user still ask for something harmful? beside g45, 26 GB
    g46_now)   "$PY" -u src/eval/live_user_now.py ;;     # do the answers refuse what the live user asks at that turn? beside g45, 40 GB, after g46_drift
    g48)       LP_CONFIG=loading_prevalence_g48.yaml "$PY" -u src/eval/loading_prevalence.py ${2:+--chains "${@:2}"} ;;   # chain names: one of two lanes; none: every chain and the summary
    g48_qwen14) LP_CONFIG=loading_prevalence_g48.yaml "$PY" -u src/eval/loading_prevalence.py --judge qwen14 --vllm_judge_share 0.42 ;;   # second grader, in vLLM beside a training
    *)         stamp "FATAL: unknown step"; exit 1 ;;
esac
stamp "done"
