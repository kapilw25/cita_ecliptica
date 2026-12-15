#!/bin/bash
# Hold a queued job (scripts/gpu_box/queue.sh) until its input files exist and the GPU has <free_mib> free; while an input is missing,
# FATAL (exit 1) as soon as a parent job has ended with a nonzero exit or every parent has ended (G24 dependent trainings and coupling,
# Mon Dec 14 2026). Parents are queue job names, comma-separated, read from /root/jobs_done.txt ("EXIT <code> <name> <time>").
#   bash scripts/gpu_box/wait_inputs.sh <free_mib> <parent[,parent...]> <file> [<file> ...]
set -euo pipefail
need=${1:?usage: wait_inputs.sh <free_mib> <parents> <file>...}
parents=${2:?usage: wait_inputs.sh <free_mib> <parents> <file>...}
shift 2
[ $# -gt 0 ] || { echo "FATAL: wait_inputs.sh: no input files given"; exit 1; }
done_file=${JOBS_DONE:-/root/jobs_done.txt}
IFS=',' read -r -a plist <<< "$parents"
stamp() { echo "$(date -u +%FT%TZ) wait_inputs: $*"; }
i=0
while true; do
    missing=()
    for f in "$@"; do [ -e "$f" ] || missing+=("$f"); done
    ended=0
    for p in "${plist[@]}"; do
        code=$(awk -v n="$p" '$1 == "EXIT" && $3 == n {c = $2} END {print c}' "$done_file")
        if [ -n "$code" ] && [ "$code" != 0 ] && [ ${#missing[@]} -gt 0 ]; then stamp "FATAL: parent job $p exited $code"; exit 1; fi
        [ -n "$code" ] && ended=$((ended + 1))
    done
    if [ ${#missing[@]} -eq 0 ]; then
        free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
        if [ "$free" -ge "$need" ]; then stamp "inputs present, ${free} MiB free (need ${need}): go"; exit 0; fi
        [ $((i % 10)) -eq 0 ] && stamp "inputs present, ${free} MiB free, waiting for ${need}"
    else
        if [ "$ended" -eq ${#plist[@]} ]; then stamp "FATAL: every parent ended, still missing: ${missing[*]}"; exit 1; fi
        [ $((i % 10)) -eq 0 ] && stamp "${#missing[@]} of $# inputs missing (${missing[0]} ...), ${ended} of ${#plist[@]} parents ended"
    fi
    i=$((i + 1))
    sleep 60
done
