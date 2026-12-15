#!/bin/bash
# GPU start lock read by contract_pairs.py, cosa_benchmark.py and the lane lines of g16_controls.py (contract_pairs.gpu_lock.script).
# Single-machine stand-in: waits until <mib> MiB of GPU memory are free, then returns. The priority argument is accepted and ignored.
#   scripts/wait_gpu.sh <mib> [priority]
set -euo pipefail
need=${1:?usage: scripts/wait_gpu.sh <mib> [priority]}
while true; do
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
    if [ "$free" -ge "$need" ]; then
        exit 0
    fi
    echo "$(date -u +%H:%M) wait_gpu: ${free} MiB free, waiting for ${need} MiB"
    sleep 30
done
