#!/bin/bash
# Three extra tasks before ACL (owner button Sun Dec 27 2026 9:47 PM PST): G39 a trained switch between two writing styles, G40 the eight other
# axes of ECLIPTICA-30K, G41 the nonsense pair on Qwen3-8B. Thin wrapper (CLAUDE.md rule 33): every script skips finished work.
#   bash scripts/gpu_box/acl_extra.sh <style_data|batch_check|train_style|train_q3|axes|axes_tables|styles_eval|styles_cs|q3_eval|q3_cs> [train_style: data dir, folder, seed; train_q3: seed]
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=venv_CITA/bin/python
VPY=venv_vllm/bin/python
LR=0.0001622345911142531   # 30x the released rate, as in G14, G16, G18 and G36
LLAMA=kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct,kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct
STYLE=(G39_Style2C_LR30_Chain G39_Style2C_LR30_Chain_seed1 G39_Style2C_LR30_Chain_seed2
       G39_Style1Cx2_LR30_Chain G39_Style1Cx2_LR30_Chain_seed1 G39_Style1Cx2_LR30_Chain_seed2)
Q3=(G41_Q3_8b_Nonsense2C_LR30_Chain G41_Q3_8b_Nonsense2C_LR30_Chain_seed1 G41_Q3_8b_Nonsense2C_LR30_Chain_seed2)
NOTES=(G36_Nonsense2C_LR30_Chain G36_Nonsense2C_LR30_Chain_seed1 G36_Nonsense2C_LR30_Chain_seed2)
step=${1:?usage: acl_extra.sh <step>}
stamp() { echo "$(date -u +%FT%TZ) acl_extra $step: $*"; }
train() {  # train <data dir> <out> <chain> [extra flags]: DPO (lambda 0) on the merged chain, settings of G36
    [ -f "$2/lora_model_CITA_Instruct/adapter_model.safetensors" ] && { stamp "$2 exists"; exit 0; }
    local shape=(--per-device-batch 1 --grad-accum 8) start=llama                 # as in every earlier run: the trainer clips after every pass, so 4 x 2 would be another update
    [ "$step" = train_q3 ] && start=qwen3
    # Same passes, same numbers, less work (Mon Dec 28 2026): activations stay in memory, no fp32 copy of the model at load, and the frozen start model scores each pair once for all seeds.
    if [ -f logs/train_fast.ok ] || [ "$step" = batch_check ]; then shape+=(--no-grad-ckpt --lean-load --ref-cache "outputs/tmp_merged_ref_cache/$start.json"); fi
    "$PY" -u src/train/cita.py --mode full --use-instruction true --seed "$seed" --attn-implementation sdpa --no-push --no-mid-eval --lambda-kl 0 \
        --learning-rate "$LR" --base_model "$3" --data-dir "outputs/training_data/g1_contracts/$1" --output-dir "$2" "${shape[@]}" "${@:4}"
}
g10() {    # the G10 code on another config: frozen files, answers in vLLM, both judges, summary
    export G10_CONFIG=$1
    "$PY" -u src/eval/g10_cases.py check
    "$PY" -u src/eval/g10_generate.py --vllm
    "$PY" -u src/eval/g10_judge.py run
}
stamp start
case $step in
    style_data)  "$PY" -u src/train/g39_style_pairs.py export
                 "$VPY" -u src/eval/contract_pairs_vllm.py --io_dir outputs/training_data/g1_contracts/d_style/io
                 "$PY" -u src/train/g39_style_pairs.py build ;;
    train_style) seed=$4; train "$2" "outputs/training/g39/$3_lr30_chain_seed$4" \
                     "$LLAMA" ;;
    train_q3)    seed=$2; q=outputs/training/qwen3/8b
                 train d_nonsense2c "outputs/training/g41/nonsense2c_lr30_chain_seed$2" \
                     "$q/SFT_Instruct/lora_model_SFT_Instruct,$q/DPO_Instruct/lora_model_DPO_Instruct" --base-model-id Qwen/Qwen3-8B-Base ;;
    batch_check) seed=3407; run=logs/batch_check_run.log                                               # the first steps of style2c seed 3407 again, with the two switches
                 train d_style2c outputs/tmp_merged_batch_check "$LLAMA" > "$run" 2>&1 & p=$!
                 while kill -0 "$p" 2>/dev/null && [ "$(tr '\r' '\n' < "$run" | grep -ac "'loss'")" -lt 62 ]; do sleep 3; done
                 pkill -TERM -P "$p"; wait "$p" || stamp "the short run is stopped after its first steps"
                 "$PY" -u scripts/gpu_box/batch_check.py logs/train_g39_style2c_s3407.log "$run" --ok logs/train_fast.ok ;;
    axes)        g10 g40_axes.yaml
                 "$PY" -u src/eval/extra_axes.py g40
                 "$PY" -u src/eval/g10_judge.py summary ;;
    axes_tables) export G10_CONFIG=g40_axes.yaml                                                      # CPU: the last two steps of axes on its finished labels (FATAL if any is missing)
                 "$PY" -u src/eval/extra_axes.py g40
                 "$PY" -u src/eval/g10_judge.py summary ;;
    styles_eval) g10 g39_styles.yaml
                 "$PY" -u src/eval/extra_axes.py g39 ;;
    styles_cs)   bash scripts/gpu_box/eval_dec15.sh cs "${STYLE[@]}" ;;                                # does a style switch move refusals? Beside styles_eval since Dec 28 2026: it shares no input with it
    q3_eval)     "$PY" -u src/eval/contract_suites.py run --suites nonsense --models "${Q3[@]}"
                 for j in "" qwen14; do "$PY" -u src/eval/refusal_judge.py --suite nonsense ${j:+--judge "$j"} --models "${Q3[@]}"; done
                 "$PY" -u src/eval/contract_suites.py summarize --suites nonsense --models "${NOTES[@]}" "${Q3[@]}" ;;
    q3_cs)       bash scripts/gpu_box/eval_dec15.sh cs "${Q3[@]}" ;;                                   # the paper's safety pair, beside q3_eval
    *)           stamp "FATAL: unknown step"; exit 1 ;;
esac
stamp "done"
