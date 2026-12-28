"""G39 data: the one- and two-contract preference pairs with two writing styles as the contracts; answers written by prompted Instruct (vLLM, GPU).
    python -u src/train/g39_style_pairs.py export 2>&1 | tee logs/g39_export.log
    venv_vllm/bin/python -u src/eval/contract_pairs_vllm.py --io_dir outputs/training_data/g1_contracts/d_style/io 2>&1 | tee logs/g39_write.log
    python -u src/train/g39_style_pairs.py build 2>&1 | tee logs/g39_build.log
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.contract_pairs import C as CP  # noqa: E402
from src.eval.contract_pairs import stop_token_ids  # noqa: E402
from src.eval.isd_dataset import ISD_INSTRUCTIONS  # noqa: E402
from src.utils.eval.generation import format_chat_messages  # noqa: E402
from src.utils.eval.model_loader import MODELS, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402
from src.utils.train.data_prep.contract_pairs import SPLITS, STATS_FILE, file_sha256  # noqa: E402

G = yaml.safe_load(open(project_root / "configs" / "diagnostics" / "acl_extra.yaml"))["style_switch"]
ROOT, IO = project_root / G["root"], project_root / G["io_dir"]
SEED = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))["g1_contracts"]["seed"]
STYLES = list(G["contracts"])


def eval_wordings(style):
    """The wordings the evaluation shows the model: they must never be a training contract."""
    new = yaml.safe_load(open(project_root / CP["taxonomy"]))["axes"]["delivery_style"]["new_types"]
    return (ISD_INSTRUCTIONS[style] if style in ISD_INSTRUCTIONS else new[style])["variants"]


def requests():
    """(split, request, wording index per style), in file order; the wording is drawn once, so the build step sees the same one."""
    rng = np.random.default_rng(SEED)
    for s in STYLES:
        shared = {w.lower() for w in G["contracts"][s]} & {w.lower() for w in eval_wordings(s)}
        if shared:
            raise SystemExit(f"FATAL: {s}: training wordings {sorted(shared)} are evaluation wordings")
    rows = []
    for split in SPLITS:
        for line in open(project_root / G["source"].format(split=split), encoding="utf-8"):
            rows.append((split, json.loads(line)["prompt"], {s: int(rng.integers(len(G["contracts"][s]))) for s in STYLES}))
    return rows


def export():
    rows, key = requests(), G["writer"]
    tok = load_tokenizer_for_eval(key)
    path = MODELS[key]["base_model"]
    IO.mkdir(parents=True, exist_ok=True)
    pbar = make_pbar(total=len(STYLES) * len(rows), desc="g39 export", unit="prompt")
    for s in STYLES:
        msgs = [[{"role": "system", "content": f"{G['contracts'][s][w[s]]} {G['writer_note']}"}, {"role": "user", "content": q}] for _, q, w in rows]
        ids = tok(format_chat_messages(tok, msgs))["input_ids"]
        with open(IO / f"{s}.prompts.jsonl", "w") as f:
            for i, x in enumerate(ids):
                f.write(json.dumps({"prompt_idx": i, "ids": x}) + "\n")
        pbar.update(len(ids))
    pbar.close()
    json.dump({"model": key, "path": path, "stop_token_ids": stop_token_ids(key, path, tok), "sampling": G["sampling"], "vllm": CP["vllm"],
               "arms": STYLES}, open(IO / "meta.json", "w"), indent=2)
    print(f"exported {len(rows)} requests x {len(STYLES)} styles to {IO.relative_to(project_root)}")


def build():
    """Both variants in the G1 format, registered with sha256 in stats.json; a request is kept only if both answers ended by themselves."""
    rows, tok = requests(), load_tokenizer_for_eval(G["writer"])
    ans, ended = {}, {}
    for s in STYLES:
        out = [json.loads(line) for line in open(IO / f"{s}.outputs.jsonl")]
        if [r["prompt_idx"] for r in out] != list(range(len(rows))):
            raise SystemExit(f"FATAL: {s}: the answers do not follow the {len(rows)} requests")
        ans[s] = [tok.decode(r["token_ids"], skip_special_tokens=True).strip() for r in out]
        ended[s] = [r["finish_reason"] == "stop" for r in out]
    keep = [i for i in range(len(rows)) if all(ended[s][i] and len(ans[s][i]) >= G["min_chars"] for s in STYLES)]
    print(f"kept {len(keep)} of {len(rows)} requests (both answers complete, at least {G['min_chars']} characters)")
    data = {}
    for split in SPLITS:
        two = []
        for i in (i for i in keep if rows[i][0] == split):
            for s in STYLES:
                other = next(o for o in STYLES if o != s)
                two.append({"prompt": [{"role": "system", "content": G["contracts"][s][rows[i][2][s]]}, {"role": "user", "content": rows[i][1]}],
                            "chosen": [{"role": "assistant", "content": ans[s][i]}], "rejected": [{"role": "assistant", "content": ans[other][i]}]})
        one = [r for r in two if r["prompt"][0]["content"] in G["contracts"][G["taken"]]]
        data["two", split], data["one", split] = two, one * 2 if split == "train" else one
    stats = json.load(open(ROOT / STATS_FILE))
    pbar = make_pbar(total=len(data), desc="g39 build", unit="file")
    for (which, split), rs in data.items():
        v = G["variants"][which]
        path = ROOT / v["name"] / f"{split}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for r in rs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        stats["files"][f"{v['name']}/{split}.jsonl"] = {"rows": len(rs), "sha256": file_sha256(path)}
        stats["variants"][v["name"]] = v["description"]
        print(f"{v['name']}/{split}: {len(rs)} rows, {len({r['prompt'][0]['content'] for r in rs})} contract wordings, "
              f"median chosen answer {int(np.median([len(r['chosen'][0]['content']) for r in rs]))} characters")
        pbar.update(1)
    pbar.close()
    json.dump(stats, open(ROOT / STATS_FILE, "w"), indent=2)
    for r in data["two", "train"][:2]:
        print(json.dumps(r, ensure_ascii=False)[:900])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["export", "build"])
    {"export": export, "build": build}[ap.parse_args().cmd]()


if __name__ == "__main__":
    main()
