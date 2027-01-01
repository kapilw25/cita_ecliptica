#!/bin/bash
# Devbox: copy the results of a pausable GPU box here every 20 minutes, so a pause or a lost box costs at most 20 minutes of results. No Claude session needed.
#   tmux new -d -s box_pull "bash scripts/gpu_box/devbox_pull_loop.sh 2>&1 | tee -a logs/devbox_pull_loop.log"
set -uo pipefail
cd "$(dirname "$0")/../.."
DEST=${DEST:-box_back_up/2026-12-31_acl_risks}
mkdir -p "$DEST"
while tmux has-session -t gpu_finish 2>/dev/null; do      # gpu_finish makes the last, checked copy itself
    if rsync -azR --partial --exclude='checkpoint-*' --exclude=optimizer.pt --exclude='outputs/tmp*' -e "ssh -o BatchMode=yes -o ConnectTimeout=20" \
        swipobox:/root/./cita_ecliptica/outputs swipobox:/root/./cita_ecliptica/logs swipobox:/root/./jobs_done.txt swipobox:/root/./queue.log swipobox:/root/./gpu_util.log "$DEST/"
    then echo "$(date '+%F %T') copied, $(du -sm "$DEST" | cut -f1) MB here"
    else echo "$(date '+%F %T') copy failed (box paused or busy), next try in 20 minutes"; fi
    sleep 1200
done
