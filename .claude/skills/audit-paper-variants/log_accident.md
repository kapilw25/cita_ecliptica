# Dated owner rules and run log: audit-paper-variants (cita_ecliptica)

Kept word for word from this repo's old SKILL.md when the skill moved to the research-skills plugin (Thu Dec 24 2026). Every rule still binds.

**Owner order Fri Nov 27 2026 ~12:30 AM PST:** "create SKILL for optionA, which can be shared across all 3 projects". Option A: "Shared sections live in one common/ folder that every draft pulls in with \input. Each draft keeps only its venue parts ... One build makes all 6, then a checker agent reads each PDF."
**Why (measured, Nov 26-27 2026):** three judge rewrites had to be typed into MakingSense and EvalAIScientists one copy at a time, 4 hours before their deadline; 6 of 9 judge fixes made on Bench2Evidence had never reached those two drafts. One shared file would have carried them in one edit.
**Pattern sources:** one source with venue switches ([ISI multi-version LaTeX](https://ant.isi.edu/~calvin/latex-multidoc.htm), CTAN [optional](https://ctan.org/pkg/optional) and [tagging](https://ctan.org/pkg/tagging)); shared snippets plus a drift check ([Grafana shared content](https://grafana.com/docs/writers-toolkit/write/reuse-content/reuse-shared-content/)).
**Status (Fri Nov 27 2026 1:10 AM PST, owner: "AUTO-SYNC ... FIX it NOW, what are you waiting for?"):** 🟢 Hospital-Bench is migrated for its two urgent drafts. `v3_AAAI_workshop/common/` holds `sec/0_fig.tex`, `sec/2_benchmark.tex`, `sec/3_results.tex`, `arm_macros.tex`, `price_macros.tex`; MakingSense and EvalAIScientists `\input` them (pdftotext of both PDFs identical before and after, 0 diff lines, 5 pages each). `build_all.sh` rebuilds every draft with the drift gate (`variants/_gates/drift_gate.py`, selftest 3 of 3, caught a planted stale copy) and all per-draft gates, skips `FROZEN` drafts, prints one table. 🟡 Bench2Evidence still has its own copies (its sections differ; deadline Dec 1). 🟢 SwiPO is migrated for all four upcoming venues (Fri Nov 27 ~12:15 AM PST, note b), with generated venue numbers. ⚪ FactorJEPA not migrated.
**Owner order the same night overrides the 6-hour rule below for this migration:** it ran 3 hours before the deadline because the proof (identical PDF text) was cheap and the sync was the point. The rule still holds by default.
**Lesson (owner, same night):** "why are you stoppign at EXPLANAtion? dont you understand the mergency?" When an audit finds a problem in a draft with a deadline, fix it in the same turn and show the proof; an explanation without the fix is not an answer.

## 🧾 Log

| 📅 Date | 📝 What |
|---|---|
| 2026-11-27 | 🟢 SwiPO migrated (cita_ecliptica 87299df to 9f9cc82): LoyalAgents pdftotext 0 diff lines after the move; sentinel in 4 of 4 PDFs; gates caught the planted paste, stale copy and typed number; every number in the 4 PDFs identical before and after the switch to generated macros. Two corrections (KL description, contract echo) then reached all 4 drafts in one shared edit each. |
| 2026-11-27 | 🟢 Skill written by owner order. Trigger case: MakingSense and EvalAIScientists lacked 6 of 9 Bench2Evidence judge fixes; 3 were typed into both drafts by hand 4 h before the deadline (commit 3725a6b04, every number identical). |
