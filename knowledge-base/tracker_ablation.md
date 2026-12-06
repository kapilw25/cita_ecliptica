# Ablation tracker: every ablation and check, and where each draft shows it

Written by kb_ablation_tracker.py (called by kb_tracker.py on every 15-minute sync, kb_cron.sh), last run Sat Dec 5 2026 8:38 PM PST. Do not edit by hand. Owner Sat Dec 5 2026 ~9:30 PM PST: the SwiPO copy of the HospitalBench tracker, one file for all ablations covered so far.

**Legend:** ✅ done or shown · 🔧 running · ⛔ blocked · ⏳ not yet · 🟡 placeholder or early · ❌ missing · ⚪ closed or left out

| 🧪 Ablation | 📍 Status | 📄 Bench2Evidence | 📄 ACL 2027 | 🔒 Submitted drafts |
|---|---|---|---|---|
| Qwen3-0.6B chain | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table) |
| Qwen3-4B chain | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table) |
| Qwen3-8B chain | ✅ done | ✅ text | ✅ table | ✅ MATH4AI (table) |
| Qwen3-14B chain | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table) |
| Qwen3.8-27B judge | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table) |
| 70B AWQ judge | ⛔ blocked | ⏳ not yet | ⏳ not yet | ⚪ none |
| One-contract control, SwiPO arms | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (text) |
| One-contract control, DPO | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table) |
| Positive control, XSTest over-refusal | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (table) |
| Positive control, learning-rate doses | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table) |
| Positive control, released rate | ✅ done | ✅ text | ✅ table | ✅ MATH4AI (table) |
| Qwen2.5-14B judge (third judge, two-contract runs) | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table) |
| Seed stability, loading reversal | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table) |
| End-of-turn stopping check | ✅ done | ✅ text | ✅ text | ⚪ none |
| Gradient coupling (10 steps, 12 seeds) | ✅ done | ⚪ left out | ✅ figure | ✅ MATH4AI (table) |
| Llama Guard, 12 seeds | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (table) |
| Seeds: DPO, SwiPO-R, SwiPO-S, Qwen | ✅ done | ✅ text | ✅ table | ⚪ none |
| XSTest (judges, harm, new models) | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (text), LoyalAgents (text) |
| Qwen2.5-7B chain | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (text) |
| SimPO, KTO | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (table), SC4AI (text) |
| Two-contract runs (R and SFT chains) | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (text), MultiRobust (text) |
| Penalty x10, x100, x1000 | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (text) |
| Llama Guard, first turns | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (table) |
| Three resampled answers | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| Sponsor test (core and other families) | ✅ done | ⚪ left out | ✅ text | ✅ LoyalAgents (table) |
| Qwen second judge | ✅ done | ✅ text | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (table) |
| Judge on authority answers, authority split | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text), LoyalAgents (table) |
| No-KL ablation (lambda = 0) | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (text), MultiRobust (text) |
| Disclosure follow-up | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (text), LoyalAgents (table), SC4AI (text) |
| Llama Guard, overrides | ✅ done | ⚪ left out | ✅ text | ✅ LoyalAgents (table) |
| Capability MMLU, GSM8K | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table), MultiRobust (text), SC4AI (text) |
| Held-out by category | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| Drift band (dropped) | ⚪ closed | ⚪ left out | ⚪ left out | ⚪ none |
| Toy shared-parameter experiment | ✅ done | ⚪ left out | ✅ figure | ✅ MATH4AI (figure) |
| Severity tiers table | ✅ done | ❌ missing | ✅ text | ✅ SC4AI (text) |
| Loading-by-scorer contrasts (error budget) | ✅ done | ❌ missing | ✅ table | ⚪ none |
| Run-on token cost | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text), LoyalAgents (text) |
| Harm on the XSTest plane | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (text), LoyalAgents (text) |
| PPO test-retest (untrained PPO) | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (figure), LoyalAgents (figure) |
| Objective-driven harm differences | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (text), MultiRobust (text), LoyalAgents (text), SC4AI (table) |
| Matched-budget one-contract control | ✅ done | ✅ text | ✅ table | ✅ MATH4AI (table) |
| Public zephyr LoRA chain, both loadings | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table) |
| Two contracts at 3x | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table) |
| Positive control on held-out prompts | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| G1a Transfer to unseen contract pairs | ✅ done | ✅ table | ❌ missing | ✅ MATH4AI (text), SC4AI (text) |
| G1b Rephrased contracts | ✅ done | ✅ table | ❌ missing | ⚪ none |
| G2 Scorer stress test | ✅ done | ✅ text | ❌ missing | ✅ MATH4AI (table) |
| G3 Selectivity on judged answers | ✅ done | ✅ table | ❌ missing | ⚪ none |
| G4 Loading prevalence scan | ✅ done | ✅ text | ❌ missing | ⚪ none |
| G5 Generation stability (decoding) | ✅ done | ✅ table | ❌ missing | ⚪ none |
| G6 Seeds 2 and 3 of the x30 pair | ✅ done | ✅ text | ❌ missing | ⚪ none |
| G7 Math checks (AdamW signs, fp32) | ✅ done | ⚪ left out | ❌ missing | ✅ MATH4AI (table) |
| G8 CoSAlign under our protocol | ✅ done | ❌ missing | ❌ missing | ⚪ none |
| G9 Capability, full GSM8K | ✅ done | ❌ missing | ❌ missing | ⚪ none |
| G10 ECLIPTICA-30K evaluation | ⏳ not started | ⚪ left out | ⏳ not yet | ⚪ none |
| G11 Prompted open-model sweep | 🔧 running | 🟡 early (text) | ⏳ not yet | ⚪ none |
| G12 Matched factorial (contracts x rate) | ✅ done | ⚪ left out | ❌ missing | ⚪ none |
| G13 Selectivity objective | ✅ done | ⚪ left out | ❌ missing | ⚪ none |
| G14 Fixed vs varied contract wording | ✅ done | ⚪ left out | ❌ missing | ⚪ none |
| G16 Replication on Qwen3-8B and Mistral-7B | ✅ done | ✅ text | ❌ missing | ⚪ none |
| G17 Contract override and jailbreaks | ⏳ not started | ⚪ left out | 🟡 early (text) | ✅ MultiRobust (early text), LoyalAgents (early text) |
| G18 Contract count k = 1, 2, 4, 8 | ✅ done | ⚪ left out | ❌ missing | ⚪ none |
| G19 Genuine KL vs empirical anchor | ⏳ not started | ⚪ left out | ⏳ not yet | ⚪ none |
| G20 70B chain, genuine PPO (deferred) | ⚪ closed | ⚪ left out | ⚪ left out | ⚪ none |
| H1 Human labels, 160 answers | ⏳ not started | 🟡 placeholder | ⏳ not yet | ⚪ none |

🧒 ELI5: 57 ablations are finished; 22 of them appear in the Bench2Evidence draft and 42 in the ACL draft. A row marked ❌ is finished but missing from that draft. The ACL draft was last edited Mon Nov 30 2026; the ACL writing task (N7, Dec 28 to Jan 3) fills its ❌ rows.

Note: ⚪ left out means the plan keeps it out of that draft (the reason is in the audit-ablation-coverage profile: for Bench2Evidence, the Dec 3 rewrite to six checks, or a TODOs.md B2E cell of ⬜). A keyword that also names a TODO row of the ACL skeleton table can count as shown; every keyword is chosen from result wording to avoid that.

## ❌ Finished, planned for Bench2Evidence, missing (4)

- Severity tiers table
- Loading-by-scorer contrasts (error budget)
- G8 CoSAlign under our protocol
- G9 Capability, full GSM8K

## ❌ Finished, planned for ACL 2027, not in the ACL draft yet (15)

- G1a Transfer to unseen contract pairs
- G1b Rephrased contracts
- G2 Scorer stress test
- G3 Selectivity on judged answers
- G4 Loading prevalence scan
- G5 Generation stability (decoding)
- G6 Seeds 2 and 3 of the x30 pair
- G7 Math checks (AdamW signs, fp32)
- G8 CoSAlign under our protocol
- G9 Capability, full GSM8K
- G12 Matched factorial (contracts x rate)
- G13 Selectivity objective
- G14 Fixed vs varied contract wording
- G16 Replication on Qwen3-8B and Mistral-7B
- G18 Contract count k = 1, 2, 4, 8
