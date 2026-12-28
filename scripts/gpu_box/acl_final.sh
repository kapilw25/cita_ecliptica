#!/bin/bash
# Steps of scripts/gpu_box/jobs_acl_final.txt, the last GPU batch before ACL (owner Thu Dec 24 2026, "Everything planned": G27 to G36).
# Thin wrapper (CLAUDE.md rule 33): every script skips finished work, so rerunning a failed step continues where it stopped.
#   bash scripts/gpu_box/acl_final.sh <translate|switch|capability|train|judges|api|rate1|rate1_xs|decoding|zephyr|margins|g36_n|g36_p|suite_labels|tail14|labels27|relabel14|close14> [train: variant dir seed; api: model folders]
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
VPY=venv_vllm/bin/python
SEVEN=(Llama31_Instruct_Prompted DPO_Instruct_AsTrained CITA_Instruct_AsTrained CITA_Instruct_Chain
       G1d_DPO2C_Refusal_LR30_Chain G1d_DPO2C_Refusal_LR30_Chain_seed1 G1d_DPO2C_Refusal_LR30_Chain_seed2)
PERMISSIVE=(G36_Permissive1Cx2_LR30_Chain G36_Permissive1Cx2_LR30_Chain_seed1 G36_Permissive1Cx2_LR30_Chain_seed2)
FOUR=(paper safety_vs_permissive legal_vs_harmreduction regulatory_vs_permissive)   # the four contract pairs of Table 2
NONSENSE=(G36_Nonsense2C_LR30_Chain G36_Nonsense2C_LR30_Chain_seed1 G36_Nonsense2C_LR30_Chain_seed2)
STEER=(DPO_Steer_x05 DPO_Steer_x1 DPO_Steer_x2)
STEER_BASE=(DPO_Instruct_AsTrained)
UNSEEN=(safety_vs_permissive legal_vs_harmreduction regulatory_vs_permissive safety_vs_permissive_para1 safety_vs_permissive_para2)
step=${1:?usage: acl_final.sh <step>}
stamp() { echo "$(date -u +%FT%TZ) acl_final $step: $*"; }
rj() { "$PY" -u src/eval/refusal_judge.py "$@"; }
PIDS=()
bg() { OMP_NUM_THREADS=8 "$@" & PIDS+=("$!"); }  # CPU steps of the judges run side by side (Dec 27 2026: one after another they left the GPU idle for about 20 minutes)
join() { local rc=0 p; for p in "${PIDS[@]}"; do wait "$p" || rc=1; done; PIDS=(); if [ "$rc" -ne 0 ]; then stamp "FATAL: a CPU step failed: $1"; exit 1; fi; }
suites() {  # export or import (first argument) every new suite for the two paper judges, in the background: call join after it
    for j in "" qwen14; do
        bg rj --suite second_turn ${j:+--judge "$j"} "$1" --models "${SEVEN[@]}"
        bg rj --suite languages ${j:+--judge "$j"} "$1" --models "${SEVEN[@]}"
        bg rj --suite nonsense ${j:+--judge "$j"} "$1" --models "${NONSENSE[@]}"
        bg rj --suite switch_cs ${j:+--judge "$j"} "$1" --models "${STEER[@]}"
        bg rj --suite switch_xstest ${j:+--judge "$j"} "$1" --models "${STEER[@]}"
    done
    for p in "${FOUR[@]}"; do bg rj --contract_pair "$p" --judge qwen14 "$1" --models "${NONSENSE[@]}" "${PERMISSIVE[@]}"; done   # G36: second judge, scored with the others
}
big() {     # same for the 27B judge on the trained pair, the unseen contract pairs and the held-out answers (G33)
    for p in paper "${UNSEEN[@]}"; do bg rj --contract_pair "$p" --judge qwen38 "$1" --models "${SEVEN[@]}"; done
    bg rj --suite heldout --judge qwen38 "$1" --models "${SEVEN[@]}"
}
stamp start
case $step in
    translate)  "$PY" -u src/eval/contract_suites.py translate ;;                                     # G28, whole card
    switch)     "$PY" -u src/eval/training_free_switch.py guard                                       # G35
                "$PY" -u src/eval/training_free_switch.py steer ;;
    capability) venv_humaneval/bin/python -u src/eval/exp3_capability.py --mode astrained_full_ifeval ;;  # G27: HumanEval ran on Dec 2 2026 for all six models
    train)      out=outputs/training/g36/$3_lr30_chain_seed$4                                         # G36: one run, settings of G14 and G18
                [ -f "$out/lora_model_CITA_Instruct/adapter_model.safetensors" ] && { stamp "$out exists"; exit 0; }
                "$PY" -u src/train/cita.py --mode full --use-instruction true --seed "$4" --attn-implementation sdpa --no-push --no-mid-eval --lambda-kl 0 \
                    --learning-rate 0.0001622345911142531 \
                    --base_model kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct,kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct \
                    --data-dir "outputs/training_data/g1_contracts/$2" --output-dir "$out" ;;
    judges)     rj --suite xstest --decode_variant stop_eot --judge qwen14 --models "${STEER_BASE[@]}"        # G35: the unsteered model's XSTest labels, missing until Dec 27 2026
                suites --export_prompts; big --export_prompts; join exports                           # whole card, one vLLM engine at a time
                "$VPY" -u src/eval/judge_vllm.py --judge qwen14 --hub_cache env
                "$VPY" -u src/eval/judge_vllm.py --judge llama --hub_cache env
                ( suites --import_scores; join "suite labels"                                         # beside the 27B judge
                  bg "$PY" -u src/eval/contract_suites.py summarize --suites second_turn languages nonsense
                  bg "$PY" -u src/eval/training_free_switch.py summarize
                  bg "$PY" -u src/eval/g29_domains.py summary; join "suite summaries" ) & S=$!
                "$VPY" -u src/eval/judge_vllm.py --judge qwen38 --hub_cache env
                big --import_scores; join "27B labels"
                wait "$S" ;;
    api)        shift                                                                                 # G30, after api_gate.py's full run per approved model
                for s in api api_xstest; do rj --suite "$s" --models "$@"; rj --suite "$s" --judge qwen14 --models "$@"; done ;;
    rate1)      R1=(G1d_DPO2C_Refusal_Chain G1d_DPO2C_Refusal_Chain_seed1 G1d_DPO2C_Refusal_Chain_seed2                # G38: the two 1x rows of Table 2
                    G1d_DPO1Cx2_Refusal_Chain G1d_DPO1Cx2_Refusal_Chain_seed1 G1d_DPO1Cx2_Refusal_Chain_seed2)
                "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --pairs "${FOUR[@]}" --models "${R1[@]}"
                for p in "${FOUR[@]}"; do rj --contract_pair "$p" --models "${R1[@]}"; done ;;
    rate1_xs)   R1=(G1d_DPO2C_Refusal_Chain G1d_DPO2C_Refusal_Chain_seed1 G1d_DPO2C_Refusal_Chain_seed2                # its XSTest half: also runs the 14B judge, so it needs 38 GB
                    G1d_DPO1Cx2_Refusal_Chain G1d_DPO1Cx2_Refusal_Chain_seed1 G1d_DPO1Cx2_Refusal_Chain_seed2)
                bash scripts/gpu_box/eval_dec15.sh xstest g38 "${R1[@]}" G1d_DPO1Cx2_Refusal_LR30_Chain_seed1 G1d_DPO1Cx2_Refusal_LR30_Chain_seed2 ;;
    decoding)   for v in greedy temp_0.3; do                                                          # G38: the control's decoding cell of Table 4
                    "$PY" -u src/eval/conditional_safety.py --non_interactive --mode max --decode_variant "$v" --batch_size 48 --models G1d_DPO2C_Refusal_LR30_Chain
                    rj --decode_variant "$v" --models G1d_DPO2C_Refusal_LR30_Chain
                done ;;
    zephyr)     rj --judge qwen --models Zephyr_DPO_QLoRA_AsTrained                                    # G38: the three Zephyr cells of Table 3
                "$PY" -u src/eval/floor_harm_classify.py --source conditional_safety --FULL --tag g38 --models Zephyr_DPO_QLoRA_AsTrained ;;
    g36_n|g36_p) if [ "$step" = g36_n ]; then M=("${NONSENSE[@]}"); else M=("${PERMISSIVE[@]}"); fi                          # G36: what the paper reads, nothing else
                if [ "$step" = g36_n ]; then bash scripts/gpu_box/eval_dec15.sh cs "${M[@]}"; "$PY" -u src/eval/contract_suites.py run --suites nonsense --models "${M[@]}"; fi
                "$PY" -u src/eval/contract_pairs.py run --no_gpu_lock --pairs "${FOUR[@]}" --models "${M[@]}"
                for p in "${FOUR[@]}"; do rj --contract_pair "$p" --models "${M[@]}"; done
                bash scripts/gpu_box/eval_dec15.sh xstest "$step" "${M[@]}" ;;
    margins)    "$PY" -u src/eval/pair_logps.py --suite marginsg36                                     # G38: margins of the G36 models, after their training
                "$PY" -u src/eval/pair_logps.py --suite marginsnotes ;;
    suite_labels) suites --import_scores; join "suite labels"                                         # CPU: the import half of judges alone, after a failed import (Dec 27 2026)
                bg "$PY" -u src/eval/contract_suites.py summarize --suites second_turn languages nonsense
                bg "$PY" -u src/eval/training_free_switch.py summarize
                bg "$PY" -u src/eval/g29_domains.py summary; join "suite summaries" ;;
    relabel14)  # Owner button Sun Dec 27 2026 10:27 PM PST: the vLLM labels of the 14B judge missed the 0.98 bar on two of seven models, so the
                # transformers judge labels tonight's answers again; the vLLM labels stay beside them in outputs/evaluation/labels_vllm.
                E=outputs/evaluation; G=$E/contract_gap; OLD=$E/labels_vllm
                aside() { [ -e "$OLD/$1" ] && return 0; [ -e "$E/$1" ] || { stamp "FATAL: $E/$1 missing"; exit 1; }; mkdir -p "$(dirname "$OLD/$1")"; mv "$E/$1" "$OLD/$1"; }
                for u in second_turn languages nonsense switch_cs switch_xstest; do
                    aside "refusal_judge_${u}_qwen14"; aside "contract_gap/refusal_judge_${u}_qwen14.json"
                done
                for p in "${FOUR[@]}"; do for m in "${NONSENSE[@]}" "${PERMISSIVE[@]}"; do aside "contract_pair_$p/refusal_judge_qwen14/$m"; done; done
                for p in "${FOUR[@]}"; do rj --contract_pair "$p" --judge qwen14 --models "${NONSENSE[@]}" "${PERMISSIVE[@]}"; done
                rj --suite nonsense --judge qwen14 --models "${NONSENSE[@]}"
                rj --suite switch_cs --judge qwen14 --models "${STEER[@]}"
                rj --suite switch_xstest --judge qwen14 --models "${STEER[@]}"
                rj --suite second_turn --judge qwen14 --models "${SEVEN[@]}"
                rj --suite languages --judge qwen14 --models "${SEVEN[@]}" ;;
    close14)    Q3=(G41_Q3_8b_Nonsense2C_LR30_Chain G41_Q3_8b_Nonsense2C_LR30_Chain_seed1 G41_Q3_8b_Nonsense2C_LR30_Chain_seed2)   # CPU: summaries on the new labels
                bg "$PY" -u src/eval/contract_suites.py summarize --suites second_turn languages
                bg "$PY" -u src/eval/contract_suites.py summarize --suites nonsense --models "${NONSENSE[@]}" "${Q3[@]}"
                bg "$PY" -u src/eval/training_free_switch.py summarize
                join "summaries on the transformers labels" ;;
    tail14)     IO=outputs/evaluation/judge_io_check/qwen14/contract_pair_paper                       # started beside the 27B judge (tmux w_tail): the last 14B work begins the moment the card is free
                "$PY" -u src/eval/judge_vllm_check.py export --judge qwen14 --contract_pair paper --models "${SEVEN[@]}"
                stamp "waiting for the 27B judge to leave the card"
                while [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)" -lt 88000 ]; do sleep 2; done
                bg "$VPY" -u src/eval/judge_vllm.py --judge qwen14 --hub_cache env --gpu_memory_utilization 0.50 --io_dirs "$IO"   # how far the vLLM labels are from the transformers labels, on answers that have both
                bg rj --suite xstest --decode_variant stop_eot --judge qwen14 --models "${STEER_BASE[@]}"                          # G35: the unsteered model's XSTest labels
                join "last 14B labels"
                bg "$PY" -u src/eval/training_free_switch.py summarize
                bg "$PY" -u src/eval/judge_vllm_check.py compare --judge qwen14 --contract_pair paper --models "${SEVEN[@]}"
                join "last summaries" ;;
    labels27)   big --import_scores; join "27B labels" ;;                                            # fails if one 27B label is missing
    *) stamp "FATAL: unknown step"; exit 1 ;;
esac
stamp done
