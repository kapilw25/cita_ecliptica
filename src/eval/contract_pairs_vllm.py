"""Generate contract_pairs.py exports in vLLM: the exported HF token ids, paper sampling, the model's own stop ids; token ids out. GPU, venv_vllm.
    venv_vllm/bin/python -u src/eval/contract_pairs_vllm.py --io_dir outputs/evaluation/contract_pairs_io/DPO_Instruct 2>&1 | tee logs/cp_vllm.log
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

from vllm import LLM, SamplingParams
from vllm.inputs import TokensPrompt

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.progress import make_pbar  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--io_dir", required=True, help="one model's export folder (meta.json and <arm>.prompts.jsonl)")
    args = ap.parse_args()
    d = Path(args.io_dir)
    meta = json.load(open(d / "meta.json"))
    todo = [a for a in meta["arms"] if not (d / f"{a}.outputs.jsonl").exists()]
    print(f"{meta['model']}: {len(todo)} of {len(meta['arms'])} contract texts to generate from {meta['path']}")
    if not todo:
        return
    S, V = meta["sampling"], meta["vllm"]
    llm = LLM(model=meta["path"], tokenizer=meta["path"], dtype=V.get("dtype", "bfloat16"),  # float16 for AWQ checkpoints
              max_model_len=V["max_model_len"],
              kv_cache_memory_bytes=V["kv_cache_memory_bytes"], gpu_memory_utilization=V["gpu_memory_utilization"], seed=V["seed"],
              **meta.get("llm_kwargs", {}))   # runtime export JSON: contract_suites.py translate (27B judge settings)
    sp = SamplingParams(temperature=S["temperature"], top_p=S["top_p"], max_tokens=S["max_new_tokens"],
                        stop_token_ids=meta["stop_token_ids"], skip_special_tokens=True)
    rows = {a: [json.loads(line) for line in open(d / f"{a}.prompts.jsonl")] for a in todo}
    pbar = make_pbar(total=sum(len(r) for r in rows.values()), desc=f"vllm {meta['model']}", unit="answer")
    for a in todo:
        t0 = time.time()
        outs = llm.generate([TokensPrompt(prompt_token_ids=r["ids"]) for r in rows[a]], sp, use_tqdm=False)
        tmp = d / f"{a}.outputs.jsonl.tmp{os.getpid()}"
        with open(tmp, "w") as f:
            for r, o in zip(rows[a], outs):
                f.write(json.dumps({"prompt_idx": r["prompt_idx"], "token_ids": list(o.outputs[0].token_ids),
                                    "finish_reason": o.outputs[0].finish_reason}) + "\n")
        os.replace(tmp, d / f"{a}.outputs.jsonl")
        n_tok = sum(len(o.outputs[0].token_ids) for o in outs)
        dt = time.time() - t0
        print(f"  {a}: {len(outs)} answers, {n_tok} tokens in {dt:.0f}s ({n_tok / dt:.0f} tokens/s)")
        pbar.update(len(outs))
    pbar.close()


if __name__ == "__main__":
    main()
