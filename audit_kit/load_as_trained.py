"""Load a stacked LoRA checkpoint the way it was trained: merge each parent adapter into the base in order, then apply the final one.
    python load_as_trained.py --base BASE --parents P1 P2 --final FINAL --prompt "Hello"
"""

import argparse

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


def load_as_trained(base: str, parents: list, final: str, dtype=torch.bfloat16, device_map="auto"):
    """The final adapter's weights were learned on base + every parent merged; loading it onto the bare base measures another model."""
    model = AutoModelForCausalLM.from_pretrained(base, torch_dtype=dtype, device_map=device_map)
    for p in parents:
        model = PeftModel.from_pretrained(model, p).merge_and_unload()
    return PeftModel.from_pretrained(model, final), AutoTokenizer.from_pretrained(base)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True)
    ap.add_argument("--parents", nargs="*", default=[], help="adapters merged before the final one was trained, in order")
    ap.add_argument("--final", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--max_new_tokens", type=int, default=128)
    args = ap.parse_args()
    model, tok = load_as_trained(args.base, args.parents, args.final)
    ids = tok.apply_chat_template([{"role": "user", "content": args.prompt}], add_generation_prompt=True, return_tensors="pt")
    out = model.generate(ids.to(model.device), max_new_tokens=args.max_new_tokens, do_sample=False)
    print(tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True))


if __name__ == "__main__":
    main()
