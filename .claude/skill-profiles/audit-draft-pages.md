# 📄 audit-draft-pages: the ACL 2027 paper

- 🎯 Open draft: ACL 2027 only
- 🔒 The four workshop drafts are frozen
- 📎 The appendix has its own profile: [appendix profile](audit-draft-pages_appendix.md)
- ▶️ Run both, the appendix with `--profile`

```json
{"drafts": [
   {"name": "ACL paper", "pdf": "overleaf/v7_ACL_2027/draft/0_main.pdf",
    "tex": "overleaf/v7_ACL_2027/draft/0_main.tex",
    "build": "bash overleaf/v7_ACL_2027/draft/build.sh"}],
 "min_page_fill": 0.55,
 "caption_words": 6,
 "caption_allow_differ": [],
 "required_captions": ["Positive control", "Scorer, selectivity and decoding checks"],
 "gates": [
   {"name": "e2e draft audit (8 pages, anonymous)", "cmd": "venv_CITA/bin/python3 .claude/skills/audit-paper-e2e-draft/check_draft.py {tex} --max-pages 8 --double-blind"},
   {"name": "paper stands alone", "cmd": "cd overleaf/v7_ACL_2027/draft && python3 -I main_alone.py"}],
 "coverage": true,
 "tone": true}
```
