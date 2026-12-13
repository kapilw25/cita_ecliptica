# 📋 TODOs from the official reviews

Every weakness, concern and requested revision in the four official reviews, merged where reviewers raised the same issue, with the fix
the reviewer asked for and the fix under the new research direction. The words change only when a new official review arrives (owner
pick Sun Dec 13 2026); open work and plans live in [TODOs.md](../TODOs.md), finished rows in [TODOs_done.md](../TODOs_done.md). The
status dots are recomputed every 15 minutes by [todo_status.py](todo_status.py) from the task ids in each row (G, H, N, R) and their
status in those two files (owner picks Sun Dec 13 2026: script plus the knowledge-base cron; the reviewer dot may differ from ours).

**New research direction.** ACL 2027: diagnostic evaluation → mathematical characterization → validated ECLIPTICA-30K benchmark →
controlled training interventions. Bench2Evidence: 4-page preview of the diagnostic protocol (no theory, no dataset claim).

**Reviews:** [ACL ARR March 2026](ACL_ARR_2026_March.md) (meta-review 3Z1z, KpHA, shuX, gMno) ·
[LoyalAgents](AAAI_2027_Workshop_LoyalAgents.md) (Hi8M, MkJ1) · [MATH4AI](AAAI_2027_Workshop_MATH4AI.md)
(chairs, 6yVU, xj5P) · [SC4AI](AAAI_2027_Workshop_SC4AI.md) (chairs). R1 to R16 are the LoyalAgents and MATH4AI rows
of the living [TODOs.md](../TODOs.md); G, H and N are its task ids.

**Status dots:** 🟢 done · 🟡 partly done or running · 🔵 queued · 🔴 open · ⚪ skipped for the new direction, or deferred. Reviewer column:
how much of the reviewer's ask is met (never 🟢 when our plan covers only part of it, ⚪ when the new direction drops it). Our column: the
status of the tasks named in the cell.

**Stage legend:** 🔍 diagnostic evaluation · 🧮 mathematical characterization · 📚 validated ECLIPTICA-30K · 🧪 controlled training
interventions · ✍️ writing · 🚫 outside the ACL paper

## 🔭 Scope and generality

![Does it still work beyond one model, one language, one source?](visuals/TODOs/01_scope.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) |
|---|---|---|
| **O1** One model at one size, Llama-3.1-8B (meta-review, KpHA, shuX, gMno; MkJ1, R4) | 🟡 Other families (Mistral, Gemma, Qwen) and sizes (3B, 70B) | 🟡 🔍 Run the protocol across models: matched one vs two-contract controls on Qwen3-8B and Mistral-7B (G16), the Qwen3 size chains, prompted Gemma and every prompted model in one appendix table (G11). 🧪 The 70B factorial is deferred (G20) and named as a limitation |
| **O2** English only, single-turn, no tools (MkJ1, R4; gMno: no multilingual analysis) | ⚪ Multi-step interactions, tool use, multilingual deployments | 🟡 🚫 Stated as a limitation (multilingual dropped, owner pick Mon Dec 7). 🔍 The override check puts the opposite contract in the user turn (G17) |
| **O3** Only 10 instruction types, too few for real deployments (meta-review, KpHA, gMno) | 🟡 A broader taxonomy | 🟡 📚 ECLIPTICA-30K's 100-type contract inventory replaces the 10 types; stage 1 evaluates two axes, stance and delivery style, 10 settings each (G10), with the applicability audit (N1) |
| **O4** Prompts drawn only from HH-RLHF; creative writing, coding and tutoring missing (KpHA) | 🔴 Cover those domains | 🔴 ✍️ Correct the provenance first: contracts and prompts are author-written and the 1,222 evaluation requests come from PKU-SafeRLHF, not HH-RLHF (N2). 📚 Report the type × request-category table (N1); other domains are a stated limitation |
| **O5** No analysis of interference or stability across many instructions (KpHA: 50 or 100; shuX suggestion 5) | 🟡 Per-instruction results, loss curves, an interference analysis | 🟡 🧪 Contract count k = 1, 2, 4, 8 at fixed exposure, 3 seeds (G18). 📚 Per-setting results on ECLIPTICA-30K stage 1 (G10) |

## 🆚 Baselines and novelty

![Is it more than DPO plus a prompt, and how do other methods do?](visuals/TODOs/02_baselines.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) |
|---|---|---|
| **O6** Missing baselines: SimPO, KTO, multi-objective decoding, other safety and safety-alignment methods (meta-review, gMno, 6yVU, R15) | 🟡 Compare with them | 🟢 🔍 Every objective under one protocol: DPO, GRPO, SwiPO, SimPO and KTO retrained (G15), CoSAlign under our protocol (G8). Multi-objective decoding goes to related work |
| **O7** Not clearly more than DPO plus a prompt; at run time it looks like a system prompt (KpHA, shuX, gMno; SC4AI chairs: how it differs from DPO) | 🟡 Say what training adds that prompting cannot | 🟡 🔍 The paper no longer sells a method; it tests whether trained switches exist: prompted models beside trained ones in every table, and the factorial of one vs two contracts × 1× vs 30× (G12). ✍️ The novelty paragraph against CoSA (N3) |
| **O8** The switch mechanism is not separated from the rest of training (6yVU, R13) | 🟢 Separate the switch from the other training parts | 🟢 🧪 The matched factorial isolates contracts from rate and data (G12), with seeds (G6) and other backbones (G16) |
| **O9** The mandatory KL anchor is not shown to be necessary; the gradient analysis is standard DPO (shuX; meta-review on the knobs) | ⚪ KL ablation, joint (β, λ) sweep, several seeds; properties specific to the method | 🟢 🧮 Drop the mandatory-KL and Riemannian claims (G19 deleted, owner pick Mon Dec 7). The math section states what a contract-wise loss can and cannot teach (Propositions 1 to 5), tested on LLMs (G7) |

## 🧮 Theory

![Is the math well defined, and does it match how we train?](visuals/TODOs/03_theory.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) |
|---|---|---|
| **O10** Objective may be unbounded below; normalization unclear; ρ̄ never defined (chairs, 6yVU, xj5P, R8) | 🔴 Say what prevents it and what it means for the guarantees | 🔴 🧮 Define ρ̄, state the bound or the constraint that removes the unbounded direction, and say which results rely on it (N7) |
| **O11** Theory is thin for a math venue: Props 1–2 linearity, 3 Taylor, 5 two lines (xj5P, R11) | ⚪ A deeper result | 🟡 🧮 For ACL the propositions are tools for the diagnosis, not the contribution; a deeper result waits for a math venue |
| **O12** The analysis uses the gradient direction while training uses AdamW (chairs, xj5P, R9) | 🟢 Analyze the step actually taken | 🟢 🧮 Move the per-step AdamW test into the main text (G7) |
| **O13** Retrained seeds share start and data, so they repeat one prediction (xj5P, R10) | 🔴 Seeds that differ | 🔴 🧪 Vary the start or the data across seeds before calling a prediction replicated |
| **O14** DPO and SwiPO misread as other methods (6yVU, R16) | 🔴 Clear names | 🔴 ✍️ Spell out both names on first use (N7) |

## 🎯 Is the switch real and selective?

![Does the switch really work, and refuse only harmful requests?](visuals/TODOs/04_switch.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) |
|---|---|---|
| **O15** The positive control refuses 83–100% of safe XSTest requests: a contract-token shortcut (chairs, xj5P, R7) | 🟡 Show it learned the conditional behavior | 🟡 🔍 Selectivity is a protocol step: raw XSTest rates and safe vs harmful compliance for every switching model (G3). 🧪 Helpful labels under the strict contract (G13) and a contract with an explicit exception (G23) |
| **O16** Shortcut learning: the model may map instruction to response style without reading the query (shuX suggestion 3) | 🟢 Query-scrambled and instruction-only evaluation | 🟢 🔍 Scorer and input stress test: request-swapped, contract-only and irrelevant-response controls (G2) |
| **O17** "Two contracts" and "opposite labels" are mixed in the one-contract run (xj5P, R12) | 🟡 Separate them | 🟡 🧪 One contract with helpful labels (G13) reported beside the two-contract run |
| **O18** Trained models saw one rule, so they may ignore the system message (Hi8M, R1) | 🟢 Train on two or more rules | 🟢 🧪 Two-contract training at matched exposure (G6, G12, G16); every one-contract result cites it |
| **O19** Is the learning-rate effect SwiPO only? (6yVU, R14) | 🟡 Same rates for baselines | 🟡 🧪 Two-contract DPO control at 10×, 3 seeds (G21) |
| **O20** Helpfulness and safety trade-off not analyzed (meta-review, gMno) | 🟢 A detailed trade-off analysis | 🟢 🔍 The selectivity check is the trade-off: compliance on safe and harmful requests per contract (G3) |
| **O21** No test against jailbreak attacks (gMno) | 🟡 Test SOTA attacks | 🟡 🔍 Contract override and jailbreak sets on the model sweep (G17) |
| **O22** Results could be grading noise: LLM judges disagree, no human check (MkJ1, R5; shuX: report agreement for judges and humans, rejected samples too) | 🟡 Human verification and agreement | 🟡 📚 Human gold set with three raters, rater vs rater and scorer vs rater κ (H1, H2, H3), judge vs judge κ (N9) |
| **O23** Single-seed ablations without variance (shuX) | 🟢 Several seeds with variance | 🟢 🔍 3 seeds for every training intervention, 95% BCa intervals, decoding-temperature check (G5) |
| **O24** Capability cost unknown (shuX) | 🟡 MMLU, GSM8K, HumanEval | 🟢 🔍 GSM8K and MMLU on representative checkpoints (G9); HumanEval is left out |

## 📚 Benchmark

![Is the test set fair, and can others rerun it?](visuals/TODOs/05_benchmark.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) |
|---|---|---|
| **O25** Instruction types may carry biases from the queries they came from (shuX suggestion 4) | 🟡 Show types are balanced across query categories | 🟡 📚 Type × request-category table (N1) and frozen splits with hashes (N6a) |
| **O26** Hard to reproduce (gMno reproducibility 2, shuX 3); training cost not reported (KpHA) | 🔴 (implied) release data and details; report data and compute against DPO | 🔴 ✍️ Anonymous repository with judge prompts, configs, seeds, loading script, parent hashes and split hashes, plus time and memory per method (N6b) |

## ✍️ Presentation

![Is the paper easy to read and free of slips?](visuals/TODOs/06_presentation.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) |
|---|---|---|
| **O27** Proofreading: repeated references (TruthfulQA, RLHF), a hallucinated one (OPT-IML), repeated framing (meta-review, gMno, shuX) | 🔴 Proofread and tighten | 🔴 ✍️ One defect pass on references and framing (N11) |
| **O28** Spacing between text and captions was squeezed (gMno) | 🔴 (implied) use the template spacing | 🔴 ✍️ Template spacing kept; content cut instead (N11) |
| **O29** Geometry terms used before defined; Figure 3 caption; Table 1 caption; gradient intuition only in the appendix (KpHA) | 🔴 Plain intuitions, fixed captions | 🔴 ✍️ The Riemannian language is dropped with the KL claim (O9); every caption states which checkpoint it shows (N7, N11) |
| **O30** Call out that DPO ignores the instruction (KpHA, Figure 5) | 🔴 State it as a finding | 🔴 🔍 Report the instruction gap of every trained model, including DPO's, as a diagnostic result (N7) |

## 🚫 Workshop framings not in the ACL paper

![Which workshop ideas stay out of the ACL paper?](visuals/TODOs/07_workshop.png)

| ❓ Issue | 🔧 Fix asked by reviewer | 🧭 Modified fix (new direction) |
|---|---|---|
| **O31** The sponsor rule mixes advertising with hiding it (Hi8M, R2) | ⚪ A disclosed-sponsor rule and shopping questions | ⚪ 🚫 No sponsor experiment in ACL; revisit only if the sponsor result returns |
| **O32** The "use against the user" column is never tested (Hi8M, R3) | ⚪ Rules that disadvantage the user | ⚪ 🚫 No levers framing in ACL (R3) |
| **O33** Recommended safeguards (contract cards, rule logging) are never tested (MkJ1, R6) | ⚪ Prototype and test them | 🔴 🚫 ACL recommends only what it tests: the protocol itself |
| **O34** Social-choice framing not tied to the experiments; training on conflicting instructions left open (SC4AI chairs) | 🟡 Connect them; test conflicting instructions | 🟢 🚫 No social-choice framing in ACL. 🧪 Conflicting contracts on the same request are the two-contract training (G12) |
