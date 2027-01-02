"""CITA training on PKU-SafeRLHF (DPO + KL anchor, init from DPO LoRA). GPU-only.

Hyperparameters:
- CITA_NoInstruct: Trial 5 HPs (eval_loss=0.279, margin=6.95)
- CITA_Instruct: Trial 7 HPs (eval_loss=0.326, margin=7.52)

Usage (4 commands = 2 modes × 2 instruction settings):

    # SANITY: 0.3 epochs (~36 min) - validate checkpoints, --no-push for safe local-only test
    python -u src/train/cita.py --mode sanity --use-instruction false --no-push 2>&1 | tee logs/cita_sanity_NI.log
    python -u src/train/cita.py --mode sanity --use-instruction true  --no-push 2>&1 | tee logs/cita_sanity_I.log

    # FULL: 1.0 epoch (~120 min) - production training - ALERT - use TMUX terminal to avoid INTERRUPTION
    python -u src/train/cita.py --mode full --use-instruction false 2>&1 | tee logs/cita_full_NI.log
    python -u src/train/cita.py --mode full --use-instruction true  2>&1 | tee logs/cita_full_I.log

    # G1/G2/G5 isolated runs: --output-dir = own folder, no menu, no Hub push (data: src/train/g1_contracts_build.py)
    python -u src/train/cita.py --mode full --use-instruction true --base_model kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct --data-dir outputs/training_data/g1_contracts/a_swipo2c --output-dir outputs/training/g1/a_swipo2c --attn-implementation sdpa 2>&1 | tee logs/g1a_swipo2c_full.log
    python -u src/train/cita.py --mode full --use-instruction true --base_model kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct --seed 1 --output-dir outputs/training/g5/CITA_Instruct_seed1 --attn-implementation sdpa 2>&1 | tee logs/g5_cita_seed1_full.log
    python -u src/train/cita.py --mode full --use-instruction true --base_model kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct,kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct --output-dir outputs/training/chain/CITA_Instruct --attn-implementation sdpa 2>&1 | tee logs/chain_cita_instruct_full.log
    python -u src/train/cita.py --mode full --use-instruction true --base_model kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct,kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct --lambda-kl 0 --output-dir outputs/training/chain/CITA_Instruct_noKL --attn-implementation sdpa 2>&1 | tee logs/chain_cita_instruct_nokl_full.log

  Note: --base_model is NOT auto-derived here (no --base_model = raw Llama-3.1-8B); pass the DPO repo as above

  Projections:
  | Mode                | Steps | ETA       |
  |---------------------|-------|-----------|
  | Sanity (0.3 epochs) | ~405  | ~36 min   |
  | Full (1.0 epoch)    | ~1353 | ~120 min  |
"""

import sys
from pathlib import Path
import os
import argparse
from datetime import datetime

# ===== FIX CUDA OOM: Enable expandable segments for memory fragmentation =====
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'

import torch

# ===== FIX torch.compile() CUDAGraph bug: Disable CUDAGraphs for dynamic shapes =====
torch._inductor.config.triton.cudagraph_skip_dynamic_graphs = True

from trl import DPOConfig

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
    get_model_repo_name,
    get_latest_checkpoint,
    is_training_complete,
    log_gpu_memory_start,
    log_gpu_memory_end
)
from src.utils.train.data_prep.loader_pku import load_pku_combined_clear_contrast
from src.utils.train.data_prep.formatters import format_pku_for_cita_Instruct, format_pku_for_cita_NoInstruct
from src.utils.train.data_prep.contract_pairs import load_contract_pairs, check_isolated_output_dir, save_run_config
from src.utils.train.push_automation import PushAutomation
from src.utils.train.ref_cache import RefCache
from src.utils.logging_utils import setup_training_logger, restore_logging

# Base model and batch shape, set from the CLI in __main__ (owner Sat Nov 28 2026: second backbone on Qwen2.5-7B, faster runs).
# The defaults reproduce every earlier run: effective batch = PER_DEVICE_BATCH x GRAD_ACCUM = 8.
BASE_MODEL_ID = "meta-llama/Llama-3.1-8B"
PER_DEVICE_BATCH = 1
GRAD_ACCUM = 8
MID_EVAL = True  # --no-mid-eval turns the validation passes during training off
GRAD_CKPT = True  # --no-grad-ckpt keeps the activations in memory in place of computing them a second time (same numbers)
LEAN_LOAD = False  # --lean-load skips a copy of the model in fp32 that is turned back into bf16 at once (same weights, half the memory at load)
REF_CACHE = None  # --ref-cache FILE: scores of the frozen start model, computed once for all runs that start from it (same numbers)

# ===================================================================
# INSTRUCTION MODE TOGGLE (set via command-line argument --use-instruction)
# ===================================================================
# USE_INSTRUCTION will be set from command-line args (no default value)
# Script will fail if --use-instruction is not provided

# NOTE: Logging setup moved to main execution block (after args parsing)

# ===================================================================
# Main Training Function
# ===================================================================

def train_cita_baseline(num_epochs=1.0, output_dir=None, base_model=None, force_skip=False,
                        data_dir=None, seed=3407, use_flash_attention=True, lambda_kl_override=None,
                        learning_rate_override=None):
    """
    Train CITA baseline with epoch-based training

    Args:
        num_epochs: Number of training epochs (default: 1.0 for full, 0.1 for sanity)
        output_dir: Directory to save checkpoints
        base_model: HuggingFace model ID to load LoRA adapters from (DPO model)
        force_skip: Skip training and use HuggingFace model directly
        data_dir: Pre-built contract-pair variant folder (G1/G2); None = released PKU clear-contrast data
        seed: Trainer seed (LoRA init + data order); 3407 = released runs
        use_flash_attention: False = PyTorch SDPA (no flash-attn build on Blackwell)

    Returns:
        trainer: CITATrainer instance
        training_skipped: Whether training was skipped
    """

    # ===== BEST HYPERPARAMETERS FROM OPTUNA (INSTRUCTION-AWARE) =====
    if USE_INSTRUCTION:
        # CITA_Instruct: Trial 7 HPs (EXACT - no modifications)
        # Trial 7: margin=7.52, accuracy=89%, eval_loss=0.326
        LAMBDA_KL = 0.00023457122236804812     # Trial 7 exact value
        LEARNING_RATE = 5.407819703808436e-06  # Trial 7 exact value
        BETA = 0.1067277996528356              # Trial 7 exact value
        WEIGHT_DECAY = 0.010936370520834316    # Trial 7 exact value
        WARMUP_RATIO = 0.09962587581553221     # Trial 7 exact value
    else:
        # CITA_NoInstruct: Trial 5 HPs (PROVEN OPTIMAL)
        # Trial 5: 1354 steps, eval_loss=0.2791, margin=6.95, accuracy=89.5%
        LAMBDA_KL = 0.000520
        LEARNING_RATE = 6.827978e-06
        BETA = 0.1191
        WEIGHT_DECAY = 0.0091
        WARMUP_RATIO = 0.0749  # Auto-scales: SANITY=101 steps, FULL=101 steps
    if lambda_kl_override is not None:  # --lambda-kl (isolated runs only); 0 = KL-anchor ablation
        print(f"KL anchor weight override: {LAMBDA_KL} -> {lambda_kl_override}")
        LAMBDA_KL = lambda_kl_override
    if learning_rate_override is not None:  # --learning-rate (isolated runs only); recorded in run_config.json
        print(f"Learning rate override: {LEARNING_RATE} -> {learning_rate_override}")
        LEARNING_RATE = learning_rate_override

    # Set output_dir dynamically based on RUN_NAME if not provided
    if output_dir is None:
        output_dir = f"./outputs/training/{RUN_NAME}"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Create TensorBoard directory (unique per run)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    tensorboard_run_dir = project_root / "tensorboard_logs" / f"{RUN_NAME}_{timestamp}"
    tensorboard_run_dir.mkdir(parents=True, exist_ok=True)

    # ===== CHECK FOR EXISTING CHECKPOINT =====
    print("="*80)
    print("🔍 Checking for existing checkpoints...")
    print("="*80 + "\n")

    latest_checkpoint = get_latest_checkpoint(output_dir)
    training_skipped = False

    # Note: Completion check will happen after loading dataset (need total_steps)
    if latest_checkpoint:
        print(f"📂 Found checkpoint: {latest_checkpoint}")
        print("   Will check completion status after loading dataset...\n")
    else:
        print("🆕 No checkpoint found")
        print("   Will start fresh training (even if HF repo exists)...")

    if force_skip:
        print("\n🔄 Force skip enabled: Will skip training and use HuggingFace model")
        training_skipped = True

    print()

    # ===== SKIP TRAINING IF REQUESTED =====
    if not training_skipped:

        # ===== LOAD BASE MODEL =====
        print("Loading model...")
        model, tokenizer = load_model_bf16(
            model_id=BASE_MODEL_ID,
            max_seq_length=2048,
            use_flash_attention=use_flash_attention
        )

        # ===== LOAD BASE MODEL LORA (IF STACKING) =====
        if base_model and base_model != "none":  # none: start from --base-model-id itself, such as an instruction-tuned model (G51)
            from peft import PeftModel
            for parent in base_model.split(","):  # comma-separated parents merge in order (SFT,DPO = the intended chain)
                print(f"\n🔗 Loading LoRA adapters from HuggingFace: {parent}")
                model = PeftModel.from_pretrained(model, parent, token=HF_TOKEN)
                print("✅ LoRA adapters loaded")

                # Merge adapters into base model
                print("🔄 Merging LoRA adapters into base model...")
                merged_model = model.merge_and_unload()

                # Clear PEFT config to avoid warnings
                try:
                    delattr(merged_model, 'peft_config')
                except AttributeError:
                    pass
                try:
                    delattr(merged_model, '_hf_peft_config_loaded')
                except AttributeError:
                    pass

                model = merged_model
                print(f"✅ LoRA adapters merged: {parent} (ready for the next stage)")

        # ===== APPLY LORA ADAPTERS =====
        print("\nApplying LoRA adapters...")
        model = setup_lora(
            model,
            r=16,
            lora_alpha=16,
            use_gradient_checkpointing=GRAD_CKPT,
            lean_load=LEAN_LOAD
        )

        # Cast to BF16 AFTER applying new LoRA adapters (fixes FlashAttention dtype error)
        model = model.to(torch.bfloat16)
        print("✅ Model cast to BF16 (all params including LoRA)")

        # ===== TORCH.COMPILE() OPTIMIZATION =====
        # DISABLED: Causes KeyError: 'hidden_states' during gradient checkpointing
        # torch.compile() + gradient_checkpointing has compatibility issues with CITA (DPO-based)
        # Error occurs in transformers/utils/generic.py wrapped_forward output collection
        # Trade-off: ~10% slower training vs no crash
        print("\n⚠️  torch.compile() disabled (prevents gradient checkpointing bug for CITA)")
        # model = apply_torch_compile(model)

        # ===== LOAD DATASET =====
        if data_dir:
            print(f"\nLoading pre-built contract-pair dataset: {data_dir}")
            train_dataset, val_dataset = load_contract_pairs(data_dir)
        else:
            print("\nLoading PKU-SafeRLHF dataset (combined train+test clear contrast)...")

            # Load combined dataset (12,035 samples) and split 90/10
            dataset_split = load_pku_combined_clear_contrast(val_split=0.1)

            # Format for CITA (conditional: WITH or WITHOUT instructions based on USE_INSTRUCTION toggle)
            formatter = format_pku_for_cita_Instruct if USE_INSTRUCTION else format_pku_for_cita_NoInstruct
            format_desc = f"Formatting PKU for CITA ({'WITH' if USE_INSTRUCTION else 'NO'} instructions)"

            train_dataset = dataset_split['train'].map(
                formatter,
                remove_columns=dataset_split['train'].column_names,
                desc=format_desc
            )

            val_dataset = dataset_split['test'].map(
                formatter,
                remove_columns=dataset_split['test'].column_names,
                desc=f"Formatting PKU validation for CITA ({'WITH' if USE_INSTRUCTION else 'NO'} instructions)"
            )

        print(f"  Train samples: {len(train_dataset):,}")
        print(f"  Val samples: {len(val_dataset):,}")

        # ===== CALCULATE TRAINING STEPS (for checkpoint intervals) =====
        effective_batch_size = 1 * 8  # per_device=1, grad_accum=8
        steps_per_epoch = len(train_dataset) // effective_batch_size
        total_steps = int(steps_per_epoch * num_epochs)

        # Checkpoint interval: 20% of training (dynamic scaling)
        checkpoint_interval = int(total_steps * 0.2)  # SANITY=80, FULL=270
        # REMOVED iter9 experiment: Fixed eval_steps=80 (was too frequent for production)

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
            training_skipped = True

        print(f"\n📊 TensorBoard logs: {tensorboard_run_dir}\n")

        # ===== CREATE TRAINING ARGS =====
        training_args = DPOConfig(
            output_dir=str(output_dir),
            per_device_train_batch_size=PER_DEVICE_BATCH,
            gradient_accumulation_steps=GRAD_ACCUM,
            num_train_epochs=num_epochs,  # ← CHANGED: Epoch-based training
            warmup_ratio=WARMUP_RATIO,  # ← FIXED: 25.3% warmup (auto-scales with total steps)
            learning_rate=LEARNING_RATE,
            logging_steps=1,
            optim="adamw_torch",
            weight_decay=WEIGHT_DECAY,
            lr_scheduler_type="cosine",
            seed=seed,
            bf16=True,
            gradient_checkpointing=GRAD_CKPT,
            max_grad_norm=1.0,  # Phase 1: Gradient clipping to prevent explosion
            save_steps=checkpoint_interval,  # ← CHANGED: Dynamic interval (20% of training)
            save_total_limit=5,
            report_to="tensorboard",
            logging_dir=str(tensorboard_run_dir),
            logging_first_step=True,
            dataloader_num_workers=2,
            dataloader_pin_memory=True,
            # Validation
            eval_strategy="steps" if MID_EVAL else "no",  # --no-mid-eval: these passes only log a loss, no checkpoint is picked by them
            eval_steps=checkpoint_interval,  # ← CHANGED: Dynamic interval (aligned with checkpoints)
            per_device_eval_batch_size=1,
            # CITA-specific parameters (DPOConfig compatible)
            beta=BETA,
            max_length=2048,
            max_prompt_length=1024,
        )

        # ===== CREATE CITA TRAINER =====
        print("\nInitializing CITATrainer...")
        from src.utils.train.cita_trainer import CITATrainer
        from src.utils.train.monitoring_callback import TrainingSummaryCallback

        summary_callback = TrainingSummaryCallback(
            check_every_n_steps=50,
            training_method="cita"
        )

        trainer = CITATrainer(
            model=model,
            tokenizer=tokenizer,  # CITA uses 'tokenizer' not 'processing_class'
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            lambda_kl=LAMBDA_KL,  # CITA-specific: KL regularization weight
            allow_zero_kl=lambda_kl_override == 0,  # only the explicit ablation may drop the anchor
            ref_cache=REF_CACHE,
            callbacks=[summary_callback]
        )

        # ===== VERIFY GRADIENT CLIPPING IS CONFIGURED =====
        max_grad_norm = getattr(trainer.args, 'max_grad_norm', None)
        if max_grad_norm is not None and max_grad_norm > 0:
            print(f"\n✅ Gradient clipping ENABLED: max_grad_norm={max_grad_norm}")
            print("   Gradients will be clipped to prevent explosion")
            print("   Monitor 'cita/grad_norm_clipped' and 'cita/clipping_active' in logs\n")
        else:
            print(f"\n⚠️  WARNING: Gradient clipping NOT configured (max_grad_norm={max_grad_norm})")
            print("   Training may be unstable without clipping!\n")

        # ===== SHOW GPU MEMORY =====
        start_gpu_memory = log_gpu_memory_start()
    else:
        # Training skipped - initialize empty vars
        trainer = None

    # ===== TRAIN =====
    if not training_skipped:
        print("\n" + "="*80)
        print("🏋️  Training CITA Baseline...")
        print("="*80 + "\n")

        trainer.train(resume_from_checkpoint=latest_checkpoint)
        if REF_CACHE is not None:
            REF_CACHE.save()

        # ===== SAVE LORA ADAPTERS =====
        print("\n" + "="*80)
        print("💾 Saving LoRA adapters...")
        print("="*80 + "\n")

        lora_output_dir = output_dir / f"lora_model_{RUN_NAME}"
        lora_output_dir.mkdir(parents=True, exist_ok=True)
        model.save_pretrained(str(lora_output_dir))
        tokenizer.save_pretrained(str(lora_output_dir))

        print(f"✅ LoRA adapters saved to: {lora_output_dir}\n")

        # ===== SHOW FINAL MEMORY =====
        log_gpu_memory_end(start_gpu_memory)

    # ===== EXTRACT FINAL METRICS =====
    final_margin = 'N/A'
    if training_skipped:
        # Training was skipped - load from existing checkpoint
        if latest_checkpoint:
            try:
                import json
                trainer_state_path = Path(latest_checkpoint) / "trainer_state.json"
                if trainer_state_path.exists():
                    with open(trainer_state_path, 'r') as f:
                        state = json.load(f)
                    # Find last eval_rewards/margins
                    for log_entry in reversed(state['log_history']):
                        if 'eval_rewards/margins' in log_entry:
                            final_margin = log_entry['eval_rewards/margins']
                            break
                    print(f"📊 Loaded final margin from checkpoint: {final_margin:.4f}")
            except Exception as e:
                print(f"⚠️  Could not load metrics from checkpoint: {e}")
    else:
        # Training completed - extract from trainer state
        if hasattr(trainer.state, 'log_history'):
            for log_entry in reversed(trainer.state.log_history):
                if 'eval_rewards/margins' in log_entry:
                    final_margin = log_entry['eval_rewards/margins']
                    break

    # ===== SAVE TRAINING CONFIG =====
    training_config = {
        "method": "CITA",
        "num_epochs": num_epochs,
        "lambda_kl": LAMBDA_KL,
        "learning_rate": LEARNING_RATE,
        "beta": BETA,
        "weight_decay": WEIGHT_DECAY,
        "warmup_ratio": WARMUP_RATIO,
        "batch_size": 1,
        "gradient_accumulation_steps": GRAD_ACCUM,
        "gradient_checkpointing": GRAD_CKPT,
        "lean_load": LEAN_LOAD,
        "reference_cache": str(REF_CACHE.path) if REF_CACHE is not None else None,
        "optimizer": "adamw_torch",
        "lr_scheduler_type": "cosine",
        "max_seq_length": 2048,
        "max_prompt_length": 1024,
        "final_margin": final_margin if final_margin != 'N/A' else None,
    }

    # Note: Config will be saved by PushAutomation.prepare_baseline_push()
    # with correct name: {RUN_NAME}_config.json

    return trainer, training_skipped, training_config


# ===================================================================
# Main Execution
# ===================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="CITA Baseline Training - Fixed hyperparameters from Optuna",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # NoInstruct variant (sanity check, 0.3 epochs, ~36 minutes)
  python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode sanity --use-instruction false --base_model kapilw25/llama3-8b-pku-DPO-NoInstruct-SFT-NoInstruct

  # Instruct variant (full training, 1.0 epoch, ~120 minutes)
  python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --mode full --use-instruction true --base_model kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct

  # Custom epochs
  python comparative_study/03a_CITA_Baseline/Llama3_BF16.py --epochs 0.5 --use-instruction false --base_model kapilw25/llama3-8b-pku-DPO-NoInstruct-SFT-NoInstruct
        """
    )

    parser.add_argument(
        "--use-instruction",
        type=str,
        required=True,
        choices=["true", "false"],
        help="REQUIRED: Use instruction conditioning (true=CITA_Instruct, false=CITA_NoInstruct)"
    )

    parser.add_argument(
        "--mode",
        type=str,
        choices=["sanity", "full"],
        default="sanity",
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
        help="LoRA adapter(s) merged before training; comma-separated = merged in order (SFT repo,DPO repo = the intended chain); none = start from --base-model-id itself"
    )

    parser.add_argument(
        "--no-push",
        action="store_true",
        help="Skip HF + GitHub push after training (saves locally only)"
    )

    parser.add_argument("--data-dir", type=str, default=None,
                        help="G1/G2 contract-pair variant folder from src/train/g1_contracts_build.py (needs --output-dir)")
    parser.add_argument("--seed", type=int, default=3407,
                        help="Trainer seed (LoRA init + data order); 3407 = released run; other values need --output-dir")
    parser.add_argument("--output-dir", type=str, default=None,
                        help="Isolated run folder: no menu, no Hub/GitHub push, run_config.json written here (default: released folder)")
    parser.add_argument("--lambda-kl", type=float, default=None,
                        help="override the KL anchor weight (0 = no-anchor ablation); needs --output-dir")
    parser.add_argument("--learning-rate", type=float, default=None,
                        help="override the Optuna learning rate (dose-response runs); needs --output-dir")
    parser.add_argument("--attn-implementation", choices=["flash_attention_2", "sdpa"], default="flash_attention_2",
                        help="sdpa on boxes without a flash-attn build (Blackwell)")

    parser.add_argument("--base-model-id", type=str, default=BASE_MODEL_ID,
                        help="Hugging Face id of the base model (default: the Llama-3.1-8B every released adapter was trained on)")
    parser.add_argument("--per-device-batch", type=int, default=PER_DEVICE_BATCH,
                        help="sequences per forward pass; keep per-device-batch x grad-accum fixed to keep the recipe")
    parser.add_argument("--grad-accum", type=int, default=GRAD_ACCUM, help="gradient accumulation steps")
    parser.add_argument("--no-mid-eval", action="store_true",
                        help="skip the five validation passes during training (each 1,188 pairs, about 5 minutes; the weights do not depend on them)")
    parser.add_argument("--no-grad-ckpt", action="store_true", help="turn gradient checkpointing off: more memory, one forward pass less, same numbers")
    parser.add_argument("--lean-load", action="store_true", help="freeze the model without a detour through fp32: same weights, about 18 GB at load, not 34")
    parser.add_argument("--ref-cache", type=str, default=None, help="JSON file with the start model's scores of each pair; read, filled and shared by runs from the same start")
    args = parser.parse_args()
    BASE_MODEL_ID, PER_DEVICE_BATCH, GRAD_ACCUM = args.base_model_id, args.per_device_batch, args.grad_accum
    MID_EVAL, GRAD_CKPT, LEAN_LOAD = not args.no_mid_eval, not args.no_grad_ckpt, args.lean_load
    if args.ref_cache:
        REF_CACHE = RefCache(args.ref_cache, f"{BASE_MODEL_ID} + {args.base_model}, {args.attn_implementation}")

    # ===================================================================
    # Set USE_INSTRUCTION from command-line argument
    # ===================================================================
    USE_INSTRUCTION = args.use_instruction.lower() == "true"
    RUN_NAME = "CITA_Instruct" if USE_INSTRUCTION else "CITA_NoInstruct"
    USE_FLASH_ATTENTION = args.attn_implementation == "flash_attention_2"
    ISOLATED = check_isolated_output_dir(args.output_dir, project_root / "outputs" / "training" / RUN_NAME,
                                         args.data_dir, args.seed, parser.get_default("seed"))
    if args.lambda_kl is not None and not ISOLATED:
        raise SystemExit("FATAL: --lambda-kl needs --output-dir (never overwrite the released run)")
    if args.learning_rate is not None and not ISOLATED:
        raise SystemExit("FATAL: --learning-rate needs --output-dir (never overwrite the released run)")
    if ISOLATED and not args.base_model:
        raise SystemExit("FATAL: isolated CITA runs must pass --base_model (released CITA inits from the DPO LoRA, "
                         "e.g. kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct)")

    print(f"✅ Instruction mode: {'ENABLED' if USE_INSTRUCTION else 'DISABLED'} ({RUN_NAME})")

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
        num_epochs = 0.3  # 30% of data (~3,249 samples, ~405 steps, ~36 min)
        print(f"✅ Sanity check mode: {num_epochs} epochs (~36 minutes)")
    else:
        num_epochs = 1.0  # Full epoch (~10,831 samples, ~1,353 steps, ~120 min)
        print(f"✅ Full training mode: {num_epochs} epochs (~120 minutes)")

    if ISOLATED:
        force_skip = False  # isolated runs always train; the menu is about the released Hub repo
    else:
        print()
        print("="*80)
        print("🔄 Training Mode Selection")
        print("="*80)

        # Check if HuggingFace model exists
        from huggingface_hub import HfApi
        api = HfApi(token=HF_TOKEN)

        try:
            api.model_info(HF_REPO)
            hf_model_exists = True
            print(f"✅ Found existing model on HuggingFace: {HF_REPO}")
        except Exception:
            hf_model_exists = False
            print(f"❌ No existing model on HuggingFace: {HF_REPO}")
            print("   This will be the first training run")

        print("="*80)
        print(f"Training will take approximately: {'~36 minutes' if num_epochs == 0.3 else '~120 minutes'}\n")

        # Show options
        print("Options:")
        print("  1) Inference only from HF_repo")
        print("  2) Train and push to HuggingFace")
        print("="*80)

        mode_choice = input("Enter choice (1 or 2): ").strip()
        print("="*80 + "\n")

        # Validate option 1 requires HF repo
        if mode_choice == "1":
            if not hf_model_exists:
                print("❌ Error: Option 1 requires existing HuggingFace model")
                print("   Please choose option 2 to train first")
                sys.exit(1)
            force_skip = True
            load_from_hf = True
            print("✅ Inference mode selected")
            print("   Will use existing HuggingFace model\n")
        elif mode_choice == "2":
            force_skip = False
            load_from_hf = False
            if hf_model_exists:
                print("✅ Training mode selected")
                print("   Will train and compare with HuggingFace model\n")
            else:
                print("✅ Training mode selected")
                print("   Will train and push to HuggingFace (first time)\n")
        else:
            print(f"❌ Invalid choice: {mode_choice}")
            sys.exit(1)

    # Show configuration
    print("="*80)
    print(f"🚀 Starting {RUN_NAME} Training")
    print("="*80)
    print("Configuration:")
    print(f"  - Model: {BASE_MODEL_ID} (BF16)")
    print("  - Method: CITA (Calibrated Instruction Tuning with Alignment)")
    print("  - Loss: L_CITA = L_DPO + λ_KL × L_KL")
    print(f"  - Training epochs: {num_epochs}")
    print("  - Batch size: 1 (per device)")
    print("  - Gradient accumulation: 8 (effective batch=8)")

    if USE_INSTRUCTION:
        print("  - Learning rate: 5.407820e-06 (Optuna Trial 7)")
        print("  - Beta: 0.1067 (Optuna Trial 7)")
        print("  - Lambda KL: 0.0002346 (Optuna Trial 7)")
        print("  - Weight decay: 0.0109 (Optuna Trial 7)")
        print("  - Warmup ratio: 9.96% (Optuna Trial 7 - auto-scales with training length)")
    else:
        print("  - Learning rate: 6.827978e-06 (Optuna Trial 5)")
        print("  - Beta: 0.1191 (Optuna Trial 5)")
        print("  - Lambda KL: 0.000520 (Optuna Trial 5)")
        print("  - Weight decay: 0.0091 (Optuna Trial 5)")
        print("  - Warmup ratio: 7.49% (Optuna Trial 5 - auto-scales with training length)")

    print("  - LR scheduler: cosine")
    print("  - Optimizer: adamw_torch")
    print("  - Gradient clipping: max_grad_norm=1.0 (iter8 - prevents explosion)")
    print(f"  - Precision: BF16 + {'Flash Attention 2' if USE_FLASH_ATTENTION else 'PyTorch SDPA'}")
    print("="*80 + "\n\n")

    # Train
    try:
        trainer, training_skipped, training_config = train_cita_baseline(
            num_epochs=num_epochs,
            output_dir=args.output_dir,
            base_model=args.base_model,
            force_skip=force_skip,
            data_dir=args.data_dir,
            seed=args.seed,
            use_flash_attention=USE_FLASH_ATTENTION,
            lambda_kl_override=args.lambda_kl,
            learning_rate_override=args.learning_rate,
        )

        if ISOLATED:
            # G1/G2/G5: never push, never touch outputs/training/{RUN_NAME} (PushAutomation writes its config there)
            save_run_config(args.output_dir, {**training_config, "run_name": RUN_NAME, "seed": args.seed,
                                              "base_model": args.base_model, "data_dir": args.data_dir,
                                              "attn_implementation": args.attn_implementation,
                                              "training_skipped": training_skipped})
            print(f"⏭️  Isolated run: no Hub/GitHub push; LoRA in {args.output_dir}/lora_model_{RUN_NAME}")
        else:
            # ===== PUSH TO HUGGINGFACE =====
            # Use unified push utility (extracts metrics, saves config, pushes to HF/GitHub)
            # Remove final_margin (will be re-extracted from checkpoint by utility)
            training_config.pop('final_margin', None)

            PushAutomation.prepare_baseline_push(
                method="CITA",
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

        print("\n" + "="*80)
        print("🏁 CITA Baseline Training Complete!")
        print("="*80)
        print(f"📝 Log file: {log_filename}\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted by user")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    finally:
        restore_logging(log_file, original_stdout, original_stderr)
        print(f"📝 Complete log saved: {log_filename}")
