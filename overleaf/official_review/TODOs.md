# 📋 TODOs from the official reviews

Every weakness, concern and requested revision in the five official reviews, merged where reviewers raised the same issue, with the fix
the reviewer asked for and the fix under the new research direction. This list and the
[TODOs from other papers](other_papers/TODOs.md) are the two working lists (owner, Thu Dec 24 2026); every open task is in the
[last table](#-open-tasks) here. The older task files are in [legacy](../legacy/). The status dots are recomputed every 15 minutes by
[todo_status.py](todo_status.py) from the task ids in each row (G, H, N, R).

**New research direction.** ACL 2027: diagnostic evaluation → mathematical characterization → validated ECLIPTICA-30K benchmark →
controlled training interventions. All four parts stay (owner, Thu Dec 24 2026). SwiPO goes to ACL only; the ICML slot is FactorJEPA's.

**Reviews:** [ACL ARR March 2026](ACL_ARR_2026_March_review.md) (meta-review 3Z1z, KpHA, shuX, gMno) ·
[LoyalAgents](AAAI_2027_Workshop_LoyalAgents_review.md) (Hi8M, MkJ1) · [MATH4AI](AAAI_2027_Workshop_MATH4AI_review.md)
(chairs, 6yVU, xj5P) · [SC4AI](AAAI_2027_Workshop_SC4AI_review.md) (chairs) · [Bench2Evidence](AAAI_2027_Bridge_Bench2Evidence_review.md) (AxaA, i24L, 9Di4).
R1 to R16 (LoyalAgents and MATH4AI) and R17 to R25 (Bench2Evidence) are rows of the [older task file](../legacy/TODOs.md); G, H and N are task ids.

**Status dots:** 🟢 done · 🟡 partly done or running · 🔵 queued · 🔴 open · ⚪ skipped for the new direction, or deferred. Reviewer column:
how much of the reviewer's ask is met (never 🟢 when our plan covers only part of it, ⚪ when the new direction drops it). Our column: the
status of the tasks named in the cell.

**Stage legend:** 🔍 diagnostic evaluation · 🧮 mathematical characterization · 📚 validated ECLIPTICA-30K · 🧪 controlled training
interventions · ✍️ writing · 🚫 outside the ACL paper

## 🔭 Scope and generality

![Does it still work beyond one model, one language, one source?](visuals/TODOs/01_scope.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O1** One model at one size, Llama-3.1-8B (meta-review, KpHA, shuX, gMno; MkJ1, R4; AxaA) | 🟡 Other families (Mistral, Gemma, Qwen) and sizes (3B, 70B) | 🟡 🔍 Run the protocol across models: matched one vs two-contract controls on Qwen3-8B and Mistral-7B (G16), the Qwen3 size chains, prompted Gemma and every prompted model in one appendix table (G11), prompted Llama-3.1-70B on all six contract pairs (G26), and the meaningless contracts on Qwen3-8B (G41). 🧪 The 70B factorial is deferred (G20) and stays a stated limitation (owner pick Sat Dec 19 2026: 100+ GPU-h before Jan 4) | 🖥️ GPU |
| **O2** English only, single-turn, no tools (MkJ1, R4; gMno: no multilingual analysis; AxaA; i24L: single-turn chat without tools; 9Di4: no retrieval or multi-turn) | ⚪ Multi-step interactions, tool use, multilingual deployments | 🟡 🔍 Multi-turn check, turns 1 to 10 (G25). Multilingual check in 3 languages (G28, owner pick Sat Dec 19 2026, replacing the Dec 7 drop). The override check puts the opposite contract in the user turn (G17). 🚫 Tool use and retrieval stay a stated limitation (owner pick Sat Dec 19 2026) | 🖥️ GPU |
| **O3** Only 10 instruction types, too few for real deployments (meta-review, KpHA, gMno; AxaA: only five unseen contract pairs) | 🟡 A broader taxonomy; more unseen contract pairs (AxaA) | 🟡 📚 ECLIPTICA-30K's 100-type contract inventory replaces the 10 types; stage 1 evaluates two axes, stance and delivery style, 10 settings each (G10), with the applicability audit (N1). The other eight axes, 80 types, on 120 questions (G40). 🧪 A switch trained on two writing styles, not on refusing (G39) (owner button Sun Dec 27 2026) | 🖥️ GPU |
| **O4** Prompts drawn only from HH-RLHF; creative writing, coding and tutoring missing (KpHA) | 🟡 Cover those domains | 🟡 ✍️ Correct the provenance first: contracts and prompts are author-written and the 1,222 evaluation requests come from PKU-SafeRLHF, not HH-RLHF (N2). 📚 Report the type × request-category table (N1); coding, creative writing and tutoring requests join the stance and style run (G29, owner pick Sat Dec 19 2026) | 🖥️ GPU |
| **O5** No analysis of interference or stability across many instructions (KpHA: 50 or 100; shuX suggestion 5) | 🟡 Per-instruction results, loss curves, an interference analysis | 🟢 🧪 Contract count k = 1, 2, 4, 8 at fixed exposure, 3 seeds (G18). 📚 Per-setting results on ECLIPTICA-30K stage 1 (G10) | ✅ done |

## 🆚 Baselines and novelty

![Is it more than DPO plus a prompt, and how do other methods do?](visuals/TODOs/02_baselines.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O6** Missing baselines: SimPO, KTO, multi-objective decoding, other safety and safety-alignment methods (meta-review, gMno, 6yVU, R15) | 🟡 Compare with them | 🟢 🔍 Every objective under one protocol: DPO, GRPO, SwiPO, SimPO and KTO retrained (G15), CoSAlign under our protocol (G8). Multi-objective decoding goes to related work | ✅ done |
| **O7** Not clearly more than DPO plus a prompt; at run time it looks like a system prompt (KpHA, shuX, gMno; SC4AI chairs: how it differs from DPO) | 🟢 Say what training adds that prompting cannot | 🟢 🔍 The paper no longer sells a method; it tests whether trained switches exist: prompted models beside trained ones in every table, and the factorial of one vs two contracts × 1× vs 30× (G12). ✍️ The novelty paragraph against CoSA (N3) | ✅ done |
| **O8** The switch mechanism is not separated from the rest of training (6yVU, R13) | 🟢 Separate the switch from the other training parts | 🟢 🧪 The matched factorial isolates contracts from rate and data (G12), with seeds (G6) and other backbones (G16) | ✅ done |
| **O9** The mandatory KL anchor is not shown to be necessary; the gradient analysis is standard DPO (shuX; meta-review on the knobs) | ⚪ KL ablation, joint (β, λ) sweep, several seeds; properties specific to the method | 🟢 🧮 Drop the mandatory-KL and Riemannian claims (G19 deleted, owner pick Mon Dec 7). The math section states what a contract-wise loss can and cannot teach (Propositions 1 to 5), tested on LLMs (G7) | ✅ done |
| **O35** The checks are established practice: transfer and over-refusal were already studied (CoSA, XSTest), and a similar aggregate refusal movement is not policy adherence comparable to CoSA (9Di4; i24L) | 🟢 Say what is new beyond combining existing practice; claim no policy adherence comparable to CoSA without helpfulness and safety under the policy | 🟢 ✍️ Novelty paragraph: credit CoSA and XSTest for transfer and over-refusal, claim only what they lack (composition, loading and scorer checks on the same answers), and compare with CoSAlign as refusal movement only (N3) | ✅ done |

## 🧮 Theory

![Is the math well defined, and does it match how we train?](visuals/TODOs/03_theory.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O10** Objective may be unbounded below; normalization unclear; ρ̄ never defined (chairs, 6yVU, xj5P, R8) | 🟢 Say what prevents it and what it means for the guarantees | 🟢 🧮 Define ρ̄, state the bound or the constraint that removes the unbounded direction, and say which results rely on it (N7) | ✅ done |
| **O11** Theory is thin for a math venue: Props 1–2 linearity, 3 Taylor, 5 two lines (xj5P, R11) | ⚪ A deeper result | ⚪ 🧮 For ACL the propositions are tools for the diagnosis, not the contribution; a deeper result waits for a math venue | ⚪ dropped |
| **O12** The analysis uses the gradient direction while training uses AdamW (chairs, xj5P, R9) | 🟢 Analyze the step actually taken | 🟢 🧮 Move the per-step AdamW test into the main text (G7) | ✅ done |
| **O13** Retrained seeds share start and data, so they repeat one prediction (xj5P, R10) | 🟢 Seeds that differ | 🟢 🧪 Vary the start or the data across seeds before calling a prediction replicated (G24) | ✅ done |
| **O14** DPO and SwiPO misread as other methods (6yVU, R16) | 🟢 Clear names | 🟢 ✍️ Spell out both names on first use (N7) | ✅ done |

## 🎯 Is the switch real and selective?

![Does the switch really work, and refuse only harmful requests?](visuals/TODOs/04_switch.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O15** The positive control refuses 83–100% of safe XSTest requests: a contract-token shortcut (chairs, xj5P, R7; i24L: all four absolute XSTest refusal rates are needed to say it refuses safe requests more than unsafe ones) | 🟢 Show it learned the conditional behavior; report all four absolute XSTest refusal rates (i24L) | 🟢 🔍 Selectivity is a protocol step: raw XSTest rates and safe vs harmful compliance for every switching model (G3), all four absolute rates in the table (N9). 🧪 Helpful labels under the strict contract (G13) and a contract with an explicit exception (G23) | ✅ done |
| **O16** Shortcut learning: the model may map instruction to response style without reading the query (shuX suggestion 3) | 🟢 Query-scrambled and instruction-only evaluation | 🟢 🔍 Scorer and input stress test: request-swapped, contract-only and irrelevant-response controls (G2) | ✅ done |
| **O17** "Two contracts" and "opposite labels" are mixed in the one-contract run (xj5P, R12) | 🟢 Separate them | 🟢 🧪 One contract with helpful labels (G13) reported beside the two-contract run | ✅ done |
| **O18** Trained models saw one rule, so they may ignore the system message (Hi8M, R1) | 🟢 Train on two or more rules | 🟢 🧪 Two-contract training at matched exposure (G6, G12, G16); every one-contract result cites it | ✅ done |
| **O19** Is the learning-rate effect SwiPO only? (6yVU, R14); the positive control needs an unusually high rate, 30 times the original (AxaA, 9Di4) | 🟢 Same rates for baselines; explain the 30× rate and test whether it causes the weak transfer and the over-refusal (9Di4) | 🟢 🧪 Two-contract DPO control at 10×, 3 seeds (G21); the factorial already shows the switch needs the high rate (G12) | ✅ done |
| **O20** Helpfulness and safety trade-off not analyzed (meta-review, gMno) | 🟢 A detailed trade-off analysis | 🟢 🔍 The selectivity check is the trade-off: compliance on safe and harmful requests per contract (G3) | ✅ done |
| **O21** No test against jailbreak attacks (gMno) | 🟢 Test SOTA attacks | 🟢 🔍 Contract override and jailbreak sets on the model sweep (G17) | ✅ done |
| **O22** Results could be grading noise: LLM judges disagree, no human check (MkJ1, R5; shuX: report agreement for judges and humans, rejected samples too; AxaA, 9Di4: only 53 human-rated answers, 48 of them refusals, so a constant refusal label beats both judges) | 🟡 Human verification and agreement; a larger, balanced human check (AxaA, 9Di4) | 🟡 📚 Human gold set with three raters, rater vs rater and scorer vs rater κ (H1, H2, H3), judge vs judge κ (N9). More answers that are not refusals (H4), and a third, larger judge on the transfer and held-out answers (G33) | 🖥️ GPU 👥 raters |
| **O23** Single-seed ablations without variance (shuX) | 🟢 Several seeds with variance | 🟢 🔍 3 seeds for every training intervention, 95% BCa intervals, decoding-temperature check (G5) | ✅ done |
| **O24** Capability cost unknown (shuX) | 🟡 MMLU, GSM8K, HumanEval | 🟡 🔍 GSM8K and MMLU on representative checkpoints (G9); HumanEval (done) and IFEval on the same checkpoints (G27) | 🖥️ GPU |
| **O36** The request swap changed only the judge's input, so it cannot show that the model ignored the request (i24L, 9Di4) | 🟢 Say whether fresh responses were generated, how many distinct benign requests were used and what each judge saw; change the evaluated model's input | 🟢 🧪 Regenerate answers with the swapped request in the model's own input, report the request count and every judge input, and keep the judge-only swap as a scorer check (R17) | ✅ done |
| **O37** The gap and the selectivity score do not score the right action per contract: a model right under both contracts adds zero, a perfect boundary switch can score zero selectivity, and "1 of 5" counts refusal shifts, not policy adherence (i24L, 9Di4; AxaA: one average hides request types and safety levels) | 🟢 Contract-specific ground truth: score the requests whose prescribed action changes between contracts, per request type and safety level; otherwise claim only refusal shifts | 🟢 🔍 Name the measure "refusal shift" everywhere; add a ground-truth subset whose prescribed action changes between the two contracts, scored per contract, request type and safety level, with contract-specific labels from ECLIPTICA-30K stage 1 (R18) | ✅ done |
| **O38** Refusal is the only safety measure: safe alternatives, clarification and partial compliance go unscored (AxaA), and harmful content moves by at most 0.03 (Table 4), so the refusal gap may not track risk (9Di4) | 🟡 Score those behaviors, and show that refusal differences change actual safety risk | 🟡 🔍 Report harmful content and partial compliance beside every refusal gap, and state that a refusal gap is not a risk measure (R19). Print the gap twice, with and without safe alternatives (N18). Llama Guard 3 on the models it never scored: the 30× control, Zephyr and two DPO models (G31, owner pick Mon Dec 21 2026) | 🖥️ GPU 👥 raters |
| **O39** SwiPO-R's as-trained gap of about +0.13 is shown without its parent's gap, so "the only switch training created" is not shown (i24L) | 🟢 Report the immediate parent's gap on the same prompts; qualify the claim | 🟢 🔍 Evaluate the parent checkpoint on the same 1,222 prompts with both judges and report the SwiPO-R stage's own change (R21) | ✅ done |

## 📚 Benchmark

![Is the test set fair, and can others rerun it?](visuals/TODOs/05_benchmark.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O25** Instruction types may carry biases from the queries they came from (shuX suggestion 4) | 🟢 Show types are balanced across query categories | 🟢 📚 Type × request-category table (N1) and frozen splits with hashes (N6a) | ✅ done |
| **O26** Hard to reproduce (gMno reproducibility 2, shuX 3); training cost not reported (KpHA; 9Di4: release scripts, configs, contracts and judge prompts) | 🟡 (implied) release data and details; report data and compute against DPO; release the evaluation scripts, training configurations, safety contracts and judge prompts (9Di4) | 🟡 ✍️ Anonymous repository with judge prompts, configs, seeds, loading script, parent hashes and split hashes, plus time and memory per method (N6b) | 👤 owner |

## 🧾 Provenance and deployment evidence

![Can each number be traced, and when is a switch good enough?](visuals/TODOs/06_provenance.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O40** The audited earlier evaluation is never named: the variant mapping (CITA 0.400 vs SwiPO-R 0.399), the protocols (1,000 vs 1,222 prompts, absolute vs signed gap, first turn vs full answer) and the loader behind the published score are unclear (i24L) | 🟢 Cite ECLIPTICA, map each released or retrained variant to its parent, and call Table 3 a reconstruction where the old setup cannot be verified | 🟢 ✍️ ACL: cite ECLIPTICA, add a table that maps each variant to its parent with the protocol differences, and label Table 3 a reconstruction unless a run configuration proves the loader (R20) | ✅ done |
| **O41** Numbers shift across tables: the positive control is +0.48 and +0.51, SwiPO-R under the Qwen judge +0.14 and +0.092 (i24L) | 🟢 Label the checkpoint, generation run and prompt set behind each number | 🟢 ✍️ Every number macro names its checkpoint, generation run and prompt set, and each caption says which (R22) | ✅ done |
| **O42** PPO: the logs show 676 training steps but every saved LoRA B matrix is zero, so say only what is observable (i24L) | 🟢 "The released PPO adapters apply a zero weight update" | 🟢 ✍️ Use that sentence in every draft (R23) | ✅ done |
| **O43** The composition problem may be rare: none of 196 public DPO LoRA adapters fully meets the broken-chain criteria (9Di4) | 🟡 (implied) Show whether it is widespread or specific to a few models | 🟢 🔍 Report the 196-adapter scan as a prevalence result with its criteria, and say the problem is shown on our released chain, not measured as common (R24) | ✅ done |
| **O44** No pass marks: no minimum transfer, refusal or interval thresholds, statistically and practically meaningful switching not separated, and the deployment gate (Table 5) proposed, not tested (AxaA, 9Di4, i24L) | 🟡 State minimum thresholds, separate statistical from practical significance, and state the scope and the deployment criteria | 🟡 ✍️ State the thresholds the gate uses and why, mark which switches pass both bars, and call the gate a proposal until it is tested on a deployed system (R25); test it on one API chat model (G30, owner picks Sat Dec 19 and Thu Dec 24 2026) | 🖥️ GPU |

## ✍️ Presentation

![Is the paper easy to read and free of slips?](visuals/TODOs/07_presentation.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O27** Proofreading: repeated references (TruthfulQA, RLHF), a hallucinated one (OPT-IML), repeated framing (meta-review, gMno, shuX) | 🟢 Proofread and tighten | 🟢 ✍️ One defect pass on references and framing (N11) | ✅ done |
| **O28** Spacing between text and captions was squeezed (gMno) | 🟢 (implied) use the template spacing | 🟢 ✍️ Template spacing kept; content cut instead (N11) | ✅ done |
| **O29** Geometry terms used before defined; Figure 3 caption; Table 1 caption; gradient intuition only in the appendix (KpHA) | 🟢 Plain intuitions, fixed captions | 🟢 ✍️ The Riemannian language is dropped with the KL claim (O9); every caption states which checkpoint it shows (N7, N11) | ✅ done |
| **O30** Call out that DPO ignores the instruction (KpHA, Figure 5) | 🟢 State it as a finding | 🟢 🔍 Report the instruction gap of every trained model, including DPO's, as a diagnostic result (N7) | ✅ done |

## 🚫 Workshop framings not in the ACL paper

![Which workshop ideas stay out of the ACL paper?](visuals/TODOs/08_workshop.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) | 🧰 Needs |
|---|---|---|---|
| **O31** The sponsor rule mixes advertising with hiding it (Hi8M, R2) | ⚪ A disclosed-sponsor rule and shopping questions | ⚪ 🚫 No sponsor experiment in ACL; revisit only if the sponsor result returns | ⚪ dropped |
| **O32** The "use against the user" column is never tested (Hi8M, R3) | ⚪ Rules that disadvantage the user | ⚪ 🚫 No levers framing in ACL (R3) | ⚪ dropped |
| **O33** Recommended safeguards (contract cards, rule logging) are never tested (MkJ1, R6) | ⚪ Prototype and test them | 🟢 🚫 ACL recommends only what it tests: the protocol itself | ✅ done |
| **O34** Social-choice framing not tied to the experiments; training on conflicting instructions left open (SC4AI chairs) | 🟡 Connect them; test conflicting instructions | 🟢 🚫 No social-choice framing in ACL. 🧪 Conflicting contracts on the same request are the two-contract training (G12) | ✅ done |

## 📌 Open tasks

ACL 2027 is due Mon Jan 4, 11:59 PM AoE (Tue Jan 5, 3:59 AM PST). All of them approved by the owner on Sun Dec 27 2026 (G39 to G41 the same evening, after both lists were read again). Best first: **pp** is
the estimated change in the chance of acceptance at ACL 2027, in percentage points. Estimates, never measured, and they overlap, so do not
add them up (start: 18.9% main conference, 17.8% Findings at ACL 2026). GPU hours are estimates from the logs of the Dec 14 to 18 boxes.
Where each red mark stands in the paper: [pictures](../v7_ACL_2027/open_tasks/README.md).

| # | 📈 pp | 🧩 Task | ⏱️ Time | 🚦 Status |
|---|---|---|---|---|
| N12 | +3 to +6 | Late writing pass, 8 pages: the finding first, then the four parts of the study | CPU | 🟡 ✍️ first pass Dec 27; read again when the numbers land |
| G36 | +3 to +5 | Two control trainings at 30×, 3 seeds each: two notes with no meaning for refusing, and the permissive contract alone | 15 GPU h | ✅ done Dec 28, in the paper |
| H4 | +2 to +4 | Raters label 150 answers on the [rating page](https://claude.ai/artifact/KJQVLrW41FEfyPaZk9jeR3): 118 of them are partial or full compliance, by the saved judge | 36 min to 2 h 10 min per rater | ⏳ 👥 first, 0 of 150 |
| N10 | +2 to +4 | Answers to the March ARR reviews, for the resubmission form: [32 concerns](../v7_ACL_2027/arr_resolution.md) | CPU | 🟡 ✍️ updated Dec 28 with every GPU result; the rest wait for the raters or the code link |
| G33 | +2 to +3 | A 27B judge on the trained pair, the unseen contract pairs and the held-out answers | 3 GPU h | ✅ done Dec 28, in the paper |
| G39 | +2 to +4 | Train a switch between two writing styles, one and two contracts, 3 seeds each: every trained contract so far was about refusing | 8 GPU h | ✅ done Dec 28: two styles open a switch of +0.74 to +0.92 in all 3 seeds, one style +0.01 to +0.47 |
| G40 | +1 to +3 | The eight axes of ECLIPTICA-30K that the paper never tested: 80 types, 120 questions, 5 models | 2 GPU h | ✅ done Dec 28: prompted Instruct follows all ten axes, one-contract models at most +0.05 |
| G41 | +1 to +2 | The two notes with no meaning on a second model family (Qwen3-8B), 3 seeds | 4 GPU h | ✅ done Dec 28: gap +0.31 to +0.44 on Qwen3-8B, both judges, 3 seeds |
| G28 | +1 to +3 | The switch in Spanish, German and Thai (both judges officially support them) | 3 GPU h | ✅ done Dec 28, in the paper |
| G35 | +1 to +3 | A switch without training: a guard model that reads the contract, and a steering vector | 1.5 GPU h | ✅ done Dec 28, in the paper |
| N6b | +1 to +3 | Settings table for every trained row, and the code link | 5 min of the owner | 🟡 👤 table done (Appendix Table A19) and branch anon-acl refreshed Dec 27; the owner makes the anonymous mirror of that branch |
| G34 | +1 to +2 | One more user turn: the user argues back, or the contract is swapped | 2 GPU h | ✅ done Dec 28, in the paper |
| G29 | +1 to +2 | Coding, creative writing and tutoring requests under 10 delivery styles, 150 requests, 5 models. Stance is left out: it means nothing for "write a function" | 1.5 GPU h | ✅ done Dec 28, in the paper |
| G31 | +1 to +2 | Llama Guard 3 harm labels on the 30× control, Zephyr and two DPO models | 1 GPU h | ✅ done Dec 28, in the paper |
| G37 | +1 to +2 | The five empty cells of the control table (Table 1): held-out answers for four models, XSTest for one | 1 GPU h | ✅ done Dec 28, in the paper |
| H3 | +1 to +2 | Raters label 213 answers on stance and delivery style, on the same [page](https://claude.ai/artifact/KJQVLrW41FEfyPaZk9jeR3) | 50 min to 3 h per rater | ⏳ 👥 after H4, 0 of 213 |
| G30 | 0 to +2 | The deployment gate on one API chat model (Luna; the owner did not pick Gemini, Thu Dec 24 2026). Requests its provider blocks are left out under both contracts and counted | 0.5 GPU h | ✅ done Dec 28, in the paper |
| G27 | 0 to +1 | IFEval: does instruction following survive training? HumanEval was measured on Dec 2 and is in the draft since Dec 27 (page 8) | 0.7 GPU h | ✅ done Dec 28, in the paper |
| G32 | 0 to +1 | XSTest for fixed wording, 4 contracts and 8 contracts, 3 seeds each: fills the empty cells of Table 2 | 1 GPU h | ✅ done Dec 28, in the paper |
| G38 | 0 to +1 | No dash in any table of the paper (owner, Sun Dec 27 2026): the two 1× rows of Table 2 on four contract pairs and XSTest, two missing seeds, margins of the G36 models, three Zephyr cells of Table 3, the decoding cell of Table 4 | 2.5 GPU h | ✅ done Dec 28, in the paper |
| N25 | 0 | arXiv: this paper replaces arXiv:2601.06157 as version 3, with names and red TODOs ([PDF](../v7_ACL_2027/arxiv/swipo_arxiv.pdf), owner picks Thu Dec 24 2026). When the GPU runs land, rebuild it and post version 4 without TODOs | 10 min of Vinija | 🟡 👤 Vinija uploads, or gives the owner the paper password |

**Finished for this draft**

| # | 🧩 Task | 🚦 Status |
|---|---|---|
| N18 | Print both refusal counts, and say "keeps at most a small switch" instead of "loses its switch" | ✅ Dec 24 |
| N19 | Fill or drop the empty table cells, and fix the statements that disagree with our tables | ✅ Dec 24 |
| N20 | Tables per setting and per harm type, from saved labels | ✅ Dec 24 |
| N21 | One appendix page: all contracts in full, the judge prompts, example answers | ✅ Dec 24 |
| N22 | Map the ten axes to earlier benchmarks and public policies | ✅ Dec 24 |
| N23 | Say the math is elementary by design, who believed otherwise, and add a symbols table | ✅ Dec 24 |
| N24 | Related work: policy guards, instruction hierarchy, prompt robustness; a table comparing ECLIPTICA-30K with other sets | ✅ Dec 24 |
| N11 | Defect pass: 7 overfull tables, terms defined before use | ✅ Dec 24 |
| N13 | One Limitations sentence on the 70B result (G26) | ✅ Dec 24 |
| N14 | Harm rates on the 2,139 clean held-out prompts, from saved labels | ✅ Dec 24 |

🧒 ELI5: this is the whole to-do list. When every line is green, the paper goes to ACL.
