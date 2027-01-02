"""Gate: the paper stands alone and the appendix is a PDF of its own (owner rule, Sun Dec 27 2026: "different PDF, different URL for Appendix,
assuming paper reviewers will NOT read the Appendix"). Run by build.sh after every build. CPU.
    python3 -I overleaf/v7_ACL_2027/draft/main_alone.py      # exit 1 on any FAIL; --selftest
"""
import glob
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BODY_PAGES = 8
NOT_ALONE = [r"\\appendix\b", r"\\input\{(?:\.\./common/)?app_"]      # an appendix inside the paper's own source


def pages(pdf):
    return subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout.split("\f")


def dashes(tex):
    """Cells of the paper's own tables that hold only a dash (owner, Sun Dec 27 2026: not a single blank dash in the paper's tables)."""
    bad = []
    for f in re.findall(r"\\input\{((?:\.\./common/)?tab_[a-z_]+)\}", tex):
        for ln in (HERE / f"{f}.tex").read_text().split("\n"):
            cells = [c.strip().removesuffix("\\\\").strip() for c in ln.split("&")]
            if len(cells) > 1 and any(c in ("--", "---", "-", "") for c in cells[1:]) and not ln.lstrip().startswith(("%", "&")):
                bad.append(f"{f}: {cells[0]}")
    return bad


def coverage():
    """Finished runs that the body does not state, from the shared audit-ablation-coverage script (an appendix hit does not count)."""
    hits = glob.glob(os.path.expanduser("~/.claude/plugins/cache/research-skills/research-skills/*/skills/audit-ablation-coverage/check_coverage.py"))
    if not hits:
        return ["audit-ablation-coverage is not installed"]
    script = max(hits, key=lambda p: tuple(int(x) for x in p.split("/research-skills/research-skills/")[1].split("/")[0].split(".")))
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "c.json"
        subprocess.run([sys.executable, "-I", script, str(HERE / "0_main.pdf"), "--json", str(out)], cwd=ROOT, capture_output=True, text=True)
        text = subprocess.run([sys.executable, "-I", script, str(HERE / "0_main.pdf")], cwd=ROOT, capture_output=True, text=True).stdout
    table = text.split("== experiment x draft")[1].split("== body ends")[0]
    return [re.sub(r"\s+", " ", ln.strip("| ")) for ln in table.split("\n") if re.search(r"\| (?:MISSED|APPENDIX)\s", ln)]


def check(source, main_pages, log, appendix_exists, missing):
    bad = [f"the paper's source holds an appendix: {p}" for p in NOT_ALONE if re.search(p, source)]
    if not appendix_exists:
        bad.append("appendix.pdf is missing")
    end = next((n for n, p in enumerate(main_pages, 1) if re.search(r"^\s*(?:\d{3}\s+)?.*\bConclusion\b", p, re.M) and "Conclusion" in p), None)
    lim = next((n for n, p in enumerate(main_pages, 1) if re.search(r"(?:^|\s{2,})Limitations(?:\s{2,}|$)", p, re.M)), None)
    if end is None or lim is None or lim > BODY_PAGES + 1:
        bad.append(f"the body must end by page {BODY_PAGES}: Conclusion on page {end}, Limitations on page {lim}")
    elif lim == BODY_PAGES + 1:
        first = [x for x in main_pages[lim - 1].split("\n") if x.strip()][0]
        if "Limitations" not in first:
            bad.append(f"the body runs over page {BODY_PAGES}: page {lim} opens with {first.strip()[:60]!r}")
    if re.search(r"There were undefined references|multiply defined", log):
        bad.append("undefined or repeated labels")
    bad += [f"finished, but the paper does not say it: {m}" for m in missing]
    return bad


def selftest():
    ok_pages = ["x"] * 7 + ["  8 Conclusion\n"] + ["608   Limitations      References\n text"]
    assert check(r"\input{sec}", ok_pages, "", True, []) == []
    assert len(check(r"\appendix", ok_pages, "", True, [])) == 1
    assert len(check("", ok_pages, "", False, ["g26 done APPENDIX"])) == 2
    over = ok_pages[:8] + ["608 ships.\n609   Limitations      References\n"]
    assert "runs over" in check("", over, "", True, [])[0]
    print("selftest 4 of 4 PASS")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    red = "--red" in sys.argv     # build.sh --red runs in a copy outside the repo: the coverage and poster checks belong to the clean build
    src = re.sub(r"(?m)(?<!\\)%.*$", "", (HERE / "0_main.tex").read_text())
    body = src + re.sub(r"(?m)(?<!\\)%.*$", "", (HERE / "../common/sec_results.tex").read_text()).replace("tab_loading", "").replace("tab_instruments", "").replace("tab_floor", "")
    log = "".join((HERE / f"{d}.log").read_text(errors="replace") for d in ("0_main", "appendix"))
    bad = check(src, pages(HERE / "0_main.pdf"), log, (HERE / "appendix.pdf").exists(), [] if red else coverage())
    bad += [f"a dash in a table of the paper: {x}" for x in dashes(body)]
    if not red:                   # Jan 2 2027: Table 1 of the clean draft said "Red: result to come" with nothing red in it
        bad += [f"{d}.pdf, page {n}: a mark of the red draft is left: {w}" for d in ("0_main", "appendix") for n, t in enumerate(pages(HERE / f"{d}.pdf"), 1)
                for w in re.findall(r"result to come|\bTODO\b", t)]
    for b in bad:
        print(f"FAIL: {b}")
    if red:
        print("PASS: the red draft keeps the page limit" if not bad else "")
        sys.exit(bool(bad))
    fig = subprocess.run([sys.executable, str(ROOT / ".claude/skills/audit-paper-e2e-draft/page1_figure.py"), str(HERE / "0_main.pdf")], capture_output=True, text=True)
    print(fig.stdout.strip())
    if bad or fig.returncode:
        sys.exit(1)
    print("PASS: the paper stands alone, and the appendix is a PDF of its own")


if __name__ == "__main__":
    main()
