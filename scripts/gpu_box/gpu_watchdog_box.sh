#!/bin/bash
# GPU watchdog that runs on the GPU box itself and never calls Claude (owner Sat Dec 5 2026: "I can NOT afford claude credits being
# burnt ... build an HARD CODED watchdog ... without burning any of claude's token").
# Every SAMPLE_S seconds: one status line (GPU util, memory, power, free disk, compute processes, active lanes) appended to $LOG.
# Phone push (ntfy topic in $TOPIC_FILE), each once per episode, only for:
#   - every sample of the last ALERT_MIN minutes under ALERT_UTIL% (owner rule Dec 2: phone only when under 25% for 15 min straight);
#   - a lane job that exits non-zero (lines already present at start are treated as seen);
#   - free disk under DISK_MIN_GB.
# Start on the box:  tmux new -d -s gpu_watchdog "bash /workspace/cita_ecliptica/scripts/gpu_box/gpu_watchdog_box.sh"
# Watch it live:     tmux attach -t gpu_watchdog      or      tail -f /workspace/gpu_status.log
set -u
SAMPLE_S=${SAMPLE_S:-60}
ALERT_UTIL=${ALERT_UTIL:-25}
ALERT_MIN=${ALERT_MIN:-15}
DISK_MIN_GB=${DISK_MIN_GB:-15}
LOG=${LOG:-/workspace/gpu_status.log}
TOPIC_FILE=${TOPIC_FILE:-/workspace/ntfy_topic}
SEEN=${SEEN:-/workspace/gpu_watchdog_seen_fails.txt}
ALERT_S=${ALERT_S:-$(( ALERT_MIN * 60 ))}   # window in seconds (tests set it directly)
WINDOW=$(( ALERT_S / SAMPLE_S ))
if [ "$WINDOW" -lt 1 ]; then WINDOW=1; fi
hist=()
low_sent=0
disk_sent=0

stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }

push() {
    if [ -s "$TOPIC_FILE" ]; then
        if curl -s -m 10 -H "Title: GPU box" -d "$1" "https://ntfy.sh/$(cat "$TOPIC_FILE")" > /dev/null; then
            echo "$(stamp) PUSHED $1" >> "$LOG"
        else
            echo "$(stamp) PUSH FAILED $1" >> "$LOG"
        fi
    else
        echo "$(stamp) ALERT (no topic file, not pushed) $1" >> "$LOG"
    fi
}

fail_lines() { cat /workspace/lane*_status.txt 2>/dev/null | grep -E "EXIT=[1-9]"; }

fail_lines | sort -u > "$SEEN"
echo "$(stamp) watchdog started: sample ${SAMPLE_S}s, phone alert under ${ALERT_UTIL}% for ${ALERT_MIN} min, disk under ${DISK_MIN_GB} GB" >> "$LOG"

while true; do
    read -r util mem pw lim <<< "$(nvidia-smi --query-gpu=utilization.gpu,memory.used,power.draw,power.limit --format=csv,noheader,nounits | head -1 | tr -d ',')"
    disk=$(df --output=avail -BG /workspace | tail -1 | tr -dc 0-9)
    procs=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | grep -c .)
    lanes=0
    for f in /workspace/lane*_status.txt; do
        [ -e "$f" ] || continue
        if ! tail -n 1 "$f" | grep -qE "LANE DONE|STOPPED"; then lanes=$((lanes + 1)); fi
    done
    echo "$(stamp) gpu ${util}% mem $((mem / 1024)) GB power ${pw%.*}/${lim%.*} W disk ${disk} GB procs ${procs} lanes ${lanes}" >> "$LOG"

    # low utilization: every sample in the window under ALERT_UTIL
    hist+=("$util")
    if [ "${#hist[@]}" -gt "$WINDOW" ]; then hist=("${hist[@]:1}"); fi
    all_low=1
    for u in "${hist[@]}"; do
        if [ "$u" -ge "$ALERT_UTIL" ]; then all_low=0; fi
    done
    if [ "${#hist[@]}" -ge "$WINDOW" ] && [ "$all_low" = 1 ]; then
        if [ "$low_sent" = 0 ]; then
            push "GPU under ${ALERT_UTIL}% for ${ALERT_MIN} min (now ${util}%, ${procs} GPU processes, ${lanes} active lanes, disk ${disk} GB)"
            low_sent=1
        fi
    elif [ "$util" -ge "$ALERT_UTIL" ]; then
        low_sent=0
    fi

    # a lane job that exited non-zero since the last check
    fail_lines | sort -u > "$SEEN.now"
    new=$(comm -13 "$SEEN" "$SEEN.now")
    if [ -n "$new" ]; then
        push "Job failed: $(echo "$new" | head -3 | cut -c1-200 | tr '\n' ' ')"
        mv "$SEEN.now" "$SEEN"
    fi

    # free disk
    if [ "$disk" -lt "$DISK_MIN_GB" ]; then
        if [ "$disk_sent" = 0 ]; then push "Disk low: ${disk} GB free (< ${DISK_MIN_GB} GB)"; disk_sent=1; fi
    else
        disk_sent=0
    fi
    sleep "$SAMPLE_S"
done
