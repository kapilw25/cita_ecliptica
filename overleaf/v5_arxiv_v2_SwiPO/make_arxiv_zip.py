"""Build the arXiv source ZIP: only files the PDF uses, no comments, plus the .bbl.
    cp -r <this folder> <build>; cd <build>; latexmk -pdf -recorder 0_main.tex; python3 -I make_arxiv_zip.py <build> <new empty package dir> <zip>
"""
import os, re, shutil, sys, zipfile
src, pkg, out = (os.path.abspath(p) for p in sys.argv[1:4])
used = set()
for line in open(os.path.join(src, "0_main.fls"), encoding="utf-8"):
    if line.startswith("INPUT "):
        p = os.path.realpath(os.path.join(src, line[6:].strip()))
        if p.startswith(src + os.sep) and not p.endswith((".aux", ".out", ".log")): used.add(os.path.relpath(p, src))
COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)%.*$")
os.makedirs(pkg)
for rel in sorted(used):
    d = os.path.join(pkg, rel); os.makedirs(os.path.dirname(d), exist_ok=True)
    if rel.endswith(".tex"):
        keep = [COMMENT.sub(r"\1%", l) for l in open(os.path.join(src, rel), encoding="utf-8").read().split("\n") if not l.lstrip().startswith("%")]
        open(d, "w", encoding="utf-8").write("\n".join(keep))
    else: shutil.copyfile(os.path.join(src, rel), d)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for rel in sorted(used): z.write(os.path.join(pkg, rel), rel)
print(len(used), "files,", os.path.getsize(out), "bytes")
