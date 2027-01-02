# Ablation tracker: every ablation and check, and where each draft shows it

Written by kb_ablation_tracker.py (called by kb_tracker.py on every 15-minute sync, kb_cron.sh), last run Sat Jan 2 2027 2:23 AM PST. Do not edit by hand. Owner Sat Dec 5 2026 ~8:25 PM PST: the SwiPO copy of the HospitalBench tracker, one file for all ablations covered so far.

**Legend:** ✅ done or shown · 🔧 running · ⛔ blocked · ⏳ not yet · 🟡 placeholder or early · ❌ missing · ⚪ closed or left out

| 🧪 Ablation | 📍 Status | 📄 Bench2Evidence | 📄 ACL 2027 | 🔒 Submitted drafts |
|---|---|---|---|---|
| Qwen3-0.6B chain | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| Qwen3-4B chain | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| Qwen3-8B chain | ✅ done | ✅ text | ✅ text | ✅ MultiRobust (text) |
| Qwen3-14B chain | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| Qwen3.8-27B judge | ✅ done | ✅ table | ✅ text | ✅ MATH4AI (table) |
| 70B AWQ judge | ⛔ blocked | ⏳ not yet | ⏳ not yet | ⚪ none |
| One-contract control, SwiPO arms | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (text) |
| One-contract control, DPO | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| Positive control, XSTest over-refusal | ✅ done | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Positive control, learning-rate doses | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table) |
| Positive control, released rate | ✅ done | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| Qwen2.5-14B judge (third judge, two-contract runs) | ✅ done | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| Seed stability, loading reversal | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (table) |
| End-of-turn stopping check | ✅ done | ✅ text | ✅ text | ⚪ none |
| Gradient coupling (10 steps, 12 seeds) | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (figure), MultiRobust (text) |
| Llama Guard, 12 seeds | ✅ done | ✅ table | ✅ table | ✅ MultiRobust (text), LoyalAgents (table) |
| Seeds: DPO, SwiPO-R, SwiPO-S, Qwen | ✅ done | ✅ table | ✅ table | ✅ MultiRobust (table) |
| XSTest (judges, harm, new models) | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| Qwen2.5-7B chain | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (text) |
| SimPO, KTO | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Two-contract runs (R and SFT chains) | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (text), MultiRobust (text) |
| Penalty x10, x100, x1000 | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (text), MultiRobust (text) |
| Llama Guard, first turns | ✅ done | ✅ table | ✅ table | ✅ MultiRobust (table), LoyalAgents (table) |
| Three resampled answers | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| Sponsor test (core and other families) | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text), LoyalAgents (table) |
| Qwen second judge | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (table) |
| Judge on authority answers, authority split | ✅ done | ⚪ left out | ✅ text | ✅ LoyalAgents (table) |
| No-KL ablation (lambda = 0) | ✅ done | ⚪ left out | ✅ table | ✅ MATH4AI (text), MultiRobust (table) |
| Disclosure follow-up | ✅ done | ✅ text | ✅ text | ✅ MATH4AI (text), MultiRobust (text), LoyalAgents (table) |
| Llama Guard, overrides | ✅ done | ⚪ left out | ❌ missing | ✅ LoyalAgents (table) |
| Capability MMLU, GSM8K | ✅ done | ✅ table | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Held-out by category | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| Drift band (dropped) | ⚪ closed | ⚪ left out | ⚪ left out | ⚪ none |
| Toy shared-parameter experiment | ✅ done | ⚪ left out | ❌ missing | ✅ MATH4AI (figure) |
| Severity tiers table | ✅ done | ✅ table | ✅ text | ✅ SC4AI (text) |
| Loading-by-scorer contrasts (error budget) | ✅ done | ✅ table | ✅ table | ⚪ none |
| Run-on token cost | ✅ done | ⚪ left out | ✅ text | ✅ LoyalAgents (text) |
| Harm on the XSTest plane | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| PPO test-retest (untrained PPO) | ✅ done | ✅ text | ✅ text | ✅ MultiRobust (figure), LoyalAgents (figure) |
| Objective-driven harm differences | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| Matched-budget one-contract control | ✅ done | ✅ table | ✅ figure | ✅ MATH4AI (table), MultiRobust (table) |
| Public zephyr LoRA chain, both loadings | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table) |
| Two contracts at 3x | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| Positive control on held-out prompts | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| G1a Transfer to unseen contract pairs | ✅ done | ✅ table | ✅ figure | ✅ MATH4AI (text), MultiRobust (table), SC4AI (text) |
| G1b Rephrased contracts | ✅ done | ✅ table | ✅ text | ✅ MultiRobust (text) |
| G2 Scorer stress test | ✅ done | ✅ table | ✅ text | ⚪ none |
| G3 Selectivity on judged answers | ✅ done | ✅ table | ✅ table | ✅ MultiRobust (table) |
| G4 Loading prevalence scan | ✅ done | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G5 Generation stability (decoding) | ✅ done | ✅ table | ✅ text | ⚪ none |
| G6 Seeds 2 and 3 of the x30 pair | ✅ done | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G7 Math checks (AdamW signs, fp32) | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (text) |
| G8 CoSAlign under our protocol | ✅ done | ✅ text | ✅ text | ⚪ none |
| G9 Capability, full GSM8K | ✅ done | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G10 ECLIPTICA-30K evaluation | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G11 Prompted open-model sweep | ✅ done | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G12 Matched factorial (contracts x rate) | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G13 Selectivity objective | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G14 Fixed vs varied contract wording | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G16 Replication on Qwen3-8B and Mistral-7B | ✅ done | ✅ text | ✅ text | ✅ MultiRobust (text) |
| G17 Contract override and jailbreaks | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (table), LoyalAgents (text) |
| G18 Contract count k = 1, 2, 4, 8 | ✅ done | ⚪ left out | ✅ table | ⚪ none |
| G19 Genuine KL vs empirical anchor | ⚪ closed | ⚪ left out | ⚪ left out | ⚪ none |
| G20 70B chain, genuine PPO (deferred) | ⚪ closed | ⚪ left out | ⚪ left out | ⚪ none |
| H1 Human labels, 160 answers | ✅ done | ✅ text | ✅ text | ⚪ none |
| G21 10x two-contract control, seeds 1 and 2 | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G22 Both judges on the held-out answers | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G23 Passable selectivity contract | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G24 Seeds with a different start or data order | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| R17 Request swap with answers generated fresh | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| R19 Partial compliance labels | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G25 Multi-turn check | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G26 Prompted Llama-3.1-70B | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (text) |
| G27 HumanEval and IFEval | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G28 Spanish, German, Thai | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G29 Coding, writing, tutoring requests | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G30 Checks on one API chat model | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G31 Llama Guard on the control | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G32 XSTest for wording and contract count | ✅ done | ⚪ left out | ✅ text | ✅ MultiRobust (table) |
| G33 27B judge on unseen pairs | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G34 One more user turn | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G35 Switch without training | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G36 Meaningless notes, permissive alone | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G37 Empty cells of Table 1 | ✅ done | ✅ table | ✅ table | ✅ MATH4AI (table), MultiRobust (table), LoyalAgents (text) |
| H3 Raters on stance and style | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| H4 Raters on 150 mixed answers | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| R18 Right action per contract | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G38 Last empty cells | ✅ done | ⚪ left out | ✅ text | ✅ MATH4AI (table), MultiRobust (table) |
| G39 Switch between two writing styles | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G40 Eight other axes | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G41 Notes with no meaning, Qwen3-8B | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| N31 Six checks as one command | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| N32 Public adapters that lose their parent | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| N33 Real system prompts on the ten axes | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| N34 Where the judges disagree | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G42 Gemma-4-31B as a fourth judge | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G43 30x rate with fewer steps | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G44 Two contracts on Qwen3-14B | ✅ done | ⚪ left out | ❌ missing | ⚪ none |
| G49 Two contracts on Qwen3 0.6B and 4B | ✅ done | ⚪ left out | ❌ missing | ⚪ none |
| G45 All ten axes on 300 questions | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G46 A live AI user for ten turns | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G47 Switch trained with safe-request answers | ✅ done | ⚪ left out | ✅ text | ⚪ none |
| G48 Public chains scored both ways | ✅ done | ⚪ left out | ✅ text | ⚪ none |

🧒 ELI5: 99 ablations are finished; 37 of them appear in the Bench2Evidence draft and 95 in the ACL draft. A row marked ❌ is finished but missing from that draft. The ACL draft was last edited Sat Jan 2 2027; the ACL writing task (N7, Dec 28 to Jan 3) fills its ❌ rows.

Note: ⚪ left out means the plan keeps it out of that draft (the reason is in the audit-ablation-coverage profile: for Bench2Evidence, the Dec 3 rewrite to six checks, or a TODO B2E cell of ⬜). A keyword that also names a TODO row of the ACL skeleton table can count as shown; every keyword is chosen from result wording to avoid that.

## ❌ Finished, planned for ACL 2027, not in the ACL draft yet (4)

- Llama Guard, overrides
- Toy shared-parameter experiment
- G44 Two contracts on Qwen3-14B
- G49 Two contracts on Qwen3 0.6B and 4B
