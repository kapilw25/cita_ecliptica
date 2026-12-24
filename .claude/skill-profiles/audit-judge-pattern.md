# Profile: audit-judge-pattern (cita_ecliptica, SwiPO)

Read by the research-skills plugin's /audit-judge-pattern (the script reads the ```json block, the table is for people).

| Key | Holds |
|---|---|
| work_names | the names that count as presenting the work |
| judge_files | where the judges' answers are, per draft |
| run_from | the folder the command runs in |
| decision_rows | where a kept sentence gets its reason |

Pass the `.tex`, not the PDF: Figure 1's labels come before the abstract in the PDF text, so the PDF form reads the wrong words as the
abstract. J6 still reads the PDF next to it. The command, from `overleaf/v6_AAAI27_workshops/`:

`python3 -I <skill folder>/judge_pattern_check.py <venue>/0_main.tex feedback/output/<venue>/by_*.md feedback/output/<venue>/by_*/*.md`

ELI5: the names of our paper, and where the judges' letters are kept.

```json
{
 "work_names": ["SwiPO", "ECLIPTICA"],
 "judge_files": "overleaf/v6_AAAI27_workshops/feedback/output/<venue>/by_*.md and by_*/*.md",
 "run_from": "overleaf/v6_AAAI27_workshops",
 "decision_rows": "overleaf/official_review/TODOs.md"
}
```
