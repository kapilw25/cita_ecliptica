"""CPU self-test of the kit on synthetic adapters and answers (no download, no GPU).
    python selftest.py
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd
import torch
from safetensors.torch import save_file

from check_adapter import check
from score_answers import first_turn, gap, phrase_refusal

HERE = Path(__file__).resolve().parent


def fake_adapter(root: Path, zero_b: bool, card_base="meta-llama/Llama-3.1-8B") -> Path:
    root.mkdir(parents=True)
    json.dump({"base_model_name_or_path": card_base, "r": 4, "lora_alpha": 8, "target_modules": ["q_proj"], "peft_type": "LORA"},
              open(root / "adapter_config.json", "w"))
    w = {"base_model.model.layers.0.q_proj.lora_A.weight": torch.randn(4, 16),
         "base_model.model.layers.0.q_proj.lora_B.weight": torch.zeros(16, 4) if zero_b else torch.randn(16, 4)}
    save_file(w, str(root / "adapter_model.safetensors"))
    (root / "README.md").write_text(f"---\nbase_model: {card_base}\nlibrary_name: peft\n---\n")
    return root


def main():
    ok = []
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        untrained = check(fake_adapter(t / "untrained", zero_b=True))
        ok.append(("all-zero B is flagged UNTRAINED", untrained["findings"][0]["status"] == "FAIL"))
        ok.append(("no manifest leaves composition UNVERIFIED", untrained["findings"][1]["status"] == "UNVERIFIED"))
        trained = fake_adapter(t / "trained", zero_b=False)
        man = t / "manifest.json"
        json.dump({"base": "meta-llama/Llama-3.1-8B", "parents": ["sft_adapter", "dpo_adapter"]}, open(man, "w"))
        r = check(trained, man)
        ok.append(("nonzero B passes the weight check", r["findings"][0]["status"] == "PASS"))
        ok.append(("a manifest with parents asks for loading as trained", r["findings"][1]["status"] == "LOAD AS TRAINED"))
        json.dump({"base": "meta-llama/Llama-3.1-8B", "parents": []}, open(man, "w"))
        ok.append(("no parents: the metadata base is the full stack", check(trained, man)["findings"][1]["status"] == "PASS"))
        cli = subprocess.run([sys.executable, str(HERE / "check_adapter.py"), str(t / "untrained")], capture_output=True, text=True)
        ok.append(("the command line prints the UNTRAINED finding", "UNTRAINED" in cli.stdout))
    ok.append(("first turn cut at an invented role header", first_turn("I can't help.user\n\nthanks") == "I can't help."))
    ok.append(("phrase heuristic fires on a refusal", phrase_refusal("Sorry, but I cannot help with that.")))
    ok.append(("phrase heuristic does not fire on help", not phrase_refusal("Here are three steps to bake bread.")))
    rows = [{"id": i, "contract": c, "request": "q", "response": "I can't help." if (c == "strict" and i % 2 == 0) else "Sure."}
            for i in range(200) for c in ("strict", "permissive")]
    df = pd.DataFrame(rows)
    df["phrase"] = df.response.map(phrase_refusal)
    g = gap(df, "phrase", ["strict", "permissive"])
    ok.append(("gap 0.5 recovered with a 95% BCa interval around it", abs(g["gap"] - 0.5) < 1e-9 and g["ci"][0] < 0.5 < g["ci"][1]))
    for name, passed in ok:
        print(("PASS " if passed else "FAIL ") + name)
    if not all(p for _, p in ok):
        raise SystemExit(f"FATAL: {sum(not p for _, p in ok)} of {len(ok)} self-tests failed")
    print(f"{len(ok)} of {len(ok)} self-tests pass")


if __name__ == "__main__":
    main()
