# gpu-watchdog profile: SwiPO GPU box (cita_ecliptica)

The rented RTX PRO 6000 Max-Q (vast.ai instance 69353698, Colorado, dedicated, never paused, $1.141 an hour, since Fri Jan 1 2027, 1:04 AM PST) runs the GPU tasks G42 to G48. The owner picked it on buttons after the pausable box (69337723) was stopped by Vast. The owner's yes of Fri Jan 1 2027 covers deleting this box only, after every result is copied here and checked twice, and restarting one hung job without asking (the others keep running). Ask the owner again when the total reaches $75. No more pausable boxes. Jobs run in order of ACL boost per hour. The queue is `scripts/gpu_box/queue.sh` with its files in `/root`, started at every boot by `scripts/gpu_box/boot.sh`.

```json
{
 "host": "swipobox",
 "port": 42053,
 "user": "root",
 "sample_seconds": 30,
 "min_util": 85,
 "log_dir": "/root/cita_ecliptica/logs",
 "stall_min": 20,
 "disk_min_gb": 15,
 "alert_util": 25,
 "alert_minutes": 2,
 "util_log": "/root/gpu_util.log",
 "idle_watts": 60,
 "report_minutes": 60,
 "queue": {
  "dir": "/root"
 },
 "tasks_file": "scripts/gpu_box/tasks_acl_risks.json",
 "money": {
  "provider": "vast",
  "instance": 69353698,
  "key_env": "VAST_API_KEY"
 },
 "after_run": {
  "action": "delete",
  "provider": "vast",
  "instance": 69353698,
  "key_env": "VAST_API_KEY",
  "owner_words": "Yes, delete after two checks (Recommended)",
  "owner_date": "2027-01-01",
  "copy_to": "box_back_up/2026-12-31_acl_risks",
  "copy": [
   "/root/./cita_ecliptica/outputs",
   "/root/./cita_ecliptica/logs",
   "/root/./jobs_done.txt",
   "/root/./gpu_util.log",
   "/root/./queue.log"
  ],
  "exclude": [
   "/cita_ecliptica/outputs/tmp*",
   "checkpoint-*",
   "optimizer.pt"
  ],
  "must_exist": [
   "cita_ecliptica/logs/wait_g42.done",
   "cita_ecliptica/logs/eval_g47.done",
   "cita_ecliptica/logs/g46_live.done",
   "cita_ecliptica/logs/g45_axes.done"
  ],
  "fail_grace_minutes": 90
 }
}
```
