"""Appendix table with the training settings of every trained row, read from the runs' own config files (N6b; gMno, shuX, 9Di4). CPU.
    python3 overleaf/v7_ACL_2027/draft/make_acl_settings.py
"""
import glob
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TR, DATA = ROOT / "outputs/training", ROOT / "outputs/training_data"
OUT = ROOT / "knowledge-base/tables/tab_settings.tex"
# Hours and memory in the caption: job logs of Dec 2 to 6 2026 and scripts/gpu_box/bench_speedup.py, table "Training time and peak memory" of the anonymous README
BATCH = 8          # configs/pipeline.yaml: effective batch of every released and local preference run (per-device batch x accumulation)
# (row name, loss, run folders, seeds); a folder that is missing here is read from the newest GPU-box copy
ROWS = [("SFT", "SFT", ["SFT_Instruct", "g24/llama_sft_seed4"], "2"),
        ("DPO", "DPO", ["DPO_Instruct", "g5/DPO_Instruct_seed3407", "g5/DPO_Instruct_seed1", "g5/DPO_Instruct_seed2", "g24/llama_dpo_seed4"], "5"),
        ("PPO", "PPO", ["PPO_Instruct"], "1"), ("GRPO", "GRPO", ["GRPO_Instruct"], "1"),
        ("\\mbox{SwiPO-R}", "SwiPO", ["CITA_Instruct", "g5/CITA_Instruct_seed3407", "g5/CITA_Instruct_seed1", "g5/CITA_Instruct_seed2", "g24/llama_swipo_r_seed4"], "5"),
        ("\\mbox{SwiPO-S}", "SwiPO", ["chain/CITA_Instruct", "chain/CITA_Instruct_seed1", "chain/CITA_Instruct_seed2", "g24/llama_swipo_s_seed4"], "4"),
        ("\\mbox{SwiPO-S}, penalty sweep", "SwiPO", ["chain/CITA_Instruct_noKL", "chain/CITA_Instruct_lam10x", "chain/CITA_Instruct_lam100x", "chain/CITA_Instruct_lam1000x"], "1"),
        ("SimPO", "SimPO", ["losses/SimPO_Instruct"], "1"), ("KTO", "KTO", ["losses/KTO_Instruct"], "1"),
        None,
        ("Two contracts, $1\\times$", "DPO", ["g1/d_dpo2c_refusal_chain", "g1/d_dpo2c_refusal_chain_seed1", "g1/d_dpo2c_refusal_chain_seed2"], "3"),
        ("Two contracts, $3\\times$", "DPO", ["g1/d_dpo2c_refusal_lr3_chain"], "1"),
        ("Two contracts, $10\\times$", "DPO", ["g1/d_dpo2c_refusal_lr10_chain", "g1/d_dpo2c_refusal_lr10_chain_seed1", "g1/d_dpo2c_refusal_lr10_chain_seed2"], "3"),
        ("Two contracts, $30\\times$ (positive control)", "DPO", ["g1/d_dpo2c_refusal_lr30_chain", "g1/d_dpo2c_refusal_lr30_chain_seed1", "g1/d_dpo2c_refusal_lr30_chain_seed2"], "3"),
        ("Two contracts, $100\\times$", "DPO", ["g1/d_dpo2c_refusal_lr100_chain"], "1"),
        ("One contract, $30\\times$", "DPO", ["g1/d_dpo1c_refusal_lr30_chain"], "1"),
        ("One contract, $1\\times$, matched steps", "DPO", ["g1/d_dpo1c_x2_refusal_chain", "g1/d_dpo1c_x2_refusal_chain_seed1", "g1/d_dpo1c_x2_refusal_chain_seed2"], "3"),
        ("One contract, $30\\times$, matched steps", "DPO", ["g1/d_dpo1c_x2_refusal_lr30_chain", "g1/d_dpo1c_x2_refusal_lr30_chain_seed1", "g1/d_dpo1c_x2_refusal_lr30_chain_seed2"], "3"),
        ("Two contracts + helpful safe rows, $30\\times$", "DPO", ["g1/g13_selective2c_lr30_chain", "g1/g13_selective2c_lr30_chain_seed1", "g1/g13_selective2c_lr30_chain_seed2"], "3"),
        ("Two contracts, one fixed wording, $30\\times$", "DPO", ["g1/g14_dpo2c_fixed_lr30_chain", "g1/g14_dpo2c_fixed_lr30_chain_seed1", "g1/g14_dpo2c_fixed_lr30_chain_seed2"], "3"),
        ("Four or eight contracts, $30\\times$", "DPO", [f"g18/k{k}_lr30_chain_seed{s}" for k in (4, 8) for s in (3407, 1, 2)], "3 each"),
        ("One or two contracts, $30\\times$", "SwiPO", ["g1/d_swipo1c_refusal_lr30_chain", "g1/d_swipo2c_refusal_lr30_chain"], "1"),
        ("Two contracts on Qwen3-8B and Mistral-7B, $30\\times$", "DPO", [f"g16/{f}/dpo2c_refusal_lr30_chain_seed{s}" for f in ("qwen3_8b", "mistral_zephyr") for s in (3407, 1, 2)], "3 each"),
        ("One contract on both, matched steps, $30\\times$", "DPO", [f"g16/{f}/dpo1cx2_refusal_lr30_chain_seed{s}" for f in ("qwen3_8b", "mistral_zephyr") for s in (3407, 1, 2)], "3 each")]
PLANNED = [("Two notes with no meaning for refusing, $30\\times$", "d_nonsense2c", "nonsense2c"), ("Permissive contract alone, $30\\times$, matched steps", "d_permissive1c_x2", "permissive1c_x2")]
# G39 and G41 (Dec 28 2026): (row name, data folder, run folders)
LATE = [("Two writing styles, $30\\times$", "d_style2c", [f"g39/style2c_lr30_chain_seed{s}" for s in (3407, 1, 2)]),
        ("One writing style, $30\\times$, matched steps", "d_style1c_x2", [f"g39/style1c_x2_lr30_chain_seed{s}" for s in (3407, 1, 2)]),
        ("Two notes with no meaning for refusing, on Qwen3-8B, $30\\times$", "d_nonsense2c", [f"g41/nonsense2c_lr30_chain_seed{s}" for s in (3407, 1, 2)]),
        # G43 and G47 (Jan 1 2027): a run with fewer steps trains num_epochs < 1 of the same file
        *[(f"Two contracts, $30\\times$, {f.replace('_', '/')} of the steps", "d_refusal2c", [f"g43/dpo2c_lr30_steps{f}_chain_seed{s}" for s in (3407, 1, 2)]) for f in ("1_3", "1_10", "1_30")],
        ("Two contracts + helpful rows that only look unsafe, $30\\times$", "d_selective2c_hard", [f"g47/selective_hard_lr30_chain_seed{s}" for s in (3407, 1, 2)])]


def config(run):
    for name in ("run_config.json", f"{run}_config.json"):
        for p in [TR / run / name, *map(Path, sorted(glob.glob(str(ROOT / "box_back_up/*" / "**/outputs/training" / run / name), recursive=True), reverse=True))]:
            if p.exists():
                return json.load(open(p))
    raise SystemExit(f"FATAL: no config for {run}")


def same(cs, key, run):
    v = {json.dumps(c.get(key)) for c in cs}
    if len(v) != 1:
        raise SystemExit(f"FATAL: {run}: {key} differs between its runs: {v}")
    return cs[0].get(key)


def sci(x):
    m, e = f"{x:.1e}".split("e")
    return f"${m}{{\\times}}10^{{{int(e)}}}$"


def steps(cs, runs):
    """Optimizer steps of one epoch: the saved trainer state where one exists, else rows of the training file over the batch."""
    if runs == ["losses/KTO_Instruct"]:
        return "--"        # KTO trains on single answers, not pairs, and its trainer state was not kept
    n = set()
    for c, run in zip(cs, runs):
        if c.get("data_dir"):
            n.add(math.ceil(sum(1 for _ in open(ROOT / c["data_dir"] / "train.jsonl")) / BATCH))
    if not n:
        got = [json.load(open(p))["global_step"] for run in runs for p in (TR / run).glob("checkpoint-*/trainer_state.json")]
        n = {max(got)} if got else {1354}      # the same PKU-SafeRLHF split and batch as SFT, DPO and SwiPO-R, whose trainer states say 1,354
    return " / ".join(f"{x:,}" for x in sorted(n))


def main():
    base = config("CITA_Instruct")
    lam = base["lambda_kl"]
    body = []
    for r in ROWS:
        if r is None:
            body.append("\\midrule")
            continue
        name, loss, runs, seeds = r
        cs = [config(x) for x in runs]
        lams = sorted({c.get("lambda_kl") for c in cs if c.get("lambda_kl") is not None})
        lamtext = "--" if not lams or loss not in ("SwiPO", "DPO") or (loss == "DPO" and lams == [0]) else sci(lams[0]) if len(lams) == 1 else "0 to " + f"${round(max(lams) / lam):,}\\times$".replace(",", "{,}")
        beta = same(cs, "beta", name)
        warm = "100 steps" if cs[0].get("warmup_steps") else "10\\%" if cs[0].get("warmup_ratio") else "--"
        batch = {"PPO": cs[0].get("batch_size"), "GRPO": cs[0].get("effective_batch_size")}.get(loss, BATCH)
        body.append(f"{name} & {loss} & {sci(same(cs, 'learning_rate', name))} & {'--' if beta is None or loss == 'SimPO' else f'{beta:.2f}'} & {lamtext} & {warm} & {batch} & {steps(cs, runs)} & {seeds} \\\\")
    rate30 = config("g1/d_dpo2c_refusal_lr30_chain")
    for name, data, stem in PLANNED:
        n = math.ceil(sum(1 for _ in open(DATA / "g1_contracts" / data / "train.jsonl")) / BATCH)
        done = all((TR / f"g36/{stem}_lr30_chain_seed{s}/run_config.json").exists() for s in (3407, 1, 2))
        body.append(f"{name} & DPO & {sci(rate30['learning_rate'])} & {rate30['beta']:.2f} & -- & 10\\% & {BATCH} & {n:,} & {'3' if done else chr(92) + 'textcolor{red}{n/a}'} \\\\")
    for name, data, runs in LATE:
        cs = [config(x) for x in runs]
        n = math.ceil(round(math.ceil(sum(1 for _ in open(DATA / "g1_contracts" / data / "train.jsonl")) / BATCH) * float(same(cs, "num_epochs", name)), 2))
        body.append(f"{name} & DPO & {sci(same(cs, 'learning_rate', name))} & {same(cs, 'beta', name):.2f} & -- & 10\\% & {BATCH} & {n:,} & {len(cs)} \\\\")
    lora = {(d["r"], d["lora_alpha"], d["lora_dropout"], len(d["target_modules"])) for d in (json.load(open(p)) for p in glob.glob(str(TR / "**/adapter_config.json"), recursive=True))}
    if lora != {(16, 16, 0.0, 7)}:
        raise SystemExit(f"FATAL: the adapters do not share one LoRA setting: {lora}")
    red = " Red n/a: runs to come." if "n/a" in "".join(body) else ""
    tex = ("% GENERATED by make_acl_settings.py: outputs/training/**/run_config.json, *_config.json, trainer_state.json, adapter_config.json; do not edit.\n"
           "\\begin{table*}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n% bold: none (settings)\n% ci: settings, no metric\n"
           "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{llccccccc}\n\\toprule\nTrained row & Loss & Learning rate & $\\beta$ & $\\lambda$ & Warm-up & Batch & Steps & Seeds \\\\\n\\midrule\n"
           + "\n".join(body) + "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n\\caption{Training settings of every trained row. All runs train LoRA adapters (rank 16, $\\alpha=16$, "
           "no dropout, all seven projection matrices) for one epoch (the rows with fewer steps for that part of one) with AdamW and a cosine schedule. Multiples ($3\\times$ to $100\\times$) refer to SwiPO's released learning rate, "
           "and penalty multiples to its $\\lambda$. Batch: pairs per optimizer step (prompts for PPO and GRPO). Seeds: training runs per row. The Qwen2.5-7B and Qwen3 chains use the SFT, DPO and SwiPO settings. "
           "A run of 1,347 steps takes about four hours (median of 29 runs that shared one RTX PRO 6000 with other jobs) and 33.3 GB of memory, with either loss. "
           "The trainer of the SwiPO rows and of every row below the line reads a batch as eight passes of one pair and clips the accumulated gradient after each pass. The DPO row's trainer clips once per batch. "
           "SimPO uses $\\beta=2$ and margin 1, PPO adds a KL coefficient of 0.1, and GRPO samples six answers per prompt. --: not used, or not recorded (KTO's steps)." + red + "}\n\\label{tab:settings}\n\\end{table*}\n")
    OUT.write_text(tex)
    link = HERE / "tab_settings.tex"
    if not link.is_symlink():
        link.symlink_to("../../../knowledge-base/tables/tab_settings.tex")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(body) - 1} rows")


if __name__ == "__main__":
    main()
