# 📄 Official reviews: how a new one is added

| 🧩 Step | ✅ Rule |
|---|---|
| 📥 Paste | Paste the OpenReview page or e-mail as one .md per venue; keep the submitted PDF beside it (names below) |
| 🔍 PDF check | `pdftotext -l 1` shows the submitted title; no two PDFs here share an md5 |
| ✂️ Remove | Site menus, author names and affiliations, the logged-in user, any e-mail ([removed]) |
| 🗂️ Format | Headings, sub-headings, bullets and emojis only; every review word kept |
| ➗ Math | `[math lost in copy]` where the paste dropped a symbol |
| 🧪 Word check | the word check script (below): removed runs are only menus, names, e-mails |
| 📝 TODOs | One row per issue in the [review TODOs](../TODOs_official_review.md), repeats merged: issue, the reviewer's fix, the fix under the new direction |
| 🏁 Venue | Record the decision and a link to the review in the venue table |
| 🖼️ Visuals | One ELI5 card under every reviewer point (strength, weakness, suggestion, decision, scores): add its row to [cards.json](visuals/cards.json), then run the [card script](visuals/make_visuals.py) |

Names: `<venue>.md` and `<venue>_submitted_frozen.pdf`. Word check: `python3 -I overleaf/official_review/check_review_words.py <raw paste> <formatted .md>`. TODOs: [TODOs_official_review.md](../TODOs_official_review.md) (one row per issue, repeats merged: the reviewer's fix and ours; changes only with a new review). Cards: `venv_CITA/bin/python overleaf/official_review/visuals/make_visuals.py` (renders visuals/<paper>/NN_<kind>.png, inserts each image under its point, and refuses if any review word changes).

🧒 ELI5: copy the reviews, tidy them without changing a word, then give every complaint its own to-do line.

Owner picks Sat Dec 12 2026 ~10:10 PM PST (LoyalAgents, MATH4AI and Cog2Soc reviews): mark math gaps, commit and push like the
earlier reviews, one TODO row per critique. Found that day: the LoyalAgents PDF was a copy of the Cog2Soc PDF (same md5), hence
the PDF check.

Owner picks Sat Dec 12 2026 ~11:30 PM PST (ELI5 cards): toy pictures where a metaphor fits, 'what we did vs what they want' boxes where the point is a list; reviewer points only (not the submission fields, the ACL checklist or our own rebuttal).

Owner pick Sat Dec 12 2026 ~11:55 PM PST (ACL ARR): the copy holds the reviewers' and chair's words only; our three rebuttal comments were cut (the earlier copy with them is in [archieve/](archieve/ACL_ARR_2026_March.md)). Raw pastes, which carry names, stay off the repo.
