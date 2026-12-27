# gpu-watchdog profile: SwiPO GPU box (cita_ecliptica)

The rented RTX PRO 6000 (vast.ai instance 68311447, Sun Dec 27 2026). Its utilization counter read 100% with nothing running until the first CUDA job, so `scripts/gpu_box/health_watchdog.sh` counts the GPU as idle under 115 W or with no memory in use. The queue is `scripts/gpu_box/queue.sh` with its files in `/root`; phone alert after 2 minutes under 25% (owner Sun Dec 27 2026).

```json
{
 "host": "23.246.154.113",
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
 "tasks_file": "scripts/gpu_box/tasks_acl_final.json",
 "money": {
  "provider": "vast",
  "instance": 68311447,
  "key_env": "VAST_API_KEY"
 },
 "after_run": {
  "action": "delete",
  "provider": "vast",
  "instance": 68311447,
  "key_env": "VAST_API_KEY",
  "owner_words": "Delete it (Recommended), button, after the question whether the box may be deleted once every result is copied and checked twice",
  "owner_date": "2026-12-27",
  "copy_to": "box_back_up/2026-12-27",
  "copy": [
   "/root/./cita_ecliptica/outputs",
   "/root/./cita_ecliptica/logs",
   "/root/./jobs.txt",
   "/root/./jobs_done.txt",
   "/root/./queue.log"
  ],
  "exclude": [
   "/cita_ecliptica/outputs/tmp_merged*",
   "/cita_ecliptica/outputs/training/g1",
   "/cita_ecliptica/outputs/training/g18",
   "/cita_ecliptica/outputs/training/g5",
   "/cita_ecliptica/outputs/training/chain",
   "/cita_ecliptica/outputs/training/losses",
   ".*"
  ],
  "must_exist": [
   "cita_ecliptica/logs/acl_final.done"
  ],
  "fail_grace_minutes": 90
 }
}
```
