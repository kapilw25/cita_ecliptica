# gpu-watchdog profile: SwiPO GPU box (cita_ecliptica)

No box is rented now. The last one (vast.ai instance 69353698, Colorado, dedicated, $1.141 an hour) ran the GPU tasks G42 to G49 and was deleted on Fri Jan 1 2027, 11:00 PM PST, after two checks with no difference; the copy is in `box_back_up/2026-12-31_acl_risks`. A new box needs the owner's yes, its own host and port here, and its own `money` and `after_run` blocks (see the skill, step 6). No pausable boxes. The queue is `scripts/gpu_box/queue.sh` with its files in `/root`, started at every boot by `scripts/gpu_box/boot.sh`.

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
 "tasks_file": "scripts/gpu_box/tasks_acl_risks.json"
}
```
