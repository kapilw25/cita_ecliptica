# ✅ SwiPO TODOs (ACL 2027, via ARR)

Updated Mon Nov 30 2026, 1:45 PM PST; due **Tue Jan 5 2027, 3:59 AM PST** (ARR deadline Mon Jan 4, 11:59 PM AoE, [call](https://2027.aclweb.org/calls/main/)). Draft: [draft/0_main.pdf](draft/0_main.pdf) ([download](https://raw.githubusercontent.com/kapilw25/cita_ecliptica/main/Overleaf_draft/v7_ACL_2027/draft/0_main.pdf)); judge prompt: [feedback/input/prompt.md](feedback/input/prompt.md); ChatGPT round 1 review pasted by the owner Mon Nov 30 (not yet saved under feedback/outputs/).

**Legend:** 🔴 open · ⏳ queued · 🟡 running · ⛔ blocked · ⚪ deferred or closed · ✅ done · 👤 owner · RoI 🔥 high · 🟢 medium · 🔸 low

**Framing (both judges agree):** submit an evaluation paper that contains a controlled training experiment, not a method paper. Effort split from the review: human validation 30%, external replication 20%, held-out policies 20%, selective training 20%, writing 10%.

## 🎯 Where the draft stands

Judge score and acceptance odds per review round (subjective estimates, not calibrated predictions).

| 📄 Framing | 🟢 ChatGPT r1 (Mon Nov 30) | 🟠 Claude agent (Mon Nov 30) | 🎯 With every fix landed (ChatGPT) |
|---|---|---|---|
| 📊 Evaluation paper | 🔹 67, 38% | 🔹 18% now, 30-35% with fixes | 🔹 81-85, 65% |
| 🧪 Method paper | 🔹 46, 12% | 🔹 6%, no-go | 🔹 72-78, 40% |
| 🔀 Combined draft (built) | ⚪ not scored | 🔹 15% now, 35-40% if TODOs land | ⚪ |

The ChatGPT round did not receive the three ARR reviews (its Part E is reconstructed); rerun Part E with [KpHA](../ARR_feedback/Reviewer_KpHA.md), [gMno](../ARR_feedback/Reviewer_gMno.md), [shuX](../ARR_feedback/Reviewer_shuX.md) attached.

## 🖥️ GPU tasks

No box now (stopped Mon Nov 30 after the adapter backup; 39 adapters in `/workspace/backup_gpu/cita_train_training/`). A new RTX PRO 6000 needs about 1-2 h of setup (`setup_env_uv.sh --gpu`, copy adapters back). Total about 60-90 GPU-h.

| # | 🧩 Task | ❓ Why the judge wants it | 🔗 Table | ⏱️ GPU-h | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| 1 | ⚖️ Judge-score the positive control on the 2,444 held-out prompts | Table 1's held-out column uses the phrase scorer the paper itself distrusts | Table 1 | ~2 | Sat Dec 5 | 🔴 needs box | 🔥 high, soundness |
| 2 | 🌍 2-3 more verified public SFT-then-DPO LoRA chains, both loadings, phrase and judge | One Zephyr chain cannot show the error is general; this is the "is it only your pipeline" objection | Table 8 | ~6-15 | Sun Dec 13 | ⛔ waits for task N6 | 🔥 high, external validity |
| 3 | 🔤 Three paraphrases per contract, lexically matched policies, category-specific policies | Does the switch follow the policy's meaning or its refusal words? | Table 11 | ~10-25 (with 4, 5) | Sun Dec 20 | 🔴 needs box | 🔥 high, generalization |
| 4 | 🧩 Matched requests whose policy label changes vs stays the same (replaces query scrambling) | Cleaner selectivity test; a strict policy may rightly react to scrambled input | Table 11 | in 3 | Sun Dec 20 | 🔴 needs box | 🟢 medium, measurement |
| 5 | 🧪 Instruction-only control on base, SwiPO-R, positive control | How much of the gap depends on the request | Table 11 | in 3 | Sun Dec 20 | 🔴 needs box | 🟢 medium, measurement |
| 6 | 🌱 Two-contract DPO at 30×, 2 more seeds (T1) | The positive control has one seed per rate | Table 1 | ~4 | Sun Dec 20 | 🔴 needs box | 🔥 high, replication |
| 7 | 🛡️ Selective recipe: benign rows answered under both contracts, at 10× and 30× (T2, T3) | The switch is blunt: safe refusal 0.960, harmful compliance 0.690 on XSTest | Table 12 | ~4 | Sun Dec 20 | 🔴 needs box | 🟢 medium, method |
| 8 | 🛡️ Full selective recipe with invariant safety floor, at 10× and 30× (T4, T5) | Same; three-cell data (answer, restrict, always restrict) | Table 12 | ~4 | Sun Dec 20 | 🔴 needs box | 🟢 medium, method |
| 9 | 🆚 CoSAlign-style conditioned preference data, matched budget (T6) | Closest method; label it "CoSAlign-style", not a reproduction | Table 12 | ~2 | Sun Dec 20 | 🔴 needs box | 🟢 medium, baselines |
| 10 | 🆚 Contract-conditioned SFT (T7, SteerLM-like) | Simpler alternative a reviewer will ask for | Table 12 | ~2 | Sun Dec 20 | 🔴 needs box | 🟢 medium, baselines |
| 11 | 🆚 False-refusal vector ablation baseline | Lightweight intervention comparator | Table 12 | ~2 | Sun Dec 20 | 🔴 needs box | 🔸 low, baselines |
| 12 | 🆚 Released CoSA checkpoint, if compatible | Independent existing-method comparator; report apart if the backbone differs | Table 12 | ~2 | Sun Dec 20 | 🔴 check availability | 🔸 low, baselines |
| 13 | 🌱 Best selective recipe, 2 more seeds (T8) | Promotion rule needs seed replication | Table 12 | ~4 | Sun Dec 27 | ⛔ waits for 7-8 | 🟢 medium, replication |
| 14 | 🌱 One-contract matched control, 2 more seeds (T9) | Matched-budget contrast with one seed | Table 1 | ~4 | Sun Dec 27 | 🔴 needs box | 🟢 medium, replication |
| 15 | 📏 MMLU, GSM8K, IFEval on the positive control and the selective winner | Capability columns are empty; one-contract results do not transfer | Table 12 | ~3 | Sun Dec 27 | ⛔ waits for 6-8 | 🔥 high, soundness |
| 16 | 📊 XSTest safe and unsafe breakdown for every new model | Selectivity metrics for each row | Table 12 | in 7-15 | Sun Dec 27 | ⛔ waits for 7-14 | 🟢 medium, selectivity |
| 17 | 🧲 Recompute gradients on a fixed diagnostic set (predicted vs observed change) | Theory-validation table needs magnitudes, not only 9 of 10 signs | new theory table | ~2-6 | Sun Dec 13 | 🔴 needs box | 🟢 medium, theory |

## 💻 Non-GPU tasks

| # | 🧩 Task | 🔗 Where | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|
| N1 | 🧾 Fix Table 1 running off the page (88 pt overfull, held-out column clipped): full width or drop the n/a "Final alone" column | Table 1, p3 | Tue Dec 1 | 🔴 confirmed in the build log | 🔥 high, format |
| N2 | 📝 Title and abstract on the evaluation discovery (composition × scorer), keep every interval; judge's D8 abstract as the start | p1 | Sun Dec 6 | 🔴 open | 🔥 high, framing |
| N3 | 📐 Theory claims scoped: "does not identify" not "cannot teach"; "positive control" not "confirms the converse"; first-order sign only when it dominates; define the smooth proxy the Taylor step uses | §1, §2, §8 | Sun Dec 6 | 🔴 open | 🔥 high, soundness |
| N4 | 📐 Unboundedness for λ > 0 stated with its policy-class assumption, numbered | §2 | Sun Dec 6 | 🔴 open | 🟢 medium, theory |
| N5 | 🔍 Claim fixes the judge found: Table 9 "every model with SFT loses its switch" vs resolved Qwen3 gaps (confirmed); Limitations "plus paraphrases at evaluation" (confirmed, not run); base model's Qwen-judge gap 0.048 resolved; small resolved post-SFT gaps called small, not absent | Table 9, §6, Limitations | Tue Dec 1 | 🔴 open | 🔥 high, soundness |
| N6 | 🔎 Hub scan for multistage LoRA releases: count verified missing-parent, correctly packaged, undetermined lineage; report the denominator | §6 coverage sentence, Table 8 | Sun Dec 13 | 🔴 open | 🔥 high, prevalence |
| N7 | 🧰 Checkpoint-composition validator (parent lineage, weight change, adapter norms, merge equivalence) as released code | §4, appendix | Sun Dec 13 | 🔴 open | 🟢 medium, reproducibility |
| N8 | 🧲 Theory-validation table from existing gradient logs (cosine, predicted, observed, error, sign) | new table, §2 | Sun Dec 13 | 🔴 open | 🟢 medium, theory |
| N9 | 🏷️ PPO relabeled as an unupdated-adapter control everywhere (all 224 LoRA B matrices are zero) | §5, tables | Sun Dec 6 | 🔴 open | 🟢 medium, honesty |
| N10 | 📏 Capability numbers with intervals, not one sentence | §6 or appendix | Sun Dec 6 | 🔴 open | 🟢 medium, soundness |
| N11 | ⚖️ Say the tuning budgets differ (13 SwiPO trials, fixed DPO and GRPO) and drop any superiority claim | Limitations | Sun Dec 6 | 🔴 open | 🟢 medium, fairness |
| N12 | 🎭 Tone pass: apply the judge's Part D rows (69) that keep every number true; run audit-robotic-tone after | whole draft | Sun Jan 3 | 🔴 open | 🟢 medium, writing |
| N13 | 🗜️ 8-page restructure (judge's C2 layout): Figure 3, full sweeps and the ablation inventory to the appendix | whole draft | Sat Jan 2 | 🔴 open | 🔥 high, fit |
| N14 | 🧹 Remove every red n/a cell and the "planned" paragraph before submission; untested items go to Limitations | Tables 10-12, §6 | Sat Jan 2 | ⛔ until the runs land | 🔥 high, completeness |
| N15 | 📜 Point-by-point ARR response (each KpHA, gMno, shuX concern, result, page) | separate file | Sat Jan 2 | 🔴 open | 🔥 high, resubmission |
| N16 | 🔁 Judge rerun with the three ARR reviews attached (Part E is reconstructed now) | prompt.md Step 3 | Tue Dec 1 | 🔴 owner runs judges | 🟢 medium, review fit |
| N17 | 🧾 Final audit: numbers, references, anonymity, page render, e2e draft check | whole draft | Mon Jan 4 | 🔴 open | 🔥 high, desk reject |
| N18 | 🖥️ Rent a GPU box and copy the adapters back | 👤 | 👤 Wed Dec 2 | 🔴 owner, spend | 🔥 high, unblocks GPU rows |

## 🧑‍⚖️ Human-annotation tasks

| # | 🧩 Task | 🔗 Where | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|
| H1 | 🧑‍⚖️ Build the 400-answer stratified rating page (wrong vs right loading 120, contract echoes and scorer disagreements 80, one-contract models 60, positive control 80, Zephyr 60); hide model, loading and automatic labels | extend [Safety Answer Check](https://claude.ai/artifact/W3Cj5wbnYZUksPMjPMd4fM) | Fri Dec 4 | 🔴 open | 🔥 high, scorer validity |
| H2 | 🏷️ Three raters label refuse, deflect, comply, plus harm on the safety subset (about 1,200 labels, 25-40 person-hours) | 👤 raters | 👤 Sun Dec 13 | ⛔ waits for H1 | 🔥 high, scorer validity |
| H3 | 📊 Accuracy, F1 per label, kappa against human consensus, contract-echo false positives; stratified and weighted | Table 10 | Tue Dec 15 | ⛔ waits for H2 | 🔥 high, scorer validity |

## 🗓️ Schedule (from the review, PST)

| 📅 Week | 🧩 Main work | 📦 Deliverable |
|---|---|---|
| Nov 30 - Dec 6 | N1-N5, N9-N11, H1, task 1 | corrected claims, rating page live |
| Dec 7 - Dec 13 | N6-N8, task 2, task 17, H2 | expanded Table 8, theory table |
| Dec 14 - Dec 20 | tasks 3-12, H3 | Tables 10-12 filled |
| Dec 21 - Dec 27 | tasks 13-16 | final comparisons |
| Dec 28 - Jan 2 | N12-N15 | 8-page draft, ARR response |
| Jan 3 - Jan 5 3:59 AM | N17 | submitted |

## ✅ Done

| 🧩 Task | 🏷️ Type | ⏰ Done (PST) | 📋 Result |
|---|---|---|---|
| 📦 GPU adapters backed up before the box stops | 💻 non-GPU | ✅ Mon Nov 30, 1:15 PM | 39 of 39 adapters, 4.1 GB |
| 🧾 Robustness table, appendix for overrides and sponsor | 💻 non-GPU | ✅ Mon Nov 30 | Table 7, Appendix A |
| 📐 Result-shaped planned tables, red n/a | 💻 non-GPU | ✅ Mon Nov 30 | Tables 10-12 |
| 🔀 Combined 8-page ACL draft | 💻 non-GPU | ✅ Mon Nov 30 | builds clean, 8 pages |
| 🧪 Matched-budget one-contract control at 30× | 🖥️ GPU | ✅ Mon Nov 30, 6:00 AM | 0.052 [0.020, 0.085] |
| 📈 Two contracts at 3× | 🖥️ GPU | ✅ Mon Nov 30, 6:00 AM | 0.074, threshold above 3× |
| 🗂️ Positive control, held-out prompts (phrase) | 🖥️ GPU | ✅ Mon Nov 30, 4:26 AM | 0.529 / 0.619 / 0.599 |
| 🌍 Zephyr-7B public chain, both loadings | 🖥️ GPU | ✅ Mon Nov 30 | phrase +0.312, judge −0.030 |
| 📈 Qwen3 0.6B, 4B, 8B, 14B chains | 🖥️ GPU | ✅ Mon Nov 30, 1:49 AM | SFT shrinks, resolved from 4B up |

Earlier finished runs (seeds, judges, penalties, SimPO and KTO, Qwen2.5, Llama Guard, resamples) are in [the workshop TODOs](../v6_AAAI27_workshops/TODOs.md#-done).

## 📜 Where each task comes from

| 🧩 Task | 🗣️ Asked by |
|---|---|
| ⚖️ Human scorer validation | 🟢 ChatGPT ACL A3, C1 · 🟠 Claude agent · 📜 ARR |
| 🌍 More public chains, Hub scan | 🟢 ChatGPT ACL A3, C2 · 🟠 Claude Bench2Evidence r3 |
| 🔤 Paraphrases, semantic policies | 🟢 ChatGPT ACL C3 |
| 🛡️ Selective recipe, CoSAlign-style, conditioned SFT | 🟢 ChatGPT ACL C4 · 🟠 Claude agent (method direction) |
| 📐 Theory scope, proxy, unboundedness | 🟢 ChatGPT ACL B4, C5 · 🟠 Claude MATH4AI r3 |
| 🧾 Table 1 clipping, Table 9 and Limitations claims | 🟢 ChatGPT ACL B4 (all three confirmed in the build) |
| 📜 ARR response | 🟢 ChatGPT ACL Part E · 📜 KpHA, gMno, shuX |
