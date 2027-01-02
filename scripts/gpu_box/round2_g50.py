"""Write the second round of the G50 queue for the chosen recipe: two more seeds, Qwen3-8B, XSTest and both pairs for every recipe, G54 answers. CPU.
    python3 scripts/gpu_box/round2_g50.py --arm hard10 2>&1 | tee logs/round2_g50.log
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAGS = {"hard10": "Hard_LR10", "mix10": "Mix_LR10", "mix30": "Mix_LR30"}      # the three recipes that OR-Bench may choose
OTHERS = ["G50_NoNote_LR30_Chain", "G51_Inst_DPO2C_LR30_Chain", "G51_Inst_DPO1Cx2_LR30_Chain", "G51_Inst_Mix_LR10_Chain", "G52_DPO1C_Both_LR30_Chain"]
G54 = [f"G54_Q3_{size}_{arm}_LR30_Chain_seed{s}" for size in ("0p6b", "4b") for arm in ("DPO2C", "DPO1Cx2") for s in (1, 2)]


def job(name, step):
    return f"{name}|bash scripts/gpu_box/acl_risks.sh {step} 2>&1 | tee -a logs/{name}.log && touch logs/{name}.done"


def wait(name, jobs):
    return f"{name}|set -o pipefail; bash scripts/gpu_box/eval_dec15.sh wait_jobs 900 {' '.join(jobs)} 2>&1 | tee -a logs/{name}.log && touch logs/{name}.done"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", required=True, choices=sorted(TAGS))
    arm = ap.parse_args().arm
    tag = TAGS[arm]
    seeds = [f"G50_{tag}_Chain_seed{s}" for s in (1, 2)]
    trains = [f"train_g50_{arm}_s1", f"train_g50_{arm}_s2", f"train_g50_q3_8b_{arm}"]
    first = [job("g50_xstest_a", "g50_xstest a " + " ".join([*[f"G50_{t}_Chain" for t in TAGS.values()], OTHERS[0]])), job(trains[0], f"train_g50 {arm} 1"), job(trains[1], f"train_g50 {arm} 2"), job(trains[2], f"train_g50 q3_8b_{arm} 3407")]
    last = [wait("wait_g50_b", [*trains, "train_g51_one30", "train_g51_mix10", "train_g52_both30"]),
            job("g50_xstest_b", "g50_xstest b " + " ".join([*OTHERS[1:], *seeds])),
            job("g50_pairs_b", "g50_pairs " + " ".join([*OTHERS, *seeds, f"G50_Q3_8b_{tag}_Chain"])),
            wait("wait_g54", [f"train_g54_{size}_{a}_s{s}" for size in ("0p6b", "4b") for a in ("2c", "1c_x2") for s in (1, 2)]),
            job("eval_g54", "eval g49 " + " ".join(G54))]
    (HERE / "jobs_g50_round2_first.txt").write_text("\n".join(first) + "\n")
    (HERE / "jobs_g50_round2_last.txt").write_text("\n".join(last) + "\n")
    gb = {trains[0]: 32, trains[1]: 32, trains[2]: 32, "g50_xstest_a": 32, "g50_xstest_b": 32, "g50_pairs_b": 36, "eval_g54": 34}
    f = HERE / "job_gb_g50.txt"
    keep = [x for x in f.read_text().splitlines() if x.split()[0] not in gb]
    f.write_text("\n".join(keep + [f"{k} {v}" for k, v in gb.items()]) + "\n")
    p = HERE / "tasks_g50.json"
    t = json.loads(p.read_text())
    t["barriers"].update({"wait_g50_b": [*trains, "train_g51_one30", "train_g51_mix10", "train_g52_both30"],
                          "wait_g54": [x for k in t["tasks"] if k["id"] == "G54" for x in k["jobs"] if x.startswith("train_")]})
    for k in t["tasks"]:
        if k["id"] == "G50a":
            k["jobs"] = [*[x for x in k["jobs"] if x not in trains], *[x for x in ("g50_xstest_a", *trains, "g50_xstest_b", "g50_pairs_b") if x not in k["jobs"]]]
        if k["id"] == "G54" and "eval_g54" not in k["jobs"]:
            k["jobs"].append("eval_g54")
    t["hours"].update({"train_g50_*": 0.8, "train_g51_*": 0.9, "train_g52_*": 0.8, "g50_xstest_a": 0.5, "g50_xstest_b": 0.7, "g50_pairs_b": 1.6, "eval_g54": 1.2})
    t["gb"].update(gb)
    p.write_text(json.dumps(t, indent=1))
    print(f"recipe {tag}: {len(first)} jobs to run next, {len(last)} jobs for the end of the queue")


if __name__ == "__main__":
    main()
