# knowledge-base: the only copy of every SwiPO figure, table and number

Owner Sat Dec 5 2026 ~8:25 PM PST: "similar to dataset-bench-lab/papers/p03-spatial-agent-bench/knowledge-base/tracker_ablation.md and all
other files in knowledge-base/ create cita_ecliptica/knowledge-base/tracker_ablation.md and all other files in knowledge-base/"; buttons:
"Full move now", "System cron, no Claude", "Yes, per-model API gate", "Owner-check list", "plan_details.md (trim TODOs)".

**Legend:** 📁 folder · 📄 file · 📝 open draft · 🔒 frozen (submitted) · 🔗 old name, now a link here · ⚙️ script

| 📁 Part | 🧩 Holds | 📝 Read by |
|---|---|---|
| 📁 figures/ | figure files (PDF) and their LaTeX wrappers (fig_*.tex) | 📝 Bench2Evidence, ACL 2027 |
| 📁 tables/ | numbers.tex, table bodies (tab_*.tex), a PDF picture of each, api_approved.json | 📝 Bench2Evidence, ACL 2027 |
| 📄 manifest.json | every item with its sha256 | the 15-minute sync |

🧒 ELI5: one drawer holds every picture and table; the papers may only take from that drawer.

## The lists (generated; do not edit by hand)

| 📄 File | 🧩 Says | ⚙️ Written by |
|---|---|---|
| [tracker_ablation.md](tracker_ablation.md) | every ablation, its status, and how each draft shows it | kb_ablation_tracker.py |
| [TRACKER.md](TRACKER.md) | what is stored twice or fell behind | kb_tracker.py |
| [INDEX.md](INDEX.md) | every file, one link each, and which draft reads it | kb_lists.py |
| [HOOKS.md](HOOKS.md) | every hook that can refuse work | kb_lists.py |
| [PROOF.md](PROOF.md) | byte-for-byte search for second copies (repo and Claude's memory) | kb_lists.py |
| [un_verified_builds.md](un_verified_builds.md) | builds waiting for the owner's check | .claude/hooks/owner_verify.py |

Hand-written: [decisions.md](decisions.md) (owner decisions and the code that holds each one) and [plan_details.md](plan_details.md) (the
plan text cut from overleaf/legacy/TODOs.md, plus TODOs.md as it was before the cut).

## Who reads what

| 📝 Reader | 🧩 Takes | 🔗 How |
|---|---|---|
| 📝 Bench2Evidence (v6_Bench2Evidence_4page) | tables/, figures/ | 🔗 `common/numbers.tex`, `common/tab_*.tex`, `common/fig_*.tex`, `common/figs` are links here |
| 📝 ACL 2027 (v7_ACL_2027/draft) | tables/, figures/ | 🔗 the same `common/` links, and its own `tab_*.tex` are links here |
| 🔒 MATH4AI, MultiRobust, LoyalAgents, SC4AI | their submitted PDFs | never rebuilt (FROZEN) |
| ⚙️ plot scripts | figures/ | 🔗 their paper PDFs under `outputs/evaluation/*/figures/` are links here, so a redraw lands here |

🧒 ELI5: each paper reaches into the same drawer, never into its own box.

## The rules, checked every 15 minutes

| ✅ Check | ❌ Fails when |
|---|---|
| 🔄 up to date | an update command fails |
| 🔗 one copy | an old name stopped being a link, or a same-name file sits outside the folder |
| 📝 drafts | a draft read a figure, table or number file from outside, or its PDF is older than an item it read |
| 🔁 tracker | a number name is defined twice, two files are identical, or a table is older than its data |

🧒 ELI5: a guard opens every paper every 15 minutes and checks that each picture came from the drawer.

- The sync: `knowledge-base/kb_cron.sh` from the devbox crontab (`7,22,37,52 * * * *`, flock), log in `logs/kb_cron.log`. It runs the update
  commands of `.claude/skill-profiles/knowledge-base.md`, the shared check (`research-skills` skill `knowledge-base`, `kb_sync.py
  --check-only`), the trackers, then commits and pushes only the generated knowledge-base files when they changed. No Claude session runs it.
- A full run with draft rebuilds, from a session: `python3 -I <research-skills>/skills/knowledge-base/kb_sync.py` (rebuilds a draft whose
  items changed).
- Proof of the move (Sat Dec 5 2026): Bench2Evidence and ACL rebuilt from scratch before and after, 0 changed text lines in both PDFs,
  pages unchanged (4 and 10).
- Paid API runs: `kb_cost_gate.py` (PreToolUse Bash hook) refuses a closed-API model run unless it is the 300-item pilot or the owner
  approved that model in `tables/api_approved.json` (owner Thu Dec 3 2026).
