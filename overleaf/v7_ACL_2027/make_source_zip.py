"""Pack the LaTeX sources of the ACL paper and appendix for the form's "PDF Source Files" field, then rebuild from the zip and compare the text. CPU.
    python3 -I overleaf/v7_ACL_2027/make_source_zip.py
"""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAFT, OUT = HERE / "draft", HERE / "submission"
EXTRA = ["build.sh", "main_alone.py", "one_list.py", "acl_extra.bib", "acl_natbib.bst", "acl.sty", "../common/cita.bib", "xr_0_main.aux", "xr_appendix.aux"]


def sh(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise SystemExit(f"FATAL: {' '.join(map(str, cmd))}\n{r.stdout[-1500:]}{r.stderr[-500:]}")
    return r.stdout


def here(name):
    """Path as TeX wrote it: tables and numbers are links into knowledge-base, so links are not followed."""
    return Path(os.path.normpath(DRAFT / name))


def used(tmp):
    """Every project file the two builds read, from TeX's own record."""
    files = {here(e) for e in EXTRA}
    for d in ("0_main", "appendix"):
        sh(["pdflatex", "-recorder", "-interaction=nonstopmode", f"-output-directory={tmp}", f"{d}.tex"], DRAFT)
        for line in (Path(tmp) / f"{d}.fls").read_text().splitlines():
            p = here(line[6:]) if line.startswith("INPUT ") else None
            if p and HERE in p.parents and p.suffix not in (".aux", ".out"):
                files.add(p)
    return sorted(files)


def main():
    with tempfile.TemporaryDirectory() as t:
        top = Path(t) / "paper_source"
        (Path(t) / "rec").mkdir()
        for p in used(f"{t}/rec"):
            rel = p.relative_to(HERE)
            (top / rel).parent.mkdir(parents=True, exist_ok=True)
            if p.suffix == ".tex":   # whole-line comments are working notes, not part of the paper
                (top / rel).write_text("".join(x for x in p.read_text().splitlines(True) if not re.match(r"\s*%", x)))
            else:
                shutil.copyfile(p, top / rel)
        test = Path(t) / "test"
        shutil.copytree(top, test)
        for d in ("0_main", "appendix"):
            for _ in range(4):   # margin line numbers settle after a few passes
                sh(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{d}.tex"], test / "draft")
            if sh(["pdftotext", "-layout", f"{d}.pdf", "-"], test / "draft") != sh(["pdftotext", "-layout", f"{d}.pdf", "-"], DRAFT):
                raise SystemExit(f"FATAL: {d}.pdf from the zip reads differently from the submitted one")
        OUT.mkdir(exist_ok=True)
        out = OUT / "paper_source.zip"
        out.unlink(missing_ok=True)
        sh(["zip", "-q", "-X", "-r", str(out), "paper_source"], t)
        print(f"wrote {out.name}: {sum(p.is_file() for p in top.rglob('*'))} files, {out.stat().st_size / 1e6:.1f} MB; both PDFs rebuild with the same text")


if __name__ == "__main__":
    main()
