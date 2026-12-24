# Dated owner rules and run log: audit-judge-pattern (cita_ecliptica)

Kept word for word from this repo's old SKILL.md when the skill moved to the research-skills plugin (Thu Dec 24 2026). Every rule still binds.

**Owner Fri Nov 27 2026 ~1:05 AM PST:** "build 3rd /audit-<skill> for the same: ... the two audit skills can't catch this because neither one reads the judges' feedback ... Neither extracts the pattern the judges repeat: contribution first, 2 or 3 findings, an implication at the end." Same night: "why are you stoppign at EXPLANAtion? dont you understand the mergency? just 3 hours left".
**Why (measured):** the MakingSense and EvalAIScientists abstracts kept a 25-28 number list and a term definition for 2 days, while all 3 judges' top rewrite was the abstract; SwiPO's judges named the same pattern ("Decides whether the reviewer reads a contribution or a lab report", 4/10). `/audit-cvpr-reviewer` scores pages against a fixed checklist and `/audit-like-a-human` checks layout; neither read the judges' files.

**Legend:** ✅ pass · ❌ fail, fixed in the same turn · 📝 decision row with reason · 🔁 rebuild

## 🧹 Part D sweep: every row, not only the top items (owner Fri Nov 27 2026 ~1:25 AM PST)

- **The owner:** "we have hardly 2 hours left and it seems you are NOT following the feedback ... which SKILL will cover this?", then "go".
- **What went wrong:** each judge's step2.md has a Part D tone table (# | page | quoted original | problem | rewrite). Only the top items and phrase-matched rows were applied; the other rows were never walked, so 21 judge-quoted sentences stayed word for word in MakingSense and EvalAIScientists.
- **The rule:** after every judge round, walk EVERY Part D row of EVERY judge. For each row whose quoted original is still in the PDF, apply the rewrite (in `common/` when shared, so all drafts get it), keeping every number and fact, or write a decision row in the draft's TODOs.md with its reason. Done when J6 lists only rows with a decision.
- **Pinned reviewer sentences (review_coverage ledger):** a judge rewrite of a pinned sentence needs the owner's yes; then the new wording goes into `<draft>/ledger_overrides.json` (read by `variants/fit_ledger.py`), so the earlier reviewer's answer stays present and checked.
- **First run (Nov 27, 1:31 AM PST, commit 79e8f531f):** 12 rewrites, 7 pinned rows overridden (L01, L09, L13, L15, L16, L24, L52), every number identical, judge quotes still in the paper 21 to 4 (3 Figure 1 labels kept by owner pick, the AI-use statement). J6 prefix matching ignores punctuation, so a rewrite that keeps the judge's opening words can still be listed (the price sentence was).

## 4️⃣ Where it runs

| Project | How |
|---|---|
| 🏥 Hospital-Bench | 🟢 every draft build runs J1-J5 and fails on it (note a) |
| 🤝 SwiPO | 🟡 run the script by hand on each draft PDF (note b) |
| 🧠 FactorJEPA | 🟡 same as SwiPO (note b) |

- Note a: `variants/build_variant.sh` calls the script; `build_all.sh` in the workshop folder shows the result per draft.
- Note b: `python3 judge_pattern_check.py 0_main.pdf feedback/output/*/by_*/step2.md` from the workshop folder.

## 🧾 Log

| 📅 Date | 📝 What |
|---|---|
| 2026-11-27 | 🟢 Created by owner order. First run: MakingSense FAIL then PASS after the rewrite; EvalAIScientists FAIL then PASS after the rewrite (same night, both pushed); Bench2Evidence FAIL (J2 number list, J4 no implication), due Dec 1. Judges' own rewrites FAIL J2 (22-25 numbers), so J2 is stricter than the judges on number count; their shared ask is the structure. |
