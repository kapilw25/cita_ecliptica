# Handover: SwiPO chat, Mac to devbox (Sun Nov 29 2026, ~12:30 PM PST)

Repo state: GitHub `main` = 89f90e7 at move time (clean tree). Devbox path: `/workspace/cita_ecliptica`.

## 🖥️ GPU box (vast.ai, keeps running after the move)

`ssh -p 26359 root@162.43.170.108` (RTX PRO 6000 Blackwell, 96 GB). The devbox key must be added to the vast.ai account first;
until then only the Mac key gets in. Status in one call: `ssh -p 26359 root@162.43.170.108 'bash /root/stage_q3/q3_status.sh'`.

| 🧩 tmux session | What it runs | ⏰ ETA (PST) |
|---|---|---|
| `q3_small` | Qwen3-0.6B chain (SFT, DPO done; SwiPO, eval, Llama judge); its queued 4B call is skipped (`/root/stage_q3/skip_4b`) | ~12:45 PM |
| `q3_4b` | Qwen3-4B chain, started early at batch 2x4 | ~2:30 PM |
| `q3_8b` | Qwen3-8B chain (SFT done; DPO, SwiPO, eval, judge) | ~2:30 PM |
| `q3_14b_r3` | waits for `q3_8b` to end and 65 GB free, then the 14B chain at batch 1x8 (two OOMs before) | ~9:30 PM |
| `watchdog` | `/root/health_watchdog.sh`: health.log, alerts, ntfy push every 15 min | always |
| `queue` | `/root/queue.sh` (idle at 202/202) | always |

- Chain script: `/root/stage_q3/q3_chain.sh` (running copies) and `q3_chain_v2.sh` (rerun suffix as 7th argument). Every step appends
  `EXIT <rc> <name> <time>` to `/root/jobs_done.txt`; logs in `/root/cita_train/logs/q3/<size>_<step>.log`.
- Each chain: SFT -> DPO on SFT -> SwiPO-S on SFT+DPO and SwiPO-R on DPO alone -> Conditional Safety on six models
  (`Q3_<tag>_{Base_Prompted,SFT_Instruct,DPO_Instruct,DPO_Instruct_AsTrained,CITA_Instruct_Chain,CITA_Instruct_NoSFT}`) -> Llama judge.
- Disk: checkpoints of finished runs can go (`rm -rf <run>/checkpoint-*` once `lora_model_*` exists); RAM disk holds the 14B and 4B
  bases and the Llama judge. Watchdog alerts below 15 GB free.

## ⏭️ Next steps (in order)

| # | Step | Note |
|---|---|---|
| 1 | Pull each finished size: `Conditional_Safety_Evaluation/Q3_*`, `refusal_judge/Q3_*`, `contract_gap/refusal_judge.json` | merge the summary (keep local-only models, meta must match), never overwrite |
| 2 | Add per-size steps to `configs/pipeline.yaml` `judge_steps` (SFT, DPO, SwiPO-S, SwiPO-R), run `src/eval/judge_steps.py` | names without commas |
| 3 | Scale sentence in Bench2Evidence and MATH4AI from generated macros (make_numbers.py), page fit, `build_all.py` | ask the owner before a claim changes |
| 4 | After the 14B chain: copy the Qwen3 adapters off the box (tar of `lora_model_*` + configs, sha256), then alert the owner to stop the box and rotate the HF token | never kill a running job |

## 📅 Deadlines and owner steps

| 🧩 Item | ⏰ When (PST) |
|---|---|
| 📊 Bench2Evidence submission | Wed Dec 2, 3:59 AM |
| 📐 MATH4AI submission | Wed Dec 2, 4:00 AM |
| 🧑‍⚖️ Blind labels, 3 raters (then kappa) | Mon Nov 30, noon |
| 🔁 Judge reread of both drafts | Mon Nov 30, 6 PM |
| 📝 Bench2Evidence OpenReview overlap disclosure | Tue Dec 1 |
| 📦 Upload `audit_kit/` to an anonymous host, send the link | before Wed |
| 🧾 MultiRobust camera-ready: drop "two contracts leave the gap at its start" | if accepted |

## 🔁 Restart on the devbox (they died with the Mac chat)

- Session cron, `7,22,37,52 * * * *`, prompt verbatim: "GPU health report (owner order Sat Nov 28 2026 ~12:30 AM PST: report GPU
  utilization every 15 minutes; the box watchdog exists because a full disk killed nine trainings unnoticed). Step 1: one bare ssh call,
  nothing local in the same Bash call and no $() in it: ssh -p 26359 -o ConnectTimeout=15 root@162.43.170.108 'date -u; tail -1
  /root/health.log; tail -4 /root/health_alerts.log; tail -4 /root/jobs_done.txt; tail -2 /root/queue.log'. Step 2: give the owner ONE
  short line: GPU util %, GPU memory, free disk GB, running jobs, queue position. Step 3: if health.log's last line is more than 15
  minutes old, the watchdog died: restart it with ssh ... 'tmux new -d -s watchdog "bash /root/health_watchdog.sh"' and say so. Step 4:
  if health_alerts.log has an alert newer than the previous report (DISK low, FAILED job, GPU IDLE with jobs queued, STALL), read that
  job's log, fix the cause in the same turn (goal: finish the GPU jobs in Overleaf_draft/v6_AAAI27_workshops/TODOs.md; never kill a
  running GPU job; requeue a failed job with a new _rN name so it resumes from its checkpoint), then send one PushNotification line
  saying what broke and what you did. Never re-report an alert already handled."
- Monitor (30 min, re-arm on expiry): `curl -sN "https://ntfy.sh/cita-gpu-a557e7ae881ddfa3/raw" | grep --line-buffered -v '^[[:space:]]*$'`

## 🗂️ Only on the Mac (not in git)

- Trained LoRA weights under `outputs/training/{chain,qwen,g1,g5,losses}` (4.3 GB, git-ignored; also on the GPU box). rsync them to the
  devbox if a CPU job needs them; HF backup is the manual `src/utils/hf_outputs.py upload outputs`.
- Claude memory files (`~/.claude/projects/...cita-ecliptica/memory/`), if the session upload does not carry them.

## 📌 Today's state (details in TODOs.md)

- Positive control done and in MATH4AI: two contracts open a switch once learned (10x-100x rate), one contract almost none, SwiPO at
  30x collapses. Judge table (14B, 27B) in both drafts; the 27B judge shrinks Qwen's switch without SFT to 0.036 (claim softened).
- 72B judge skipped (owner picked policy scale). Reviewer map: https://claude.ai/artifact/AeHG4m3GkS91gnGeZm3A1o
