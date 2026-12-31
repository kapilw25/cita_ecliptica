# 📎 audit-draft-pages: the ACL 2027 appendix

- 🎯 Pages and captions only
- 📄 Tone, coverage and page limit belong to the paper

```json
{"drafts": [
   {"name": "ACL appendix", "pdf": "overleaf/v7_ACL_2027/draft/appendix.pdf"}],
 "min_page_fill": 0.55,
 "caption_words": 6,
 "caption_allow_differ": [],
 "required_captions": [],
 "gates": [{"name": "no undefined references", "cmd": "! grep -n 'undefined' overleaf/v7_ACL_2027/draft/appendix.log"},
           {"name": "no names or red marks", "cmd": "! pdftotext {pdf} - | grep -n -i 'kapil\\|wanaskar\\|TODO'"}],
 "coverage": false,
 "tone": false}
```
