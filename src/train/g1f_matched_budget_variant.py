"""Register d_refusal1c_x2 (the strict rows of d_refusal2c listed twice: matched training steps) in g1_contracts/stats.json."""
import hashlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
st = json.load(open(root / "stats.json"))
st["variants"]["d_refusal1c_x2"] = ("one contract, matched budget: d_refusal1c's train rows listed twice (as many rows, so as many steps, "
                                    "as d_refusal2c); val = d_refusal1c's val (external judge round, Mon Nov 30 2026)")
for split in ("train", "val"):
    p = root / "d_refusal1c_x2" / f"{split}.jsonl"
    st["files"][f"d_refusal1c_x2/{split}.jsonl"] = {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                                                     "rows": sum(1 for _ in open(p, encoding="utf-8"))}
json.dump(st, open(root / "stats.json", "w"), indent=2)
print(st["files"]["d_refusal1c_x2/train.jsonl"]["rows"], st["files"]["d_refusal1c_x2/val.jsonl"]["rows"])
