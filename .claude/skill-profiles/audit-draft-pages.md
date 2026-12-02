# audit-draft-pages profile: SwiPO AAAI-27 workshop drafts (cita_ecliptica)

Open drafts only (LoyalAgents v4 and MultiRobust v5 are submitted and FROZEN). `build_all.py` regenerates the numbers, builds every
unfrozen draft and runs the project's page, drift, number and audit gates, so it is the build of the first draft only. The second
draft's PDF is built by that same command. Gate: the end-to-end draft audit per draft (4-page limit).

Allowed caption differences (checked Wed Dec 2 2026): MATH4AI cites its appendix tables as "Appendix Table N" (robustness, loadings);
Bench2Evidence's scorer table adds the contract-repetition shares (its call is about scorer validity); "which is why we claim" is a
Limitations line that starts with "Table 10)," and is not a caption.

```json
{"drafts": [
   {"name": "Bench2Evidence", "pdf": "Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page/0_main.pdf",
    "tex": "Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page/0_main.tex",
    "build": "cd Overleaf_draft/v6_AAAI27_workshops && ../../venv_CITA/bin/python3 build_all.py"},
   {"name": "MATH4AI", "pdf": "Overleaf_draft/v6_AAAI27_workshops/v7_MATH4AI_4page/0_main.pdf",
    "tex": "Overleaf_draft/v6_AAAI27_workshops/v7_MATH4AI_4page/0_main.tex"}],
 "min_page_fill": 0.55,
 "caption_words": 6,
 "caption_allow_differ": ["^robustne ssofthem", "^twoloadi ngsofthe", "^onerefus algapsco", "^whichisw hyweclai"],
 "required_captions": [],
 "gates": [{"name": "e2e draft audit (4 pages)", "cmd": "venv_CITA/bin/python3 .claude/skills/audit-paper-e2e-draft/check_draft.py {tex} --max-pages 4"}],
 "coverage": false,
 "tone": true}
```
