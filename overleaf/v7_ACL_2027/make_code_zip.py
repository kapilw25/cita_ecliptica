"""Add the files of the new checks to the anonymous code archive, without names, then scan every byte of it for names. CPU.
    python3 -I overleaf/v7_ACL_2027/make_code_zip.py
"""
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZIP = ROOT / "overleaf/v7_ACL_2027/submission/code_anonymous.zip"
ADD = ["src/eval/six_checks.py", "configs/diagnostics/six_checks.yaml", "scripts/six_checks.sh", "scripts/gpu_box/acl_risks.sh", "configs/diagnostics/acl_risks.yaml",
       "src/eval/real_prompts.py", "configs/diagnostics/real_prompts.yaml", "src/eval/judge_disagreement.py", "configs/diagnostics/judge_disagreement.yaml",
       "scripts/scan_adapter_chains_v2.py", "configs/diagnostics/loading_prevalence_v2.yaml", "configs/diagnostics/loading_prevalence_v2_posthoc.yaml",
       # the eight GPU tasks of Jan 1 2027 (G42 to G49)
       "src/eval/third_judge.py", "src/eval/live_user.py", "src/eval/live_user_vllm.py", "src/eval/live_user_drift.py", "src/eval/live_user_now.py", "src/eval/judge_full_softmax.py",
       "src/train/g47_selective_pairs.py", "configs/diagnostics/g45_axes.yaml", "configs/diagnostics/loading_prevalence_g48.yaml"]
BASE = "e7b5f245"   # the repository when the archive was first written: files changed since then are merged, so the anonymous edits stay
SWAP = [(r"kapilw25/", "ANONYMOUS/"), (r"\[kapilw25, anonymousML123\]", "[ANONYMOUS]"), (r" ?\((?:owner|Owner)[^()]*\)", ""), (r" \(Claude\)", ""), (r" \(CLAUDE\.md[^)]*\)", ""),
        (r"LoyalAgents|MATH4AI|MultiRobust|Bench2Evidence|SC4AI", "WORKSHOP"), (r"/workspace/wait_gpu\.sh", "scripts/wait_gpu.sh"), (r"/workspace/cita_ecliptica|/root/cita_ecliptica", "<repository>")]
NAMES = rb"(?i)kapil|wanaskar|gaytri|\bjena\b|vinija|chadha|amitava|vasu sharma|shubh|cita_ecliptica|anonymousML123|2601\.06157|2612\.41630|/workspace/|vast\.ai|@gmail"
README = """## The six checks as one command

`scripts/six_checks.sh` generates the answers, runs both judges and prints one yes/no row per check of Section 4, with the numbers behind it:

```bash
bash scripts/six_checks.sh my_tag G1d_DPO2C_Refusal_LR30_Chain        # answers and labels on a GPU, then the table
SAMPLES=100 bash scripts/six_checks.sh my_tag G1d_DPO2C_Refusal_LR30_Chain   # a quick trial on 100 requests
CHECKS_ONLY=1 bash scripts/six_checks.sh my_tag DPO_Instruct_AsTrained # the table alone, from saved answers and labels
```

To test your own adapter, add an entry with its base model and parent adapters to `src/utils/eval/model_loader.py` and pass its key. The composition check reads the adapter norms that `scripts/stack_probe/adapter_norms.py` writes.

Three more scripts belong to Sections 5 and 6: `src/eval/real_prompts.py` (rules in public system prompts), `src/eval/judge_disagreement.py` (replies on which the judges differ) and `scripts/scan_adapter_chains_v2.py` (public adapters that name an SFT parent).

`scripts/gpu_box/acl_risks.sh <step>` runs the newest experiments: a third judge (`g42`), fewer steps (`train_g43`), Qwen3 at 0.6B, 4B and 14B (`train_g49`, `train_g44`), all ten axes on 300 questions (`g45`), a live AI user (`g46`), answers to safe requests in training (`g47_data`, `train_g47`) and public adapter chains (`g48`).

"""


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def clean(text):
    for a, b in SWAP:
        text = re.sub(a, b, text)
    return text


def refresh(top, tmp):
    """Every archive file that changed in the repository since BASE: three-way merge, the repository's text where both sides changed a line."""
    changed = [f for f in git("diff", "--name-only", BASE, "--", "src", "configs", "scripts").split() if f not in ADD and (top / f).is_file()]
    for f in changed:
        base = Path(tmp) / "base"
        base.write_text(git("show", f"{BASE}:{f}"))
        r = subprocess.run(["git", "merge-file", "-p", "--theirs", str(top / f), str(base), str(ROOT / f)], capture_output=True, text=True, check=True)
        (top / f).write_text(clean(r.stdout))
    print(f"refreshed {len(changed)} files changed since {BASE}: {', '.join(changed)}")


def main():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["unzip", "-q", str(ZIP), "-d", t], check=True)
        top, = Path(t).iterdir()
        refresh(top, t)
        for rel in ADD:
            text = clean((ROOT / rel).read_text())
            (top / rel).parent.mkdir(parents=True, exist_ok=True)
            (top / rel).write_text(text)
        readme = top / "README.md"
        text = re.sub(r"(?s)## The six checks as one command\n.*?(?=## Seeds)", "", readme.read_text())
        assert text.count("## Seeds\n") == 1, "README.md has no Seeds section to put the new one before"
        readme.write_text(text.replace("## Seeds\n", README + "## Seeds\n"))
        for p in top.rglob("*.py"):
            compile(p.read_text(), str(p.relative_to(top)), "exec")
        gone = {f"{p.relative_to(top)}: {m}" for p in top.rglob("*.py") for m in re.findall(r"(?m)^from (src\.[\w.]+) import", p.read_text())
                if not ((top / m.replace(".", "/")).is_dir() or (top / f"{m.replace('.', '/')}.py").is_file())}
        if gone:
            raise SystemExit("FATAL: modules the archive does not hold\n" + "\n".join(sorted(gone)))
        bad = [f"{p.relative_to(top)}: {m.group().decode()}" for p in top.rglob("*") if p.is_file() for m in re.finditer(NAMES, p.read_bytes() + b"\n" + str(p.relative_to(top)).encode())]
        if bad:
            raise SystemExit("FATAL: names in the archive\n" + "\n".join(bad[:20]))
        ZIP.unlink()
        subprocess.run(["zip", "-q", "-X", "-r", str(ZIP), top.name], cwd=t, check=True)
        print(f"wrote {ZIP.name}: {sum(p.is_file() for p in top.rglob('*'))} files, {ZIP.stat().st_size / 1e6:.2f} MB, no names found")


if __name__ == "__main__":
    main()
