# gpu-watchdog profile: SwiPO GPU box (cita_ecliptica)

The rented RTX PRO 6000 Workstation (vast.ai instance 69559041, Virginia, dedicated, $1.269 an hour, since Sat Jan 2 2027, 12:53 AM PST) runs task G50, a trained switch that spares safe requests. Owner button the same night: rent one GPU, at most $25 in all, run it, delete the box after two copy checks. It must be gone by 8:00 PM PST on Sat Jan 2. The queue holds at `wait_g50_round2` for the second round (`touch /root/round2.ok`), at most 3 hours, so a lost session ends in a copy and a deletion and not in an idle box. No pausable boxes. The queue is `scripts/gpu_box/queue.sh` with its files in `/root`, started at every boot by `scripts/gpu_box/boot.sh`.

```json
{
 "host": "swipobox",
 "port": 23379,
 "user": "root",
 "sample_seconds": 30,
 "min_util": 85,
 "log_dir": "/root/cita_ecliptica/logs",
 "stall_min": 20,
 "disk_min_gb": 15,
 "alert_util": 25,
 "alert_minutes": 2,
 "util_log": "/root/gpu_util.log",
 "idle_watts": 80,
 "report_minutes": 60,
 "queue": {
  "dir": "/root"
 },
 "tasks_file": "scripts/gpu_box/tasks_g50.json",
 "money": {
  "provider": "vast",
  "instance": 69559041,
  "key_env": "VAST_API_KEY"
 },
 "after_run": {
  "action": "delete",
  "provider": "vast",
  "instance": 69559041,
  "key_env": "VAST_API_KEY",
  "owner_words": "May I rent one GPU, run it, and delete the box after two copy checks? Yes, at most $25 (Recommended)",
  "owner_date": "2027-01-02",
  "copy_to": "box_back_up/2027-01-02_g50",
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
   "cita_ecliptica/logs/g50_choice_a.done",
   "cita_ecliptica/logs/g50_pairs_a.done",
   "cita_ecliptica/logs/train_g51_two30.done",
   "cita_ecliptica/logs/train_g51_one30.done",
   "cita_ecliptica/logs/train_g51_mix10.done",
   "cita_ecliptica/logs/train_g52_both30.done",
   "cita_ecliptica/logs/train_g50_nonote30.done",
   "cita_ecliptica/logs/g53_realprompts.done",
   "cita_ecliptica/logs/g55_rewordjudge.done",
   "cita_ecliptica/logs/g50_xstest_a.done",
   "cita_ecliptica/logs/train_g50_hard10_s1.done",
   "cita_ecliptica/logs/train_g50_hard10_s2.done",
   "cita_ecliptica/logs/train_g50_q3_8b_hard10.done",
   "cita_ecliptica/logs/g50_xstest_b.done",
   "cita_ecliptica/logs/g50_pairs_b.done",
   "cita_ecliptica/logs/eval_g54.done",
   "cita_ecliptica/logs/train_g50_more10.done",
   "cita_ecliptica/logs/train_g50_more30.done",
   "cita_ecliptica/logs/g50_choice_c.done",
   "cita_ecliptica/logs/g50_pairs_c.done"
  ],
  "fail_grace_minutes": 90
 }
}
```
