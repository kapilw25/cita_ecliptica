"""Refuse a draft whose Figure 1 (the poster image, the hook) is not on page 1 (owner rule, Wed Dec 23 2026).
    python3 .claude/skills/audit-paper-e2e-draft/page1_figure.py overleaf/v7_ACL_2027/draft/0_main.pdf
"""

import re
import subprocess
import sys
from pathlib import Path


def figure1_page(pdf: Path) -> int:
    """Page that carries the Figure 1 caption, 0 when no page does."""
    text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    for n, page in enumerate(text.split("\f"), 1):
        if re.search(r"^\s*(?:Figure|Fig\.) 1[:.]", page, re.M):
            return n
    return 0


def verdict(pdf: Path) -> tuple:
    n = figure1_page(pdf)
    if n == 1:
        return "PASS", "Figure 1 (poster image) is on page 1"
    where = f"on page {n}" if n else "missing"
    return "FAIL", f"Figure 1 (poster image) is {where}, it must be on page 1: put its input line right after the abstract"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: page1_figure.py <draft.pdf>")
    status, detail = verdict(Path(sys.argv[1]))
    print(f"{status}: {detail}")
    sys.exit(status == "FAIL")
