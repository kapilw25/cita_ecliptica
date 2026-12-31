"""Build the arXiv version of the ACL draft (author names, no anonymity) and its source ZIP. The ACL draft is only read, never changed.
    python3 -I overleaf/v7_ACL_2027/arxiv/make_arxiv.py --out <folder>     # version 3 (Dec 24 2026) stays in this folder until version 4 replaces it
"""
import argparse
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAFT, COMMON = HERE.parent / "draft", HERE.parent / "common"
PAGE1 = HERE.parents[2] / ".claude/skills/audit-paper-e2e-draft/page1_figure.py"
SWITCH = {"anon": False, "venueACL": True, "venueBench": True, "venueLoyal": False, "venueMath": False, "venueRobust": False}
AUTHORS = r"""\author{
Kapil Wanaskar$^{1}$\thanks{All authors conducted this work independently, outside their roles and employment at their respective companies.} \quad Gaytri Jena$^{2}$ \quad Vinija Jain$^{3}$ \quad Aman Chadha$^{4}$ \quad Amitava Das$^{5}$ \\[0.5em]
{\small $^{1}$San Jos\'e State University, USA \quad $^{2}$UC Berkeley School of Information, USA \quad $^{3}$Meta, USA} \\
{\small $^{4}$Apple, USA \quad $^{5}$AIISC, University of South Carolina, USA} \\[0.3em]
{\small \texttt{kapilw25@gmail.com}}
}"""
LINKS = (r"\noindent Code: \url{https://github.com/kapilw25/cita_ecliptica}. Data: \url{https://huggingface.co/datasets/anonymousML123/ECLIPTICA-30k}."
         "\n\n" r"\section{Separability and the One-Contract Corollary}")
# file -> (text in the ACL draft, text here, how often it must occur); a changed ACL sentence stops the build instead of slipping through
EDITS = {
    "0_main.tex": [
        (r"\usepackage[review]{acl}", r"\usepackage{acl}", 1),
        (r"\author{Anonymous ACL submission}", AUTHORS, 1),
        ("We trace most of the switch an earlier evaluation reported", "We trace most of the switch our own earlier evaluation reported", 1),
        ("because an evaluation of models trained on one contract reported", "because our earlier evaluation of models trained on one contract reported", 1),
        ("Most of the published switch comes from loading and scoring", "Most of the switch we published earlier comes from loading and scoring", 1),
        (r"\section{Separability and the One-Contract Corollary}", LINKS, 1)],
    "sec_setup.tex": [
        (r" Code, contracts, judge prompts and split hashes are in the supplementary material.", "", 1),
        (r"\footnote{Related versions: arXiv:2601.06157 and an AAAI-27 SC4AI paper load the final adapter alone (this paper supersedes them with as-trained sizes); "
         "4-page versions are submitted to AAAI-27 LoyalAgents, MultiRobust, MATH4AI, and Bench2Evidence.}",
         r"\footnote{Our earlier evaluation of these released adapters (arXiv:2601.06157v2) loaded the final adapter alone, which we infer from its code; "
         "we report both loadings, and the as-trained sizes replace its numbers.}", 1)],
    "fig_loading_example.tex": [("the earlier evaluation's code loads", "our earlier evaluation's code loads", 1)],
    "tab_variants.tex": [
        ("(runs of the earlier evaluation)", "(runs of our earlier evaluation)", 1),
        ("The earlier evaluation (ECLIPTICA, arXiv:2601.06157) scored", "Our earlier evaluation (ECLIPTICA, arXiv:2601.06157v2) scored", 1),
        ("and the earlier evaluation did not record its loader", "and our earlier evaluation did not record its loader", 1)],
}
TOKEN = re.compile(r"\\(if[a-zA-Z]+|else|fi)(?![a-zA-Z])")
COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)%.*$")


def strip_comments(text):
    return "\n".join(COMMENT.sub(r"\1%", line) for line in text.split("\n") if not line.lstrip().startswith("%"))


def resolve(text):
    """Keep only the branch of every venue switch that this version prints; other conditionals stay as they are."""
    out, stack, pos = [], [], 0
    for m in TOKEN.finditer(text):
        live = all(s is None or s for s in stack)
        if live: out.append(text[pos:m.start()])
        pos, name = m.end(), m.group(1)
        if name.startswith("if"):
            known = SWITCH.get(name[2:])
            if known is None and live: out.append(m.group(0))
            stack.append(known)
        elif name == "else":
            if stack[-1] is None: out.append(m.group(0) if live else "")
            else: stack[-1] = not stack[-1]
        else:
            if stack.pop() is None and live: out.append(m.group(0))
        if (name == "else" or name.startswith("if") or name == "fi") and (name[2:] in SWITCH or not name.startswith("if")):
            while pos < len(text) and text[pos] == " " and not (out and out[-1] == m.group(0)): pos += 1  # TeX eats the spaces after a control word
    if stack: raise SystemExit(f"unbalanced conditionals: {len(stack)} open")
    return "".join(out) + text[pos:]


def collect(name, done):
    """One flat folder: every \\input followed, ../common/ dropped, this version's edits applied."""
    path = next((p for p in (HERE / name, DRAFT / name, COMMON / name) if p.exists()), None)
    if path is None: raise SystemExit(f"{name} not found")
    text = strip_comments(path.read_text(encoding="utf-8"))
    if name == "0_main.tex":       # arXiv wants one PDF: the appendix, a file of its own in the ACL draft, goes behind the references
        app = strip_comments((DRAFT / "appendix.tex").read_text(encoding="utf-8"))
        app = app[app.index(r"\input{app_further}"):app.index(r"\bibliography{")]
        text = re.sub(r"\\usepackage\{xr-hyper\}%?\n|\\externaldocument\[\]\[nolink\]\{xr_appendix\}\n", "", text)
        text = text.replace(r"\end{document}", app + "\n" + r"\end{document}")
    text = re.sub(r"\\newif\\if(\w+)[^\n]*\n", lambda m: "" if m.group(1) in SWITCH else m.group(0), text)
    text = re.sub(r"\\(" + "|".join(SWITCH) + r")(true|false)\s*\n", "", resolve(text)).replace("../common/", "")
    for old, new, n in EDITS.get(name, []):
        if text.count(old) != n: raise SystemExit(f"{name}: expected {n} of {old[:70]!r}, found {text.count(old)}")
        text = text.replace(old, new)
    done[name] = text
    for child in re.findall(r"\\input\{([^}]+)\}", text):
        child = child if child.endswith(".tex") else child + ".tex"
        if child not in done: collect(child, done)
    return done


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    if r.returncode: raise SystemExit(f"{' '.join(cmd)} failed\n{r.stdout[-3000:]}")


def form(files, out, log):
    """The plain text for arXiv's web form: ASCII only, no LaTeX, abstract under 1,920 characters."""
    main_tex, numbers = files["0_main.tex"], dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^\n]*)\}", files["numbers.tex"]))
    text = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", main_tex, re.S).group(1)
    text = " ".join(re.sub(r"\\(\w+)\{\}", lambda m: numbers[m.group(1)], text).split())
    title = re.search(r"\\title\{(.*?)\}", main_tex).group(1)
    if not (text + title).isascii() or re.search(r"[\\${}]", text + title) or len(text) > 1920: raise SystemExit(f"abstract or title breaks arXiv's rules: {text}")
    pages, figs = re.search(r"Output written on .*?\((\d+) pages", log, re.S).group(1), sum(t.count(r"\includegraphics") for t in files.values())
    (out / "arxiv_form.txt").write_text(f"""Title:
{title}

Authors:
Kapil Wanaskar (San Jose State University), Gaytri Jena (UC Berkeley School of Information), Vinija Jain (Meta), Aman Chadha (Apple), Amitava Das (AIISC, University of South Carolina)

Abstract ({len(text)} of 1920 characters):
{text}

Comments (when it replaces arXiv:2601.06157):
{pages} pages, {figs} figures. New title and text. Versions 1 and 2 scored the final adapter alone, without the adapters it was trained on (inferred from the code), and this version replaces their numbers

Categories: cs.LG (main), cs.AI (as in versions 1 and 2)
""")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True, help="folder for swipo_arxiv.pdf, .log, the source ZIP and arxiv_form.txt")
    ap.add_argument("--allow-red", action="store_true", help="build although red TODO or n/a marks are left (version 4 goes out without any)")
    args = ap.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    files = collect("0_main.tex", {})
    left = {n: w for n, t in files.items() for w in ("Anonymous", "withheld", "venueACL", "ifanon", "LoyalAgents", "MultiRobust", "MATH4AI", "Bench2Evidence") if w in t}
    if left: raise SystemExit(f"text of another version is left: {left}")
    red = sum(len(re.findall(r"\\textcolor\{red\}|\\TODO(?![a-zA-Z])", re.sub(r"(?m)^\s*\\newcommand.*$", "", t))) for t in files.values())   # uses, not the macro's own definition
    print(f"{red} red marks left")
    if red and not args.allow_red: raise SystemExit("FATAL: results still to come; --allow-red builds a test copy")
    with tempfile.TemporaryDirectory() as tmp:
        build, clean = Path(tmp) / "build", Path(tmp) / "clean"
        build.mkdir()
        for n, t in files.items(): (build / n).write_text(t.replace("{figs/}", "{./}"), encoding="utf-8")
        figs = sorted({Path(f).name for t in files.values() for f in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", t)})
        for f in figs: shutil.copyfile(COMMON / "figs" / f, build / f)
        shutil.copyfile(DRAFT / "acl.sty", build / "acl.sty")
        for src in (DRAFT / "acl_natbib.bst", COMMON / "cita.bib", DRAFT / "acl_extra.bib"): shutil.copyfile(src, build / src.name)
        run(["latexmk", "-norc", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "0_main.tex"], build)
        clean.mkdir()
        zip_path = out / "swipo_arxiv_source.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for n in ["0_main.tex", "0_main.bbl", "acl.sty", *sorted(set(files) - {"0_main.tex"}), *figs]: z.write(build / n, n)
        with zipfile.ZipFile(zip_path) as z: z.extractall(clean)
        for _ in range(3): run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "0_main.tex"], clean)  # what arXiv does: no bibtex, no .bib
        log = (clean / "0_main.log").read_text(errors="replace")
        if re.search(r"undefined|multiply defined", log): raise SystemExit("undefined or repeated labels in the ZIP build")
        run(["python3", str(PAGE1), "0_main.pdf"], clean)
        shutil.copyfile(clean / "0_main.pdf", out / "swipo_arxiv.pdf")
        shutil.copyfile(clean / "0_main.log", out / "swipo_arxiv.log")
    form(files, out, log)
    print(f"{len(files)} tex files, {len(figs)} figures, ZIP {zip_path.stat().st_size} bytes, overfull boxes {len(re.findall('Overfull .hbox', log))}")


if __name__ == "__main__":
    main()
