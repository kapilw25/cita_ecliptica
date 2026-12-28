# gpu-watchdog profile: SwiPO GPU box (cita_ecliptica)

The rented RTX PRO 6000 (vast.ai instance 68311447, Sun Dec 27 2026) was stopped and deleted Mon Dec 28 2026, 1:07 PM PST, after a copy checked twice; its `money` and `after_run` blocks are cleared. Its utilization counter read 100% with nothing running until the first CUDA job, so `scripts/gpu_box/health_watchdog.sh` counts the GPU as idle under 115 W or with no memory in use. The queue is `scripts/gpu_box/queue.sh` with its files in `/root`; phone alert after 2 minutes under 25% (owner Sun Dec 27 2026).

```json
{
 "host": "swipobox",
 "port": 9029,
 "user": "root",
 "sample_seconds": 30,
 "min_util": 85,
 "log_dir": "/root/cita_ecliptica/logs",
 "stall_min": 20,
 "disk_min_gb": 15,
 "alert_util": 25,
 "alert_minutes": 2,
 "util_log": "/root/gpu_util.log",
 "idle_watts": 115,
 "report_minutes": 60,
 "queue": {
  "dir": "/root"
 },
 "tasks_file": "scripts/gpu_box/tasks_acl_final.json"
}
```
