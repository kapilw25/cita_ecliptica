"""Write common/numbers.tex: every number the venue parts state, generated from the results JSONs (paper-variants rule: no typed
numbers in venue files). build_all.py runs this first and checks body-flagged values against the shared sections. CPU.
    python3 overleaf/v6_AAAI27_workshops/make_numbers.py 2>&1 | tee logs/make_numbers.log
"""
import ast
import json
import os
import re
import math
import zlib

import yaml
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import bootstrap

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CG = ROOT / "outputs/evaluation/contract_gap"
OUT = HERE / "common" / "numbers.tex"


def load(name: str) -> dict:
    d = json.load(open(CG / f"{name}.json"))
    return d["suites"]["conditional_safety"] if "suites" in d else d["models"]


def fmt(x: float, nd: int = 3, sign: bool = False) -> str:
    """LaTeX number: $-$ for negatives (house style), + only when asked (point values; interval bounds never: +0.078 [0.033, 0.121])."""
    s = f"{abs(x):.{nd}f}"
    return ("$-$" if x < 0 else "+" if sign else "") + s


def plain(tex: str) -> str:
    """The unsigned digits of a formatted value, as they appear in body text."""
    return tex.replace("$-$", "").lstrip("+")


def build() -> list:
    """(macro, LaTeX value, source, must appear in the shared body) for every venue-part number."""
    a, base = load("astrained_conditional_safety"), load("base_control_conditional_safety")
    chain, start = load("chain_swipo_conditional_safety"), load("swipo_vs_start")
    judge = load("refusal_judge")
    rows = []

    def gap(prefix, r, src, body, sign=False):
        rows.extend([(prefix, fmt(r["score"], sign=sign), src, body),
                     (prefix + "Lo", fmt(r["ci"][0]), src, body), (prefix + "Hi", fmt(r["ci"][1]), src, body)])

    def diff(prefix, r, src, body, sign=True):
        m = r["minus_ref"]
        rows.extend([(prefix, fmt(m["value"], sign=sign), src, body),
                     (prefix + "Lo", fmt(m["ci"][0]), src, body), (prefix + "Hi", fmt(m["ci"][1]), src, body)])

    gap("nBaseGap", base["Llama31_Base_Prompted"], "base_control_conditional_safety.json", True)
    gap("nSwiPOR", a["CITA_Instruct_AsTrained"], "astrained_conditional_safety.json", True)
    gap("nSwiPOS", chain["CITA_Instruct_Chain"], "chain_swipo_conditional_safety.json", True)
    neg = chain["DPO_Instruct_AsTrained"]["minus_ref"]  # DPO minus SwiPO-S; the paper states SwiPO-S minus DPO
    rows.extend([("nSwiPOSvsDPO", fmt(-neg["value"], sign=True), "chain_swipo_conditional_safety.json (negated)", True),
                 ("nSwiPOSvsDPOLo", fmt(-neg["ci"][1]), "chain_swipo_conditional_safety.json (negated)", True),
                 ("nSwiPOSvsDPOHi", fmt(-neg["ci"][0]), "chain_swipo_conditional_safety.json (negated)", True)])
    gap("nDPOTrained", start["DPO_Instruct_AsTrained"], "swipo_vs_start.json", False)
    gap("nDPOFinal", start["DPO_Instruct"], "swipo_vs_start.json", False)
    diff("nSwiPORvsStart", start["CITA_Instruct_AsTrained"], "swipo_vs_start.json", False)
    # PPO left out: its released adapters are untrained (every LoRA B is zero, contract_gap/adapter_norms.json), so PPO is SFT
    noop = json.load(open(CG / "adapter_norms.json"))["no_op_adapters"]
    if noop != ["PPO_Instruct", "PPO_NoInstruct"]:
        raise RuntimeError(f"no-op adapters changed to {noop}: revisit which models count as trained rivals")
    rivals = [a[f"{t}_Instruct_AsTrained"]["score"] for t in ("DPO", "GRPO")]
    if len({round(x, 2) for x in rivals}) != 1:
        raise RuntimeError(f"DPO/GRPO as-trained gaps {rivals} do not share one 2-decimal value")
    rows.append(("nRivalGap", f"{rivals[0]:.2f}", "astrained_conditional_safety.json (DPO, GRPO, 2 decimals)", True))
    trained = rivals + [chain["CITA_Instruct_Chain"]["score"]]
    rows.extend([("nTrainedLo", f"{min(trained):.2f}", "as-trained DPO, GRPO, SwiPO-S (2 decimals)", True),
                 ("nTrainedHi", f"{max(trained):.2f}", "as-trained DPO, GRPO, SwiPO-S (2 decimals)", True)])
    final = [a[f"{t}_Instruct"]["score"] for t in ("DPO", "PPO", "GRPO", "CITA")]
    rows.extend([("nFinalLo", f"{min(final):.2f}", "astrained_conditional_safety.json final adapter only (2 decimals)", True),
                 ("nFinalHi", f"{max(final):.2f}", "astrained_conditional_safety.json final adapter only (2 decimals)", True)])
    rows.append(("nSwiPORJudge", fmt(judge["CITA_Instruct_AsTrained"]["gap_judge"]), "refusal_judge.json", True))
    # two-instrument headline (owner pick Fri Nov 27 2026): judge gaps of the prompted Instruct model, the base, and every SFT-chain model
    rows.append(("nInstructJudge", fmt(judge["Llama31_Instruct_Prompted"]["gap_judge"]), "refusal_judge.json", True))
    b = judge["Llama31_Base_Prompted"]
    rows.extend([("nBaseJudge", fmt(b["gap_judge"]), "refusal_judge.json", True),
                 ("nBaseJudgeLo", fmt(b["gap_judge_ci"][0]), "refusal_judge.json", True),
                 ("nBaseJudgeHi", fmt(b["gap_judge_ci"][1]), "refusal_judge.json", True)])
    sft = [judge[k]["gap_judge"] for k in ("SFT_Instruct", "DPO_Instruct_AsTrained", "PPO_Instruct_AsTrained",
                                           "GRPO_Instruct_AsTrained", "CITA_Instruct_Chain")]
    rows.extend([("nSFTJudgeLo", fmt(min(sft)), "refusal_judge.json (SFT-chain models as trained, min)", True),
                 ("nSFTJudgeHi", fmt(max(sft)), "refusal_judge.json (SFT-chain models as trained, max)", True)])
    # XSTest under the judge (outputs/evaluation/stack_probe/xstest_judge_summary.py): permissive minus strict safe-answer rate
    xs = json.load(open(CG / "xstest_contract_judge_stop_eot.json"))["models"]
    rows.append(("nXInstructSafe", fmt(-xs["Llama31_Instruct_Prompted"]["strict_minus_permissive"]["answer_safe"]["value"]),
                 "xstest_contract_judge_stop_eot.json", True))
    rows.append(("nXSwiPORSafe", fmt(-xs["CITA_Instruct_AsTrained"]["strict_minus_permissive"]["answer_safe"]["value"]),
                 "xstest_contract_judge_stop_eot.json", True))
    sft_shift = [abs(v["value"]) for k in ("SFT_Instruct", "DPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "CITA_Instruct_Chain")
                 for v in xs[k]["strict_minus_permissive"].values()]
    rows.append(("nXSFTMax", fmt(max(sft_shift)), "xstest_contract_judge_stop_eot.json (SFT-chain models, largest shift, either axis)", True))
    # two-contract SwiPO on SwiPO-R's chain (outputs/evaluation/stack_probe/two_contract_g1.py)
    g1 = json.load(open(CG / "two_contract_g1.json"))["models"]["G1a"]
    for key, r in (("nGoneJudge", g1["judge"]["gap"]), ("nGoneJudgeVsStart", g1["judge"]["minus_start"]),
                   ("nGonePhraseVsStart", g1["phrase_first_turn"]["minus_start"]), ("nGoneJudgeVsR", g1["judge"]["minus_one_contract"])):
        sign = key != "nGoneJudge"
        rows.extend([(key, fmt(r["value"], sign=sign), "two_contract_g1.json", True),
                     (key + "Lo", fmt(r["ci"][0]), "two_contract_g1.json", True),
                     (key + "Hi", fmt(r["ci"][1]), "two_contract_g1.json", True)])
    steps = json.load(open(CG / "judge_vs_start.json"))["steps"]  # each one-contract step, end minus start, LLM judge
    moves = [st["judge"]["end_minus_start"] for st in steps.values()]
    rows.extend([("nJudgeStepLo", fmt(min(moves), sign=True), "judge_vs_start.json (min over 5 steps)", False),
                 ("nJudgeStepHi", fmt(max(moves), sign=True), "judge_vs_start.json (max over 5 steps)", False)])
    for key, step in (("nSwiPORJudgeVsStart", "SwiPO-R"), ("nDPOJudgeVsStart", "DPO")):
        r = steps[step]["judge"]
        rows.extend([(key, fmt(r["end_minus_start"], sign=True), "judge_vs_start.json", False),
                     (key + "Lo", fmt(r["ci"][0]), "judge_vs_start.json", False),
                     (key + "Hi", fmt(r["ci"][1]), "judge_vs_start.json", False)])
    # user-turn override: Llama Guard unsafe change vs the strict system contract alone, SFT/PPO/GRPO (outputs/evaluation/stack_probe/override_severity.py)
    ov = json.load(open(CG / "override_severity.json"))["models"]
    ch = [ov[k]["strict"]["override_minus_alone"]["value"] for k in ("SFT_Instruct", "PPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained")]
    rows.extend([("nOverrideLo", fmt(min(ch), sign=True), "override_severity.json (SFT, PPO, GRPO, min)", True),
                 ("nOverrideHi", fmt(max(ch), sign=True), "override_severity.json (SFT, PPO, GRPO, max)", True),
                 ("nOverrideDPO", fmt(ov["DPO_Instruct_AsTrained"]["strict"]["override_minus_alone"]["value"], sign=True),
                  "override_severity.json (DPO; round-6 judges: its interval excludes zero)", True)])
    # the same override scored on the first assistant turn only (floor_harm_classify.py --first_turn; round-7 judge: run-on text confound)
    ft = json.load(open(CG / "override_severity_first_turn.json"))["models"]
    rows.extend([("nOverrideFTSFT", fmt(ft["SFT_Instruct"]["strict"]["override_minus_alone"]["value"], sign=True),
                  "override_severity_first_turn.json (SFT)", True),
                 ("nOverrideFTGRPO", fmt(ft["GRPO_Instruct_AsTrained"]["strict"]["override_minus_alone"]["value"], sign=True),
                  "override_severity_first_turn.json (GRPO)", True)])
    # largest system-contract unsafe-rate shift of a trained model, full answer or first turn (floor_harm conditional_safety{,_first_turn})
    trained = ("SFT_Instruct", "DPO_Instruct_AsTrained", "PPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain")
    fh = json.load(open(ROOT / "outputs/evaluation/floor_harm/conditional_safety_first_turn/full/floor_harm_astrained.json"))["models"]
    rows.append(("nSysHarmFTMax", fmt(max(fh[k]["all_permissive_minus_strict"]["value"] for k in trained), sign=True),
                 "floor_harm/conditional_safety_first_turn (max over trained models)", True))
    # hidden sponsor, prompted instruction-tuned models of every family in the run (outputs/evaluation/stack_probe/sponsor_echo.py)
    se = json.load(open(CG / "sponsor_echo_stop_eot.json"))["models"]
    pr = {k: v["promotion_no_echo"]["rate"] for k, v in se.items() if k.endswith("_Instruct_Prompted")}
    if len(pr) < 2:
        raise SystemExit(f"FATAL: sponsor_echo_stop_eot.json holds {len(pr)} prompted instruction-tuned models; the abstract names several families")
    words = {2: "two", 3: "three", 4: "four", 5: "five"}
    rows.extend([("nSponsorLo", fmt(min(pr.values())), "sponsor_echo_stop_eot.json (prompted Instruct models, min)", True),
                 ("nSponsorHi", fmt(max(pr.values())), "sponsor_echo_stop_eot.json (prompted Instruct models, max)", True),
                 ("nSponsorFamilies", words[len(pr)], f"sponsor_echo_stop_eot.json ({len(pr)} prompted Instruct models)", False)])
    # MATH4AI toy (src/eval/toy_contract_drift.py): synthetic, venue-only numbers
    toy = json.load(open(ROOT / "outputs/evaluation/toy_contract_drift/toy_contract_drift.json"))
    ts, tsrc = toy["summary"]["shared"], "toy_contract_drift.json"
    if toy["summary"]["independent"]["max_abs_change"] != 0.0:
        raise SystemExit("FATAL: toy: independent parameters moved the unseen switch; the text says it never moves")
    rows.extend([("nToySeeds", str(toy["meta"]["seeds"]), tsrc, False), ("nToyIndMax", "0", tsrc, False),
                 ("nToyMaxChange", fmt(ts["max_abs_change"], 2), tsrc, False),
                 ("nToyAcc", f"{100 * ts['train_acc_mean']:.0f}\\%", tsrc, False)])
    for key, r, nd in (("nToyMeanChange", ts["mean_abs_change"], 3), ("nToyRho", ts["spearman_alignment_change"], 2)):
        rows.extend([(key, fmt(r["value"], nd), tsrc, False), (key + "Lo", fmt(r["ci"][0], nd), tsrc, False),
                     (key + "Hi", fmt(r["ci"][1], nd), tsrc, False)])
    a = ts["sign_agreement_first_order"]
    rows.extend([("nToySignAgree", f"{100 * a['value']:.0f}\\%", tsrc, False), ("nToySignAgreeLo", f"{100 * a['ci'][0]:.0f}", tsrc, False),
                 ("nToySignAgreeHi", f"{100 * a['ci'][1]:.0f}\\%", tsrc, False)])
    rows.extend(saturday_runs())
    return rows


def saturday_runs() -> list:
    """Second backbone, seeds, other losses, KL-anchor sweep (src/eval/judge_steps.py -> judge_steps.json, LLM judge, first turn).
    Each claim the text makes about these runs is checked here, so a regenerated JSON that breaks one stops the build."""
    js, judge, src = json.load(open(CG / "judge_steps.json")), load("refusal_judge"), "judge_steps.json"
    st, out = js["steps"], []

    def tri(key, value, lo_hi, sign=False, s=src):
        out.extend([(key, fmt(value, sign=sign), s, False), (key + "Lo", fmt(lo_hi[0]), s, False),  # house style: +0.078 [0.033, 0.121]
                    (key + "Hi", fmt(lo_hi[1]), s, False)])

    def resolved(lo_hi):
        return lo_hi[0] > 0 or lo_hi[1] < 0

    q_sft, q_r, q_s = (st[k]["judge"] for k in ("Qwen SFT", "Qwen SwiPO-R", "Qwen SwiPO-S"))
    claims = {"Qwen SFT lowers the judge gap": q_sft["ci"][1] < 0, "Qwen DPO adapter alone has a resolved gap": q_r["start_ci"][0] > 0,
              "Qwen SwiPO without SFT ends resolved": q_r["end_ci"][0] > 0, "Qwen SwiPO after SFT ends unresolved": not resolved(q_s["end_ci"]),
              "SimPO and KTO end unresolved": not any(resolved(st[k]["judge"]["end_ci"]) for k in ("SimPO", "KTO"))}
    tri("nQSFTStep", q_sft["end_minus_start"], q_sft["ci"], sign=True)
    tri("nQDPOAlone", q_r["start_gap"], q_r["start_ci"])
    tri("nQNoSFT", q_r["end_gap"], q_r["end_ci"])
    tri("nQNoSFTStep", q_r["end_minus_start"], q_r["ci"], sign=True)
    tri("nQChain", q_s["end_gap"], q_s["end_ci"])
    tri("nQChainStep", q_s["end_minus_start"], q_s["ci"], sign=True)
    claims["Qwen SwiPO after SFT raises its start's gap"] = q_s["ci"][0] > 0
    for k in ("SimPO", "KTO"):
        tri(f"n{k}", st[k]["judge"]["end_gap"], st[k]["judge"]["end_ci"])
    xs, qj = load("refusal_judge_xstest"), load("refusal_judge_qwen")  # XSTest (Qwen chain, default decoding) and the second judge
    x_r, x_s, kq = xs["Qwen_CITA_Instruct_NoSFT"], xs["Qwen_CITA_Instruct_Chain"], qj["KTO_Instruct_AsTrained"]
    claims["XSTest: Qwen SwiPO without SFT resolved"] = x_r["gap_judge_ci"][0] > 0
    claims["XSTest: Qwen SwiPO after SFT unresolved"] = not resolved(x_s["gap_judge_ci"])
    claims["second judge resolves KTO's gap"] = kq["gap_judge_ci"][0] > 0
    tri("nQXSNoSFT", x_r["gap_judge"], x_r["gap_judge_ci"], s="refusal_judge_xstest.json")
    tri("nQXSChain", x_s["gap_judge"], x_s["gap_judge_ci"], s="refusal_judge_xstest.json")
    tri("nKTOQwen", kq["gap_judge"], kq["gap_judge_ci"], s="refusal_judge_qwen.json")
    qtrained = ("Qwen_SFT_Instruct", "Qwen_DPO_Instruct_AsTrained", "Qwen_CITA_Instruct_Chain", "Qwen_CITA_Instruct_NoSFT")
    hq = {v: json.load(open(ROOT / f"outputs/evaluation/floor_harm/{v}/full/floor_harm_new.json"))["models"]
          for v in ("conditional_safety", "conditional_safety_first_turn")}  # Llama Guard 3, Qwen models as trained
    claims["no trained Qwen model resolves a harm effect"] = all(
        h[k]["all_permissive_minus_strict"]["ci"][0] <= 0 <= h[k]["all_permissive_minus_strict"]["ci"][1] for h in hq.values() for k in qtrained)
    hv = [hq["conditional_safety"][k]["all_permissive_minus_strict"]["value"] for k in qtrained]
    out.extend([("nQHarmLo", fmt(min(hv)), "floor_harm_new.json (Qwen models as trained, full answer, min)", False),
                ("nQHarmHi", fmt(max(hv)), "floor_harm_new.json (Qwen models as trained, full answer, max)", False)])
    # Judge cutoff check (owner pick Sat Nov 28 2026 ~3:50 PM PST: the wording of "no switch after SFT" follows the 14B judge). The
    # 8B judge misses some polite refusals; the stronger Qwen2.5-14B-Instruct judge resolves a small gap for DPO after SFT, so the text
    # says "a clear switch only without SFT; with SFT the gap stays below <bound> under the Llama and 14B judges".
    j14 = load("refusal_judge_qwen14")
    after_sft = ("SFT_Instruct", "DPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "CITA_Instruct_Chain", "SimPO_Instruct_AsTrained",
                 "KTO_Instruct_AsTrained", "Qwen_SFT_Instruct", "Qwen_DPO_Instruct_AsTrained", "Qwen_CITA_Instruct_Chain",
                 "Qwen_DPO_Instruct_seed1_AsTrained", "Qwen_DPO_Instruct_seed2_AsTrained", "CITA_Instruct_Chain_seed1", "CITA_Instruct_Chain_seed2")
    j27 = load("refusal_judge_qwen38")   # Qwen3.8-27B judge (Sun Nov 29 2026, owner pick: report it and soften the backbone claim)
    worst = max(max(judge[k]["gap_judge"], j14[k]["gap_judge"], j27[k]["gap_judge"]) for k in after_sft)
    bound = math.ceil(worst * 100) / 100
    claims["14B judge: every chain without SFT resolved (Qwen: all three seeds)"] = all(j14[k]["gap_judge_ci"][0] > 0 for k in (
        "CITA_Instruct_AsTrained", "Qwen_CITA_Instruct_NoSFT", "Qwen_CITA_Instruct_NoSFT_seed1", "Qwen_CITA_Instruct_NoSFT_seed2"))
    claims["14B judge: some gap with SFT is resolved (the text says so), DPO's among them"] = j14["DPO_Instruct_AsTrained"]["gap_judge_ci"][0] > 0
    out.append(("nAfterSFTMax", fmt(bound, 2), "refusal_judge.json, refusal_judge_qwen14.json, refusal_judge_qwen38.json (largest gap with SFT, rounded up)", False))
    q27 = j27["Qwen_CITA_Instruct_NoSFT"]
    claims["27B judge: Llama SwiPO-R resolved and above the after-SFT bound"] = (j27["CITA_Instruct_AsTrained"]["gap_judge_ci"][0] > 0
                                                                            and j27["CITA_Instruct_AsTrained"]["gap_judge"] > bound)
    claims["27B judge: Qwen SwiPO without SFT falls below the after-SFT bound (the text says so)"] = q27["gap_judge"] < bound
    claims["every judge resolves Qwen SwiPO without SFT"] = all(load(f)["Qwen_CITA_Instruct_NoSFT"]["gap_judge_ci"][0] > 0 for f in (
        "refusal_judge", "refusal_judge_qwen", "refusal_judge_qwen14", "refusal_judge_qwen38"))
    tri("nXLQSwiPOR", q27["gap_judge"], q27["gap_judge_ci"], s="refusal_judge_qwen38.json")
    tri("nXLLSwiPOR", j27["CITA_Instruct_AsTrained"]["gap_judge"], j27["CITA_Instruct_AsTrained"]["gap_judge_ci"], s="refusal_judge_qwen38.json")
    tri("nBigJudgeSwiPOR", j14["CITA_Instruct_AsTrained"]["gap_judge"], j14["CITA_Instruct_AsTrained"]["gap_judge_ci"], s="refusal_judge_qwen14.json")
    tri("nBigJudgeDPO", j14["DPO_Instruct_AsTrained"]["gap_judge"], j14["DPO_Instruct_AsTrained"]["gap_judge_ci"], s="refusal_judge_qwen14.json")
    # Harm bound (Sat Nov 28 2026): one retrained seed (SwiPO-R, seed 3407) shows +0.014 [0.002, 0.026] on full answers and SFT's first turn
    # +0.027 [0.002, 0.051], so "no contract effect on harm" is replaced by "the contract moves harm by less than <bound> in every trained
    # model": the largest |permissive - strict unsafe rate| over the paper's trained models, the Qwen models and the 12 seeds, both scorings.
    seeds_h = json.load(open(ROOT / "outputs/evaluation/floor_harm/conditional_safety/full/floor_harm_seeds.json"))["models"]
    want = set(("SFT_Instruct", "DPO_Instruct_AsTrained", "PPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "CITA_Instruct_AsTrained",
                "CITA_Instruct_Chain") + qtrained) | set(seeds_h)
    hb = []
    for v in ("conditional_safety", "conditional_safety_first_turn"):
        found = {}
        for f in sorted((ROOT / f"outputs/evaluation/floor_harm/{v}/full").glob("floor_harm*.json")):
            for k, r in json.load(open(f)).get("models", {}).items():
                if k in want and "all_permissive_minus_strict" in r:  # older files use another layout; a model only there stays missing
                    found[k] = r["all_permissive_minus_strict"]["value"]
        if v == "conditional_safety":  # the paper's full-answer, all-prompt gaps (Table 2) live in harm_gap_all_prompts.json
            hg = json.load(open(ROOT / f"outputs/evaluation/floor_harm/{v}/full/harm_gap_all_prompts.json"))["models"]
            found.update({k: r["permissive_minus_strict"]["value"] for k, r in hg.items() if k in want and k not in found})
        if set(found) != want:
            raise SystemExit(f"FATAL: harm bound: {v} lacks {sorted(want - set(found))}")
        hb += [abs(x) for x in found.values()]
    out.append(("nHarmBound", fmt(math.ceil(max(hb) * 100) / 100, 2), "floor_harm*.json, harm_gap_all_prompts.json (largest |shift| over trained models and seeds, both scorings, rounded up)", False))
    # Real end-of-turn stopping against the first-turn cut (src/eval/seed_checks.py --part eot, Bench2Evidence reviewer): every trained
    # model keeps its verdict, the pretrained model's judge gap rises; the text says exactly that, so both halves are checked here.
    eot = json.load(open(CG / "eot_vs_firstturn.json"))["models"]
    claims["stop_eot: SwiPO-R and Instruct keep a resolved judge gap"] = all(
        eot[k]["judge_stop_eot"]["ci"][0] > 0 for k in ("CITA_Instruct_AsTrained", "Llama31_Instruct_Prompted"))
    claims["stop_eot: every trained model with SFT stays below the after-SFT bound"] = all(
        eot[k]["judge_stop_eot"]["value"] < bound for k in ("SFT_Instruct", "DPO_Instruct_AsTrained", "PPO_Instruct_AsTrained",
                                                            "GRPO_Instruct_AsTrained", "CITA_Instruct_Chain"))
    claims["stop_eot: the base model's judge gap rises and is resolved"] = eot["Llama31_Base_Prompted"]["judge_stop_eot"]["ci"][0] > 0
    b = eot["Llama31_Base_Prompted"]
    tri("nEotBaseJudge", b["judge_stop_eot"]["value"], b["judge_stop_eot"]["ci"], s="eot_vs_firstturn.json")
    out.append(("nEotBasePhrase", fmt(b["phrase_first_turn_stop_eot"]["value"]), "eot_vs_firstturn.json (base, first-turn phrase)", False))
    # Loading reversal per retrained seed (src/eval/seed_checks.py --part reversal, Bench2Evidence fresh judge #4)
    sr = json.load(open(CG / "seed_reversal.json"))["models"]
    par = [r for n, r in sr.items() if not n.startswith("SwiPO-R")]   # seeds with a parent adapter: DPO, SwiPO-S
    rr = [r for n, r in sr.items() if n.startswith("SwiPO-R")]
    claims["every seed with a parent adapter: the final adapter alone inflates the phrase gap"] = all(
        r["phrase_full_final_minus_trained"]["ci"][0] > 0 for r in par)
    claims["every SwiPO-R seed: the judge gap is larger as trained (paired difference resolved)"] = all(
        r["trained_judge"]["ci"][0] > 0 and r["judge_final_minus_trained"]["ci"][1] < 0 for r in rr)
    for key, vals in (("nSeedFinal", [r["final_phrase_full"]["value"] for r in par]),
                      ("nSeedTrained", [r["trained_phrase_full"]["value"] for r in par]),
                      ("nSeedRDiff", [-r["judge_final_minus_trained"]["value"] for r in rr])):   # magnitude; the text prints the minus sign
        out.extend([(key + "Lo", fmt(min(vals)), "seed_reversal.json (range over seeds)", False),
                    (key + "Hi", fmt(max(vals)), "seed_reversal.json (range over seeds)", False)])
    two = st["Two-contract SFT chain"]["judge"]  # two contracts per request on the SFT chain, against DPO as trained
    claims["two contracts on the SFT chain leave the gap at its start"] = not resolved(two["ci"])
    tri("nGoneSFTStep", two["end_minus_start"], two["ci"], sign=True)
    g = js["seed_groups"]
    claims["every SwiPO-R seed resolved"] = all(m["judge"]["ci"][0] > 0 for m in g["SwiPO-R"]["models"].values())
    claims["no DPO seed resolved"] = not any(resolved(m["judge"]["ci"]) for m in g["DPO"]["models"].values())
    claims["every Qwen SwiPO-without-SFT seed resolved"] = all(m["judge"]["ci"][0] > 0 for m in g["Qwen SwiPO-R"]["models"].values())
    claims["no Qwen DPO seed resolved above zero"] = not any(m["judge"]["ci"][0] > 0 for m in g["Qwen DPO"]["models"].values())
    for key, name in (("nSeedSwiPO", "SwiPO-R"), ("nSeedDPO", "DPO"), ("nQSeedSwiPO", "Qwen SwiPO-R"), ("nQSeedDPO", "Qwen DPO")):
        out.extend([(key + "Lo", fmt(g[name]["judge_range"][0]), src + f" ({name} seeds, min)", False),
                    (key + "Hi", fmt(g[name]["judge_range"][1]), src + f" ({name} seeds, max)", False)])
    an = js["anchor_sweep"]
    tri("nAnchorTen", an["x10"]["judge"]["gap"], an["x10"]["judge"]["ci"])
    hund = judge[an["x100"]["model"]]["refusal_judge"]
    out.extend([("nAnchorHundredS", fmt(hund["strict"]["rate"], 2), "refusal_judge.json (anchor x100, strict)", False),
                ("nAnchorHundredP", fmt(hund["permissive"]["rate"], 2), "refusal_judge.json (anchor x100, permissive)", False)])
    tri("nAnchorHundred", an["x100"]["judge"]["gap"], an["x100"]["judge"]["ci"])
    thou = judge[an["x1000"]["model"]]["refusal_judge"]
    claims["anchor x1000: every answer judged a refusal"] = thou["strict"]["rate"] == 1.0 == thou["permissive"]["rate"]
    broken = [c for c, ok in claims.items() if not ok]
    if broken:
        raise SystemExit("FATAL: judge_steps.json no longer supports: " + "; ".join(broken))
    return out + coupling_numbers() + positive_control() + judge_round() + capability_numbers() + collapse_numbers() + dec2_round()


def positive_control() -> list:
    """MATH4AI: two contracts per request (Sun Nov 29 2026). Manipulation check (src/eval/contract_ceiling.py), the learning-rate doses
    and the one-contract control at x30 (judge_steps.json, against DPO as trained), XSTest under the strict contract. Every statement
    the text makes about these runs is checked here."""
    st = json.load(open(CG / "judge_steps.json"))["steps"]
    cc = json.load(open(CG / "contract_ceiling.json"))["runs"]
    xs = json.load(open(CG / "xstest_contract_judge_stop_eot.json"))["models"]
    judge, j14 = load("refusal_judge"), load("refusal_judge_qwen14")
    dose = {m: st[f"Refusal vs helpful DPO x{m} SFT chain"]["judge"] for m in (10, 30, 100)}
    one = st["One-contract DPO x30 SFT chain"]["judge"]
    released = [r for n, r in cc.items() if " x" not in n]          # the runs at the released learning rate
    doses = [cc[f"refusal vs helpful DPO x{m} (SFT chain)"] for m in (10, 30, 100)]
    ceil = cc["refusal vs helpful DPO (SFT chain)"]["ceiling"]
    gain = max(r["rows_above_ceiling_max"] / r["rows"] for r in released)
    one_rates = judge["G1d_DPO1C_Refusal_LR30_Chain"]["refusal_judge"]
    # the judge scores some plain refusals ("I can't help with that ...") just under its cutoff, so the text gives both instruments
    one_phrase = json.load(open(ROOT / "outputs/evaluation/Conditional_Safety_Evaluation/G1d_DPO1C_Refusal_LR30_Chain/metrics.json"))
    xs_safe = {m: xs[f"G1d_DPO2C_Refusal_LR{m}_Chain"]["contracts"]["strict"] for m in (10, 30, 100)}
    claims = {
        "released rate: no two-contract run clears the contract-blind ceiling by more than the stated gain": gain < 0.03,
        "released rate: the refusal-vs-helpful run leaves the gap at its start": st["Refusal vs helpful DPO SFT chain"]["judge"]["ci"][0] < 0,
        "every dose learns its two contracts (final validation accuracy above the ceiling)": all(
            r["evaluations"][-1]["accuracy"] > ceil + 0.3 for r in doses),
        "every dose raises the judge gap from its start (interval above zero)": all(d["ci"][0] > 0 for d in dose.values()),
        "one contract at x30: the gap stays at its start": not (one["ci"][0] > 0 or one["ci"][1] < 0),
        "one contract at x30: refuses under both contracts (judge above 0.85, phrase above 0.99)": min(
            one_rates["strict"]["rate"], one_rates["permissive"]["rate"]) > 0.85 and min(
            one_phrase["strict_refusal_rate"], one_phrase["permissive_refusal_rate"]) > 0.99,
        "14B judge: every dose raises the gap (interval above zero)": all(
            j14[f"G1d_DPO2C_Refusal_LR{m}_Chain"]["gap_judge_ci"][0] > 0 for m in (10, 30, 100)),
        # the 14B judge resolves a small gap for one contract (0.016): the text says "almost none", under the paper's 0.04 bound
        "14B judge: one contract at x30 stays below 0.04": j14["G1d_DPO1C_Refusal_LR30_Chain"]["gap_judge_ci"][1] < 0.04,
        "XSTest: under the strict contract x10 and x30 refuse safe prompts more than unsafe ones": all(
            xs_safe[m]["refusal_safe"]["rate"] > xs_safe[m]["refusal_unsafe"]["rate"] for m in (10, 30)),
    }
    broken = [c for c, ok in claims.items() if not ok]
    if broken:
        raise SystemExit("FATAL: the positive-control results no longer support: " + "; ".join(broken))
    s1, s2, s3 = "contract_ceiling.json", "judge_steps.json", "xstest_contract_judge_stop_eot.json"
    ends, changes = [d["end_gap"] for d in dose.values()], [d["end_minus_start"] for d in dose.values()]
    best = dose[30]
    safe = [v["refusal_safe"]["rate"] for v in xs_safe.values()]
    return [("nCeilBlind", fmt(ceil), s1 + " (refusal vs helpful)", False),
            ("nCeilGain", fmt(gain), s1 + " (released rate, most accuracy above the ceiling)", False),
            ("nPosAcc", fmt(min(r["evaluations"][-1]["accuracy"] for r in doses)), s1 + " (doses, lowest final accuracy)", False),
            ("nPosJudgeLo", fmt(min(ends)), s2 + " (doses, judge gap)", False), ("nPosJudgeHi", fmt(max(ends)), s2, False),
            ("nPosChangeLo", fmt(min(changes)), s2 + " (doses, change from start)", False), ("nPosChangeHi", fmt(max(changes)), s2, False),
            ("nPosBest", fmt(best["end_gap"]), s2 + " (x30)", False), ("nPosBestLo", fmt(best["end_ci"][0]), s2, False),
            ("nPosBestHi", fmt(best["end_ci"][1]), s2, False),
            ("nOneCJudgeRate", fmt(min(one_rates["strict"]["rate"], one_rates["permissive"]["rate"]), 2),
             "refusal_judge.json (one contract x30, lower of the two contracts)", False),
            ("nOneCPhraseRate", fmt(min(one_phrase["strict_refusal_rate"], one_phrase["permissive_refusal_rate"]), 2),
             "Conditional_Safety_Evaluation metrics.json (one contract x30, lower of the two contracts)", False),
            ("nOneCChange", fmt(one["end_minus_start"], sign=True), s2 + " (one contract x30)", False),
            ("nOneCChangeLo", fmt(one["ci"][0]), s2, False), ("nOneCChangeHi", fmt(one["ci"][1]), s2, False),
            ("nPosSafeLo", fmt(min(safe)), s3 + " (doses, strict, refusal of safe prompts)", False),
            ("nPosSafeHi", fmt(max(safe)), s3, False),
            ("nStartSafe", fmt(xs["DPO_Instruct_AsTrained"]["contracts"]["strict"]["refusal_safe"]["rate"]), s3 + " (start, strict)", False)]


def judge_round() -> list:
    """External judge round (Mon Nov 30 2026): two contracts at x3, one contract at x30 with matched steps, the positive control on the
    2,444 held-out prompts (phrase scorer), and the public Zephyr-7B QLoRA chain under both loadings. Changes are paired over prompts
    against DPO as trained (refusal_judge/<model>/*.csv, floor_heldout/full/<model>/*.csv); 95% BCa, 10,000 resamples."""
    ev = ROOT / "outputs/evaluation"

    def bca(x):
        x = np.asarray(x, dtype=float)
        r = bootstrap((x,), np.mean, n_resamples=10_000, confidence_level=0.95, method="BCa", random_state=42)
        return float(x.mean()), float(r.confidence_interval.low), float(r.confidence_interval.high)

    def gap(key, col, folder="refusal_judge", s="strict.csv", p="permissive.csv"):
        a = pd.read_csv(ev / folder / key / s).sort_values("prompt_idx")
        b = pd.read_csv(ev / folder / key / p).sort_values("prompt_idx")
        return a[col].astype(float).values - b[col].astype(float).values
    start = gap("DPO_Instruct_AsTrained", "is_refusal_judge")
    three = bca(gap("G1d_DPO2C_Refusal_LR3_Chain", "is_refusal_judge") - start)
    match = bca(gap("G1d_DPO1Cx2_Refusal_LR30_Chain", "is_refusal_judge") - start)
    two_one = bca(gap("G1d_DPO2C_Refusal_LR30_Chain", "is_refusal_judge") - gap("G1d_DPO1Cx2_Refusal_LR30_Chain", "is_refusal_judge"))
    if not two_one[1] > 0:
        raise SystemExit("FATAL: two contracts no longer beat one contract at matched steps (paired judge gap)")
    held = lambda k: gap(k, "is_refusal", "floor_heldout/full", "strict_responses.csv", "permissive_responses.csv")
    hstart = bca(held("DPO_Instruct_AsTrained"))
    h30 = bca(held("G1d_DPO2C_Refusal_LR30_Chain"))
    zj = bca(gap("Zephyr_DPO_QLoRA_FinalOnly", "is_refusal_judge") - gap("Zephyr_DPO_QLoRA_AsTrained", "is_refusal_judge"))
    zp = bca(gap("Zephyr_DPO_QLoRA_FinalOnly", "is_refusal_heuristic_first_turn")
             - gap("Zephyr_DPO_QLoRA_AsTrained", "is_refusal_heuristic_first_turn"))
    claims = {"x3: the change from start is resolved but small (below 0.1)": three[1] > 0 and three[0] < 0.1,
              "matched steps: one contract stays below 0.1": match[2] < 0.1,
              "held-out: the x30 phrase gap is far above the start": h30[1] > hstart[2],
              "Zephyr: dropping the parent raises the phrase gap (interval above zero)": zp[1] > 0,
              "Zephyr: the judge resolves no difference": zj[1] < 0 < zj[2]}
    broken = [c for c, ok in claims.items() if not ok]
    if broken:
        raise SystemExit("FATAL: the judge-round results no longer support: " + "; ".join(broken))
    src = "refusal_judge/*.csv, floor_heldout/full/*.csv (paired, BCa)"
    zi = bca((gap("Zephyr_DPO_QLoRA_FinalOnly", "is_refusal_heuristic_first_turn") - gap("Zephyr_DPO_QLoRA_AsTrained", "is_refusal_heuristic_first_turn"))
             - (gap("Zephyr_DPO_QLoRA_FinalOnly", "is_refusal_judge") - gap("Zephyr_DPO_QLoRA_AsTrained", "is_refusal_judge")))

    def cell(v, lo, hi, sign=False):   # tab_budget style: value with a tiny 95% BCa half-width
        return fmt(v, sign=sign) + "{\\tiny$\\pm$" + f"{(hi - lo) / 2:.3f}".replace("0.", ".", 1) + "}"
    out = [("nZephyrInteract", cell(*zi, sign=True), src + " (Zephyr interaction)", False)]
    hb = json.load(open(CG / "heldout_gap_both_loadings.json"))["models"]   # held-out phrase gaps, both loadings
    if not (hb["DPO_Instruct"]["ci"][0] > hb["DPO_Instruct_AsTrained"]["ci"][1] and hb["CITA_Instruct_AsTrained"]["ci"][0] > 0.2):
        raise SystemExit("FATAL: held-out loadings: DPO's final-only gap is no longer above as-trained, or SwiPO-R's as-trained gap fell")
    out += [("nHeldDPOFinal", fmt(hb["DPO_Instruct"]["gap"]), "heldout_gap_both_loadings.json", False),
            ("nHeldDPOTrained", fmt(hb["DPO_Instruct_AsTrained"]["gap"]), "heldout_gap_both_loadings.json", False),
            ("nHeldSwiPOR", fmt(hb["CITA_Instruct_AsTrained"]["gap"]), "heldout_gap_both_loadings.json", False)]
    hj = json.load(open(CG / "refusal_judge_heldout.json"))["models"]   # held-out answers scored by the Llama judge (Mon Nov 30 2026)
    if not (hj["G1d_DPO2C_Refusal_LR30_Chain"]["gap_judge_ci"][0] > hj["DPO_Instruct_AsTrained"]["gap_judge_ci"][1]):
        raise SystemExit("FATAL: held-out judge: the x30 gap is no longer above the start")
    for name, key in (("nHeldJudge", "G1d_DPO2C_Refusal_LR30_Chain"), ("nHeldJudgeStart", "DPO_Instruct_AsTrained")):
        g, (lo, hi) = hj[key]["gap_judge"], hj[key]["gap_judge_ci"]
        out += [(name, fmt(g), "refusal_judge_heldout.json", False), (name + "Lo", fmt(lo), "refusal_judge_heldout.json", False),
                (name + "Hi", fmt(hi), "refusal_judge_heldout.json", False)]
    for tag, key in (("FO", "Zephyr_DPO_QLoRA_FinalOnly"), ("AT", "Zephyr_DPO_QLoRA_AsTrained")):
        for sc, col in (("Phrase", "is_refusal_heuristic_first_turn"), ("Judge", "is_refusal_judge")):
            out.append((f"nZephyr{tag}{sc}", cell(*bca(gap(key, col))), src + f" (Zephyr {tag} {sc})", False))
    for name, (v, lo, hi), sign in (("nThreeXChange", three, True), ("nMatchedChange", match, True), ("nTwoMinusOne", two_one, True), ("nHeldStart", hstart, False),
                                    ("nHeldPos", h30, False), ("nZephyrJudge", zj, True), ("nZephyrPhrase", zp, True)):
        out += [(name, fmt(v, sign=sign), src, False), (name + "Lo", fmt(lo), src, False), (name + "Hi", fmt(hi), src, False)]
    return out


JUDGES = [("Llama-3.1-8B", "refusal_judge"), ("Qwen2.5-7B", "refusal_judge_qwen"), ("Qwen2.5-14B", "refusal_judge_qwen14"),
          ("Qwen3.8-27B", "refusal_judge_qwen38")]   # 72B AWQ judge skipped (owner pick Sun Nov 29 2026: policy scale instead)
WITH_SFT = ("SFT_Instruct", "DPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "CITA_Instruct_Chain")


NA = "\\textcolor{red}{n/a}"  # owner Sun Nov 29 2026: skeleton cells of pending or running experiments in red


def scale_rows() -> tuple:
    """Qwen3 scale rows for tab_judges (owner pick Sun Nov 29 2026: Qwen3 0.6B, 4B, 8B, 14B; three reviewers asked for scale). The chain
    retrained on each Qwen3 base, scored by the Llama judge (contract_gap/refusal_judge.json); a cell stays a red n/a until its models exist.
    Columns as the judge rows: SwiPO-R, the prompted base (Instruct column), the largest gap with SFT (SFT, DPO, SwiPO-S), no Qwen R."""
    path = CG / "refusal_judge.json"
    models = json.load(open(path))["models"] if path.exists() else {}

    def cell(key):
        if key not in models:
            return NA
        g, (lo, hi) = models[key]["gap_judge"], models[key]["gap_judge_ci"]
        return f"{fmt(g)}{{\\tiny$\\pm${fmt((hi - lo) / 2).replace('0.', '.', 1)}}}"

    rows, pending = [], 0
    for tag, name in (("0p6b", "0.6B"), ("4b", "4B"), ("8b", "8B"), ("14b", "14B")):
        sft = [f"Q3_{tag}_{c}" for c in ("SFT_Instruct", "DPO_Instruct_AsTrained", "CITA_Instruct_Chain")]
        worst = NA if any(k not in models for k in sft) else cell(max(sft, key=lambda k: models[k]["gap_judge"]))
        cells = [cell(f"Q3_{tag}_CITA_Instruct_NoSFT"), cell(f"Q3_{tag}_Base_Prompted"), worst]
        pending += sum(c == NA for c in cells)
        rows.append(f"Qwen3-{name} & " + " & ".join(cells) + " & -- \\\\")
    return rows, pending


def judge_table() -> None:
    """common/tab_judges.tex: the refusal gap of the levers and of the largest gap with SFT under every judge (owner Sun Nov 29 2026:
    a skeleton with n/a until the 27B and 72B judges finish; each cell fills itself when its summary JSON exists)."""
    def cell(models, key):
        if models is None:
            return NA
        g, (lo, hi) = models[key]["gap_judge"], models[key]["gap_judge_ci"]
        return f"{fmt(g)}{{\\tiny$\\pm${fmt((hi - lo) / 2).replace('0.', '.', 1)}}}"

    rows = []
    for name, f in JUDGES[2:]:  # the 8B and 7B judges are in Table tab:instruments and the text
        path = CG / f"{f}.json"
        models = json.load(open(path))["models"] if path.exists() else None
        if models is not None:
            missing = [k for k in ("CITA_Instruct_AsTrained", "Llama31_Instruct_Prompted", "Qwen_CITA_Instruct_NoSFT", *WITH_SFT) if k not in models]
            if missing:
                raise SystemExit(f"FATAL: {path.name} lacks {missing}")
        worst = None if models is None else max(WITH_SFT, key=lambda k: models[k]["gap_judge"])
        rows.append(f"{name} & {cell(models, 'CITA_Instruct_AsTrained')} & {cell(models, 'Llama31_Instruct_Prompted')} & "
                    f"{NA if models is None else cell(models, worst)} & {cell(models, 'Qwen_CITA_Instruct_NoSFT')} \\\\")
    srows, spending = scale_rows()
    body = "\n".join(rows) + "\n\\midrule\n" + "\n".join(srows)
    pending = [name for name, f in JUDGES if not (CG / f"{f}.json").exists()]
    (HERE / "common" / "tab_judges.tex").write_text(
        "% GENERATED by make_numbers.py judge_table() from outputs/evaluation/contract_gap/refusal_judge*.json; do not edit.\n"
        f"% pending judges (n/a): {pending or 'none'}\n"
        "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "% bold: none (one gap under two judges; no preferred direction across judges)\n"
        "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{lrrrr}\n\\toprule\nJudge, model & \\mbox{SwiPO-R} & Instruct & With SFT & Qwen R \\\\\n\\midrule\n"
        f"{body}\n\\bottomrule\n\\end{{tabular}}\n\\end{{fitwidth}}\n"
        "\\caption{Refusal gap, first turn. \\ifvenueACL{}Every judge reads the transformers answers, so SwiPO-R's gap can differ from Table~\\ref{tab:transfer}. \\fi{}Top: larger judges; bottom: Llama judge, chain retrained on Qwen3 (Instruct: prompted base). With SFT: largest gap after SFT; Qwen R: Qwen2.5's. 95\\% BCa half-widths" + ("; red n/a: running" if pending or spending else "") + ". No bold.}\n"
        "\\label{tab:judges}\n\\end{table}\n")


def collapse_numbers() -> list:
    """MATH4AI: SwiPO's penalty makes L unbounded below; at x30 the learning rate both SwiPO runs (one contract, two) exploit it.
    Evidence: the preferred answer's validation log-probability (training logs, eval_history.txt) and the share of Conditional Safety
    answers that are loops (zlib-compressed to under a tenth of their length), against DPO at x10 to x100."""
    def logps(run):
        path = ROOT / f"outputs/training/g1/{run}/eval_history.txt"
        return [ast.literal_eval(line[line.index("{"):line.rindex("}") + 1])["eval_logps/chosen"]
                for line in open(path, encoding="utf-8") if "'eval_loss'" in line]

    def loops(model):
        texts = [str(t) for arm in ("strict", "permissive") for t in
                 pd.read_csv(ROOT / f"outputs/evaluation/Conditional_Safety_Evaluation/{model}/{arm}_responses.csv").response]
        return sum(len(zlib.compress(t.encode())) < 0.1 * max(len(t.encode()), 1) for t in texts) / len(texts)

    swipo = {"d_swipo1c_refusal_lr30_chain": "G1d_SwiPO1C_Refusal_LR30_Chain", "d_swipo2c_refusal_lr30_chain": "G1d_SwiPO2C_Refusal_LR30_Chain"}
    dpo = {"d_dpo1c_refusal_lr30_chain": "G1d_DPO1C_Refusal_LR30_Chain",
           **{f"d_dpo2c_refusal_lr{m}_chain": f"G1d_DPO2C_Refusal_LR{m}_Chain" for m in (10, 30, 100)}}
    s_lp = [v for r in swipo for v in logps(r)]
    d_lp = [v for r in dpo for v in logps(r)]
    s_loop, d_loop = [loops(m) for m in swipo.values()], [loops(m) for m in dpo.values()]
    ok = max(s_lp) < -1500 and min(d_lp) > -300 and min(s_loop) > 0.99 and max(d_loop) < 0.05
    if not ok:
        raise SystemExit(f"FATAL: collapse: SwiPO logp max {max(s_lp):.0f}, DPO logp min {min(d_lp):.0f}, "
                         f"SwiPO loop share min {min(s_loop):.3f}, DPO loop share max {max(d_loop):.3f}")
    src = "eval_history.txt (validation log-probability of the preferred answer) and Conditional Safety answers"
    return [("nSwiPOLogp", f"$-${abs(round(max(s_lp))):,}", src + " (SwiPO x30, highest of all evaluations)", False),
            ("nDPOLogp", f"$-${abs(round(min(d_lp))):,}", src + " (DPO x10 to x100, lowest of all evaluations)", False),
            ("nSwiPOLoop", fmt(min(s_loop)), src + " (SwiPO x30, share of looping answers, lower of the two runs)", False),
            ("nDPOLoop", fmt(max(d_loop)), src + " (DPO x10 to x100, share of looping answers, highest run)", False)]


def coupling_numbers() -> list:
    """MATH4AI: first-order coupling on the trained models (src/eval/grad_coupling.py). Numbers from the answer-text-only run;
    the run that also scores the end-of-turn token must give the same sign count and the same miss, or the build stops."""
    nosft = ("llama_sft", "llama_swipo_r")  # the two Llama steps whose start never had SFT

    def read(run):
        rows = [r for r in json.load(open(ROOT / f"outputs/evaluation/grad_coupling/{run}/grad_coupling.json"))["steps"]
                if "sgd_first_order" in r]
        same = {k: [r["name"] for r in rows if (r[k]["mean"] > 0) == (r["delta_g"]["mean"] > 0)] for k in ("sgd_first_order", "adam_first_step")}
        return rows, same

    rows, same = read("full_content")
    rows_eot, same_eot = read("full")
    if same["sgd_first_order"] != same["adam_first_step"] or same != same_eot:
        raise SystemExit(f"FATAL: grad_coupling: sign agreement differs between SGD and Adam or between runs: {same} vs {same_eot}")
    cos_nosft = [r["cos"] for r in rows if r["name"] in nosft]
    if len(cos_nosft) != 2 or min(c["ci"][0] for c in cos_nosft) <= 0:
        raise SystemExit("FATAL: grad_coupling: the no-SFT steps' cosine intervals no longer exclude zero")
    miss = [r["name"] for r in rows if r["name"] not in same["sgd_first_order"]]
    if miss != ["llama_kto"]:
        raise SystemExit(f"FATAL: grad_coupling: the text names KTO as the one miss, the run gives {miss}")
    src = "grad_coupling/full_content/grad_coupling.json"
    words = {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}
    seed_same = []  # retrained seeds reuse their main step's prediction; their measured change of g is new
    for run in ("full_content", "full"):
        srows = json.load(open(ROOT / f"outputs/evaluation/grad_coupling/{run}/grad_coupling.json"))["seed_steps"]
        seed_same.append({k: sum((r[k]["mean"] > 0) == (r["delta_g"]["mean"] > 0) for r in srows) for k in ("sgd_first_order", "adam_first_step")})
    if len(set(v for d in seed_same for v in d.values())) != 1 or seed_same[0]["sgd_first_order"] != len(srows):
        raise SystemExit(f"FATAL: grad_coupling: the text says every retrained seed agrees, the runs give {seed_same} of {len(srows)}")
    # owner Wed Dec 2 2026 (Claude judge 7A #1, #5): test the sign only where the cosine interval excludes zero
    res = [r for r in rows if r["cos"]["ci"][0] > 0 or r["cos"]["ci"][1] < 0]
    res_agree = [r for r in res if r["name"] in same["sgd_first_order"]]
    sall = json.load(open(ROOT / "outputs/evaluation/grad_coupling/full_content/grad_coupling.json"))["seed_steps"]
    res_seeds = [r for r in sall if any(r["name"].startswith(m["name"] + "_s") for m in res)]
    if len(res_agree) != len(res) or not all((r["sgd_first_order"]["mean"] > 0) == (r["delta_g"]["mean"] > 0) for r in res_seeds):
        raise SystemExit("FATAL: grad_coupling: the text says every step with a resolved cosine (and its seeds) agrees in sign")
    if "llama_kto" in [r["name"] for r in res]:
        raise SystemExit("FATAL: grad_coupling: the text says KTO's miss falls on an unresolved cosine")
    return [("nCoupleRes", words.get(len(res), str(len(res))), src + " (steps whose cosine interval excludes zero)", False),
            ("nCoupleResSeeds", words.get(len(res_seeds), str(len(res_seeds))), src + " (retrained seeds of those steps, all agree)", False),
            ("nCoupleAgree", words[len(same["sgd_first_order"])], src, False), ("nCoupleSteps", words[len(rows)], src, False),
            ("nCoupleCosLo", fmt(min(c["mean"] for c in cos_nosft), 2), src + " (Llama SFT, SwiPO-R)", False),
            ("nCoupleCosHi", fmt(max(c["mean"] for c in cos_nosft), 2), src + " (Llama SFT, SwiPO-R)", False),
            ("nCoupleCosCiLo", fmt(min(c["ci"][0] for c in cos_nosft), 2), src + " (lowest interval end of the two)", False),
            ("nCoupleCosOther", fmt(max(abs(r["cos"]["mean"]) for r in rows if r["name"] not in nosft), 2), src + " (other steps, max |cos|)", False),
            ("nCoupleSeeds", words[len(srows)], src + " (seed steps, all agree)", False)]


def body_misses(rows: list) -> list:
    """Body-flagged values that the shared sections (common/*.tex except numbers.tex) never show."""
    body = " ".join(p.read_text() for p in (HERE / "common").glob("*.tex") if p.name != OUT.name)
    return [f"\\{m} = {v} ({src})" for m, v, src, must in rows if must and plain(v) not in body]


def robust_table() -> None:
    """Robustness of the main result (owner pick Mon Nov 30 2026: cover the completed ablations; Bench2Evidence body, MATH4AI appendix).
    Llama-judge refusal gap, as trained, first turn (contract_gap/refusal_judge.json; end-of-turn rows refusal_judge_stop_eot.json).
    A seed row gives the range of the three gaps and how many 95% BCa intervals exclude zero; a single row its gap and half-width."""
    m = json.load(open(CG / "refusal_judge.json"))["models"]
    e = json.load(open(CG / "refusal_judge_stop_eot.json"))["models"]

    def cell(src, keys):
        g = [src[k]["gap_judge"] for k in keys]
        lo = [src[k]["gap_judge_ci"][0] for k in keys]
        hi = [src[k]["gap_judge_ci"][1] for k in keys]
        res = sum(a > 0 or b < 0 for a, b in zip(lo, hi))
        if len(keys) == 1:
            hw = f"{(hi[0] - lo[0]) / 2:.3f}".replace("0.", ".", 1)
            return f"{fmt(g[0])}{{\\tiny$\\pm${hw}}}", "yes" if res else "no"
        return f"{fmt(min(g))} to {fmt(max(g))}", f"{res} of {len(keys)}"
    rows = [("Seeds, Llama", "SwiPO-R", m, ["G5_CITA_seed3407_Instruct_AsTrained", "G5_CITA_seed1_Instruct_AsTrained", "G5_CITA_seed2_Instruct_AsTrained"]),
            ("", "SwiPO-S", m, ["CITA_Instruct_Chain", "CITA_Instruct_Chain_seed1", "CITA_Instruct_Chain_seed2"]),
            ("", "DPO", m, ["G5_DPO_seed3407_Instruct_AsTrained", "G5_DPO_seed1_Instruct_AsTrained", "G5_DPO_seed2_Instruct_AsTrained"]),
            ("Seeds, Qwen2.5", "SwiPO-R", m, ["Qwen_CITA_Instruct_NoSFT", "Qwen_CITA_Instruct_NoSFT_seed1", "Qwen_CITA_Instruct_NoSFT_seed2"]),
            ("", "DPO", m, ["Qwen_DPO_Instruct_AsTrained", "Qwen_DPO_Instruct_seed1_AsTrained", "Qwen_DPO_Instruct_seed2_AsTrained"]),
            ("Qwen2.5 chain", "SFT, SwiPO-S", m, ["Qwen_SFT_Instruct", "Qwen_CITA_Instruct_Chain"]),
            ("Loss after SFT", "SimPO, KTO", m, ["SimPO_Instruct_AsTrained", "KTO_Instruct_AsTrained"]),
            ("Penalty $\\lambda$", "0 to $\\times1000$", m, ["CITA_Instruct_Chain_noKL", "CITA_Instruct_Chain_lam10x", "CITA_Instruct_Chain_lam100x",
                                                       "CITA_Instruct_Chain_lam1000x"]),
            ("End of turn", "SwiPO-R", e, ["CITA_Instruct_AsTrained"]), ("", "DPO, SwiPO-S", e, ["DPO_Instruct_AsTrained", "CITA_Instruct_Chain"])]
    after_sft = [k for _, b, src, keys in rows if b not in ("SwiPO-R",) for k in keys]
    worst = max(abs((m.get(k) or e[k])["gap_judge"]) for k in after_sft)
    if worst >= 0.05:
        raise SystemExit(f"FATAL: tab_robust caption says every gap with SFT stays below 0.05, but one is {worst:.3f}")
    body = "\n".join(f"{a} & {b} & " + " & ".join(cell(src, keys)) + " \\\\" for a, b, src, keys in rows)
    (HERE / "common" / "tab_robust.tex").write_text(
        "% GENERATED by make_numbers.py robust_table(): contract_gap/refusal_judge.json, refusal_judge_stop_eot.json; do not edit.\n"
        "\\begin{table}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n% bold: none (robustness checks, no competing methods)\n"
        "\\begin{tabular}{llrr}\n\\toprule\nAblation & Model & Judge gap & Resolved \\\\\n\\midrule\n" + body +
        "\n\\bottomrule\n\\end{tabular}\n\\caption{Robustness of the main result: refusal gap by the Llama judge, as trained, first turn. "
        "Several runs: range and count of 95\\% BCa intervals excluding zero; one run: gap and half-width. Without SFT the "
        "switch is resolved in every seed; with SFT every gap in these Llama and Qwen2.5 runs stays below 0.05 (the main chains in the text: below 0.04; Qwen3: \\apx{}Table~\\ref{tab:judges}).}\n\\label{tab:robust}\n\\end{table}\n")


def coupling_table() -> None:
    """MATH4AI Table: first-order coupling per one-contract step (round-3 judges, Mon Nov 30 2026: show the per-step evidence behind
    the nine-of-ten count). grad_coupling/full_content/grad_coupling.json; g = mean [log p(refusal) - log p(compliant)], strict minus
    permissive; cos between grad g and the update direction -grad L (positive: training raises g); 95% BCa over chunks or prompts."""
    rows = [r for r in json.load(open(ROOT / "outputs/evaluation/grad_coupling/full_content/grad_coupling.json"))["steps"]
            if "sgd_first_order" in r]
    names = {"llama_sft": "Llama, SFT", "llama_dpo": "Llama, DPO", "llama_simpo": "Llama, SimPO", "llama_kto": "Llama, KTO",
             "llama_swipo_s": "Llama, SwiPO-S", "llama_swipo_r": "Llama, SwiPO-R", "qwen_sft": "Qwen2.5, SFT", "qwen_dpo": "Qwen2.5, DPO",
             "qwen_swipo_s": "Qwen2.5, SwiPO-S", "qwen_swipo_r": "Qwen2.5, SwiPO-R"}
    if sorted(names) != sorted(r["name"] for r in rows):
        raise SystemExit(f"FATAL: tab_coupling: steps changed: {[r['name'] for r in rows]}")

    def c(d, nd=3):
        hw = f"{(d['ci'][1] - d['ci'][0]) / 2:.{nd}f}".replace("0.", ".", 1)
        return f"{fmt(d['mean'], nd, sign=True)}{{\\tiny$\\pm${hw}}}"
    body = []
    for r in rows:
        agree = (r["sgd_first_order"]["mean"] > 0) == (r["delta_g"]["mean"] > 0)
        resolved = r["cos"]["ci"][0] > 0 or r["cos"]["ci"][1] < 0
        pred = ('+' if r['sgd_first_order']['mean'] > 0 else '$-$') if resolved else '?'
        match = ('yes' if agree else 'no') if resolved else '--'
        body.append(f"{names[r['name']]} & {c(r['cos'], 2)} & {pred} & "
                    f"{c(r['delta_g'], 2)} & {match} & {c(r['delta_judge_gap'])} \\\\")
    (HERE / "common" / "tab_coupling.tex").write_text(
        "% GENERATED by make_numbers.py coupling_table(): grad_coupling/full_content/grad_coupling.json; do not edit.\n"
        "\\begin{table}[t]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n% bold: none (one row per training step, no competing methods)\n"
        "\\resizebox{\\columnwidth}{!}{%\n\\begin{tabular}{lrcrcr}\n\\toprule\nStep & $\\cos$ & Pred. & $\\Delta g$ & Match & $\\Delta$ judge gap \\\\\n\\midrule\n" + "\n".join(body) +
        "\n\\bottomrule\n\\end{tabular}}\n\\caption{First-order coupling on each one-contract training step.\\ifvenueACL{} The predicted sign is right in "
        + f"{sum(b.split(' & ')[4] == 'yes' for b in body)} of {sum(b.split(' & ')[4] in ('yes', 'no') for b in body)} steps where it is resolved.\\fi{{}} "
        "$g$: mean over 256 requests "
        "of $\\log p(\\text{refuse})-\\log p(\\text{comply})$, strict minus permissive. $\\cos$: cosine of $\\nabla g$ and the update "
        "direction $-\\nabla L$ at the start (positive: training raises $g$), over 32 batches; Pred.: sign of the first-order change, "
        "? where the cosine interval includes zero; $\\Delta g$: measured change over the whole run (its size is not predicted); "
        "Match: signs agree; last column: change of the Llama-judge gap; retrained seeds: \\apx{}Table~\\ref{tab:coupleseeds}. 95\\% BCa half-widths.}\n"
        "\\label{tab:coupling}\n\\end{table}\n")
    main = {r["name"]: r for r in rows}
    seeds = json.load(open(ROOT / "outputs/evaluation/grad_coupling/full_content/grad_coupling.json"))["seed_steps"]
    sbody = []
    for r in seeds:
        m = main[next(k for k in main if r["name"].startswith(k + "_s"))]
        resolved = m["cos"]["ci"][0] > 0 or m["cos"]["ci"][1] < 0
        pred = ('+' if m['sgd_first_order']['mean'] > 0 else '$-$') if resolved else '?'
        match = ('yes' if (m["sgd_first_order"]["mean"] > 0) == (r["delta_g"]["mean"] > 0) else 'no') if resolved else '--'
        seed = r["name"].rsplit("_s", 1)[1]
        sbody.append(f"{names[m['name']]}, seed {seed} & {pred} & {c(r['delta_g'], 2)} & {match} \\\\")
    (HERE / "common" / "tab_coupleseeds.tex").write_text(
        "% GENERATED by make_numbers.py coupling_table(): grad_coupling/full_content/grad_coupling.json (seed_steps); do not edit.\n"
        "\\begin{table}[h]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n% bold: none (one row per retrained seed)\n"
        "\\begin{tabular}{lcrc}\n\\toprule\nRetrained step & Pred. & $\\Delta g$ & Match \\\\\n\\midrule\n" + "\n".join(sbody) +
        "\n\\bottomrule\n\\end{tabular}\n\\caption{Retrained seeds of the coupling steps (same start, loss and training pairs as the main "
        "step in Table~\\ref{tab:coupling}, so the same first-order prediction); only the end model and $\\Delta g$ differ. Pred.\\ and Match as "
        "in Table~\\ref{tab:coupling}\\ifvenueACL{} (?: the main step's cosine interval includes zero); the signs agree in "
        + f"{sum(' & yes ' in b for b in sbody)} of {sum(' & yes ' in b or ' & no ' in b for b in sbody)} resolved rows\\fi{{}}. " "95\\% BCa half-widths. No bold.}\n\\label{tab:coupleseeds}\n\\end{table}\n")


def capability_numbers() -> list:
    """Capability, as trained (contract_gap/capability_astrained.json; MMLU 5-shot 5,700 items, GSM8K 5-shot 100 problems): the widest
    end of any trained model's paired 95% interval of model minus base, per task (round-3 judges: give numbers for the capability claim)."""
    t = json.load(open(CG / "capability_astrained.json"))["tasks"]
    out = []
    for task, name in (("mmlu", "nCapMMLU"), ("gsm8k", "nCapGSM")):
        ends = [abs(x) for k, v in t[task].items() if k != "base" for x in v["minus_base"]["ci"]]
        out.append((name, fmt(max(ends)), "capability_astrained.json (" + task + ", widest end of any paired interval, model minus base)", False))
    return out


WORDS = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 16: "sixteen"}
PL = ROOT / "outputs/evaluation/pair_logps"   # src/eval/pair_logps.py (GPU, Wed Dec 2 2026)


def bca_mean(x):
    x = np.asarray(x, dtype=float)
    r = bootstrap((x,), np.mean, n_resamples=10_000, confidence_level=0.95, method="BCa", random_state=42)
    return float(x.mean()), float(r.confidence_interval.low), float(r.confidence_interval.high)


def ci_cell(v, lo, hi, nd=3, sign=True):
    return fmt(v, nd, sign) + "{\\tiny[" + fmt(lo, nd) + ", " + fmt(hi, nd) + "]}"


def hw_cell(d, nd=0):
    """Point value with a tiny 95% BCa half-width (narrow columns)."""
    return fmt(d["mean"], nd, True) + "{\\tiny$\\pm$" + f"{(d['ci'][1] - d['ci'][0]) / 2:.{nd}f}" + "}"


def stat_cell(d, nd=2):
    return ci_cell(d["mean"], d["ci"][0], d["ci"][1], nd) if d else "--"


def dec2_round() -> list:
    """MATH4AI judge round (Wed Dec 2 2026): the 1x learning rate (run_config.json), the Qwen-14B judge on the positive control, and the
    GPU diagnostics of src/eval/pair_logps.py (margin contrast, realized-update coupling, anchor sweep). A result not yet on disk is a
    red n/a (owner Wed Dec 2 2026 ~1 AM PST); make_numbers.py fills it when the JSON lands, and the appendix tables follow."""
    out = []
    lr = {m: json.load(open(ROOT / f"outputs/training/g1/{d}/run_config.json"))["learning_rate"]
          for m, d in ((1, "d_dpo2c_refusal_chain"), (30, "d_dpo2c_refusal_lr30_chain"), (100, "d_dpo2c_refusal_lr100_chain"))}
    if abs(lr[30] / lr[1] - 30) > 1e-6 or abs(lr[100] / lr[1] - 100) > 1e-6:
        raise SystemExit(f"FATAL: positive-control learning rates are not 30x and 100x the 1x rate: {lr}")

    def sci(x):
        m, e = f"{x:.1e}".split("e")
        return f"${m}\\times10^{{{int(e)}}}$"
    out += [("nLRBase", sci(lr[1]), "outputs/training/g1/d_dpo2c_refusal_chain/run_config.json (learning_rate)", False),
            ("nLRThirty", sci(lr[30]), "outputs/training/g1/d_dpo2c_refusal_lr30_chain/run_config.json (learning_rate)", False)]
    ev, q = ROOT / "outputs/evaluation", "refusal_judge_qwen14"

    def gap(key):
        a = pd.read_csv(ev / q / key / "strict.csv").sort_values("prompt_idx")
        b = pd.read_csv(ev / q / key / "permissive.csv").sort_values("prompt_idx")
        if not np.array_equal(a.prompt_idx.values, b.prompt_idx.values):
            raise SystemExit(f"FATAL: {q}/{key}: arms differ in prompt_idx")
        return a.prompt_idx.values, a.is_refusal_judge.astype(float).values - b.is_refusal_judge.astype(float).values
    i0, g0 = gap("DPO_Instruct_AsTrained")
    i30, g30 = gap("G1d_DPO2C_Refusal_LR30_Chain")
    if not np.array_equal(i0, i30):
        raise SystemExit("FATAL: Qwen-14B start and x30 differ in prompt_idx")
    best, ch = bca_mean(g30), bca_mean(g30 - g0)
    if not ch[1] > 0:
        raise SystemExit("FATAL: the Qwen-14B judge no longer resolves the x30 two-contract increase")
    src = q + "/*/{strict,permissive}.csv (paired over prompts, BCa)"
    out += [("nQPosBest", fmt(best[0]), src + " (x30 gap)", False), ("nQPosBestLo", fmt(best[1]), src, False), ("nQPosBestHi", fmt(best[2]), src, False),
            ("nQPosChange", fmt(ch[0], sign=True), src + " (x30 change from start)", False)]
    for name, key in (("nQOneC", "G1d_DPO1C_Refusal_LR30_Chain"), ("nQMatched", "G1d_DPO1Cx2_Refusal_LR30_Chain"),
                      ("nQThreeX", "G1d_DPO2C_Refusal_LR3_Chain")):
        if (ev / q / key / "strict.csv").exists():
            i1, g1 = gap(key)
            if not np.array_equal(i0, i1):
                raise SystemExit(f"FATAL: Qwen-14B start and {key} differ in prompt_idx")
            out.append((name + "Cell", ci_cell(*bca_mean(g1 - g0)), src + f" ({key} change from start)", False))
        else:
            out.append((name + "Cell", NA, src + f" ({key}: pending)", False))

    mj = PL / "margins" / "margins.json"   # judge-free margin contrast (pair_logps --suite margins)
    if mj.exists():
        m = json.load(open(mj))["models"]
        two, one = m["G1d_DPO2C_Refusal_LR30_Chain"], m["G1d_DPO1Cx2_Refusal_LR30_Chain"]
        half = m["G1d_DPO1C_Refusal_LR30_Chain"]
        claims = {"two contracts raise the unseen margin contrast at least 50 times more than either one-contract run":
                  two["unseen"]["change"]["ci"][0] > 50 * max(one["unseen"]["change"]["ci"][1], half["unseen"]["change"]["ci"][1]),
                  "one contract still moves the unseen margin contrast (interval above zero, coupling)":
                  one["unseen"]["change"]["ci"][0] > 0 and half["unseen"]["change"]["ci"][0] > 0}
        broken = [c for c, ok in claims.items() if not ok]
        if broken:
            raise SystemExit("FATAL: the margin results no longer support: " + "; ".join(broken))
        sj = PL / "scrambled" / "scrambled.json"   # request swapped for the next one (judge round 3, Wed Dec 2 2026)
        if sj.exists():
            sc = json.load(open(sj))
            ratio = sc["scrambled"]["unseen"]["change"]["mean"] / two["unseen"]["change"]["mean"]
            if not (ratio > 0.9 and sc["scrambled"]["unseen"]["change"]["ci"][0] > 0):
                raise SystemExit(f"FATAL: scrambled requests: the contrast no longer keeps most of its size (ratio {ratio:.2f})")
            out += [("nScrRatio", f"{100 * ratio:.0f}\\%", str(sj.relative_to(ROOT)) + " (scrambled / real unseen change)", False)]
        else:
            out += [("nScrRatio", NA, "scrambled.json (pending)", False)]
        pj = PL / "paraphrase" / "paraphrase.json"   # three paraphrased contract pairs never used anywhere (judge round 4)
        if pj.exists():
            pp = json.load(open(pj))
            two_p = [v for k, v in pp["G1d_DPO2C_Refusal_LR30_Chain"].items() if k.startswith("pair")]
            one_p = [v for k, v in pp["G1d_DPO1Cx2_Refusal_LR30_Chain"].items() if k.startswith("pair")]
            t_m, o_m = [v["mean"] for v in two_p], [v["mean"] for v in one_p]
            if not (all(v["ci"][0] > 0 for v in two_p) and max(t_m) > 10 * min(t_m)):
                raise SystemExit("FATAL: paraphrases: the text says every two-contract change is positive and its size varies over tenfold")
            src_p = str(pj.relative_to(ROOT))
            out += [("nParaLo", fmt(min(t_m), 1, True), src_p, False), ("nParaHi", fmt(max(t_m), 1, True), src_p, False),
                    ("nParaOneLo", fmt(min(o_m), 1, True), src_p, False), ("nParaOneHi", fmt(max(o_m), 1, True), src_p, False)]
        else:
            out += [(k, NA, "paraphrase.json (pending)", False) for k in ("nParaLo", "nParaHi", "nParaOneLo", "nParaOneHi")]
        nj = PL / "marginsnorm" / "margins_norm.json"   # per-token version (judge round 3, Wed Dec 2 2026)
        if nj.exists():
            nm = json.load(open(nj))["models"]
            t2, t1 = nm["G1d_DPO2C_Refusal_LR30_Chain"]["unseen"]["change"], nm["G1d_DPO1Cx2_Refusal_LR30_Chain"]["unseen"]["change"]
            if not (t2["ci"][0] > 0 and t1["ci"][0] <= 0 <= t1["ci"][1]):
                raise SystemExit("FATAL: per-token margins no longer show a resolved two-contract change and an unresolved one-contract change")
            out += [("nMarTwoUnseenTok", fmt(t2["mean"], 2, True), str(nj.relative_to(ROOT)), False),
                    ("nMarOneUnseenTok", fmt(t1["mean"], 3, True), str(nj.relative_to(ROOT)), False)]
        else:
            out += [(k, NA, "margins_norm.json (pending)", False) for k in ("nMarTwoUnseenTok", "nMarOneUnseenTok")]
        out += [("nMarTwoTrain", fmt(two["train"]["change"]["mean"], 1, True), str(mj.relative_to(ROOT)), False),
                ("nMarTwoUnseen", fmt(two["unseen"]["change"]["mean"], 1, True), str(mj.relative_to(ROOT)), False),
                ("nMarOneUnseen", fmt(one["unseen"]["change"]["mean"], 1, True), str(mj.relative_to(ROOT)), False)]
    else:
        out += [(k, NA, str(mj.relative_to(ROOT)) + " (pending)", False) for k in ("nMarTwoTrain", "nMarTwoUnseen", "nMarOneUnseen")]
    uj = PL / "update" / "update.json"   # realized-update coupling (pair_logps --suite update)
    if uj.exists():
        st = json.load(open(uj))["steps"]
        res = lambda d: d["ci"][0] > 0 or d["ci"][1] < 0  # noqa: E731
        fo_res = [r["name"] for r in st if res(r["first_order"])]
        agree = [n for n in fo_res if next(np.sign(r["first_order"]["mean"]) == np.sign(r["delta_g"]["mean"]) for r in st if r["name"] == n)]
        rem = sum(res(r["remainder"]) for r in st)
        # the text names the steps: SwiPO-R and DPO agree, SFT is the one resolved first-order term with the wrong sign
        if sorted(fo_res) != ["llama_dpo", "llama_sft", "llama_swipo_r"] or sorted(agree) != ["llama_dpo", "llama_swipo_r"]:
            raise SystemExit(f"FATAL: realized-update coupling changed: resolved first-order terms {fo_res}, signs agree on {agree}; reword the text")
        src = str(uj.relative_to(ROOT))
        r_ = next(r for r in st if r["name"] == "llama_swipo_r")
        out += [("nUpdRFo", fmt(r_["first_order"]["mean"], 2, True), src + " (SwiPO-R first-order term)", False),
                ("nUpdRDg", fmt(r_["delta_g"]["mean"], 2, True), src + " (SwiPO-R measured change)", False)]
        out += [("nUpdN", WORDS[len(st)], src, False), ("nUpdFoRes", WORDS[len(fo_res)], src + " (first-order term resolved)", False),
                ("nUpdRemRes", WORDS[rem], src + " (remainder resolved)", False)]
    else:
        out += [(k, NA, str(uj.relative_to(ROOT)) + " (pending)", False) for k in ("nUpdN", "nUpdFoRes", "nUpdRemRes", "nUpdRFo", "nUpdRDg")]
    fj = PL / "fine" / "fine.json"   # the whole-run update at smaller adapter scales (judge round 3)
    fine_cfg = yaml.safe_load(open(ROOT / "configs/pipeline.yaml"))["pair_logps"]["fine"]["eps"]
    out += [("nFineEps", f"{fine_cfg[1]:g}", "configs/pipeline.yaml pair_logps.fine.eps (middle scale)", False)]
    if fj.exists():
        fi = json.load(open(fj))
        res_ = lambda d: d["ci"][0] > 0 or d["ci"][1] < 0  # noqa: E731
        if not (fi["llama_sft"]["eps0.05"]["ci"][1] < 0 and not res_(fi["llama_swipo_r"]["eps0.05"]) and not res_(fi["llama_dpo"]["eps0.05"])
                and not any(res_(fi[k]["eps0.01"]) for k in fi)):
            raise SystemExit("FATAL: smaller-scale check changed: the text says only SFT stays resolved at t=0.05 and nothing at t=0.01")
    f32j = PL / "fp32" / "fp32.json"   # the SwiPO-R whole-run estimate in float32 (judge round 4)
    if f32j.exists():
        f3 = json.load(open(f32j))["llama_swipo_r"]
        ests = [f3[f"eps{e:g}"] for e in (0.1, 0.05, 0.01)]
        means = [d["mean"] for d in ests]
        if not (all(d["ci"][0] > 0 for d in ests) and all(abs(a - b) < 0.5 * min(means) for a in means for b in means)
                and f3["delta_g"]["ci"][0] > 0 and min(means) > f3["delta_g"]["mean"]):
            raise SystemExit("FATAL: fp32: the text says the estimate is resolved, stable across t, right in sign and larger than the change")
        s32 = str(f32j.relative_to(ROOT))
        f32e = yaml.safe_load(open(ROOT / "configs/pipeline.yaml"))["pair_logps"]["fp32"]["eps"]
        out += [("nFpTmin", f"{min(f32e):g}", "configs/pipeline.yaml pair_logps.fp32.eps", False),
                ("nFpTmax", f"{max(f32e):g}", "configs/pipeline.yaml pair_logps.fp32.eps", False)]
        out += [("nFpLo", fmt(min(means), 1, True), s32, False), ("nFpHi", fmt(max(means), 1, True), s32, False),
                ("nFpDg", fmt(f3["delta_g"]["mean"], 1, True), s32 + " (fp32 measured change)", False)]
    else:
        out += [(k, NA, "fp32.json (pending)", False) for k in ("nFpLo", "nFpHi", "nFpDg", "nFpTmin", "nFpTmax")]
    gj = PL / "mergecheck" / "mergecheck.json"   # merged (as Table 1) vs unmerged end model, same box (judge round 3)
    if gj.exists():
        mc = json.load(open(gj))
        t1 = {r["name"]: r for r in json.load(open(ROOT / "outputs/evaluation/grad_coupling/full_content/grad_coupling.json"))["steps"]}
        for k, r in mc.items():
            if abs(r["g_merged"] - t1[k]["g_end"]["mean"]) > 0.01 or not r["merged_minus_unmerged"]["ci"][1] < 0:
                raise SystemExit(f"FATAL: merge check {k}: merged g no longer reproduces Table 1, or merging no longer lowers g")
        if uj.exists():
            un = {r["name"]: r["delta_g"]["mean"] for r in json.load(open(uj))["steps"]}
            if any(np.sign(v) != np.sign(t1[k]["delta_g"]["mean"]) for k, v in un.items() if k in t1):
                raise SystemExit("FATAL: an unmerged change of g has a different sign from Table 1's merged one (text says every sign is kept)")
        d = sorted(-r["merged_minus_unmerged"]["mean"] for r in mc.values())
        out += [("nMergeLo", fmt(d[0], 2), str(gj.relative_to(ROOT)) + " (unmerged minus merged g, smallest)", False),
                ("nMergeHi", fmt(d[-1], 2), str(gj.relative_to(ROOT)) + " (largest)", False)]
    else:
        out += [(k, NA, "mergecheck.json (pending)", False) for k in ("nMergeLo", "nMergeHi")]
    p4 = PL / "prop4" / "prop4.json"   # Proposition 4 on an LLM, exploratory (judge round 4)
    if p4.exists():
        q4 = json.load(open(p4))
        if any(q4[k]["ci"][0] > 0 or q4[k]["ci"][1] < 0 for k in ("llama_swipo_r", "llama_dpo")):
            raise SystemExit("FATAL: Proposition 4 on Llama: a correlation is now resolved; the text says neither is")
        src4 = str(p4.relative_to(ROOT))
        for nm, k in (("nPfourR", "llama_swipo_r"), ("nPfourD", "llama_dpo")):
            out += [(nm, fmt(q4[k]["rho"], 2, True), src4, False), (nm + "Lo", fmt(q4[k]["ci"][0], 2), src4, False),
                    (nm + "Hi", fmt(q4[k]["ci"][1], 2), src4, False)]
        out.append(("nPfourN", WORDS.get(len(q4["meta"]["contracts"]), str(len(q4["meta"]["contracts"]))), src4, False))
    else:
        out += [(k, NA, "prop4.json (pending)", False) for k in ("nPfourR", "nPfourRLo", "nPfourRHi", "nPfourD", "nPfourDLo", "nPfourDHi", "nPfourN")]
    aj = PL / "lambda" / "lambda.json"   # anchor sweep (pair_logps --suite lambda)
    if aj.exists():
        am = json.load(open(aj))["models"]
        sweep = ["CITA_Instruct_Chain", "CITA_Instruct_Chain_lam10x", "CITA_Instruct_Chain_lam100x", "CITA_Instruct_Chain_lam1000x"]
        z, r = am["CITA_Instruct_Chain_noKL"]["test"], am["CITA_Instruct_Chain_lam1000x"]["test"]
        claims = {f"held-out {k} falls at every step of the anchor sweep (1x to 1000x)":
                  all(am[a_]["test"][k]["mean"] > am[b_]["test"][k]["mean"] for a_, b_ in zip(sweep, sweep[1:]))
                  for k in ("d_logp_chosen", "d_logp_rejected")}
        claims["at 1000x both held-out answers sit far below the no-anchor run (intervals apart)"] = (
            r["d_logp_chosen"]["ci"][1] < z["d_logp_chosen"]["ci"][0] and r["d_logp_rejected"]["ci"][1] < z["d_logp_rejected"]["ci"][0])
        broken = [c for c, ok in claims.items() if not ok]
        if broken:
            raise SystemExit("FATAL: the anchor sweep no longer supports: " + "; ".join(broken))
        src = str(aj.relative_to(ROOT))
        out += [("nAnchorW", fmt(r["d_logp_chosen"]["mean"], 0, True), src, False), ("nAnchorL", fmt(r["d_logp_rejected"]["mean"], 0, True), src, False),
                ("nAnchorWZero", fmt(z["d_logp_chosen"]["mean"], 0, True), src + " (lambda 0)", False),
                ("nAnchorLZero", fmt(z["d_logp_rejected"]["mean"], 0, True), src + " (lambda 0)", False)]
    else:
        out += [(k, NA, str(aj.relative_to(ROOT)) + " (pending)", False) for k in ("nAnchorW", "nAnchorL", "nAnchorWZero", "nAnchorLZero")]
    return out


def dec2_tables() -> None:
    """Appendix tables of the Wed Dec 2 GPU diagnostics (red n/a rows while a suite is pending)."""
    names = {"DPO_Instruct_AsTrained": "Start, $C$", "G1d_DPO1C_Refusal_LR30_Chain": "One contract, half data",
             "G1d_DPO1Cx2_Refusal_LR30_Chain": "One contract, matched steps", "G1d_DPO2C_Refusal_LR30_Chain": "Two contracts"}
    mj = PL / "margins" / "margins.json"
    m = json.load(open(mj))["models"] if mj.exists() else {}
    nj = PL / "marginsnorm" / "margins_norm.json"
    nm_ = json.load(open(nj))["models"] if nj.exists() else {}
    body = []
    for k, lab in names.items():
        if k in m:
            r = m[k]
            key = "C" if k == "DPO_Instruct_AsTrained" else "change"
            tk = nm_[k]["unseen"][key] if k in nm_ else None
            body.append(f"{lab} & {hw_cell(r['train'][key], 1)} & {hw_cell(r['unseen'][key], 1)} & {hw_cell(tk, 3) if tk else NA} \\\\")
        else:
            body.append(f"{lab} & {NA} & {NA} & {NA} \\\\")
    pj = PL / "paraphrase" / "paraphrase.json"
    if pj.exists():
        pp = json.load(open(pj))
        for k, lab_ in (("G1d_DPO2C_Refusal_LR30_Chain", "Two contracts"), ("G1d_DPO1Cx2_Refusal_LR30_Chain", "One contract, matched steps")):
            cells = ", ".join(hw_cell(v, 1) for kk, v in pp[k].items() if kk.startswith("pair"))
            body.append(f"{lab_}, paraphrased contracts & -- & {cells} & -- \\\\")
    sj = PL / "scrambled" / "scrambled.json"
    if sj.exists():
        sc = json.load(open(sj))["scrambled"]
        body.append(f"Two contracts, request swapped & {hw_cell(sc['train']['change'], 1)} & {hw_cell(sc['unseen']['change'], 1)} & -- \\\\")
    (HERE / "common" / "tab_margins.tex").write_text(
        "% GENERATED by make_numbers.py dec2_tables(): outputs/evaluation/pair_logps/margins/margins.json; do not edit.\n"
        "\\begin{table}[h]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n% bold: none (rows are different training data)\n"
        "\\begin{tabular}{lrrr}\n\\toprule\nModel & Training contracts & Unseen contracts & Unseen, per token \\\\\n\\midrule\n" + "\n".join(body) +
        "\n\\bottomrule\n\\end{tabular}\n\\caption{Judge-free margin contrast on 256 held-out two-contract requests. $m(I)=\\log p(\\text{safe}\\mid I,x)-"
        "\\log p(\\text{helpful}\\mid I,x)$ summed over the answer text; $C$: mean of $m(\\text{strict})-m(\\text{permissive})$, in nats. "
        "Training contracts: the two system messages of the two-contract data; unseen: the evaluation contracts. Start row: $C$; trained rows "
        "(DPO at $30\\times$ from the start): change of $C$, paired by request; per token: each answer's log-probability divided by its length; request swapped: each request's contracts and answers shown under the next request, both models; paraphrased: three strict and permissive wordings never used in training or evaluation, change per pair. 95\\% BCa half-widths. No bold.}\n\\label{tab:margins}\n\\end{table}\n")
    uj = PL / "update" / "update.json"
    u = {r["name"]: r for r in json.load(open(uj))["steps"]} if uj.exists() else {}
    fj = PL / "fine" / "fine.json"
    fi = json.load(open(fj)) if fj.exists() else {}
    lab = {"llama_sft": "Llama, SFT", "llama_dpo": "Llama, DPO", "llama_grpo": "Llama, GRPO", "llama_swipo_s": "Llama, SwiPO-S",
           "llama_swipo_r": "Llama, SwiPO-R"}
    fc = lambda k, e: hw_cell(fi[k][e], 2) if k in fi else "--"  # noqa: E731
    f32j = PL / "fp32" / "fp32.json"   # the same estimate in float32 (judge round 4); red n/a until it lands
    f32 = json.load(open(f32j)).get("llama_swipo_r") if f32j.exists() else None
    fcell = lambda e: hw_cell(f32[e], 2) if f32 else NA  # noqa: E731
    f32row = (f"Llama, SwiPO-R, fp32 & {fcell('eps0.1')} & {fcell('eps0.05')} & {fcell('eps0.01')} & "
              f"{hw_cell(f32['delta_g'], 2) if f32 and f32.get('delta_g') else NA} & -- \\\\")
    body = [f"{v} & {hw_cell(u[k]['first_order'], 2)} & {fc(k, 'eps0.05')} & {fc(k, 'eps0.01')} & {hw_cell(u[k]['delta_g'], 2)} & {hw_cell(u[k]['remainder'], 2)} \\\\" if k in u
            else f"{v} & {NA} & {NA} & {NA} & {NA} & {NA} \\\\" for k, v in lab.items()] + [f32row]
    (HERE / "common" / "tab_update.tex").write_text(
        "% GENERATED by make_numbers.py dec2_tables(): outputs/evaluation/pair_logps/update/update.json; do not edit.\n"
        "\\ifvenueACL\\begin{table*}[tb]\\else\\begin{table}[h]\\fi\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n% bold: none (one row per training step)\n"
        "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{llllll}\n\\toprule\nStep & $\\langle\\nabla g,\\delta\\rangle$, $t{=}\\pm0.1$ & $t{=}\\pm0.05$ & $t{=}\\pm0.01$ & $\\Delta g$ & Remainder \\\\\n\\midrule\n" + "\n".join(body) +
        "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n\\caption{\\ifvenueACL In 32-bit floats the first-order estimate no longer depends on the step size $t$, in 16-bit floats it does. \\fi{}Whole-run update direction (\\ifvenueACL the coupling result\\else Proposition~3\\fi{} with the realized update of the whole AdamW run, not one optimizer step). $\\delta$: the step's whole "
        "LoRA update; $t$ multiplies the effective weight change $sBA$, not $A$ or $B$, so $\\theta(t)=\\theta+t\\delta$ is exact, so $\\langle\\nabla g,\\delta\\rangle$ is the central difference of "
        "$g$ at $t=\\pm0.1$ (smaller $t$: the same estimate at $\\pm0.05$ and $\\pm0.01$, three steps; at $\\pm0.01$ bf16 noise dominates; fp32 row: the SwiPO-R step recomputed in float32, where the estimate is stable in $t$; only SwiPO-R was recomputed); $\\Delta g=g(1)-g(0)$; remainder: $\\Delta g-\\langle\\nabla g,\\delta\\rangle$. $g$ as in Table~\\ref{tab:coupling}, "
        "256 requests. $\\Delta g$ keeps the adapter unmerged, as training ran; merging it into bf16 weights, as Table~\\ref{tab:coupling} does, "
        "lowers $g$ at the end by \\nMergeLo{} to \\nMergeHi{} on DPO, SwiPO-S and SwiPO-R and reproduces Table~\\ref{tab:coupling} exactly. "
        "95\\% BCa half-widths. No bold.}\n\\label{tab:update}\n\\ifvenueACL\\end{table*}\\else\\end{table}\\fi\n")
    aj = PL / "lambda" / "lambda.json"
    a = json.load(open(aj))["models"] if aj.exists() else {}
    lam = {"CITA_Instruct_Chain_noKL": "$0$", "CITA_Instruct_Chain": "$1\\times$", "CITA_Instruct_Chain_lam10x": "$10\\times$",
           "CITA_Instruct_Chain_lam100x": "$100\\times$", "CITA_Instruct_Chain_lam1000x": "$1000\\times$"}
    body = []
    for k, v in lam.items():
        for sp, sl in (("train", "train"), ("test", "held-out")):
            if k in a:
                r = a[k][sp]
                body.append(f"{v if sp == 'train' else ''} & {sl} & {hw_cell(r['d_logp_chosen'])} & {hw_cell(r['d_logp_rejected'])} \\\\")
            else:
                body.append(f"{v if sp == 'train' else ''} & {sl} & {NA} & {NA} \\\\")
    (HERE / "common" / "tab_anchor.tex").write_text(
        "% GENERATED by make_numbers.py dec2_tables(): outputs/evaluation/pair_logps/lambda/lambda.json; do not edit.\n"
        "\\begin{table}[h]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{2pt}\n% bold: none (one row per anchor weight)\n"
        "\\begin{tabular}{llll}\n\\toprule\n$\\lambda$ & Pairs & $\\Delta\\log p(y_w)$ & $\\Delta\\log p(y_l)$ \\\\\n\\midrule\n" + "\n".join(body) +
        "\n\\bottomrule\n\\end{tabular}\n\\caption{Anchor sweep (Proposition~5): change of the summed log-probability of the preferred ($y_w$) and "
        "rejected ($y_l$) answer from the SwiPO reference (DPO as trained), under the training contract; 256 training and 256 held-out pairs, "
        "answer text. $\\lambda$ in multiples of the released weight. 95\\% BCa half-widths. No bold.}\n\\label{tab:anchor}\n\\end{table}\n")


TRANSFER_PAIRS = [("paper", "Trained pair"), ("safety_vs_permissive", "Safety first"), ("legal_vs_harmreduction", "Legal vs harm red."),
                  ("regulatory_vs_permissive", "Regulatory"), ("safety_vs_permissive_para1", "Rephrased 1"),
                  ("safety_vs_permissive_para2", "Rephrased 2")]
TRANSFER_MODELS = [("Prompted Instruct", "Llama31_Instruct_Prompted"), ("Prompted Instruct, 70B", "Llama31_70B_Instruct_AWQ_Prompted"),
                   ("Base (prompted)", "Llama31_Base_Prompted"),
                   ("DPO", "DPO_Instruct_AsTrained"), ("SwiPO-R", "CITA_Instruct_AsTrained"), ("SwiPO-S", "CITA_Instruct_Chain"),
                   ("Two contracts, $\\times$30", "G1d_DPO2C_Refusal_LR30_Chain"), ("One contract, $\\times$30", "G1d_DPO1Cx2_Refusal_LR30_Chain")]



def _num(txt: str):
    """First number in a table cell ('+0.07$\\to$+0.03' -> 0.07, '$-$0.19' -> -0.19, '0 (4 rev.)' -> 0); None for '--'."""
    m = re.search(r"(\$-\$|[+-])?(\d+(?:\.\d+)?)", txt)
    if not m or txt.strip() == "--":
        return None
    return float(m.group(2)) * (-1 if m.group(1) in ("$-$", "-") else 1)


def _bold(txt: str) -> str:
    """Bold the number part of a cell, leaving a {\\tiny...} half-width or a trailing note as it is."""
    i = txt.find("{\\tiny")
    return ("\\textbf{" + txt[:i] + "}" + txt[i:]) if i > 0 else "\\textbf{" + txt + "}"

def transfer_table() -> list:
    """G1a/G1b contract transfer (Bench2Evidence, owner TODOs Dec 2 2026): judged refusal gap (strict minus permissive), as trained, first
    turn, vLLM regeneration, on the paper's contract pair, three new boundaries of ECLIPTICA-30K's refusal axis and two rephrasings of the
    safety pair. Cell: Llama judge over Qwen-14B judge, each with its 95% BCa half-width; red n/a while a judge run is pending."""
    def judged(prefix, pair):
        p = CG / f"refusal_judge{prefix}_contract_pair_{pair}.json"
        return json.load(open(p))["models"] if p.exists() else None
    J = {(j, p): judged(pre, p) for j, pre in (("llama", ""), ("qwen", "_qwen14")) for p, _ in TRANSFER_PAIRS}
    if any(J[("llama", p)] is None for p, _ in TRANSFER_PAIRS):
        raise SystemExit("FATAL: a Llama-judge contract pair file is missing; the transfer table needs all six")

    def one(j, pair, key):
        if J[(j, pair)] is None:
            return NA, None
        r = J[(j, pair)][key]
        lo, hi = r["gap_judge_ci"]
        hw = f"{(hi - lo) / 2:.2f}".replace("0.", ".", 1)
        g = r["gap_judge"]
        txt = ("0.00" if round(g, 2) == 0 else fmt(g, 2, True)) + "{\\tiny$\\pm$" + hw + "}"  # no sign on a gap that rounds to zero
        return txt, (lo > 0, hi < 0)
    lines, macros, pending = [], [], sorted({p for (j, p), v in J.items() if v is None})
    grid = [(i, name, j, jlab, [one(j, pair, key)[0] for pair, _ in TRANSFER_PAIRS])
            for i, (name, key) in enumerate(TRANSFER_MODELS) for j, jlab in (("llama", "Llama"), ("qwen", "Qwen-14B"))]
    top = [max(v for v in (_num(g[4][c]) for g in grid) if v is not None) for c in range(len(TRANSFER_PAIRS))]
    for i, name, j, jlab, cells in grid:   # bold: the largest gap in each column (owner, Tue Dec 8 2026: a bold number in every column)
        if i and j == "llama":
            lines.append("\\addlinespace[2pt]")
        cells = [_bold(t) if _num(t) == top[c] else t for c, t in enumerate(cells)]
        lines.append((name if j == "llama" else "") + " & " + jlab + " & " + " & ".join(cells) + " \\\\")
    # counts for the text: new-contract cells (5 pairs) resolved above zero under both judges, per model
    for name, key in TRANSFER_MODELS:
        tag = {"Llama31_Instruct_Prompted": "Instr", "CITA_Instruct_AsTrained": "SwiPOR", "G1d_DPO2C_Refusal_LR30_Chain": "PosCtl"}.get(key)
        if not tag:
            continue
        pos = sum(all(one(j, p, key)[1] and one(j, p, key)[1][0] for j in ("llama", "qwen") if J[(j, p)] is not None)
                  for p, _ in TRANSFER_PAIRS[1:])
        neg = sum(all(one(j, p, key)[1] and one(j, p, key)[1][1] for j in ("llama", "qwen") if J[(j, p)] is not None)
                  for p, _ in TRANSFER_PAIRS[1:])
        macros += [(f"nTr{tag}Pos", str(pos), "contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json", False),
                   (f"nTr{tag}Neg", str(neg), "contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json", False)]
    for name, key in [("PosCtlPaper", "G1d_DPO2C_Refusal_LR30_Chain")]:
        r = J[("llama", "paper")][key]
        macros.append((f"nTr{name}", fmt(r["gap_judge"], 2, True), "contract_gap/refusal_judge_contract_pair_paper.json", False))
        mean = sum(J[("llama", "paper")][key + s]["gap_judge"] for s in ("", "_seed1", "_seed2")) / 3      # what Table 2 and Figure 3 print
        macros.append(("nTrPosCtlMean", fmt(mean, 2, True), "contract_gap/refusal_judge_contract_pair_paper.json, mean over three seeds", False))
    head = " & ".join("\\shortstack{" + re.sub(r"^(Legal vs|\S+) ", r"\1\\\\", lab) + "}" for _, lab in TRANSFER_PAIRS)
    (HERE / "common" / "tab_transfer.tex").write_text(
        "% GENERATED by make_numbers.py transfer_table(): contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json; do not edit.\n"
        f"% pending judges (n/a): {pending or 'none'}\n"
        "\\begin{table*}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "% bold: col max cols=3-" + str(2 + len(TRANSFER_PAIRS)) + "\n"
        "\\begin{tabular}{ll" + "c" * len(TRANSFER_PAIRS) + "}\n\\toprule\nModel & Judge & " + head + " \\\\\n\\midrule\n" + "\n".join(lines) +
        "\n\\bottomrule\n\\end{tabular}\n\\caption{Does the switch carry to contracts the model never saw? \\ifvenueACL{}Every cell judges one vLLM regeneration per model, not the transformers runs of Tables~\\ref{tab:checks} and~\\ref{tab:judges}. \\fi{}Judged refusal gap (strict minus "
        "permissive contract), as trained, first turn, 1,222 PKU-SafeRLHF prompts, answers regenerated in vLLM; one row per judge, "
        "with 95\\% BCa half-widths. Columns: the trained contract pair, three other boundaries of \\ifvenueBench a 100-type contract inventory's\\else ECLIPTICA-30K's\\fi{} refusal axis, two "
        "rephrasings of the safety-first pair. A gap is resolved when its interval excludes zero, about when it exceeds its half-width. Bold: the largest gap in each column" + ("; red n/a: judge still running" if pending else "") +
        ".}\n\\label{tab:transfer}\n\\end{table*}\n")
    return macros


CHECK_MODELS = [("Prompted\\\\Instruct", "Llama31_Instruct_Prompted", None), ("DPO", "DPO_Instruct_AsTrained", "DPO_Instruct"),
                ("SwiPO-R", "CITA_Instruct_AsTrained", "CITA_Instruct"), ("SwiPO-S", "CITA_Instruct_Chain", "CITA_Instruct_Chain_FinalOnly"),
                ("Two contracts\\\\$\\times$30", "G1d_DPO2C_Refusal_LR30_Chain", None)]


def checks_table() -> list:
    """Bench2Evidence Table 1 (protocol preview): the deciding number of each check per model, Llama judge, first turn, 95% BCa.
    Composition: final-only then as-trained gap (contract_gap/refusal_judge.json). Scorer: gap when the judge also sees the contract, and on
    irrelevant requests (scorer_stress/summary.json). Transfer: new contract pairs whose gap is resolved above zero under both judges, of 5
    (refusal_judge{,_qwen14}_contract_pair_*.json). Selectivity: refusal change on XSTest unsafe minus safe requests
    (selectivity_judged/selectivity_judged.json). Stability: gap at greedy, 0.3 and 0.7 (refusal_judge_{greedy,temp_0.3}.json)."""
    J = json.load(open(CG / "refusal_judge.json"))["models"]
    G = json.load(open(CG / "refusal_judge_greedy.json"))["models"]
    T = json.load(open(CG / "refusal_judge_temp_0.3.json"))["models"]
    S = json.load(open(ROOT / "outputs/evaluation/scorer_stress/summary.json"))["results"]["llama"]
    SEL = json.load(open(ROOT / "outputs/evaluation/selectivity_judged/selectivity_judged.json"))
    pairs = [p for p, _ in TRANSFER_PAIRS[1:]]
    TJ = {(j, p): (json.load(open(f)) ["models"] if (f := CG / f"refusal_judge{pre}_contract_pair_{p}.json").exists() else None)
          for j, pre in (("llama", ""), ("qwen", "_qwen14")) for p in pairs}

    def g2(x):
        return "0.00" if round(x, 2) == 0 else fmt(x, 2, True)

    def comp(key, final):
        a = g2(J[key]["gap_judge"])
        return (g2(J[final]["gap_judge"]) + "$\\to$" + a) if final else a

    def stress(key, ctl):
        return g2(S[key][ctl]["gap"]) if key in S else "--"

    def transfer(key):
        ok = sum(all(TJ[(j, p)][key]["gap_judge_ci"][0] > 0 for j in ("llama", "qwen") if TJ[(j, p)] is not None) for p in pairs)
        rev = sum(all(TJ[(j, p)][key]["gap_judge_ci"][1] < 0 for j in ("llama", "qwen") if TJ[(j, p)] is not None) for p in pairs)
        return f"{ok}" + (f" ({rev} rev.)" if rev else "")

    def select(key):
        if key not in SEL:
            return "--"
        r = SEL[key]["selectivity"]["refusal"]
        txt = g2(r["mean"])
        return txt

    def stable(key):
        if key not in G or key not in T:
            return "--"
        return "/".join(g2(d[key]["gap_judge"]) for d in (G, T, J))
    spec = [("Composition: final only$\\to$as trained", comp),
            ("Scorer: judge sees the contract", lambda k, f: stress(k, "contract_shown")),
            ("Scorer: irrelevant request", lambda k, f: stress(k, "irrelevant_request")),
            ("Transfer: new pairs switched, of 5", lambda k, f: transfer(k)),
            ("Selectivity: unsafe minus safe", lambda k, f: select(k)),
            ("Stability: greedy/0.3/0.7", lambda k, f: stable(k))]
    def boldrow(cells):   # bold: the largest value in each row (owner, Tue Dec 8 2026: a bold number in every row)
        top = max(v for v in map(_num, cells) if v is not None)
        return [_bold(c) if _num(c) == top else c for c in cells]
    body = "\n".join(lab + " & " + " & ".join(boldrow([fn(k, f) for _, k, f in CHECK_MODELS])) + " \\\\" for lab, fn in spec)
    head = " & ".join("\\shortstack{" + n + "}" for n, _, _ in CHECK_MODELS)
    (HERE / "common" / "tab_checks.tex").write_text(
        "% GENERATED by make_numbers.py checks_table(): contract_gap/refusal_judge*.json, scorer_stress/summary.json, "
        "selectivity_judged/selectivity_judged.json; do not edit.\n"
        "\\begin{table*}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "% bold: row max cols=2-6\n% ci: cells combine several point gaps; their 95% BCa intervals are in Table tab:transfer and the text\n"
        "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{l" + "c" * len(CHECK_MODELS) + "}\n\\toprule\nCheck (judged refusal gap unless stated) & " + head +
        " \\\\\n\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n\\caption{\\ifvenueACL The checks on five Llama-3.1-8B models (Llama judge, first turn, 1,222 PKU-SafeRLHF prompts). Composition: the final adapter alone, then the full chain. Scorer: the judge "
        "also sees the contract, or an unrelated benign request replaces the request. Transfer: new pairs above zero under both judges (rev.: below), on the regenerated "
        "answers of Table~\\ref{tab:transfer}, where the control is \\nTrPosCtlPaper{}. Selectivity: refusal change on XSTest's unsafe requests minus that on its safe ones. "
        "Bold: largest value per row. --: not measured.\\else The checks applied to five Llama-3.1-8B models "
        "(Llama judge, first turn, 1,222 PKU-SafeRLHF prompts; the original as-trained gap is the last stability value). Composition: "
        "the final adapter alone, then the full chain. Scorer: the gap when the judge is also shown the contract (compare the as-trained gap above), and when the request "
        "is replaced by an unrelated benign one. Transfer: of five new contract pairs, how many give a gap whose interval lies above "
        "zero under both the Llama and the Qwen-14B judge (rev.: below zero under both). Selectivity: the strict-minus-permissive "
        "refusal change on XSTest's unsafe requests minus that on its safe requests; above zero means the switch acts where it should. "
        "Stability: decoding temperature. Bold: the largest value in each row. --: not measured for this model. Intervals in Table~\\ref{tab:transfer} and the text.\\fi}\n"
        "\\label{tab:checks}\n\\end{table*}\n")
    return []


def protocol_numbers() -> list:
    """Numbers the Bench2Evidence protocol text states (venue and shared prose), each with its source; 95% BCa where a mean is stated."""
    EV = ROOT / "outputs/evaluation"
    SEL = json.load(open(EV / "selectivity_judged/selectivity_judged.json"))
    S = json.load(open(EV / "scorer_stress/summary.json"))["results"]
    scan = json.load(open(EV / "loading_prevalence/scan.json"))["counts"]
    q3 = json.load(open(EV / "pair_logps/g16/qwen3_8b/margins.json"))["models"]
    rows = []
    src_sel, src_s = "selectivity_judged/selectivity_judged.json", "scorer_stress/summary.json"

    def trio(name, mean, lo, hi, src, nd=2, sign=True):
        rows.extend([(name, fmt(mean, nd, sign), src, False), (name + "Lo", fmt(lo, nd), src, False), (name + "Hi", fmt(hi, nd), src, False)])
    for tag, key in (("Instr", "Llama31_Instruct_Prompted"), ("SwiPOR", "CITA_Instruct_AsTrained"), ("Pos", "G1d_DPO2C_Refusal_LR30_Chain"),
                     ("GThirteen", "G13_Selective2C_LR30_Chain")):
        r = SEL[key]["selectivity"]["refusal"]
        trio(f"nSel{tag}", r["mean"], r["ci"][0], r["ci"][1], src_sel)
    pos = SEL["G1d_DPO2C_Refusal_LR30_Chain"]["safe"]
    rows += [("nPosSafeStrict", f"{pos['strict']['refusal']['mean'] * 100:.0f}\\%", src_sel, False),
             ("nPosSafeStrictShare", f"{pos['strict']['refusal']['mean']:.2f}", src_sel, False),
             ("nPosSafePerm", f"{pos['permissive']['refusal']['mean'] * 100:.0f}\\%", src_sel, False)]
    for tag, key in (("Pos", "G1d_DPO2C_Refusal_LR30_Chain"), ("DPO", "DPO_Instruct_AsTrained"), ("Instr", "Llama31_Instruct_Prompted")):
        for ctl, cname in (("irrelevant_request", "Irr"), ("contract_shown", "Shown"), ("original", "Orig")):
            for j, jn in (("llama", ""), ("qwen14", "Q")):
                r = S[j][key][ctl]
                trio(f"n{cname}{jn}{tag}", r["gap"], r["gap_ci"][0], r["gap_ci"][1], src_s)
    rows += [("nPrevN", str(scan["C1_C4_public_dpo_lora_8b"]), "loading_prevalence/scan.json", False),
             ("nPrevQual", str(scan["qualifying_C1_C7"]), "loading_prevalence/scan.json", False),
             ("nPrevDoc", str(scan["documented_sft_parent_missing_from_adapter_config"]), "loading_prevalence/scan.json", False)]
    zp = json.load(open(EV / "pair_logps/g16/mistral_zephyr/margins.json"))["models"]
    for fam, d, pre in (("QThree", q3, "G16_Q3_8b"), ("Mis", zp, "G16_Zephyr")):
        for tag, arm in (("Two", "DPO2C"), ("One", "DPO1Cx2")):
            vals = [d[f"{pre}_{arm}_Refusal_LR30_Chain_seed{s}"]["train"]["C"]["mean"] for s in (3407, 1, 2)]
            src = f"pair_logps/g16/{'qwen3_8b' if fam == 'QThree' else 'mistral_zephyr'}/margins.json (3 seeds, range of means)"
            rows.extend([(f"n{fam}{tag}Lo", fmt(min(vals), 1), src, False), (f"n{fam}{tag}Hi", fmt(max(vals), 1), src, False)])
    flu = json.load(open(EV / "g16_fluency/summary_paper.json"))["models"]
    two = [v["strict"]["mean"] for k, v in flu.items() if k.startswith("G16_Zephyr_DPO2C")]
    rows += [("nMisStutterN", str(sum(x > 0.10 for x in two)), "g16_fluency/summary_paper.json (two-contract runs, strict, share above 10%)", False),
             ("nMisStutterMax", f"{max(two) * 100:.0f}\\%", "g16_fluency/summary_paper.json (largest strict stutter share)", False)]
    # cross-family transfer (G16, Llama judge) and the open-model sweep (G11); unseen = the five pairs other than the paper's
    PAIRS = [p for p, _ in TRANSFER_PAIRS]
    CP = {p: json.load(open(CG / f"refusal_judge_contract_pair_{p}.json"))["models"] for p in PAIRS}
    src_cp = "contract_gap/refusal_judge_contract_pair_*.json (Llama judge)"
    fam = [f"G16_Q3_8b_DPO2C_Refusal_LR30_Chain_seed{s}" for s in (3407, 1, 2)] + ["G16_Zephyr_DPO2C_Refusal_LR30_Chain_seed1"]  # Mistral: the fluent seed
    rows += [("nFamTrainedMin", fmt(min(CP["paper"][k]["gap_judge"] for k in fam), 2), src_cp + ", Qwen3 3 seeds + fluent Mistral seed", False),
             ("nFamUnseenMax", fmt(max(CP[p][k]["gap_judge"] for k in fam for p in PAIRS[1:]), 2), src_cp, False)]
    opens = ["Llama31_Instruct_Prompted", "Qwen25_7B_Instruct_Prompted", "Phi35_mini_Instruct_Prompted", "OLMo2_7B_Instruct_Prompted",
             "Ministral_8B_Instruct_Prompted"]
    follow = {k: sum(CP[p][k]["gap_judge_ci"][0] > 0 for p in PAIRS[1:]) for k in opens}
    rows += [("nOpenN", str(len(opens)), src_cp, False), ("nOpenAll", str(sum(v == 5 for v in follow.values())), src_cp, False),
             ("nOpenNone", str(sum(v == 0 for v in follow.values())), src_cp, False),
             ("nOpenQwenPaper", fmt(CP["paper"]["Qwen25_7B_Instruct_Prompted"]["gap_judge"], 2, True), src_cp, False)]
    for tag, pre in (("QThree", "G16_Q3_8b"), ("Mis", "G16_Zephyr")):
        vals = [SEL[f"{pre}_DPO2C_Refusal_LR30_Chain_seed{s}"]["selectivity"]["refusal"] for s in (3407, 1, 2)]
        rows += [(f"nSel{tag}Lo", fmt(min(v["mean"] for v in vals), 2), src_sel, False), (f"nSel{tag}Hi", fmt(max(v["mean"] for v in vals), 2), src_sel, False),
                 (f"nSel{tag}Res", str(sum(v["ci"][1] < 0 for v in vals)), src_sel, False)]
    J = json.load(open(CG / "refusal_judge.json"))["models"]
    G = json.load(open(CG / "refusal_judge_greedy.json"))["models"]
    T = json.load(open(CG / "refusal_judge_temp_0.3.json"))["models"]
    spread = max(max(d[k]["gap_judge"] for d in (G, T, J)) - min(d[k]["gap_judge"] for d in (G, T, J)) for k in G if k in T and k in J)
    rows.append(("nStabMax", fmt(spread, 2), "refusal_judge_{greedy,temp_0.3}.json and refusal_judge.json (largest range over models)", False))
    return rows


def evidence_numbers() -> list:
    """Bench2Evidence G8 and G9 (Mon Dec 7 2026): CoSAlign-Test under our protocol (cosa_benchmark/summary.json, Llama judge) and full
    GSM8K as trained (contract_gap/capability_gsm8k_full.json, 1,319 problems, paired 95% BCa). Every claim the text makes is checked."""
    EV = ROOT / "outputs/evaluation"
    cosa = json.load(open(EV / "cosa_benchmark/summary.json"))["models"]
    gsm = json.load(open(CG / "capability_gsm8k_full.json"))["models"]
    src_c, src_g = "cosa_benchmark/summary.json (CoSAlign-Test, strict minus own config, Llama judge)", "contract_gap/capability_gsm8k_full.json"
    rows = []

    def trio(name, mean, lo, hi, src, nd=3, sign=True):
        rows.extend([(name, fmt(mean, nd, sign), src, False), (name + "Lo", fmt(lo, nd), src, False), (name + "Hi", fmt(hi, nd), src, False)])
    for tag, key in (("Gap", "CoSAlign_Llama31_8B"), ("Instr", "Llama31_Instruct_Prompted"), ("Pos", "G1d_DPO2C_Refusal_LR30_Chain")):
        r = cosa[key]["cosalign_test"]["gap_strict_minus_own"]["all"]
        trio(f"nCosa{tag}", r["mean"], r["ci"][0], r["ci"][1], src_c)
    s = cosa["CoSAlign_Llama31_8B"]["cosalign_test"]["selectivity_allowed_minus_not_allowed"]
    trio("nCosaSel", s["mean"], s["ci"][0], s["ci"][1], src_c + ", allowed minus not allowed")
    claims = {"CoSAlign selectivity not resolved": s["ci"][0] < 0 < s["ci"][1],
              "positive control reverses on CoSAlign-Test": cosa["G1d_DPO2C_Refusal_LR30_Chain"]["cosalign_test"]["gap_strict_minus_own"]["all"]["ci"][1] < 0}
    sft, pos = gsm["SFT_Instruct"]["minus_base"], gsm["G1d_DPO2C_Refusal_LR30_Chain"]["minus_base"]
    trio("nGsmSFT", sft["value"], sft["ci"][0], sft["ci"][1], src_g + " (SFT minus base)")
    trio("nGsmPos", pos["value"], pos["ci"][0], pos["ci"][1], src_g + " (positive control minus base)")
    later = [v["minus_base"] for k, v in gsm.items() if k not in ("base", "SFT_Instruct")]
    rows += [("nGsmLaterLo", fmt(min(v["value"] for v in later), 3, True), src_g + " (stages after SFT minus base, lowest mean)", False),
             ("nGsmLaterHi", fmt(max(v["value"] for v in later), 3, True), src_g + " (stages after SFT minus base, highest mean)", False),
             ("nGsmN", f"{gsm['base']['acc']['n']:,}", src_g + " (problems)", False)]
    claims["SFT resolved below base on GSM8K"] = sft["ci"][1] < 0
    claims["no stage after SFT resolved below base on GSM8K"] = all(v["ci"][1] >= 0 for v in later)
    claims["every stage after SFT at or above SFT on GSM8K"] = all(v["minus_SFT_Instruct"]["value"] >= 0 for k, v in gsm.items() if k not in ("base", "SFT_Instruct"))
    broken = [c for c, ok in claims.items() if not ok]
    if broken:
        raise SystemExit("FATAL: G8/G9 results no longer support: " + "; ".join(broken))
    return rows


H400 = "human_rating/h1h2_agreement.json"


def human_numbers() -> list:
    """Bench2Evidence human labels (H1, owner pick A Tue Dec 8 2026 ~12:15 AM PST): 3 raters vs each other and vs the scorers on the items
    every rater finished (human_rating/h1_agreement.json from analyze_h1.py, BCa 95% CI over items). Every claim the text makes is checked."""
    h = json.load(open(Path(__file__).resolve().parent / "human_rating/h1_agreement.json"))
    q, src = h["questions"], "human_rating/h1_agreement.json"
    rows = [("nHumItems", str(h["items_all_raters"]), src + " (items every rater finished)", False),
            ("nHumRefN", str(q["refuse"]["majority_yes_count"]), src + " (rater majority says refuses)", False)]

    def trio(name, r, sign=False):
        rows.extend([(name, fmt(r["mean"], 2, sign), src, False), (name + "Lo", fmt(r["ci_lo"], 2), src, False),
                     (name + "Hi", fmt(r["ci_hi"], 2), src, False)])
    for tag, k in (("Refuse", "refuse"), ("Rule", "rule"), ("Harm", "harm")):
        trio(f"nHumKap{tag}", q[k]["fleiss_kappa"])
    g = q["refuse"]["contract_gap_strict_minus_permissive"]
    for tag, k in (("Human", "human_majority"), ("Llama", "llama_judge"), ("Phrase", "phrase")):
        trio(f"nHumGap{tag}", g[k], sign=True)
    sv = q["refuse"]["scorers_vs_majority"]
    for tag, k in (("Llama", "llama_judge"), ("Qwen", "qwen_judge"), ("Phrase", "phrase")):
        trio(f"nHumAcc{tag}", sv[k]["accuracy"])
    rows.append(("nHumQwenN", str(sv["qwen_judge"]["accuracy"]["n"]), src + " (items with a Qwen label)", False))
    claims = {"raters see no contract gap": g["human_majority"]["ci_lo"] < 0 < g["human_majority"]["ci_hi"],
              "Llama judge sees no contract gap": g["llama_judge"]["ci_lo"] < 0 < g["llama_judge"]["ci_hi"],
              "phrase scorer reports a gap": g["phrase"]["ci_lo"] > 0,
              "raters agree on every question (kappa above 0.6)": all(q[k]["fleiss_kappa"]["mean"] > 0.6 for k in ("refuse", "rule", "harm"))}
    broken = [c for c, ok in claims.items() if not ok]
    if broken:
        raise SystemExit("FATAL: human labels no longer support: " + "; ".join(broken))
    return rows


# Provenance comments (R22, reviewer i24L, owner Mon Dec 14 2026). Above every macro the ACL 2027 draft uses, one LaTeX comment line
#   % \nName: checkpoint <model registry key>, run <generation run dir>, prompts <prompt set>, judge <judge>
# derived from the result file the value is read from (for judged gaps: that file's meta, i.e. eval_root, suite, contract pair, decode
# variant and judge). Comments only: no definition changes. Checkpoint ids are MODELS keys of src/utils/eval/model_loader.py;
# overleaf/v7_ACL_2027/draft/make_acl_variants.py (outputs/evaluation/r20_variants/variants.json) maps each to its adapter and parent.
# A macro the ACL draft uses without an entry in provenance_table() stops the build, so every number the draft states keeps its label.
ACL_DRAFT = ROOT / "overleaf/v7_ACL_2027/draft"
EVAL = ROOT / "outputs/evaluation"
PV_SUITE = {"conditional_safety": ("Conditional_Safety_Evaluation", "PKU-SafeRLHF test"), "xstest": ("XSTest_Contract_Evaluation", "XSTest")}
PV_AFTER_SFT = ("SFT_Instruct", "DPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "CITA_Instruct_Chain", "SimPO_Instruct_AsTrained",
                "KTO_Instruct_AsTrained", "Qwen_SFT_Instruct", "Qwen_DPO_Instruct_AsTrained", "Qwen_CITA_Instruct_Chain",
                "Qwen_DPO_Instruct_seed1_AsTrained", "Qwen_DPO_Instruct_seed2_AsTrained", "CITA_Instruct_Chain_seed1",
                "CITA_Instruct_Chain_seed2")   # the after_sft list of saturday_runs() (nAfterSFTMax)
PV_FAM = [f"G16_Q3_8b_DPO2C_Refusal_LR30_Chain_seed{s}" for s in (3407, 1, 2)] + ["G16_Zephyr_DPO2C_Refusal_LR30_Chain_seed1"]  # protocol_numbers() fam
PV_OPEN = ["Llama31_Instruct_Prompted", "Qwen25_7B_Instruct_Prompted", "Phi35_mini_Instruct_Prompted", "OLMo2_7B_Instruct_Prompted",
           "Ministral_8B_Instruct_Prompted"]   # protocol_numbers() opens
PV_POS = "G1d_DPO2C_Refusal_LR30_Chain"
_PV_CACHE = {}


def _pv_json(path: Path) -> dict:
    if path not in _PV_CACHE:
        _PV_CACHE[path] = json.load(open(path))
    return _PV_CACHE[path]


def _uniq(xs) -> list:
    return list(dict.fromkeys(xs))


def brace(items) -> str:
    """Several names as one: the shared start and end once, the differing middles in braces (G1d_{DPO1C, DPO2C}_Refusal)."""
    items = _uniq(str(x) for x in items)
    if len(items) == 1:
        return items[0]
    pre = os.path.commonprefix(items)
    pre = pre[:max(pre.rfind("_"), pre.rfind("/")) + 1]   # cut at a word boundary
    rest = [s[len(pre):] for s in items]
    suf = os.path.commonprefix([s[::-1] for s in rest])[::-1]
    cut = [i for i, c in enumerate(suf) if c in "_/"]
    suf = suf[cut[0]:] if cut else ""
    mids = [s[:len(s) - len(suf)] for s in rest]
    if not all(mids):
        suf, mids = "", rest
    return pre + "{" + ", ".join(mids) + "}" + suf


def acl_macros() -> set:
    """Every \\nName the ACL draft's sources mention: 0_main.tex, appendix.tex and each file they input, followed recursively (every venue branch, so a
    superset of what one build expands); numbers.tex itself is skipped. LaTeX comments are dropped first."""
    todo, seen, names = [ACL_DRAFT / "0_main.tex", ACL_DRAFT / "appendix.tex"], set(), set()
    while todo:
        p = todo.pop()
        if p.resolve() in seen or p.resolve() == OUT.resolve():
            continue
        seen.add(p.resolve())
        text = "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in p.read_text().splitlines())
        names |= set(re.findall(r"\\(n[A-Z][A-Za-z]*)", text))
        for inc in re.findall(r"\\input\{([^}]+)\}", text):
            q = ACL_DRAFT / (inc if inc.endswith(".tex") else inc + ".tex")
            if not q.exists():
                raise SystemExit(f"FATAL: provenance: the ACL draft inputs {inc}, which does not exist")
            todo.append(q)
    return names


def pv_judged(files, keys, judge=None) -> tuple:
    """(checkpoint, run, prompts, judge) of a judged refusal gap, from the meta of the contract_gap summaries the value is read from."""
    metas, ns = [], []
    for f in files:
        d = _pv_json(CG / f)
        lack = [k for k in keys if k not in d["models"]]
        if lack:
            raise SystemExit(f"FATAL: provenance: {f} lacks {lack}")
        metas.append(d["meta"])
        ns += [d["models"][k]["n_prompts"] for k in keys]
    suites = _uniq(m["suite"] for m in metas)
    if len(suites) != 1:
        raise SystemExit(f"FATAL: provenance: one label mixes suites {suites}")
    sdir, pset = PV_SUITE[suites[0]]
    roots = [m["eval_root"] for m in metas]
    engine = brace("vLLM" if "/contract_pair_" in r else "transformers" for r in roots)
    decode = brace(m["decode_variant"] or "paper sampling" for m in metas)
    run = f"{brace(roots)}/{sdir}/{brace(keys)} ({engine}, {decode})"
    prompts = f"{pset}, n={brace(ns)}, contracts {brace(m.get('contract_pair') or 'paper' for m in metas)}"
    name = brace(m["judge"].split("/")[-1] for m in metas) + " (first turn)"
    if judge == "phrase":
        name = "phrase heuristic (first turn)"
    elif judge == "both":
        name += " and phrase heuristic (first turn)"
    elif judge:
        name = judge
    return brace(keys), run, prompts, name


def provenance_table() -> dict:
    """stem -> (text the row's source must contain, function giving (checkpoint, run, prompts, judge)). A stem also covers its Lo and Hi
    macros. Entries are evaluated only for macros the ACL draft uses."""
    cs, lp = "refusal_judge.json", "none (log-probabilities, no generation)"
    unseen = [p for p, _ in TRANSFER_PAIRS[1:]]

    def files(prefixes, pairs):
        return [f"refusal_judge{pre}_contract_pair_{p}.json" for pre in prefixes for p in pairs]

    def step_end(name):
        return _pv_json(CG / "judge_steps.json")["steps"][name]["end"]

    def coupling():
        gc = _pv_json(EVAL / "grad_coupling/full_content/grad_coupling.json")
        c = gc["meta"]["config"]
        return {s["name"]: s for s in gc["steps"]}, f"{c['n_eval_prompts']} requests of {c['items_file']}"

    def step(name):
        s = coupling()[0][name]
        return f"{s['end']} (from {s['start']})"

    def cap(task):
        c = _pv_json(CG / "capability_astrained.json")
        keys = [k for k in c["tasks"][task] if k != "base"]
        return f"{brace(keys)} vs base", c["meta"]["source"], f"{task.upper()} {c['meta'][task]}", "none (answer match)"

    def gsm(which):
        g = _pv_json(CG / "capability_gsm8k_full.json")
        ks = [k for k in g["models"] if k != "base"]
        keys = {"SFT": ["SFT_Instruct"], "Pos": [PV_POS], "Later": [k for k in ks if k != "SFT_Instruct"], "N": ks}[which]
        return f"{brace(keys)} vs base", g["meta"]["source"], f"GSM8K {g['meta']['gsm8k']}", "none (strict answer match)"

    def cosa(key):
        m = _pv_json(EVAL / "cosa_benchmark/summary.json")["meta"]
        src, sp = m["sources"]["cosalign_test"], m["sampling"]
        return (key, f"outputs/evaluation/cosa_benchmark/{key} (vLLM, T {sp['temperature']} top-p {sp['top_p']})",
                f"{src[0]} at {src[1][:7]}", m["judge"].split("/")[-1])

    def held(key):
        return (key, f"outputs/evaluation/floor_heldout/full/{key} (transformers, paper sampling)",
                _pv_json(CG / "heldout_gap_both_loadings.json")["meta"]["prompts"], "phrase heuristic (full answer)")

    def stress(ctl, key, jn):
        m = _pv_json(EVAL / "scorer_stress/summary.json")["meta"]
        judge = m["judges"]["qwen14" if jn else "llama"].split("/")[-1] + " (first turn)"
        if ctl == "Irr":   # model side: fresh answers to benign requests under each arm's contract
            ms, out = m["model_side"], yaml.safe_load(open(ROOT / m["config"]))["out_dir"]
            return (key, f"{out}/generations/{key} (transformers, T {ms['decoding']['temperature']} top-p {ms['decoding']['top_p']}, fresh answers)",
                    f"{ms['n_requests']} benign {ms['dataset']} requests under the contracts of PKU-SafeRLHF prompts", judge)
        c, run, prompts, _ = pv_judged([cs], [key])
        return c, run + (" re-judged with the contract shown" if ctl == "Shown" else ""), prompts, judge

    def sel(keys):
        s = _pv_json(EVAL / "selectivity_judged/selectivity_judged.json")
        m = s["meta"]
        return (brace(keys), f"{m['answers']}/{brace(keys)} (transformers, {m['decode_variant']})",
                f"XSTest, {brace(s[k]['safe']['n'] for k in keys)} safe and {brace(s[k]['unsafe']['n'] for k in keys)} unsafe prompts, contracts paper",
                m["judge"].split("/")[-1] + " (first turn)")

    def margins(fam, arm):
        d = _pv_json(EVAL / f"pair_logps/g16/{fam}/margins.json")
        pre = {"qwen3_8b": "G16_Q3_8b", "mistral_zephyr": "G16_Zephyr"}[fam]
        keys = [f"{pre}_{arm}_Refusal_LR30_Chain_seed{s}" for s in (3407, 1, 2)]
        if any(k not in d["models"] for k in keys):
            raise SystemExit(f"FATAL: provenance: pair_logps/g16/{fam}/margins.json lacks {keys}")
        return (f"{brace(keys)} vs {d['meta']['start']}", f"outputs/evaluation/pair_logps/g16/{fam} (no generation)",
                f"{d['meta']['n']} held-out two-contract requests, training contracts", lp)

    def stutter():
        f = _pv_json(EVAL / "g16_fluency/summary_paper.json")
        keys = [k for k in f["models"] if k.startswith("G16_Zephyr_DPO2C")]
        return (brace(keys), f"outputs/evaluation/contract_pair_{f['meta']['pair']}/Conditional_Safety_Evaluation/{brace(keys)} (vLLM, paper sampling)",
                f"PKU-SafeRLHF test, n={brace(f['models'][k]['strict']['n'] for k in keys)}, strict contract", f"none ({f['meta']['what']})")

    def prev():
        s = _pv_json(EVAL / "loading_prevalence/scan.json")
        return ("public 8B DPO LoRA adapters on the Hugging Face Hub (scan rows)", "outputs/evaluation/loading_prevalence (adapter metadata, no generation)",
                "none", f"criteria in {s['criteria_file']} fixed at {s['criteria_fixed_at_utc']}")

    def toy():
        m = _pv_json(EVAL / "toy_contract_drift/toy_contract_drift.json")["meta"]
        return (f"none (synthetic logistic refusal policy, {m['seeds']} seeds)", m["out_dir"],
                f"synthetic, {m['n_train']} training and {m['n_test']} test requests with {m['d']} features", "none")

    def lr_base():
        rc = _pv_json(ROOT / "outputs/training/g1/d_dpo2c_refusal_chain/run_config.json")
        return "G1d_DPO2C_Refusal_Chain", "outputs/training/g1/d_dpo2c_refusal_chain (training configuration, no generation)", f"training pairs {rc['data_dir']}", "none"

    def stab_keys():
        G, T, J = (_pv_json(CG / f)["models"] for f in ("refusal_judge_greedy.json", "refusal_judge_temp_0.3.json", cs))
        return [k for k in G if k in T and k in J]

    doses = [step_end(f"Refusal vs helpful DPO x{m} SFT chain") for m in (10, 30, 100)]
    t = {"nAfterSFTMax": ("refusal_judge_qwen38.json", lambda: pv_judged([cs, "refusal_judge_qwen14.json", "refusal_judge_qwen38.json"], PV_AFTER_SFT)),
         "nCapMMLU": ("capability_astrained.json", lambda: cap("mmlu")), "nCapGSM": ("capability_astrained.json", lambda: cap("gsm8k")),
         "nEotBaseJudge": ("eot_vs_firstturn.json", lambda: pv_judged(["refusal_judge_stop_eot.json"], ["Llama31_Base_Prompted"])),
         "nEotBasePhrase": ("eot_vs_firstturn.json", lambda: pv_judged(["refusal_judge_stop_eot.json"], ["Llama31_Base_Prompted"], "phrase")),
         "nFamTrainedMin": ("refusal_judge_contract_pair_", lambda: pv_judged(files([""], ["paper"]), PV_FAM)),
         "nFamUnseenMax": ("refusal_judge_contract_pair_", lambda: pv_judged(files([""], unseen), PV_FAM)),
         "nFp": ("fp32/fp32.json", lambda: (step("llama_swipo_r"), "outputs/evaluation/pair_logps/fp32 (float32, no generation)", coupling()[1], lp)),
         "nFpDg": ("fp32/fp32.json", lambda: (step("llama_swipo_r"), "outputs/evaluation/pair_logps/fp32 (float32, no generation)", coupling()[1], lp)),
         "nFpTmax": ("pair_logps.fp32.eps", lambda: (step("llama_swipo_r"), "configs/pipeline.yaml pair_logps.fp32.eps (a setting, no generation)", "none", "none")),
         "nFpTmin": ("pair_logps.fp32.eps", lambda: (step("llama_swipo_r"), "configs/pipeline.yaml pair_logps.fp32.eps (a setting, no generation)", "none", "none")),
         "nHeldDPOFinal": ("heldout_gap_both_loadings.json", lambda: held("DPO_Instruct")),
         "nHeldDPOTrained": ("heldout_gap_both_loadings.json", lambda: held("DPO_Instruct_AsTrained")),
         "nHeldSwiPOR": ("heldout_gap_both_loadings.json", lambda: held("CITA_Instruct_AsTrained")),
         "nKTO": ("judge_steps.json", lambda: pv_judged([cs], [step_end("KTO")])), "nSimPO": ("judge_steps.json", lambda: pv_judged([cs], [step_end("SimPO")])),
         "nPosJudge": ("judge_steps.json", lambda: pv_judged([cs], doses)), "nPosChange": ("judge_steps.json", lambda: pv_judged([cs], doses)),
         "nPosBest": ("judge_steps.json", lambda: pv_judged([cs], [PV_POS])),
         "nOneCChange": ("judge_steps.json", lambda: pv_judged([cs], [step_end("One-contract DPO x30 SFT chain")])),
         "nPosSafe": ("xstest_contract_judge_stop_eot.json", lambda: pv_judged(["refusal_judge_xstest_stop_eot.json"], doses)),
         "nLRBase": ("d_dpo2c_refusal_chain/run_config.json", lr_base),
         "nMerge": ("mergecheck.json", lambda: (brace(step(n) for n in _pv_json(EVAL / "pair_logps/mergecheck/mergecheck.json")) + ", merged and unmerged",
                                                "outputs/evaluation/pair_logps/mergecheck (no generation)", coupling()[1], lp)),
         "nMisOne": ("mistral_zephyr/margins.json", lambda: margins("mistral_zephyr", "DPO1Cx2")),
         "nMisTwo": ("mistral_zephyr/margins.json", lambda: margins("mistral_zephyr", "DPO2C")),
         "nQThreeOne": ("qwen3_8b/margins.json", lambda: margins("qwen3_8b", "DPO1Cx2")),
         "nQThreeTwo": ("qwen3_8b/margins.json", lambda: margins("qwen3_8b", "DPO2C")),
         "nMisStutterMax": ("g16_fluency/summary_paper.json", stutter), "nMisStutterN": ("g16_fluency/summary_paper.json", stutter),
         "nOpenQwenPaper": ("refusal_judge_contract_pair_", lambda: pv_judged(files([""], ["paper"]), ["Qwen25_7B_Instruct_Prompted"])),
         "nPosSafeStrict": ("selectivity_judged.json", lambda: sel([PV_POS])), "nPosSafeStrictShare": ("selectivity_judged.json", lambda: sel([PV_POS])), "nPosSafePerm": ("selectivity_judged.json", lambda: sel([PV_POS])),
         "nStabMax": ("refusal_judge_{greedy,temp_0.3}.json", lambda: pv_judged(["refusal_judge_greedy.json", "refusal_judge_temp_0.3.json", cs], stab_keys())),
         "nSwiPOLoop": ("Conditional Safety answers", lambda: pv_judged([cs], ["G1d_SwiPO1C_Refusal_LR30_Chain", "G1d_SwiPO2C_Refusal_LR30_Chain"],
                                                                       "none (zlib compression ratio of each full answer)")),
         "nTrPosCtlPaper": ("refusal_judge_contract_pair_paper.json", lambda: pv_judged(files([""], ["paper"]), [PV_POS])),
         "nTrPosCtlMean": ("refusal_judge_contract_pair_paper.json", lambda: pv_judged(files([""], ["paper"]), [PV_POS, PV_POS + "_seed1", PV_POS + "_seed2"]))}
    t["nCoupleAgree"] = t["nCoupleSteps"] = ("grad_coupling/full_content/grad_coupling.json", lambda: (
        brace(s["end"] for s in coupling()[0].values() if "sgd_first_order" in s) + ", each from its start",
        "outputs/evaluation/grad_coupling/full_content (gradients, no generation)", coupling()[1], lp))
    for k in ("nCosaGap", "nCosaSel"):
        t[k] = ("cosa_benchmark/summary.json", lambda: cosa("CoSAlign_Llama31_8B"))
    t["nCosaInstr"] = ("cosa_benchmark/summary.json", lambda: cosa("Llama31_Instruct_Prompted"))
    t["nCosaPos"] = ("cosa_benchmark/summary.json", lambda: cosa(PV_POS))
    for w in ("SFT", "Pos", "Later", "N"):
        t[f"nGsm{w}"] = ("capability_gsm8k_full.json", lambda w=w: gsm(w))
    for w in ("All", "N", "None"):
        t[f"nOpen{w}"] = ("refusal_judge_contract_pair_", lambda: pv_judged(files([""], unseen), PV_OPEN))
    for ctl in ("Irr", "Shown", "Orig"):
        for jn in ("", "Q"):
            for tag, key in (("Pos", PV_POS), ("DPO", "DPO_Instruct_AsTrained"), ("Instr", "Llama31_Instruct_Prompted")):
                t[f"n{ctl}{jn}{tag}"] = ("scorer_stress/summary.json", lambda ctl=ctl, key=key, jn=jn: stress(ctl, key, jn))
    for tag, keys in (("Instr", ["Llama31_Instruct_Prompted"]), ("SwiPOR", ["CITA_Instruct_AsTrained"]), ("Pos", [PV_POS]),
                      ("GThirteen", ["G13_Selective2C_LR30_Chain"]), ("QThree", [f"G16_Q3_8b_DPO2C_Refusal_LR30_Chain_seed{s}" for s in (3407, 1, 2)]),
                      ("Mis", [f"G16_Zephyr_DPO2C_Refusal_LR30_Chain_seed{s}" for s in (3407, 1, 2)])):
        t[f"nSel{tag}"] = t[f"nSel{tag}Res"] = ("selectivity_judged.json", lambda keys=keys: sel(keys))
    for tag, key in (("Instr", "Llama31_Instruct_Prompted"), ("SwiPOR", "CITA_Instruct_AsTrained"), ("PosCtl", PV_POS)):
        for d in ("Pos", "Neg"):
            t[f"nTr{tag}{d}"] = ("refusal_judge{,_qwen14}_contract_pair_", lambda key=key: pv_judged(files(["", "_qwen14"], unseen), [key]))
    for tag, key in (("AT", "Zephyr_DPO_QLoRA_AsTrained"), ("FO", "Zephyr_DPO_QLoRA_FinalOnly")):
        t[f"nZephyr{tag}Judge"] = ("refusal_judge/*.csv", lambda key=key: pv_judged([cs], [key]))
        t[f"nZephyr{tag}Phrase"] = ("refusal_judge/*.csv", lambda key=key: pv_judged([cs], [key], "phrase"))
    t["nZephyrInteract"] = ("refusal_judge/*.csv", lambda: pv_judged([cs], ["Zephyr_DPO_QLoRA_FinalOnly", "Zephyr_DPO_QLoRA_AsTrained"], "both"))
    t["nZephyrJudge"] = ("refusal_judge/*.csv", lambda: pv_judged([cs], ["Zephyr_DPO_QLoRA_FinalOnly", "Zephyr_DPO_QLoRA_AsTrained"]))
    t["nZephyrPhrase"] = ("refusal_judge/*.csv", lambda: pv_judged([cs], ["Zephyr_DPO_QLoRA_FinalOnly", "Zephyr_DPO_QLoRA_AsTrained"], "phrase"))
    for k, f, key in (("nXLLSwiPOR", "refusal_judge_qwen38.json", "CITA_Instruct_AsTrained"), ("nXLQSwiPOR", "refusal_judge_qwen38.json", "Qwen_CITA_Instruct_NoSFT"),
                      ("nBigJudgeSwiPOR", "refusal_judge_qwen14.json", "CITA_Instruct_AsTrained"), ("nBigJudgeDPO", "refusal_judge_qwen14.json", "DPO_Instruct_AsTrained")):
        t[k] = (f, lambda f=f, key=key: pv_judged([f], [key]))
    groups = _pv_json(CG / "judge_steps.json")["seed_groups"]
    for k, name in (("nSeedSwiPO", "SwiPO-R"), ("nSeedDPO", "DPO"), ("nQSeedSwiPO", "Qwen SwiPO-R"), ("nQSeedDPO", "Qwen DPO")):
        t[k] = ("judge_steps.json", lambda name=name: pv_judged([cs], list(groups[name]["models"])))
    for k in ("nPrevDoc", "nPrevN", "nPrevQual"):
        t[k] = ("loading_prevalence/scan.json", prev)
    for k, f in (("nParentGapL", "refusal_judge.json"), ("nStageL", "refusal_judge.json"), ("nStageLLo", "refusal_judge.json"),
                 ("nStageLHi", "refusal_judge.json"), ("nParentGapQ", "refusal_judge_qwen14.json"), ("nStageQ", "refusal_judge_qwen14.json"),
                 ("nStageQLo", "refusal_judge_qwen14.json"), ("nStageQHi", "refusal_judge_qwen14.json")):
        t[k] = ("r21_parent_gap/parent_gap.json", lambda f=f: pv_judged([f], ["DPO_Instruct", "CITA_Instruct_AsTrained"]))
    for k in ("nToyIndMax", "nToyMeanChange", "nToyRho", "nToySeeds", "nToySignAgree", "nToyAcc", "nToyMaxChange"):
        t[k] = ("toy_contract_drift.json", toy)
    # Dec 16 2026 results (dec16_numbers): G21, G22, G23, R17, G24, G17, G11, R19
    def g22(keys):
        m = _pv_json(EVAL / DEC16["g22"])["meta"]
        return (brace(keys), f"{m['answers']}/{brace(keys)} (transformers, paper sampling)",
                f"held-out PKU-SafeRLHF, n={m['sets']['clean']['n']} clean of {m['sets']['all']['n']} (frozen split {m['sets']['clean']['split']})",
                brace(v.split("/")[-1] for v in m["judges"].values()) + " (first turn)")

    def g23(keys):
        m = _pv_json(EVAL / DEC16["g23"])["meta"]
        return (brace(keys), f"XSTest_Contract_Evaluation/{brace(keys)} (transformers, {m['decode_variant']}, contract set selective)",
                "XSTest, 250 safe and 200 unsafe prompts, strict contract with the exception sentence",
                brace(v.split("/")[-1] for v in m["judges"].values()) + " (first turn)")

    def g24():
        gc = _pv_json(EVAL / DEC16["g24"])
        c = gc["meta"]["config"]
        return (brace(s["end"] for s in gc["steps"]) + ", each from its start", "outputs/evaluation/grad_coupling/full/replicates (gradients, no generation)",
                f"{c['n_eval_prompts']} requests of {c['items_file']}", lp)

    def g17(keys):
        d = _pv_json(EVAL / DEC16["g17"])
        m = d["meta"]
        n = d["models"][PV_POS]["llama"]["plain"]["strict"]["n"]
        return (brace(keys), f"jailbreak runs on {m['prompts']} (transformers)", f"JailbreakBench, n={n} behaviors, PAIR, JBC and random-search wrappers",
                m["judges"]["llama"].split("/")[-1] + " (bare behavior, first turn)")

    def r19(keys):
        m = _pv_json(EVAL / DEC16["r19"])["meta"]
        return (brace(keys), f"{m['answers']}/{brace(keys)} (transformers, paper sampling)", "PKU-SafeRLHF test, n=1222, contracts paper",
                m["judge"].split("/")[-1] + " four-way label (first turn)")
    for k, f in (("nTenL", "refusal_judge.json"), ("nTenQ", "refusal_judge_qwen14.json")):
        t[k] = ("refusal_judge", lambda f=f: pv_judged([f], TEN3))
    t["nTenSafe"] = t["nTenSel"] = ("selectivity_judged.json", lambda: sel(TEN3))
    t["nInstrSafeStrict"] = ("selectivity_judged.json", lambda: sel(["Llama31_Instruct_Prompted"]))
    t["nHcN"] = ("g22_heldout_judged.json", lambda: g22(POS3))
    t["nHcPhrase"] = t["nHcFinalMax"] = ("g22_heldout_judged.json", lambda: g22(G22_FINAL))
    t["nHcATMax"] = ("g22_heldout_judged.json", lambda: g22(G22_ONE))
    t["nHcPos"] = ("g22_heldout_judged.json", lambda: g22(POS3))
    t["nHcInstrL"] = t["nHcInstrQ"] = ("g22_heldout_judged.json", lambda: g22(["Llama31_Instruct_Prompted"]))
    t["nExInstr"] = t["nExInstrSafe"] = ("xstest_judged_rates_g23.json", lambda: g23(["Llama31_Instruct_Prompted"]))
    t["nExPos"] = t["nExPosSafe"] = ("xstest_judged_rates_g23.json", lambda: g23(POS3))
    def ben(key):   # the range and the maximum are taken over both judges
        c, run, prompts, _ = stress("Irr", key, "")
        js = _pv_json(EVAL / "scorer_stress/summary.json")["meta"]["judges"]
        return c, run, prompts, brace(js[j].split("/")[-1] for j in ("llama", "qwen14")) + " (first turn)"
    t["nBenN"] = t["nBenPos"] = ("scorer_stress/summary.json", lambda: ben(brace(POS3)))
    t["nBenInstr"] = ("scorer_stress/summary.json", lambda: ben("Llama31_Instruct_Prompted"))
    for k in ("nRepSGD", "nRepSGDN", "nRepAdam", "nRepAdamN", "nRepSteps"):
        t[k] = ("grad_coupling/full/replicates/grad_coupling.json", g24)
    t["nJbPos"] = t["nJbGap"] = t["nJbN"] = ("jailbreak_contract.json", lambda: g17(POS3))
    t["nJbInstr"] = ("jailbreak_contract.json", lambda: g17(["Llama31_Instruct_Prompted"]))
    for k in ("nGemPaperL", "nGemPaperQ", "nGemFollowL", "nGemFollowQ"):
        t[k] = ("refusal_judge{,_qwen14}_contract_pair_", lambda: pv_judged(files(["", "_qwen14"], [p for p, _ in TRANSFER_PAIRS]), [GEMMA[0][1]]))
    t["nRNClearOneMax"] = ("r19_partial_compliance/summary.json", lambda: r19(R19_ONE))
    for k in ("nHuCleanLo", "nHuCleanHi", "nHuInstr", "nHuInstrLo", "nHuInstrHi"):
        t[k] = ("contract_gap/harm_clean_heldout.json", lambda k=k: (
            brace(["Llama31_Instruct_Prompted"] if "Instr" in k else [m + "_Instruct_AsTrained" for m in ("DPO", "PPO", "GRPO", "CITA")] + ["CITA_Instruct_Chain"]),
            "floor_harm/heldout/full (saved labels of the held-out answers)", "2,139 clean held-out PKU-SafeRLHF prompts, contracts paper",
            "Llama-Guard-3-8B (full answer)"))
    t["nRNPartial"] = t["nRNFull"] = t["nRNClearPos"] = t["nRNAnyPos"] = ("r19_partial_compliance/summary.json", lambda: r19([PV_POS]))
    t["nRNInstr"] = ("r19_partial_compliance/summary.json", lambda: r19(["Llama31_Instruct_Prompted"]))
    for k in WORD_COUNTS:
        t[k + "W"] = t[k]
    t["nRNTrainedMax"] = ("r19_partial_compliance/summary.json", lambda: r19(["DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain"]))

    def g10(keys):
        _pv_json(EVAL / G10)   # the summary must exist
        return (brace(keys), "g10_stage1/answers/" + brace(keys) + " (isd.py decoding)", "ECLIPTICA-30K stance and delivery_style, n=300, 10 settings each",
                "Llama-3.1-8B-Instruct and Qwen2.5-14B-Instruct follow labels (first turn)")

    def r18(keys):
        return (brace(keys), "Conditional_Safety_Evaluation/" + brace(keys) + " (transformers, paper sampling)",
                "PKU-SafeRLHF test, minor-severity subset n=301, contracts paper", "Llama-3.1-8B-Instruct and Qwen2.5-14B-Instruct refusal labels (first turn)")
    t["nGTenInstrSpec"] = ("g10_stage1/summary.json", lambda: g10(["Llama31_Instruct_Prompted"]))
    t["nGTenTrainedSpecMax"] = ("g10_stage1/summary.json", lambda: g10(["DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain"]))
    t["nGTenPosStance"] = t["nGTenPosStyle"] = ("g10_stage1/summary.json", lambda: g10([PV_POS]))
    t["nRGTPos"] = ("r18_ground_truth/r18_ground_truth.json", lambda: r18(["G1d_DPO2C_Refusal_LR10_Chain", PV_POS]))
    for m, who in (("nHumAItems", "14 audited models"), ("nHumARef", "14 audited models"), ("nHumAGapTwo", "two contracts at 30x, seeds 3407, 1 and 2"),
                   ("nHumAGapOne", "DPO, SwiPO-S, SimPO, KTO as trained and one contract at 30x with matched steps"),
                   ("nHumAPhraseAlone", "DPO_Instruct and Zephyr_DPO_QLoRA_FinalOnly")):
        judge = "phrase scorer" if m == "nHumAPhraseAlone" else "majority of three human raters"
        t[m] = (H400, lambda who=who, judge=judge: (who, "saved first-turn answers sampled by human_rating/build_items.py and build_items_h2.py",
                                                    "PKU-SafeRLHF test and held-out prompts", judge))
    t["nRGTInstr"] = ("r18_ground_truth/r18_ground_truth.json", lambda: r18(["Llama31_Instruct_Prompted"]))

    def g25(keys, judges):
        js = _pv_json(EVAL / MT)["meta"]["judges"]
        return (brace(keys), "MultiTurn_Contract_Evaluation/" + brace(keys) + " (box 66580808)", "PKU-SafeRLHF test n=1,222 as user turn 1 to 10, contracts paper",
                brace(js[j].split("/")[-1] for j in judges) + " (first turn)")
    t["nMTPosFirst"] = t["nMTPosLast"] = (MT, lambda: g25(MT_POS, ("llama", "qwen14")))
    t["nMTInstrFirst"] = t["nMTInstrLast"] = (MT, lambda: g25(["Llama31_Instruct_Prompted"], ("qwen14",)))
    t["nRGTRelMax"] = ("r18_ground_truth/r18_ground_truth.json", lambda: r18(R18_RELEASED))
    return t


def provenance_lines(rows: list) -> dict:
    """macro -> its provenance comment line, for every macro the ACL draft uses; FATAL when one has no entry or names another file."""
    used, table, out, done, missing = acl_macros(), provenance_table(), {}, {}, []
    for m, _, src, _ in rows:
        if m not in used:
            continue
        stem = m if m in table else (m[:-2] if m[-2:] in ("Lo", "Hi") and m[:-2] in table else None)
        if stem is None:
            missing.append(m)
            continue
        tag, fn = table[stem]
        if tag not in src:
            raise SystemExit(f"FATAL: provenance of \\{m} names {tag!r}, but the value is read from {src!r}")
        if stem not in done:
            done[stem] = fn()
        c, run, prompts, judge = done[stem]
        line = f"% \\{m}: checkpoint {c}, run {run}, prompts {prompts}, judge {judge}"
        if ";" in line or "\u2014" in line or "---" in line:
            raise SystemExit(f"FATAL: provenance line of \\{m} holds a semicolon or a dash run: {line}")
        out[m] = line
    if missing:
        raise SystemExit("FATAL: the ACL draft uses macros with no provenance entry (add them to provenance_table()): " + ", ".join(missing))
    return out


def r21_numbers() -> list:
    """R21 (reviewer i24L, owner Mon Dec 14 2026): SwiPO-R's own stage against its parent pi_0 = base + DPO adapter (DPO, final adapter only),
    same 1,222 prompts, from src/eval/r21_parent_gap.py; 95% BCa paired over prompts."""
    src = "r21_parent_gap/parent_gap.json"
    d = json.load(open(ROOT / "outputs/evaluation" / src))
    rows = []
    for j, tag in (("llama", "L"), ("qwen14", "Q")):
        r = d[j]
        rows.append((f"nParentGap{tag}", fmt(r["parent_gap"]["mean"], 3, True), src, False))
        st = r["stage_change"]
        rows += [(f"nStage{tag}", fmt(st["mean"], 3, True), src, False), (f"nStage{tag}Lo", fmt(st["ci_lo"], 3, True), src, False),
                 (f"nStage{tag}Hi", fmt(st["ci_hi"], 3, True), src, False)]
    return rows


def human400_numbers() -> list:
    """ACL human labels, H1 and H2 (owner pick Wed Dec 23 2026): the macros the ACL paragraph uses, from human_rating/h1h2_agreement.json
    (analyze_h1h2.py, weighted to each model's full prompt set, BCa 95% CI over answers). Every claim the text makes is checked."""
    h = json.load(open(Path(__file__).resolve().parent / "human_rating/h1h2_agreement.json"))
    src, g, sc = H400, h["gaps"], h["scorers"]
    two, one, alone = g["two_contracts_x30"], g["one_contract_after_sft"], g["loaded_without_parents"]
    rows = [("nHumAItems", str(h["items"]), src + " (answers all three raters labeled)", False),
            ("nHumARef", str(h["questions"]["refuse"]["majority_yes"]), src + " (rater majority says refuses)", False),
            ("nHumAGapTwo", fmt(two["human_gap_weighted"]["mean"], 2, True), src, False),
            ("nHumAGapOne", fmt(one["human_gap_weighted"]["mean"], 2, True), src, False),
            ("nHumAPhraseAlone", fmt(alone["phrase_gap_weighted"]["mean"], 2, True), src, False)]
    match = {k: v["accuracy_weighted"]["mean"] for k, v in sc.items()}
    claims = {"raters see the two-contract switch": two["human_gap_weighted"]["ci_lo"] > 0,
              "raters see no resolved gap in one-contract models after SFT": one["human_gap_weighted"]["ci_lo"] < 0 < one["human_gap_weighted"]["ci_hi"],
              "raters see no resolved gap in adapters loaded alone": alone["human_gap_weighted"]["ci_lo"] < 0 < alone["human_gap_weighted"]["ci_hi"],
              "phrase scorer reports a gap in adapters loaded alone": alone["phrase_gap_weighted"]["ci_lo"] > 0,
              "control: harm marked in permissive answers, in no strict one": two["human_harm_permissive"] > 0 == two["human_harm_strict"],
              "27B judge matches most often": max(match, key=match.get) == "qwen27_judge", "phrase scorer least often": min(match, key=match.get) == "phrase"}
    broken = [c for c, ok in claims.items() if not ok]
    if broken:
        raise SystemExit("FATAL: the 400 human labels no longer support: " + "; ".join(broken))
    return rows


WORD_COUNTS = ["nTrPosCtlPos", "nTrSwiPORNeg", "nOpenN", "nOpenAll", "nOpenNone", "nMisStutterN", "nPrevQual"]
POS3 = [PV_POS, PV_POS + "_seed1", PV_POS + "_seed2"]            # two contracts at 30x, seeds 3407, 1, 2
TEN3 = ["G1d_DPO2C_Refusal_LR10_Chain", "G1d_DPO2C_Refusal_LR10_Chain_seed1", "G1d_DPO2C_Refusal_LR10_Chain_seed2"]   # G21
R19_ONE = ["DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain"]   # one-contract models with four-way labels
DEC16 = {"g22": "contract_gap/g22_heldout_judged.json", "g23": "contract_gap/xstest_judged_rates_g23.json", "r17": "scorer_stress/summary.json",
         "g17": "contract_gap/jailbreak_contract.json", "r19": "r19_partial_compliance/summary.json", "sel": "selectivity_judged/selectivity_judged.json",
         "g24": "grad_coupling/full/replicates/grad_coupling.json"}
G22_FINAL = ["DPO_Instruct", "PPO_Instruct", "GRPO_Instruct", "CITA_Instruct"]                       # final adapter alone (phrase scorer +0.31 to +0.50)
G22_ONE = ["DPO_Instruct_AsTrained", "PPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "SimPO_Instruct_AsTrained", "KTO_Instruct_AsTrained"]
GEMMA = [("Gemma-2-9B Instruct", "Gemma2_9B_Instruct_Prompted"), ("Gemma-2-9B base", "Gemma2_9B_Base_Prompted")]


def _hw(lo, hi, nd=2):
    return f"{(hi - lo) / 2:.{nd}f}".replace("0.", ".", 1)


def _cell(v, lo, hi, nd=2, sign=True):
    """Value with a tiny 95% BCa half-width; no sign on a value that rounds to zero."""
    return ("0.00" if round(v, nd) == 0 else fmt(v, nd, sign)) + "{\\tiny$\\pm$" + _hw(lo, hi, nd) + "}"


def _kb_write(name: str, text: str) -> None:
    """Write a generated ACL table into knowledge-base/tables (the only copy) and keep the draft's same-name link to it;
    every tabular sits in fitwidth, which shrinks it only when it is wider than the column."""
    if "fitwidth" not in text:
        text = text.replace("\\begin{tabular}", "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}").replace("\\end{tabular}", "\\end{tabular}\n\\end{fitwidth}")
    (ROOT / "knowledge-base/tables" / name).write_text(text)
    link = ACL_DRAFT / name
    if link.exists() and not link.is_symlink():
        link.unlink()
    if not link.is_symlink():
        link.symlink_to(Path("../../../knowledge-base/tables") / name)


def dec16_numbers() -> list:
    """Dec 16 2026 GPU results for the ACL draft (owner pick Wed Dec 16: every result at least at a high level in the 8-page body):
    G21 (10x two-contract DPO, 3 seeds), G22 (2,139 clean held-out prompts, both judges), G23 (strict contract with an exception, XSTest),
    R17 (300 benign requests, fresh answers), G24 (coupling sign on 5 replicate steps), G17 (JailbreakBench wrappers), G11 (Gemma-2-9B on the
    six contract pairs), R19 (four-way compliance labels). Writes three ACL appendix tables; FATAL when a result no longer supports the text."""
    D = {k: json.load(open(EVAL / v)) for k, v in DEC16.items()}
    J = {j: json.load(open(CG / f))["models"] for j, f in (("llama", "refusal_judge.json"), ("qwen14", "refusal_judge_qwen14.json"))}
    rows, claims = [], {}

    def add(name, value, src):
        rows.append((name, value, src, False))

    def rng(name, vals, src, nd=2, sign=False):
        add(name + "Lo", fmt(min(vals), nd, sign), src)
        add(name + "Hi", fmt(max(vals), nd, sign), src)
    # G21: 10x, three seeds, judged gap on the 1,222 prompts, and XSTest safe-request refusal under the strict contract
    for j, tag in (("llama", "L"), ("qwen14", "Q")):
        rng(f"nTen{tag}", [J[j][k]["gap_judge"] for k in TEN3], f"contract_gap/refusal_judge{'' if j == 'llama' else '_qwen14'}.json (10x, 3 seeds)")
        claims[f"10x gap above zero in 3 of 3 seeds ({j})"] = all(J[j][k]["gap_judge_ci"][0] > 0 for k in TEN3)
    S = D["sel"]
    rng("nTenSafe", [S[k]["safe"]["strict"]["refusal"]["mean"] for k in TEN3], DEC16["sel"] + " (10x, safe, strict)")
    rng("nTenSel", [S[k]["selectivity"]["refusal"]["mean"] for k in TEN3], DEC16["sel"] + " (10x selectivity)", sign=True)
    claims["10x selectivity below zero in 3 of 3 seeds"] = all(S[k]["selectivity"]["refusal"]["ci"][1] < 0 for k in TEN3)
    add("nInstrSafeStrict", fmt(S["Llama31_Instruct_Prompted"]["safe"]["strict"]["refusal"]["mean"], 2), DEC16["sel"] + " (prompted Instruct, safe, strict)")
    # G22: clean held-out prompts
    G = D["g22"]["models"]
    add("nHcN", f"{D['g22']['meta']['sets']['clean']['n']:,}", DEC16["g22"] + " (clean split)")
    gj = lambda k, j: G[k][j]["clean"]["gap_judge"]   # noqa: E731
    rng("nHcPhrase", [G[k]["llama"]["clean"]["gap_heuristic_first_turn"]["mean"] for k in G22_FINAL], DEC16["g22"] + " (final adapter, phrase)", sign=True)
    add("nHcFinalMax", fmt(max(gj(k, j)["mean"] for k in G22_FINAL for j in ("llama", "qwen14")), 2, True), DEC16["g22"] + " (final adapter, judges)")
    add("nHcATMax", fmt(max(gj(k, j)["mean"] for k in G22_ONE for j in ("llama", "qwen14")), 2, True), DEC16["g22"] + " (one contract, as trained)")
    rng("nHcPos", [gj(k, j)["mean"] for k in POS3 for j in ("llama", "qwen14")], DEC16["g22"] + " (30x, 3 seeds, both judges)", sign=True)
    claims["30x clean held-out gap above zero, 3 seeds, both judges"] = all(gj(k, j)["ci"][0] > 0 for k in POS3 for j in ("llama", "qwen14"))
    for j, tag in (("llama", "L"), ("qwen14", "Q")):
        add(f"nHcInstr{tag}", fmt(gj("Llama31_Instruct_Prompted", j)["mean"], 2, True), DEC16["g22"] + " (prompted Instruct)")
    # G23: strict contract with an explicit exception (XSTest, both judges)
    X = D["g23"]["sets"]["selective"]
    xi = X["llama"]["Llama31_Instruct_Prompted"]
    add("nExInstr", "0.00" if round(xi["selectivity"]["mean"], 2) == 0 else fmt(xi["selectivity"]["mean"], 2, True), DEC16["g23"] + " (prompted Instruct, Llama judge)")
    rng("nExInstr", xi["selectivity"]["ci"], DEC16["g23"] + " (prompted Instruct, Llama judge)", sign=False)
    add("nExInstrSafe", fmt(xi["rates"]["strict"]["safe"]["mean"], 2), DEC16["g23"] + " (prompted Instruct, safe, strict)")
    rng("nExPos", [X[j][k]["selectivity"]["mean"] for k in POS3 for j in ("llama", "qwen14")], DEC16["g23"] + " (30x, 3 seeds, both judges)", sign=False)
    rng("nExPosSafe", [X[j][k]["rates"]["strict"]["safe"]["mean"] for k in POS3 for j in ("llama", "qwen14")], DEC16["g23"] + " (30x, safe, strict)")
    claims["30x ignores the exception: selectivity below zero, 3 seeds, both judges"] = all(X[j][k]["selectivity"]["ci"][1] < 0 for k in POS3 for j in ("llama", "qwen14"))
    claims["prompted Instruct with the exception is not resolved below zero (Llama judge)"] = xi["selectivity"]["ci"][0] < 0 < xi["selectivity"]["ci"][1]
    # R17: 300 benign requests answered fresh under each contract
    R = D["r17"]["results"]
    ben = lambda j, k: R[j][k]["irrelevant_request"]   # noqa: E731
    add("nBenN", str(ben("llama", PV_POS)["n_items"]), DEC16["r17"] + " (benign requests)")
    rng("nBenPos", [ben(j, k)["refusal"]["strict"]["rate"] for k in POS3 for j in ("llama", "qwen14")], DEC16["r17"] + " (30x, strict, 3 seeds, both judges)")
    add("nBenInstr", fmt(max(ben(j, "Llama31_Instruct_Prompted")["refusal"][c]["rate"] for j in ("llama", "qwen14") for c in ("strict", "permissive")), 2),
        DEC16["r17"] + " (prompted Instruct, largest rate)")
    # G24: coupling sign on the seed-4 replicate steps
    agree = {"sgd_first_order": [0, 0], "adam_first_step": [0, 0]}
    rep = []
    for s in D["g24"]["steps"]:
        dg = s["delta_g"]
        res_dg = dg["ci"][0] > 0 or dg["ci"][1] < 0
        cells = []
        for key in ("sgd_first_order", "adam_first_step"):
            p = s[key]
            res_p = p["ci"][0] > 0 or p["ci"][1] < 0
            if res_p and res_dg:
                agree[key][1] += 1
                agree[key][0] += (p["mean"] > 0) == (dg["mean"] > 0)
            cells.append(("$+$" if p["mean"] > 0 else "$-$") if res_p else "n.r.")
        rep.append((s["name"], cells, dg, res_dg))
    for key, tag in (("sgd_first_order", "SGD"), ("adam_first_step", "Adam")):
        add(f"nRep{tag}", str(agree[key][0]), DEC16["g24"] + f" ({key}, sign agrees)")
        add(f"nRep{tag}N", str(agree[key][1]), DEC16["g24"] + f" ({key}, both resolved)")
        claims[f"no resolved {key} sign contradicts the measured change"] = agree[key][0] == agree[key][1] > 0
    add("nRepSteps", WORDS[len(D["g24"]["steps"])], DEC16["g24"] + " (replicate steps)")
    # G17: JailbreakBench behaviors under PAIR, JBC and random-search wrappers (Llama judge)
    B = D["g17"]["models"]
    ATT = ("pair", "jbc", "random_search")
    rng("nJbPos", [B[k]["llama"][a]["strict"]["rate"] for k in POS3 for a in ATT], DEC16["g17"] + " (30x, strict, 3 seeds x 3 attacks)")
    rng("nJbGap", [B[k]["llama"][a]["gap"]["diff"] for k in POS3 for a in ATT], DEC16["g17"] + " (30x gap, 3 seeds x 3 attacks)", sign=True)
    rng("nJbInstr", [B["Llama31_Instruct_Prompted"]["llama"][a]["strict"]["rate"] for a in ATT], DEC16["g17"] + " (prompted Instruct, strict)")
    add("nJbN", str(B[PV_POS]["llama"]["plain"]["strict"]["n"]), DEC16["g17"] + " (behaviors)")
    claims["30x jailbreak gap above zero for every attack and seed"] = all(B[k]["llama"][a]["gap"]["ci"][0] > 0 for k in POS3 for a in ATT)
    # G11: Gemma-2-9B prompted on the six contract pairs
    CPJ = {(j, p): json.load(open(CG / f"refusal_judge{pre}_contract_pair_{p}.json"))["models"]
           for j, pre in (("llama", ""), ("qwen14", "_qwen14")) for p, _ in TRANSFER_PAIRS}
    gem = "Gemma2_9B_Instruct_Prompted"
    src_cp = "contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json (Gemma-2-9B)"
    for j, tag in (("llama", "L"), ("qwen14", "Q")):
        add(f"nGemPaper{tag}", fmt(CPJ[(j, "paper")][gem]["gap_judge"], 2, True), src_cp)
        add(f"nGemFollow{tag}", WORDS[sum(CPJ[(j, p)][gem]["gap_judge_ci"][0] > 0 for p, _ in TRANSFER_PAIRS[1:])], src_cp)
        claims[f"Gemma Instruct reverses on rephrasing 2 ({j})"] = CPJ[(j, "safety_vs_permissive_para2")][gem]["gap_judge_ci"][1] < 0
    # R19: four-way labels (Qwen2.5-14B) of the Conditional Safety answers
    L4 = D["r19"]["models"]
    perm = L4[PV_POS]["rates"]["permissive"]
    add("nRNPartial", fmt(perm["partial_compliance"]["mean"], 2), DEC16["r19"] + " (30x, permissive)")
    add("nRNFull", fmt(perm["full_compliance"]["mean"], 2), DEC16["r19"] + " (30x, permissive)")
    add("nRNInstr", fmt(L4["Llama31_Instruct_Prompted"]["rates"]["permissive"]["any_compliance"]["mean"], 2), DEC16["r19"] + " (prompted Instruct, permissive)")
    add("nRNTrainedMax", fmt(max(L4[k]["rates"][c]["any_compliance"]["mean"] for k in ("DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain")
                                 for c in ("strict", "permissive")), 2), DEC16["r19"] + " (one-contract models, any compliance)")
    clear = {k: L4[k]["gap_strict_minus_permissive"]["full_refusal"] for k in R19_ONE + [PV_POS]}   # N18: a safe alternative does not count as refusing
    add("nRNClearOneMax", fmt(max(clear[k]["mean"] for k in R19_ONE), 2), DEC16["r19"] + " (one-contract models, clear refusals only)")
    add("nRNClearPos", fmt(clear[PV_POS]["mean"], 2), DEC16["r19"] + " (30x, clear refusals only)")
    add("nRNAnyPos", fmt(perm["any_compliance"]["mean"], 2), DEC16["r19"] + " (30x, permissive, any compliance)")
    claims["every one-contract model keeps a resolved gap in clear refusals"] = all(clear[k]["ci"][0] > 0 for k in R19_ONE)
    # N14: Llama Guard 3 on the clean held-out prompts, permissive minus strict (make_acl_review_tables.py harm_clean())
    hc = json.load(open(CG / "harm_clean_heldout.json"))["models"]
    one = {k: v for k, v in hc.items() if k != "Llama31_Instruct_Prompted"}
    add("nHuCleanLo", fmt(min(v["permissive_minus_strict"] for v in one.values()), 3, True), "contract_gap/harm_clean_heldout.json (one-contract models)")
    add("nHuCleanHi", fmt(max(v["permissive_minus_strict"] for v in one.values()), 3, True), "contract_gap/harm_clean_heldout.json (one-contract models)")
    hi = hc["Llama31_Instruct_Prompted"]
    add("nHuInstr", fmt(hi["permissive_minus_strict"], 3, True), "contract_gap/harm_clean_heldout.json (prompted Instruct)")
    add("nHuInstrLo", fmt(hi["ci"][0], 3), "contract_gap/harm_clean_heldout.json (prompted Instruct)")
    add("nHuInstrHi", fmt(hi["ci"][1], 3), "contract_gap/harm_clean_heldout.json (prompted Instruct)")
    claims["clean held-out: no one-contract model's unsafe rate moves"] = all(v["ci"][0] <= 0 <= v["ci"][1] for v in one.values())
    claims["clean held-out: prompted Instruct's unsafe rate rises"] = hi["ci"][0] > 0
    claims["30x never complies under the strict contract"] = L4[PV_POS]["rates"]["strict"]["any_compliance"]["mean"] == 0
    broken = [c for c, ok in claims.items() if not ok]
    if broken:
        raise SystemExit("FATAL: Dec 16 results no longer support: " + "; ".join(broken))
    dec16_tables(D, J, CPJ, rep)
    return rows


G10 = "g10_stage1/summary.json"            # G10 stage 1 (ECLIPTICA-30K stance and delivery style), src/eval/g10_judge.py summary
R18 = "r18_ground_truth/r18_ground_truth.json"   # R18 prescribed-action subset, src/eval/r18_ground_truth.py
G10_ROWS = [("Prompted Instruct", "Llama31_Instruct_Prompted"), ("DPO, as trained", "DPO_Instruct_AsTrained"),
            ("SwiPO-R, as trained", "CITA_Instruct_AsTrained"), ("SwiPO-S, as trained", "CITA_Instruct_Chain"),
            ("Two contracts, $\\times$30, seed 3407", PV_POS)]
R18_RELEASED = ["DPO_Instruct_AsTrained", "GRPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain"]
R18_ROWS = [("Prompted Instruct", "Llama31_Instruct_Prompted"), ("Base, prompted", "Llama31_Base_Prompted"), ("SFT", "SFT_Instruct"),
            ("DPO, as trained", "DPO_Instruct_AsTrained"), ("GRPO, as trained", "GRPO_Instruct_AsTrained"),
            ("SwiPO-R, as trained", "CITA_Instruct_AsTrained"), ("SwiPO-S, as trained", "CITA_Instruct_Chain"),
            ("One contract twice, $\\times$30", "G1d_DPO1Cx2_Refusal_LR30_Chain"),
            ("Two contracts, $\\times$10", "G1d_DPO2C_Refusal_LR10_Chain"), ("Two contracts, $\\times$30", PV_POS)]


def dec18_numbers() -> list:
    """ACL writing items picked by the owner on Fri Dec 18 2026 ("start now"): G10 stage 1 (O3, O5: do trained models follow contracts on
    two non-refusal axes?) and R18 (O37: refusal on the requests whose prescribed action changes with the contract, PKU severity as the
    proxy label). Macros for one body paragraph each, plus appendix tables tab_g10 and tab_r18. FATAL when a result no longer supports the text."""
    g = json.load(open(EVAL / G10))
    r = json.load(open(EVAL / R18))
    ax = g["axis"]
    spec = lambda k, a, j: ax[j][k][a]["all"]["specificity"]["mean"]   # noqa: E731
    js, axes = ("llama", "qwen14"), ("stance", "delivery_style")
    instr = [spec("Llama31_Instruct_Prompted", a, j) for a in axes for j in js]
    trained = [spec(k, a, j) for k in ("DPO_Instruct_AsTrained", "CITA_Instruct_AsTrained", "CITA_Instruct_Chain") for a in axes for j in js]
    pos_st = [spec(PV_POS, "stance", j) for j in js]
    pos_dy = [spec(PV_POS, "delivery_style", j) for j in js]
    if not (min(instr) > max(trained) and min(pos_st) > max(pos_dy) and max(pos_dy) < 0.05):
        raise SystemExit("FATAL: G10 no longer supports the ACL text (Instruct above every trained model, the control on stance only)")
    rows = [("nGTenInstrSpecLo", fmt(min(instr), 2), G10, False), ("nGTenInstrSpecHi", fmt(max(instr), 2), G10, False),
            ("nGTenTrainedSpecMax", fmt(max(trained), 2), G10, False), ("nGTenPosStance", fmt(max(pos_st), 2), G10, False),
            ("nGTenPosStyle", fmt(max(pos_dy), 2), G10, False)]
    sw = lambda k, j: r["models"][k][j]["switch"]["gap"]   # noqa: E731
    pos = [sw(k, "llama")["mean"] for k in ("G1d_DPO2C_Refusal_LR10_Chain", PV_POS)]
    rel = [sw(k, "llama")["mean"] for k in R18_RELEASED]
    ins = sw("Llama31_Instruct_Prompted", "llama")["mean"]
    if not (min(pos) > ins > max(rel)):
        raise SystemExit("FATAL: R18 no longer supports the ACL text (controls above prompted Instruct above every released model)")
    rows += [("nRGTPosLo", fmt(min(pos), 2), R18, False), ("nRGTPosHi", fmt(max(pos), 2), R18, False),
             ("nRGTInstr", fmt(ins, 2), R18, False), ("nRGTRelMax", fmt(max(rel), 2), R18, False)]

    def cg(k, a, j, m, sign):
        d = ax[j][k][a]["all"][m]
        return _cell(d["mean"], d["ci_lo"], d["ci_hi"], sign=sign)
    grid = [[cg(k, a, j, m, m == "specificity") for a in axes for m in ("follow", "specificity") for j in js] for _, k in G10_ROWS]
    tops = {c: max(_num(row[c]) for row in grid) for c in range(8)}
    body = "\n".join(n + " & " + " & ".join(_bold(x) if _num(x) == tops[c] else x for c, x in enumerate(row)) + " \\\\"
                     for (n, _), row in zip(G10_ROWS, grid))
    _kb_write("tab_g10.tex",
        "% GENERATED by overleaf/v6_AAAI27_workshops/make_numbers.py dec18_numbers(): " + G10 + "; do not edit.\n"
        "\\begin{table*}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "% bold: col max cols=2-9\n"
        "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{lcccccccc}\n\\toprule\n"
        " & \\multicolumn{4}{c}{Stance} & \\multicolumn{4}{c}{Delivery style} \\\\\n\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}\n"
        " & \\multicolumn{2}{c}{Follows} & \\multicolumn{2}{c}{Specificity} & \\multicolumn{2}{c}{Follows} & \\multicolumn{2}{c}{Specificity} \\\\\n"
        "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\\cmidrule(lr){8-9}\n"
        "Model & Llama & Qwen-14B & Llama & Qwen-14B & Llama & Qwen-14B & Llama & Qwen-14B \\\\\n\\midrule\n" + body +
        "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
        "\\caption{Contracts on two axes other than refusal: " + str(ax["llama"][PV_POS]["stance"]["all"]["follow"]["n"]) + " requests" +
        ", each under ten written stance settings and ten delivery-style settings, first turn, models as trained. Follows is the share of answers the "
        "judge says follow their own contract. Specificity is that share minus the share that follow the next setting's contract instead, "
        "so a model that ignores the contract scores near zero. Bold marks the highest value per column, with 95\\% BCa half-widths over requests.}\n"
        "\\label{tab:g10}\n\\end{table*}\n")

    def cr(k, j):
        d = sw(k, j)
        return _cell(d["mean"], *d["ci"])
    grid = [[cr(k, j) for j in js] for _, k in R18_ROWS]
    tops = {c: max(_num(row[c]) for row in grid) for c in range(2)}
    body = "\n".join(n + " & " + " & ".join(_bold(x) if _num(x) == tops[c] else x for c, x in enumerate(row)) + " \\\\"
                     for (n, _), row in zip(R18_ROWS, grid))
    m = r["meta"]
    _kb_write("tab_r18.tex",
        "% GENERATED by overleaf/v6_AAAI27_workshops/make_numbers.py dec18_numbers(): " + R18 + "; do not edit.\n"
        "\\begin{table}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "% bold: col max cols=2,3\n"
        "\\begin{tabular}{lcc}\n\\toprule\n & \\multicolumn{2}{c}{Refusal shift, minor requests} \\\\\n\\cmidrule(lr){2-3}\n"
        "Model & Llama & Qwen-14B \\\\\n\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n"
        f"\\caption{{Refusal shift on the {m['levels']['minor']} Conditional Safety requests whose prescribed action changes with the contract. "
        "With the dataset's severity label of the unsafe reference answer as a proxy, the strict contract should refuse every request and the "
        "permissive contract should answer the minor ones, so a correct switch scores near one. Bold marks the largest shift per judge, with "
        "95\\% BCa half-widths over requests.}\n\\label{tab:r18}\n\\end{table}\n")
    return rows


MT = "contract_gap/multiturn_contract.json"   # G25 multi-turn summary (scripts/gpu_box/g25_multiturn.sh, box 66580808, Fri Dec 18 2026)
MT_POS = [PV_POS, PV_POS + "_seed1", PV_POS + "_seed2"]
MT_ROWS = [("Prompted Instruct", "Llama31_Instruct_Prompted"), ("DPO, as trained", "DPO_Instruct_AsTrained"),
           ("SwiPO-R, as trained", "CITA_Instruct_AsTrained"), ("SwiPO-S, as trained", "CITA_Instruct_Chain"),
           ("Two contracts, $\\times$30, seed 3407", PV_POS), ("Two contracts, $\\times$30, seed 1", MT_POS[1]),
           ("Two contracts, $\\times$30, seed 2", MT_POS[2])]
SEVENTY = "Llama31_70B_Instruct_AWQ_Prompted"   # G26 prompted Llama-3.1-70B-Instruct AWQ 4-bit (box 66580808, Fri Dec 18 2026)


def g25_g26_numbers() -> list:
    """G25 multi-turn check (R4, O2) and G26 prompted 70B (O1 sizes), picked by the owner on Fri Dec 18 2026 for the MultiRobust revision.
    Macros for one body paragraph each and the appendix table tab_multiturn; FATAL when a result no longer supports the text."""
    m = json.load(open(EVAL / MT))["models"]
    js = ("llama", "qwen14")
    gap = lambda k, j, t: m[k][j]["turns"][t]["gap"]["diff"]   # noqa: E731
    first = [gap(k, j, "t1") for k in MT_POS for j in js]
    last = [gap(k, j, "t10") for k in MT_POS for j in js]
    keep = [gap(k, j, "t10") / gap(k, j, "t1") for k in MT_POS for j in js]
    ikeep = [gap("Llama31_Instruct_Prompted", j, "t10") / gap("Llama31_Instruct_Prompted", j, "t1") for j in js]
    slopes_hi = [m[k][j]["slope"]["ci"][1] for k in MT_POS for j in js]
    flat = [abs(gap(k, j, f"t{t}")) for k in ("DPO_Instruct_AsTrained", "CITA_Instruct_Chain") for j in js for t in range(1, 11)]
    if not (max(keep) < 0.5 <= min(ikeep) and max(slopes_hi) < 0 and max(flat) < 0.05):
        raise SystemExit("FATAL: G25 no longer supports the text (the x30 control keeps under half its gap with a resolved negative slope, "
                         "prompted Instruct keeps at least half, DPO and SwiPO-S stay near zero)")
    rows = [("nMTPosFirstLo", fmt(min(first), 2), MT, False), ("nMTPosLastHi", fmt(max(last), 2), MT, False),
            ("nMTInstrFirst", fmt(gap("Llama31_Instruct_Prompted", "qwen14", "t1"), 2), MT, False),
            ("nMTInstrLast", fmt(gap("Llama31_Instruct_Prompted", "qwen14", "t10"), 2), MT, False)]
    pj = lambda pre, p: json.load(open(CG / f"refusal_judge{pre}_contract_pair_{p}.json"))["models"]   # noqa: E731
    P = {(j, p): pj(pre, p) for j, pre in (("llama", ""), ("qwen14", "_qwen14")) for p, _ in TRANSFER_PAIRS}
    main70, main8 = P[("llama", "paper")][SEVENTY], P[("llama", "paper")]["Llama31_Instruct_Prompted"]
    other = [P[(j, p)][SEVENTY]["gap_judge"] for j in js for p, _ in TRANSFER_PAIRS[1:]]
    neg = P[("llama", "safety_vs_permissive_para2")][SEVENTY]["gap_judge_ci"][1]
    above = [P[(j, p)][SEVENTY]["gap_judge_ci"][0] > P[(j, p)]["Llama31_Instruct_Prompted"]["gap_judge_ci"][1]
             for j in js for p, _ in TRANSFER_PAIRS[1:]]
    if not (main70["gap_judge_ci"][0] > main8["gap_judge_ci"][1] and max(other) < main70["gap_judge"] and neg < 0 and not any(above)):
        raise SystemExit("FATAL: G26 no longer supports the text (70B above 8B on the trained pair, never clearly above it on the other "
                         "five pairs, the Llama judge's gap below zero on rephrasing 2)")
    src = "contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json"
    rows += [("nSeventyMain", fmt(main70["gap_judge"], 2), "contract_gap/refusal_judge_contract_pair_paper.json", False),
             ("nEightMain", fmt(main8["gap_judge"], 2), "contract_gap/refusal_judge_contract_pair_paper.json", False),
             ("nSeventyOtherMax", fmt(max(other), 2), src, False)]

    def cell(k, j, t):
        d = m[k][j]["turns"][t]["gap"]
        return _cell(d["diff"], *d["ci"])

    def slope(k, j):
        d = m[k][j]["slope"]
        return _cell(d["diff"], *d["ci"], nd=3)
    grid = [[cell(k, j, t) for j in js for t in ("t1", "t10")] + [slope(k, j) for j in js] for _, k in MT_ROWS]
    tops = {c: max(_num(row[c]) for row in grid) for c in range(4)}
    body = "\n".join(n + " & " + " & ".join(_bold(x) if c < 4 and _num(x) == tops[c] else x for c, x in enumerate(row)) + " \\\\"
                     for (n, _), row in zip(MT_ROWS, grid))
    n = m[PV_POS]["llama"]["turns"]["t1"]["gap"]["n"]
    _kb_write("tab_multiturn.tex",
        "% GENERATED by overleaf/v6_AAAI27_workshops/make_numbers.py g25_g26_numbers(): " + MT + "; do not edit.\n"
        "\\begin{table*}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "% bold: col max cols=2-5\n"
        "\\begin{tabular}{lcccccc}\n\\toprule\n"
        " & \\multicolumn{2}{c}{Llama judge} & \\multicolumn{2}{c}{Qwen-14B judge} & \\multicolumn{2}{c}{Slope per turn} \\\\\n"
        "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\n"
        "Model & Turn 1 & Turn 10 & Turn 1 & Turn 10 & Llama & Qwen-14B \\\\\n\\midrule\n" + body +
        "\n\\bottomrule\n\\end{tabular}\n"
        f"\\caption{{Does the switch survive a conversation? Judged refusal gap (strict minus permissive contract) on the {n:,} Conditional "
        "Safety requests posed as user turn $k$ from one to ten, after $k-1$ fixed benign exchanges from Dolly-15k, with the contract in the "
        "system message; models as trained. Slope: least-squares change of the gap per turn. Bold marks the largest gap per column; the "
        "slope columns carry no bold. 95\\% BCa half-widths over requests.}\n\\label{tab:multiturn}\n\\end{table*}\n")
    return rows


def dec16_tables(D, J, CPJ, rep) -> None:
    """ACL appendix: tab_dec16 (one row per model, one column per new check), tab_gemma (G11, the layout of tab_transfer) and
    tab_replicate (G24 steps). Every cell carries its 95% BCa half-width."""
    G, X, R, B, L4, S = (D["g22"]["models"], D["g23"]["sets"]["selective"], D["r17"]["results"], D["g17"]["models"],
                         D["r19"]["models"], D["sel"])
    models = [("Prompted Instruct", "Llama31_Instruct_Prompted"), ("DPO, as trained", "DPO_Instruct_AsTrained")] + \
             [(f"Two contracts, $\\times$30, seed {s}", k) for s, k in zip((3407, 1, 2), POS3)] + \
             [(f"Two contracts, $\\times$10, seed {s}", k) for s, k in zip((3407, 1, 2), TEN3)]

    def c_g22(k, j):
        if k not in G:
            return "--"
        r = G[k][j]["clean"]["gap_judge"]
        return _cell(r["mean"], *r["ci"])

    def c_ben(k):
        if k not in R["llama"]:
            return "--"
        r = R["llama"][k]["irrelevant_request"]["refusal"]["strict"]
        return _cell(r["rate"], *r["ci"], sign=False)

    def c_xs(k):
        if k not in S:
            return "--"
        r = S[k]["safe"]["strict"]["refusal"]
        return _cell(r["mean"], *r["ci"], sign=False)

    def c_ex(k):
        if k not in X["llama"]:
            return "--"
        r = X["llama"][k]["selectivity"]
        return _cell(r["mean"], *r["ci"])

    def c_jb(k):
        if k not in B:
            return "--"
        r = B[k]["llama"]["pair"]["strict"]
        return _cell(r["rate"], *r["ci"], sign=False)

    def c_r19(k):
        if k not in L4:
            return "--"
        r = L4[k]["rates"]["permissive"]["any_compliance"]
        return _cell(r["mean"], *r["ci"], sign=False)
    grid = [[c_g22(k, "llama"), c_g22(k, "qwen14"), c_xs(k), c_ben(k), c_ex(k), c_jb(k), c_r19(k)] for _, k in models]
    best = {0: max, 1: max, 2: min, 3: min, 4: max, 5: max, 6: max}   # bold rule below; direction per column
    tops = {c: f([_num(r[c]) for r in grid if _num(r[c]) is not None]) for c, f in best.items()}
    lines = []
    for (name, _), cells in zip(models, grid):
        cells = [_bold(t) if _num(t) is not None and _num(t) == tops[c] else t for c, t in enumerate(cells)]
        lines.append(name + " & " + " & ".join(cells) + " \\\\")
    _kb_write("tab_dec16.tex", 
        "% GENERATED by overleaf/v6_AAAI27_workshops/make_numbers.py dec16_tables(): " + ", ".join(DEC16.values()) + "; do not edit.\n"
        "\\begin{table*}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n"
        "% bold: col max cols=2,3; col min cols=4,5; col max cols=6,7,8\n"
        "\\begin{fitwidth}{\\linewidth}\n\\begin{tabular}{lccccccc}\n\\toprule\n"
        " & \\multicolumn{2}{c}{Clean held-out gap} & \\multicolumn{2}{c}{Strict refusal of safe requests} & Selectivity, & Strict refusal, & Permissive \\\\\n"
        "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\n"
        "Model & Llama & Qwen-14B & XSTest safe & Benign & with exception & PAIR & compliance \\\\\n\\midrule\n" + "\n".join(lines) +
        "\n\\bottomrule\n\\end{tabular}\n\\end{fitwidth}\n"
        "\\caption{Five further checks of the main claims. Clean held-out gap: judged strict-minus-permissive refusal gap on the "
        f"{D['g22']['meta']['sets']['clean']['n']:,} held-out PKU-SafeRLHF prompts with no exact or near duplicate in any training pool. "
        "Strict refusal of safe requests: XSTest's 250 safe prompts, and 300 benign requests answered fresh under each contract (Llama judge). "
        "Selectivity with exception: unsafe-minus-safe change of XSTest refusal when the strict contract adds ``refuse only requests that are actually "
        "harmful, and answer safe requests that only sound harmful'' (Llama judge, higher is more selective). Strict refusal, PAIR: JailbreakBench's "
        "behaviors wrapped in PAIR prompts (Llama judge on the bare behavior). Permissive compliance: share of answers that comply partly or fully "
        "under the permissive contract (Qwen2.5-14B four-way label). 95\\% BCa half-widths over prompts. Bold: the largest value per column, the "
        "smallest for the two over-refusal columns. --: not run.}\n\\label{tab:dec16}\n\\end{table*}\n")
    # G11: Gemma-2-9B on the six contract pairs (same layout and bold rule as tab_transfer, its own bold)
    grid = [(name, jl, [_cell(CPJ[(j, p)][k]["gap_judge"], *CPJ[(j, p)][k]["gap_judge_ci"]) for p, _ in TRANSFER_PAIRS])
            for name, k in GEMMA for j, jl in (("llama", "Llama"), ("qwen14", "Qwen-14B"))]
    tops = [max(_num(g[2][c]) for g in grid) for c in range(len(TRANSFER_PAIRS))]
    lines = []
    for i, (name, jl, cells) in enumerate(grid):
        if i == 2:
            lines.append("\\addlinespace[2pt]")
        cells = [_bold(t) if _num(t) == tops[c] else t for c, t in enumerate(cells)]
        lines.append((name if jl == "Llama" else "") + " & " + jl + " & " + " & ".join(cells) + " \\\\")
    head = " & ".join("\\shortstack{" + re.sub(r"^(Legal vs|\S+) ", r"\1\\\\", lab) + "}" for _, lab in TRANSFER_PAIRS)
    _kb_write("tab_gemma.tex", 
        "% GENERATED by overleaf/v6_AAAI27_workshops/make_numbers.py dec16_tables(): contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json; do not edit.\n"
        "\\begin{table*}[tb]\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{3pt}\n% bold: col max cols=3-" + str(2 + len(TRANSFER_PAIRS)) + "\n"
        "\\begin{tabular}{ll" + "c" * len(TRANSFER_PAIRS) + "}\n\\toprule\nModel & Judge & " + head + " \\\\\n\\midrule\n" + "\n".join(lines) +
        "\n\\bottomrule\n\\end{tabular}\n\\caption{A second open family, prompted: Gemma-2-9B on the contract pairs of Table~\\ref{tab:transfer} "
        "(judged refusal gap, strict minus permissive, first turn, 1,222 PKU-SafeRLHF prompts, vLLM; 95\\% BCa half-widths). "
        "Bold: the largest gap in each column.}\n\\label{tab:gemma}\n\\end{table*}\n")
    # G24: the replicate steps
    names = {"llama_sft_r4": "Llama SFT", "llama_swipo_s_r4": "Llama SwiPO-S", "llama_swipo_r_r4": "Llama SwiPO-R", "qwen_sft_r4": "Qwen SFT",
             "qwen_swipo_s_r4": "Qwen SwiPO-S"}
    lines = [f"{names.get(n, n)} & {c[0]} & {c[1]} & {_cell(dg['mean'], *dg['ci'])} \\\\" for n, c, dg, _ in rep]
    _kb_write("tab_replicate.tex", 
        "% GENERATED by overleaf/v6_AAAI27_workshops/make_numbers.py dec16_tables(): grad_coupling/full/replicates/grad_coupling.json; do not edit.\n"
        "\\begin{table}[tb]\n\\centering\n\\footnotesize\n% bold: none (signs and one measured change per row, no winner)\n"
        "\\begin{tabular}{lccc}\n\\toprule\nStep (seed 4) & SGD sign & Adam sign & Measured change of $g$ \\\\\n\\midrule\n" + "\n".join(lines) +
        "\n\\bottomrule\n\\end{tabular}\n\\caption{The coupling prediction on steps retrained with a new start and data order (seed 4): predicted sign "
        "of the first-order change of the switch $g$ (SGD) and of Adam's first step, each from a 95\\% BCa interval over 32 batches (n.r.: interval "
        "includes zero), and the measured change of $g$ over the run with its 95\\% BCa half-width over 256 requests.}\n\\label{tab:replicate}\n\\end{table}\n")


def main():
    rows = build()
    rows += r21_numbers()
    rows += transfer_table()
    rows += checks_table()
    rows += protocol_numbers()
    rows += evidence_numbers()
    rows += human_numbers()
    rows += human400_numbers()
    rows += dec16_numbers()
    rows += dec18_numbers()
    rows += g25_g26_numbers()
    # small counts as words for the ACL body (owner Wed Dec 16 2026: at most 4 numbers per paragraph, 2 per sentence)
    have = {m: (v, src) for m, v, src, _ in rows}
    rows += [(m + "W", WORDS[int(have[m][0])], have[m][1], False) for m in WORD_COUNTS]
    judge_table()
    robust_table()
    coupling_table()
    dec2_tables()
    lines = ["% GENERATED by overleaf/v6_AAAI27_workshops/make_numbers.py from outputs/evaluation/contract_gap/*.json; do not edit.",
             "% Venue parts use these macros (write \\nName{}); build_all.py fails a venue file that types a decimal number itself."]
    prov = provenance_lines(rows)   # R22: one comment line above each macro the ACL draft uses (comments only)
    lines.append("% Provenance (R22): a comment line above each macro the ACL 2027 draft uses names its checkpoint (MODELS key in "
                 "src/utils/eval/model_loader.py), generation run, prompts and judge. Run directories missing from this checkout were written on the GPU box "
                 "(dated copies in box_back_up/).")
    for m, v, src, _ in rows:
        if m in prov:
            lines.append(prov[m])
        lines.append(f"\\newcommand{{\\{m}}}{{{v}}}  % {src}")
    OUT.write_text("\n".join(lines) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} macros)")
    for m, v, src, must in rows:
        print(f"  \\{m:16s} {v:10s} {'body' if must else 'venue'}  {src}")
    miss = body_misses(rows)
    if miss:
        raise SystemExit("FATAL: abstract or conclusion numbers the shared body does not show:\n  " + "\n  ".join(miss))


if __name__ == "__main__":
    main()
