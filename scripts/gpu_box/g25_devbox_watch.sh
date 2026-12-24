#!/bin/bash
# Devbox side of the G25 run (owner Fri Dec 18 2026: copy the results to the devbox, then stop the box). Checks the box every 5 minutes;
# on logs/g25.done it copies outputs/evaluation and logs to box_back_up/<date>/, checks the summary arrived, then touches
# /root/results_copied so the box's autostop session stops the instance (its own key, on the box). On logs/g25.failed it copies the logs
# only and exits 1 (no copy mark: autostop then waits its 90-minute grace, time to fix and rerun). No credential is used here but ssh.
#   bash scripts/gpu_box/g25_devbox_watch.sh 2>&1 | tee -a logs/g25_devbox_watch.log
set -uo pipefail
cd "$(dirname "$0")/../.."
SSH="ssh -p ${PORT:-20050} -o BatchMode=yes -o ConnectTimeout=30"
HOST=${HOST:-root@38.135.35.197}
BOX=/root/cita_ecliptica
DEST=box_back_up/${DATE:-2026-12-18}/cita_ecliptica
DONE_FLAG=${DONE_FLAG:-g25.done}            # the last job's flag (g70b.done once the 70B run is queued after G25, owner pick Dec 18)
FAIL_FLAGS=${FAIL_FLAGS:-g25.failed}
SUMMARY=${SUMMARY:-contract_gap/multiturn_contract.json}   # a result file that must have arrived before the box may stop
EXTRA_DIRS=${EXTRA_DIRS:-}                  # more folders under outputs/ to copy, e.g. "training/g36 rebuttal" (Dec 24)
state() { $SSH "$HOST" "cd $BOX/logs; if [ -f $DONE_FLAG ]; then echo done; else for f in $FAIL_FLAGS; do [ -f \$f ] && { echo failed; exit; }; done; echo running; fi" 2>/dev/null | tail -1; }
while true; do
    s=$(state)
    [ "$s" = done ] || [ "$s" = failed ] && break
    sleep 300
done
mkdir -p "$DEST/outputs" "$DEST/logs"
rsync -a --partial -e "$SSH" "$HOST:$BOX/logs/" "$DEST/logs/"
if [ "$s" = failed ]; then
    echo "$(date -u +%FT%TZ) G25 FAILED on the box; logs copied to $DEST/logs (no copy mark, autostop grace runs)"; tail -5 "$DEST/logs/g25_multiturn.log"; exit 1
fi
rsync -a --partial -e "$SSH" "$HOST:$BOX/outputs/evaluation" "$DEST/outputs/"
for d in $EXTRA_DIRS; do
    mkdir -p "$DEST/outputs/$d"
    rsync -a --partial -e "$SSH" "$HOST:$BOX/outputs/$d/" "$DEST/outputs/$d/" || { echo "$(date -u +%FT%TZ) copy of outputs/$d failed; no copy mark set"; exit 1; }
done
if [ ! -s "$DEST/outputs/evaluation/$SUMMARY" ]; then
    echo "$(date -u +%FT%TZ) G25 done but the summary did not arrive; no copy mark set"; exit 1
fi
$SSH "$HOST" "touch /root/results_copied" 2>/dev/null
echo "$(date -u +%FT%TZ) G25 DONE; results copied to $DEST ($(du -sh "$DEST" | cut -f1)); copy mark set, the box stops itself in about 10 minutes"
