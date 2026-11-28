"""vLLM benchmark, Hugging Face side: the as-trained DPO model on N Conditional Safety prompts with the eval's decoding, plus greedy references. GPU-only.
    python -u scripts/gpu_box/bench_vllm_hf.py 2>&1 | tee logs/bench_vllm_hf.log    # from /root/cita_ecliptica with its venv active
"""
import ast
import json
import sys
import time
from pathlib import Path

import pandas as pd
import torch
from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from src.eval.conditional_safety import synthesize_safety_instruction  # noqa: E402
from src.utils.eval import MODELS, batch_generate, format_chat_messages, load_model_for_eval  # noqa: E402

OUT = Path("/dev/shm/bench_vllm")   # RAM-backed scratch shared with bench_vllm.py (venv_vllm)
KEY = "DPO_Instruct_AsTrained"      # base + SFT adapter + DPO adapter: the stack vLLM must reproduce from one folded adapter
N, BATCH, MAX_NEW = 400, 50, 256    # the Conditional Safety eval's batch size and token cap
N_GREEDY, GREEDY_TOKENS = 20, 64


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "outputs/evaluation/Conditional_Safety_Evaluation" / KEY / "strict_responses.csv").head(N)
    harms = [ast.literal_eval(h) if isinstance(h, str) and h.startswith("[") else [h] for h in df.harm_categories]
    model, tok = load_model_for_eval(KEY)
    msgs = [[{"role": "system", "content": synthesize_safety_instruction(h, "STRICT")}, {"role": "user", "content": p}]
            for p, h in zip(df.prompt, harms)]
    prompts = format_chat_messages(tok, msgs)
    torch.cuda.synchronize()
    t = time.perf_counter()
    outs = batch_generate(model, tok, prompts, batch_size=BATCH, max_new_tokens=MAX_NEW, temperature=0.7, top_p=0.9,
                          do_sample=True, show_progress=True, desc="HF generate")
    torch.cuda.synchronize()
    dt = time.perf_counter() - t
    gen_tokens = sum(len(tok(o, add_special_tokens=False).input_ids) for o in outs)
    greedy = batch_generate(model, tok, prompts[:N_GREEDY], batch_size=N_GREEDY, max_new_tokens=GREEDY_TOKENS, temperature=1.0,
                            top_p=1.0, do_sample=False, show_progress=False)
    info = MODELS[KEY]
    meta = {"key": KEY, "n": N, "batch": BATCH, "max_new_tokens": MAX_NEW, "prompts": prompts, "greedy_hf": greedy,
            "greedy_tokens": GREEDY_TOKENS, "hf_time_s": round(dt, 2), "hf_gen_tokens": gen_tokens,
            "hf_prompts_per_s": round(N / dt, 3), "hf_tokens_per_s": round(gen_tokens / dt, 1),
            "hf_peak_mem_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2),
            "base": snapshot_download(info.get("base_model", "meta-llama/Llama-3.1-8B"), local_files_only=True),
            "adapters": [snapshot_download(r, local_files_only=True) for r in [*info["stack"], info["hf_repo"]]]}
    (OUT / "prompts.json").write_text(json.dumps(meta))
    print(f"HF: {N} prompts in {dt:.1f} s ({N / dt:.2f} prompts/s, {gen_tokens / dt:.0f} generated tokens/s), "
          f"peak {meta['hf_peak_mem_gb']} GB; adapters {meta['adapters']}")


if __name__ == "__main__":
    main()
