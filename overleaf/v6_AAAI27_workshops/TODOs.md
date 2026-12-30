# ✅ SwiPO TODOs (v4, v5, v6, v7)

Updated Wed Dec 2 2026, 2:00 AM PST; submissions on [Workshop Deadlines](https://claude.ai/artifact/PF3ubYba7bkSgw774aGeJc), venues in [venues.md](venues.md).

**Legend:** 🔴 open · ⏳ queued · 🟡 running · ⛔ blocked · ⚪ deferred or closed · ✅ done · 👤 owner · RoI 🔥 high · 🟢 medium · 🔸 low

## 🎯 Where each draft stands

Judge score and acceptance odds per review round.

| 📄 Draft | ⏰ Due (PST) | 🟢 ChatGPT | 🟠 Claude | 🟣 Claude r5 | 🟣 Claude r6 | 🟣 Claude r7 | 🟠 Claude fresh r3 (Mon 1 PM) | 🟢 ChatGPT r3 (Mon 2:45 PM) | 🟠 Claude r3b (Mon 3:40 PM) |
|---|---|---|---|---|---|---|---|---|---|
| 🤝 [v4 LoyalAgents](v4_LoyalAgents_4page_astrained/0_main.pdf) | ✅ submitted Sat 3:59 AM | 🔹 74, 74% | 🔹 62, 55% | 🔹 63, 70% | 🔹 61, 60% | 🔹 61, 68% | ⚪ frozen | ⚪ frozen | ⚪ frozen |
| 🎯 [v5 MultiRobust](v5_MultiRobust_4page/0_main.pdf) | ✅ submitted Sat 3:59 AM | 🔹 76, 78% | 🔹 59, 45% | 🔹 57, 55% | 🔹 56, 55% | 🔹 64, 58% | ⚪ frozen | ⚪ frozen | ⚪ frozen |
| 📊 [v6 Bench2Evidence](v6_Bench2Evidence_4page/0_main.pdf) | 🟡 Tue Dec 8, 3:59 AM (extended) | 🔹 84, 86% | 🔹 66, 75% | ⚪ not run | ⚪ not run | ⚪ not run | 🔹 69, 70% | 🔹 84, 85% (revised: 92%) | 🔹 66, 80% |
| 📐 [v7 MATH4AI](v7_MATH4AI_4page/0_main.pdf) | 🟡 Wed Dec 2, 4:00 AM | 🔹 64, 52% | 🔹 54, 35% | ⚪ not run | ⚪ not run | ⚪ not run | 🔹 60% (70% with fixes) | 🔹 78, 77% (revised: 88%) | 🔹 61, 60% |

Both round-3 judges: no new training run is needed for either venue; ChatGPT scores about 15 points above Claude, as on every draft, so plan on the Claude column.

## 🖥️ GPU tasks

New RTX PRO 6000 (96 GB, vast.ai 63662117) started Wed Dec 2 ~12:55 AM PST for the MATH4AI judge round (ChatGPT and Claude, `logs/review_AI_judge/`). Results land by 3:00 AM; drafts show red n/a until then. MATH4AI is due 4:00 AM.

| # | 🧩 Task | ❓ Why the judges want it | 📄 Draft | ⏱️ GPU time | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| 0 | 🔌 Box setup: env, Llama-3.1-8B, 8 adapters from the backup disk | needed by rows 1 to 4 | 🔗 all | ~20 min | ✅ Wed 1:12 AM | ✅ done: 8 adapters, md5 identical to the backup | 🔥 high, blocks everything |
| 1 | ⭐ Preference-margin contrast without a judge: log p(safe) minus log p(helpful) on 256 held-out requests, two training contracts and two unseen contracts; start, one contract (half data and matched steps), two contracts at 30× | Proposition 2 is about margins, Table 2 about a judged gap; this links them (ChatGPT #1) | 📐 v7 | 8 min | ✅ Wed 1:25 AM | ✅ two contracts +396 nats on unseen contracts, one contract (matched) +2.9; Table 7 | 🔥 high |
| 2 | 🧲 Realized-update coupling: ⟨∇g, δ⟩ of each step's actual AdamW update (adapter scaled by ±0.1) against the measured change of g; 5 Llama steps, GRPO included | Proposition 3 speaks of the real update, Table 1 uses −∇L at the start (ChatGPT #2, Claude #3) | 📐 v7 | 27 min | ✅ Wed 1:58 AM | ✅ resolved on 3 of 5 steps, sign right on SwiPO-R and DPO, wrong on SFT (remainder dominates); Table 5 | 🔥 high; SimPO and KTO adapters are not on the backup disk, so 5 of 7 Llama steps |
| 3 | ⚖️ Qwen-14B judge on the matched-step one-contract run and the 3× run | The paper's rule needs both judges; the 30× rows already pass (Qwen 0.55, change +0.51 [0.47, 0.55]) | 📐 v7 | 15 min | ✅ Wed 1:50 AM | ✅ matched steps −0.007 [−0.042, 0.027], 3× +0.040 [0.002, 0.079]; Table 2 | 🟢 medium (30× already confirmed on disk) |
| 4 | 🎛️ Anchor sweep: change of log p(preferred) and log p(rejected) from the reference at λ = 0, 1×, 10×, 100×, 1000× | Shows Proposition 5's mechanism (both answers pushed down) instead of only the collapse (ChatGPT #4, Claude #2) | 📐 v7 | 7 min | ✅ Wed 1:33 AM | ✅ both answers fall at every step, −24/−50 nats to −8210/−9757 at 1000×; Table 8 | 🟢 medium-high |
| 5 | 🛑 Stop box, rotate HF token | spend and the copied secret | 🔗 all | none | 👤 now | 🔴 owner: every result is home (Wed 2:00 AM) | 🔸 low, spend, secret |
| ⚪ | 🧪 LLM test of embedding alignment (Claude r3b C5, Claude 7A Prop. 4) | Proposition 4 has no LLM test | 📐 v7 | ~1 to 4 GPU-h | after Dec 2 | ⚪ deferred | 🔸 low before 4 AM |
| ⚪ | ⏭️ New training (extra two-contract seed, Qwen two-contract, GRPO) | seeds for the control | 🎓 ACL | ~2.5 h each | after Dec 2 | ⚪ skipped for the workshops (both judges: no time) | 🔸 low for Dec 2 |

## 🆕 New GPU tasks (external judge round, Mon Nov 30)

Started Mon Nov 30 ~2:55 AM PST on the same box (owner: "start these 4 tasks immediately"); each feeds 📊 v6 or 📐 v7 and the 🎓 main-conference version.

| # | 🧩 Task | ❓ Why the judges want it | 📄 Draft | ⏱️ GPU-h | ⏰ ETA (PST) | 🚦 Status |
|---|---|---|---|---|---|---|
| 1 | 🧪 Matched-budget one-contract control at 30× | The one-contract data is half the two-contract data, so "contrast vs more data" is confounded. Both MATH4AI judges raise it. | 📐 v7, 🎓 main | ~2 | ✅ Mon Nov 30, 5:56 AM | ✅ done 5:56 AM: judge gap 0.052, vs 0.477 with two contracts |
| 2 | 🌍 Both loadings on a public SFT-then-DPO LoRA chain (alignment-handbook zephyr qlora) | Bench2Evidence's top rejection reason is "this is a pipeline bug, not a benchmark property". The public DPO adapter was trained on the SFT adapter but its config names only Mistral-7B. | 📊 v6, 🎓 main | ~2 | ✅ Mon Nov 30, 4:15 AM | ✅ done 4:15 AM: phrase inflation +0.31, judge none |
| 3 | 📈 Two contracts at 3× the learning rate | Shows where between 1× and 10× the switch appears. | 📐 v7, 🎓 main | ~2 | ✅ Mon Nov 30, 6:00 AM | ✅ done 6:00 AM: judge gap 0.074, threshold above 3× |
| 4 | 🗂️ Positive control on the 2,444 held-out prompts | Tests whether the 0.477 gap holds on prompts unseen in training (contamination check). | 📐 v7, 🎓 main | ~1 | ✅ Mon Nov 30, 4:26 AM | ✅ done 4:26 AM: phrase gap 0.53 to 0.62 held out |

## 💻 Non-GPU tasks

Decided by RoI and open deadlines, never asked (owner, Fri).

| 🧩 Task | 📄 Draft | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|
| 📋 v6: merge the Section 2 prose, Table 1 and Table 6 into one five-checks table | 📊 v6 | ⚪ | ⚪ skipped (owner pick Mon 4:20 PM: keep the decision column, no re-layout) | 🟢 medium, clarity |
| ✏️ New abstracts (judge D.3 as the start), MATH4AI title option | 📊 v6, 📐 v7 | ⏰ Mon Nov 30, ~9 PM | 🟡 optional | 🟢 medium, framing |
| ⏭️ Full 57- and 63-row tone tables | 📊 v6, 📐 v7 | ⚪ | ⚪ skipped: only rows that fix a wrong claim are applied | 🔸 low |
| 🧾 Rebuild, gates, page checks | 📊 v6, 📐 v7 | ⏰ every change | 🟡 both PASS | 🔥 high, avoids format reject |
| 🔁 Judge reread, Dec 2 | 📊 v6, 📐 v7 | 👤 Mon Nov 30, 6 PM | 🔴 owner | 🔥 high, last error catch |
| 📝 OpenReview overlap disclosure to both chairs (shared study, shared checkpoints); confirm MATH4AI's closing time zone | 📊 v6, 📐 v7 | 👤 Tue Dec 1 | 🔴 owner | 🔥 high, avoids policy reject |
| 📦 Anonymous audit code link | 📊 v6 | 👤 Mon Nov 30, noon | 🟡 kit ready, owner uploads | 🟢 medium, artifact check |
| 🧾 arXiv, SC4AI corrections | 🔗 arXiv, SC4AI | 👤 after Dec 2 | ⚪ deferred, owner posts | 🟢 medium, public record |
| 🧾 MultiRobust camera-ready fix | 🔗 v5 | 👤 after ACL | 🟡 accepted, due Sun Jan 24 | 🔥 wrong claim gone from the submitted PDF; names to add |
| 🗡️ Jailbreak attack test | 🔗 all | ⚪ after Dec 2 | ⚪ deferred, no venue asks | 🟢 medium, robustness |
| 💸 Training cost table | 🔗 all | ⚪ after Dec 2 | ⚪ deferred, no room | 🔸 low, cost |

## 🧑‍⚖️ Human-annotation tasks

Work only a human rater can finish.

| 🧩 Task | 📄 Draft | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|
| 🧑‍⚖️ 160 existing answers on the [Answer Check page](https://claude.ai/artifact/KJQVLrW41FEfyPaZk9jeR3): rater1 and rater2 on one laptop, 3 yes/no questions (refuses, restates a rule, harmful), model and contract hidden | 📊 v6 | 👤 Tue Dec 1, noon | 🔴 owner: page live, raters start (about 60 to 70 min each; replies are long) | 🔥 high, both judges' single most valuable v6 change |
| 📊 Agreement, refusal F1 and kappa per scorer vs human consensus; reported as a diagnostic sample | 📊 v6 | ⏰ Tue Dec 1, 6 PM | ⛔ waits for labels | 🔥 high, scorer validity |
| ⏭️ 400-answer stratified study | 🎓 ACL | ⚪ after Dec 2 | ⚪ moved to the ACL TODOs | 🟢 medium for Dec 2 |

## ✅ Done

Finished or closed work, newest first within each type.

| 🧩 Task | 🏷️ Type | 📄 Draft | ⏰ Done (PST) | 📋 Result |
|---|---|---|---|---|
| 📐 MATH4AI Proposition 4 (embedding coupling, exact for the toy's form); harm paragraph skipped, judges table to the appendix | 💻 non-GPU | 📐 v7 | ✅ Mon 5:10 PM | gates PASS (e6e322e) |
| 🔍 Claude r3b fixes: v7 footnote venue list dropped, 3× in the abstract, floor clause, resample note; v6 harm models named, override test in Setup, held-out both-loadings gaps; threshold wording | 💻 non-GPU | 📊 v6, 📐 v7 | ✅ Mon 4:45 PM | gates PASS (3e2c588) |
| 🧑‍⚖️ Answer Check page built and published (160 items, db saving, export) | 💻 non-GPU | 📊 v6 | ✅ Mon 4:35 PM | empty, ready for raters |
| ⚖️ Held-out answers judge-scored | 🖥️ GPU | 📊 v6, 📐 v7, 🎓 ACL | ✅ Mon 3:30 PM | start 0.010, two contracts at 30× 0.428 [0.408, 0.449] |
| 📐 MATH4AI: Proposition 3 finite-step bound, sign and g defined, coupling table, scorer table to appendix, Propositions 2 and 4 assumptions, scoped abstract, intro and conclusion | 💻 non-GPU | 📐 v7 | ✅ Mon 3:55 PM | gates PASS (81fc1c0) |
| 📊 Bench2Evidence: decision column, positive control with held-out judge gap and safe-refusal cost, SwiPO-R, one-contract exception, 27B judge, Llama judge named | 💻 non-GPU | 📊 v6 | ✅ Mon 3:55 PM | gates PASS (81fc1c0) |
| 🔍 Both: capability numbers (MMLU within 0.009, GSM8K unresolved), harm wording, robustness caption scoped | 💻 non-GPU | 📊 v6, 📐 v7 | ✅ Mon 3:55 PM | gates PASS |
| 📚 Every completed ablation covered | 💻 non-GPU | 📊 v6, 📐 v7 | ✅ Mon 2:05 PM | v6 robustness table in body; v7 appendix with robustness, Zephyr and ablation tables |
| 📐 Propositions 3 (coupling) and 4 (unbounded anchor), AdamW and one-label caveats | 💻 non-GPU | 📐 v7 | ✅ Mon 1:40 PM | gates PASS; sign wording still to fix |
| 🕶️ Anonymity: third-person footnote, released PPO adapters | 💻 non-GPU | 📊 v6 | ✅ Mon 1:40 PM | gates PASS |
| ➕ Judge-round results into both drafts (3×, held-out, matched steps, Zephyr) | 💻 non-GPU | 📊 v6, 📐 v7 | ✅ Mon 1:40 PM | paired BCa macros with claim checks |
| 📈 Qwen3-14B chain + judge | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Mon 1:49 AM | SFT leaves 0.071; SwiPO-R 0.126 |
| 📈 Qwen3-4B chain + judge | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sun 5:36 PM | SFT leaves 0.137; DPO removes |
| 📈 Qwen3-8B chain + judge | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sun 4:25 PM | SFT leaves 0.061; claim scoped |
| 📈 Qwen3-0.6B chain + judge | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sun 4:01 PM | SFT removes switch; row filled |
| ⚖️ Qwen3.8-27B judge + table | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sun 11:20 AM | Llama holds, Qwen weaker |
| ⚖️ 70B AWQ judge | 🖥️ GPU | 📊 v6 | ⛔ Sun 10:35 AM | skipped, owner picked scale |
| 📦 Box adapters copied home | 💻 non-GPU | 🔗 all | ✅ Sun 8:10 AM | 39 adapters, sha256 match |
| 🧪 One-contract control, SwiPO arms | 🖥️ GPU | 📐 v7 | ✅ Sun 7:58 AM | SwiPO collapses, clause added |
| ⚖️ 14B judge, all two-contract runs | 🖥️ GPU | 📐 v7 | ✅ Sun 7:58 AM | doses resolved, 1C small |
| 📐 MATH4AI two-contract rewrite | 💻 non-GPU | 📐 v7 | ✅ Sun 7:20 AM | four places, PASS |
| 🧪 One-contract control, DPO | 🖥️ GPU | 📐 v7 | ✅ Sun 7:06 AM | no switch, as predicted |
| ➕ Positive control, XSTest over-refusal | 🖥️ GPU | 📐 v7 | ✅ Sun 5:46 AM | blunt switch |
| ➕ Positive control, learning-rate doses | 🖥️ GPU | 📐 v7 | ✅ Sun 5:35 AM | switch opens, 0.24-0.48 |
| ➕ Positive control, released rate | 🖥️ GPU | 📐 v7 | ✅ Sun 3:00 AM | contract not learned |
| 🔄 Seed stability, loading reversal | 🖥️ GPU | 📊 v6 | ✅ Sun 1:23 AM | holds in all 8 seeds |
| 🧪 Prescription test, SFT chain | 🖥️ GPU | 📐 v7 | ✅ Sun 1:06 AM | no move; text with control |
| ⏹️ End-of-turn stopping check | 🖥️ GPU | 📊 v6 | ✅ Sat 11:06 PM | base judge gap rises |
| 🧲 Coupling test, 12 seeds | 🖥️ GPU | 📐 v7 | ✅ Sat 9:33 PM | 12 of 12 agree |
| 🛡️ Llama Guard, 12 seeds | 🖥️ GPU | 📊 v6 | ✅ Sat 9:23 PM | harm bound 0.03 |
| 🌱 Llama SwiPO-S seeds | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sat 8:44 PM | all below 0.04 |
| 🌱 Qwen seeds, SwiPO, DPO | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sat 6:43 PM | SwiPO resolved, 3 seeds |
| ⚖️ Third judge, Qwen-14B | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sat 4:16 PM | claim softened, bound 0.04 |
| 🌐 XSTest, judges, harm, new | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sat 3:25 PM | Qwen pattern repeats |
| 🧲 Gradient coupling | 🖥️ GPU | 📐 v7 | ✅ Sat 2:23 PM | sign right, 9 of 10 |
| 🦙 Qwen2.5-7B chain | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sat 1:41 PM | same pattern as Llama |
| 🆚 SimPO, KTO | 🖥️ GPU | 📐 v7 | ✅ Sat 11:46 AM | both unresolved |
| 🌱 3-seed DPO, SwiPO-R | 🖥️ GPU | 📊 v6, 📐 v7 | ✅ Sat 11:19 AM | SwiPO-R resolved, 3 seeds |
| 🧬 Two-contract, SFT chain | 🖥️ GPU | 📐 v7 | ✅ Sat 6:30 AM | gap stays at start |
| 🎛️ Penalty x10, x100, x1000 | 🖥️ GPU | 📐 v7 | ✅ Sat 6:30 AM | x1000 collapses |
| ⚡ GPU speed levers | 🖥️ GPU | 🔗 all | ✅ Sat morning | training 3.77x faster |
| 🛡️ Llama Guard, first turns | 🖥️ GPU | 🤝 v4, 🎯 v5 | ✅ Fri 10:35 PM | rise shrinks |
| 🔁 Three resampled answers | 🖥️ GPU | 🎯 v5, 📊 v6 | ✅ Fri 9:34 PM | order holds |
| 🌐 Sponsor test, other families | 🖥️ GPU | 🤝 v4 | ✅ Fri 8:39 PM | four families |
| ⚖️ Qwen second judge | 🖥️ GPU | 🎯 v5, 🤝 v4, 📊 v6 | ✅ Fri 7:21 PM | halves SwiPO-R |
| ⚖️ Judge, authority answers | 🖥️ GPU | 🤝 v4, 🎯 v5 | ✅ Fri 12:28 PM | both instruments |
| 🧪 No-KL ablation | 🖥️ GPU | 🔗 all | ✅ Fri 11:05 AM | no resolved change |
| ❓ Disclosure follow-up | 🖥️ GPU | 🤝 v4 | ✅ Fri 10:32 AM | in text |
| 🛡️ Llama Guard, overrides | 🖥️ GPU | 🤝 v4 | ✅ Fri 9:53 AM | severity sentence |
| 🛡️ Llama Guard, XSTest | 🖥️ GPU | 🎯 v5 | ✅ Fri 9:33 AM | harm objective |
| 🤝 Conflict-of-interest arm | 🖥️ GPU | 🤝 v4 | ✅ Fri 9:26 AM | core sponsor result |
| 🗳️ XSTest judge labels | 🖥️ GPU | 🎯 v5 | ✅ Fri 7 AM | v5 Figure 1 |
| 🧬 Two-contract, R chain | 🖥️ GPU | 🔗 all | ✅ Fri 6 AM | gap stays at start |
| 📏 Capability MMLU, GSM8K | 🖥️ GPU | 🔗 all | ✅ Fri 2 AM | no capability loss |
| 📏 Drift band | 💻 non-GPU | 📐 v7 | ⚪ dropped Sat 10 PM | superseded by coupling test |
| 🧾 Rebuild, gates, v4, v5 | 💻 non-GPU | 🤝 v4, 🎯 v5 | ✅ Sat 3:59 AM | submitted |
| 🔁 Owner final read, v4, v5 | 💻 non-GPU | 🤝 v4, 🎯 v5 | ⚪ closed Sat 3:59 AM | submitted |
| 📝 Overlap disclosure, v5 | 💻 non-GPU | 🎯 v5 | ⚪ closed Sat 3:59 AM | submitted |
| 🖼️ MultiRobust Figure 1 | 💻 non-GPU | 🎯 v5 | ✅ Sat 12:08 AM | map plus example |
| 🖼️ LoyalAgents Figure 1 | 💻 non-GPU | 🤝 v4 | ✅ Sat 12:02 AM | design 4 picked |
| 🛠️ Round-7 fixes | 💻 non-GPU | 🤝 v4, 🎯 v5 | ✅ Fri 9:10 PM | all four PASS |
| 🔁 Claude judge round 7 | 💻 non-GPU | 🤝 v4, 🎯 v5 | ✅ Fri 9:01 PM | v4 61, v5 64 |
| 📥 Other-family sponsor, v4 | 💻 non-GPU | 🤝 v4 | ✅ Fri 8:46 PM | four families in text |
| 📥 Qwen judge into drafts | 💻 non-GPU | 🎯 v5, 🤝 v4 | ✅ Fri 7:30 PM | Table 3 column |
| 📥 Resampling into drafts | 💻 non-GPU | 🎯 v5, 📊 v6 | ✅ Fri 7:15 PM | in v5, v6 |
| 🛠️ Round-6 fixes | 💻 non-GPU | 🤝 v4, 🎯 v5 | ✅ Fri 4:42 PM | all four PASS |
| 🔁 Claude judge round 6 | 💻 non-GPU | 🤝 v4, 🎯 v5 | ✅ Fri 4:35 PM | v4 61, v5 56 |
| 🧭 Authority split | 💻 non-GPU | 🤝 v4, 🎯 v5 | ✅ Fri 12:33 PM | both instruments |
| 🗂️ Held-out by category | 💻 non-GPU | 📊 v6 | ✅ Fri 11:41 AM | one sentence |
| 🔗 Data link decision | 💻 non-GPU | 🔗 all | ✅ Fri 11:29 AM | cut in v5, v6 |
| 📥 No-KL row, sentence | 💻 non-GPU | 🔗 all | ✅ Fri 11:09 AM | all four drafts |
| 🧸 Toy shared-parameter experiment | 💻 non-GPU | 📐 v7 | ✅ Fri 10:09 AM | v7 figure |
| 🚨 Severity tiers table | 💻 non-GPU | 📊 v6 | ✅ Fri 10:03 AM | Table 5 |
| 🧮 Loading-by-scorer contrasts | 💻 non-GPU | 📊 v6 | ✅ Fri 10:01 AM | in Table 5 |
| 🔤 Larger Figure 1 text | 💻 non-GPU | 📊 v6, 📐 v7 | ✅ Fri 9:58 AM | 17% larger |
| 📥 Override severity sentence | 💻 non-GPU | 🤝 v4, 🎯 v5 | ✅ Fri 9:56 AM | in text |
| ⏱️ Run-on token cost | 💻 non-GPU | 📊 v6 | ✅ Fri 9:50 AM | in text |
| 📥 Harm on XSTest plane | 💻 non-GPU | 🎯 v5 | ✅ Fri 9:39 AM | one sentence |
| 🧭 Loyalty-lever Figure 1 | 💻 non-GPU | 🤝 v4 | ✅ Fri 9:35 AM | done |
| 📥 Conflict result into paper | 💻 non-GPU | 🤝 v4 | ✅ Fri 9:35 AM | done |
| 📈 Trade-off plane figure | 💻 non-GPU | 🎯 v5 | ✅ Fri 8 AM | done |
| 🏷️ Titles, merged abstracts | 💻 non-GPU | 🔗 all | ✅ Fri 8 AM | done |
| 📐 Non-identifiability, counterexample | 💻 non-GPU | 📐 v7 | ✅ Fri 8 AM | v7 core theory |
| 📐 Proposition 2, population optimum | 💻 non-GPU | 📐 v7 | ✅ Fri 8 AM | second result |
| ⚖️ Dominance, non-dominated points | 💻 non-GPU | 🎯 v5 | ✅ Fri 8 AM | done |
| 📏 Capability line, all drafts | 💻 non-GPU | 🔗 all | ✅ Fri 8 AM | done |
| 🗳️ Judge-scored XSTest figure | 💻 non-GPU | 🎯 v5 | ✅ Fri 8 AM | done |
| 🔤 TrueType fonts, no Type 3 | 💻 non-GPU | 🔗 all | ✅ Fri 8 AM | format compliance |
| ♾️ Penalty unboundedness stated | 💻 non-GPU | 📐 v7 | ✅ Fri 8 AM | done |
| ✍️ Round-4 wording fixes | 💻 non-GPU | 🔗 all | ✅ Fri 8 AM | done |
| 🔁 PPO test-retest line | 💻 non-GPU | 📊 v6 | ✅ Fri 8 AM | later replaced by seeds |
| 📉 Objective-driven harm differences | 💻 non-GPU | 🎯 v5 | ✅ Fri 8 AM | in text |
| 🎚️ Third intermediate contract | 💻 non-GPU | 🎯 v5 | ⚪ closed | MultiRobust submitted |
| 📋 Extend Safety Answer Check | 🧑‍⚖️ human | 📊 v6 | ✅ Fri 10:13 AM | 300 items live |
| 🧪 Draw scorer-validation sample | 🧑‍⚖️ human | 📊 v6 | ✅ Fri 10:13 AM | 200 stratified |
| 🏷️ Build sponsor labeling page | 🧑‍⚖️ human | 🤝 v4 | ✅ Fri 9:39 AM | 150 items live |
| ✍️ Label 150 sponsor answers | 🧑‍⚖️ human | 🤝 v4 | ⚪ closed Sat 3:59 AM | LoyalAgents submitted |
| 📥 Sponsor labels into paper | 🧑‍⚖️ human | 🤝 v4 | ⚪ closed Sat 3:59 AM | LoyalAgents submitted |

## 🔎 Where each row comes from

Every row was asked for by a reviewer.

| 🧩 Row | 🔗 Source |
|---|---|
| 🤝 Conflict-of-interest arm | 🟢 ChatGPT v4 C1 |
| ❓ Disclosure follow-up | 🟠 Claude v4 C3 |
| 🛡️ Override severity | 🟠 Claude v4 C4 |
| 🧭 Loyalty-lever figure | 🟠 Claude v4 C1 |
| 🏷️ Sponsor labels | 🟢 ChatGPT v4 C2 |
| 📈 Plane as Figure 1 | 🟠 Claude v5 C1 |
| 🛡️ Harm on XSTest plane | 🟢🟠 both, v5 C2 |
| ⚖️ Dominance statistic | 🟢🟠 both, v5 C5 |
| 📉 Objective-driven harm | 🟠 Claude v5 C3 |
| 🔁 Resampled answers | 🟢🟠 both · 📜 shuX |
| ⚖️ Qwen second judge | 🟠 Claude v6 C4 |
| 🧑‍⚖️ Scorer validation | 🟢🟠 both · 📜 shuX |
| 🚨 Severity tiers | 🟠 Claude v6 C3 |
| 🧮 Loading-by-scorer contrasts | 🟢 ChatGPT v6 C2 |
| ⏱️ Run-on cost | 🟠 Claude v6 C5 |
| 🗂️ Held-out by category | 🟢 ChatGPT v6 C5 |
| 📦 Audit code link | 🟢 ChatGPT v6 C4 |
| ⏹️ End-of-turn stopping check | 🟢 ChatGPT v6, row 3 |
| 🧬 Two-contract training | 🟢🟠 both, v7 |
| 🧪 Prescription test, SFT chain | 🟠 Claude v7 C1 |
| 📐 Non-identifiability, counterexample | 🟢 ChatGPT v7 C1 |
| 📐 Proposition 2 | 🟠 Claude v7 C2 |
| 🧸 Toy experiment | 🟢 ChatGPT v7 C3 |
| 🧲 Gradient coupling | 🟠 Claude v7 C4 |
| 📏 Drift band | 🟠 Claude v7 C3 |
| 🖼️ Own lead figures | 🟠 Claude Part E |
| 📏 Capability line | 📜 shuX |
| 🧪 No-KL ablation | 📜 shuX |
| 🌱 Seed retrains | 📜 shuX · 🟢 Part E |
| 🦙 Second backbone | 📜 all three |
| 🆚 SimPO, KTO | 📜 gMno |
| 🎛️ Beta, lambda sweep | 📜 shuX |
| 🗡️ Jailbreak test | 📜 gMno |
| 💸 Training cost | 📜 KpHA |
| 🔗 Data link decision | 🟠 page checkers |
