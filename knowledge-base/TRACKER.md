# Knowledge-base tracker: redundant and outdated

Written by kb_tracker.py in the 15-minute sync (owner Thu Dec 3 2026: fail the sync line until each problem is fixed; paper builds still run). Do not edit by hand.

**Legend:** 🔁 redundant · ⏳ outdated · ❌ broken · ⚪ shown only · ✅ none · 🔧 to fix

| 🧩 Check | 🔢 Found | 📍 State |
|---|---|---|
| 🔁 same name, two values | 1 | 🔧 to fix |
| 🔁 same name, same value | 0 | ✅ none |
| 🔁 same bytes | 0 | ✅ none |
| ⏳ source newer | 5 | 🔧 to fix |
| ⏳ picture stale | 7 | 🔧 to fix |
| ❌ missing file | 0 | ✅ none |
| ⚪ unused by open drafts | 19 | ⚪ shown |

🧒 ELI5: 13 things to tidy; each row below says what and where.

## 🔁 same name, two values (1)

| 🔢 Name | 📁 Files | 🔀 Values |
|---|---|---|
| arraystretch | tab_glance_robust, tab_ledger | 0.94 / 1.05 |

🧒 ELI5: one name, two different numbers: the paper shows whichever file loads last.

## ⏳ source newer (5)

| 📄 Table | 📦 Source | 🕒 Source changed |
|---|---|---|
| tab_judge_kappa.tex | outputs/evaluation/n9_audit/n9_audit.json | Mon Dec 14 11:05 PM PST |
| tab_phrase_judge.tex | outputs/evaluation/n9_audit/n9_audit.json | Mon Dec 14 11:05 PM PST |
| tab_transfer_adjusted.tex | outputs/evaluation/contract_gap/refusal_judge_qwen14_contract_pair_safety_vs_permissive_para2.json | Fri Dec 18 7:08 AM PST |
| tab_variants.tex | outputs/evaluation/contract_gap/refusal_judge.json | Wed Dec 16 12:47 AM PST |
| tab_xstest_raw.tex | outputs/evaluation/selectivity_judged/selectivity_judged.json | Wed Dec 16 12:54 AM PST |

🧒 ELI5: the data changed after this table was made, so the table may be old.

## ⏳ picture stale (7)

| 🖼️ PDF | ⏳ Why |
|---|---|
| tab_checks.pdf | older than its inputs |
| tab_checks_robust.pdf | missing |
| tab_judges.pdf | older than its inputs |
| tab_judges_robust.pdf | missing |
| tab_loading.pdf | older than its inputs |
| tab_transfer.pdf | older than its inputs |
| tab_update.pdf | older than its inputs |

🧒 ELI5: the picture of the table is older than the table.

## ⚪ unused by open drafts (19)

| 📄 File |
|---|
| tab_anchor.tex |
| tab_checks_robust.tex |
| tab_dec16_robust.tex |
| tab_generality.tex |
| tab_glance.tex |
| tab_glance_robust.tex |
| tab_h1_robust.tex |
| tab_instruments_robust.tex |
| tab_interventions_robust.tex |
| tab_judges_robust.tex |
| tab_margins.tex |
| tab_posctrl.tex |
| tab_posctrl_acl_robust.tex |
| tab_public_chain.tex |
| tab_robust.tex |
| tab_selectivity.tex |
| tab_settings.tex |
| tab_skeleton.tex |
| tab_ten_jb_robust.tex |

🧒 ELI5: no open paper uses this file; it may be left over.

## 🧪 Ablations

All ablations and where each draft shows them: [tracker_ablation.md](tracker_ablation.md) (ablation tracker: 73 ablations, 66 done, 35 in Bench2Evidence, 64 in ACL, 0 missing from Bench2Evidence, 0 not yet in ACL).
