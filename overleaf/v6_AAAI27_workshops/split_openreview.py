"""Split a venue PDF for OpenReview: main = body + references, supplementary = appendix (owner Sat Dec 19 2026).
    python3 overleaf/v6_AAAI27_workshops/split_openreview.py v5_MultiRobust_4page 2>&1 | tee logs/split_openreview.log
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPENDIX_HEADING = re.compile(r"^\s*A\s+Supplementary Results\s*$", re.M)
REFERENCES_HEADING = re.compile(r"^\s*References\s*$", re.M)


def page_text(pdf: Path, p: int) -> str:
    return subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), str(pdf), "-"],
                          capture_output=True, text=True, check=True).stdout


def n_pages(pdf: Path) -> int:
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))


def unite(pdf: Path, first: int, last: int, out: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdfseparate", "-f", str(first), "-l", str(last), str(pdf), f"{tmp}/p%03d.pdf"], check=True)
        parts = sorted(Path(tmp).glob("p*.pdf"))
        subprocess.run(["pdfunite", *map(str, parts), str(out)], check=True)


def main():
    venue = HERE / sys.argv[1]
    pdf = venue / "0_main.pdf"
    total = n_pages(pdf)
    texts = {p: page_text(pdf, p) for p in range(1, total + 1)}
    refs = [p for p, t in texts.items() if REFERENCES_HEADING.search(t)]
    app = [p for p, t in texts.items() if APPENDIX_HEADING.search(t)]
    if len(refs) != 1 or len(app) != 1 or app[0] <= refs[0]:
        sys.exit(f"FATAL: need one References page before one appendix page, got references {refs}, appendix {app}")
    if not APPENDIX_HEADING.match(texts[app[0]].lstrip()):
        sys.exit(f"FATAL: appendix heading is not at the top of page {app[0]}, so a page split would cut text")
    out = venue / "openreview"
    out.mkdir(exist_ok=True)
    unite(pdf, 1, app[0] - 1, out / "main.pdf")
    unite(pdf, app[0], total, out / "supplementary.pdf")
    print(f"{pdf.relative_to(HERE)}: {total} pages; body 1-{refs[0] - 1}, references from page {refs[0]}, appendix {app[0]}-{total}")
    print(f"  main.pdf          pages 1-{app[0] - 1} ({n_pages(out / 'main.pdf')} pages)")
    print(f"  supplementary.pdf pages {app[0]}-{total} ({n_pages(out / 'supplementary.pdf')} pages)")


if __name__ == "__main__":
    main()
