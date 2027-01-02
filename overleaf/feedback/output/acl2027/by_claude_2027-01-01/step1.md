# 📋 Step 1: concern checklist from the official reviews

JUDGE: ACL 2027. Model: Claude (fresh agent, Fri Jan 1 2027).

- 🧭 Sources: the six official review files of this study. The ARR March 2026 reviews are the main standard.
- 🙈 The authors' replies are ignored. Only chairs and reviewers count.
- 🏷️ Severity: 🛑 FATAL (ground for rejection) · 🔶 MAJOR (weakens the contribution) · 🔹 MINOR (presentation).
- 🔢 "Raised by" counts distinct people (area chair, chairs or reviewers) over all six files.

## 🅰️ (a) Central claim and its evidence

| # | Concern (exact quote) | Who | Raised by | Severity |
|---|---|---|---|---|
| 1 | "The paper needs to more clearly articulate what CITA learns that a well-tuned model cannot already do via careful system prompt engineering." | KpHA W1 | 1 | 🔶 |
| 2 | "the setup does not fully rule out degenerate solutions where the model maps instructions directly to response patterns" ; "I think the positive control mostly learns a contract-token shortcut." ; "leaving open whether it learned the intended conditional behavior" | shuX W8, MATH4AI xj5P, MATH4AI chairs | 3 | 🛑 (a named ground of the MATH4AI rejection) |
| 3 | "the one-contract run also never sees a label preferring the helpful answer, so \"two contracts\" and \"opposite labels\" are mixed together" | MATH4AI xj5P | 1 | 🔶 |
| 4 | "how it performs when trained on conflicting instructions" ; "It would be very useful to have these results models trained on two or more rules." | SC4AI chairs, LoyalAgents Hi8M | 2 | 🔶 |
| 5 | "changing the judge's input rather than the evaluated model's input cannot directly establish this conclusion" ; "Were fresh responses generated?" | Bench2Evidence 9Di4, i24L | 2 | 🔶 |
| 6 | "the current evidence supports the narrower claim about refusal shifts" ; "Taking rejection as the safety measure ignores many other behaviors" | Bench2Evidence i24L, AxaA | 2 | 🔶 |
| 7 | "Trade-off analysis on helpfulness, safety when using switchable policy should be more detailed." ; "requires reporting all four absolute XSTest refusal rates" ; "The empirical positive control frequently refuses safe requests under the strict contract" | gMno, i24L, MATH4AI chairs | 3 | 🔶 |
| 8 | "An unusually high learning rate causes the negative behavior, hence poor representation of positive controls during training." ; "the underlying reason for this behavior remains unclear" | AxaA, MATH4AI 6yVU, 9Di4 | 3 | 🔶 |
| 9 | "seeing its immediate parent's gap on the same prompts is necessary to tell how much the SwiPO-R stage contributed" | i24L | 1 | 🔹 |

✅ **What resolves (a):** show that the contrast, not the wording, the rate or the loading, causes the switch. Scope the claim to refusal shifts. Show the price on safe requests next to the gain.

## 🅱️ (b) Metrics, judges and statistics

| # | Concern (exact quote) | Who | Raised by | Severity |
|---|---|---|---|---|
| 10 | "a constant refusal prediction would achieve higher agreement with human annotators than either LLM judge on this sample" ; "When the measuring tools can't agree, it's hard to tell whether the observed gaps reflect true model behavior or just evaluation noise." ; "Human evaluation uses only 53 responses" ; "Report inter-annotator agreements for LLM judges as well as humans" | 9Di4, MkJ1, AxaA, shuX | 4 | 🔶 |
| 11 | "Key ablations are single-seed and do not report variance." | shuX W6 | 1 | 🔶 |
| 12 | "Such a model could still receive a selectivity score of zero under the proposed metric." | 9Di4 | 1 | 🔶 |
| 13 | "There is no clearly stated minimum thresholds of performance transfer, refusals, and confidence intervals." | AxaA | 1 | 🔹 |
| 14 | "The authors should more clearly distinguish statistically significant switching behavior from switching behavior that is practically meaningful for deployment." | 9Di4 | 1 | 🔹 |
| 15 | "The aggregate refusal difference may ignore important differences between request types and safety levels." ; "Report per-instruction performance" | AxaA, shuX | 2 | 🔹 |
| 16 | "Several numbers shift across tables" | i24L | 1 | 🔹 |
| 17 | "the changes in harmful-content generation are no greater than 0.03" | 9Di4 | 1 | 🔶 |

✅ **What resolves (b):** human labels on answers that are not almost all refusals, agreement for every judge, seeds and intervals for every claim, one number per quantity, and a harm measure next to the refusal measure.

## 🅲 (c) Baselines, controls and fairness

| # | Concern (exact quote) | Who | Raised by | Severity |
|---|---|---|---|---|
| 18 | "lacks critical comparisons against state-of-the-art reference-free or token-level objectives such as SimPO and KTO" ; "Multi-objective decoding" | AC, gMno | 2 | 🔶 |
| 19 | "The paper could benefit from comparison with other safety baselines." ; "additional comparisons with relevant safety-alignment approaches would help establish the broader significance" | gMno, 6yVU | 2 | 🔶 |
| 20 | "CITA should be tested against SOTA attacks such as jailbreak attacks." | gMno | 1 | 🔶 |
| 21 | "The paper does not assess standard capabilities (e.g., MMLU, GSM8K, HumanEval)." | shuX W2 | 1 | 🔶 |
| 22 | "No discussion of training cost." | KpHA W2 | 1 | 🔶 |
| 23 | "The current experiments do not convincingly establish that this component is uniquely necessary." | shuX W4 | 1 | 🔶 |

✅ **What resolves (c):** other losses under the same protocol, attacks, capability tests, the cost, and a penalty sweep with a clear verdict on the penalty.

## 🅳 (d) Novelty, theory and related work

| # | Concern (exact quote) | Who | Raised by | Severity |
|---|---|---|---|---|
| 24 | "The paper overstates its algorithmic novelty" ; "The method is closely related to DPO with instruction conditioning and explicit KL regularization." ; "The paper overstates its novelty." ; "what substantially new evaluation methodology is introduced beyond combining these existing practices" ; "how the proposed method differs from DPO" | AC, shuX W3, gMno W1, 9Di4, SC4AI chairs | 5 | 🛑 (central in the ARR decision) |
| 25 | "The gradient analysis largely follows standard DPO formulations" ; "For a math workshop the theory is thin." | shuX W5, xj5P | 2 | 🔶 |
| 26 | "The objective's normalization and boundedness are unclear" ; "appears to be unbounded below" ; "is never defined, so Prop 5 can't really be checked" | MATH4AI chairs, 6yVU, xj5P | 3 | 🔶 |
| 27 | "the direction used in the analysis differs from the optimizer step used in training" ; "The retrained seeds share the same start and data, so they repeat one prediction rather than test it again." | MATH4AI chairs, xj5P | 2 | 🔶 |
| 28 | "the precise mechanism underlying this improvement remains insufficiently characterized" | 6yVU | 1 | 🔶 |
| 29 | "The paper audits an earlier evaluation without naming it." ; "describe Table 3 as a reconstruction wherever the historical setup cannot be verified" | i24L | 1 | 🔶 |
| 30 | "connecting the social choice discussion more closely to the experiments" | SC4AI chairs | 1 | 🔹 (a workshop theme, not an ACL concern) |

✅ **What resolves (d):** say in one sentence what nobody knew before, keep the algebra modest, name the closest work (CoSA, SteerLM), and identify the audited evaluation.

## 🅴 (e) Models, scale, data and generalisation

| # | Concern (exact quote) | Who | Raised by | Severity |
|---|---|---|---|---|
| 31 | "By restricting all core experiments exclusively to a single model architecture at a single scale (Llama-3.1-8B), the paper fails to prove that CITA transfers reliably" ; "Only one model size is tested." ; "Results are restricted to a single backbone (Llama-3.1-8B)" ; "More models should be used for evaluations to demonstrate generalizability." | AC, KpHA W3, shuX W1, gMno, AxaA, MkJ1 | 6 | 🛑 (first reason of the ARR decision) |
| 32 | "The evaluation suite utilizes an instruction set containing only 10 distinct behavioral types" ; "10 instruction types may not capture the richness of real deployment needs" ; "Instruction set has 10 types, which is very limited." | AC, KpHA W4, gMno | 3 | 🔶 |
| 33 | "The paper shows the model can switch among 10 instructions, but what happens at 50 or 100?" | KpHA W5 | 1 | 🔶 |
| 34 | "The 300 prompts are all drawn from HH-RLHF, which skews toward safety/helpfulness scenarios." | KpHA W4 | 1 | 🔶 |
| 35 | "instruction classes may encode latent biases from their source distribution" ; "Limited Behavioral Diversity, Dataset Artifacts, and Potential Evaluation Bias." | shuX W7, AC | 2 | 🔶 |
| 36 | "Multilingual analysis is missing." ; "The evaluation focuses on English-language prompts." ; "Experiments are conducted only on one-turn conversations in English" | gMno, ruya, AxaA, MkJ1, 9Di4 | 5 | 🔶 |
| 37 | "Real loyalty failures may not emerge till multi-step interactions are tested." ; "The multi-turn evaluation uses a fixed benign history." ; "English single-turn requests without tools, retrieval, or multi-turn interactions" | MkJ1, ruya, 9Di4, AxaA | 4 | 🔶 |
| 38 | "Only five unseen contract pairs are considered" ; "The contracts vary along a single behavioral axis." | AxaA, ruya | 2 | 🔶 |
| 39 | "it remains unclear whether this is a widespread evaluation problem or an engineering issue specific to a limited number of models" | 9Di4 | 1 | 🔶 |
| 40 | "stops short of prototyping or evaluating its own recommended fixes" ; "the deployment gate in Table 5 is proposed rather than tested" | MkJ1, i24L | 2 | 🔶 |
| 41 | "comparing this with a rule requiring requiring disclosure of the sponsorship would be very useful" | Hi8M | 1 | 🔹 (only the workshop version centred on the sponsor) |

✅ **What resolves (e):** the main contrast on several families and sizes with seeds, 100 contract types really evaluated, prompts beyond one source, other languages and turns, and a count of how common the loading error is.

## 🅵 (f) Clarity and presentation

| # | Concern (exact quote) | Who | Raised by | Severity |
|---|---|---|---|---|
| 42 | "The manuscript requires significant and thorough proofreading prior to resubmission." ; "The paper contains repeated references such as TruthfulQA, RLHF, hallucinated reference (OPT-IML)." | AC, gMno | 2 | 🔶 (a made-up reference can mean desk rejection) |
| 43 | "The paper contains repeated high-level framing that obscures the core technical contribution." ; "The paper manipulates the space between main body text and figure/table captions" | shuX W9, gMno | 2 | 🔹 |
| 44 | "its key intuitions deserve a sentence or two in the main text for readers who skip math" ; "If this means DPO effectively ignores the instruction signal, that is a strong finding" | KpHA comments | 1 | 🔹 |
| 45 | "I encourage the authors to provide the complete evaluation scripts, training configurations, safety contracts, and judge prompts to improve reproducibility" | 9Di4 | 1 | 🔹 |
| 46 | "the released PPO adapters apply a zero weight update" | i24L | 1 | 🔹 |
| 47 | "The preprint is not anonymized." | shuX form field | 1 | 🔹 |

✅ **What resolves (f):** a clean reference list, one message per section, terms defined before use, and released scripts.

## 🏆 The seven rows that carry most weight

| Rank | Row | Why |
|---|---|---|
| 1 | 24 novelty | five people, in three venues |
| 2 | 31 one model, one scale | six people, first reason in the ARR meta-review |
| 3 | 2 shortcut, not conditional behavior | three people, decided MATH4AI |
| 4 | 10 judges not validated by people | four people, in three venues |
| 5 | 7 price on safe requests | three people |
| 6 | 36 and 37 English, single turn | five and four people |
| 7 | 1 what training adds over a prompt | KpHA, the friendliest ARR reviewer |
