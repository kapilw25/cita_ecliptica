#!/bin/bash
# Devbox side: copy finished results while the jobs still run, so the last copy before the stop is short (measured Dec 28 2026: the link gives
# 1.1 MB/s on one connection and 1.8 MB/s on four, and each training writes 1.4 GB). Same files as devbox_stop_box.sh, which still copies the
# rest and checks everything twice. Ends by itself when that script says every job has ended.
#   tmux new -d -s early_copy 'bash scripts/gpu_box/devbox_early_copy.sh 2>&1 | tee -a logs/early_copy.log'
set -uo pipefail
cd "$(dirname "$0")/../.."
DEST=${DEST:-box_back_up/2026-12-27/cita_ecliptica}; EVERY=${EVERY:-600}; ROOT=/root/cita_ecliptica
export RSYNC_RSH="ssh -o BatchMode=yes -o ConnectTimeout=30 -o LogLevel=ERROR -o ServerAliveInterval=30"
say() { echo "$(TZ=America/Los_Angeles date '+%a %b %-d %-I:%M %p PST') $*"; }
one() {  # one checkpoint folder of a finished training
    rsync -a --partial -R "swipobox:$ROOT/./$1" "$DEST/" 2>/dev/null
}
export -f one; export DEST ROOT
from=$(wc -l < logs/box_stop.log)                      # only lines written after this start count
while ! tail -n +$((from + 1)) logs/box_stop.log | grep -q "every job has ended"; do
    t0=$(date +%s)
    rsync -a -z --compress-choice=zstd --compress-level=3 --partial --exclude='checkpoint-*' --exclude='/outputs/tmp_merged*' \
        --exclude=/outputs/training/{g1,g18,g5,chain,losses} --exclude='.*' -R "swipobox:$ROOT/./outputs" "swipobox:$ROOT/./logs" "$DEST/"
    rc=$?
    todo=$(ssh -n -o BatchMode=yes -o ConnectTimeout=30 -o LogLevel=ERROR swipobox "cd $ROOT && for d in outputs/training/g39/* outputs/training/g41/*; do [ -f \$d/run_config.json ] && ls -d \$d/checkpoint-*; done" 2>/dev/null)
    new=(); for c in $todo; do [ -f "$DEST/$c/.copied" ] || new+=("$c"); done
    if [ ${#new[@]} -gt 0 ]; then
        printf '%s\n' "${new[@]}" | xargs -P 4 -I{} bash -c 'one "$1" && touch "$DEST/$1/.copied"' _ {} || rc=1
    fi
    say "pass done in $(( $(date +%s) - t0 )) s, code $rc, ${#new[@]} checkpoint folders"
    sleep "$EVERY"
done
say "the stop script copies the rest now; early copy ends"
