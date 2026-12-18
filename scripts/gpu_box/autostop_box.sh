#!/bin/bash
# Stops this vast.ai box once every queued GPU job has ended (owner order Tue Dec 15 2026: "When all GPU jobs end, copy results,
# then the box stops itself"). Runs on the box, so the stop does not depend on a Claude session being awake:
#   bash scripts/gpu_box/autostop_box.sh --check   # prints the done test once and exits
#   tmux new -d -s autostop "bash /root/cita_ecliptica/scripts/gpu_box/autostop_box.sh 2>&1 | tee -a /root/autostop.log"
# Done = every line of /root/jobs.txt has started (queue_pos), no job tmux session is left and no "python -u src/" process runs.
# After DONE_MIN minutes of done it waits for /root/results_copied (touched by the devbox after it copied the results) or
# COPY_GRACE_MIN more minutes, then stops the instance. Stop keeps the whole disk (storage still bills); /root/autostop_hold
# pauses the countdown (devbox_pull_box.sh sets it while it copies) and is ignored once older than HOLD_MAX_MIN, so a copy that
# never finishes cannot keep the box billing. A job appended to /root/jobs.txt later resets it.
# DONE_FILES (G25 box, owner Fri Dec 18 2026: "stop the GPU box once its experiments finish, after copying the results"): a box with
# no /root/jobs.txt queue counts as done only once one of these space-separated files exists (and no job session or python job runs).
set -uo pipefail
CHECK_S=${CHECK_S:-60}
DONE_MIN=${DONE_MIN:-10}
COPY_GRACE_MIN=${COPY_GRACE_MIN:-90}
KEEP=" queue health autostop gpu_watchdog gpu_util_sampler "
MARK=/root/results_copied
HOLD=${HOLD:-/root/autostop_hold}
HOLD_MAX_MIN=${HOLD_MAX_MIN:-120}
TOPIC_FILE=${TOPIC_FILE:-/root/ntfy_topic}  # same file as health_watchdog.sh; absent on this box, so pushes come from the devbox watcher
VASTAI=${VASTAI:-/opt/instance-tools/bin/vastai}
DONE_FILES=${DONE_FILES:-}

if [ -z "${CONTAINER_API_KEY:-}" ]; then CONTAINER_API_KEY=$(tr '\0' '\n' < /proc/1/environ | sed -n 's/^CONTAINER_API_KEY=//p'); fi
if [ -z "${CONTAINER_ID:-}" ]; then CONTAINER_ID=$(tr '\0' '\n' < /proc/1/environ | sed -n 's/^CONTAINER_ID=//p'); fi
if [ ! -x "$VASTAI" ] || [ -z "$CONTAINER_API_KEY" ] || [ -z "$CONTAINER_ID" ]; then
    echo "FATAL: need $VASTAI, CONTAINER_ID and CONTAINER_API_KEY to stop this box"; exit 1
fi
status=$("$VASTAI" show instance "$CONTAINER_ID" --api-key "$CONTAINER_API_KEY" --raw | python3 -c 'import json,sys; print(json.load(sys.stdin)["actual_status"])')
if [ -z "$status" ]; then echo "FATAL: the instance key could not read instance $CONTAINER_ID"; exit 1; fi
echo "$(date -u +%FT%TZ) autostop armed: instance $CONTAINER_ID is $status, key authenticates; done after ${DONE_MIN} min idle, copy grace ${COPY_GRACE_MIN} min"

push() {
    if [ -s "$TOPIC_FILE" ] && curl -s -m 10 -H "Title: GPU box" -d "$1" "https://ntfy.sh/$(cat "$TOPIC_FILE")" > /dev/null; then
        echo "pushed: $1"
    else
        echo "push not sent: $1"
    fi
}
jobs_left() { if [ -f /root/jobs.txt ]; then echo $(( $(wc -l < /root/jobs.txt) - $(cat /root/queue_pos) )); else echo 0; fi; }
flag_missing() {  # with DONE_FILES set: 0 (true) while none of them exists
    [ -z "$DONE_FILES" ] && return 1
    for f in $DONE_FILES; do [ -e "$f" ] && return 1; done
    return 0
}
job_sessions() { tmux ls -F '#{session_name}' 2>/dev/null | awk -v keep="$KEEP" 'index(keep, " " $0 " ") == 0' | tr '\n' ' '; }
hold_on() {  # the hold counts only while it is younger than HOLD_MAX_MIN
    [ -e "$HOLD" ] && [ $(( ($(date +%s) - $(stat -c %Y "$HOLD")) / 60 )) -lt "$HOLD_MAX_MIN" ]
}
py_jobs() { ps -eo args= | awk '$1 ~ /python$/ && $2 == "-u" && $3 ~ /^src\//' | wc -l; }
if [ "${1:-}" = "--check" ]; then echo "lines left $(jobs_left), job sessions: $(job_sessions), python jobs $(py_jobs), done flag missing: $(if flag_missing; then echo yes; else echo no; fi)"; exit 0; fi
if [ "${1:-}" = "--check-hold" ]; then if hold_on; then echo "hold on"; else echo "hold off"; fi; exit 0; fi

done_since=0
while true; do
    left=$(jobs_left); sess=$(job_sessions); py=$(py_jobs); now=$(date +%s)
    if [ "$left" -gt 0 ] || [ -n "$sess" ] || [ "$py" -gt 0 ] || hold_on || flag_missing; then
        if [ "$done_since" -ne 0 ]; then echo "$(date -u +%FT%TZ) not done any more (lines left $left, sessions: $sess, python jobs $py, hold $(if hold_on; then echo on; else echo off; fi))"; fi
        done_since=0
    else
        if [ "$done_since" -eq 0 ]; then done_since=$now; echo "$(date -u +%FT%TZ) every job ended; counting down"; fi
        idle_min=$(( (now - done_since) / 60 ))
        if [ "$idle_min" -ge "$DONE_MIN" ] && { [ -e "$MARK" ] || [ "$idle_min" -ge $((DONE_MIN + COPY_GRACE_MIN)) ]; }; then
            why="results copied"; if [ ! -e "$MARK" ]; then why="no copy mark after ${COPY_GRACE_MIN} min; disk is kept"; fi
            if [ -e "$HOLD" ]; then why="$why; hold older than ${HOLD_MAX_MIN} min ignored"; fi
            push "All GPU jobs done ($(tail -1 /root/jobs_done.txt 2>/dev/null || echo "$DONE_FILES")); stopping box $CONTAINER_ID now ($why)."
            if "$VASTAI" stop instance "$CONTAINER_ID" --api-key "$CONTAINER_API_KEY"; then
                echo "$(date -u +%FT%TZ) stop requested for $CONTAINER_ID"; sleep 600
            else
                push "Box $CONTAINER_ID self-stop FAILED; it keeps billing. Stop it in the vast.ai console."; sleep 600
            fi
        fi
    fi
    sleep "$CHECK_S"
done
