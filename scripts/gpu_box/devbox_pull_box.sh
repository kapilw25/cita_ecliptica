#!/bin/bash
# Copies everything the GPU box made to the devbox before the box stops (owner Wed Dec 16 2026 ~12:10 AM PST: "make sure to STOP the
# GPU instance when all tasks finished and then you move everything to this devbox or huggingface"; the anonymous HF account's private
# storage was full on Dec 5, so the copy goes to box_back_up/<date>/ on the devbox). Runs in a devbox tmux, no Claude tokens:
#   bash scripts/gpu_box/devbox_pull_box.sh --now   # one copy pass now (pre-copy while jobs run), then exits
#   tmux new -d -s box_pull "bash scripts/gpu_box/devbox_pull_box.sh 2>&1 | tee -a logs/devbox_pull_box.log"
# Loop mode waits until autostop_box.sh --check says every job ended, holds the box's self-stop (/root/autostop_hold), copies again,
# proves nothing is left to copy (rsync dry run lists no file), touches /root/results_copied and lifts the hold, so the box stops
# 10 minutes later. A failed copy keeps the hold; autostop_box.sh ignores a hold older than HOLD_MAX_MIN, so the box still stops.
set -uo pipefail
PORT=${PORT:-27143}
HOST=${HOST:-root@162.43.170.108}
CHECK_S=${CHECK_S:-300}
DEST=${DEST:-/workspace/cita_ecliptica/box_back_up/$(date +%F)}
SSH="ssh -o BatchMode=yes -o ConnectTimeout=15 -p $PORT"
REPO_EXCL=(--exclude=/venv_CITA --exclude=/venv_vllm --exclude=/.git --exclude=/wheels --exclude=.env --exclude='.env.*' --exclude='*.env' --exclude=__pycache__)
ROOT_EXCL=(--exclude=/cita_ecliptica --exclude='/.*' --exclude=/backup_outputs.tar --exclude='*.env' --exclude='/probe_proxy*.bin' --exclude=/AGENTS.md --exclude=/CLAUDE.md)
mkdir -p "$DEST/cita_ecliptica" "$DEST/root"

BIG=(outputs/training/g24 outputs/training/g1 outputs/training/g18 outputs/training/g16 outputs/evaluation tensorboard_logs)
copy_pass() {  # the big folders in parallel (one ssh stream moves ~4 MB/s at 225 ms), then the repo (no venvs, .git, wheels or
               # env files) and the box's /root files
    local d pids=() rc=0
    for d in "${BIG[@]}"; do
        mkdir -p "$DEST/cita_ecliptica/$d"
        rsync -a --partial -e "$SSH" "${REPO_EXCL[@]}" "$HOST:/root/cita_ecliptica/$d/" "$DEST/cita_ecliptica/$d/" & pids+=($!)
    done
    for d in "${pids[@]}"; do wait "$d" || rc=1; done
    [ "$rc" -eq 0 ] &&
    rsync -a --partial -e "$SSH" "${REPO_EXCL[@]}" "$HOST:/root/cita_ecliptica/" "$DEST/cita_ecliptica/" &&
    rsync -a --partial -e "$SSH" "${ROOT_EXCL[@]}" "$HOST:/root/" "$DEST/root/"
}
left_to_copy() {  # repo files a further pass would still transfer (0 = complete; -1 = the dry run failed). /root is left out:
                  # health.log and queue.log keep growing after the last job, so they would never compare equal
    local out
    if ! out=$(rsync -a -n --out-format='%n' -e "$SSH" "${REPO_EXCL[@]}" "$HOST:/root/cita_ecliptica/" "$DEST/cita_ecliptica/"); then echo -1; return; fi
    echo "$out" | grep -v '/$' | grep -c .
}

if [ "${1:-}" = "--now" ]; then
    t0=$(date +%s); copy_pass; rc=$?
    echo "$(date -u +%FT%TZ) pre-copy exit $rc in $(( ($(date +%s) - t0) / 60 )) min, $(du -sh "$DEST" | cut -f1) in $DEST"; exit "$rc"
fi

while true; do
    chk=$($SSH "$HOST" "bash /root/cita_ecliptica/scripts/gpu_box/autostop_box.sh --check" 2>/dev/null | tail -1)
    if [[ "$chk" == "lines left 0, job sessions: , python jobs 0" ]]; then
        echo "$(date -u +%FT%TZ) every job ended ($chk); holding the self-stop and copying"
        $SSH "$HOST" "touch /root/autostop_hold"
        t0=$(date +%s)
        if copy_pass; then
            n=$(left_to_copy)
            if [ "$n" -eq 0 ]; then
                $SSH "$HOST" "touch /root/results_copied && rm -f /root/autostop_hold"
                echo "COPIED|$(du -sh "$DEST" | cut -f1) in $DEST after $(( ($(date +%s) - t0) / 60 )) min; box stops in 10 min"
                date -u +%FT%TZ > "$DEST/COPIED"; exit 0
            fi
            echo "ALERT|copy pass ended but $n files still differ; hold kept, retrying"
        else
            echo "ALERT|copy pass failed (rsync exit $?); hold kept, retrying"
        fi
    elif [ -z "$chk" ]; then
        echo "$(date -u +%FT%TZ) box did not answer the check"
    fi
    sleep "$CHECK_S"
done
