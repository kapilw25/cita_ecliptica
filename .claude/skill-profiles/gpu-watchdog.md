# gpu-watchdog profile: SwiPO GPU box (cita_ecliptica)

The rented RTX PRO 6000 (vast.ai instance 68311447, Sun Dec 27 2026). Its utilization counter read 100% with nothing running until the first CUDA job, so `scripts/gpu_box/health_watchdog.sh` counts the GPU as idle under 115 W or with no memory in use. Queue lanes write `START` and `EXIT=<code>` lines to `/workspace/lane*_status.txt`;
phone alerts only when every 30-s sample of the last 15 minutes is under 25% (owner Wed Dec 2 2026); each lane's jobs are one per line in `/workspace/lane*.txt` (runner: `/workspace/run_lane.sh <jobs> <status>`).

```json
{"host": "23.246.154.113", "port": 9029, "user": "root",
 "sample_seconds": 30, "min_util": 85,
 "lane_status_glob": "/workspace/lane*_status.txt",
 "lane_jobs_glob": "/workspace/lane[A-Z].txt",
 "log_dir": "/root/cita_ecliptica/logs",
 "stall_min": 20, "disk_min_gb": 15,
 "alert_util": 25, "alert_minutes": 15, "util_log": "/root/gpu_util.log"}
```
