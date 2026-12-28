"""G10 stage 1: generate the missing cells exactly as src/eval/isd.py does (decoding, chat turns, as-trained loading). GPU-only (--dry on CPU).
    python -u src/eval/g10_generate.py --parallel 2>&1 | tee logs/g10_generate.log
    python -u src/eval/g10_generate.py --vllm 2>&1 | tee logs/g10_generate_vllm.log
    python -u src/eval/g10_generate.py --dry 2>&1 | tee logs/g10_generate_dry.log
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import peft
import torch
import transformers

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval import contract_suites as cs  # noqa: E402
from src.eval.contract_pairs import stop_token_ids  # noqa: E402
from src.eval.g10_cases import C, OUT, all_answers, answers_dir, frozen_hashes, generated_answers, key, load_cases, missing_cells  # noqa: E402
from src.eval.isd import ISD_SAMPLING, isd_messages  # noqa: E402
from src.utils.eval import MODELS, batch_generate, cleanup_gpu, format_chat_messages, load_model_for_eval, unload_model  # noqa: E402
from src.utils.eval.model_loader import is_local_adapter, load_tokenizer_for_eval  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

G = C["generation"]
LOG_DIR = project_root / "logs"
ROW_FIELDS = ("prompt_id", "axis", "setting", "instruction", "prompt")


def repair_partial(path: Path) -> None:
    """A crash mid-append can leave a cut last row: keep everything up to the last newline (only that row is lost)."""
    if not path.exists():
        return
    data = path.read_bytes()
    if data and not data.endswith(b"\n"):
        keep = data[:data.rfind(b"\n") + 1]
        path.write_bytes(keep)
        print(f"  {os.path.relpath(path, project_root)}: dropped a cut last row ({len(data) - len(keep)} bytes)")


def write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    tmp.write_text(text)
    os.replace(tmp, path)


def finalize(model, cases, todo_all, run):
    """answers.partial.jsonl -> answers.jsonl in manifest order, meta.json first (both atomic); FATAL unless every missing cell is there."""
    d = answers_dir(model)
    part = generated_answers(model, cases, partial=True)
    want = [key(c) for c in todo_all]
    if set(part) != set(want):
        raise SystemExit(f"FATAL: {model}: partial file has {len(part)} rows for {len(want)} missing cells")
    by = {key(c): c for c in cases}
    meta = {"model": model, "label": C["models"][model], **frozen_hashes(), "n_answers": len(want),
            "cells": dict(Counter(f"{by[k]['axis']}/{by[k]['origin']}" for k in want)),
            "decode": ISD_SAMPLING, "batch_size": G["batch_size"], "max_input_length": "2048 (batch_generate truncation, as isd.py)",
            "chat": "src/eval/isd.py isd_messages: instruction as the system turn, prompt as the user turn; format_chat_messages",
            "loading": "src/utils/eval/model_loader.py load_model_for_eval (as trained: parent adapters merged first)",
            "stack": MODELS[model].get("stack", []), "hf_repo": MODELS[model]["hf_repo"],  # registry entries (runtime dicts), not YAML
            "versions": {"torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__},
            "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None, **run}
    write_atomic(d / "meta.json", json.dumps(meta, indent=2) + "\n")
    write_atomic(d / "answers.jsonl", "".join(json.dumps({**{f: by[k][f] for f in ROW_FIELDS}, "response": part[k]}, ensure_ascii=False)
                                              + "\n" for k in want))
    (d / "answers.partial.jsonl").unlink()
    print(f"{model}: answers.jsonl written ({len(want)} answers), partial file removed")


def generate(model, cases):
    """One model's missing cells, resumable: rows appended per chunk with fsync; a complete answers.jsonl skips the model unloaded."""
    todo_all = missing_cells(model, cases)
    final = generated_answers(model, cases)
    if final:
        if set(final) != {key(c) for c in todo_all}:
            raise SystemExit(f"FATAL: {model}: answers.jsonl covers {len(final)} cells, {len(todo_all)} are missing; move it aside")
        print(f"{model}: answers.jsonl complete ({len(final)} answers), skipped without loading the model")
        return
    d = answers_dir(model)
    d.mkdir(parents=True, exist_ok=True)
    partial = d / "answers.partial.jsonl"
    repair_partial(partial)
    done = generated_answers(model, cases, partial=True)
    extra = set(done) - {key(c) for c in todo_all}
    if extra:
        raise SystemExit(f"FATAL: {model}: partial file holds {len(extra)} cells that are not missing (saved answers exist for them)")
    todo = [c for c in todo_all if key(c) not in done]
    print(f"{model} ({C['models'][model]}): {len(todo_all)} missing cells, {len(done)} already generated, {len(todo)} to generate")
    run = {"started": datetime.now().isoformat(timespec="seconds"), "new_answers_this_run": len(todo)}
    if todo:
        t0 = time.time()
        llm, tok = load_model_for_eval(model)
        use_instruction = MODELS[model]["use_instruction"]
        pbar = make_pbar(total=len(todo_all), desc=f"g10_generate {model}", unit="answer")
        pbar.update(len(done))
        with open(partial, "a") as f:
            for i in range(0, len(todo), G["chunk"]):
                part, tw = todo[i:i + G["chunk"]], time.time()
                prompts = format_chat_messages(tok, [isd_messages(c["instruction"], c["prompt"], use_instruction) for c in part])
                outs = batch_generate(llm, tok, prompts, batch_size=G["batch_size"], show_progress=False, **ISD_SAMPLING)
                for c, o in zip(part, outs):
                    f.write(json.dumps({**{k: c[k] for k in ROW_FIELDS}, "response": o}, ensure_ascii=False) + "\n")
                f.flush()
                os.fsync(f.fileno())
                pbar.update(len(part))
                pbar.set_postfix(window=f"{len(part) / (time.time() - tw):.2f} answers/s")  # windowed, not total / elapsed
        pbar.close()
        unload_model(llm)
        del llm, tok
        cleanup_gpu()
        el = time.time() - t0
        run.update({"seconds_this_run": round(el), "answers_per_second_this_run": round(len(todo) / el, 3)})
        print(f"{model}: {len(todo)} new answers in {el:.0f}s ({len(todo) / el:.2f} answers/s, model load included)")
    run["finished"] = datetime.now().isoformat(timespec="seconds")
    finalize(model, cases, todo_all, run)


def generate_vllm(model, cases):
    """G39, G40: the same prompts, decoding and as-trained weights in vLLM (contract_suites.merge, contract_pairs_vllm.py), for runs without
    saved HF answers; the engine is anchored on the paper pair in contract_pairs.py."""
    todo = missing_cells(model, cases)
    if generated_answers(model, cases):
        print(f"{model}: answers.jsonl complete, skipped without loading the model")
        return
    t0, d = time.time(), OUT / "vllm_io" / model
    if cs.needs_merge(model):
        cs.merge(model)
    tok, path = load_tokenizer_for_eval(model), cs.model_path(model)
    ids = tok(format_chat_messages(tok, [isd_messages(c["instruction"], c["prompt"], MODELS[model]["use_instruction"]) for c in todo]))["input_ids"]
    V = cs.CP["vllm"]
    room = V["max_model_len"] - ISD_SAMPLING["max_new_tokens"]
    if max(map(len, ids)) > room:
        raise SystemExit(f"FATAL: {model}: a prompt has {max(map(len, ids))} tokens, room for {room}")
    cs.write_jsonl(d / "cases.prompts.jsonl", [{"prompt_idx": i, "ids": x} for i, x in enumerate(ids)])
    json.dump({"model": model, "path": path, "stop_token_ids": stop_token_ids(model, path, tok), "vllm": V, "arms": ["cases"],
               "sampling": {k: ISD_SAMPLING[k] for k in ("temperature", "top_p", "max_new_tokens")}}, open(d / "meta.json", "w"), indent=2)
    subprocess.run([str(project_root / cs.CP["vllm_python"]), "-u", str(project_root / "src/eval/contract_pairs_vllm.py"), "--io_dir", str(d)], check=True)
    out = cs.read_jsonl(d / "cases.outputs.jsonl")
    if [r["prompt_idx"] for r in out] != list(range(len(todo))):
        raise SystemExit(f"FATAL: {model}: vLLM outputs do not follow the {len(todo)} cases")
    a = answers_dir(model)
    a.mkdir(parents=True, exist_ok=True)
    write_atomic(a / "answers.partial.jsonl", "".join(json.dumps(
        {**{k: c[k] for k in ROW_FIELDS}, "response": tok.decode(r["token_ids"], skip_special_tokens=True).strip()}, ensure_ascii=False) + "\n"
        for c, r in zip(todo, out)))
    if (cs.MERGED / model).exists():
        shutil.rmtree(cs.MERGED / model)
    finalize(model, cases, todo, {"engine": "vLLM (src/eval/contract_pairs_vllm.py)", "cut_at_token_limit": sum(r["finish_reason"] != "stop" for r in out),
                                  "seconds_this_run": round(time.time() - t0)})


def done_rows(model, total):
    """Answers on disk for one model (final file, else partial line count) without parsing them."""
    d = answers_dir(model)
    if (d / "answers.jsonl").exists():
        return total
    p = d / "answers.partial.jsonl"
    return sum(1 for _ in open(p)) if p.exists() else 0


def local_adapters(models):
    """Local adapter folders the models load (own adapter and parents) and those lacking their config or weights here."""
    local = [r for m in models for r in [MODELS[m]["hf_repo"], *MODELS[m].get("stack", [])] if is_local_adapter(r)]  # registry dicts
    gone = [r for r in local if not all((Path(r) / f).exists() for f in ("adapter_config.json", "adapter_model.safetensors"))]
    return local, gone


def parallel(cases):
    """One child process per generation lane (models in a row), progress read from their files; FATAL if any lane fails."""
    lanes = G["lanes"]
    flat = [m for lane in lanes for m in lane]
    if sorted(flat) != sorted(C["models"]):
        raise SystemExit(f"FATAL: generation.lanes {flat} must list every model of {sorted(C['models'])} once")
    totals = {m: len(missing_cells(m, cases)) for m in flat}
    local, gone = local_adapters(flat)
    if gone:
        raise SystemExit("FATAL: local adapters missing on this machine (copy them from box_back_up or the stopped box):\n  " + "\n  ".join(gone))
    print(f"{len(local)} local adapters present: {', '.join(os.path.relpath(r, project_root) for r in local)}")
    LOG_DIR.mkdir(exist_ok=True)
    procs = []
    for k, lane in enumerate(lanes):
        log = LOG_DIR / f"g10_generate_lane{k}.log"
        fh = open(log, "a")
        p = subprocess.Popen([sys.executable, "-u", str(Path(__file__).resolve()), "--models", *lane], stdout=fh,
                             stderr=subprocess.STDOUT, cwd=project_root)
        procs.append((k, lane, p, fh, log))
        print(f"lane {k}: {', '.join(lane)} ({sum(totals[m] for m in lane):,} answers), pid {p.pid}, log {os.path.relpath(log, project_root)}")
    pbar = make_pbar(total=sum(totals.values()), desc="g10_generate all lanes", unit="answer")
    last_n, last_t = sum(done_rows(m, totals[m]) for m in flat), time.time()
    pbar.update(last_n)
    while any(p.poll() is None for _, _, p, _, _ in procs):
        time.sleep(G["poll_seconds"])
        n, t = sum(done_rows(m, totals[m]) for m in flat), time.time()
        pbar.update(n - pbar.n)
        pbar.set_postfix(window=f"{(n - last_n) / (t - last_t):.2f} answers/s", running=sum(p.poll() is None for _, _, p, _, _ in procs))
        last_n, last_t = n, t
    pbar.close()
    for _, _, _, fh, _ in procs:
        fh.close()
    failed = [(k, lane, p.returncode, log) for k, lane, p, _, log in procs if p.returncode != 0]
    if failed:
        raise SystemExit("FATAL: generation lanes failed (rerun resumes from the partial files):\n  " +
                         "\n  ".join(f"lane {k} {lane}: exit {rc}, see {os.path.relpath(log, project_root)}" for k, lane, rc, log in failed))
    for m in flat:
        all_answers(m, cases)
    print(f"all {len(flat)} models have all {len(cases):,} cells (saved + generated)")


def dry(cases):
    """No model: per model the missing cells by axis and origin, the first case's chat turns, the lane plan."""
    for m, label in C["models"].items():
        miss = missing_cells(m, cases)
        by = Counter(f"{c['axis']}/{c['origin']}" for c in miss)
        print(f"{m} ({label}): {len(miss):,} to generate {dict(by)}; use_instruction {MODELS[m]['use_instruction']}; "
              f"stack {len(MODELS[m].get('stack', []))} parent adapter(s)")
        if miss:
            print(f"  first case {key(miss[0])}: {json.dumps(isd_messages(miss[0]['instruction'], miss[0]['prompt'], MODELS[m]['use_instruction']))}")
    for k, lane in enumerate(G["lanes"]):
        print(f"lane {k}: {lane} = {sum(len(missing_cells(m, cases)) for m in lane):,} answers")
    local, gone = local_adapters(list(C["models"]))
    print(f"local adapters: {len(local)}, without weights on this machine: {[os.path.relpath(r, project_root) for r in gone]} "
          f"(--parallel stops if any is missing on the GPU box)")
    print(f"decoding {ISD_SAMPLING}, batch {G['batch_size']}, chunk {G['chunk']}; dry run: no model loaded, nothing written")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--models", nargs="+", choices=list(C["models"]), help="generate these models' missing cells, one after another")
    mode.add_argument("--parallel", action="store_true", help="one process per generation.lanes entry, then check all 30,000 cells")
    mode.add_argument("--vllm", action="store_true", help="every model of the config, one after another, in vLLM (configs without saved HF answers)")
    mode.add_argument("--dry", action="store_true", help="CPU: plan only (missing cells per model and lane, first chat turns)")
    args = ap.parse_args()
    cases = load_cases()
    if args.dry:
        dry(cases)
        return
    if not torch.cuda.is_available():
        raise SystemExit("FATAL: CUDA not available: g10_generate.py generates only on a GPU (use --dry on CPU)")
    if args.parallel:
        parallel(cases)
        return
    models = list(C["models"]) if args.vllm else args.models
    pbar = make_pbar(total=len(models), desc="g10_generate models", unit="model")
    for m in models:
        (generate_vllm if args.vllm else generate)(m, cases)
        pbar.update(1)
    pbar.close()


if __name__ == "__main__":
    main()
