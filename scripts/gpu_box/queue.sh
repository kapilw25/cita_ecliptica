#!/bin/bash
# Start on the box: tmux new -d -s queue "MAX=3 bash /root/queue.sh 2>&1 | tee -a /root/queue.log" (copy of /root/queue.sh, Sat Nov 28 2026).
# GPU job queue for the List 1 tasks. Reads /root/jobs.txt one line at a time ("name|command") and
# starts each line in its own tmux session once fewer than MAX GPU jobs run (top-level "python -u src/..." processes;
# data-loader workers and MPS clients each count once, since nvidia-smi shows all MPS clients as one server) AND
# enough GPU memory is free: names starting "train_" need TRAIN_GB, others INFER_GB. Free memory counts only what running
# multi-step jobs cannot claim back: every running job session (any tmux session but the service ones and w_* waiters) reserves
# its peak (train_* PEAK_TRAIN_GB, g10* PEAK_G10_GB, any other PEAK_INFER_GB) minus what its processes hold now, so a job never
# takes the memory a chain frees for a moment between two steps (Tue Dec 15 2026: G10 lane 3 died out of memory at start, and
# the Llama DPO to SwiPO-S step change would have left 43 GB free for a 38 GB evaluation; at 11:13 PM PST the G24 SwiPO-R
# training started while one of three evaluation chains was between two judge steps and died out of memory within a minute,
# because only train_* and g10* sessions reserved memory).
# A line whose name starts with "wait_" runs in the foreground and holds the queue until it ends.
# Lines appended later are picked up. Each job appends "EXIT <code> <name> <time>" to /root/jobs_done.txt;
# a failed job is visible there and in its own log, and does not stop the jobs queued after it.
set -uo pipefail
MAX=${MAX:-4}
TRAIN_GB=${TRAIN_GB:-40}
INFER_GB=${INFER_GB:-24}
PEAK_TRAIN_GB=${PEAK_TRAIN_GB:-40}
PEAK_G10_GB=${PEAK_G10_GB:-45}
PEAK_INFER_GB=${PEAK_INFER_GB:-$INFER_GB}
SERVICE='^(queue|health|setup|setup2|prefetch|ssh_tmux|autostop|gpu_watchdog|gpu_util_sampler|w_.*)$'  # sessions that hold no GPU job
JOB_GB=/root/job_gb.txt  # optional lines "name GB": this job's peak, used instead of the defaults (Dec 27 2026: small answer jobs fit beside two trainings, a 14B judge does not)
own_gb() { awk -v n="$1" '$1 == n {g = $2} END {print g}' "$JOB_GB" 2>/dev/null; }
cd /root/cita_ecliptica
touch /root/jobs.txt /root/jobs_done.txt
i=$(cat /root/queue_pos 2>/dev/null || echo 0)
free_gb() { echo $(( $(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1) / 1024 )); }
reserve_gb() {  # GB that running job sessions may still claim: their peak minus what their process trees hold now
    local apps s peak root pids held total=0
    apps=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits)
    for s in $(tmux ls -F '#{session_name}' 2>/dev/null | grep -Ev "$SERVICE"); do
        peak=$PEAK_INFER_GB
        if [[ "$s" == train_* ]]; then peak=$PEAK_TRAIN_GB; fi
        if [[ "$s" == g10* ]]; then peak=$PEAK_G10_GB; fi
        if [ -n "$(own_gb "$s")" ]; then peak=$(own_gb "$s"); fi
        root=$(tmux list-panes -t "$s" -F '#{pane_pid}' | head -1)
        pids=" $(pstree -p "$root" | grep -o '([0-9]*)' | tr -d '()' | tr '\n' ' ')"
        held=$(echo "$apps" | awk -F', ' -v p="$pids" 'index(p, " " $1 " ") {m += $2} END {print int(m / 1024)}')
        if [ "$held" -lt "$peak" ]; then total=$((total + peak - held)); fi
    done
    echo "$total"
}
avail_gb() { echo $(( $(free_gb) - $(reserve_gb) )); }
gpu_jobs() { ps -eo pid=,ppid=,args= | awk '$3 ~ /python$/ && $4 == "-u" && $5 ~ /^src\// {pid[$1] = 1; par[$1] = $2} END {n = 0; for (p in pid) if (!(par[p] in pid)) n++; print n}'; }
while true; do
    total=$(wc -l < /root/jobs.txt)
    if [ "$i" -ge "$total" ]; then sleep 60; continue; fi
    line=$(sed -n "$((i + 1))p" /root/jobs.txt)
    name=${line%%|*}
    cmd=${line#*|}
    if [ -f "logs/$name.done" ]; then i=$((i + 1)); echo "$i" > /root/queue_pos; continue; fi   # finished earlier: boot.sh starts the list again after a pausable box comes back
    if [[ "$name" == wait_* ]]; then
        echo "$(date -u +%H:%M) holding queue: $name"
        bash -c "$cmd"
        echo "EXIT $? $name $(date -u +%H:%M)" >> /root/jobs_done.txt
    else
        need=$INFER_GB; settle=${INFER_SETTLE:-90}
        if [[ "$name" == train_* ]]; then need=$TRAIN_GB; settle=${TRAIN_SETTLE:-240}; fi
        if [ -n "$(own_gb "$name")" ]; then need=$(own_gb "$name"); fi
        while [ "$(gpu_jobs)" -ge "$MAX" ] || [ "$(avail_gb)" -lt "$need" ]; do sleep 30; done
        tmux new -d -s "$name" "source venv_CITA/bin/activate && export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True && set -o pipefail && $cmd; echo \"EXIT \$? $name \$(date -u +%H:%M)\" >> /root/jobs_done.txt"
        echo "$(date -u +%H:%M) started $name (needs ${need} GB, $(free_gb) GB free, $(reserve_gb) GB reserved for running chains, $(gpu_jobs) GPU jobs at start)"
        sleep $settle  # let the new job allocate its memory before checking again
    fi
    i=$((i + 1))
    echo "$i" > /root/queue_pos
done
