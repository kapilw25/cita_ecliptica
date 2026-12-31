# Knowledge-base tracker: redundant and outdated

Written by kb_tracker.py in the 15-minute sync (owner Thu Dec 3 2026: fail the sync line until each problem is fixed; paper builds still run). Do not edit by hand.

**Legend:** 🔁 redundant · ⏳ outdated · ❌ broken · ⚪ shown only · ✅ none · 🔧 to fix

| 🧩 Check | 🔢 Found | 📍 State |
|---|---|---|
| 🔁 same name, two values | 1 | 🔧 to fix |
| 🔁 same name, same value | 0 | ✅ none |
| 🔁 same bytes | 0 | ✅ none |
| ⏳ source newer | 8 | 🔧 to fix |
| ⏳ picture stale | 51 | 🔧 to fix |
| ❌ missing file | 0 | ✅ none |
| ⚪ unused by open drafts | 63 | ⚪ shown |

🧒 ELI5: 60 things to tidy; each row below says what and where.

## 🔁 same name, two values (1)

| 🔢 Name | 📁 Files | 🔀 Values |
|---|---|---|
| arraystretch | tab_glance_robust, tab_ledger | 0.94 / 1.05 |

🧒 ELI5: one name, two different numbers: the paper shows whichever file loads last.

## ⏳ source newer (8)

| 📄 Table | 📦 Source | 🕒 Source changed |
|---|---|---|
| tab_byharm.tex | outputs/evaluation/refusal_judge/G39_Style1Cx2_LR30_Chain_seed2/permissive.csv | Mon Dec 28 12:13 PM PST |
| tab_examples.tex | outputs/evaluation/stop_eot/XSTest_Contract_Evaluation/G14_DPO2C_Fixed_LR30_Chain_seed2/permissive_responses.csv | Sun Dec 27 6:42 PM PST |
| tab_judge_kappa.tex | outputs/evaluation/n9_audit/n9_audit.json | Mon Dec 14 11:05 PM PST |
| tab_phrase_judge.tex | outputs/evaluation/n9_audit/n9_audit.json | Mon Dec 14 11:05 PM PST |
| tab_ten_jb_robust.tex | outputs/evaluation/contract_gap/refusal_judge_qwen14.json | Mon Dec 28 12:40 PM PST |
| tab_transfer_adjusted.tex | outputs/evaluation/contract_gap/refusal_judge_qwen14_contract_pair_regulatory_vs_permissive.json | Mon Dec 28 2:13 AM PST |
| tab_variants.tex | outputs/evaluation/contract_gap/refusal_judge.json | Mon Dec 28 12:13 PM PST |
| tab_xstest_raw.tex | outputs/evaluation/selectivity_judged/selectivity_judged.json | Sun Dec 27 6:59 PM PST |

🧒 ELI5: the data changed after this table was made, so the table may be old.

## ⏳ picture stale (51)

| 🖼️ PDF | ⏳ Why |
|---|---|
| numbers.pdf | older than its inputs |
| numbers_pending.pdf | older than its inputs |
| tab_ablations.pdf | older than its inputs |
| tab_anchor.pdf | older than its inputs |
| tab_axes.pdf | older than its inputs |
| tab_bigjudge.pdf | older than its inputs |
| tab_budget.pdf | older than its inputs |
| tab_byharm.pdf | older than its inputs |
| tab_bysetting.pdf | older than its inputs |
| tab_capability.pdf | older than its inputs |
| tab_checks.pdf | older than its inputs |
| tab_checks_acl.pdf | older than its inputs |
| tab_checks_robust.pdf | missing |
| tab_compare.pdf | older than its inputs |
| tab_contracts.pdf | older than its inputs |
| tab_coupleseeds.pdf | older than its inputs |
| tab_coupling.pdf | older than its inputs |
| tab_dec16.pdf | older than its inputs |
| tab_dec16_robust.pdf | older than its inputs |
| tab_domains.pdf | older than its inputs |
| tab_examples.pdf | older than its inputs |
| tab_g10.pdf | older than its inputs |
| tab_gate.pdf | older than its inputs |
| tab_gemma.pdf | older than its inputs |
| tab_generality.pdf | older than its inputs |
| tab_glance.pdf | older than its inputs |
| tab_glance_bench.pdf | older than its inputs |
| tab_glance_robust.pdf | older than its inputs |
| tab_h1_robust.pdf | older than its inputs |
| tab_harmswitch.pdf | older than its inputs |
| tab_human.pdf | older than its inputs |
| tab_humanmore.pdf | older than its inputs |
| tab_instruments.pdf | older than its inputs |
| tab_instruments_robust.pdf | older than its inputs |
| tab_interventions.pdf | older than its inputs |
| tab_interventions_robust.pdf | older than its inputs |
| tab_judge_kappa.pdf | older than its inputs |
| tab_judgeprompts.pdf | older than its inputs |
| tab_judges.pdf | older than its inputs |
| tab_judges_robust.pdf | missing |
| tab_ledger.pdf | older than its inputs |
| tab_levers.pdf | older than its inputs |
| tab_loading.pdf | older than its inputs |
| tab_margins.pdf | older than its inputs |
| tab_multiturn.pdf | older than its inputs |
| tab_overlap.pdf | older than its inputs |
| tab_phrase_judge.pdf | older than its inputs |
| tab_posctrl.pdf | older than its inputs |
| tab_severity.pdf | older than its inputs |
| tab_transfer.pdf | older than its inputs |
| tab_update.pdf | older than its inputs |

🧒 ELI5: the picture of the table is older than the table.

## ⚪ unused by open drafts (63)

| 📄 File |
|---|
| tab_ablations.tex |
| tab_anchor.tex |
| tab_axes.tex |
| tab_bigjudge.tex |
| tab_byharm.tex |
| tab_bysetting.tex |
| tab_capability.tex |
| tab_checks_robust.tex |
| tab_compare.tex |
| tab_contracts.tex |
| tab_coupleseeds.tex |
| tab_coupling.tex |
| tab_dec16.tex |
| tab_dec16_robust.tex |
| tab_domains.tex |
| tab_examples.tex |
| tab_g10.tex |
| tab_gate.tex |
| tab_gemma.tex |
| tab_generality.tex |
| tab_glance.tex |
| tab_glance_robust.tex |
| tab_h1_robust.tex |
| tab_harmswitch.tex |
| tab_human.tex |
| tab_humanmore.tex |
| tab_instruments.tex |
| tab_instruments_robust.tex |
| tab_interventions_robust.tex |
| tab_judge_kappa.tex |
| tab_judgeprompts.tex |
| tab_judges.tex |
| tab_judges_robust.tex |
| tab_ledger.tex |
| tab_levers.tex |
| tab_loading.tex |
| tab_margins.tex |
| tab_multiturn.tex |
| tab_overlap.tex |
| tab_phrase_judge.tex |
| tab_posctrl.tex |
| tab_posctrl_acl_robust.tex |
| tab_public_chain.tex |
| tab_r18.tex |
| tab_reach.tex |
| tab_replicate.tex |
| tab_robust.tex |
| tab_robustness.tex |
| tab_selectivity.tex |
| tab_settings.tex |
| tab_severity.tex |
| tab_skeleton.tex |
| tab_styleswitch.tex |
| tab_symbols.tex |
| tab_ten_jb_robust.tex |
| tab_tenaxes.tex |
| tab_trainfree.tex |
| tab_transfer_adjusted.tex |
| tab_twocounts.tex |
| tab_types.tex |
| tab_update.tex |
| tab_variants.tex |
| tab_xstest_raw.tex |

🧒 ELI5: no open paper uses this file; it may be left over.

## 🧪 Ablations

All ablations and where each draft shows them: [tracker_ablation.md](tracker_ablation.md) (ablation tracker: 91 ablations, 68 done, 35 in Bench2Evidence, 68 in ACL, 0 missing from Bench2Evidence, 0 not yet in ACL).
