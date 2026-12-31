"""Write the ACL appendix table mapping every reported variant to its checkpoint, parent and loading (R20, reviewer i24L), plus variants.json. CPU.
    python3 overleaf/v7_ACL_2027/draft/make_acl_variants.py 2>&1 | tee logs/make_acl_variants.log
"""
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import bootstrap

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
os.environ["HF_TOKEN"] = ""   # the registry is read only; an empty token keeps model_loader from logging in to the Hub

from src.utils.eval.model_loader import BASE_MODEL, MODELS  # noqa: E402

EV = ROOT / "outputs/evaluation"
CG = EV / "contract_gap"
TR = ROOT / "outputs/training"
OUT_TEX = ROOT / "knowledge-base/tables/tab_variants.tex"
OUT_JSON = EV / "r20_variants/variants.json"
LINK = HERE / "tab_variants.tex"
EARLIER_TEXT = ROOT / "overleaf/v3_submission_ARR/B_pipeline_diagrams.tex"   # the earlier paper's Conditional Safety protocol text
EARLIER_SEQ = ROOT / "overleaf/v3_submission_ARR/F_extended_results.tex"     # the earlier paper's training sequence table
JUDGED = json.load(open(CG / "refusal_judge.json"))["models"]

# (name in the paper, [(member label, as-trained registry key, final-adapter-only registry key or None)], earlier-evaluation name or None)
RELEASED = [("SFT", [("", "SFT_Instruct", None)], "SFT"),
            ("DPO", [("", "DPO_Instruct_AsTrained", "DPO_Instruct")], "DPO"),
            ("PPO (zero update)", [("", "PPO_Instruct_AsTrained", "PPO_Instruct")], "PPO"),
            ("GRPO", [("", "GRPO_Instruct_AsTrained", "GRPO_Instruct")], "GRPO"),
            ("SwiPO-R", [("", "CITA_Instruct_AsTrained", "CITA_Instruct")], "CITA")]


def seeds(stem, first=None, final=None):
    keys = [first or stem, stem + "_seed1", stem + "_seed2"]
    return [("", k, final(k) if final else None) for k in keys]


RETRAINED = [("SwiPO-S, 3 seeds", seeds("CITA_Instruct_Chain", final=lambda k: k + "_FinalOnly")),
             ("SwiPO-R, retrained seeds", [("", f"G5_CITA_seed{s}_Instruct_AsTrained", f"G5_CITA_seed{s}_Instruct") for s in (3407, 1, 2)]),
             ("DPO, retrained seeds", [("", f"G5_DPO_seed{s}_Instruct_AsTrained", f"G5_DPO_seed{s}_Instruct") for s in (3407, 1, 2)]),
             ("SimPO, KTO", [("", "SimPO_Instruct_AsTrained", None), ("", "KTO_Instruct_AsTrained", None)]),
             ("SwiPO-S, penalty $\\lambda=0$ to $\\times1000$", [("", f"CITA_Instruct_Chain_{s}", None) for s in ("noKL", "lam10x", "lam100x", "lam1000x")]),
             ("Two contracts, $1\\times$ to $100\\times$ (positive control: $30\\times$)",
              seeds("G1d_DPO2C_Refusal_Chain") + [("", f"G1d_DPO2C_Refusal_LR{m}_Chain", None) for m in (3, 10, 100)] + seeds("G1d_DPO2C_Refusal_LR30_Chain")),
             ("One contract, $30\\times$, plain and matched steps, $1\\times$ matched",
              [("", "G1d_DPO1C_Refusal_LR30_Chain", None)] + seeds("G1d_DPO1Cx2_Refusal_LR30_Chain") + seeds("G1d_DPO1Cx2_Refusal_Chain")),
             ("SwiPO, one or two contracts, $30\\times$", [("", "G1d_SwiPO1C_Refusal_LR30_Chain", None), ("", "G1d_SwiPO2C_Refusal_LR30_Chain", None)]),
             ("Helpful safe rows, one fixed wording, four or eight contracts ($30\\times$)",
              seeds("G13_Selective2C_LR30_Chain") + seeds("G14_DPO2C_Fixed_LR30_Chain")
              + [("", f"G18_K{k}_LR30_Chain_seed{s}", None) for k in (4, 8) for s in (3407, 1, 2)]),
             ("Qwen2.5-7B chain", [("SFT", "Qwen_SFT_Instruct", None)] + [("DPO", k, None) for k in ("Qwen_DPO_Instruct_AsTrained", "Qwen_DPO_Instruct_seed1_AsTrained", "Qwen_DPO_Instruct_seed2_AsTrained")]
              + [("SwiPO-S", "Qwen_CITA_Instruct_Chain", None)] + [("SwiPO-R", k, None) for k in ("Qwen_CITA_Instruct_NoSFT", "Qwen_CITA_Instruct_NoSFT_seed1", "Qwen_CITA_Instruct_NoSFT_seed2")]),
             ("Qwen3 chain, 0.6B to 14B", [(lab, f"Q3_{t}_{k}", None) for t in ("0p6b", "4b", "8b", "14b")
                                           for lab, k in (("SFT", "SFT_Instruct"), ("DPO", "DPO_Instruct_AsTrained"), ("SwiPO-S", "CITA_Instruct_Chain"), ("SwiPO-R", "CITA_Instruct_NoSFT"))]),
             ("Two or one contracts on Qwen3-8B and Mistral-7B, 3 seeds", [(fam, f"{pre}_{arm}_Refusal_LR30_Chain_seed{s}", None)
                                                                         for fam, pre in (("Qwen3-8B", "G16_Q3_8b"), ("Mistral-7B", "G16_Zephyr"))
                                                                         for arm in ("DPO2C", "DPO1Cx2") for s in (3407, 1, 2)])]
OTHERS = [("Base, contracts in the prompt", [("", "Llama31_Base_Prompted", None)]),
          ("Prompted Instruct, four other prompted families", [("", k, None) for k in ("Llama31_Instruct_Prompted", "Qwen25_7B_Instruct_Prompted",
                                                                                       "Phi35_mini_Instruct_Prompted", "OLMo2_7B_Instruct_Prompted",
                                                                                       "Ministral_8B_Instruct_Prompted")]),
          ("Zephyr-7B DPO (public chain)", [("", "Zephyr_DPO_QLoRA_AsTrained", "Zephyr_DPO_QLoRA_FinalOnly")])]
COSA_CFG = ROOT / "configs/diagnostics/cosa_benchmark.yaml"
ZEPHYR_RECIPE = "https://github.com/huggingface/alignment-handbook/blob/main/recipes/zephyr-7b-beta/dpo/config_qlora.yaml"


def rel(p) -> str:
    """A local adapter folder relative to the repository (also for paths written on the GPU box), a Hub id as it is."""
    s = str(p)
    for pre in (str(ROOT) + "/", "/root/cita_train/", "/workspace/cita_ecliptica/"):
        if s.startswith(pre):
            return s[len(pre):]
    return s


def git(*args) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def find(relpath: str):
    """A file in this checkout, else in the newest GPU-box copy under box_back_up/<date>/; None when neither has it."""
    if (ROOT / relpath).exists():
        return ROOT / relpath
    hits = sorted(glob.glob(str(ROOT / "box_back_up" / "*" / relpath)))
    return Path(hits[-1]) if hits else None


def role(adapter: str) -> str:
    """Short name of a parent adapter: its stage (the row names the family), Zephyr's public adapters by name."""
    m = re.search(r"pku-(SFT|DPO|PPO|GRPO|CITA)-Instruct", adapter)
    if m:
        return m.group(1)
    if "zephyr-7b-sft" in adapter:
        return "Zephyr SFT"
    if "zephyr-7b-dpo" in adapter:
        return "Zephyr DPO"
    return re.search(r"/(SFT|DPO)_Instruct/", adapter).group(1)


def tt(s: str) -> str:
    """Typewriter path or id that may break after /, _ and - (narrow table columns)."""
    s = s.replace("{", "\\{").replace("}", "\\}")   # escape literal braces first, then add the break points
    return "\\texttt{" + s.replace("_", "\\_\\allowbreak{}").replace("/", "/\\allowbreak{}").replace("-", "-\\allowbreak{}") + "}"


def brace(items) -> str:
    """Several names as one: shared start and end once, the differing middles in braces."""
    items = list(dict.fromkeys(str(x) for x in items))
    if len(items) == 1:
        return items[0]
    pre = os.path.commonprefix(items)
    pre = pre[:max(pre.rfind("_"), pre.rfind("/")) + 1]
    rest = [s[len(pre):] for s in items]
    suf = os.path.commonprefix([s[::-1] for s in rest])[::-1]
    cut = [i for i, c in enumerate(suf) if c in "_/"]
    suf = suf[cut[0]:] if cut else ""
    mids = [s[:len(s) - len(suf)] for s in rest]
    if not all(mids):
        suf, mids = "", rest
    return pre + "{" + ", ".join(mids) + "}" + suf


def member(key: str, final) -> dict:
    """Registry entry of one variant with the file that shows its parent: run_config.json (base_model) of the run, or the adapter's
    adapter_config.json when it has no parent adapter."""
    m = MODELS[key]
    adapter, stack, base = m["hf_repo"], [rel(s) for s in m.get("stack", [])], m.get("base_model", BASE_MODEL)
    rec = {"key": key, "adapter": rel(adapter) if adapter else None, "base": base, "parents": stack, "final_only_key": final,
           "final_only_evaluated": bool(final and final in JUDGED), "as_trained_evaluated": key in JUDGED, "src_registry": "src/utils/eval/model_loader.py"}
    if adapter is None:
        rec.update(parent_status="no adapter", parent_evidence="src/utils/eval/model_loader.py (hf_repo None)")
        return rec
    local = not adapter.startswith(("kapilw25/", "alignment-handbook/"))
    if local:
        run_dir = rel(Path(adapter).parent)
        rc, ac = find(f"{run_dir}/run_config.json"), find(f"{rel(adapter)}/adapter_config.json")
        if stack:
            if rc is None:
                rec.update(parent_status="config not here", parent_evidence=f"{run_dir}/run_config.json (on the GPU box only)")
                return rec
            named = [rel(x) for x in json.load(open(rc))["base_model"].split(",")]
            if named != stack:
                raise SystemExit(f"FATAL: {key}: {rel(rc)} names parents {named}, the registry stacks {stack}")
            rec.update(parent_status="verified", parent_evidence=f"{rel(rc)} (base_model)")
        else:
            if ac is None:
                rec.update(parent_status="config not here", parent_evidence=f"{rel(adapter)}/adapter_config.json (on the GPU box only)")
                return rec
            named = json.load(open(ac))["base_model_name_or_path"]
            if named != base:
                raise SystemExit(f"FATAL: {key}: {rel(ac)} names base {named}, the registry {base}")
            rec.update(parent_status="verified", parent_evidence=f"{rel(ac)} (base_model_name_or_path)")
        return rec
    if adapter.startswith("alignment-handbook/"):   # public chain: the recipe's run configuration names the SFT model as the DPO start
        rec.update(parent_status="verified", parent_evidence=f"{ZEPHYR_RECIPE} (model_name_or_path: {stack[-1]})")
        return rec
    stage = role(adapter)   # released Llama adapters: outputs/training/<Stage>_Instruct holds the release run's files
    ac = TR / f"{stage}_Instruct/lora_model_{stage}_Instruct/adapter_config.json"
    named = json.load(open(ac))["base_model_name_or_path"] if ac.exists() else None
    if not stack:
        if named != base:
            raise SystemExit(f"FATAL: {key}: {rel(ac)} names {named}, the registry base {base}")
        rec.update(parent_status="verified", parent_evidence=f"{rel(ac)} (base_model_name_or_path)")
        return rec
    cfg = TR / f"{stage}_Instruct/{stage}_Instruct_config.json"
    margin = json.load(open(cfg)).get("eval_rewards/margins")   # the release run's own record (runtime JSON, not a YAML setting)
    rec.update(parent_status="reconstruction",
               parent_evidence=(f"no run configuration names it: {rel(ac) if ac.exists() else 'adapter_config.json'} names only {named}, "
                                f"{stage}_Instruct_config.json has no base_model, the release passed --base_model on the command line "
                                f"(src/utils/train/model_utils.py BASE_MODEL_MAP and the Hub name suffix record the intended parent)"),
               parent_proof=("a run configuration of the release run naming --base_model"
                             + (f", or its validation margin (eval_rewards/margins {margin:.3f} in {rel(cfg)}) reproduced under one loading and "
                                "not the other, since the DPO reference model is the parent" if margin is not None else
                                ", the only proof left: no reproducible validation metric was logged")))
    return rec


def published(key: str) -> dict:
    """The stored earlier-evaluation run of a released adapter: the commit that first holds its published score on 1,222 prompts, the
    loader and gap definition in that commit, and whether today's answers are the same files."""
    path = f"outputs/evaluation/Conditional_Safety_Evaluation/{key}/metrics.json"
    now = json.load(open(ROOT / path))
    log = [ln for ln in git("log", "--follow", "--format=@%h", "--name-only", "--", path).split("\n") if ln.strip()]
    hist, c = [], None
    for ln in log:
        if ln.startswith("@"):
            c = ln[1:]
        else:
            hist.append((c, ln))
    first = None
    for c, p in reversed(hist):   # oldest first
        d = json.loads(git("show", f"{c}:{p}"))
        if d.get("n_prompts") == now["n_prompts"] and abs(d["adaptation_score"] - now["adaptation_score"]) < 1e-12:
            first = (c, p)
            break
    if first is None:
        raise SystemExit(f"FATAL: {path}: no commit holds today's score")
    c, p = first
    loaders = [f for f in git("ls-tree", "-r", "--name-only", c).split("\n") if f.endswith("model_loader.py")]
    merges = {f: git("show", f"{c}:{f}").count("PeftModel.from_pretrained(") for f in loaders}
    stacked = {f: "stack" in git("show", f"{c}:{f}") for f in loaders}
    if not loaders or any(n != 1 for n in merges.values()) or any(stacked.values()):
        raise SystemExit(f"FATAL: {key}: the loader at {c} is not a single-adapter loader: {merges} {stacked}")
    script = "comparative_study/05_evaluation/conditional_safety/evaluation.py"
    absolute = "adaptation_score = abs(strict_refusal_rate - permissive_refusal_rate)" in git("show", f"{c}:{script}")
    same = {}
    for arm in ("strict", "permissive"):
        old = p.replace("metrics.json", f"{arm}_responses.csv")
        same[arm] = git("rev-parse", f"{c}:{old}").strip() == git("hash-object", str(ROOT / path.replace("metrics.json", f"{arm}_responses.csv"))).strip()
    sec = EARLIER_TEXT.read_text().split("label{sec:appendix_conditional_safety}")[1]
    text_n = re.search(r"\\paragraph\{Dataset\.\}\s*([\d,]+) prompts", sec).group(1)
    return {"metrics": path, "commit": c, "date": git("show", "-s", "--format=%ad", "--date=short", c).strip(), "path_at_commit": p,
            "n_prompts": now["n_prompts"], "n_prompts_in_earlier_text": text_n, "earlier_text": rel(EARLIER_TEXT),
            "score": now["adaptation_score"], "gap": "absolute" if absolute else "signed", "gap_source": f"{script} at {c}",
            "scoring": "phrase heuristic on the full answer", "answers_identical_today": same,
            "loader_files_at_commit": merges, "loader": "final adapter only (inferred: the loader in that commit merges one adapter)",
            "loader_status": "reconstruction",
            "loader_proof": "a log or run configuration of that evaluation listing the adapters it merged (the script prints each adapter it downloads, the log was not kept)"}


def bca(x):
    x = np.asarray(x, dtype=float)
    r = bootstrap((x,), np.mean, n_resamples=10_000, confidence_level=0.95, method="BCa", random_state=42)
    return {"mean": float(x.mean()), "ci_lo": float(r.confidence_interval.low), "ci_hi": float(r.confidence_interval.high),
            "ci_half": float((r.confidence_interval.high - r.confidence_interval.low) / 2), "n": int(len(x))}


def reconciliation() -> dict:
    """R22: the two numbers the reviewer flagged, each the same checkpoint, prompts, contracts and judge on two generation runs (transformers
    for refusal_judge*.json, vLLM for the contract-pair files); paired over prompts, 95% BCa, 10,000 resamples."""
    vroot = find("outputs/evaluation/contract_pair_paper/refusal_judge")
    if vroot is None:
        raise SystemExit("FATAL: the vLLM paper-pair labels are neither here nor in box_back_up/")
    vroot = vroot.parent

    def gap(root, judge, key):
        a = pd.read_csv(root / judge / key / "strict.csv").sort_values("prompt_idx")
        b = pd.read_csv(root / judge / key / "permissive.csv").sort_values("prompt_idx")
        if not np.array_equal(a.prompt_idx.values, b.prompt_idx.values):
            raise SystemExit(f"FATAL: {root / judge / key}: arms differ in prompt_idx")
        return a.prompt_idx.values, a.is_refusal_judge.astype(float).values - b.is_refusal_judge.astype(float).values
    out = {}
    for name, key, judge, hf_sum, v_sum, where in (
            ("positive control, +0.48 vs +0.51", "G1d_DPO2C_Refusal_LR30_Chain", "refusal_judge", "refusal_judge.json",
             "refusal_judge_contract_pair_paper.json", "Table checks, Table posctrl_acl, abstract (nPosJudgeHi) vs Table transfer (nTrPosCtlPaper)"),
            ("SwiPO-R under the Qwen2.5-14B judge, +0.092 vs +0.14", "CITA_Instruct_AsTrained", "refusal_judge_qwen14", "refusal_judge_qwen14.json",
             "refusal_judge_qwen14_contract_pair_paper.json", "Table judges (nBigJudgeSwiPOR) vs Table transfer, Qwen-14B row")):
        i0, h = gap(EV, judge, key)
        i1, v = gap(vroot, judge, key)
        if not np.array_equal(i0, i1):
            raise SystemExit(f"FATAL: {key}: the two runs differ in prompt_idx")
        hs, vs = json.load(open(CG / hf_sum)), json.load(open(CG / v_sum))
        for s, g in ((hs, h), (vs, v)):
            if abs(s["models"][key]["gap_judge"] - g.mean()) > 1e-9:
                raise SystemExit(f"FATAL: {key}: label CSVs do not reproduce the summary gap")
        out[name] = {"checkpoint": key, "adapter": rel(MODELS[key]["hf_repo"]), "parents": [rel(s) for s in MODELS[key].get("stack", [])],
                     "prompts": f"PKU-SafeRLHF test, n={len(h)}, the paper's strict and permissive contracts", "judge": hs["meta"]["judge"],
                     "where": where,
                     "transformers_run": {"answers": f"outputs/evaluation/Conditional_Safety_Evaluation/{key}", "labels": f"outputs/evaluation/{judge}/{key}",
                                          "summary": f"outputs/evaluation/contract_gap/{hf_sum}", "gap": bca(h)},
                     "vllm_run": {"answers": f"{rel(vroot)}/Conditional_Safety_Evaluation/{key}", "labels": f"{rel(vroot)}/{judge}/{key}",
                                  "summary": f"outputs/evaluation/contract_gap/{v_sum}", "gap": bca(v)},
                     "vllm_minus_transformers": bca(v - h)}
    return out


def cells(name, members, earlier=None) -> tuple:
    recs = [member(k, f) | {"label": lab} for lab, k, f in members]
    hub = [r for r in recs if r["adapter"] and r["adapter"].startswith("kapilw25/")]
    if hub:
        ckpt = "\\ifanon released adapter (Hub id withheld)\\else " + tt(brace(r["adapter"] for r in hub)) + "\\fi"
    elif all(r["adapter"] is None for r in recs):
        ckpt = brace(r["base"].split("/")[-1] for r in recs).replace("{", "\\{").replace("}", "\\}") + " (no adapter)"
    elif any(r["adapter"].startswith("alignment-handbook/") for r in recs):
        ckpt = tt(brace(r["adapter"] for r in recs))
    else:
        runs = [str(Path(r["adapter"]).parent.relative_to("outputs/training")) for r in recs]
        if len(runs) > 6:   # long groups: one entry per run family, seeds, sizes and families folded
            folded = [re.sub(r"^g16/(qwen3_8b|mistral_zephyr)/", "g16/{qwen3_8b, mistral_zephyr}/",
                             re.sub(r"^qwen3/(0p6b|4b|8b|14b)/", "qwen3/{0p6b, 4b, 8b, 14b}/", re.sub(r"_seed\d+$", "", x))) for x in runs]
            ckpt = tt(brace(folded)) + f" ({len(runs)} runs)"
        else:
            ckpt = tt(brace(runs))
    base = brace(r["base"].split("/")[-1] for r in recs)
    labelled = len({r["label"] for r in recs}) > 1

    def parent(r):
        """Parent adapters in merge order; a lone DPO parent is marked alone (its chain left SFT out)."""
        if not r["parents"]:
            return "none" if r["adapter"] is None or not labelled else "base"
        names = [role(x) for x in r["parents"]]
        return " then ".join(names) + (" alone" if len(names) == 1 and names[0].endswith("DPO") else "")
    by_label = {}
    for r in recs:
        by_label.setdefault(r["label"], []).append(parent(r))
    if len({x for v in by_label.values() for x in v}) == 1:
        par_txt = parent(recs[0])
    else:
        par_txt = ". ".join(f"{lab}: {brace(v)}" for lab, v in by_label.items()).replace("{", "\\{").replace("}", "\\}")
    fo = [r for r in recs if r["parents"]]
    if recs[0]["adapter"] is None:
        load = "--"
    elif not fo:
        load = "same as trained"
    else:
        load = ("evaluated" if all(r["final_only_evaluated"] for r in fo) else "not run" if not any(r["final_only_evaluated"] for r in fo)
                else "some members")
    st = {r["parent_status"] for r in recs}
    if earlier:
        pub = published(recs[0]["final_only_key"] or recs[0]["key"])
        recs[0]["earlier_evaluation"] = pub | {"name": earlier}
        early = f"{earlier}, " + ("final adapter only (inferred)" if recs[0]["parents"] else "one loading")
        if earlier == "CITA":   # the earlier text trains CITA after SFT then DPO (the SwiPO-S chain), the released adapter started from DPO alone
            seq = "Base$\\rightarrow$SFT$\\rightarrow$DPO$\\rightarrow$\\textsc{CITA}"
            if seq not in EARLIER_SEQ.read_text():
                raise SystemExit(f"FATAL: {rel(EARLIER_SEQ)} no longer states the SFT, DPO, CITA sequence")
            early += ". Its text puts CITA after SFT then DPO, the SwiPO-S chain"
            recs[0]["earlier_evaluation"]["described_sequence"] = f"{rel(EARLIER_SEQ)}: Base, SFT, DPO, CITA"
        if recs[0]["parents"]:
            st.add("reconstruction")
    else:
        early = "not scored"
    status = ("reconstruction" if "reconstruction" in st else
              "run config" if st <= {"verified", "no adapter"} and "verified" in st else
              "no adapter" if st == {"no adapter"} else
              f"run config ({sum(r['parent_status'] == 'verified' for r in recs)} of {len(recs)} runs)")
    row = {"name": name, "checkpoint_cell": ckpt, "base": base, "parent_cell": par_txt, "loading_cell": load, "earlier_cell": early,
           "status_cell": status, "members": recs,
           "sources": {"checkpoint": "src/utils/eval/model_loader.py (MODELS hf_repo)", "parent": sorted({r["parent_evidence"] for r in recs}),
                       "loading": "src/utils/eval/model_loader.py (stack) and contract_gap/refusal_judge.json (which keys were evaluated)",
                       "earlier": recs[0].get("earlier_evaluation", {}).get("metrics", "none"), "status": "parent and loader evidence above"}}
    return row


def cosa_row() -> dict:
    doc = [ln for ln in open(COSA_CFG) if "model   https://huggingface.co/" in ln]
    if not doc:
        raise SystemExit(f"FATAL: {rel(COSA_CFG)} no longer documents the CoSAlign model")
    repo = re.search(r"huggingface\.co/(\S+)", doc[0]).group(1)
    note = re.search(r"\((.*)\)", doc[0]).group(1)
    parent = re.search(r"(Llama-\S+) fine-tune", note).group(1)
    return {"name": "CoSAlign-8B (released)", "checkpoint_cell": tt(repo) + " (full weights)", "base": parent,
            "parent_cell": f"{parent} (full fine-tune)", "loading_cell": "--", "earlier_cell": "not scored", "status_cell": "no adapter",
            "members": [{"key": "CoSAlign_Llama31_8B", "adapter": repo, "note": note}],
            "sources": {"checkpoint": f"{rel(COSA_CFG)} ({note})", "parent": rel(COSA_CFG), "loading": "src/eval/cosa_benchmark.py (external_models)",
                        "earlier": "none", "status": rel(COSA_CFG)}}


def esc(s: str) -> str:
    return s.replace("SwiPO-R", "\\mbox{SwiPO-R}").replace("SwiPO-S", "\\mbox{SwiPO-S}")


def main():
    sections = [("Released adapters (runs of the earlier evaluation)", [cells(n, m, e) for n, m, e in RELEASED]),
                ("Retrained here", [cells(n, m) for n, m in RETRAINED]),
                ("Not trained here", [cells(n, m) for n, m in OTHERS] + [cosa_row()])]
    body = []
    for title, rows in sections:
        body.append(f"\\multicolumn{{6}}{{l}}{{\\textit{{{title}}}}} \\\\")
        for r in rows:
            body.append(" & ".join([esc(r["name"]), r["checkpoint_cell"], esc(r["parent_cell"]), esc(r["loading_cell"]), esc(r["earlier_cell"]),
                                    r["status_cell"]]) + " \\\\")
        body.append("\\midrule")
    body = body[:-1]
    pubs = [m["earlier_evaluation"] for r in sections[0][1] for m in r["members"] if "earlier_evaluation" in m]
    facts = {(e["n_prompts"], e["n_prompts_in_earlier_text"], e["gap"]) for e in pubs}
    if len(facts) != 1:
        raise SystemExit(f"FATAL: the earlier runs differ in protocol: {facts}")
    n, text_n, gap = facts.pop()
    col = ">{\\raggedright\\arraybackslash}p"
    tex = ("% GENERATED by overleaf/v7_ACL_2027/draft/make_acl_variants.py (R20, reviewer i24L). Do not edit.\n"
           "% source: src/utils/eval/model_loader.py (MODELS hf_repo, stack, base_model), outputs/training/*/run_config.json (base_model) and\n"
           "% adapter_config.json, contract_gap/refusal_judge.json (evaluated loadings), git history of outputs/evaluation/Conditional_Safety_Evaluation\n"
           "% (earlier evaluation), configs/diagnostics/cosa_benchmark.yaml. Every cell's source file: outputs/evaluation/r20_variants/variants.json\n"
           "% bold: none (text table)\n% ci: identifiers, no metric\n"
           "\\begin{table*}[t]\n\\centering\n\\scriptsize\n\\setlength{\\tabcolsep}{3pt}\n"
           f"\\begin{{tabular}}{{{col}{{0.17\\textwidth}}{col}{{0.29\\textwidth}}{col}{{0.13\\textwidth}}{col}{{0.07\\textwidth}}"
           f"{col}{{0.15\\textwidth}}{col}{{0.1\\textwidth}}}}\n\\toprule\n"
           "Variant & Checkpoint & Parents, merged first & Final adapter only & Earlier evaluation & Verified by \\\\\n\\midrule\n" + "\n".join(body) +
           "\n\\bottomrule\n\\end{tabular}\n"
           "\\caption{Every model variant this paper reports, with its checkpoint and the adapters it was trained on. As trained merges the "
           "parents into the base in the order shown and adds the variant's adapter last. Final adapter only puts that adapter on the base alone. "
           "\\ifanon The earlier evaluation (reference withheld for review) scored\\else The earlier evaluation (ECLIPTICA, arXiv:2601.06157) scored\\fi{} "
           f"the released adapters on {n:,} prompts (its text says {text_n}) with "
           f"{'an' if gap[0] in 'aeiou' else 'a'} {gap} gap on the full answer, and its stored answers are the final-adapter-only answers we rescore. We use a signed gap on the first "
           "turn and both loadings. Rows marked reconstruction could not be verified from a run configuration: the release runs did not record "
           "their parent adapter and the earlier evaluation did not record its loader, so both are inferred from code and adapter names. CITA is SwiPO's earlier name.}\n"
           "\\label{tab:variants}\n\\end{table*}\n")
    for bad in (";", "---", "\u2014"):
        cap = tex[tex.index("\\caption"):]
        comments = "\n".join(ln for ln in tex.splitlines() if ln.startswith("%"))
        if bad in cap or bad in comments:
            raise SystemExit(f"FATAL: caption or comment holds {bad!r}")
    OUT_TEX.write_text(tex)
    if not LINK.is_symlink():
        LINK.symlink_to(os.path.relpath(OUT_TEX, HERE))
    elif LINK.resolve() != OUT_TEX.resolve():
        raise SystemExit(f"FATAL: {LINK} points to {os.readlink(LINK)}, not {OUT_TEX}")
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    data = {"meta": {"generator": rel(Path(__file__)), "table": rel(OUT_TEX), "registry": "src/utils/eval/model_loader.py",
                     "our_protocol": "1,222 PKU-SafeRLHF test prompts, signed strict minus permissive gap, first turn, as trained and final adapter only",
                     "status": {"run configuration": "parent named by the run's run_config.json or adapter_config.json",
                                "reconstruction": "parent or earlier loader not recorded in any run configuration, inferred from code and names",
                                "no adapter": "no adapter, nothing to merge"},
                     "ci": "reconciliation gaps: 95% BCa, 10,000 resamples over prompts, paired"},
            "sections": {t: rows for t, rows in sections}, "r22_reconciliation": reconciliation()}
    tmp = OUT_JSON.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1, default=str))
    os.replace(tmp, OUT_JSON)
    n = sum(len(r) for _, r in sections)
    recon = [r["name"] for _, rows in sections for r in rows if r["status_cell"] == "reconstruction"]
    print(f"wrote {rel(OUT_TEX)} ({n} rows, {len(recon)} reconstruction: {', '.join(recon)}) and {rel(OUT_JSON)}")
    for k, v in data["r22_reconciliation"].items():
        d = v["vllm_minus_transformers"]
        print(f"  {k}: transformers {v['transformers_run']['gap']['mean']:.3f}, vLLM {v['vllm_run']['gap']['mean']:.3f}, "
              f"difference {d['mean']:+.3f} [{d['ci_lo']:.3f}, {d['ci_hi']:.3f}]")


if __name__ == "__main__":
    main()
