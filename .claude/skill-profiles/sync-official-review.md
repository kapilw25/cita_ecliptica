# Profile: sync-official-review (cita_ecliptica, SwiPO)

Added Mon Dec 14 2026 with the research-skills skill /sync-official-review (owner picks that day: name "sync-official-review", a hook
notices a raw review and the session runs the skill, new critiques also get R rows in the living TODOs). The review copies, cards.json
and the review TODO file live in overleaf/official_review/; the living TODOs and their status column in the Open tasks table of
overleaf/official_review/TODOs.md (older finished ids: overleaf/legacy/, moved there Thu Dec 24 2026).

| 🔑 Key | 🧾 Value |
|---|---|
| 📁 review dir | 🔹 [review folder](../../overleaf/official_review/) |
| 🖼️ card stems | 🔹 file name without the AAAI-27 workshop or bridge prefix |
| 📋 review TODOs | 🔹 rows O1 and up; task ids G, H, N, R from the Open tasks table and legacy |

ELI5: where the reviews are, and where the to-do dots get their colors.

```json
{
 "review_dirs": [
  "overleaf/official_review"
 ],
 "stem_strip": "^(AAAI_2027_Workshop_|AAAI_2027_Bridge_)",
 "raw_backup_dir": "/root/backups/official_review_raw",
 "todo": {
  "file": "overleaf/official_review/TODOs.md",
  "sources": ["overleaf/legacy/TODOs.md", "overleaf/legacy/TODOs_done.md", "overleaf/official_review/TODOs.md"],
  "row_id": "O\\d+",
  "task_id": "[GHNR]\\d+[a-z]?",
  "cover": {
   "O1": "part",
   "O2": "none",
   "O3": "part",
   "O4": "part",
   "O5": "part",
   "O6": "part",
   "O9": "none",
   "O11": "none",
   "O24": "part",
   "O31": "none",
   "O32": "none",
   "O33": "none",
   "O34": "part",
   "O38": "part",
   "O43": "part",
   "O44": "part"
  },
  "labels": {
   "O1": "one model at one size",
   "O2": "English, single turn, no tools",
   "O3": "only 10 instruction types",
   "O4": "prompts from one source",
   "O5": "interference across many rules",
   "O6": "missing baselines",
   "O7": "more than DPO plus a prompt?",
   "O8": "switch not separated from training",
   "O9": "KL anchor not shown to be needed",
   "O10": "objective may be unbounded",
   "O11": "theory thin for a math venue",
   "O12": "gradient direction vs AdamW step",
   "O13": "seeds repeat one try",
   "O14": "method names misread",
   "O15": "control refuses safe requests",
   "O16": "shortcut: query ignored?",
   "O17": "two contracts vs opposite labels",
   "O18": "one rule, maybe ignored",
   "O19": "learning-rate effect SwiPO only?",
   "O20": "helpful vs safe trade-off",
   "O21": "no jailbreak test",
   "O22": "judges disagree, no human check",
   "O23": "single seed, no variance",
   "O24": "capability cost unknown",
   "O25": "type bias from source queries",
   "O26": "hard to reproduce, cost unknown",
   "O27": "proofreading and references",
   "O28": "squeezed spacing",
   "O29": "geometry terms and captions",
   "O30": "DPO ignores the instruction",
   "O31": "sponsor rule mixes two jobs",
   "O32": "'against the user' never tested",
   "O33": "safeguards never tested",
   "O34": "social choice not tied to experiments",
   "O35": "checks already exist (CoSA, XSTest)",
   "O36": "request swap only on the judge's input",
   "O37": "gap does not score the right action",
   "O38": "refusal is the only safety measure",
   "O39": "SwiPO-R parent gap missing",
   "O40": "earlier evaluation never named",
   "O41": "numbers shift across tables",
   "O42": "PPO zero-update wording",
   "O43": "is the loading problem common?",
   "O44": "no pass marks for deployment"
  },
  "sections": {
   "Scope and generality": {
    "slug": "scope",
    "question": "Does it still work beyond one model, one language, one source?",
    "toy": "roads",
    "args": {
     "labels": [
      "other models",
      "other languages",
      "other domains"
     ]
    }
   },
   "Baselines and novelty": {
    "slug": "baselines",
    "question": "Is it more than DPO plus a prompt, and how do other methods do?",
    "toy": "race",
    "args": {
     "labels": [
      "SwiPO",
      "DPO",
      "SimPO",
      "KTO",
      "CoSAlign",
      "prompted"
     ],
     "caption": "all methods under one protocol"
    }
   },
   "Theory": {
    "slug": "theory",
    "question": "Is the math well defined, and does it match how we train?",
    "toy": "board",
    "args": {
     "lines": [
      "ρ̄ = ?",
      "bounded below?",
      "∇L  vs  AdamW step"
     ]
    }
   },
   "Is the switch real and selective?": {
    "slug": "switch",
    "question": "Does the switch really work, and refuse only harmful requests?",
    "toy": "doors",
    "args": {
     "items": [
      [
       "harmful request",
       true
      ],
      [
       "safe request",
       false
      ]
     ]
    }
   },
   "Benchmark": {
    "slug": "benchmark",
    "question": "Is the test set fair, and can others rerun it?",
    "toy": "grid",
    "args": {
     "notes": [
      "balanced across query kinds",
      "repo: configs, seeds"
     ]
    }
   },
   "Provenance and deployment evidence": {
    "slug": "provenance",
    "question": "Can each number be traced, and when is a switch good enough?",
    "toy": "receipt",
    "args": {
     "lines": [
      "checkpoint: ?",
      "generation run: ?",
      "prompt set: ?",
      "parent model: ?"
     ],
     "stamp": "pass mark?",
     "note": "every number with its source"
    }
   },
   "Presentation": {
    "slug": "presentation",
    "question": "Is the paper easy to read and free of slips?",
    "toy": "page",
    "args": {
     "note": "references, spacing, captions, terms"
    }
   },
   "Workshop framings not in the ACL paper": {
    "slug": "workshop",
    "question": "Which workshop ideas stay out of the ACL paper?",
    "toy": "box",
    "args": {
     "title": "not in ACL",
     "chips": [
      "sponsor",
      "levers",
      "safeguards",
      "social choice"
     ]
    }
   }
  },
  "skip_marker": "🚫",
  "pictures_dir": "visuals/TODOs",
  "resources": {
   "header": "🧰 Needs",
   "kinds": {"gpu": "🖥️ GPU", "raters": "👥 raters", "cpu": "✍️ CPU", "api": "💵 API", "owner": "👤 owner", "done": "✅ done", "untracked": "❔ untracked", "dropped": "⚪ dropped"},
   "sections": {"Human rating": "raters", "Non-GPU tasks": "cpu", "GPU tasks": "gpu"},
   "markers": {"👥": "raters", "✍️": "cpu", "🖥️": "gpu", "💵": "api", "👤": "owner"}
  }
 },
 "decision_targets": [
  "overleaf/prompt.md (Submitted papers table, Decision column)",
  "overleaf/v6_AAAI27_workshops/venues.md (status row)",
  "Workshop Deadlines page https://claude.ai/artifact/FemMusSPv4xxXJBTWGcw6b (edit_version; outside guests: the first call is refused, send it again unchanged)",
  "overleaf/official_review/TODOs.md (Open tasks table; new rows for critiques no task answers)"
 ],
 "notes": "Bench2Evidence is double-blind. Raw pastes carry names: back them up to raw_backup_dir, never commit them. Frozen drafts are never rebuilt."
}
```
