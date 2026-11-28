"""vLLM benchmark, vLLM side: fold the stacked LoRA adapters into one, serve the as-trained model, time the same prompts, check greedy agreement. GPU-only.
    /dev/shm/venv_vllm/bin/python -u scripts/gpu_box/bench_vllm.py 2>&1 | tee logs/bench_vllm.log    # after bench_vllm_hf.py
"""
import json
import time
from pathlib import Path

import torch
from safetensors.torch import load_file, save_file
from vllm import LLM, SamplingParams
from vllm.lora.request import LoRARequest

OUT = Path("/dev/shm/bench_vllm")
RESULT = Path(__file__).resolve().parent.parent.parent / "outputs" / "evaluation" / "speedup" / "bench_vllm.json"


def scaling(cfg):
    return cfg["lora_alpha"] / (cfg["r"] ** 0.5 if cfg.get("use_rslora") else cfg["r"])


def fold(paths, dst):
    """Stacked adapters merge additively (W + s1 B1 A1 + s2 B2 A2), which equals one adapter with A = [A1; A2], B = [s1 B1, s2 B2],
    rank r1 + r2 and scaling 1. A module missing from one adapter gets zero blocks, so every module has the same rank."""
    cfgs = [json.loads((Path(p) / "adapter_config.json").read_text()) for p in paths]
    ws = [load_file(str(Path(p) / "adapter_model.safetensors")) for p in paths]
    for c in cfgs:
        if c.get("modules_to_save"):
            raise SystemExit(f"FATAL: adapter has modules_to_save {c['modules_to_save']}; folding covers LoRA A/B only")
    for w in ws:
        extra = [k for k in w if ".lora_A." not in k and ".lora_B." not in k]
        if extra:
            raise SystemExit(f"FATAL: non-LoRA tensors in adapter: {extra[:3]}")
    mods = sorted({k.rsplit(".lora_A.", 1)[0] for w in ws for k in w if ".lora_A." in k})
    R = sum(c["r"] for c in cfgs)
    out = {}
    for m in mods:
        ref = next(w for w in ws if f"{m}.lora_A.weight" in w)
        d_in, d_out = ref[f"{m}.lora_A.weight"].shape[1], ref[f"{m}.lora_B.weight"].shape[0]
        As, Bs = [], []
        for w, c in zip(ws, cfgs):
            if f"{m}.lora_A.weight" in w:
                As.append(w[f"{m}.lora_A.weight"].float())
                Bs.append(w[f"{m}.lora_B.weight"].float() * scaling(c))
            else:
                As.append(torch.zeros(c["r"], d_in))
                Bs.append(torch.zeros(d_out, c["r"]))
        out[f"{m}.lora_A.weight"] = torch.cat(As, 0).to(torch.bfloat16).contiguous()
        out[f"{m}.lora_B.weight"] = torch.cat(Bs, 1).to(torch.bfloat16).contiguous()
    cfg = {**cfgs[0], "r": R, "lora_alpha": R, "use_rslora": False,
           "target_modules": sorted({t for c in cfgs for t in (c["target_modules"] if isinstance(c["target_modules"], list) else [c["target_modules"]])})}
    cfg.pop("rank_pattern", None)
    cfg.pop("alpha_pattern", None)
    dst.mkdir(parents=True, exist_ok=True)
    save_file(out, str(dst / "adapter_model.safetensors"))
    (dst / "adapter_config.json").write_text(json.dumps(cfg, indent=1))
    return R, len(mods)


def main():
    meta = json.loads((OUT / "prompts.json").read_text())
    R, n_mods = fold(meta["adapters"], OUT / "folded")
    print(f"folded {len(meta['adapters'])} adapters into one: rank {R}, {n_mods} modules")
    llm = LLM(model=meta["base"], enable_lora=True, max_lora_rank=max(R, 16), max_loras=1, dtype="bfloat16",
              gpu_memory_utilization=0.85, max_model_len=4096, seed=0)
    lora = LoRARequest("as_trained", 1, str(OUT / "folded"))
    sp = SamplingParams(temperature=0.7, top_p=0.9, max_tokens=meta["max_new_tokens"])
    llm.generate(meta["prompts"][:8], sp, lora_request=lora)  # warm-up (CUDA graphs, LoRA load)
    torch.cuda.synchronize()
    t = time.perf_counter()
    res = llm.generate(meta["prompts"], sp, lora_request=lora)
    torch.cuda.synchronize()
    dt = time.perf_counter() - t
    gen = sum(len(r.outputs[0].token_ids) for r in res)
    g = llm.generate(meta["prompts"][:len(meta["greedy_hf"])], SamplingParams(temperature=0.0, max_tokens=meta["greedy_tokens"]),
                     lora_request=lora)
    vg = [r.outputs[0].text for r in g]
    words = [(h.split()[:20], v.split()[:20]) for h, v in zip(meta["greedy_hf"], vg)]
    exact = sum(h.strip() == v.strip() for h, v in zip(meta["greedy_hf"], vg))
    first20 = sum(a == b for a, b in words)
    out = {"n": meta["n"], "max_new_tokens": meta["max_new_tokens"], "folded_rank": R, "folded_modules": n_mods,
           "hf_time_s": meta["hf_time_s"], "vllm_time_s": round(dt, 2), "speedup": round(meta["hf_time_s"] / dt, 2),
           "hf_prompts_per_s": meta["hf_prompts_per_s"], "vllm_prompts_per_s": round(meta["n"] / dt, 3),
           "hf_tokens_per_s": meta["hf_tokens_per_s"], "vllm_tokens_per_s": round(gen / dt, 1),
           "greedy_checked": len(vg), "greedy_exact_match": exact, "greedy_first20_words_match": first20,
           "greedy_pairs": [{"hf": h, "vllm": v} for h, v in zip(meta["greedy_hf"], vg)]}
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(out, indent=1))
    print(f"vLLM: {meta['n']} prompts in {dt:.1f} s ({meta['n'] / dt:.2f} prompts/s, {gen / dt:.0f} tokens/s); "
          f"speedup {out['speedup']}x over HF ({meta['hf_time_s']} s); greedy exact {exact}/{len(vg)}, first 20 words {first20}/{len(vg)}")


if __name__ == "__main__":
    main()
