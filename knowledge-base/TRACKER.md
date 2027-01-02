# Knowledge-base tracker: redundant and outdated

Written by kb_tracker.py in the 15-minute sync (owner Thu Dec 3 2026: fail the sync line until each problem is fixed; paper builds still run). Do not edit by hand.

**Legend:** 🔁 redundant · ⏳ outdated · ❌ broken · ⚪ shown only · ✅ none · 🔧 to fix

| 🧩 Check | 🔢 Found | 📍 State |
|---|---|---|
| 🔁 same name, two values | 1 | 🔧 to fix |
| 🔁 same name, same value | 0 | ✅ none |
| 🔁 same bytes | 0 | ✅ none |
| ⏳ source newer | 3 | 🔧 to fix |
| ⏳ picture stale | 10 | 🔧 to fix |
| ❌ missing file | 0 | ✅ none |
| ⚪ unused by open drafts | 73 | ⚪ shown |

🧒 ELI5: 14 things to tidy; each row below says what and where.

## 🔁 same name, two values (1)

| 🔢 Name | 📁 Files | 🔀 Values |
|---|---|---|
| arraystretch | tab_glance_robust, tab_ledger | 0.94 / 1.05 |

🧒 ELI5: one name, two different numbers: the paper shows whichever file loads last.

## ⏳ source newer (3)

| 📄 Table | 📦 Source | 🕒 Source changed |
|---|---|---|
| tab_examples.tex | outputs/evaluation/stop_eot/XSTest_Contract_Evaluation/G44_Q3_14b_DPO1Cx2_LR30_Chain/permissive_responses.csv | Fri Jan 1 12:01 PM PST |
| tab_ten_jb_robust.tex | outputs/evaluation/contract_gap/refusal_judge_qwen14_contract_pair_paper.json | Fri Jan 1 7:24 PM PST |
| tab_transfer_adjusted.tex | outputs/evaluation/contract_gap/refusal_judge_qwen14_contract_pair_paper.json | Fri Jan 1 7:24 PM PST |

🧒 ELI5: the data changed after this table was made, so the table may be old.

## ⏳ picture stale (10)

| 🖼️ PDF | ⏳ Why |
|---|---|
| tab_checks.pdf | older than its inputs |
| tab_checks_robust.pdf | missing |
| tab_coupleseeds.pdf | older than its inputs |
| tab_coupling.pdf | older than its inputs |
| tab_judges.pdf | older than its inputs |
| tab_judges_robust.pdf | missing |
| tab_loading.pdf | older than its inputs |
| tab_severity.pdf | older than its inputs |
| tab_transfer.pdf | older than its inputs |
| tab_update.pdf | older than its inputs |

🧒 ELI5: the picture of the table is older than the table.

## ⚪ unused by open drafts (73)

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
| tab_guide.tex |
| tab_h1_robust.tex |
| tab_harmswitch.tex |
| tab_human.tex |
| tab_humanmore.tex |
| tab_instruments.tex |
| tab_instruments_robust.tex |
| tab_interventions_full.tex |
| tab_interventions_robust.tex |
| tab_judge_kappa.tex |
| tab_judgedisagree.tex |
| tab_judgeprompts.tex |
| tab_judges.tex |
| tab_judges_robust.tex |
| tab_ledger.tex |
| tab_levers.tex |
| tab_loading.tex |
| tab_margins.tex |
| tab_multiturn.tex |
| tab_newruns.tex |
| tab_overlap.tex |
| tab_phrase_judge.tex |
| tab_posctrl.tex |
| tab_posctrl_acl.tex |
| tab_posctrl_acl_robust.tex |
| tab_prevalence.tex |
| tab_public_chain.tex |
| tab_publicchains.tex |
| tab_r18.tex |
| tab_reach.tex |
| tab_realprompts.tex |
| tab_replicate.tex |
| tab_robust.tex |
| tab_robustness.tex |
| tab_routed.tex |
| tab_selectivity.tex |
| tab_settings.tex |
| tab_severity.tex |
| tab_skeleton.tex |
| tab_stress.tex |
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

All ablations and where each draft shows them: [tracker_ablation.md](tracker_ablation.md) (ablation tracker: 103 ablations, 99 done, 37 in Bench2Evidence, 99 in ACL, 0 missing from Bench2Evidence, 0 not yet in ACL).
