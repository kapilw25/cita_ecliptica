#!/bin/bash
# Devbox side of the owner's phone alerts (owner Mon Dec 14 2026: "CLAUDE MOBILE ALERTs ... hourly - about GPU utilization, ETAs and
# updates date_time of stopping GPU? -- IMMEDIATE alert: (GPU idle, failed job, low disk, etc)"; the ntfy topic is not on the devbox).
# Waits without using Claude tokens: every CHECK_S seconds it reads the box's health.log (written by health_watchdog.sh) and jobs_done.txt
# over ssh, and exits with ONE line only when there is something to send, so the Claude session wakes once and pushes it:
#   ALERT|<why>   a job exited non-zero, free disk under DISK_MIN_GB, the box unreachable twice, or every sample of the last IDLE_MIN minutes
#                 under IDLE_PCT (/root/gpu_util.log, one sample per 15 s, 0 when the card draws under 115 W: the raw counter can stick at 100%)
#   HOURLY|<average of the last 15 minutes>, <last health line>   every REPORT_S seconds
#   bash scripts/gpu_box/devbox_alert_watch.sh            # run in the background from the Claude session; rerun after each wake
set -uo pipefail
PORT=${PORT:-9029}
HOST=${HOST:-root@23.246.154.113}
CHECK_S=${CHECK_S:-60}
REPORT_S=${REPORT_S:-3600}
DISK_MIN_GB=${DISK_MIN_GB:-15}
IDLE_PCT=${IDLE_PCT:-25}
IDLE_MIN=${IDLE_MIN:-2}    # owner Sun Dec 27 2026: "IMMEDIATELY alert me if GPU utilization drops below 25%"; 2 minutes skips the few seconds between two steps
GRACE_S=${GRACE_S:-0}   # no idle alerts during the first GRACE_S seconds (model downloads)
STATE=${STATE:-/tmp/claude-0/devbox_alert_watch.state}   # failed-job lines already reported
mkdir -p "$(dirname "$STATE")"
touch "$STATE"
start=$(date +%s)
miss=0
while true; do
    out=$(timeout 40 ssh -o BatchMode=yes -o ConnectTimeout=15 -p "$PORT" "$HOST" \
        "tail -3 /root/health.log 2>/dev/null; echo ===; grep -v '^EXIT 0 ' /root/jobs_done.txt 2>/dev/null | grep '^EXIT' ; echo ===; df --output=avail -BG / | tail -1 | tr -dc 0-9; echo; echo ===; tail -60 /root/gpu_util.log" 2>/dev/null)
    if [ -z "$out" ]; then
        miss=$((miss + 1))
        if [ "$miss" -ge 4 ]; then echo "ALERT|box unreachable for 4 checks ($((CHECK_S * 4 / 60)) min)"; exit 0; fi
        sleep "$CHECK_S"; continue
    fi
    miss=0
    health=$(echo "$out" | awk 'BEGIN{p=1} /^===$/{p++; next} p==1')
    failed=$(echo "$out" | awk 'BEGIN{p=1} /^===$/{p++; next} p==2')
    disk=$(echo "$out" | awk 'BEGIN{p=1} /^===$/{p++; next} p==3')
    new_fail=$(comm -13 <(sort "$STATE") <(echo "$failed" | grep . | sort))
    if [ -n "$new_fail" ]; then
        echo "$new_fail" >> "$STATE"
        echo "ALERT|failed job: $(echo "$new_fail" | tr '\n' ' ')"; exit 0
    fi
    if [ -n "$disk" ] && [ "$disk" -lt "$DISK_MIN_GB" ]; then echo "ALERT|disk ${disk} GB free (< ${DISK_MIN_GB})"; exit 0; fi
    u=$(echo "$out" | awk 'BEGIN{p=1} /^===$/{p++; next} p==4')
    low=$(echo "$u" | tail -n $((IDLE_MIN * 4)) | awk -v t="$IDLE_PCT" 'NF {n++; if ($2 < t) k++} END {print (n >= 8 && n == k) ? 1 : 0}')
    avg=$(echo "$u" | awk 'NF {n++; s += $2} END {print n ? int(s / n) : "?"}')
    if [ "$low" = 1 ] && [ $(( $(date +%s) - start )) -ge "$GRACE_S" ]; then echo "ALERT|GPU under ${IDLE_PCT}% for ${IDLE_MIN} min (15-min average ${avg}%): $(echo "$health" | tail -1)"; exit 0; fi
    if [ $(( $(date +%s) - start )) -ge "$REPORT_S" ]; then echo "HOURLY|GPU average of the last 15 min ${avg}%; $(echo "$health" | tail -1)"; exit 0; fi
    sleep "$CHECK_S"
done
