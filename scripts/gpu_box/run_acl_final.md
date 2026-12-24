# Last GPU box before ACL (G27 to G37)

One RTX PRO 6000 96 GB, 250 GB disk. The owner rents it and says yes to every stop or destroy.

1. Devbox: copy the repository with `outputs/evaluation`, `outputs/training`, `outputs/training_data` and `outputs/rebuttal` to `/root/cita_ecliptica`; copy the gated weights (Llama-3.1-8B, Llama-3.1-8B-Instruct, Llama-Guard-3-8B) into the box's Hugging Face cache. No key goes to the box.
2. Box: `./setup_env_uv.sh --gpu`, then `--vllm`, then `--humaneval`.
3. Box: `cp scripts/gpu_box/queue.sh /root/ && cp scripts/gpu_box/jobs_acl_final.txt /root/jobs.txt`, then `tmux new -d -s queue "MAX=3 bash /root/queue.sh 2>&1 | tee -a /root/queue.log"`. Watchdog: `scripts/gpu_box/gpu_watchdog_box.sh`.
4. The `g30_api` line judges the one API chat model the owner approved (Luna, Thu Dec 24 2026). It needs `outputs/evaluation/API_Contract_Evaluation` and `API_XSTest` from the devbox (step 1 copies them).
5. Devbox, in tmux: `PORT=<port> HOST=root@<ip> DATE=<yyyy-mm-dd> DONE_FLAG=acl_final.done SUMMARY=contract_gap/second_turn.json EXTRA_DIRS="training/g36 rebuttal" bash scripts/gpu_box/g25_devbox_watch.sh`.

Order: translation first on the whole card, then one training beside two answer lanes, then two trainings at a time, then the control evaluation, the new request domains, and every judge pass last. A failed job shows as `EXIT <code>` in `/root/jobs_done.txt`; its line can be appended again and continues where it stopped.
