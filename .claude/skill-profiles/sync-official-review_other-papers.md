# Profile: sync-official-review, second list (reviews of other people's papers)

Added Thu Dec 24 2026 (owner: "convert other_papers/lessons.md to other_papers/TODOs.md"). Same script and same format as the
[main profile](sync-official-review.md); only the rows differ. [todo_status.py](../../overleaf/official_review/todo_status.py) runs both.

| 🔑 Key | 🧾 Value |
|---|---|
| 📋 file | 🔹 [TODOs from other papers](../../overleaf/official_review/other_papers/TODOs.md) |
| 🔢 rows | 🔹 L1 and up; task ids G, H, N, R from the Open tasks table and legacy |
| 🙋 reviewer dot | 🔹 would our draft satisfy what those reviewers asked of those papers |

ELI5: other papers got these complaints; the dots say whether ours still deserves them.

```json
{
 "review_dirs": ["overleaf/official_review"],
 "stem_strip": "^(AAAI_2027_Workshop_|AAAI_2027_Bridge_)",
 "raw_backup_dir": "/root/backups/official_review_raw",
 "todo": {
  "file": "overleaf/official_review/other_papers/TODOs.md",
  "sources": ["overleaf/legacy/TODOs.md", "overleaf/legacy/TODOs_done.md", "overleaf/official_review/TODOs.md"],
  "row_id": "L\\d+",
  "task_id": "[GHNR]\\d+[a-z]?",
  "cover": {"L2": "part", "L3": "part", "L5": "part", "L8": "part", "L20": "part"},
  "labels": {
   "L1": "claim wider than the evidence",
   "L2": "no rule for the test set",
   "L3": "no advice to act on",
   "L4": "judge weakly checked by people",
   "L5": "little is new",
   "L6": "hard to read",
   "L7": "score too coarse",
   "L8": "one turn only",
   "L9": "nobody argues back",
   "L10": "no switch without training",
   "L11": "only averages",
   "L12": "prompts not printed",
   "L13": "one kind of instruction",
   "L14": "other causes possible",
   "L15": "never from a chat model",
   "L16": "one seed in places",
   "L17": "same model writes and grades",
   "L18": "judge question never reworded",
   "L19": "found errors not listed",
   "L20": "LoRA only, one refusal wording"
  },
  "sections": {
   "Claims and novelty": {"slug": "claims", "question": "Do we say only what we showed, and is it new?", "toy": "board",
    "args": {"lines": ["title: Cannot", "proof: separate parameters only", "SwiPO-R: +0.055 anyway"]}},
   "Benchmark and scoring": {"slug": "benchmark", "question": "Who chose the test questions, and who checks the judge?", "toy": "grid",
    "args": {"notes": ["100 types: chosen how?", "400 rated answers"]}},
   "Scope": {"slug": "scope", "question": "Does the switch survive a longer chat?", "toy": "race",
    "args": {"labels": ["turn 1", "turn 4", "turn 7", "turn 10"], "caption": "the same request, later in the chat"}},
   "Use and readability": {"slug": "use", "question": "Can a reader follow the paper and act on it?", "toy": "page",
    "args": {"note": "advice in the body, no empty cells"}}
  },
  "skip_marker": "🚫",
  "pictures_dir": "visuals/TODOs",
  "resources": {
   "header": "🧰 Needs",
   "kinds": {"gpu": "🖥️ GPU", "raters": "👥 raters", "cpu": "✍️ CPU", "api": "💵 API", "owner": "👤 owner", "done": "✅ done", "untracked": "❔ untracked", "dropped": "⚪ dropped"},
   "sections": {"Human rating": "raters", "Non-GPU tasks": "cpu", "CPU tasks": "cpu", "GPU tasks": "gpu"},
   "markers": {"👥": "raters", "✍️": "cpu", "🖥️": "gpu", "💵": "api", "👤": "owner"}
  }
 },
 "decision_targets": [],
 "notes": "Public OpenReview pages of other papers; no decision of ours is recorded here."
}
```
