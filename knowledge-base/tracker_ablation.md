# Ablation tracker: every ablation and check, and where each draft shows it

Written by kb_ablation_tracker.py (called by kb_tracker.py on every 15-minute sync, kb_cron.sh), last run Fri Jan 1 2027 12:08 PM PST. Do not edit by hand. Owner Sat Dec 5 2026 ~8:25 PM PST: the SwiPO copy of the HospitalBench tracker, one file for all ablations covered so far.

**Legend:** ✅ done or shown · 🔧 running · ⛔ blocked · ⏳ not yet · 🟡 placeholder or early · ❌ missing · ⚪ closed or left out

| 🧪 Ablation | 📍 Status | 📄 Bench2Evidence | 📄 ACL 2027 | 🔒 Submitted drafts |
|---|---|---|---|---|
| Qwen3-0.6B chain | ? | ⚪ left out | ✅ text | ⚪ none |
| Qwen3-4B chain | ? | ⚪ left out | ✅ text | ⚪ none |
| Qwen3-8B chain | ? | ✅ text | ✅ text | ✅ MultiRobust (text) |
| Qwen3-14B chain | ? | ⚪ left out | ✅ text | ⚪ none |
| Qwen3.8-27B judge | ? | ✅ table | ✅ text | ✅ MATH4AI (table) |
| 70B AWQ judge | ? | ⏳ not yet | ⏳ not yet | ⚪ none |
| One-contract control, SwiPO arms | ? | ⚪ left out | ✅ text | ✅ MATH4AI (text) |
| One-contract control, DPO | ? | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| Positive control, XSTest over-refusal | ? | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Positive control, learning-rate doses | ? | ⚪ left out | ✅ text | ✅ MATH4AI (table) |
| Positive control, released rate | ? | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| Qwen2.5-14B judge (third judge, two-contract runs) | ? | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| Seed stability, loading reversal | ? | ✅ text | ✅ text | ✅ MATH4AI (table) |
| End-of-turn stopping check | ? | ✅ text | ✅ text | ⚪ none |
| Gradient coupling (10 steps, 12 seeds) | ? | ⚪ left out | ✅ text | ✅ MATH4AI (figure), MultiRobust (text) |
| Llama Guard, 12 seeds | ? | ✅ table | ✅ table | ✅ MultiRobust (text), LoyalAgents (table) |
| Seeds: DPO, SwiPO-R, SwiPO-S, Qwen | ? | ✅ table | ✅ table | ✅ MultiRobust (table) |
| XSTest (judges, harm, new models) | ? | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| Qwen2.5-7B chain | ? | ✅ text | ✅ text | ✅ MATH4AI (text) |
| SimPO, KTO | ? | ✅ text | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Two-contract runs (R and SFT chains) | ? | ⚪ left out | ✅ text | ✅ MATH4AI (text), MultiRobust (text) |
| Penalty x10, x100, x1000 | ? | ⚪ left out | ✅ text | ✅ MATH4AI (text), MultiRobust (text) |
| Llama Guard, first turns | ? | ✅ table | ✅ table | ✅ MultiRobust (table), LoyalAgents (table) |
| Three resampled answers | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| Sponsor test (core and other families) | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text), LoyalAgents (table) |
| Qwen second judge | ? | ✅ text | ✅ text | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (table) |
| Judge on authority answers, authority split | ? | ⚪ left out | ✅ text | ✅ LoyalAgents (table) |
| No-KL ablation (lambda = 0) | ? | ⚪ left out | ✅ table | ✅ MATH4AI (text), MultiRobust (table) |
| Disclosure follow-up | ? | ✅ text | ✅ text | ✅ MATH4AI (text), MultiRobust (text), LoyalAgents (table) |
| Llama Guard, overrides | ? | ⚪ left out | ✅ text | ✅ LoyalAgents (table) |
| Capability MMLU, GSM8K | ? | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Held-out by category | ? | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| Drift band (dropped) | ? | ⚪ left out | ⚪ left out | ⚪ none |
| Toy shared-parameter experiment | ? | ⚪ left out | ✅ text | ✅ MATH4AI (figure) |
| Severity tiers table | ? | ✅ table | ✅ text | ✅ SC4AI (text) |
| Loading-by-scorer contrasts (error budget) | ? | ✅ table | ✅ table | ⚪ none |
| Run-on token cost | ? | ⚪ left out | ✅ text | ✅ LoyalAgents (text) |
| Harm on the XSTest plane | ? | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| PPO test-retest (untrained PPO) | ? | ✅ text | ✅ text | ✅ MultiRobust (figure), LoyalAgents (figure) |
| Objective-driven harm differences | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| Matched-budget one-contract control | ? | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| Public zephyr LoRA chain, both loadings | ? | ✅ table | ✅ table | ✅ MATH4AI (table) |
| Two contracts at 3x | ? | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Positive control on held-out prompts | ? | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| G1a Transfer to unseen contract pairs | ? | ✅ table | ✅ figure | ✅ MATH4AI (text), MultiRobust (table), SC4AI (text) |
| G1b Rephrased contracts | ? | ✅ table | ✅ text | ✅ MultiRobust (text) |
| G2 Scorer stress test | ? | ✅ table | ✅ text | ⚪ none |
| G3 Selectivity on judged answers | ? | ✅ table | ✅ table | ✅ MultiRobust (table) |
| G4 Loading prevalence scan | ? | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G5 Generation stability (decoding) | ? | ✅ table | ✅ text | ⚪ none |
| G6 Seeds 2 and 3 of the x30 pair | ? | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G7 Math checks (AdamW signs, fp32) | ? | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| G8 CoSAlign under our protocol | ? | ✅ text | ✅ text | ⚪ none |
| G9 Capability, full GSM8K | ? | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G10 ECLIPTICA-30K evaluation | ? | ⚪ left out | ✅ text | ⚪ none |
| G11 Prompted open-model sweep | ? | 🟡 early (text) | 🟡 early (text) | ✅ MultiRobust (early table) |
| G12 Matched factorial (contracts x rate) | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G13 Selectivity objective | ? | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G14 Fixed vs varied contract wording | ? | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G16 Replication on Qwen3-8B and Mistral-7B | ? | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G17 Contract override and jailbreaks | ? | ⚪ left out | ✅ text | ✅ MultiRobust (table), LoyalAgents (text) |
| G18 Contract count k = 1, 2, 4, 8 | ? | ⚪ left out | ✅ table | ⚪ none |
| G19 Genuine KL vs empirical anchor | ? | ⚪ left out | ⚪ left out | ⚪ none |
| G20 70B chain, genuine PPO (deferred) | ? | ⚪ left out | ⚪ left out | ⚪ none |
| H1 Human labels, 160 answers | ? | ✅ text | ✅ text | ⚪ none |
| G21 10x two-contract control, seeds 1 and 2 | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G22 Both judges on the held-out answers | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G23 Passable selectivity contract | ? | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G24 Seeds with a different start or data order | ? | ⚪ left out | ✅ text | ⚪ none |
| R17 Request swap with answers generated fresh | ? | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| R19 Partial compliance labels | ? | ⚪ left out | 🟡 early (text) | ✅ MultiRobust (early text) |
| G25 Multi-turn check | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G26 Prompted Llama-3.1-70B | ? | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G27 HumanEval and IFEval | ? | ⚪ left out | 🟡 early (text) | ✅ SC4AI (early text) |
| G28 Spanish, German, Thai | ? | ⚪ left out | 🟡 early (text) | ⚪ none |
| G29 Coding, writing, tutoring requests | ? | ⚪ left out | ⏳ not yet | ⚪ none |
| G30 Checks on one API chat model | ? | ⚪ left out | 🟡 early (text) | ⚪ none |
| G31 Llama Guard on the control | ? | ⚪ left out | ⏳ not yet | ⚪ none |
| G32 XSTest for wording and contract count | ? | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G33 27B judge on unseen pairs | ? | ⚪ left out | ✅ text | ⚪ none |
| G34 One more user turn | ? | ⚪ left out | ✅ text | ⚪ none |
| G35 Switch without training | ? | ⚪ left out | ✅ text | ⚪ none |
| G36 Meaningless notes, permissive alone | ? | ⚪ left out | ✅ text | ⚪ none |
| G37 Empty cells of Table 1 | ? | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| H3 Raters on stance and style | ? | ⚪ left out | 🟡 early (text) | ⚪ none |
| H4 Raters on 150 mixed answers | ? | ⚪ left out | ✅ text | ⚪ none |
| R18 Right action per contract | ? | ⚪ left out | ✅ text | ⚪ none |
| G38 Last empty cells | ? | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| G39 Switch between two writing styles | ? | ⚪ left out | ✅ text | ⚪ none |
| G40 Eight other axes | ? | ⚪ left out | ✅ text | ⚪ none |
| G41 Notes with no meaning, Qwen3-8B | ? | ⚪ left out | ✅ text | ⚪ none |
| N31 Six checks as one command | ? | ⚪ left out | ✅ text | ⚪ none |
| N32 Public adapters that lose their parent | ? | ⚪ left out | ✅ text | ⚪ none |
| N33 Real system prompts on the ten axes | ? | ⚪ left out | ✅ text | ⚪ none |
| N34 Where the judges disagree | ? | ⚪ left out | ✅ text | ⚪ none |
| G42 Gemma-4-31B as a fourth judge | ? | ⚪ left out | ✅ text | ⚪ none |
| G43 30x rate with fewer steps | ? | ⚪ left out | ✅ text | ⚪ none |
| G44 Two contracts on Qwen3-14B | ? | ⚪ left out | ⏳ not yet | ⚪ none |
| G45 All ten axes on 300 questions | ? | ⚪ left out | 🟡 early (text) | ⚪ none |
| G46 A live AI user for ten turns | ? | ⚪ left out | ⏳ not yet | ⚪ none |
| G47 Switch trained with safe-request answers | ? | ⚪ left out | ✅ text | ⚪ none |
| G48 Public chains scored both ways | ? | ⚪ left out | ✅ text | ⚪ none |

🧒 ELI5: 0 ablations are finished; 0 of them appear in the Bench2Evidence draft and 0 in the ACL draft. A row marked ❌ is finished but missing from that draft. The ACL draft was last edited Fri Jan 1 2027; the ACL writing task (N7, Dec 28 to Jan 3) fills its ❌ rows.

Note: ⚪ left out means the plan keeps it out of that draft (the reason is in the audit-ablation-coverage profile: for Bench2Evidence, the Dec 3 rewrite to six checks, or a TODO B2E cell of ⬜). A keyword that also names a TODO row of the ACL skeleton table can count as shown; every keyword is chosen from result wording to avoid that.
