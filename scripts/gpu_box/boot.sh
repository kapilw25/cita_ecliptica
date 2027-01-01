#!/bin/bash
# Runs at every start of the box (as /root/onstart.sh): a pausable box that comes back starts the job list again, and finished jobs are skipped (queue.sh).
# Nothing starts until the setup is complete: touch /root/setup.ok when environments, weights and data are in place.
exec >> /root/boot.log 2>&1
echo "$(date -u +%FT%TZ) boot"
[ -f /root/setup.ok ] || { echo "setup not complete, nothing started"; exit 0; }
tmux has-session -t queue 2>/dev/null && { echo "queue runs already"; exit 0; }
echo 0 > /root/queue_pos
export HF_HOME=/root/hf HF_HUB_OFFLINE=1 WANDB_MODE=offline HF_DATASETS_OFFLINE=1
tmux start-server; for v in HF_HOME HF_HUB_OFFLINE WANDB_MODE HF_DATASETS_OFFLINE; do tmux set-environment -g "$v" "${!v}" 2>/dev/null; done   # a tmux server that ran before keeps its own environment (Fri Jan 1 2027: the first job looked for the models online)
tmux new -d -s gpu_util_sampler 'while true; do echo "$(date +%s) $(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits | head -1)" >> /root/gpu_util.log; sleep 30; done'
tmux new -d -s queue "MAX=4 TRAIN_SETTLE=45 INFER_SETTLE=45 bash /root/cita_ecliptica/scripts/gpu_box/queue.sh 2>&1 | tee -a /root/queue.log"
echo "$(date -u +%FT%TZ) queue started"
