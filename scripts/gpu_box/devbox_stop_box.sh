#!/bin/bash
# Devbox side of the end of the run (owner Sun Dec 27 2026: "GPU will be auto-stopped by you using VAST_API_KEY imported, not read"). Plain
# script in tmux box_stop, no Claude session needed. Every 5 minutes it reads the box; once every queue line has ended and no job session
# is left it copies outputs/evaluation, outputs/training/g36, outputs/rebuttal, logs and the /root queue files to box_back_up/<date>/,
# proves the copy with an rsync dry run (0 files left), then stops the instance through the vast.ai API. The key reaches only the one
# python call, through keyrun. Then it deletes the box (owner button, Sun Dec 27 2026 3:55 AM PST: "Delete it"), but only when no job is left
# failed, logs/acl_final.done is in the copy, and a second comparison by checksum found 0 differences; otherwise the box stays stopped.
#   ID=68311447 PORT=9029 HOST=root@103.42.30.81 DATE=2026-12-27 bash scripts/gpu_box/devbox_stop_box.sh 2>&1 | tee -a logs/box_stop.log
# The box can change its address while it runs (Sun Dec 27 2026, 6:19 PM PST: 23.246.154.113 became 103.42.30.81, the jobs never stopped). After
# two failed checks every address seen so far and the one the API names now are tried; ssh still demands the box's own host key, stored under the name vastbox<ID>.
#   ... --where    prints the address the API gives now, and exits
#   ... --status   prints the instance state through the API and exits (proves the key works; changes nothing)
set -uo pipefail
export LC_ALL=C
cd "$(dirname "$0")/../.."
ID=${ID:?instance id}; PORT=${PORT:?}; HOST=${HOST:?}; DATE=${DATE:?}; KNOWN=${KNOWN:-}   # KNOWN: more addresses this box has used, "root@ip:port root@ip:port"
IDLE_CHECKS=${IDLE_CHECKS:-2}
FAIL_GRACE_MIN=${FAIL_GRACE_MIN:-90}
set_ssh() { SSH="ssh -p $PORT -o HostKeyAlias=vastbox$ID -o CheckHostIP=no -o BatchMode=yes -o ConnectTimeout=30 -o LogLevel=ERROR -o ServerAliveInterval=30"; }
set_ssh
DEST=box_back_up/$DATE
say() { echo "$(TZ=America/Los_Angeles date '+%a %b %d %-I:%M %p PST') $*"; }
vast() {  # vast <status|where|stop|delete>
    keyrun VAST_API_KEY -- python3 -I -c '
import json, os, sys, urllib.request
what, iid = sys.argv[1:3]
def call(method, body=None):
    r = urllib.request.Request(f"https://console.vast.ai/api/v0/instances/{iid}/", method=method, data=json.dumps(body).encode() if body else None,
                               headers={"Authorization": "Bearer " + os.environ["VAST_API_KEY"], "Content-Type": "application/json", "Accept": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))
if what == "stop":
    d = call("PUT", {"state": "stopped"}); print("stop accepted" if d.get("success") else "stop refused")
elif what == "delete":
    d = call("DELETE"); print("delete accepted" if d.get("success") else "delete refused")
elif what == "where":
    d = call("GET").get("instances") or {}; print(d["public_ipaddr"].strip(), d["ports"]["22/tcp"][0]["HostPort"])
else:
    d = call("GET").get("instances") or {}; print(d.get("actual_status"), "intended", d.get("intended_status"), "dollars per hour", round(d.get("dph_total") or 0, 3))
' "$1" "$ID"
}
if [ "${1:-}" = --status ]; then vast status; exit; fi
if [ "${1:-}" = --where ]; then vast where; exit; fi
seen="$HOST:$PORT"
move() {  # the box's line switches between addresses, and the API can name one that refuses: try every address seen so far, keep the one that answers
    local w a; w=$(vast where 2>/dev/null)
    if [[ "$w" =~ ^([0-9]{1,3}(\.[0-9]{1,3}){3})\ ([0-9]+)$ ]]; then
        a=root@${BASH_REMATCH[1]}:${BASH_REMATCH[3]}; [[ " $seen " == *" $a "* ]] || seen="$seen $a"
    fi
    for a in $seen $KNOWN; do
        HOST=${a%:*}; PORT=${a##*:}; set_ssh
        if $SSH "$HOST" true 2>/dev/null; then say "the box answers at $HOST port $PORT"; return; fi
    done
    say "the box answers at none of its addresses: $seen $KNOWN"
}
say "watching box $ID; it stops after the last job, once every result is copied"
idle=0; silent=0
while true; do
    s=$($SSH "$HOST" 'left=$(( $(wc -l < /root/jobs.txt) - $(cat /root/queue_pos) )); sess=$(tmux ls -F "#{session_name}" | grep -vcE "^(queue|health|autostop|setup|prefetch|gpu_util_sampler|gpu_watchdog|ssh_tmux)$"); bad=$(awk "/^EXIT/ {r[\$3]=\$2} END {for (j in r) if (r[j]!=0) n++; print n+0}" /root/jobs_done.txt); echo "$bad $left $sess $([ -e /root/autostop_hold ] && echo hold || echo go)"' 2>/dev/null | tail -1)
    if [ -z "$s" ]; then silent=$((silent + 1)); [ "$silent" -ge 2 ] && move; else silent=0; fi
    if [ "${s#* }" = "0 0 go" ]; then idle=$((idle + 1)); else idle=0; fi
    need=$IDLE_CHECKS; [ "${s%% *}" != 0 ] && need=$((FAIL_GRACE_MIN / 5))   # a job failed and was not rerun: time to fix it first
    [ "$idle" -ge "$need" ] && break
    sleep 300
done
say "every job has ended; copying"
failed=${s%% *}
mkdir -p "$DEST/cita_ecliptica" "$DEST/root"
copy() {  # copy [extra rsync flags]: every output of this box; the adapters it was sent and the temporary merged models stay out
    rsync -a "$@" --exclude='/outputs/tmp_merged*' --exclude=/outputs/training/{g1,g18,g5,chain,losses} --exclude='.*' -e "$SSH" \
        "$HOST:/root/cita_ecliptica/./outputs" "$HOST:/root/cita_ecliptica/./logs" "$DEST/cita_ecliptica/" -R &&
    rsync -a "$@" -e "$SSH" "$HOST:/root/jobs.txt" "$HOST:/root/jobs_done.txt" "$HOST:/root/queue.log" "$HOST:/root/health.log" "$DEST/root/"
}
for t in $(seq 1 20); do
    if copy --partial; then
        n=$(copy --dry-run --itemize-changes | grep -c '^>f')
        say "copy pass $t: $n files differ"
        [ "$n" -le 2 ] && break      # queue.log and health.log keep growing
    fi
    [ "$t" -ge 2 ] && move
    [ "$t" = 20 ] && { say "FATAL: the copy never finished; box NOT stopped, it keeps billing"; exit 1; }
    sleep 60
done
if list=$(copy --checksum --dry-run --itemize-changes); then sums=$(echo "$list" | grep '^>f' | grep -vcE 'queue.log|health.log'); else sums="check failed"; fi; say "second check, by checksum: $sums files differ"
say "copied to $DEST ($(du -sh "$DEST" | cut -f1)); stopping box $ID"
for t in $(seq 1 10); do
    vast stop; sleep 60
    st=$(vast status); say "box state: $st"
    case "$st" in exited*|stopped*|*"intended stopped"*) say "BOX STOPPED"; stopped=1; break ;; esac
done
[ "${stopped:-0}" = 1 ] || { say "FATAL: stop was not confirmed after 10 tries; stop box $ID in the vast.ai console"; exit 1; }
if [ "$failed" = 0 ] && [ "$sums" = 0 ] && [ -f "$DEST/cita_ecliptica/logs/acl_final.done" ]; then
    d=$(vast delete); sleep 60; st=$(vast status 2>/dev/null); say "$d; state now: ${st:-gone}"
    case "$d ${st:-gone}" in "delete accepted gone"|"delete accepted None"*) say "BOX DELETED" ;; *) say "the delete is NOT confirmed; look at box $ID in the vast.ai console" ;; esac
else
    say "box kept, only stopped: failed jobs $failed, files that differ $sums, final flag $([ -f "$DEST/cita_ecliptica/logs/acl_final.done" ] && echo present || echo missing)"
fi
