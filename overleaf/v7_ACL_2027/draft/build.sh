#!/bin/bash
# Build the ACL paper and its appendix as two PDFs that read each other's numbers (owner rule, Sun Dec 27 2026), then the gates of main_alone.py.
#   bash overleaf/v7_ACL_2027/draft/build.sh              # 0_main.pdf and appendix.pdf
#   bash overleaf/v7_ACL_2027/draft/build.sh --submission # also acl_submission.pdf: ARR wants the appendix after the references in one file
#   bash overleaf/v7_ACL_2027/draft/build.sh --red        # acl_red.pdf instead: the draft with every open GPU result as a red TODO or n/a, built in a copy
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-}" = "--red" ]; then                 # a copy, so the clean PDFs and their cross references stay as they are
    here=$PWD; tmp=$(mktemp -d); trap 'rm -rf -- "${tmp:?}"' EXIT
    mkdir -p "$tmp/a/b/v7" "$tmp/a/b/v6_AAAI27_workshops"; cp -rL ../common "$tmp/a/b/v7/common"; cp -rL . "$tmp/a/b/v7/draft"; cd "$tmp/a/b/v7/draft"
    for d in 0_main appendix; do { printf '%s\n' '\def\GPUDRAFT{}'; cat "$d.tex"; } > red.tmp; mv red.tmp "$d.tex"; done
    python3 -I "$here/polish_tables.py"
else
    here=""
fi
[ -n "$here" ] || python3 -I polish_tables.py   # bold winners, arrows and readable half-widths in every number table (owner, Thu Dec 31 2026)
tex() { pdflatex -interaction=nonstopmode -halt-on-error "$1.tex" > "$1.build.txt" 2>&1 || { tail -30 "$1.build.txt"; exit 1; }
        grep "^.newlabel" "$1.aux" > "xr_$1.aux" || true; }   # the other PDF reads numbers only, never citations
for d in 0_main appendix; do tex $d; done
for d in 0_main appendix; do bibtex -terse $d; [ $d = 0_main ] || python3 -I one_list.py; tex $d; done   # one reference list: the appendix adds only new works
for _ in 1 2; do for d in 0_main appendix; do tex $d; done; done
rm -f 0_main.build.txt appendix.build.txt   # xr_*.aux stay: latexmk needs them for a build of one PDF
if [ -n "$here" ]; then cp 0_main.pdf "$here/acl_red.pdf"; cp appendix.pdf "$here/acl_red_appendix.pdf"; echo "wrote acl_red.pdf and acl_red_appendix.pdf"; fi
python3 -I main_alone.py ${here:+--red}
if [ "${1:-}" = "--submission" ]; then pdfunite 0_main.pdf appendix.pdf acl_submission.pdf; echo "wrote acl_submission.pdf"; fi
