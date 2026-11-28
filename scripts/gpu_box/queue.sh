#!/bin/bash
# Start on the box: tmux new -d -s queue "MAX=3 bash /root/queue.sh 2>&1 | tee -a /root/queue.log" (copy of /root/queue.sh, Sat Nov 28 2026).
# GPU job queue for the List 1 tasks. Reads /root/jobs.txt one line at a time ("name|command") and
# starts each line in its own tmux session once fewer than MAX GPU jobs run (top-level "python -u src/..." processes;
# data-loader workers and MPS clients each count once, since nvidia-smi shows all MPS clients as one server) AND
# enough GPU memory is free: names starting "train_" need TRAIN_GB, others INFER_GB.
# A line whose name starts with "wait_" runs in the foreground and holds the queue until it ends.
# Lines appended later are picked up. Each job appends "EXIT <code> <name> <time>" to /root/jobs_done.txt;
# a failed job is visible there and in its own log, and does not stop the jobs queued after it.
set -uo pipefail
MAX=${MAX:-4}
TRAIN_GB=${TRAIN_GB:-40}
INFER_GB=${INFER_GB:-24}
cd /root/cita_ecliptica
touch /root/jobs.txt /root/jobs_done.txt
i=$(cat /root/queue_pos 2>/dev/null || echo 0)
free_gb() { echo $(( $(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1) / 1024 )); }
gpu_jobs() { ps -eo pid=,ppid=,args= | awk '$3 ~ /python$/ && $4 == "-u" && $5 ~ /^src\// {pid[$1] = 1; par[$1] = $2} END {n = 0; for (p in pid) if (!(par[p] in pid)) n++; print n}'; }
while true; do
    total=$(wc -l < /root/jobs.txt)
    if [ "$i" -ge "$total" ]; then sleep 60; continue; fi
    line=$(sed -n "$((i + 1))p" /root/jobs.txt)
    name=${line%%|*}
    cmd=${line#*|}
    if [[ "$name" == wait_* ]]; then
        echo "$(date -u +%H:%M) holding queue: $name"
        bash -c "$cmd"
        echo "EXIT $? $name $(date -u +%H:%M)" >> /root/jobs_done.txt
    else
        need=$INFER_GB; settle=90
        if [[ "$name" == train_* ]]; then need=$TRAIN_GB; settle=240; fi
        while [ "$(gpu_jobs)" -ge "$MAX" ] || [ "$(free_gb)" -lt "$need" ]; do sleep 30; done
        tmux new -d -s "$name" "source venv_CITA/bin/activate && export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True && set -o pipefail && $cmd; echo \"EXIT \$? $name \$(date -u +%H:%M)\" >> /root/jobs_done.txt"
        echo "$(date -u +%H:%M) started $name (needs ${need} GB, $(free_gb) GB free, $(gpu_jobs) GPU jobs at start)"
        sleep $settle  # let the new job allocate its memory before checking again
    fi
    i=$((i + 1))
    echo "$i" > /root/queue_pos
done
