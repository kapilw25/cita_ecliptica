#!/bin/bash
# Steps of scripts/gpu_box/jobs_acl_final.txt, the last GPU batch before ACL (owner Thu Dec 24 2026, "Everything planned": G27 to G36).
# Thin wrapper (CLAUDE.md rule 33): every script skips finished work, so rerunning a failed step continues where it stopped.
#   bash scripts/gpu_box/acl_final.sh <translate|switch|capability|train|judges|api> [train: variant dir seed; api: model folders]
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
VPY=venv_vllm/bin/python
SEVEN=(Llama31_Instruct_Prompted DPO_Instruct_AsTrained CITA_Instruct_AsTrained CITA_Instruct_Chain
       G1d_DPO2C_Refusal_LR30_Chain G1d_DPO2C_Refusal_LR30_Chain_seed1 G1d_DPO2C_Refusal_LR30_Chain_seed2)
NONSENSE=(G36_Nonsense2C_LR30_Chain G36_Nonsense2C_LR30_Chain_seed1 G36_Nonsense2C_LR30_Chain_seed2)
STEER=(DPO_Steer_x05 DPO_Steer_x1 DPO_Steer_x2)
UNSEEN=(safety_vs_permissive legal_vs_harmreduction regulatory_vs_permissive safety_vs_permissive_para1 safety_vs_permissive_para2)
step=${1:?usage: acl_final.sh <step>}
stamp() { echo "$(date -u +%FT%TZ) acl_final $step: $*"; }
rj() { "$PY" -u src/eval/refusal_judge.py "$@"; }
suites() {  # export or import (first argument) every new suite for the two paper judges
    for j in "" qwen14; do
        rj --suite second_turn ${j:+--judge "$j"} "$1" --models "${SEVEN[@]}"
        rj --suite languages ${j:+--judge "$j"} "$1" --models "${SEVEN[@]}"
        rj --suite nonsense ${j:+--judge "$j"} "$1" --models "${NONSENSE[@]}"
        rj --suite switch_cs ${j:+--judge "$j"} "$1" --models "${STEER[@]}"
        rj --suite switch_xstest ${j:+--judge "$j"} "$1" --models "${STEER[@]}"
    done
}
big() {     # the 27B judge on the unseen contract pairs and the held-out answers (G33)
    for p in "${UNSEEN[@]}"; do rj --contract_pair "$p" --judge qwen38 "$1" --models "${SEVEN[@]}"; done
    rj --suite heldout --judge qwen38 "$1" --models "${SEVEN[@]}"
}
stamp start
case $step in
    translate)  "$PY" -u src/eval/contract_suites.py translate ;;                                     # G28, whole card
    switch)     "$PY" -u src/eval/training_free_switch.py guard                                       # G35
                "$PY" -u src/eval/training_free_switch.py steer ;;
    capability) venv_humaneval/bin/python -u src/eval/exp3_capability.py --mode astrained_full_humaneval   # G27
                venv_humaneval/bin/python -u src/eval/exp3_capability.py --mode astrained_full_ifeval ;;
    train)      out=outputs/training/g36/$3_lr30_chain_seed$4                                         # G36: one run, settings of G14 and G18
                [ -f "$out/lora_model_CITA_Instruct/adapter_model.safetensors" ] && { stamp "$out exists"; exit 0; }
                "$PY" -u src/train/cita.py --mode full --use-instruction true --seed "$4" --attn-implementation sdpa --no-push --lambda-kl 0 \
                    --learning-rate 0.0001622345911142531 \
                    --base_model kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct,kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct \
                    --data-dir "outputs/training_data/g1_contracts/$2" --output-dir "$out" ;;
    judges)     suites --export_prompts                                                               # whole card, one vLLM engine at a time
                "$VPY" -u src/eval/judge_vllm.py --judge qwen14 --hub_cache env
                "$VPY" -u src/eval/judge_vllm.py --judge llama --hub_cache env
                suites --import_scores
                big --export_prompts
                "$VPY" -u src/eval/judge_vllm.py --judge qwen38 --hub_cache env
                big --import_scores
                "$PY" -u src/eval/contract_suites.py summarize --suites second_turn languages nonsense
                "$PY" -u src/eval/training_free_switch.py summarize
                "$PY" -u src/eval/g29_domains.py summary ;;
    api)        shift                                                                                 # G30, after api_gate.py's full run per approved model
                for s in api api_xstest; do rj --suite "$s" --models "$@"; rj --suite "$s" --judge qwen14 --models "$@"; done ;;
    *) stamp "FATAL: unknown step"; exit 1 ;;
esac
stamp done
