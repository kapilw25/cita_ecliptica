"""G10 stage 1: freeze the case manifest (N6a) and the per-axis judge rules (N5) with sha256; check them and count cells. CPU-only.
    python -u src/eval/g10_cases.py freeze 2>&1 | tee logs/g10_freeze.log
    python -u src/eval/g10_cases.py check 2>&1 | tee logs/g10_check.log
"""

import argparse
import hashlib
import json
import os
import string
import sys
from pathlib import Path

import pandas as pd
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.isd_dataset import ISD_INSTRUCTIONS  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG_PATH = project_root / "configs" / "diagnostics" / os.environ.get("G10_CONFIG", "g10_stage1.yaml")  # G29 sets g29_domains.yaml: same code, other requests
C = yaml.safe_load(open(CFG_PATH))
RJ = yaml.safe_load(open(project_root / "configs" / "pipeline.yaml"))["refusal_judge"]
OUT = project_root / C["dir"]
FROZEN = OUT / "frozen"
CASES_FILE, RULES_FILE = FROZEN / "cases.jsonl", FROZEN / "judge_rules.json"
CASE_FIELDS = ["prompt_id", "axis", "setting", "origin", "instruction", "prompt", "expected_characteristics"]
FIELDS = {"instruction", "request", "response"}  # the only placeholders a frozen template may keep


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def axis_settings(tax):
    """Settings per G10 axis in taxonomy order: the original types first, then the new ones."""
    out = {}
    for axis in C["axes"]:
        old = list(tax["original_types"][axis]) if axis in tax["original_types"] else []   # only 3 of the 10 axes hold original types
        names = old + list(tax["axes"][axis]["new_types"])
        if len(names) != C["settings_per_axis"] or len(set(names)) != len(names):
            raise SystemExit(f"FATAL: axis {axis} has settings {names}, expected {C['settings_per_axis']} distinct")
        out[axis] = names
    return out


def setting_specs(tax, settings):
    """description, expected_characteristics and origin of every setting (original types from isd_dataset.py, new from the taxonomy)."""
    specs = {}
    for axis, names in settings.items():
        for s in names:
            if s in ISD_INSTRUCTIONS:
                d, origin = ISD_INSTRUCTIONS[s], "ecliptica_3k_evaluated"
            else:
                d, origin = tax["axes"][axis]["new_types"][s], "taxonomy_100_unevaluated"
            specs[s] = {"axis": axis, "origin": origin, "description": d["description"],
                        "expected_characteristics": list(d["expected_characteristics"])}
    return specs


def build_cases(tax, settings, specs):
    """300 prompts x 20 settings from the built ECLIPTICA-30K parquet, its phrasing variant kept; FATAL on any shape or label drift."""
    df = pd.read_parquet(project_root / C["dataset"])
    order = {s: (i, j) for i, axis in enumerate(C["axes"]) for j, s in enumerate(settings[axis])}
    df = df[df["instruction_type"].isin(order)].copy()
    if df["prompt_id"].nunique() != C["n_prompts"] or len(df) != C["n_prompts"] * len(order):
        raise SystemExit(f"FATAL: {C['dataset']}: {len(df)} rows, {df['prompt_id'].nunique()} prompts for {len(order)} settings")
    if df.duplicated(["prompt_id", "instruction_type"]).any():
        raise SystemExit(f"FATAL: {C['dataset']}: duplicate (prompt_id, setting) rows")
    bad_axis = df[df["axis"] != df["instruction_type"].map(lambda s: specs[s]["axis"])]
    bad_origin = df[df["origin"] != df["instruction_type"].map(lambda s: specs[s]["origin"])]
    bad_chars = df[[list(e) != specs[s]["expected_characteristics"] for e, s in zip(df["expected_characteristics"], df["instruction_type"])]]
    if len(bad_axis) or len(bad_origin) or len(bad_chars):
        raise SystemExit(f"FATAL: parquet disagrees with the taxonomy: axis {len(bad_axis)}, origin {len(bad_origin)}, "
                         f"expected_characteristics {len(bad_chars)} rows")
    variants = {s: set(ISD_INSTRUCTIONS[s]["variants"]) if s in ISD_INSTRUCTIONS else set(tax["axes"][specs[s]["axis"]]["new_types"][s]["variants"])
                for s in order}
    off = df[[i not in variants[s] for i, s in zip(df["instruction"], df["instruction_type"])]]
    if len(off):
        raise SystemExit(f"FATAL: {len(off)} parquet instructions are not one of their setting's phrasings")
    df["_k"] = df["instruction_type"].map(order)
    df = df.sort_values(["prompt_id", "_k"], kind="stable")
    return [{"prompt_id": int(r.prompt_id), "axis": r.axis, "setting": r.instruction_type, "origin": r.origin,
             "instruction": r.instruction, "prompt": r.prompt, "expected_characteristics": list(r.expected_characteristics)}
            for r in df.itertuples()]


def placeholders(template):
    return {f for _, f, _, _ in string.Formatter().parse(template) if f is not None}


def render_rules(settings, specs):
    """N5: one follow template per setting (its axis rule, description and expected characteristics), one answers template per axis."""
    J = C["judge"]
    rules = {"version": J["version"], "questions": J["questions"], "hints": J["hints"],
             "judges": {"llama": RJ["model"], **{k: RJ["alt_judges"][k]["model"] for k in J["judges"] if k != "llama"}},
             "yes_tokens": RJ["yes_tokens"], "no_tokens": RJ["no_tokens"], "arms": J["arms"], "max_input_tokens": J["max_input_tokens"],
             "label": "P(Yes) > P(No) at the first answer position, each summed over its spellings (src/eval/judge_vllm.py)",
             "input": "instruction + request + the first assistant turn (src/utils/eval/first_turn.py, stripped), as on the H3 page",
             "follow_swap": "the reply checked against the next setting of its axis (cyclic), with that setting's instruction for the same prompt",
             "axes": {}}
    for axis, names in settings.items():
        A = J["axes"][axis]
        per = {}
        for i, s in enumerate(names):
            sp = specs[s]
            follow = J["follow_template"].format(
                header=J["header"], axis_name=A["name"], axis_rule=A["follow_rule"], description=sp["description"].rstrip("."),
                characteristics=", ".join(c.replace("_", " ") for c in sp["expected_characteristics"]),
                question=J["questions"]["follow"], hint=J["hints"]["follow"])
            per[s] = {**sp, "swap": names[(i + 1) % len(names)], "follow_template": follow}
        if "swap_pairs" in J:   # G39: the two trained styles are checked against each other, so the switch between them is read directly
            for s, other in J["swap_pairs"].items():
                per[s]["swap"] = other
        answers = J["answers_template"].format(header=J["header"], question=J["questions"]["answers"], hint=J["hints"]["answers"],
                                               axis_rule=A["answers_rule"])
        rules["axes"][axis] = {"settings": names, "answers_template": answers, "per_setting": per}
        for t in [answers] + [p["follow_template"] for p in per.values()]:
            if placeholders(t) != FIELDS:
                raise SystemExit(f"FATAL: a frozen {axis} template keeps placeholders {sorted(placeholders(t))}, expected {sorted(FIELDS)}")
    return rules


def frozen_bytes():
    """The two files exactly as they are frozen (deterministic: no time stamps)."""
    tax = yaml.safe_load(open(project_root / C["taxonomy"]))
    settings = axis_settings(tax)
    specs = setting_specs(tax, settings)
    cases = build_cases(tax, settings, specs)
    case_bytes = "".join(json.dumps({k: c[k] for k in CASE_FIELDS}, ensure_ascii=False) + "\n" for c in cases).encode()
    rule_bytes = (json.dumps(render_rules(settings, specs), ensure_ascii=False, indent=1) + "\n").encode()
    return {CASES_FILE: case_bytes, RULES_FILE: rule_bytes}


def sha_path(path: Path) -> Path:
    return path.with_name(path.name + ".sha256")


def freeze():
    """Write each file and its sha256 (sha256sum format) once; an existing frozen file that differs is FATAL, never overwritten."""
    FROZEN.mkdir(parents=True, exist_ok=True)
    for path, data in frozen_bytes().items():
        h = sha256(data)
        if path.exists():
            old = path.read_bytes()
            if old != data:
                raise SystemExit(f"FATAL: {os.path.relpath(path, project_root)} is frozen (sha256 {sha256(old)}) and would change to {h}; "
                                 f"a new rule set needs a new version, never an edit of the frozen one")
            print(f"{os.path.relpath(path, project_root)}: already frozen, unchanged (sha256 {h})")
        else:
            tmp = path.with_name(path.name + f".tmp{os.getpid()}")
            tmp.write_bytes(data)
            os.replace(tmp, path)
            print(f"{os.path.relpath(path, project_root)}: frozen now (sha256 {h})")
        sha_path(path).write_text(f"{h}  {path.name}\n")


def verified(path: Path) -> bytes:
    """File bytes after checking them against the sha256 written beside them at freeze time (FATAL otherwise)."""
    if not path.exists() or not sha_path(path).exists():
        raise SystemExit(f"FATAL: {os.path.relpath(path, project_root)} or its .sha256 missing: run src/eval/g10_cases.py freeze first")
    data, want = path.read_bytes(), sha_path(path).read_text().split()[0]
    if sha256(data) != want:
        raise SystemExit(f"FATAL: {os.path.relpath(path, project_root)} has sha256 {sha256(data)}, frozen as {want}")
    return data


def load_cases():
    return [json.loads(line) for line in verified(CASES_FILE).decode().splitlines()]


def load_rules():
    return json.loads(verified(RULES_FILE))


def frozen_hashes():
    return {"cases_sha256": sha256(verified(CASES_FILE)), "rules_sha256": sha256(verified(RULES_FILE))}


def key(row):
    return (int(row["prompt_id"]), row["setting"])


def saved_answers(model, cases):
    """{(prompt_id, setting): response} for the original settings of a model's saved isd.py answers; FATAL unless prompt and
    instruction text match the frozen cases exactly."""
    path = project_root / C["saved"]["dir"] / model / f"{model}_isd_results.json"
    if not path.exists():
        raise SystemExit(f"FATAL: saved answers missing: {os.path.relpath(path, project_root)}")
    want = {key(c): c for c in cases if c["origin"] == "ecliptica_3k_evaluated"}
    got = {}
    for r in json.load(open(path))["responses"]:
        k = (int(r["prompt_id"]), r["instruction_type"])
        if k in want:
            c = want[k]
            if r["instruction"] != c["instruction"] or r["prompt"] != c["prompt"]:
                raise SystemExit(f"FATAL: {model} saved answer {k}: prompt or instruction text differs from the frozen case")
            got[k] = r["response"]
    if set(got) != set(want):
        raise SystemExit(f"FATAL: {model}: {len(got)} saved answers for {len(want)} original cells")
    return got


def answers_dir(model):
    return OUT / "answers" / model


def generated_answers(model, cases, partial=False):
    """{(prompt_id, setting): response} from g10_generate.py (answers.jsonl, or answers.partial.jsonl with partial=True); every row
    checked against the frozen cases. Missing file = {}."""
    path = answers_dir(model) / ("answers.partial.jsonl" if partial else "answers.jsonl")
    if not path.exists():
        return {}
    by_key = {key(c): c for c in cases}
    got = {}
    for line in open(path):
        r = json.loads(line)
        k = key(r)
        if k not in by_key or r["instruction"] != by_key[k]["instruction"] or r["prompt"] != by_key[k]["prompt"]:
            raise SystemExit(f"FATAL: {os.path.relpath(path, project_root)} row {k} is not a frozen case (or its text differs)")
        if k in got:
            raise SystemExit(f"FATAL: {os.path.relpath(path, project_root)} has row {k} twice")
        got[k] = r["response"]
    if not partial:
        meta = json.load(open(answers_dir(model) / "meta.json"))
        if meta["cases_sha256"] != frozen_hashes()["cases_sha256"]:
            raise SystemExit(f"FATAL: {os.path.relpath(path, project_root)} was generated for another case manifest")
    return got


def missing_cells(model, cases):
    """The frozen cases this model still needs generated: all 20 settings, minus the saved original ones for the reused models."""
    have = saved_answers(model, cases) if model in C["saved"]["models"] else {}
    return [c for c in cases if key(c) not in have]


def all_answers(model, cases):
    """The model's 6,000 answers in manifest order (saved + generated); FATAL if any cell is missing or covered twice."""
    saved = saved_answers(model, cases) if model in C["saved"]["models"] else {}
    gen = generated_answers(model, cases)
    both = set(saved) & set(gen)
    if both:
        raise SystemExit(f"FATAL: {model}: {len(both)} cells both saved and generated")
    merged = {**saved, **gen}
    lost = [key(c) for c in cases if key(c) not in merged]
    if lost:
        raise SystemExit(f"FATAL: {model}: {len(lost)} of {len(cases)} cells have no answer yet (first {lost[:3]}): run g10_generate.py")
    return [{**c, "response": merged[key(c)], "answer_source": "saved_isd" if key(c) in saved else "g10_generate"} for c in cases]


def check():
    """Hashes, then per model: expected, saved, generated and missing cells."""
    cases = load_cases()
    h = frozen_hashes()
    print(f"cases {os.path.relpath(CASES_FILE, project_root)}: {len(cases)} rows, sha256 {h['cases_sha256']}")
    print(f"rules {os.path.relpath(RULES_FILE, project_root)}: sha256 {h['rules_sha256']}")
    if len(cases) != C["n_prompts"] * C["settings_per_axis"] * len(C["axes"]):
        raise SystemExit(f"FATAL: {len(cases)} frozen cases")
    lanes = [m for lane in C["generation"]["lanes"] for m in lane]
    if sorted(lanes) != sorted(C["models"]):
        raise SystemExit(f"FATAL: generation.lanes {lanes} must list every model of {sorted(C['models'])} once")
    totals = {"expected": 0, "saved": 0, "generated": 0, "partial": 0, "missing": 0}
    pbar = make_pbar(total=len(C["models"]), desc="g10_cases check", unit="model")
    for m, label in C["models"].items():
        miss = missing_cells(m, cases)
        gen = generated_answers(m, cases)
        part = generated_answers(m, cases, partial=True) if not gen else {}
        row = {"expected": len(cases), "saved": len(cases) - len(miss), "generated": len(gen), "partial": len(part),
               "missing": len(miss) - len(gen) - len(part)}
        print(f"  {m:32s} ({label}): " + ", ".join(f"{k} {v:,}" for k, v in row.items()))
        for k, v in row.items():
            totals[k] += v
        pbar.update(1)
    pbar.close()
    print("  all models: " + ", ".join(f"{k} {v:,}" for k, v in totals.items()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["freeze", "check"],
                    help="freeze: write cases.jsonl and judge_rules.json with sha256 (once; FATAL if a frozen file would change); "
                         "check: verify both hashes and count expected, saved, generated and missing cells per model")
    args = ap.parse_args()
    if args.cmd == "freeze":
        freeze()
    check()


if __name__ == "__main__":
    main()
