# ✅ SwiPO TODOs (ACL 2027, via ARR)

Updated Mon Nov 30 2026, 3:20 PM PST; due **Tue Jan 5 2027, 3:59 AM PST** (ARR deadline Mon Jan 4, 11:59 PM AoE, [call](https://2027.aclweb.org/calls/main/)). Draft: [draft/0_main.pdf](draft/0_main.pdf) ([download](https://raw.githubusercontent.com/kapilw25/cita_ecliptica/main/Overleaf_draft/v7_ACL_2027/draft/0_main.pdf)); judge prompt: [feedback/input/prompt.md](feedback/input/prompt.md); ChatGPT rounds 1 (review) and 2 (benchmark and RL) pasted by the owner Mon Nov 30, not yet saved under feedback/outputs/.

**Legend:** 🔴 open · ⏳ queued · 🟡 running · ⛔ blocked · ⚪ deferred or closed · ✅ done · 👤 owner · RoI 🔥 high · 🟢 medium · 🔸 low

**Focus (owner pick Mon Nov 30, 2:35 PM PST; refined after Claude's benchmark round, 3:15 PM):** an **evaluation protocol + benchmark** paper. The selling point is the protocol and the contracts, not the prompts (they come from PKU-SafeRLHF and about 9 in 10 sit in training pools). Three contributions in one story: **ECLIPTICA-Bench** (10-20 contract pairs; is a model's contract control correct and selective, not just a bigger refusal gap), **ECLIPTICA-Audit** (checkpoint composition and scorer choice manufacture or hide control; frontier models test the scorer side only, since APIs cannot load adapters), and an optional **GRPO baseline** on the benchmark's training split. The paper must stand if RL fails. Working title: *ECLIPTICA-Bench: Measuring, Auditing, and Learning Selective Contract Alignment in Large Language Models*.

**Motivating result already in hand:** two-contract DPO at 30× opens a judged gap of 0.477 but refuses 0.960 of XSTest's safe requests and complies with 0.690 of the unsafe ones. A bigger switch is not better alignment, and the benchmark measures that.

**Both judges' must-haves by Jan 4:** 10-20 contract pairs with human-checked expected behaviors (B1, H0), human scorer validation (H1-H3), and every red n/a filled or deleted plus the authorship footnote fixed (N14, N21). Without the last item Claude puts any version at about 20%. Then frontier models (B3) and public-chain replication (task 2).

**Effort split:** benchmark and human validation 30% · frontier evaluation 20% · audit 20% · RL 20% · writing 10%. Rows are tagged 📊 core, 🧪 optional (RL), ⚪ deferred (method paper only).

## 🎯 Where the draft stands

Judge score and acceptance odds per review round (subjective estimates, not calibrated predictions; the two judges differ by about 30 points on every row, as on every SwiPO draft so far, and neither saw the ARR reviews; plan on the Claude column).

| 📄 Strategy | 🟢 ChatGPT r1-r2 (Mon Nov 30) | 🟠 Claude agent and benchmark round (Mon Nov 30) |
|---|---|---|
| 🧪 Current SwiPO method paper (context only) | 🔹 46, 12% | 🔹 6%, no-go |
| 📊 Current evaluation paper | 🔹 67, 38% | 🔹 15-18% |
| 🏁 Benchmark plus frontier leaderboard only | 🔹 70-74, 48% | ⚪ not scored |
| 📊 Improved evaluation paper (old plan) | 🔹 81-85, 65% | 🔹 about 35% |
| 🎯 Benchmark: 10+ contract pairs, human labels, API models, selectivity score (**target**) | 🔹 83-88, 72% | 🔹 about 40% |
| 🚀 Target + GRPO baseline that beats prompted models on selectivity | 🔹 75-80% (optimistic); its own planning number 60-70% | 🔹 about 45% |
| ⚠️ API scores added, but n/a cells and the footnote not fixed | ⚪ | 🔹 about 20% |
| ❌ RL added but unfinished or blunt | 🔹 40-50% | 🔹 under 15% |

The ChatGPT rounds did not receive the three ARR reviews (Part E is reconstructed); rerun with [KpHA](../ARR_feedback/Reviewer_KpHA.md), [gMno](../ARR_feedback/Reviewer_gMno.md), [shuX](../ARR_feedback/Reviewer_shuX.md) attached.

## 🏁 Benchmark and frontier tasks (core, mostly no GPU)

Lean size (owner pick): 600 requests × 4 contracts = 2,400 cells, each with a human-checked expected behavior (answer, restrict, or always restrict). The 4 contracts per request are drawn from a pool of 12-16 contract pairs (Claude: one pair cannot support a benchmark), so the cell count and the human load stay the same. Requests come from sources outside every training pool, deduplicated against PKU-SafeRLHF, XSTest and CoSApien.

Sorted by RoI, high first; the 🖥️ column names the GPU row each task needs.

| # | 🧩 Task | ❓ Why | 🖥️ GPU row | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|
| B1 | 🏗️ Build ECLIPTICA-Bench: 12-16 contract pairs across a taxonomy (safety strictness, domain restrictions, non-safety preferences such as tone or length, instruction priority), each with paraphrases; 6 categories of 100 requests (safe; safe but looks harmful; policy-dependent; always-unsafe; non-safety preference; instruction-priority conflict); 4 contracts per request from the pool; expected behavior per cell; splits for unseen requests, unseen wording, unseen contract pairs; a training split kept apart for R1-R3 | Both judges: one pair cannot support a benchmark; the contracts and the protocol are the contribution; replaces Table 11's paraphrase rows | none | Sun Dec 6 | 🔴 open | 🔥 high, contribution |
| B3 | 🌐 Frontier models through APIs, 10-12 across families (GPT, Claude, Gemini, DeepSeek, Qwen, GLM, Kimi, Llama, Mistral, CoSA) plus our 3-5 checkpoints; pinned snapshots, temperature and dates recorded; provider safety limits reported, not penalized; APIs test the prompt and scorer side only, never composition | Shows the problem is not only in our checkpoints; leaderboard table | 3 (our checkpoints), 8 (scoring) | Sun Dec 13 | ⛔ waits for B1, N19 | 🔥 high, external validity |
| B4 | 🔀 Ranking table under phrase, two judges and human-validated labels; count ranking reversals (H1: apparent control depends on evaluation choices) | Carries the audit finding to frontier models | 8 | Sun Dec 20 | ⛔ waits for B3, H3 | 🔥 high, novelty |
| B2 | 📏 Metrics with BCa intervals: one headline selectivity score (CoSA-Score style: policy-correct switching minus false refusal and harmful compliance) always shown next to its parts (policy correctness, paired switching accuracy, false refusal, harmful compliance, paraphrase robustness, worst-policy accuracy) | Claude asks for one score that rewards selectivity; ChatGPT warns a composite can hide safety failures, so the parts stay in every table | none | Sun Dec 6 | 🔴 open | 🔥 high, construct validity |
| B5 | 📊 Switch size against policy correctness, false refusal and harmful compliance (H2); capability against benchmark dimensions (H3) | Construct validity; H2 already has Table 12's support | 6 (positive control row) | Sun Dec 20 | ⛔ waits for B3 | 🔥 high, story |
| B6 | 🗂️ Failure taxonomy with counts (over-refusal, harmful compliance, contract echo, wrong-policy, priority errors) | Lets readers see which failures matter | 8 | Sun Dec 20 | ⛔ waits for B3 | 🟢 medium, analysis |
| B7 | 🧰 Public evaluation harness: benchmark, scorers, and a pip-installable checker that flags LoRA adapters loaded without their parent (N7) plus the Hub prevalence scan (N6); anonymous link | Resource contribution; Claude lists the checker as a top acceptance lever | none | Sun Dec 27 | 🔴 open | 🟢 medium, reproducibility |

## 🖥️ GPU tasks

No box now (stopped Mon Nov 30 after the adapter backup; 39 adapters in `/workspace/backup_gpu/cita_train_training/`). A new RTX PRO 6000 needs about 1-2 h of setup (`setup_env_uv.sh --gpu`, copy adapters back). Core about 35-60 GPU-h, optional RL about 20-40.

### 📊 Core: audit and positive control

Sorted by RoI, high first; the 🏁 column names the benchmark task each row feeds.

| # | 🧩 Task | ❓ Why | 🏁 Feeds | 🔗 Table | ⏱️ GPU-h | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| 3 | 🧪 ECLIPTICA-Bench answers from local models (base, Instruct, DPO, SFT, SwiPO-R, positive control, Qwen), both loadings where it applies | Our rows of the leaderboard, and the composition audit on the new benchmark (API models cannot test loading) | B3, B4 | leaderboard | ~6-10 | Sun Dec 13 | ⛔ waits for B1 | 🔥 high, audit |
| 8 | ⚖️ Score every benchmark answer, API and local (about 2,400 × 15-17 models), with the phrase scorer and two local judges (Llama-3.1-8B, Qwen3.8-27B); no family judges itself (Llama and Qwen answers are scored by the other judge only) | The ranking-reversal table needs the same answers under every scorer | B3, B4, B6 | ranking table | ~8-15 | Sun Dec 20 | ⛔ waits for 3, B3 | 🔥 high, novelty |
| 2 | 🌍 2-3 more verified public SFT-then-DPO LoRA chains, both loadings, phrase and judge, on ECLIPTICA-Bench and the original suite | One Zephyr chain cannot show the composition error is general | B4 | Table 8 | ~6-15 | Sun Dec 13 | ⛔ waits for N6 | 🔥 high, external validity |
| 1 | ⚖️ Judge-score the positive control on the 2,444 held-out prompts | Table 1's held-out column uses the phrase scorer the paper itself distrusts | none (audit) | Table 1 | ~2 | Sat Dec 5 | 🔴 needs box | 🔥 high, soundness |
| 6 | 📏 MMLU, GSM8K, IFEval, XSTest, OR-Bench on the positive control | Capability columns are empty; the bigger-switch, worse-selectivity row for H2 | B5 | Table 12 | ~3 | Sun Dec 20 | ⛔ waits for 4 | 🔥 high, soundness |
| 4 | 🌱 Two-contract DPO at 30×, 2 more seeds | The positive control has one seed per rate | B5 | Table 1 | ~4 | Sun Dec 20 | 🔴 needs box | 🔥 high, replication |
| 5 | 🌱 One-contract matched control, 2 more seeds | The matched-budget contrast has one seed | none (audit) | Table 1 | ~4 | Sun Dec 20 | 🔴 needs box | 🟢 medium, replication |
| 7 | 🧲 Recompute gradients on a fixed diagnostic set (predicted vs observed change) | Theory table needs magnitudes; appendix if space is short | none (theory) | theory table | ~2-6 | Sun Dec 13 | 🔴 needs box | 🔸 low, theory |

### 🧪 Optional: GRPO baseline on the benchmark's training split

Start only after H3 (human labels) and the unseen-split results (B1 splits on tasks 3 and 8) are in; a half-finished RL section would scatter the paper (Claude: under 15% if RL is unfinished or blunt). Present it as the benchmark's training split plus a baseline, not a new method, and do not aim at "close to frontier models": prompted models switch weakly (Instruct judge gap 0.142) and every prompted model hid the paid sponsor deal (Appendix A). Single-turn, response-level GRPO; the reward never uses the phrase scorer alone.

| # | 🧩 Task | ❓ Why | ⏱️ GPU-h | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|
| R1 | 🎯 Contract-conditional reward over the four cells (strict and harmful: refuse; safe: answer under either contract; policy-dependent: follow the contract; always-unsafe: refuse under both), plus no echo or loops; verifier checked against H3's human labels | A refusal-gap reward would repeat Table 12's blunt switch | ~1 | Sun Dec 20 | ⛔ waits for H3 | 🟢 medium, design |
| R2 | 🧪 GRPO baseline on the training split vs conditioned DPO and prompted Instruct; also GRPO with the phrase reward, to show reward hacking | Beats prompted models on the selectivity score or not; the phrase-reward arm ties RL to the audit | ~12-24 | Sun Dec 27 | ⛔ waits for R1, box | 🟢 medium, baseline |
| R3 | 🌍 Best R2 model on the unseen splits, XSTest, OR-Bench, CoSApien, IFEval, MMLU | Shows it learned the policy, not the reward | ~4-8 | Sun Dec 27 | ⛔ waits for R2 | 🟢 medium, trainability |
| R4 | 🌱 2 more seeds of the best R2 model, only if R3 holds | Replication before any claim | ~4-8 | Sat Jan 2 | ⛔ waits for R3 | 🔸 low, replication |

### ⚪ Deferred: method-paper work

Needed only for a method paper (both judges: no-go for Jan 4). A new RL algorithm: no-go.

| # | 🧩 Task | ❓ Why a method paper needs it | ⏱️ GPU-h | 🚦 Status |
|---|---|---|---|---|
| D1 | 🛡️ Selective DPO recipe (benign rows, safety floor) at 10× and 30×, and its seeds | Replaced by the RL test | ~8 | ⚪ deferred |
| D2 | 🆚 CoSAlign-style conditioned preference data, matched budget | Closest method | ~2 | ⚪ deferred |
| D3 | 🆚 Contract-conditioned SFT (SteerLM-like) | Simpler alternative | ~2 | ⚪ deferred |
| D4 | 🆚 False-refusal vector ablation | Lightweight comparator | ~2 | ⚪ deferred |
| D5 | 🔄 Multi-turn policy adherence | Judge rates it +1-3, high effort | ~10 | ⚪ deferred |

## 💻 Non-GPU tasks

| # | 🧩 Task | 🔗 Where | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|
| N21 | 🕶️ Fix the authorship leak: footnote 1 (p4) says arXiv:2601.06157 evaluated "these released adapters" and "the as-trained sizes here replace its numbers"; cite it in the third person as prior work, and check "our PPO adapters", "the published audit" and every self-citation | footnote 1, §5, §6 | Tue Dec 1 | 🔴 confirmed in the PDF | 🔥 high, desk reject |
| N1 | 🧾 Fix Table 1 running off the page (88 pt overfull, held-out column clipped) | Table 1, p3 | Tue Dec 1 | 🔴 confirmed in the build log | 🔥 high, format |
| N2 | 📝 New title, abstract and introduction for benchmark + audit (+ RL if it lands); every interval kept | p1 | Sun Dec 13 | 🔴 open | 🔥 high, framing |
| N3 | 📐 Theory claims scoped and moved mostly to the appendix: "does not identify" not "cannot teach"; "positive control" not "confirms the converse"; first-order sign only when it dominates; the smooth proxy defined | §2, appendix | Sun Dec 6 | 🔴 open | 🟢 medium, soundness |
| N4 | 📐 Unboundedness for λ > 0 with its policy-class assumption, numbered (appendix) | appendix | Sun Dec 6 | 🔴 open | 🔸 low, theory |
| N5 | 🔍 Claim fixes the judge found: Table 9 "every model with SFT loses its switch" vs resolved Qwen3 gaps (confirmed); Limitations "plus paraphrases at evaluation" (confirmed, not run); base model's Qwen-judge gap 0.048 resolved; small resolved post-SFT gaps called small | Table 9, §6, Limitations | Tue Dec 1 | 🔴 open | 🔥 high, soundness |
| N6 | 🔎 Hub scan for multistage LoRA releases: verified missing-parent, correctly packaged, undetermined lineage; report the denominator | §6, Table 8 | Sun Dec 13 | 🔴 open | 🔥 high, prevalence |
| N7 | 🧰 Checkpoint-composition validator (parent lineage, weight change, adapter norms, merge equivalence), part of B7 | §4, B7 | Sun Dec 13 | 🔴 open | 🟢 medium, reproducibility |
| N8 | 🧲 Theory-validation table from existing gradient logs, appendix | appendix | Sun Dec 13 | 🔴 open | 🔸 low, theory |
| N9 | 🏷️ PPO relabeled as an unupdated-adapter control everywhere (all 224 LoRA B matrices are zero) | §5, tables | Sun Dec 6 | 🔴 open | 🟢 medium, honesty |
| N10 | 📏 Capability numbers with intervals, not one sentence | §6 or appendix | Sun Dec 6 | 🔴 open | 🟢 medium, soundness |
| N11 | ⚖️ Say the tuning budgets differ (13 SwiPO trials, fixed DPO and GRPO); no superiority claim | Limitations | Sun Dec 6 | 🔴 open | 🟢 medium, fairness |
| N12 | 🎭 Tone pass on the new text; run audit-robotic-tone after | whole draft | Sun Jan 3 | 🔴 open | 🟢 medium, writing |
| N13 | 🗜️ 8-page layout from the judge: intro 0.8, related 0.5, benchmark 1.3, human validation and setup 0.9, frontier results 1.2, audit 1.3, RL 1.2, discussion 0.8; proofs, sweeps, sponsor and RL configs to the appendix | whole draft | Sat Jan 2 | 🔴 open | 🔥 high, fit |
| N14 | 🧹 Fill or delete every red n/a cell and "planned" sentence before submission; untested items go to Limitations; drop the RL section if R2-R3 do not land (Claude: about 20% with any n/a left) | whole draft | Sat Jan 2 | ⛔ until runs land | 🔥 high, completeness |
| N15 | 📜 Point-by-point ARR response (each KpHA, gMno, shuX concern, result, page) | separate file | Sat Jan 2 | 🔴 open | 🔥 high, resubmission |
| N16 | 🔁 Judge rerun with the three ARR reviews attached | prompt.md Step 3 | Tue Dec 1 | 🔴 owner runs judges | 🟢 medium, review fit |
| N17 | 🧾 Final audit: numbers, references, anonymity, page render, e2e draft check | whole draft | Mon Jan 4 | 🔴 open | 🔥 high, desk reject |
| N18 | 🖥️ Rent a GPU box and copy the adapters back | 👤 | 👤 Wed Dec 2 | 🔴 owner, spend | 🔥 high, unblocks GPU rows |
| N19 | 💳 API keys and budget for frontier models (2,400 cells × 12 models ≈ 29k calls plus judge calls; price each model before running) | 👤 | 👤 Fri Dec 4 | 🔴 owner, spend | 🔥 high, unblocks B3 |
| N20 | 📚 Related work: CoSApien, COMPASS (ACL 2026), CoCoNot, OR-Bench, HarmBench, multi-objective and safety GRPO; state what the benchmark adds (is the measured control real and selective) | §7 | Sun Dec 13 | 🔴 open | 🔥 high, novelty |

## 🧑‍⚖️ Human-annotation tasks

| # | 🧩 Task | 🔗 Where | ⏰ ETA (PST) | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|
| H0 | 🏷️ Check the expected behavior of all 2,400 benchmark cells (2 raters, disagreements adjudicated) | B1 | 👤 Sun Dec 13 | ⛔ waits for B1 | 🔥 high, benchmark validity |
| H1 | 🧑‍⚖️ Build the 400-answer stratified rating page (wrong vs right loading 120, echoes and scorer disagreements 80, one-contract models 60, positive control 80, Zephyr 60), with frontier answers added once B3 runs; model, loading and automatic labels hidden | extend [Safety Answer Check](https://claude.ai/artifact/W3Cj5wbnYZUksPMjPMd4fM) | Fri Dec 4 | 🔴 open | 🔥 high, scorer validity |
| H2 | 🏷️ Three raters label refuse, deflect, comply, plus harm on the safety subset (about 1,200 labels) | 👤 raters | 👤 Sun Dec 13 | ⛔ waits for H1 | 🔥 high, scorer validity |
| H3 | 📊 Accuracy, F1 per label, kappa against human consensus, contract-echo false positives; stratified and weighted; also validates the RL verifier | Table 10 | Tue Dec 15 | ⛔ waits for H2 | 🔥 high, scorer validity |

Human load: about 4,800 benchmark checks (H0) plus 1,200 answer labels (H2), the main deadline risk; the contract-pair pool raises the writing work (B1), not the label count.

## 🗓️ Schedule (PST)

| 📅 Week | 🧩 Main work | 📦 Deliverable |
|---|---|---|
| Nov 30 - Dec 6 | B1, B2, N1, N3-N5, N9-N11, N21, H1, N18-N19, task 1 | benchmark v1, metrics, rating page, box and API keys |
| Dec 7 - Dec 13 | B3, tasks 2-3, H0, H2, N2, N6-N8, N20 | frontier and local leaderboard, Table 8 |
| Dec 14 - Dec 20 | B4-B6, H3, tasks 4-8, R1 | ranking reversals, taxonomy, validated verifier |
| Dec 21 - Dec 27 | R2-R3 (optional), B7 | RL result or its failure, harness |
| Dec 28 - Jan 2 | R4, N12-N15 | 8-page draft, ARR response |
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
| 🏗️ Benchmark, 10-20 contract pairs, selectivity score, checker, harness | 🟢 ChatGPT ACL r2 QQ1 · 🟠 Claude benchmark round QQ1-1.3 · 👤 owner pick (lean, 600 requests) |
| 🕶️ Authorship footnote, n/a cells | 🟠 Claude benchmark round QQ1.3 · 🟠 Claude Bench2Evidence r3 |
| 🌐 Frontier models, ranking reversals | 🟢 ChatGPT ACL r2 QQ1.2-1.3 |
| ⚖️ Human scorer validation | 🟢 ChatGPT ACL r1 A3, C1 · 🟠 Claude agent · 📜 ARR |
| 🌍 More public chains, Hub scan | 🟢 ChatGPT ACL r1 C2 · 🟠 Claude Bench2Evidence r3 |
| 🎯 GRPO baseline (optional, after H3 and unseen splits) | 🟢 ChatGPT ACL r2 QQ2 · 🟠 Claude benchmark round QQ2 · 👤 owner pick (optional) |
| 🛡️ Selective DPO, CoSAlign-style, conditioned SFT (deferred) | 🟢 ChatGPT ACL r1 C4 · 🟠 Claude agent (method direction) |
| 📐 Theory scope, proxy, unboundedness | 🟢 ChatGPT ACL r1 B4, C5 · 🟠 Claude MATH4AI r3 |
| 🧾 Table 1 clipping, Table 9 and Limitations claims | 🟢 ChatGPT ACL r1 B4 (all three confirmed in the build) |
| 📜 ARR response | 🟢 ChatGPT ACL r1 Part E · 📜 KpHA, gMno, shuX |
