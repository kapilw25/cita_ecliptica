"""The appendix prints only the works that the paper does not list, so no reference appears twice in the joined file (N40, Jan 2 2027).
    python3 -I one_list.py        # build.sh runs it after bibtex: trims appendix.bbl and writes shared_cites.tex
"""
import re
from pathlib import Path

HERE = Path.cwd()          # build.sh --red works in a copy
ITEM = re.compile(r"(?ms)^\\bibitem\[.*?\]\{([^}]*)\}.*?(?=^\\bibitem\[|^\\end\{thebibliography\})")


def main():
    listed = {m.group(1) for m in ITEM.finditer((HERE / "0_main.bbl").read_text())}
    bbl = (HERE / "appendix.bbl").read_text()
    shared = sorted({m.group(1) for m in ITEM.finditer(bbl)} & listed)
    (HERE / "appendix.bbl").write_text(ITEM.sub(lambda m: "" if m.group(1) in listed else m.group(0), bbl))
    cites = [x for x in (HERE / "0_main.aux").read_text().splitlines() if re.match(r"\\bibcite\{(.*?)\}", x) and re.match(r"\\bibcite\{(.*?)\}", x).group(1) in shared]
    assert len(cites) == len(shared), f"the paper's .aux lacks a label for one of {shared}"
    (HERE / "shared_cites.tex").write_text("% written by one_list.py: labels of works that the paper's own list prints\n" + "".join(x + "\n" for x in cites))
    print(f"{len(shared)} works cited in the appendix are listed in the paper: {', '.join(shared)}")


if __name__ == "__main__":
    main()
