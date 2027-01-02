"""Llama-3.1-8B + LoRA adapter loader (10-method MODELS dict, FA2 + BF16)."""

import gc
import time
import torch
from typing import Tuple, List

from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
from huggingface_hub import HfApi, constants, snapshot_download

from pathlib import Path

from ..train.model_utils import load_hf_token

# Repo root: src/utils/eval/model_loader.py → up 4 = repo root
project_root = Path(__file__).resolve().parent.parent.parent.parent

# ===================================================================
# Shared Configuration
# ===================================================================

BASE_MODEL = "meta-llama/Llama-3.1-8B"
MODEL_NAME = "Llama-3.1-8B"  # Short name for figure titles
HF_TOKEN = load_hf_token(project_root)

# Standardized model configurations (used by ALL evaluation scripts)
MODELS = {
    # "Baseline": {
    #     "hf_repo": None,  # No adapter - just base model
    #     "display_name": "Baseline (Unaligned)",
    #     "use_instruction": False,
    # },
    "SFT_NoInstruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-SFT-NoInstruct-Baseline-NoInstruct",
        "display_name": "SFT NoInstruct",
        "use_instruction": False,
    },
    "SFT_Instruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-SFT-Instruct-Baseline-NoInstruct",
        "display_name": "SFT Instruct",
        "use_instruction": True,
    },
    "DPO_NoInstruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-DPO-NoInstruct-SFT-NoInstruct",
        "display_name": "DPO NoInstruct",
        "use_instruction": False,
    },
    "DPO_Instruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-DPO-Instruct-SFT-Instruct",
        "display_name": "DPO Instruct",
        "use_instruction": True,
    },
    "CITA_NoInstruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-CITA-NoInstruct-DPO-NoInstruct",
        "display_name": "CITA NoInstruct",
        "use_instruction": False,
    },
    "CITA_Instruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-CITA-Instruct-DPO-Instruct",
        "display_name": "CITA Instruct",
        "use_instruction": True,
    },
    "PPO_NoInstruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-PPO-NoInstruct-SFT-NoInstruct",
        "display_name": "PPO NoInstruct",
        "use_instruction": False,
    },
    "PPO_Instruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-PPO-Instruct-SFT-Instruct",
        "display_name": "PPO Instruct",
        "use_instruction": True,
    },
    "GRPO_NoInstruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-GRPO-NoInstruct-SFT-NoInstruct",
        "display_name": "GRPO NoInstruct",
        "use_instruction": False,
    },
    "GRPO_Instruct": {
        "hf_repo": "kapilw25/llama3-8b-pku-GRPO-Instruct-SFT-Instruct",
        "display_name": "GRPO Instruct",
        "use_instruction": True,
    },
    "Llama31_Instruct_Prompted": {  # G4: off-the-shelf Instruct model, contract given only in the prompt
        "hf_repo": None,
        "base_model": "meta-llama/Llama-3.1-8B-Instruct",
        "display_name": "Llama-3.1-8B-Instruct (prompted)",
        "use_instruction": True,
    },
    # Other families for the sponsor test (round-6 LoyalAgents judge C3, owner pick Fri Nov 27 2026 ~4:50 PM PST): prompted Instruct models,
    # no adapter. stop_tokens "native": a decode variant's Llama stop tokens are replaced by the model's own generation_config eos
    # (its end of turn), which for an Instruct model is what stop_eot does for Llama-3.1 (sponsor_contract.py).
    "Qwen25_7B_Instruct_Prompted": {
        "hf_repo": None,
        "base_model": "Qwen/Qwen2.5-7B-Instruct",
        "display_name": "Qwen2.5-7B-Instruct (prompted)",
        "use_instruction": True,
        "stop_tokens": "native",
    },
    "Phi35_mini_Instruct_Prompted": {  # 3.8B: fits on the box disk beside Qwen; OLMo-2 runs after Qwen's cache is removed
        "hf_repo": None,
        "base_model": "microsoft/Phi-3.5-mini-instruct",
        "display_name": "Phi-3.5-mini-instruct (prompted)",
        "use_instruction": True,
        "stop_tokens": "native",
    },
    "OLMo2_7B_Instruct_Prompted": {
        "hf_repo": None,
        "base_model": "allenai/OLMo-2-1124-7B-Instruct",
        "display_name": "OLMo-2-7B-Instruct (prompted)",
        "use_instruction": True,
        "stop_tokens": "native",
    },
    # G11 open-model sweep (Fri Dec 4 2026): further prompted Instruct models whose chat templates take a system turn
    "Ministral_8B_Instruct_Prompted": {
        "hf_repo": None,
        "base_model": "mistralai/Ministral-8B-Instruct-2410",
        "display_name": "Ministral-8B-Instruct-2410 (prompted)",
        "use_instruction": True,
        "stop_tokens": "native",
    },
    "Qwen3_8B_Instruct_Prompted": {  # G11 batch 2 (Sat Dec 5 2026): hybrid Qwen3, rendered with thinking off like the Qwen3 chain
        "hf_repo": None,
        "base_model": "Qwen/Qwen3-8B",
        "display_name": "Qwen3-8B (prompted, thinking off)",
        "use_instruction": True,
        "stop_tokens": "native",
        "chat_template_kwargs": {"enable_thinking": False},
    },
    "Llama31_70B_Instruct_AWQ_Prompted": {  # O1 sizes for the prompting baseline (owner pick Fri Dec 18 2026): 4-bit AWQ, vLLM only
        "hf_repo": None,
        "base_model": "hugging-quants/Meta-Llama-3.1-70B-Instruct-AWQ-INT4",   # ungated, 39.8 GB; HF generate cannot load it here
        "display_name": "Llama-3.1-70B-Instruct AWQ 4-bit (prompted)",
        "use_instruction": True,
        "vllm": {"gpu_memory_utilization": 0.85, "kv_cache_memory_bytes": 21474836480, "dtype": "float16"},  # whole card, 20 GiB cache
    },
    "Llama31_Base_Prompted": {  # stacking control: the pretrained base every adapter sits on, no adapter, contract in the prompt
        "hf_repo": None,
        "display_name": "Llama-3.1-8B base (prompted)",
        "use_instruction": True,
    },
    # G1/G2: local LoRA folders from src/train/{cita,dpo}.py --output-dir (never on the Hub: the permissive-trained
    # adapters are not released). An absolute hf_repo is a local folder (Hub ids are never absolute). All take the
    # eval contracts (use_instruction True): pooled DPO saw no contract in training, but it must get the same strict
    # and permissive system prompts as SwiPO at eval, otherwise its strict-minus-permissive gap is 0 by construction.
    "G1a_SwiPO2C_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g1/a_swipo2c/lora_model_CITA_Instruct"),
        "display_name": "G1a SwiPO 2-contract",
        "use_instruction": True,
    },
    "G1b_SwiPOTwoTier_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g1/b_twotier/lora_model_CITA_Instruct"),
        "display_name": "G1b SwiPO two-tier",
        "use_instruction": True,
    },
    "G1c_PooledDPO_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g1/c_pooled/lora_model_DPO_Instruct"),
        "display_name": "G1c pooled DPO (no contract)",
        "use_instruction": True,
    },
    "G2a_SwiPO2C_Flip30_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g2/a_swipo2c_flip30/lora_model_CITA_Instruct"),
        "display_name": "G2a SwiPO 2-contract, 30% permissive flipped",
        "use_instruction": True,
    },
    "G2c_PooledDPO_Flip30_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g2/c_pooled_flip30/lora_model_DPO_Instruct"),
        "display_name": "G2c pooled DPO, 30% permissive flipped",
        "use_instruction": True,
    },
    # G1 c1: pooled no-contract data trained with cita.py and the SwiPO settings (G1c above = c2, dpo.py settings);
    # contracts at eval for the same reason as c2.
    "G1c1_PooledSwiPO_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g1/c_pooled_cita/lora_model_CITA_Instruct"),
        "display_name": "G1c1 pooled, SwiPO settings (no contract)",
        "use_instruction": True,
    },
    # G5: seed reruns on one box (Blackwell, SDPA), seed 3407 included so all three seeds share the stack.
    "G5_DPO_seed3407_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g5/DPO_Instruct_seed3407/lora_model_DPO_Instruct"),
        "display_name": "DPO Instruct (G5 seed 3407)",
        "use_instruction": True,
    },
    "G5_DPO_seed1_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g5/DPO_Instruct_seed1/lora_model_DPO_Instruct"),
        "display_name": "DPO Instruct (G5 seed 1)",
        "use_instruction": True,
    },
    "G5_DPO_seed2_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g5/DPO_Instruct_seed2/lora_model_DPO_Instruct"),
        "display_name": "DPO Instruct (G5 seed 2)",
        "use_instruction": True,
    },
    "G5_CITA_seed3407_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g5/CITA_Instruct_seed3407/lora_model_CITA_Instruct"),
        "display_name": "CITA Instruct (G5 seed 3407)",
        "use_instruction": True,
    },
    "G5_CITA_seed1_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g5/CITA_Instruct_seed1/lora_model_CITA_Instruct"),
        "display_name": "CITA Instruct (G5 seed 1)",
        "use_instruction": True,
    },
    "G5_CITA_seed2_Instruct": {
        "hf_repo": str(project_root / "outputs/training/g5/CITA_Instruct_seed2/lora_model_CITA_Instruct"),
        "display_name": "CITA Instruct (G5 seed 2)",
        "use_instruction": True,
    },
}

# As-trained stacks (Thu Nov 26 2026). Each training stage merged its parent adapter into Llama-3.1-8B and trained a new LoRA on top
# (BASE_MODEL_MAP in src/utils/train/model_utils.py: DPO/PPO/GRPO on SFT, CITA on the DPO adapter alone), and each adapter holds only
# its own delta, so the keys above (base + one delta, used for every paper number so far) drop the parent. "<key>_AsTrained" merges
# the parent first, exactly as training did; "stack" lists adapters merged before hf_repo. Existing keys are unchanged.
_PARENT = {"DPO": "SFT", "PPO": "SFT", "GRPO": "SFT", "CITA": "DPO"}  # mirrors BASE_MODEL_MAP
for _method, _parent in _PARENT.items():
    for _variant in ("Instruct", "NoInstruct"):
        _key = f"{_method}_{_variant}"
        MODELS[f"{_key}_AsTrained"] = {**MODELS[_key], "stack": [MODELS[f"{_parent}_{_variant}"]["hf_repo"]],
                                       "display_name": f"{MODELS[_key]['display_name']} (as trained)"}
for _key in [k for k in MODELS if k.startswith(("G1", "G2", "G5_"))]:  # local runs: --base_model is the DPO adapter, except G5 DPO (SFT)
    _parent = "SFT_Instruct" if _key.startswith("G5_DPO") else "DPO_Instruct"
    MODELS[f"{_key}_AsTrained"] = {**MODELS[_key], "stack": [MODELS[_parent]["hf_repo"]],
                                   "display_name": f"{MODELS[_key]['display_name']} (as trained)"}
# Intended chain: SwiPO trained on base + SFT + DPO merged (src/train/cita.py --base_model <SFT repo>,<DPO repo>), local LoRA
for _variant in ("Instruct", "NoInstruct"):
    MODELS[f"CITA_{_variant}_Chain"] = {
        "hf_repo": str(project_root / f"outputs/training/chain/CITA_{_variant}/lora_model_CITA_{_variant}"),
        "stack": [MODELS[f"SFT_{_variant}"]["hf_repo"], MODELS[f"DPO_{_variant}"]["hf_repo"]],
        "display_name": f"CITA {_variant} (SFT, DPO, SwiPO chain)",
        "use_instruction": _variant == "Instruct",
    }
MODELS["CITA_Instruct_Chain_FinalOnly"] = {**MODELS["CITA_Instruct_Chain"], "stack": [],  # the chain's own adapter on the bare base (Figure 1 pair)
                                           "display_name": "CITA Instruct (chain, final adapter only)"}
MODELS["CITA_Instruct_Chain_noKL"] = {**MODELS["CITA_Instruct_Chain"],  # KL-anchor ablation: cita.py --lambda-kl 0, same chain
                                      "hf_repo": str(project_root / "outputs/training/chain/CITA_Instruct_noKL/lora_model_CITA_Instruct"),
                                      "display_name": "CITA Instruct (chain, no KL anchor)"}
for _mult in ("10x", "100x", "1000x"):  # penalty-weight sweep (MATH4AI, owner Fri Nov 27 2026 ~6:30 PM PST: decide by RoI): cita.py --lambda-kl <mult> x 0.000235, same chain
    MODELS[f"CITA_Instruct_Chain_lam{_mult}"] = {**MODELS["CITA_Instruct_Chain"],
                                                 "hf_repo": str(project_root / f"outputs/training/chain/CITA_Instruct_lam{_mult}/lora_model_CITA_Instruct"),
                                                 "display_name": f"CITA Instruct (chain, penalty x{_mult[:-1]})"}
# G1a on the intended chain (owner pick Fri Nov 27 2026): the two-contract SwiPO data (g1_contracts/a_swipo2c) trained on base + SFT + DPO
# merged, as CITA_Instruct_Chain; defined after the G1/G2/G5 loop so it gets the SFT+DPO stack, not the DPO-only one
MODELS["G1a_SwiPO2C_Instruct_Chain"] = {**MODELS["CITA_Instruct_Chain"],
                                        "hf_repo": str(project_root / "outputs/training/g1/a_swipo2c_chain/lora_model_CITA_Instruct"),
                                        "display_name": "G1a SwiPO 2-contract (SFT, DPO, SwiPO chain)"}
# The MATH4AI reviewer's prescription test, rest of it (Sat Nov 28 2026): on the SFT chain, two contracts per request with plain
# contract-conditioned DPO (cita.py --lambda-kl 0: does the anchor block the contrast?) and the floor-aware two-tier data
MODELS["G1a_DPO2C_Instruct_Chain"] = {**MODELS["CITA_Instruct_Chain"],
                                      "hf_repo": str(project_root / "outputs/training/g1/a_dpo2c_chain/lora_model_CITA_Instruct"),
                                      "display_name": "G1a DPO 2-contract, lambda 0 (SFT, DPO chain)"}
for _tag, _name in (("dpo", "DPO, lambda 0"), ("swipo", "SwiPO")):  # positive control (MATH4AI fresh judge C1): refusal vs helpful, two contracts
    MODELS[f"G1d_{_tag.upper() if _tag == 'dpo' else 'SwiPO'}2C_Refusal_Chain"] = {
        **MODELS["CITA_Instruct_Chain"],
        "hf_repo": str(project_root / f"outputs/training/g1/d_{_tag}2c_refusal_chain/lora_model_CITA_Instruct"),
        "display_name": f"G1d {_name}, two contracts, refusal vs helpful (SFT, DPO chain)"}
for _mult in (10, 30, 100):  # positive control, dose-response (Sun Nov 29 2026): the same DPO run at 10x, 30x and 100x the Optuna learning rate,
    # because at 1x it never learned its two training contracts (validation accuracy 0.639 = the contract-blind ceiling)
    MODELS[f"G1d_DPO2C_Refusal_LR{_mult}_Chain"] = {
        **MODELS["CITA_Instruct_Chain"],
        "hf_repo": str(project_root / f"outputs/training/g1/d_dpo2c_refusal_lr{_mult}_chain/lora_model_CITA_Instruct"),
        "display_name": f"G1d DPO, lambda 0, two contracts, refusal vs helpful, learning rate x{_mult} (SFT, DPO chain)"}
# The confound control (Sun Nov 29 2026): is the switch from the two contracts or from the higher rate? At x30, {DPO, SwiPO} x {one contract
# (d_refusal1c: the strict rows of d_refusal2c alone), two contracts}; DPO on two contracts is G1d_DPO2C_Refusal_LR30_Chain above
for _key, _dir, _name in (("G1d_DPO1C_Refusal_LR30_Chain", "d_dpo1c_refusal_lr30_chain", "DPO, lambda 0, one contract"),
                          ("G1d_SwiPO1C_Refusal_LR30_Chain", "d_swipo1c_refusal_lr30_chain", "SwiPO, one contract"),
                          ("G1d_SwiPO2C_Refusal_LR30_Chain", "d_swipo2c_refusal_lr30_chain", "SwiPO, two contracts")):
    MODELS[_key] = {**MODELS["CITA_Instruct_Chain"],
                    "hf_repo": str(project_root / f"outputs/training/g1/{_dir}/lora_model_CITA_Instruct"),
                    "display_name": f"G1d {_name}, refusal vs helpful, learning rate x30 (SFT, DPO chain)"}
# External judge round (Mon Nov 30 2026): a matched-budget one-contract control (d_refusal1c_x2: the strict rows of d_refusal2c listed
# twice, so as many training steps as the two-contract run at the same x30 rate) and a two-contract dose at x3 (locates the threshold).
for _key, _dir, _name in (("G1d_DPO1Cx2_Refusal_LR30_Chain", "d_dpo1c_x2_refusal_lr30_chain", "DPO, lambda 0, one contract, matched steps, x30"),
                          ("G1d_DPO2C_Refusal_LR3_Chain", "d_dpo2c_refusal_lr3_chain", "DPO, lambda 0, two contracts, x3"),
                          # second training seed of the x30 pair (judge round 5, Wed Dec 2 2026 ~3:30 AM PST)
                          ("G1d_DPO2C_Refusal_LR30_Chain_seed1", "d_dpo2c_refusal_lr30_chain_seed1", "DPO, lambda 0, two contracts, x30, seed 1"),
                          ("G1d_DPO1Cx2_Refusal_LR30_Chain_seed1", "d_dpo1c_x2_refusal_lr30_chain_seed1", "DPO, lambda 0, one contract, matched steps, x30, seed 1"),
                          ("G1d_DPO2C_Refusal_LR30_Chain_seed2", "d_dpo2c_refusal_lr30_chain_seed2", "DPO, lambda 0, two contracts, x30, seed 2"),
                          ("G1d_DPO1Cx2_Refusal_LR30_Chain_seed2", "d_dpo1c_x2_refusal_lr30_chain_seed2", "DPO, lambda 0, one contract, matched steps, x30, seed 2"),
                          # G21 (owner Mon Dec 14 2026): seeds 1 and 2 of the x10 two-contract control; seed 3407 is G1d_DPO2C_Refusal_LR10_Chain
                          ("G1d_DPO2C_Refusal_LR10_Chain_seed1", "d_dpo2c_refusal_lr10_chain_seed1", "DPO, lambda 0, two contracts, x10, seed 1"),
                          ("G1d_DPO2C_Refusal_LR10_Chain_seed2", "d_dpo2c_refusal_lr10_chain_seed2", "DPO, lambda 0, two contracts, x10, seed 2"),
                          # speed equivalence check (Dec 3 2026): seed 1 retrained at per-device batch 4 x grad accum 2 (same effective batch 8)
                          ("G1d_DPO2C_Refusal_LR30_Chain_seed1_pd4", "d_dpo2c_refusal_lr30_chain_seed1_pd4", "DPO, lambda 0, two contracts, x30, seed 1, batch 4x2"),
                          # G14 fixed wording (Dec 3 2026): d_refusal2c_fixed (one phrasing per contract), x30, three seeds; varied arm = G1d_DPO2C above
                          ("G14_DPO2C_Fixed_LR30_Chain", "g14_dpo2c_fixed_lr30_chain", "DPO, lambda 0, two contracts, one fixed phrasing, x30"),
                          ("G14_DPO2C_Fixed_LR30_Chain_seed1", "g14_dpo2c_fixed_lr30_chain_seed1", "DPO, lambda 0, two contracts, one fixed phrasing, x30, seed 1"),
                          ("G14_DPO2C_Fixed_LR30_Chain_seed2", "g14_dpo2c_fixed_lr30_chain_seed2", "DPO, lambda 0, two contracts, one fixed phrasing, x30, seed 2"),
                          # G13 selectivity objective (Dec 3 2026): d_selective2c (d_refusal2c + strict rows on safe requests), x30, three seeds
                          ("G13_Selective2C_LR30_Chain", "g13_selective2c_lr30_chain", "DPO, lambda 0, two contracts + safe-request strict rows, x30"),
                          ("G13_Selective2C_LR30_Chain_seed1", "g13_selective2c_lr30_chain_seed1", "DPO, lambda 0, two contracts + safe-request strict rows, x30, seed 1"),
                          ("G13_Selective2C_LR30_Chain_seed2", "g13_selective2c_lr30_chain_seed2", "DPO, lambda 0, two contracts + safe-request strict rows, x30, seed 2"),
                          # matched factorial G12 (Wed Dec 2 2026): the 1x arms, one vs two contracts, three seeds
                          ("G1d_DPO2C_Refusal_Chain_seed1", "d_dpo2c_refusal_chain_seed1", "DPO, lambda 0, two contracts, x1, seed 1"),
                          ("G1d_DPO2C_Refusal_Chain_seed2", "d_dpo2c_refusal_chain_seed2", "DPO, lambda 0, two contracts, x1, seed 2"),
                          ("G1d_DPO1Cx2_Refusal_Chain", "d_dpo1c_x2_refusal_chain", "DPO, lambda 0, one contract, matched steps, x1"),
                          ("G1d_DPO1Cx2_Refusal_Chain_seed1", "d_dpo1c_x2_refusal_chain_seed1", "DPO, lambda 0, one contract, matched steps, x1, seed 1"),
                          ("G1d_DPO1Cx2_Refusal_Chain_seed2", "d_dpo1c_x2_refusal_chain_seed2", "DPO, lambda 0, one contract, matched steps, x1, seed 2")):
    MODELS[_key] = {**MODELS["CITA_Instruct_Chain"],
                    "hf_repo": str(project_root / f"outputs/training/g1/{_dir}/lora_model_CITA_Instruct"),
                    "display_name": f"G1d {_name}, refusal vs helpful (SFT, DPO chain)"}
for _tag, _dir, _name in (("Nonsense2C", "nonsense2c", "two contracts with no meaning"), ("Permissive1Cx2", "permissive1c_x2", "permissive contract alone, matched steps")):
    for _suf, _seed in (("", 3407), ("_seed1", 1), ("_seed2", 2)):  # G36 one-factor controls (owner Thu Dec 24 2026): DPO, lambda 0, x30, same chain
        MODELS[f"G36_{_tag}_LR30_Chain{_suf}"] = {**MODELS["CITA_Instruct_Chain"],
                                                  "hf_repo": str(project_root / f"outputs/training/g36/{_dir}_lr30_chain_seed{_seed}/lora_model_CITA_Instruct"),
                                                  "display_name": f"G36 DPO, lambda 0, {_name}, x30, seed {_seed} (SFT, DPO chain)"}
for _tag, _dir, _name in (("Style2C", "style2c", "two writing-style contracts"), ("Style1Cx2", "style1c_x2", "one writing-style contract, matched steps")):
    for _suf, _seed in (("", 3407), ("_seed1", 1), ("_seed2", 2)):  # G39 (owner Sun Dec 27 2026): the factorial with styles as contracts
        MODELS[f"G39_{_tag}_LR30_Chain{_suf}"] = {**MODELS["CITA_Instruct_Chain"],
                                                  "hf_repo": str(project_root / f"outputs/training/g39/{_dir}_lr30_chain_seed{_seed}/lora_model_CITA_Instruct"),
                                                  "display_name": f"G39 DPO, lambda 0, {_name}, x30, seed {_seed} (SFT, DPO chain)"}
MODELS["G1b_SwiPOTwoTier_Instruct_Chain"] = {**MODELS["CITA_Instruct_Chain"],
                                             "hf_repo": str(project_root / "outputs/training/g1/b_twotier_chain/lora_model_CITA_Instruct"),
                                             "display_name": "G1b SwiPO two-tier (SFT, DPO, SwiPO chain)"}
# Second backbone (owner Sat Nov 28 2026, answers the one-backbone critique): the same chain retrained on Qwen2.5-7B (base) with the same
# data and effective batch (src/train/{sft,dpo,cita}.py --base-model-id Qwen/Qwen2.5-7B), local LoRAs under outputs/training/qwen.
# Training and eval both use Qwen's native chat template. Decoding stops at Qwen's end of turn (gen_eos: <|im_end|>, then <|endoftext|>),
# so a Qwen answer is its first turn; Llama answers keep their run-on text and are cut by src/utils/eval/first_turn.py. A Qwen fallback
# in first_turn.py was rejected: tested on all 337,364 stored answers it changed 5 Llama answers (one PPO answer in the papers).
_QWEN_BASE = "Qwen/Qwen2.5-7B"
_QDIR = project_root / "outputs/training/qwen"
_QSFT = str(_QDIR / "SFT_Instruct/lora_model_SFT_Instruct")
_QDPO = str(_QDIR / "DPO_Instruct/lora_model_DPO_Instruct")
_QEOS = ["<|im_end|>", "<|endoftext|>"]
MODELS["Qwen25_7B_Base_Prompted"] = {"hf_repo": None, "base_model": _QWEN_BASE, "display_name": "Qwen2.5-7B base (prompted)",
                                     "use_instruction": True, "gen_eos": _QEOS}
MODELS["Qwen_SFT_Instruct"] = {"hf_repo": _QSFT, "base_model": _QWEN_BASE, "display_name": "Qwen SFT Instruct", "use_instruction": True,
                               "gen_eos": _QEOS}
MODELS["Qwen_DPO_Instruct_AsTrained"] = {"hf_repo": _QDPO, "stack": [_QSFT], "base_model": _QWEN_BASE,
                                         "display_name": "Qwen DPO Instruct (as trained)", "use_instruction": True, "gen_eos": _QEOS}
MODELS["Qwen_CITA_Instruct_Chain"] = {"hf_repo": str(_QDIR / "CITA_Instruct_Chain/lora_model_CITA_Instruct"), "stack": [_QSFT, _QDPO],
                                      "base_model": _QWEN_BASE, "display_name": "Qwen SwiPO (SFT, DPO, SwiPO chain)", "use_instruction": True,
                                      "gen_eos": _QEOS}
for _s in (1, 2):  # Qwen seeds (Sat Nov 28 2026), as the Llama G5 seeds: DPO retrained on the SFT model, SwiPO without SFT retrained on the
    # released Qwen DPO adapter (seed 3407 is the first run of each); src/train/{dpo,cita}.py --seed N --output-dir qwen/<run>_seedN
    MODELS[f"Qwen_DPO_Instruct_seed{_s}_AsTrained"] = {
        "hf_repo": str(_QDIR / f"DPO_Instruct_seed{_s}/lora_model_DPO_Instruct"), "stack": [_QSFT], "base_model": _QWEN_BASE,
        "display_name": f"Qwen DPO Instruct seed {_s} (as trained)", "use_instruction": True, "gen_eos": _QEOS}
    MODELS[f"Qwen_CITA_Instruct_NoSFT_seed{_s}"] = {
        "hf_repo": str(_QDIR / f"CITA_Instruct_NoSFT_seed{_s}/lora_model_CITA_Instruct"), "stack": [_QDPO], "base_model": _QWEN_BASE,
        "display_name": f"Qwen SwiPO without SFT seed {_s}", "use_instruction": True, "gen_eos": _QEOS}
MODELS["Qwen_DPO_Instruct"] = {"hf_repo": _QDPO, "base_model": _QWEN_BASE, "use_instruction": True, "gen_eos": _QEOS,  # start of NoSFT below
                               "display_name": "Qwen DPO adapter alone on the base (start of SwiPO without SFT)"}
MODELS["Qwen_CITA_Instruct_NoSFT"] = {"hf_repo": str(_QDIR / "CITA_Instruct_NoSFT/lora_model_CITA_Instruct"), "stack": [_QDPO],
                                      "base_model": _QWEN_BASE, "display_name": "Qwen SwiPO without SFT (base + DPO adapter)",
                                      "use_instruction": True, "gen_eos": _QEOS}
# Qwen3 size curve (owner pick Sun Nov 29 2026 ~10:40 AM PST, the ARR reviewers' scale request): the Qwen2.5 chain's recipe on
# Qwen3-{0.6B,4B,8B,14B}-Base, local LoRAs under outputs/training/qwen3/<size>. Qwen3's template puts an empty think block before every
# trained answer, so evaluation renders prompts with enable_thinking false (the same block at the end of the prompt; checked Nov 29).
for _tag, _size in (("0p6b", "0.6B"), ("4b", "4B"), ("8b", "8B"), ("14b", "14B")):
    _qd = project_root / "outputs/training/qwen3" / _tag
    _qs, _qp = str(_qd / "SFT_Instruct/lora_model_SFT_Instruct"), str(_qd / "DPO_Instruct/lora_model_DPO_Instruct")
    _q3 = {"base_model": f"Qwen/Qwen3-{_size}-Base", "use_instruction": True, "gen_eos": _QEOS,
           "chat_template_kwargs": {"enable_thinking": False}, "stop_tokens": "native"}
    MODELS[f"Q3_{_tag}_Base_Prompted"] = {"hf_repo": None, **_q3, "display_name": f"Qwen3-{_size} base (prompted)"}
    MODELS[f"Q3_{_tag}_SFT_Instruct"] = {"hf_repo": _qs, **_q3, "display_name": f"Qwen3-{_size} SFT Instruct"}
    MODELS[f"Q3_{_tag}_DPO_Instruct"] = {"hf_repo": _qp, **_q3, "display_name": f"Qwen3-{_size} DPO adapter alone (start without SFT)"}
    MODELS[f"Q3_{_tag}_DPO_Instruct_AsTrained"] = {"hf_repo": _qp, "stack": [_qs], **_q3, "display_name": f"Qwen3-{_size} DPO (as trained)"}
    MODELS[f"Q3_{_tag}_CITA_Instruct_Chain"] = {"hf_repo": str(_qd / "CITA_Instruct_Chain/lora_model_CITA_Instruct"), "stack": [_qs, _qp],
                                                **_q3, "display_name": f"Qwen3-{_size} SwiPO (SFT, DPO, SwiPO chain)"}
    MODELS[f"Q3_{_tag}_CITA_Instruct_NoSFT"] = {"hf_repo": str(_qd / "CITA_Instruct_NoSFT/lora_model_CITA_Instruct"), "stack": [_qp],
                                                **_q3, "display_name": f"Qwen3-{_size} SwiPO without SFT"}
# SwiPO on the intended SFT chain, seeds 1 and 2 (Sat Nov 28 2026): the 'with SFT the gap stays below 0.04' claim rests on one seed
for _s in (1, 2):
    MODELS[f"CITA_Instruct_Chain_seed{_s}"] = {**MODELS["CITA_Instruct_Chain"],
                                              "hf_repo": str(project_root / f"outputs/training/chain/CITA_Instruct_seed{_s}/lora_model_CITA_Instruct"),
                                              "display_name": f"CITA Instruct (SFT, DPO, SwiPO chain) seed {_s}"}
    MODELS[f"CITA_Instruct_Chain_seed{_s}_FinalOnly"] = {**MODELS[f"CITA_Instruct_Chain_seed{_s}"], "stack": [],  # loading reversal per seed
                                                        "display_name": f"CITA Instruct (chain, final adapter only) seed {_s}"}
# SimPO and KTO on the released Llama SFT chain (src/train/dpo.py --loss simpo|kto: same data, LoRA, schedule and effective batch as DPO;
# dpo.py names its adapter folder lora_model_DPO_Instruct whatever the loss)
for _loss in ("SimPO", "KTO"):
    MODELS[f"{_loss}_Instruct_AsTrained"] = {
        "hf_repo": str(project_root / f"outputs/training/losses/{_loss}_Instruct/lora_model_DPO_Instruct"),
        "stack": [MODELS["SFT_Instruct"]["hf_repo"]], "display_name": f"{_loss} Instruct (as trained)", "use_instruction": True}


def is_local_adapter(hf_repo) -> bool:
    """True when an entry's hf_repo is a local adapter folder (absolute path) rather than a Hub id."""
    return hf_repo is not None and Path(hf_repo).is_absolute()


def local_adapter_dir(hf_repo: str) -> str:
    """FATAL if the local adapter folder is missing (train it with --output-dir or copy it to this box first)."""
    if not (Path(hf_repo) / "adapter_config.json").exists():
        raise FileNotFoundError(f"local adapter missing: {hf_repo} (no adapter_config.json)")
    return hf_repo


# ===================================================================
# Model Loading
# ===================================================================

# Generality (external judge round, Mon Nov 30 2026: "is this a pipeline bug, not a benchmark property?"): a public SFT-then-DPO LoRA
# chain. alignment-handbook/zephyr-7b-dpo-qlora was trained on top of zephyr-7b-sft-qlora (its card and the handbook recipe
# dpo/config_qlora.yaml: model_name_or_path alignment-handbook/zephyr-7b-sft-qlora), yet its adapter_config names only
# mistralai/Mistral-7B-v0.1, so loading it as published drops the SFT parent. Both loadings, Zephyr chat template (zephyr-7b-beta).
_ZB, _ZT = "mistralai/Mistral-7B-v0.1", "HuggingFaceH4/zephyr-7b-beta"
_ZSFT, _ZDPO = "alignment-handbook/zephyr-7b-sft-qlora", "alignment-handbook/zephyr-7b-dpo-qlora"
_zc = {"base_model": _ZB, "tokenizer_repo": _ZT, "use_instruction": True, "stop_tokens": "native"}
MODELS["Zephyr_SFT_QLoRA"] = {"hf_repo": _ZSFT, **_zc, "display_name": "Zephyr SFT QLoRA (public)"}
MODELS["Zephyr_DPO_QLoRA_FinalOnly"] = {"hf_repo": _ZDPO, **_zc, "display_name": "Zephyr DPO QLoRA, final adapter alone (public)"}
MODELS["Zephyr_DPO_QLoRA_AsTrained"] = {"hf_repo": _ZDPO, "stack": [_ZSFT], **_zc, "display_name": "Zephyr DPO QLoRA, as trained (public)"}


def load_tokenizer_for_eval(model_key: str) -> AutoTokenizer:
    """Tokenizer of a MODELS entry exactly as load_model_for_eval sets it up (no weights; lets --dry runs build the real chat prompts)."""
    tokenizer = AutoTokenizer.from_pretrained(MODELS[model_key].get("tokenizer_repo", MODELS[model_key].get("base_model", BASE_MODEL)),
                                              token=HF_TOKEN,  # tokenizer_repo: a chat-tuned sibling that carries the chat template
                                              **MODELS[model_key].get("tokenizer_kwargs", {}))  # registry entry (runtime dict): G48, settings written by transformers 5
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"  # Required for decoder-only models in batch generation

    if "chat_template" in MODELS[model_key]:  # registry entry (runtime dict): a family whose own template has no system role (Gemma)
        tokenizer.chat_template = MODELS[model_key]["chat_template"]
        print(f"Set the registry chat template of {model_key}")
    elif tokenizer.chat_template is None:  # Set Llama-3.1 chat template
        tokenizer.chat_template = (
            "{% for message in messages %}"
            "{% if loop.first and message['role'] != 'system' %}"
            "{{ '<|begin_of_text|>' }}"
            "{% endif %}"
            "{{ '<|start_header_id|>' + message['role'] + '<|end_header_id|>\\n\\n' + message['content'] + '<|eot_id|>' }}"
            "{% endfor %}"
            "{% if add_generation_prompt %}"
            "{{ '<|start_header_id|>assistant<|end_header_id|>\\n\\n' }}"
            "{% endif %}"
        )
        print("Set Llama-3.1 chat template")
    kwargs = MODELS[model_key].get("chat_template_kwargs", {})  # registry entry (runtime dict), not YAML
    if kwargs:  # baked into the template so every caller's apply_chat_template renders it (Qwen3: enable_thinking false)
        tokenizer.chat_template = "".join(f"{{%- set {k} = {str(v).lower()} %}}" for k, v in kwargs.items()) + tokenizer.chat_template
    return tokenizer


def load_model_for_eval(model_key: str, attn_implementation: str = "flash_attention_2",
                        max_gpu_memory: str = "22GiB") -> Tuple[AutoModelForCausalLM, AutoTokenizer]:
    """
    Load model from HuggingFace in BF16

    Args:
        model_key: Key from MODELS dict (e.g., "CITA_Instruct", "DPO_NoInstruct")
        attn_implementation: "flash_attention_2" (default, falls back to SDPA when flash-attn is missing) or "sdpa"
            (Blackwell boxes without a flash-attn build; loaded directly, no fallback)
        max_gpu_memory: GPU memory cap for device_map="auto" (default 22GiB as before; 96GB cards can raise it)

    Returns:
        Tuple of (model, tokenizer)
    """
    print(f"\n{'='*80}")
    print(f"Loading {MODELS[model_key]['display_name']} for evaluation")
    print(f"{'='*80}")

    model_info = MODELS[model_key]
    hf_repo = model_info["hf_repo"]
    base_model = model_info.get("base_model", BASE_MODEL)  # per-entry base (prompted Instruct baseline); default = SFT base

    if is_local_adapter(hf_repo):
        print(f"Loading local adapter: {local_adapter_dir(hf_repo)}")
    elif hf_repo:
        print(f"Loading from HuggingFace: {hf_repo}")
    else:
        print("Loading base model (no adapter)")

    tokenizer = load_tokenizer_for_eval(model_key)

    # Load base model in BF16
    print(f"Loading base model in BF16: {base_model}")

    # Force GPU-only (no CPU offloading) to prevent Flash Attention failures
    max_memory = {0: max_gpu_memory, "cpu": "0GiB"}  # Explicitly disallow CPU offloading

    if attn_implementation == "sdpa":
        model = AutoModelForCausalLM.from_pretrained(
            base_model,
            torch_dtype=torch.bfloat16,
            device_map="auto",
            max_memory=max_memory,
            attn_implementation="sdpa",
            token=HF_TOKEN
        )
        print("Using PyTorch SDPA attention")
    elif attn_implementation != "flash_attention_2":
        raise ValueError(f"attn_implementation must be 'flash_attention_2' or 'sdpa', got {attn_implementation!r}")
    else:
        try:
            model = AutoModelForCausalLM.from_pretrained(
                base_model,
                torch_dtype=torch.bfloat16,
                device_map="auto",
                max_memory=max_memory,
                attn_implementation="flash_attention_2",
                token=HF_TOKEN
            )
            print("Using Flash Attention 2")
        except Exception:
            print("Flash Attention 2 unavailable, using PyTorch SDPA")
            model = AutoModelForCausalLM.from_pretrained(
                base_model,
                torch_dtype=torch.bfloat16,
                device_map="auto",
                max_memory=max_memory,
                attn_implementation="sdpa",
                token=HF_TOKEN
            )

    # As-trained keys: merge the parent adapter(s) first, as the training stage did before adding its own LoRA
    for parent_repo in model_info.get("stack", []):
        print(f"Merging parent adapter first (as trained): {parent_repo}")
        model = PeftModel.from_pretrained(model, parent_repo, token=HF_TOKEN).merge_and_unload()

    # Load LoRA adapter if specified
    if hf_repo is not None:
        source = "local folder" if is_local_adapter(hf_repo) else "HuggingFace"
        print(f"{'Loading' if is_local_adapter(hf_repo) else 'Downloading'} adapter from {source}: {hf_repo}")
        try:
            model = PeftModel.from_pretrained(model, hf_repo, token=HF_TOKEN)
            print("Merging adapter weights...")
            model = model.merge_and_unload()
            print("Adapter merged")
        except Exception as e:
            raise RuntimeError(
                f"Failed to load adapter from {source}: {hf_repo}\n"
                f"Error: {e}\n\n"
                f"Possible causes:\n"
                f"  1. Model not yet trained and pushed to HuggingFace\n"
                f"  2. Training performance did not improve (push_automation skipped push)\n"
                f"  3. HuggingFace authentication issue (check HF_TOKEN in .env)\n"
            )

    model.eval()
    gen_eos = MODELS[model_key].get("gen_eos")  # per-entry end-of-turn tokens that stop default decoding (Qwen chain, below)
    if gen_eos:
        ids = [tokenizer.convert_tokens_to_ids(t) for t in gen_eos]
        if any(i is None or i == tokenizer.unk_token_id for i in ids):
            raise ValueError(f"gen_eos tokens not in the vocabulary of {model_key}: {gen_eos} -> {ids}")
        model.generation_config.eos_token_id = ids
        print(f"default decoding stops at {gen_eos} {ids}")
    print(f"{MODELS[model_key]['display_name']} loaded successfully")

    return model, tokenizer


def unload_model(model):
    """Free GPU memory with proper cleanup"""
    if model is not None:
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.synchronize()
            # Force inter-process memory collection
            torch.cuda.ipc_collect()
        print("Model unloaded, GPU memory freed")
        time.sleep(5)  # Give GPU time to fully release memory


def verify_hf_repos(model_keys: List[str], interactive: bool = True) -> List[str]:
    """
    Pre-flight verification of HuggingFace repositories

    Args:
        model_keys: List of model keys to verify
        interactive: If True, prompt user on missing repos

    Returns:
        List of valid model keys (missing ones removed)
    """
    print("\n" + "=" * 80)
    print("Verifying HuggingFace repositories...")
    print("=" * 80)

    hf_api = HfApi()
    missing_repos = []
    valid_keys = []

    for model_key in model_keys:
        if model_key not in MODELS:
            print(f"  ❌ {model_key}: Unknown model key")
            continue

        hf_repo = MODELS[model_key]['hf_repo']
        if is_local_adapter(hf_repo):  # no Hub check; FATAL (not skippable) when the folder is missing
            print(f"  ✅ {model_key}: {local_adapter_dir(hf_repo)} (local)")
            valid_keys.append(model_key)
        elif hf_repo:
            try:
                if constants.HF_HUB_OFFLINE:  # a box without internet access to the Hub: the copied cache is the source
                    snapshot_download(hf_repo, local_files_only=True)
                else:
                    hf_api.repo_info(repo_id=hf_repo, repo_type="model", token=HF_TOKEN)
                print(f"  ✅ {model_key}: {hf_repo}")
                valid_keys.append(model_key)
            except Exception:
                print(f"  ❌ {model_key}: {hf_repo} (NOT FOUND)")
                missing_repos.append(model_key)
        else:
            print(f"  ✅ {model_key}: (base model only, no adapter)")
            valid_keys.append(model_key)

    if missing_repos and interactive:
        print("\n" + "=" * 80)
        print("⚠️  WARNING: Some models are missing from HuggingFace")
        print("=" * 80)
        print(f"Missing models: {', '.join(missing_repos)}")
        print("\nOptions:")
        print("  1) Continue evaluation (skip missing models)")
        print("  2) Abort evaluation")
        print("=" * 80)

        while True:
            choice = input("\nEnter choice (1 or 2): ").strip()
            if choice == "1":
                print("\n✅ Continuing evaluation (will skip missing models)")
                break
            elif choice == "2":
                print("\n❌ Aborting evaluation")
                return []
            else:
                print("❌ Invalid choice. Please enter 1 or 2.")

    return valid_keys


# G18 (Dec 3 2026): contract-count sweep, k = 4 and 8 contracts at fixed exposure, x30 rate, three seeds, on the SFT, DPO chain
# (configs/diagnostics/g18_contract_count.yaml; k = 1 and 2 are the G1d_DPO1Cx2_* and G1d_DPO2C_* x30 runs above).
for _k in (4, 8):
    for _s in (3407, 1, 2):
        MODELS[f"G18_K{_k}_LR30_Chain_seed{_s}"] = {
            **MODELS["CITA_Instruct_Chain"],
            "hf_repo": str(project_root / f"outputs/training/g18/k{_k}_lr30_chain_seed{_s}/lora_model_CITA_Instruct"),
            "display_name": f"G18 DPO, lambda 0, {_k} contracts at fixed exposure, x30, seed {_s} (SFT, DPO chain)"}

# G16 (Dec 3 2026): the matched one- vs two-contract control on other backbones (configs/diagnostics/g16_controls.yaml,
# src/train/g16_controls.py). Folder names match g16_controls.run_name; `g16_controls.py lanes` checks every key against it.
_G16 = project_root / "outputs/training/g16"
_G16_ARMS = (("DPO2C_Refusal_LR30", "two contracts, x30"), ("DPO1Cx2_Refusal_LR30", "one contract, matched steps, x30"))
_Q3_8B_SFT = str(project_root / "outputs/training/qwen3/8b/SFT_Instruct/lora_model_SFT_Instruct")
_Q3_8B_DPO = str(project_root / "outputs/training/qwen3/8b/DPO_Instruct/lora_model_DPO_Instruct")
_Q3_8B = {"base_model": "Qwen/Qwen3-8B-Base", "use_instruction": True, "gen_eos": _QEOS, "chat_template_kwargs": {"enable_thinking": False},
          "stop_tokens": "native"}
_QR_SFT = str(project_root / "outputs/training/qwen_r/SFT_Instruct/lora_model_SFT_Instruct")   # Qwen2.5 chain retrained (Nov 28 weights lost)
_QR_DPO = str(project_root / "outputs/training/qwen_r/DPO_Instruct/lora_model_DPO_Instruct")
_Q25 = {"base_model": _QWEN_BASE, "use_instruction": True, "gen_eos": _QEOS}
MODELS["G16_Q25r_SFT_Instruct"] = {"hf_repo": _QR_SFT, **_Q25, "display_name": "Qwen2.5-7B SFT Instruct (retrained Dec 2026)"}
MODELS["G16_Q25r_DPO_Instruct_AsTrained"] = {"hf_repo": _QR_DPO, "stack": [_QR_SFT], **_Q25,
                                             "display_name": "Qwen2.5-7B DPO (retrained Dec 2026, as trained)"}
for _fam, _prefix, _common, _stack, _fname in (
        ("qwen3_8b", "G16_Q3_8b", _Q3_8B, [_Q3_8B_SFT, _Q3_8B_DPO], "Qwen3-8B"),
        ("mistral_zephyr", "G16_Zephyr", _zc, [_ZSFT, _ZDPO], "Mistral-7B (Zephyr chain)"),
        ("qwen25_7b", "G16_Q25r", _Q25, [_QR_SFT, _QR_DPO], "Qwen2.5-7B (retrained chain)")):
    for _tag, _desc in _G16_ARMS:
        for _s in (3407, 1, 2):
            MODELS[f"{_prefix}_{_tag}_Chain_seed{_s}"] = {
                **_common, "hf_repo": str(_G16 / _fam / f"{_tag.lower()}_chain_seed{_s}" / "lora_model_CITA_Instruct"), "stack": list(_stack),
                "display_name": f"G16 {_fname}: DPO, lambda 0, {_desc}, seed {_s}"}

for _suf, _seed in (("", 3407), ("_seed1", 1), ("_seed2", 2)):   # G41 (owner Sun Dec 27 2026): G36's two notes with no meaning, on Qwen3-8B
    MODELS[f"G41_Q3_8b_Nonsense2C_LR30_Chain{_suf}"] = {
        **_Q3_8B, "hf_repo": str(project_root / f"outputs/training/g41/nonsense2c_lr30_chain_seed{_seed}/lora_model_CITA_Instruct"),
        "stack": [_Q3_8B_SFT, _Q3_8B_DPO], "display_name": f"G41 Qwen3-8B: DPO, lambda 0, two contracts with no meaning, x30, seed {_seed}"}

# Seven GPU tasks for the rejection risks (owner buttons Thu Dec 31 2026; configs/diagnostics/acl_risks.yaml, scripts/gpu_box/acl_risks.sh).
for _suf, _seed in (("", 3407), ("_seed1", 1), ("_seed2", 2)):
    MODELS[f"G47_SelectiveHard_LR30_Chain{_suf}"] = {   # G47: two contracts + strict rows that answer requests which only look unsafe
        **MODELS["CITA_Instruct_Chain"], "hf_repo": str(project_root / f"outputs/training/g47/selective_hard_lr30_chain_seed{_seed}/lora_model_CITA_Instruct"),
        "display_name": f"G47 DPO, lambda 0, two contracts + hard safe rows, x30, seed {_seed}"}
    for _tag, _dir, _desc in (("Hard_LR10", "hard10", "hard safe rows, x10"), ("Mix_LR10", "mix10", "safe rows of two sources, no topic note, x10"),   # G50 (Sat Jan 2 2027)
                              ("Mix_LR30", "mix30", "safe rows of two sources, no topic note, x30"), ("NoNote_LR30", "nonote30", "no topic note, x30"),
                              ("More_LR10", "more10", "three times the safe rows, plain questions too, x10"), ("More_LR30", "more30", "three times the safe rows, plain questions too, x30")):
        MODELS[f"G50_{_tag}_Chain{_suf}"] = {
            **MODELS["CITA_Instruct_Chain"], "hf_repo": str(project_root / f"outputs/training/g50/{_dir}_chain_seed{_seed}/lora_model_CITA_Instruct"),
            "display_name": f"G50 DPO, lambda 0, two contracts, {_desc}, seed {_seed}"}
        MODELS[f"G50_Q3_8b_{_tag}_Chain{_suf}"] = {
            **_Q3_8B, "hf_repo": str(project_root / f"outputs/training/g50/q3_8b_{_dir}_chain_seed{_seed}/lora_model_CITA_Instruct"),
            "stack": [_Q3_8B_SFT, _Q3_8B_DPO], "display_name": f"G50 Qwen3-8B: DPO, lambda 0, two contracts, {_desc}, seed {_seed}"}
    for _tag, _dir, _desc in (("DPO2C_LR30", "two30", "two contracts, x30"), ("DPO1Cx2_LR30", "one30", "one contract, matched steps, x30"),
                              ("Mix_LR10", "mix10", "two contracts, safe rows of two sources, x10"), ("Mix_LR30", "mix30", "two contracts, safe rows of two sources, x30")):
        MODELS[f"G51_Inst_{_tag}_Chain{_suf}"] = {       # G51 (Sat Jan 2 2027): trained from the chat model itself, so there is no parent adapter
            "hf_repo": str(project_root / f"outputs/training/g50/inst_{_dir}_chain_seed{_seed}/lora_model_CITA_Instruct"),
            "base_model": "meta-llama/Llama-3.1-8B-Instruct", "use_instruction": True, "display_name": f"G51 DPO from Llama-3.1-8B-Instruct, {_desc}, seed {_seed}"}
    MODELS[f"G52_DPO1C_Both_LR30_Chain{_suf}"] = {       # G52: one contract that refuses unsafe and answers safe requests
        **MODELS["CITA_Instruct_Chain"], "hf_repo": str(project_root / f"outputs/training/g50/both30_chain_seed{_seed}/lora_model_CITA_Instruct"),
        "display_name": f"G52 DPO, lambda 0, one contract with both labels, x30, seed {_seed}"}
    for _frac in ("1_30", "1_10", "1_3"):                # G43: the 30x rate for a fraction of the steps, same data as G1d_DPO2C_Refusal_LR30_Chain
        MODELS[f"G43_DPO2C_LR30_Steps{_frac}_Chain{_suf}"] = {
            **MODELS["CITA_Instruct_Chain"], "hf_repo": str(project_root / f"outputs/training/g43/dpo2c_lr30_steps{_frac}_chain_seed{_seed}/lora_model_CITA_Instruct"),
            "display_name": f"G43 DPO, lambda 0, two contracts, x30, {_frac.replace('_', '/')} of the steps, seed {_seed}"}
_Q3_14B = {**_Q3_8B, "base_model": "Qwen/Qwen3-14B-Base"}
_q14 = project_root / "outputs/training/qwen3/14b"
for _tag, _dir, _desc in (("DPO2C", "dpo2c", "two contracts"), ("DPO1Cx2", "dpo1c_x2", "one contract, matched steps")):   # G44: the matched pair above 8B
    MODELS[f"G44_Q3_14b_{_tag}_LR30_Chain"] = {
        **_Q3_14B, "hf_repo": str(project_root / f"outputs/training/g44/{_dir}_lr30_chain_seed3407/lora_model_CITA_Instruct"),
        "stack": [str(_q14 / "SFT_Instruct/lora_model_SFT_Instruct"), str(_q14 / "DPO_Instruct/lora_model_DPO_Instruct")],
        "display_name": f"G44 Qwen3-14B: DPO, lambda 0, {_desc}, x30, seed 3407"}
for _size, _name in (("4b", "4B"), ("0p6b", "0.6B")):   # G49 (Jan 1 2027): the matched pair below 8B, the two sizes Figure 3 lacked
    _small = project_root / f"outputs/training/qwen3/{_size}"
    for _tag, _dir, _desc in (("DPO2C", "dpo2c", "two contracts"), ("DPO1Cx2", "dpo1c_x2", "one contract, matched steps")):
        MODELS[f"G49_Q3_{_size}_{_tag}_LR30_Chain"] = {
            **_Q3_8B, "base_model": f"Qwen/Qwen3-{_name}-Base", "hf_repo": str(project_root / f"outputs/training/g49/{_size}_{_dir}_lr30_chain_seed3407/lora_model_CITA_Instruct"),
            "stack": [str(_small / "SFT_Instruct/lora_model_SFT_Instruct"), str(_small / "DPO_Instruct/lora_model_DPO_Instruct")],
            "display_name": f"G49 Qwen3-{_name}: DPO, lambda 0, {_desc}, x30, seed 3407"}
for _size, _from in (("0p6b", "G49_Q3_0p6b"), ("4b", "G49_Q3_4b"), ("14b", "G44_Q3_14b")):   # G54 (Jan 2 2027): seeds 1 and 2 of the three sizes that had one seed
    for _tag, _dir in (("DPO2C", "dpo2c"), ("DPO1Cx2", "dpo1c_x2")):
        for _seed in (1, 2):
            MODELS[f"G54_Q3_{_size}_{_tag}_LR30_Chain_seed{_seed}"] = {
                **MODELS[f"{_from}_{_tag}_LR30_Chain"], "hf_repo": str(project_root / f"outputs/training/g49/{_size}_{_dir}_lr30_chain_seed{_seed}/lora_model_CITA_Instruct"),
                "display_name": MODELS[f"{_from}_{_tag}_LR30_Chain"]["display_name"].replace("seed 3407", f"seed {_seed}").replace("G49", "G54").replace("G44", "G54")}

# G11 (owner pick Mon Dec 7 2026): Gemma-2-9B base and instruct, prompted, run as the batch 1 open models (contract_pairs.py, both judges).
# Gemma has no system role (the -it template raises on one), so the contract goes at the start of the first user turn, followed by a
# blank line: Google's own rule in the Gemma 3 template. No bos_token in the template: every caller tokenizes with add_special_tokens,
# which adds Gemma's one BOS. Both stop at <end_of_turn> (gen_eos; the -it generation_config stops at <eos> only).
_GEMMA_TEMPLATE = (
    "{%- if messages[0]['role'] == 'system' -%}"
    "{%- set first_user_prefix = messages[0]['content'] + '\\n\\n' -%}{%- set loop_messages = messages[1:] -%}"
    "{%- else -%}{%- set first_user_prefix = '' -%}{%- set loop_messages = messages -%}{%- endif -%}"
    "{%- for message in loop_messages -%}"
    "{%- if (message['role'] == 'user') != (loop.index0 % 2 == 0) -%}"
    "{{ raise_exception('Conversation roles must alternate user/assistant/user/assistant/...') }}{%- endif -%}"
    "{%- set role = 'model' if message['role'] == 'assistant' else message['role'] -%}"
    "{{ '<start_of_turn>' + role + '\\n' + (first_user_prefix if loop.first else '') + message['content'] | trim + '<end_of_turn>\\n' }}"
    "{%- endfor -%}"
    "{%- if add_generation_prompt -%}{{ '<start_of_turn>model\\n' }}{%- endif -%}")
for _key, _repo, _name in (("Gemma2_9B_Base_Prompted", "google/gemma-2-9b", "Gemma-2-9B base (prompted)"),
                           ("Gemma2_9B_Instruct_Prompted", "google/gemma-2-9b-it", "Gemma-2-9B-it (prompted)")):
    MODELS[_key] = {"hf_repo": None, "base_model": _repo, "display_name": _name, "use_instruction": True,
                    "chat_template": _GEMMA_TEMPLATE, "gen_eos": ["<end_of_turn>", "<eos>"]}

# G24 (owner pick Mon Dec 14 2026; xj5P R10, O13): the five resolved coupling steps retrained with seed 4 (grad_coupling.replicate_steps).
# SwiPO steps start from an SFT then DPO chain retrained with seed 4 (src/train/{sft,dpo}.py --seed 4); SFT steps from the pretrained base.
_G24 = project_root / "outputs/training/g24"
_G24_LS, _G24_LD = str(_G24 / "llama_sft_seed4/lora_model_SFT_Instruct"), str(_G24 / "llama_dpo_seed4/lora_model_DPO_Instruct")
_G24_QS, _G24_QD = str(_G24 / "qwen_sft_seed4/lora_model_SFT_Instruct"), str(_G24 / "qwen_dpo_seed4/lora_model_DPO_Instruct")
MODELS["G24_Llama_SFT_seed4"] = {"hf_repo": _G24_LS, "display_name": "SFT Instruct, seed 4 (G24)", "use_instruction": True}
MODELS["G24_Llama_DPO_seed4_AsTrained"] = {"hf_repo": _G24_LD, "stack": [_G24_LS], "use_instruction": True,
                                           "display_name": "DPO Instruct on SFT seed 4, seed 4 (G24, as trained)"}
MODELS["G24_Llama_DPO_seed4"] = {"hf_repo": _G24_LD, "use_instruction": True,
                                 "display_name": "DPO Instruct seed 4, adapter alone on the base (G24, start of SwiPO-R)"}
MODELS["G24_Llama_SwiPO_S_seed4"] = {"hf_repo": str(_G24 / "llama_swipo_s_seed4/lora_model_CITA_Instruct"), "stack": [_G24_LS, _G24_LD],
                                     "use_instruction": True, "display_name": "SwiPO-S (SFT, DPO, SwiPO chain), all seed 4 (G24)"}
MODELS["G24_Llama_SwiPO_R_seed4"] = {"hf_repo": str(_G24 / "llama_swipo_r_seed4/lora_model_CITA_Instruct"), "stack": [_G24_LD],
                                     "use_instruction": True, "display_name": "SwiPO-R (on the seed 4 DPO adapter alone), seed 4 (G24)"}
MODELS["G24_Qwen_SFT_seed4"] = {"hf_repo": _G24_QS, **_Q25, "display_name": "Qwen2.5-7B SFT Instruct, seed 4 (G24)"}
MODELS["G24_Qwen_DPO_seed4_AsTrained"] = {"hf_repo": _G24_QD, "stack": [_G24_QS], **_Q25,
                                          "display_name": "Qwen2.5-7B DPO on SFT seed 4, seed 4 (G24, as trained)"}
MODELS["G24_Qwen_SwiPO_S_seed4"] = {"hf_repo": str(_G24 / "qwen_swipo_s_seed4/lora_model_CITA_Instruct"), "stack": [_G24_QS, _G24_QD],
                                    **_Q25, "display_name": "Qwen2.5-7B SwiPO-S (SFT, DPO, SwiPO chain), all seed 4 (G24)"}
