#!/bin/bash
# 15-minute knowledge-base sync for SwiPO, from the devbox crontab; never a Claude session (owner Sat Dec 5 2026, button "System cron, no Claude").
# Thin wrapper (CLAUDE.md rule 33): all logic is in kb_cron.py; one summary line per run is appended to logs/kb_cron.log.
# Crontab line:  7,22,37,52 * * * * flock -n /tmp/kb_cron_cita.lock bash /workspace/cita_ecliptica/knowledge-base/kb_cron.sh
set -u
export PATH=/usr/local/bin:/usr/bin:/bin:/usr/local/sbin:/usr/sbin:/sbin:$PATH
cd /workspace/cita_ecliptica || exit 1
mkdir -p logs
timeout 3000 python3 knowledge-base/kb_cron.py >> logs/kb_cron.log 2>&1
