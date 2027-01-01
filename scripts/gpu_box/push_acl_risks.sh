#!/bin/bash
# Devbox to GPU box: the data and result files that jobs_acl_risks.txt reads, several streams at once. No key is copied.
#   bash scripts/gpu_box/push_acl_risks.sh 2>&1 | tee logs/push_acl_risks.log
set -uo pipefail
cd "$(dirname "$0")/../.."
P=(outputs/training_data/g1_contracts outputs/training/chain/CITA_Instruct outputs/training/qwen3/14b/SFT_Instruct outputs/training/qwen3/14b/DPO_Instruct
   outputs/training/g1/d_dpo2c_refusal_lr30_chain outputs/training/g1/d_dpo2c_refusal_lr30_chain_seed1 outputs/training/g1/d_dpo2c_refusal_lr30_chain_seed2
   outputs/evaluation/Conditional_Safety_Evaluation outputs/evaluation/g45_axes outputs/evaluation/live_user outputs/evaluation/contract_gap outputs/evaluation/contract_pairs_io)
while IFS= read -r d; do P+=("$d"); done < <(find outputs/evaluation -maxdepth 1 -type d \( -name 'refusal_judge*' -o -name 'contract_pair_*' -o -name 'floor_heldout' -o -name 'XSTest*' -o -name 'xstest*' \) | sort)
send() {
    for t in 1 2 3 4 5; do
        rsync -azR --partial --exclude='.*' --exclude=optimizer.pt --exclude='checkpoint-*' -e "ssh -o BatchMode=yes -o ConnectTimeout=30" "$1" swipobox:/root/cita_ecliptica/ && { echo "$(date +%T) sent $1"; return 0; }
        echo "$(date +%T) try $t failed: $1"; sleep 5
    done
    return 1
}
export -f send
printf '%s\0' "${P[@]}" | xargs -0 -P 10 -I{} bash -c 'send "$1"' _ {} && echo "$(date +%T) PUSH DONE ${#P[@]} folders"
