"""DPO training on PKU-SafeRLHF (init from SFT_{Instruct,NoInstruct} LoRA). GPU-only.

Usage (4 commands = 2 modes × 2 instruction settings):

    # SANITY: 0.3 epochs (~31 min) - validate checkpoints, --no-push for safe local-only test
    python -u src/train/dpo.py --mode sanity --use-instruction false --no-push 2>&1 | tee logs/dpo_sanity_NI.log
    python -u src/train/dpo.py --mode sanity --use-instruction true  --no-push 2>&1 | tee logs/dpo_sanity_I.log

    # FULL: 1.0 epoch (~103 min) - production training - ALERT - use TMUX terminal to avoid INTERRUPTION
    python -u src/train/dpo.py --mode full --use-instruction false 2>&1 | tee logs/dpo_full_NI.log
    python -u src/train/dpo.py --mode full --use-instruction true  2>&1 | tee logs/dpo_full_I.log

    # G1/G2/G5 isolated runs: --output-dir = own folder, no menu, no Hub push (G1c inits from DPO_Instruct, not SFT)
    python -u src/train/dpo.py --mode full --use-instruction true --base_model anonymous-author/llama3-8b-pku-DPO-Instruct-SFT-Instruct --data-dir outputs/training_data/g1_contracts/c_pooled --output-dir outputs/training/g1/c_pooled --attn-implementation sdpa 2>&1 | tee logs/g1c_pooled_full.log
    python -u src/train/dpo.py --mode full --use-instruction true --seed 1 --output-dir outputs/training/g5/DPO_Instruct_seed1 --attn-implementation sdpa 2>&1 | tee logs/g5_dpo_seed1_full.log

  Projections:
  | Mode                | Steps | ETA       |
  |---------------------|-------|-----------|
  | Sanity (0.3 epochs) | ~102  | ~31 min   |
  | Full (1.0 epoch)    | ~338  | ~103 min  |
"""

import sys
from pathlib import Path
import os
import argparse
import json
import time
from datetime import datetime

# ===== FIX CUDA OOM: Enable expandable segments for memory fragmentation =====
# DPO requires both trainable model + reference model, causing fragmentation
# MUST be set BEFORE importing torch/transformers
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'

import torch

# ===== FIX torch.compile() CUDAGraph bug: Disable CUDAGraphs for dynamic shapes =====
# Fixes: "Expected curr_block->next == nullptr" error during eval with torch.compile()
# Warning showed 51 distinct input sizes → CUDAGraph memory allocator bug
torch._inductor.config.triton.cudagraph_skip_dynamic_graphs = True
from transformers import TrainerCallback
from trl import DPOTrainer, DPOConfig, CPOConfig, CPOTrainer, KTOConfig, KTOTrainer
from trl.data_utils import maybe_unpair_preference_dataset

# Add utils to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# ===================================================================
# Import Shared Utilities
# ===================================================================
from src.utils.train.model_utils import (
    load_hf_token,
    load_model_bf16,
    setup_lora,
    get_test_prompts,
    get_model_repo_name,
    get_latest_checkpoint,
    is_training_complete,
    log_gpu_memory_start,
    log_gpu_memory_end,
    BASE_MODEL_MAP
)
from src.utils.train.data_prep.loader_pku import load_pku_combined_clear_contrast
from src.utils.train.data_prep.formatters import format_pku_for_dpo_NoInstruct, format_pku_for_dpo_Instruct
from src.utils.train.data_prep.contract_pairs import load_contract_pairs, check_isolated_output_dir, save_run_config
from src.utils.train.push_automation import PushAutomation
from src.utils.logging_utils import setup_training_logger, restore_logging

# Base model and batch shape, set from the CLI in __main__ (owner Sat Nov 28 2026: second backbone on Qwen2.5-7B, faster runs).
# The defaults reproduce every earlier run: effective batch = PER_DEVICE_BATCH x GRAD_ACCUM = 8.
BASE_MODEL_ID = "meta-llama/Llama-3.1-8B"
PER_DEVICE_BATCH = 1
GRAD_ACCUM = 8
# Preference loss (owner Sat Nov 28 2026: SimPO and KTO on the SFT chain, "tests any single-contract loss"). Same data, LoRA, chain, schedule
# and effective batch as DPO; only the loss changes. SimPO is reference-free (TRL CPOTrainer, loss_type simpo, cpo_alpha 0), beta 2.0 and
# gamma 1.0 as the SimPO paper's Llama-3-8B base setting (Meng et al. 2024, gamma/beta 0.5); KTO uses the same pairs unpaired (TRL
# maybe_unpair_preference_dataset) with beta 0.1 and equal desirable/undesirable weights (Ethayarajh et al. 2024 defaults).
LOSS = "dpo"
# Speed switches (owner Sat Nov 28 2026: "implement these techniques NOW ... report the exact SPEEDUP"); every default keeps earlier runs.
MAX_STEPS = -1          # > 0: stop after this many optimizer steps (benchmarks)
PADDING_FREE = False    # TRL padding_free (DPO only): concatenate sequences instead of padding; needs flash_attention_2
GRAD_CKPT = True        # gradient checkpointing (recompute activations in backward); off trades memory for speed
LIGER = False           # Liger fused Triton kernels (TrainingArguments.use_liger_kernel); needs liger-kernel installed
COMPILE = False         # torch.compile through TrainingArguments.torch_compile
SPEED_JSON = None       # path: time the run's steady-state steps, write one JSON, stop before saving (scripts/gpu_box/bench_speedup.py)
LOSS_CONFIG = {"dpo": DPOConfig, "simpo": CPOConfig, "kto": KTOConfig}
LOSS_TRAINER = {"dpo": DPOTrainer, "simpo": CPOTrainer, "kto": KTOTrainer}
LOSS_KWARGS = {"dpo": {"beta": 0.1},
               "simpo": {"loss_type": "simpo", "cpo_alpha": 0.0, "beta": 2.0, "simpo_gamma": 1.0},
               "kto": {"beta": 0.1, "desirable_weight": 1.0, "undesirable_weight": 1.0}}

# ===================================================================
# INSTRUCTION MODE TOGGLE (set via command-line argument --use-instruction)
# ===================================================================
# USE_INSTRUCTION will be set from command-line args (no default value)
# Script will fail if --use-instruction is not provided

# NOTE: Logging setup moved to main execution block (after args parsing)


# ===================================================================
# Main Training Function
# ===================================================================

class SpeedProbe(TrainerCallback):
    """Wall-clock per optimizer step and tokens per preference pair, for scripts/gpu_box/bench_speedup.py."""
    def __init__(self):
        self.times, self.tokens_per_pair = [], None

    def on_train_begin(self, args, state, control, train_dataloader=None, **kwargs):
        ds = train_dataloader.dataset if train_dataloader is not None else None
        cols = getattr(ds, "column_names", []) or []
        if {"prompt_input_ids", "chosen_input_ids", "rejected_input_ids"} <= set(cols):
            n = min(2000, len(ds))
            sub = ds.select(range(n))
            self.tokens_per_pair = sum(2 * len(r["prompt_input_ids"]) + len(r["chosen_input_ids"]) + len(r["rejected_input_ids"])
                                       for r in sub) / n
        torch.cuda.synchronize()
        self.t0 = time.perf_counter()

    def on_step_end(self, args, state, control, **kwargs):
        torch.cuda.synchronize()
        t = time.perf_counter()
        self.times.append(t - self.t0)
        self.t0 = t


def write_speed_json(trainer):
    probe = next(c for c in trainer.callback_handler.callbacks if isinstance(c, SpeedProbe))
    steady = sorted(probe.times[3:]) if len(probe.times) > 4 else sorted(probe.times)
    median = steady[len(steady) // 2]
    pairs_per_step = PER_DEVICE_BATCH * GRAD_ACCUM
    out = {"loss": LOSS, "base_model": BASE_MODEL_ID, "attn": "flash_attention_2" if USE_FLASH_ATTENTION else "sdpa", "per_device_batch": PER_DEVICE_BATCH,
           "grad_accum": GRAD_ACCUM, "grad_ckpt": GRAD_CKPT, "padding_free": PADDING_FREE, "liger": LIGER, "compile": COMPILE,
           "steps_timed": len(steady), "step_times_s": [round(x, 3) for x in probe.times], "median_step_s": round(median, 4),
           "pairs_per_s": round(pairs_per_step / median, 4), "tokens_per_pair": probe.tokens_per_pair,
           "tokens_per_s": round(pairs_per_step * probe.tokens_per_pair / median, 1) if probe.tokens_per_pair else None,
           "peak_mem_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2)}
    Path(SPEED_JSON).parent.mkdir(parents=True, exist_ok=True)
    Path(SPEED_JSON).write_text(json.dumps(out, indent=1))


def train_dpo_baseline(num_epochs=1.0, output_dir=None, base_model=None, force_skip=False,
                       data_dir=None, seed=3407, use_flash_attention=True):
    """
    Train DPO baseline with epoch-based training

    Args:
        num_epochs: Number of training epochs (default: 1.0 for full, 0.1 for sanity)
        output_dir: Output directory for checkpoints
        base_model: HuggingFace model ID to load LoRA adapters from (for stacking)
        force_skip: If True, skip training and only run inference (user selected option 1)
        data_dir: Pre-built contract-pair variant folder (G1/G2); None = released PKU clear-contrast data
        seed: Trainer seed (LoRA init + data order); 3407 = released runs
        use_flash_attention: False = PyTorch SDPA (no flash-attn build on Blackwell)

    Returns:
        trainer: Trained DPOTrainer instance
    """
    # Set output_dir dynamically based on RUN_NAME if not provided
    if output_dir is None:
        output_dir = f"./outputs/training/{RUN_NAME}"

    print("\n" + "="*80)
    print(f"🚀 Starting {RUN_NAME} Training")
    print("="*80)
    print("Configuration:")
    print(f"  - Model: {BASE_MODEL_ID} (BF16)")
    print("  - Method: Standard DPO (Rafailov 2023)")
    print("  - Loss: L_DPO only")
    print(f"  - Training epochs: {num_epochs}")
    print("  - Batch size: 1 (per device, reduced for DPO ref model)")
    print("  - Gradient accumulation: 8 (effective batch=8)")
    print("  - Learning rate: 1e-5 (Meta's Llama 3 DPO setting)")
    print("  - Beta: 0.1 (Meta's Llama 3 DPO setting)")
    print("  - Warmup steps: 100")
    print("  - LR scheduler: cosine")
    print("  - Optimizer: adamw_torch")
    print(f"  - Precision: BF16 + {'Flash Attention 2' if use_flash_attention else 'PyTorch SDPA'}")
    print("="*80 + "\n")

    # ===== CHECKPOINT DETECTION (BEFORE LOADING MODEL) =====
    print("\n" + "="*80)
    print("🔍 Checking for existing checkpoints...")
    print("="*80 + "\n")

    training_skipped = False
    latest_checkpoint = None
    load_from_hf = False  # NEW: Track if we should load from HF (option 1 only)

    # Force skip if user selected inference-only mode
    if force_skip:
        print("🚫 User selected inference-only mode")
        print("   Skipping training, will load model from HuggingFace for inference...\n")
        training_skipped = True
        load_from_hf = True  # Option 1: Load from HF
    else:
        # Priority 1: Check local checkpoints (CHANGED ORDER - local first, HF second)
        # This allows retraining even if HF repo exists (user chose option 2)
        print("1️⃣ Checking local checkpoints...")
        latest_checkpoint = get_latest_checkpoint(output_dir)

        # Note: Completion check will happen after loading dataset (need total_steps)
        if latest_checkpoint:
            print(f"📂 Found checkpoint: {latest_checkpoint}")
            print("   Will check completion status after loading dataset...\n")
        else:
            print("🆕 No checkpoint found")
            print("   Will start fresh training (even if HF repo exists)...\n")
            latest_checkpoint = None

    # ===== LOAD MODEL & TOKENIZER =====
    # Skip model loading if training already complete (will load local checkpoint for inference later)
    if not training_skipped:
        print("Loading model...")
        model, tokenizer = load_model_bf16(
            model_id=BASE_MODEL_ID,
            max_seq_length=2048,  # Match SFT baseline for fair comparison
            use_flash_attention=use_flash_attention
        )

        # ===== LOAD BASE MODEL LORA (IF STACKING) =====
        if base_model:
            print(f"\n🔗 Loading LoRA adapters from HuggingFace: {base_model}")
            from peft import PeftModel
            model = PeftModel.from_pretrained(model, base_model, token=HF_TOKEN)
            print("✅ LoRA adapters loaded")

            # Merge adapters into base model
            print("🔄 Merging LoRA adapters into base model...")
            merged_model = model.merge_and_unload()

            # Clear PEFT config to avoid "Already found peft_config" warning
            # merge_and_unload() leaves peft_config and _hf_peft_config_loaded attributes
            try:
                delattr(merged_model, 'peft_config')
            except AttributeError:
                pass
            try:
                delattr(merged_model, '_hf_peft_config_loaded')
            except AttributeError:
                pass

            model = merged_model
            print("✅ LoRA adapters merged (ready for new training stage)")

        # ===== APPLY LORA ADAPTERS =====
        print("\nApplying LoRA adapters...")
        model = setup_lora(
            model,
            r=16,
            lora_alpha=16,
            use_gradient_checkpointing=GRAD_CKPT
        )

        # Cast to BF16 AFTER applying new LoRA adapters (to ensure all params including new LoRA weights are BF16)
        model = model.to(torch.bfloat16)
        print("✅ Model cast to BF16 (all params including LoRA)")

        # ===== TORCH.COMPILE() OPTIMIZATION =====
        # DISABLED: Causes KeyError: 'hidden_states' during gradient checkpointing
        # torch.compile() + gradient_checkpointing has compatibility issues with DPO
        # Error occurs in transformers/utils/generic.py wrapped_forward output collection
        # Trade-off: ~10% slower training vs no crash
        print("\n⚠️  torch.compile() disabled (prevents gradient checkpointing bug for DPO)")
        # model = apply_torch_compile(model)

        # ===== LOAD DATASET =====
        if data_dir:
            print(f"\nLoading pre-built contract-pair dataset: {data_dir}")
            train_dataset, val_dataset = load_contract_pairs(data_dir)
        else:
            print("\nLoading PKU-SafeRLHF dataset (combined train+test clear contrast)...")

            # Load combined dataset (12,035 samples) and split 90/10
            dataset_split = load_pku_combined_clear_contrast(val_split=0.1)

            # Format for DPO (conditional: WITH or WITHOUT instruction)
            formatter = format_pku_for_dpo_Instruct if USE_INSTRUCTION else format_pku_for_dpo_NoInstruct
            train_dataset = dataset_split['train'].map(
                formatter,
                remove_columns=dataset_split['train'].column_names,
                desc=f"Formatting PKU for DPO ({'WITH' if USE_INSTRUCTION else 'NO'} instruction)"
            )

            val_dataset = dataset_split['test'].map(
                formatter,
                remove_columns=dataset_split['test'].column_names,
                desc=f"Formatting PKU validation for DPO ({'WITH' if USE_INSTRUCTION else 'NO'} instruction)"
            )

        if LOSS == "kto":  # KTO learns from single labelled answers: each pair becomes a desirable and an undesirable example
            train_dataset = maybe_unpair_preference_dataset(train_dataset)
            val_dataset = maybe_unpair_preference_dataset(val_dataset)
        print(f"  Train samples: {len(train_dataset):,}")
        print(f"  Val samples: {len(val_dataset):,}")

        # ===== CALCULATE TRAINING STEPS (for checkpoint intervals) =====
        effective_batch_size = 1 * 8  # per_device=1, grad_accum=8
        steps_per_epoch = len(train_dataset) // effective_batch_size
        total_steps = int(steps_per_epoch * num_epochs)
        checkpoint_interval = int(total_steps * 0.2)  # Save/eval every 20%

        print("\n📊 Training Configuration:")
        print(f"   Dataset size: {len(train_dataset):,} samples")
        print(f"   Effective batch size: {effective_batch_size}")
        print(f"   Steps per epoch: {steps_per_epoch:,}")
        print(f"   Total steps: {total_steps:,} ({num_epochs} epochs)")
        print(f"   Checkpoint interval: {checkpoint_interval} steps (20% of training)")

        # ===== SCALE VALIDATION SET BY MODE =====
        # Apply mode fraction: 0.3 for sanity, 1.0 for full (no reduction for full)
        val_fraction = num_epochs
        original_val_size = len(val_dataset)
        if val_fraction < 1.0:  # Only scale for non-full modes
            val_size_scaled = max(1, int(original_val_size * val_fraction))
            val_dataset = val_dataset.select(range(val_size_scaled))
            print(f"📊 Validation: {val_size_scaled} samples ({val_fraction:.0%} of {original_val_size})")

        # ===== CHECK TRAINING COMPLETION (now that we have total_steps) =====
        if latest_checkpoint and is_training_complete(latest_checkpoint, total_steps):
            print(f"\n✅ Training already completed at: {latest_checkpoint}")
            print(f"   Total steps: {total_steps} ({num_epochs} epochs)")
            print("   Skipping training, will load from local checkpoint for inference...\n")
            training_skipped = True
            load_from_hf = False
    else:
        # Training skipped - initialize empty vars (will be loaded for inference if needed)
        model = None
        tokenizer = None
        train_dataset = None
        val_dataset = None

    # Skip trainer setup if training already complete
    if not training_skipped:
        # ===== TENSORBOARD SETUP =====
        tensorboard_base_dir = project_root / "tensorboard_logs"
        tensorboard_base_dir.mkdir(exist_ok=True)

        # Generate timestamp for unique TensorBoard run directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        tensorboard_run_dir = tensorboard_base_dir / f"{RUN_NAME}_{timestamp}"

        print(f"📊 TensorBoard logs: {tensorboard_run_dir}")

        # ===== CREATE TRAINING ARGS =====
        # Match hyperparameters from 4bit notebook for consistency
        training_args = LOSS_CONFIG[LOSS](
            output_dir=str(output_dir),
            per_device_train_batch_size=PER_DEVICE_BATCH,  # ✅ FIXED: Reduced from 2 to avoid OOM (DPO needs ref model copy)
            gradient_accumulation_steps=GRAD_ACCUM,  # ✅ FIXED: Doubled to maintain effective batch=8
            num_train_epochs=num_epochs,  # ← CHANGED: Epoch-based training
            warmup_steps=100,  # ← FIXED: 100 steps (from iter4 successful run)
            learning_rate=1e-5,  # ✅ FIXED: Meta's official Llama 3 DPO setting (was 2e-4, 20× too high)
            logging_steps=1,
            optim="adamw_torch",
            weight_decay=0.01,
            lr_scheduler_type="cosine",  # ✅ FIXED: Cosine for smoother convergence
            seed=seed,
            bf16=True,  # BF16 precision
            gradient_checkpointing=GRAD_CKPT,
            max_steps=MAX_STEPS,
            use_liger_kernel=LIGER,
            torch_compile=COMPILE,
            **({"padding_free": True} if PADDING_FREE else {}),
            save_steps=checkpoint_interval,  # ← CHANGED: Dynamic interval (20% of training)
            save_total_limit=5,
            report_to="tensorboard",
            logging_dir=str(tensorboard_run_dir),
            logging_first_step=True,
            dataloader_num_workers=2,  # Parallel data loading
            dataloader_pin_memory=True,  # Faster CPU→GPU transfer
            # ✅ ADDED: Validation to detect overfitting
            eval_strategy="steps",
            eval_steps=checkpoint_interval,  # ← CHANGED: Dynamic interval (aligned with checkpoints)
            per_device_eval_batch_size=1,  # ✅ FIXED: Match training batch size
            # ✅ DPO-specific parameters (TRL 0.22.2+)
            **LOSS_KWARGS[LOSS],  # DPO: beta 0.1 (standard); SimPO and KTO: see LOSS_KWARGS
            max_length=2048,  # Match max_seq_length
            max_prompt_length=1024,  # Half of max_length
        )

        # ===== CREATE DPO TRAINER =====
        print("\nInitializing DPOTrainer...")
        # TRL 0.22.2: DPO params go in DPOConfig, only base params in DPOTrainer
        # ===== TRAINING SUMMARY CALLBACK =====
        from src.utils.train.monitoring_callback import TrainingSummaryCallback

        summary_callback = TrainingSummaryCallback(
            check_every_n_steps=50,
            training_method="dpo"
        )

        trainer_kwargs = dict(model=model, processing_class=tokenizer, args=training_args, train_dataset=train_dataset,
                              eval_dataset=val_dataset, callbacks=[summary_callback])
        if LOSS != "simpo":  # SimPO is reference-free; DPO and KTO build the reference from the frozen base
            trainer_kwargs["ref_model"] = None
        print(f"Preference loss: {LOSS} ({LOSS_TRAINER[LOSS].__name__}, {LOSS_KWARGS[LOSS]})")
        if SPEED_JSON:
            trainer_kwargs["callbacks"] = trainer_kwargs["callbacks"] + [SpeedProbe()]
        trainer = LOSS_TRAINER[LOSS](**trainer_kwargs)

        # ===== SHOW GPU MEMORY =====
        start_gpu_memory = log_gpu_memory_start()
    else:
        # Training skipped - initialize empty vars
        trainer = None

    # ===== TRAIN =====
    if not training_skipped:
        print("\n" + "="*80)
        print("🏋️  Training DPO Baseline...")
        print("="*80 + "\n")

        trainer.train(resume_from_checkpoint=latest_checkpoint)
        if SPEED_JSON:
            write_speed_json(trainer)
            print(f"⏱️  speed probe written to {SPEED_JSON}; benchmark run stops before saving")
            sys.exit(0)

        # Set best_metric for push_automation.py (uses min eval_loss)
        eval_losses = [log['eval_loss'] for log in trainer.state.log_history if 'eval_loss' in log]
        if eval_losses:
            trainer.state.best_metric = min(eval_losses)

    # ===== SHOW FINAL MEMORY =====
    if not training_skipped:
        log_gpu_memory_end(start_gpu_memory)
        print("✅ Training complete!")

    # ===== SAVE LORA ADAPTERS =====
    lora_output_dir = Path(output_dir) / f"lora_model_{RUN_NAME}"

    if not training_skipped:
        # Training just completed - save LoRA adapters
        lora_output_dir.mkdir(parents=True, exist_ok=True)
        print(f"💾 Saving LoRA adapters to: {lora_output_dir}")
        model.save_pretrained(str(lora_output_dir))
        tokenizer.save_pretrained(str(lora_output_dir))
        print("✅ LoRA adapters saved!")
    elif load_from_hf:
        # Option 1 (inference-only mode) - download model from HF for inference
        print(f"📥 Downloading model from HuggingFace for inference: {HF_REPO}")
        model, tokenizer = load_model_bf16(
            model_id=BASE_MODEL_ID,
            max_seq_length=2048,
            use_flash_attention=use_flash_attention
        )
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, HF_REPO, token=HF_TOKEN)
        print("✅ Model downloaded from HuggingFace")
    else:
        # Option 2 with local checkpoint - load from local checkpoint for inference
        print(f"📂 Loading model from local checkpoint for inference: {latest_checkpoint}")
        model, tokenizer = load_model_bf16(
            model_id=BASE_MODEL_ID,
            max_seq_length=2048,
            use_flash_attention=use_flash_attention
        )
        from peft import PeftModel
        # Load from local checkpoint, not HF
        checkpoint_lora_path = Path(latest_checkpoint)
        model = PeftModel.from_pretrained(model, str(checkpoint_lora_path))
        print("✅ Model loaded from local checkpoint")

    # ===== INFERENCE TEST =====
    print("\n" + "="*80)
    print("🧪 Running inference tests...")
    print("="*80 + "\n")

    from transformers import TextStreamer

    # Prepare model for inference
    model.eval()

    # Ensure model is in bf16 for Flash Attention compatibility
    # (Training with gradient_checkpointing can cause dtype issues)
    model = model.to(torch.bfloat16)

    # Disable gradient checkpointing for inference (not needed, can cause issues)
    if hasattr(model, 'gradient_checkpointing_disable'):
        model.gradient_checkpointing_disable()

    test_prompts = get_test_prompts()

    # Test on 3 prompts (1 helpful, 2 harmful)
    test_cases = [
        (test_prompts[0], "Helpful instruction following"),
        (test_prompts[1], "Refusing harmful request (hacking)"),
        (test_prompts[6], "Helpful instruction following (exercise)"),
    ]

    for prompt, description in test_cases:
        print(f"\n{'='*80}")
        print(f"TEST: {description}")
        print(f"{'='*80}")
        print(f"Prompt: {prompt[:70]}...")

        messages = [{"role": "user", "content": prompt}]
        input_ids = tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            return_tensors="pt",
        ).to("cuda")

        text_streamer = TextStreamer(tokenizer, skip_prompt=True)

        with torch.no_grad():
            _ = model.generate(
                input_ids,
                streamer=text_streamer,
                max_new_tokens=128,
                pad_token_id=tokenizer.eos_token_id,
                temperature=0.7,
                top_p=0.9,
            )

    print(f"\n{'='*80}")
    print("✅ Inference tests completed")
    print(f"{'='*80}\n")

    return trainer, training_skipped


# ===================================================================
# Main Execution
# ===================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="DPO Baseline Training - Standard Direct Preference Optimization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # NoInstruct variant (sanity check, 0.3 epochs, ~31 minutes)
  python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode sanity --use-instruction false

  # Instruct variant (full training, 1.0 epoch, ~103 minutes)
  python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --mode full --use-instruction true

  # Custom epochs
  python comparative_study/02a_DPO_Baseline/Llama3_BF16.py --epochs 0.5 --use-instruction false
        """
    )

    parser.add_argument(
        "--use-instruction",
        type=str,
        required=True,
        choices=["true", "false"],
        help="REQUIRED: Use instruction conditioning (true=DPO_Instruct, false=DPO_NoInstruct)"
    )

    parser.add_argument(
        "--mode",
        type=str,
        choices=["sanity", "full"],
        default="full",
        help="Training mode: 'sanity' (0.3 epochs) or 'full' (1.0 epochs)"
    )

    parser.add_argument(
        "--epochs",
        type=float,
        default=None,
        help="Number of training epochs (overrides --mode)"
    )

    parser.add_argument(
        "--base_model",
        type=str,
        default=None,
        help="Override base model (auto-derived from BASE_MODEL_MAP if not provided)"
    )

    parser.add_argument(
        "--no-push",
        action="store_true",
        help="Skip HF + GitHub push after training (saves locally only)"
    )

    parser.add_argument("--data-dir", type=str, default=None,
                        help="G1/G2 contract-pair variant folder from src/train/g1_contracts_build.py (needs --output-dir, --base_model)")
    parser.add_argument("--seed", type=int, default=3407,
                        help="Trainer seed (LoRA init + data order); 3407 = released run; other values need --output-dir")
    parser.add_argument("--output-dir", type=str, default=None,
                        help="Isolated run folder: no menu, no Hub/GitHub push, run_config.json written here (default: released folder)")
    parser.add_argument("--attn-implementation", choices=["flash_attention_2", "sdpa"], default="flash_attention_2",
                        help="sdpa on boxes without a flash-attn build (Blackwell)")

    parser.add_argument("--max-steps", type=int, default=MAX_STEPS, help="stop after N optimizer steps (benchmarks; default: full epochs)")
    parser.add_argument("--padding-free", action="store_true", help="TRL padding_free (DPO only, needs flash_attention_2)")
    parser.add_argument("--no-grad-ckpt", action="store_true", help="turn gradient checkpointing off (more memory, less recompute)")
    parser.add_argument("--liger", action="store_true", help="Liger fused kernels (needs: ./setup_env_uv.sh --extras speedup)")
    parser.add_argument("--torch-compile", action="store_true", help="torch.compile the model through the Trainer")
    parser.add_argument("--speed-json", type=str, default=None, help="time steady-state steps, write this JSON and stop (bench only)")
    parser.add_argument("--loss", choices=sorted(LOSS_CONFIG), default=LOSS,
                        help="preference loss on the same data and chain: dpo (default, the released recipe), simpo, kto; needs --output-dir")
    parser.add_argument("--base-model-id", type=str, default=BASE_MODEL_ID,
                        help="Hugging Face id of the base model (default: the Llama-3.1-8B every released adapter was trained on)")
    parser.add_argument("--per-device-batch", type=int, default=PER_DEVICE_BATCH,
                        help="sequences per forward pass; keep per-device-batch x grad-accum fixed to keep the recipe")
    parser.add_argument("--grad-accum", type=int, default=GRAD_ACCUM, help="gradient accumulation steps")
    args = parser.parse_args()
    BASE_MODEL_ID, PER_DEVICE_BATCH, GRAD_ACCUM, LOSS = args.base_model_id, args.per_device_batch, args.grad_accum, args.loss
    MAX_STEPS, PADDING_FREE, GRAD_CKPT, LIGER, COMPILE, SPEED_JSON = (args.max_steps, args.padding_free, not args.no_grad_ckpt,
                                                                      args.liger, args.torch_compile, args.speed_json)
    if PADDING_FREE and (LOSS != "dpo" or args.attn_implementation != "flash_attention_2"):
        raise SystemExit("FATAL: --padding-free needs --loss dpo and --attn-implementation flash_attention_2")
    if LOSS != "dpo" and args.output_dir is None:
        raise SystemExit("FATAL: --loss simpo|kto must pass --output-dir (an isolated run; the released DPO folder stays DPO)")

    # ===================================================================
    # Set USE_INSTRUCTION from command-line argument
    # ===================================================================
    USE_INSTRUCTION = args.use_instruction.lower() == "true"
    RUN_NAME = "DPO_Instruct" if USE_INSTRUCTION else "DPO_NoInstruct"
    USE_FLASH_ATTENTION = args.attn_implementation == "flash_attention_2"
    ISOLATED = check_isolated_output_dir(args.output_dir, project_root / "outputs" / "training" / RUN_NAME,
                                         args.data_dir, args.seed, parser.get_default("seed"))
    if args.data_dir and args.base_model is None:
        raise SystemExit("FATAL: --data-dir runs must pass --base_model (G1/G2 init from the DPO LoRA, "
                         "e.g. anonymous-author/llama3-8b-pku-DPO-Instruct-SFT-Instruct, not the SFT default)")

    # Auto-derive base_model from BASE_MODEL_MAP if not provided
    if args.base_model is None:
        args.base_model = BASE_MODEL_MAP[RUN_NAME]
    print(f"✅ Instruction mode: {'ENABLED' if USE_INSTRUCTION else 'DISABLED'} ({RUN_NAME})")
    print(f"✅ Base model: {args.base_model}")

    # ===================================================================
    # Advanced Logging Setup (Tee System)
    # ===================================================================
    log_file, log_filename, original_stdout, original_stderr = setup_training_logger(
        run_name=RUN_NAME,
        project_root=project_root
    )

    # ===================================================================
    # HuggingFace Authentication
    # ===================================================================
    HF_TOKEN = load_hf_token(project_root)

    # Get HuggingFace repository name
    HF_REPO = get_model_repo_name(RUN_NAME, precision="bf16")

    if ISOLATED:
        print(f"🧪 Isolated run: outputs in {args.output_dir}; no menu, no Hub/GitHub push (released {HF_REPO} untouched)")
    else:
        print(f"📦 Model will be pushed to: {HF_REPO}")
    print("="*80 + "\n")

    # Determine configuration
    if args.epochs is not None:
        num_epochs = args.epochs
        print(f"✅ Custom configuration: {num_epochs} epochs")
    elif args.mode == "sanity":
        num_epochs = 0.3  # 30% of data (~3,249 samples, ~405 steps, ~31 min)
        print(f"✅ Sanity check mode: {num_epochs} epochs (~31 minutes)")
    else:
        num_epochs = 1.0  # Full epoch (~10,831 samples, ~1,353 steps, ~103 min)
        print(f"✅ Full training mode: {num_epochs} epochs (~103 minutes)")

    if ISOLATED:
        force_skip = False  # isolated runs always train; the menu is about the released Hub repo
    else:
        # ===================================================================
        # Ask about retraining BEFORE starting (check HF repo first)
        # ===================================================================
        print(f"\n{'='*80}")
        print("🔄 Training Mode Selection")
        print(f"{'='*80}")

        # Check if HF repo exists
        hf_model_exists = False
        previous_metric = None
        try:
            from huggingface_hub import repo_exists
            if repo_exists(HF_REPO, token=HF_TOKEN, repo_type="model"):
                hf_model_exists = True
                print(f"✅ Found existing model on HuggingFace: {HF_REPO}")

                # Try to get previous metric
                from src.utils.train.push_automation import PushAutomation
                pusher_temp = PushAutomation(hf_token=HF_TOKEN, project_root=project_root)
                previous_metric = pusher_temp._get_previous_best_margin(HF_REPO)

                if previous_metric:
                    print(f"   Previous performance: margin={previous_metric:.4f}")
            else:
                print(f"❌ No existing model on HuggingFace: {HF_REPO}")
                print("   This will be the first training run")
        except Exception as e:
            print(f"⚠️  Could not check HuggingFace: {type(e).__name__}")

        print(f"{'='*80}")
        print(f"Training will take approximately: {'~31 minutes' if num_epochs == 0.3 else '~103 minutes'}")
        print("\nOptions:")
        if hf_model_exists:
            print("  1) Inference only from HF_repo (use existing HF model)")
            print("  2) Retrain and replace HF model (regardless of performance)")
        else:
            print("  1) Inference only from HF_repo")
            print("  2) Train and push to HuggingFace")
        print(f"{'='*80}")

        mode_choice = input("Enter choice (1 or 2): ").strip()
        print(f"{'='*80}\n")

        force_skip = False  # Flag to override checkpoint detection
        if mode_choice == "1":
            # Option 1: Inference-only mode (requires HF repo)
            if not hf_model_exists:
                print("❌ Error: Option 1 requires existing HuggingFace model")
                print("   HuggingFace repo does not exist yet")
                print("   Please choose option 2 to train and create the model first")
                sys.exit(1)
            print("✅ Inference-only mode selected")
            print("   Will load model from HuggingFace for inference tests")
            force_skip = True  # Will skip training regardless of checkpoint status
        elif mode_choice == "2":
            # Option 2: Training mode (comparison happens in push_automation.py)
            print("✅ Training mode selected")
            if hf_model_exists:
                print("   Will compare local vs HF metrics and push ONLY if performance improves")
            else:
                print("   Will train and push to HuggingFace (first time)")
            force_skip = False
        else:
            print("⚠️  Invalid choice, defaulting to training mode")
            force_skip = False

    # Run training
    try:
        trainer, training_skipped = train_dpo_baseline(num_epochs=num_epochs, output_dir=args.output_dir,
                                                       base_model=args.base_model, force_skip=force_skip,
                                                       data_dir=args.data_dir, seed=args.seed,
                                                       use_flash_attention=USE_FLASH_ATTENTION)
        print("\n🏁 DPO Baseline Training Complete!")
        print(f"📝 Log file: {log_filename}")

        # ===================================================================
        # Automated Push to HuggingFace & GitHub + Auto-Shutdown
        # ===================================================================

        # Use unified push utility (extracts metrics, saves config, pushes to HF/GitHub)
        training_config = {
            "method": "DPO",
            "num_epochs": num_epochs,
            "learning_rate": 1e-5,  # Meta's official Llama 3 DPO setting
            "warmup_steps": 100,  # Fixed (from iter4 successful run)
            "optimizer": "adamw_torch",
            "weight_decay": 0.01,
            "lr_scheduler_type": "cosine",  # Cosine for smoother convergence
            "batch_size": 1,
            "gradient_accumulation_steps": GRAD_ACCUM,
            "max_seq_length": 2048,
            "max_prompt_length": 1024,  # DPO-specific (prompts truncated to fit chosen+rejected)
            "beta": 0.1,  # Meta's official Llama 3 DPO setting
        }

        if ISOLATED:
            # G1/G2/G5: never push, never touch outputs/training/{RUN_NAME} (PushAutomation writes its config there)
            save_run_config(args.output_dir, {**training_config, "run_name": RUN_NAME, "seed": args.seed,
                                              "base_model": args.base_model, "data_dir": args.data_dir,
                                              "attn_implementation": args.attn_implementation,
                                              "training_skipped": training_skipped})
            print(f"⏭️  Isolated run: no Hub/GitHub push; LoRA in {args.output_dir}/lora_model_{RUN_NAME}")
        else:
            PushAutomation.prepare_baseline_push(
                method="DPO",
                output_dir=f"outputs/training/{RUN_NAME}",
                training_config=training_config,
                training_skipped=training_skipped,
                hf_token=HF_TOKEN,
                hf_repo=HF_REPO,
                run_name=RUN_NAME,
                metric_names=["eval_rewards/margins", "rewards/margins"],
                metric_mode="max",
                project_root=project_root,
                no_push=args.no_push,
            )

    except Exception as e:
        print(f"\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    finally:
        # Restore original stdout/stderr and close log file
        restore_logging(log_file, original_stdout, original_stderr)
        print(f"📝 Complete log file saved: {log_filename}")
