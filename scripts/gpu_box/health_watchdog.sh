#!/bin/bash
# Box health watchdog (owner Sat Nov 28 2026 ~12:30 AM PST, after a full disk killed nine trainings unnoticed for 1.5 h).
# Every INTERVAL s: one line in /root/health.log (GPU util, GPU memory, free disk, queue position, running jobs);
# any problem also goes to /root/health_alerts.log, which the session's 15-minute report reads and acts on.
#   Alerts: free disk under DISK_MIN_GB; a job that exited non-zero; GPU under 5% for 2 checks while jobs run or wait;
#   no job log written for STALL_MIN minutes while jobs run. The watchdog's own heartbeat is health.log's last line time.
# Start on the box:  tmux new -d -s watchdog "bash /root/health_watchdog.sh"
# Phone alerts: write a topic name to /root/ntfy_topic and subscribe to it in the ntfy app (https://ntfy.sh/<topic>).
# Status push (owner Sat Nov 28 2026 ~2:20 PM PST: "why don't I see GPU utility every 15 mins? A hardcoded watchdog not just from
# Claude memory"): every REPORT_MIN minutes the same line goes to the ntfy topic whether or not anything is wrong, so the owner gets it
# on the phone even when the Claude session is busy, asleep or closed (the session's own 15-minute cron waits behind its current turn).
set -u
INTERVAL=${INTERVAL:-300}
REPORT_MIN=${REPORT_MIN:-15}
last_report=0
DISK_MIN_GB=${DISK_MIN_GB:-15}
STALL_MIN=${STALL_MIN:-20}
IDLE_W=${IDLE_W:-115}
LOG_DIRS="/root/cita_train/logs /root/cita_ecliptica/logs"
seen=$(wc -l < /root/jobs_done.txt)
idle=0
while true; do
    now=$(date -u +%Y-%m-%dT%H:%MZ)
    util=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits | head -1)
    mem=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
    pw=$(nvidia-smi --query-gpu=power.draw --format=csv,noheader,nounits | head -1 | cut -d. -f1)
    # Box 68311447 (Sun Dec 27 2026): the counter read 100% at 99 W with 1 MiB in use and no process, before any job of ours had run.
    # So the counter alone never proves work: with no memory in use, or power under IDLE_W, the GPU counts as idle (0%).
    if [ "$mem" -lt 1000 ] || [ "$pw" -lt "$IDLE_W" ]; then util=0; fi
    disk=$(df --output=avail -BG / | tail -1 | tr -dc 0-9)
    jobs=$(tmux ls -F '#{session_name}' 2>/dev/null | grep -vE '^(queue|ssh_tmux|watchdog|health|autostop|setup|prefetch|gpu_util_sampler|gpu_watchdog)$' | tr '\n' ' ')
    pos=$(cat /root/queue_pos)
    total=$(wc -l < /root/jobs.txt)
    alerts=""
    if [ "$disk" -lt "$DISK_MIN_GB" ]; then alerts+="DISK ${disk} GB free (< ${DISK_MIN_GB}); "; fi
    n=$(wc -l < /root/jobs_done.txt)
    if [ "$n" -gt "$seen" ]; then
        fails=$(tail -n $((n - seen)) /root/jobs_done.txt | grep -v '^EXIT 0 ' | tr '\n' ';')
        if [ -n "$fails" ]; then alerts+="FAILED ${fails} "; fi
        seen=$n
    fi
    if [ "$util" -lt 5 ]; then idle=$((idle + 1)); else idle=0; fi
    if [ "$idle" -ge 2 ] && { [ -n "$jobs" ] || [ "$pos" -lt "$total" ]; }; then
        alerts+="GPU IDLE for ${idle} checks with jobs running or queued; "
    fi
    # Owner Sat Nov 28 2026 ~3:45 PM PST ("GPU utils seems zero"): an empty queue was silent, so the GPU sat idle 15 min between
    # status lines. Idle for 2 checks with nothing running or queued is now an alert too, so the session is woken to queue work.
    if [ "$idle" -ge 2 ] && [ -z "$jobs" ] && [ "$pos" -ge "$total" ]; then
        alerts+="QUEUE EMPTY: GPU idle 10+ min, nothing running or queued; "  # fixed text: pushed once per idle spell, not every check
    fi
    if [ -n "$jobs" ] && [ -z "$(find $LOG_DIRS -name '*.log' -mmin -"$STALL_MIN" | head -1)" ]; then
        alerts+="STALL no log written in ${STALL_MIN} min; "
    fi
    echo "$now gpu ${util}% power ${pw} W mem ${mem} MiB disk_free ${disk} GB queue ${pos}/${total} running [${jobs}] ${alerts:+ALERT ${alerts}}" >> /root/health.log
    if [ -n "$alerts" ]; then echo "$now $alerts" >> /root/health_alerts.log; fi
    # External push (owner Sat Nov 28 2026): if /root/ntfy_topic holds a topic name, send each NEW alert to ntfy.sh so it reaches
    # the owner's phone even while the Claude session is busy; the same alert text is pushed once, not every 5 minutes.
    if [ -s /root/ntfy_topic ]; then
        last=$(cat /root/ntfy_last 2>/dev/null)
        if [ -n "$alerts" ] && [ "$alerts" != "$last" ]; then
            if curl -s -m 10 -H "Title: cita GPU box" -d "$alerts" "https://ntfy.sh/$(cat /root/ntfy_topic)" > /dev/null; then
                echo "$alerts" > /root/ntfy_last
            else
                echo "$now ntfy push failed" >> /root/health_alerts.log
            fi
        fi
        if [ -z "$alerts" ] && [ -n "$last" ]; then rm -f /root/ntfy_last; fi
        epoch=$(date +%s)
        if [ $((epoch - last_report)) -ge $((REPORT_MIN * 60)) ]; then
            pst=$(TZ=America/Los_Angeles date +%-I:%M%p)
            msg="$pst PST: GPU ${util}%, $((mem / 1024)) of 96 GB, disk ${disk} GB free, queue ${pos}/${total}, running: ${jobs:-nothing}${alerts:+ | ALERT ${alerts}}"
            if curl -s -m 10 -H "Title: cita GPU every ${REPORT_MIN} min" -H "Tags: bar_chart" -d "$msg" "https://ntfy.sh/$(cat /root/ntfy_topic)" > /dev/null; then
                last_report=$epoch
            else
                echo "$now ntfy status push failed" >> /root/health_alerts.log
            fi
        fi
    fi
    sleep "$INTERVAL"
done
