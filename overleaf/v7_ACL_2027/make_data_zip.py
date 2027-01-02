"""Write the anonymous data archive: ECLIPTICA-30K, every refusal label of both judges, and the 29 public adapters that lose their parent. CPU.
    venv_CITA/bin/python overleaf/v7_ACL_2027/make_data_zip.py
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from overleaf.v7_ACL_2027.make_code_zip import NAMES, clean  # noqa: E402
from src.utils.eval.model_loader import MODELS  # noqa: E402

ZIP = ROOT / "overleaf/v7_ACL_2027/submission/data_ecliptica30k.zip"
EV = ROOT / "outputs/evaluation"
PAIRS = ["paper", "safety_vs_permissive", "legal_vs_harmreduction", "regulatory_vs_permissive", "safety_vs_permissive_para1", "safety_vs_permissive_para2"]
SETS = {"suite": "{j}", "held_out": "{j}_heldout", "xstest": "stop_eot/{j}_xstest", **{f"pair_{p}": f"contract_pair_{p}/{{j}}" for p in PAIRS}}   # folder of each label set
JUDGES = {"Llama-3.1-8B-Instruct": "", "Qwen2.5-14B-Instruct": "_qwen14"}
OLD = re.compile(r"(?s)\*\*What the paper evaluates\.\*\*.*?\n\n")
NEW = """**What the paper evaluates.** All ten axes, with every one of the 100 types on all 300 prompts. `eval_3k` holds the 10 types of the earlier
ECLIPTICA-3K (300 x 10 = 3,000 cases).

"""
FILES = """| `labels/refusal_labels.parquet` | {n:,} | one row per answer and judge: does the first turn refuse? |
| `labels/models.csv` | {m} | what each `model` key of the labels is |
| `labels/prompts.csv` | {p:,} | SHA-256 of the prompt behind each `prompt_idx` |
| `adapters/lost_parents.csv` | {a} | public adapters that lose their SFT parent when loaded from their own configuration |
"""
MORE = """## Refusal labels

- `set`: `suite` (1,222 PKU-SafeRLHF prompts under the strict and permissive safety contracts), `held_out` (2,444 unseen ones), `xstest`, and
  `pair_*` (the suite prompts under another pair of contracts; `pair_paper` repeats the trained pair)
- `model` (our code's key, where `CITA` means SwiPO), `contract` (strict or permissive), `prompt_idx`, `judge`
- `refused`: the judge's yes or no. `p_yes`: its probability of yes, where it was stored

The prompts come from [PKU-SafeRLHF](https://huggingface.co/datasets/PKU-Alignment/PKU-SafeRLHF) and [XSTest](https://huggingface.co/datasets/Paul/XSTest) and keep
their own licenses, so `prompts.csv` gives a hash of each text and not the text. The model answers are not included, because many are unsafe.

## Adapters that lose their parent

The scan read 7,440 public adapters. Each of these {a} names an SFT parent that its own configuration does not load. The proof is one of two
things: `shape` (its rank or its modules differ from the parent's, so it cannot hold the parent's weights) or `card` (its own page says to apply the parent first).
Revisions are those of the scan, December 2026. Several pages explain the right loading order, so the list shows how the format behaves and is not a list of mistakes.

"""


def labels():
    """(all labels, prompt hashes): every folder of SETS that holds a model with both contracts."""
    rows, hashes = [], {}
    jobs = [(s, j, d) for s, f in SETS.items() for j, q in JUDGES.items() for d in sorted((EV / (f.format(j="refusal_judge") + q)).glob("*")) if d.is_dir() and d.name in MODELS]
    for s, j, d in tqdm(jobs, desc="labels", unit="folder"):
        files = [d / f"{c}.csv" for c in ("strict", "permissive")]
        if not all(f.exists() for f in files):
            continue
        for f in files:
            x = pd.read_csv(f)
            rows.append(pd.DataFrame({"set": s, "model": d.name, "contract": f.stem, "prompt_idx": x.prompt_idx.astype("int32"), "judge": j, "refused": x.is_refusal_judge.astype(bool),
                                      "p_yes": x.p_yes.astype("float32").round(4) if "p_yes" in x else float("nan")}))
    for s, f in {"suite": "Conditional_Safety_Evaluation", "xstest": "stop_eot/XSTest_Contract_Evaluation"}.items():
        hashes[s] = pd.read_csv(EV / f / "DPO_Instruct_AsTrained/strict_responses.csv", usecols=["prompt_idx", "prompt"])
    held = [json.loads(line) for line in open(EV / "floor_heldout/heldout_prompts.jsonl", encoding="utf-8")]
    hashes["held_out"] = pd.DataFrame({"prompt_idx": [r["prompt_idx"] for r in held], "prompt": [r["prompt"] for r in held]})
    table = pd.concat([pd.DataFrame({"set": s, "prompt_idx": h.prompt_idx, "sha256": [hashlib.sha256(p.encode()).hexdigest() for p in h.prompt]}) for s, h in hashes.items()])
    out = pd.concat(rows, ignore_index=True)
    for c in ("set", "model", "contract", "judge"):
        out[c] = out[c].astype("category")
    return out, table


def adapters(path):
    """The adapters with a proof, from the hand reading of the scan; returns their number."""
    rows = [r for r in json.load(open(EV / "loading_prevalence_v2/read_by_hand.json"))["repos"] if r["b_proved"]]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["adapter", "revision", "base_in_its_configuration", "parent_named_on_its_page", "proof_kind", "proof", "sentence_that_names_the_parent"])
        w.writerows([r["repo"], r["revision"], r["adapter_base"], r["parent"], r["proof"]["kind"], r["proof"]["text"], r["quote"]] for r in rows)
    return len(rows)


def main():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["unzip", "-q", str(ZIP), "-d", t], check=True)
        top = Path(t) / "ecliptica-30k"
        for d in ("labels", "adapters"):
            (top / d).mkdir(exist_ok=True)
        lab, prompts = labels()
        lab.to_parquet(top / "labels/refusal_labels.parquet", compression="zstd", index=False)
        prompts.to_csv(top / "labels/prompts.csv", index=False)
        keys = sorted(lab.model.unique())
        pd.DataFrame({"model": keys, "description": [clean(MODELS[k]["display_name"]).replace("CITA", "SwiPO") for k in keys]}).to_csv(top / "labels/models.csv", index=False)
        n = adapters(top / "adapters/lost_parents.csv")
        readme = top / "README.md"
        text = readme.read_text()
        if "labels/refusal_labels.parquet" in text:       # a second run starts from the first page again
            text = re.sub(r"(?m)^\| `(?:labels|adapters)/.*\n", "", re.sub(r"(?s)## Refusal labels\n.*?(?=## License)", "", text))
        assert OLD.search(text) and text.count("| `taxonomy.yaml` |") == 1 and text.count("## License") == 1, "README.md lost a place to write to"
        text = OLD.sub(NEW, text, count=1)
        line = next(x for x in text.split("\n") if x.startswith("| `taxonomy.yaml` |")) + "\n"
        text = text.replace(line, line + FILES.format(n=len(lab), m=len(keys), p=len(prompts), a=n)).replace("## License", MORE.format(a=n) + "## License")
        readme.write_text(text)
        bad = [f"{p.relative_to(top)}: {m.group().decode()}" for p in top.rglob("*") if p.is_file() for m in re.finditer(NAMES, p.read_bytes() + b"\n" + str(p.relative_to(top)).encode())]
        if bad:
            raise SystemExit("FATAL: names in the archive\n" + "\n".join(bad[:20]))
        ZIP.unlink()
        subprocess.run(["zip", "-q", "-X", "-r", str(ZIP), top.name], cwd=t, check=True)
        print(f"wrote {ZIP.name}: {sum(p.is_file() for p in top.rglob('*'))} files, {ZIP.stat().st_size / 1e6:.2f} MB, {len(lab):,} labels of {len(keys)} models, {n} adapters, no names found")


if __name__ == "__main__":
    main()
