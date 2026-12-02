# gpu-watchdog profile: SwiPO GPU box (cita_ecliptica)

The rented RTX PRO 6000 (vast.ai instance 63662117). Queue lanes write `START` and `EXIT=<code>` lines to `/workspace/lane*_status.txt`;
phone alerts only when every 30-s sample of the last 15 minutes is under 25% (owner Wed Dec 2 2026); each lane's jobs are one per line in `/workspace/lane*.txt` (runner: `/workspace/run_lane.sh <jobs> <status>`).

```json
{"host": "155.248.221.221", "port": 16310, "user": "root",
 "sample_seconds": 30, "min_util": 85,
 "lane_status_glob": "/workspace/lane*_status.txt",
 "lane_jobs_glob": "/workspace/lane[A-Z].txt",
 "log_dir": "/workspace/cita_ecliptica/logs",
 "stall_min": 20, "disk_min_gb": 15,
 "alert_util": 25, "alert_minutes": 15, "util_log": "/workspace/gpu_util.log"}
```
