#!/bin/bash
# Build the ACL paper and its appendix as two PDFs that read each other's numbers (owner rule, Sun Dec 27 2026), then the gates of main_alone.py.
#   bash overleaf/v7_ACL_2027/draft/build.sh              # 0_main.pdf and appendix.pdf
#   bash overleaf/v7_ACL_2027/draft/build.sh --submission # also acl_submission.pdf: ARR wants the appendix after the references in one file
set -euo pipefail
cd "$(dirname "$0")"
python3 -I polish_tables.py   # bold winners, arrows and readable half-widths in every number table (owner, Thu Dec 31 2026)
tex() { pdflatex -interaction=nonstopmode -halt-on-error "$1.tex" > "$1.build.txt" 2>&1 || { tail -30 "$1.build.txt"; exit 1; }
        grep "^.newlabel" "$1.aux" > "xr_$1.aux" || true; }   # the other PDF reads numbers only, never citations
for d in 0_main appendix; do tex $d; done
for d in 0_main appendix; do bibtex -terse $d; tex $d; done
for _ in 1 2; do for d in 0_main appendix; do tex $d; done; done
rm -f 0_main.build.txt appendix.build.txt   # xr_*.aux stay: latexmk needs them for a build of one PDF
python3 -I main_alone.py
if [ "${1:-}" = "--submission" ]; then pdfunite 0_main.pdf appendix.pdf acl_submission.pdf; echo "wrote acl_submission.pdf"; fi
