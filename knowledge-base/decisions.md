# Owner decisions and the code that holds each one

One row per decision: what was decided, when (California time), the owner's words where they were recorded word for word (otherwise the
record that holds the decision), and the hook or script that refuses anything against it. A decision with no code yet says so.
Hand-written (Sat Dec 5 2026 ~8:40 PM PST, the SwiPO copy of the HospitalBench decisions.md); add a row whenever the owner decides.

**Legend:** 💵 money · 📄 paper text · ✅ checking · 🏗️ build · ⚙️ code that enforces it · ⬜ no code yet

## 💵 Money and compute

| 🧩 Decision | 📅 When | 🗣️ Owner's words or record | ⚙️ Held by |
|---|---|---|---|
| Paid API runs: closed-API models (G11 API arm) get a 300-item cost pilot, then the owner approves each model before a full run | Thu Dec 3 2026; gate picked Sat Dec 5 ~8:25 PM | memory project_acl_owner_decisions_dec3.md; button "Yes, per-model API gate" | ⚙️ [kb_cost_gate.py](kb_cost_gate.py) (PreToolUse Bash hook), approvals in [tables/api_approved.json](tables/api_approved.json) |
| No Claude credits for watching the GPU: a hardcoded watchdog on the box pushes to the phone only on real trouble | Sat Dec 5 2026 ~7:30 PM | "I can NOT afford claude credits being burnt for this ... can you build an HARD CODED watchdog" | ⚙️ [scripts/gpu_box/gpu_watchdog_box.sh](../scripts/gpu_box/gpu_watchdog_box.sh) (tmux on the box) |
| Knowledge-base sync runs from the devbox crontab, never from a Claude session | Sat Dec 5 2026 ~8:25 PM | button "System cron, no Claude" | ⚙️ [kb_cron.sh](kb_cron.sh), [kb_cron.py](kb_cron.py) |
| The GPU box stops after the G17 override test until the G10 and G19 code is ready (about Dec 8) | Sat Dec 5 2026 ~8:20 PM | button "Stop the box until Dec 8" | ⬜ the owner stops the instance (stop, never destroy: the adapters live only on its disk) |
| Spending, keeping or stopping the box, posting, credentials and submitting belong to the owner | standing | session rules | ⬜ asked on buttons each time |

🧒 ELI5: money moves only after the owner says yes; a guard refuses a paid model run that nobody approved.

## 📄 Paper text

| 🧩 Decision | 📅 When | 🗣️ Owner's words or record | ⚙️ Held by |
|---|---|---|---|
| Every number in a draft comes from a generated macro file, never typed | Fri Nov 27 2026 | paper-variants skill | ⚙️ overleaf/v6_AAAI27_workshops/build_all.py (typed-decimal gate), make_numbers.py |
| Every metric has a 95% BCa interval | standing | CLAUDE.md rule 7.4 | ⚙️ .claude/skills/audit-paper-e2e-draft/check_draft.py (interval check per table cell) |
| Every numeric table declares a bold rule; bold = best point estimate | Tue Oct 20 2026 | "that mistake is continuously increasing" | ⚙️ check_draft.py (`% bold:` rule per tabular) |
| No em dashes or machine-written tells in paper prose | 2026-07 | "why is your AUDIT agent unable to catch em dashes?" | ⚙️ check_draft.py (PDF em-dash glyphs FAIL), audit-ai-signatures |
| Workshop drafts aim at acceptance: 4 pages, a question as title, a qualitative Figure 1 | Fri Nov 27 2026 | "keep all decisions with this goal in mind" | ⚙️ build_all.py page gate; ⬜ title and figure by review |
| The paper and its appendix are two PDFs with two links, and the paper says every finding itself, because reviewers do not read the appendix. They are joined into one file only for the ARR upload, which wants the appendix behind the references | Sun Dec 27 2026 | "Let's make HARD RULE, different PDF, different URL for Appendix, assuming paper reviewers will NOT read the Appendix" | ⚙️ [overleaf/v7_ACL_2027/draft/main_alone.py](../overleaf/v7_ACL_2027/draft/main_alone.py), run by build.sh and latexmk |
| No table of the paper holds a dash: a cell is a number, a red n/a that a queued run fills, or the reason in words | Sun Dec 27 2026 | "do we need to extend this list, to ENSURE not even a single blank dash" | ⚙️ [overleaf/v7_ACL_2027/draft/main_alone.py](../overleaf/v7_ACL_2027/draft/main_alone.py) |
| Tone audit after every draft edit | Sun Nov 29 2026 | memory feedback_tone_audit_every_edit.md | ⚙️ research-skills skills/audit-robotic-tone/check_tone.py (run by the session) |
| Bench2Evidence is double-blind: arXiv cited in the third person, anonymous code link from a cleaned branch the owner mirrors | Thu Dec 3 2026 | memory project_acl_owner_decisions_dec3.md | ⚙️ check_draft.py --double-blind; ⬜ the mirror (owner) |
| ECLIPTICA-30K is called "a validated benchmark" only after the dataset gate passes | Wed Dec 2 2026 | [plan_details.md](plan_details.md), dataset gate | ⬜ no code yet |

🧒 ELI5: a paper sentence can only say what a checked number says, and a robot reads every page before anyone else does.

## 🏗️ Build

| 🧩 Decision | 📅 When | 🗣️ Owner's words or record | ⚙️ Held by |
|---|---|---|---|
| One copy of every table, figure and number file; the drafts read only from knowledge-base/ | Sat Dec 5 2026 ~8:25 PM | "create ... all other files in knowledge-base/"; button "Full move now" | ⚙️ research-skills kb_sync.py (profile .claude/skill-profiles/knowledge-base.md), [kb_tracker.py](kb_tracker.py) |
| Submitted drafts are frozen and never rebuilt by a shared edit | Fri Nov 27 2026 | paper-variants skill | ⚙️ build_all.py and kb_sync.py skip folders with a FROZEN file |
| One TRL stack per training method, at the versions that trained the released checkpoints | Thu Nov 26 2026 | CLAUDE.md rule 5 | ⚙️ setup_env_uv.sh --gpu --method grpo or ppo |
| Install with uv only; Python only from a venv | standing | CLAUDE.md rules 5 and 6 | ⚙️ .claude/hooks/enforce-dev-rules.sh |
| Research code fails hard: no swallowed errors | standing | CLAUDE.md rule 16 | ⚙️ .claude/hooks/fail-hard-research.sh |

🧒 ELI5: one drawer, and the papers may only take from it; a submitted paper is sealed.

## ✅ Checking and working style

| 🧩 Decision | 📅 When | 🗣️ Owner's words or record | ⚙️ Held by |
|---|---|---|---|
| A new build counts as done only after the owner checked it | Sat Dec 5 2026 ~8:25 PM | button "Owner-check list" | ⚙️ [.claude/hooks/owner_verify.py](../.claude/hooks/owner_verify.py) (reminder line on every reply, [un_verified_builds.md](un_verified_builds.md)); the edit refusal of the HospitalBench copy is not installed: the owner decides whether to turn it on |
| Questions while the owner is away go out as numbered text with a timer, not buttons | Thu Nov 26 2026 | memory feedback_afk_text_questions.md | ⚙️ ~/.claude/skills/ask-user-question/afk_buttons_gate.py (PreToolUse AskUserQuestion) |
| Commit and push every changed file right away, by name, never secrets, never force-push | Thu Nov 26 2026 | memory feedback_always_push.md | ⬜ session rule (git_push.sh stages the whole tree, so the session checks git status first) |
| Commit messages are plain text (no backticks, $(), $VAR) | 2026-06 | memory feedback_commit_msg_no_shell_chars.md | ⬜ session rule |
| Tables, not lists; one line per reply | Thu Nov 26 and Sun Nov 29 2026 | "why are you giving me LIST when I am asking again and again about TABLE format" | ⬜ session rule |
| Identity fields (e-mails, names, links) the owner typed are confirmed, never searched | Fri Sep 25 2026 | memory feedback_identity_fields_confirm_not_search.md | ⬜ session rule |

🧒 ELI5: the robot builds, the owner checks, and the robot reminds the owner in one line until each check is done.
