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
       "scripts/scan_adapter_chains_v2.py", "configs/diagnostics/loading_prevalence_v2.yaml", "configs/diagnostics/loading_prevalence_v2_posthoc.yaml"]
SWAP = [(r"kapilw25/", "ANONYMOUS/"), (r"\[kapilw25, anonymousML123\]", "[ANONYMOUS]"), (r" ?\((?:owner|Owner)[^()]*\)", ""), (r" \(Claude\)", ""), (r" \(CLAUDE\.md[^)]*\)", "")]
NAMES = rb"(?i)kapil|wanaskar|gaytri|\bjena\b|vinija|chadha|amitava|vasu sharma|shubh|cita_ecliptica|anonymousML123|2601\.06157|2612\.41630|/workspace/|vast\.ai|@gmail"
README = """## The six checks as one command

`scripts/six_checks.sh` generates the answers, runs both judges and prints one yes/no row per check of Section 4, with the numbers behind it:

```bash
bash scripts/six_checks.sh my_tag G1d_DPO2C_Refusal_LR30_Chain        # answers and labels on a GPU, then the table
CHECKS_ONLY=1 bash scripts/six_checks.sh my_tag DPO_Instruct_AsTrained # the table alone, from saved answers and labels
```

To test your own adapter, add an entry with its base model and parent adapters to `src/utils/eval/model_loader.py` and pass its key. The composition check reads the adapter norms that `scripts/stack_probe/adapter_norms.py` writes.

Three more scripts belong to Sections 5 and 6: `src/eval/real_prompts.py` (rules in public system prompts), `src/eval/judge_disagreement.py` (replies on which the judges differ) and `scripts/scan_adapter_chains_v2.py` (public adapters that name an SFT parent).

"""


def main():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["unzip", "-q", str(ZIP), "-d", t], check=True)
        top, = Path(t).iterdir()
        for rel in ADD:
            text = (ROOT / rel).read_text()
            for a, b in SWAP:
                text = re.sub(a, b, text)
            (top / rel).parent.mkdir(parents=True, exist_ok=True)
            (top / rel).write_text(text)
        readme = top / "README.md"
        text = re.sub(r"(?s)## The six checks as one command\n.*?(?=## Seeds)", "", readme.read_text())
        assert text.count("## Seeds\n") == 1, "README.md has no Seeds section to put the new one before"
        readme.write_text(text.replace("## Seeds\n", README + "## Seeds\n"))
        bad = [f"{p.relative_to(top)}: {m.group().decode()}" for p in top.rglob("*") if p.is_file() for m in re.finditer(NAMES, p.read_bytes() + b"\n" + str(p.relative_to(top)).encode())]
        if bad:
            raise SystemExit("FATAL: names in the archive\n" + "\n".join(bad[:20]))
        ZIP.unlink()
        subprocess.run(["zip", "-q", "-X", "-r", str(ZIP), top.name], cwd=t, check=True)
        print(f"wrote {ZIP.name}: {sum(p.is_file() for p in top.rglob('*'))} files, {ZIP.stat().st_size / 1e6:.2f} MB, no names found")


if __name__ == "__main__":
    main()
