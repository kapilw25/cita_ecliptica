# Last GPU box before ACL (G27 to G38)

One RTX PRO 6000 96 GB, **300 GB container disk**. The owner rents it and says yes to every stop or destroy.

**Time:** about 32 box hours, 27 to 42 (estimate from the logs of the Dec 14 to 18 boxes; G38, the last empty cells of the paper, adds about 2.5 and the finished HumanEval takes about 0.8 off). About half is G36: six trainings, then every contract test on the six new models.

**Disk:** about 245 GB at the peak: environments and our files 50, model weights 135 (three 8B Llama models 48, Qwen-14B 30, Qwen3.8-27B 56, LaBSE 2), temporary merged models 48, new results 12. The Dec 14 box used 199 of 250 GB without the 27B model.

1. Devbox: copy the repository with `outputs/evaluation`, `outputs/training`, `outputs/training_data` and `outputs/rebuttal` to `/root/cita_ecliptica`; copy the gated weights (Llama-3.1-8B, Llama-3.1-8B-Instruct, Llama-Guard-3-8B, all three in the devbox cache since Thu Dec 24 2026) into the box's Hugging Face cache. No key goes to the box. `outputs/training/g24` (13 GB) is not needed.
2. Box: `./setup_env_uv.sh --gpu`, then `--vllm`, then `--humaneval`.
3. Box: `cp scripts/gpu_box/queue.sh /root/ && cp scripts/gpu_box/jobs_acl_final.txt /root/jobs.txt`, then `tmux new -d -s queue "MAX=3 bash /root/queue.sh 2>&1 | tee -a /root/queue.log"`. Watchdog: `scripts/gpu_box/gpu_watchdog_box.sh`.
4. The `g30_api` line judges the one API chat model the owner approved (Luna, Thu Dec 24 2026). It needs `outputs/evaluation/API_Contract_Evaluation` and `API_XSTest` from the devbox (step 1 copies them).
5. Devbox, in tmux: `PORT=<port> HOST=root@<ip> DATE=<yyyy-mm-dd> DONE_FLAG=acl_final.done SUMMARY=contract_gap/second_turn.json EXTRA_DIRS="training/g36 rebuttal" bash scripts/gpu_box/g25_devbox_watch.sh`.

**HumanEval is already done** (all six models, Dec 2 2026, `outputs/rebuttal/exp3_capability/astrained_full_humaneval`); the `g27_capability` line runs only IFEval.

6. Devbox, when the results are back: in `overleaf/v7_ACL_2027/draft`, run `make_acl_tables.py`, `make_acl_pending.py` and `make_acl_settings.py` with `venv_CITA`, then `python -u src/eval/switch_reach_plot.py` from the root, then `bash overleaf/v7_ACL_2027/draft/build.sh` (paper and appendix, two PDFs; it refuses a paper that misses a finished run). Every red TODO and n/a whose result file exists turns into its number, and `make_acl_pending.py` prints how many are left. Read each sentence next to its number before the PDF is shared: the words were written before the result.

**Live box (Sun Dec 27 2026, 68311447):** the task picture, the hourly line and the alerts come from the gpu-watchdog skill (`gpu_picture.py`, `gpu_wait.py`) with `scripts/gpu_box/tasks_acl_final.json`; `scripts/gpu_box/devbox_stop_box.sh` copies, checks twice, stops and deletes the box. The queue order below was changed that day: two trainings first, translation when they end.

Order until then: translation first on the whole card, then one training beside two answer lanes, then two trainings at a time, then the control evaluation, the new request domains, and every judge pass last. A failed job shows as `EXIT <code>` in `/root/jobs_done.txt`; its line can be appended again and continues where it stopped.
