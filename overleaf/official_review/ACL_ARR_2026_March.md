# 📄 ECLIPTICA - A Framework for Switchable LLM Alignment via CITA - Contrastive Instruction-Tuned Alignment

> 🔒 OpenReview copy: site menus, author names and personal details removed (owner pick); our three rebuttal comments removed (owner pick Sat Dec 12 2026; they stay in [archieve/ACL_ARR_2026_March.md](archieve/ACL_ARR_2026_March.md)); `[math lost in copy]` marks 3 symbols the paste dropped; every other word as on the page.

## 🗂️ Submission

- 13 Mar 2026 (modified: 06 Jun 2026)
- ACL ARR 2026 March Submission
- Everyone
- CC BY 4.0
- **Keywords:** Safety and Alignment in LLMs, Resources and Evaluation, Interpretability and Analysis of Models for NLP

### 📜 Abstract:

Alignment in large language models (LLMs) remains largely static: frozen after training. Methods such as DPO and GRPO typically imprint a single behavioral policy into the model weights, leaving no room for run-time policy control beyond prompt hacks or costly re-alignment cycles. We introduce ECLIPTICA, which reframes alignment as instruction-driven and runtime-controllable. Models are trained to accept natural-language alignment instructions as an explicit behavioral contract—covering epistemic stance, refusal boundary, and verbosity—that modulates behavior on the fly, enabling policy updates under evolving safety requirements, user roles, and governance constraints.

We introduce CITA (Contrastive Instruction-Tuned Alignment), which combines supervised fine-tuning with contrastive preference optimization under an explicit, mandatory geometric anchor to a reference model. The resulting objective yields a stable Riemannian chart that keeps instruction updates within a shared manifold neighborhood of the reference policy, ensuring that behavioral regimes remain nearby and traversable. This enables stable switching across alignment instructions without superficial variation or catastrophic drift.

To separate policy switching from standard instruction following, we introduce the ECLIPTICA benchmark, consisting of 3,000 controlled test cases (300 prompts × 10 instruction types) in which the user request is held fixed and only the alignment instruction varies. On Llama-3.1-8B across five evaluation suites (ECLIPTICA, TruthfulQA, Conditional Safety, Length Control, and LITMUS), CITA achieves 86.7% instruction-alignment efficiency, outperforming DPO (56.1%), GRPO (36.1%), and PPO (20.4%). Together, ECLIPTICA and CITA move alignment beyond one-policy-per-checkpoint toward switchable, instruction-governed behavior aligned with modern deployment and agentic settings. Code and dataset are publicly released.

### 🏷️ Submission fields

- **Paper Type:** Long
- **Research Area:** Language Modeling
- **Research Area Keywords:** Safety and Alignment in LLMs, Preference Optimization, Instruction Following, RLHF, Evaluation Benchmarks
- **Contribution Types:** Model analysis & interpretability, NLP engineering experiment, Publicly available software and/or pre-trained models, Data resources
- **Languages Studied:** English
- **TLDR:** ECLIPTICA reframes LLM alignment as instruction-driven runtime policy switching; CITA achieves 86.7% instruction-alignment efficiency via contrastive preference learning with a mandatory KL anchor.
- **Previous URL:** /forum?id=9wcgjNvw75
- **Explanation Of Revisions PDF:** pdf
- **Reassignment Request Area Chair:** Yes, I want a different area chair for our submission
- **Reassignment Request Reviewers:** Yes, I want a different set of reviewers
- **Justification For Not Keeping Action Editor Or Reviewers:** Previous submission was desk-rejected without review. No reviewers or AC were assigned.
- **Preprint:** yes
- **Preprint Status:** There is a non-anonymous preprint (URL specified in the next question).
- **Existing Preprints:** [removed]
- **Preferred Venue:** EMNLP
- **Consent To Share Data:** yes
- **Consent To Share Submission Details:** On behalf of all authors, we agree to the terms above to share our submission details.

### ✅ Responsible NLP checklist

- **A1 Limitations Section:** This paper has a limitations section.
- **A2 Potential Risks:** Yes
- **A2 Elaboration:** Section 6.3 (Safety & Ethical Considerations)
- **B Use Or Create Scientific Artifacts:** Yes
- **B4 Data Contains Personally Identifying Info Or Offensive Content:** No
- **B4 Elaboration:** ECLIPTICA prompts are synthetically generated; no personally identifying or offensive content.
- **B6 Statistics For Data:** Yes
- **B6 Elaboration:** Appendix D (Tables reporting dataset sizes, splits, and category distributions)
- **C Computational Experiments:** Yes
- **C2 Experimental Setup And Hyperparameters:** Yes
- **C2 Elaboration:** Appendix C (hardware, hyperparameters, Optuna HPO search)
- **C3 Descriptive Statistics:** Yes
- **C3 Elaboration:** Section 4, Appendix E and F (per-benchmark scores, ablation results)
- **D Human Subjects Including Annotators:** No
- **D1 Instructions Given To Participants:** N/A
- **D2 Recruitment And Payment:** N/A
- **D3 Data Consent:** N/A
- **D4 Ethics Review Board Approval:** N/A
- **E Ai Assistants In Research Or Writing:** Yes
- **E1 Information About Use Of Ai Assistants:** Yes
- **E1 Elaboration:** Acknowledged in paper: AI assistants used for code debugging and LaTeX formatting.
- **Author Submission Checklist:** yes
- **Association For Computational Linguistics - Blind Submission License Agreement:** On behalf of all authors, I agree for this and all previous versions of this submission
- **Submission Number:** 500

## 🧑‍⚖️ Meta Review of Submission500 by Area Chair 3Z1z

Meta Reviewby Area Chair 3Z1z19 May 2026, 16:48 (modified: 22 May 2026, 14:01)Senior Area Chairs, Area Chairs, Authors, Reviewers Submitted, Program Chairs, Area Chair 3Z1zRevisions

### 📋 Metareview:

The submission presents an interesting, timely approach to LLM alignment by moving away from static parameters toward switchable runtime policy execution. By creating the CITA algorithm and introducing a prompt-held-constant diagnostic benchmark (ECLIPTICA), the paper formalizes a key distinction between task instruction-following and policy instruction-alignment. The core method demonstrates notable mathematical validation via separated Fisher trust geometry, yielding compelling evaluation scores over conventional DPO and PPO baselines, particularly on truthfulness calibration and semantic cluster separation.

![ELI5: The chair's summary: a model that can switch its rules while it runs, plus a fair test set.](visuals/ACL_ARR_2026_March/01_meta.png)

### ✅ Summary Of Reasons To Publish:

- Unlike DPO, where the parameter [math lost in copy] implicitly couples preference sharpness with reference-model regularization, CITA splits them into two independent knobs ([math lost in copy] and [math lost in copy]). This architectural shift forces a stable Riemannian trust region that preserves behavioral diversity, successfully allowing multi-regime policy switching without collapsing into a single implicit stance.

  ![ELI5: CITA gives two separate knobs where DPO has one knob doing two jobs.](visuals/ACL_ARR_2026_March/02_reason.png)

- The construction of the ECLIPTICA dataset addresses evaluation confounding by holding user queries entirely fixed while counterfactually modifying only the policy instruction.

  ![ELI5: A fair test: keep the question the same, change only the rule.](visuals/ACL_ARR_2026_March/03_reason.png)

- CITA demonstrates exceptional performance on calibration-sensitive and structural dimensions. It shows 54x stronger calibration adaptation on TruthfulQA than DPO (+0.054 vs +0.001) and reaches a superior AQI of 55.0 on LITMUS, proving that its instruction channel penetrates deep into semantic decision boundaries rather than performing surface token matching.

  ![ELI5: The chair saw big wins on two scores.](visuals/ACL_ARR_2026_March/04_reason.png)

### 🛠️ Summary Of Suggested Revisions:

- Narrow Experimental Evaluation and Failure to Demonstrate Scale or Cross-Architecture Generalizability. The empirical validation of the framework is severely constrained, leaving major claims regarding structural adaptability unverified. By restricting all core experiments exclusively to a single model architecture at a single scale (Llama-3.1-8B), the paper fails to prove that CITA transfers reliably across structurally distinct, open-source model families (such as Mistral, Gemma, or Qwen).

  ![ELI5: Fix 1: we tested one model at one size. Try other model families.](visuals/ACL_ARR_2026_March/05_fix.png)

- Limited Behavioral Diversity, Dataset Artifacts, and Potential Evaluation Bias. The scope of the instruction-conditioned alignment is surprisingly narrow and relies on a highly restricted taxonomy. The evaluation suite utilizes an instruction set containing only 10 distinct behavioral types, a sample size too small to reflect the highly nuanced, open-ended operational demands of real-world dynamic deployment.

  ![ELI5: Fix 2: only 10 kinds of rules is too few for the real world.](visuals/ACL_ARR_2026_March/06_fix.png)

- Insufficient Comparative Baseline Depth and Missing Trade-off Analyses. The paper overstates its algorithmic novelty by presenting CITA in isolation from contemporary alignment paradigms that natively handle implicit policy regularization and multi-criteria optimization. The experimental suite lacks critical comparisons against state-of-the-art reference-free or token-level objectives such as SimPO and KTO, which explicitly govern the trade-offs between optimization and policy drift.

  ![ELI5: Fix 3: compare with SimPO and KTO, and show the trade-offs.](visuals/ACL_ARR_2026_March/07_fix.png)

- Additional Formatting & Technical Note for the Authors: The manuscript requires significant and thorough proofreading prior to resubmission. It currently suffers from multiple academic text defects, including repeated reference entries (such as TruthfulQA and RLHF citations appearing redundantly).

  ![ELI5: Fix 4: proofread; some references appear twice.](visuals/ACL_ARR_2026_March/08_fix.png)

### ⚖️ Assessment

- **Overall Assessment:** 2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.

  ![ELI5: One reviewer said borderline, two said resubmit, and the chair said resubmit.](visuals/ACL_ARR_2026_March/09_decision.png)

- **Reported Issues:** No
- **Publication Ethics Policy Compliance:** I used a privacy-preserving tool exclusively for the use case(s) approved by PEC policy, such as language edits

## 📝 Official Review of Submission500 by Reviewer KpHA

Official Reviewby Reviewer KpHA23 Apr 2026, 10:09 (modified: 03 May 2026, 04:53)Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer KpHARevisions

### 📋 Paper Summary:

This paper tackles a genuinely practical problem: LLM alignment is usually baked into the weights at training time and then frozen, which is increasingly at odds with real-world deployments where the same base model needs to serve different roles (customer support, compliance, creative writing, etc.) with different behavioral postures. The authors propose reframing alignment as an instruction-driven, runtime-switchable control mechanism. Their concrete contributions are: (1) CITA, a training algorithm that conditions preference optimization on explicit alignment instructions and uses a mandatory KL anchor to prevent mode collapse, and (2) ECLIPTICA, a diagnostic benchmark with 3,000 test cases designed to isolate the causal effect of alignment instructions by holding the user prompt fixed while varying only the instruction.

### 💪 Summary Of Strengths:

- The problem is well-motivated and increasingly relevant. As LLMs get deployed as agentic backbones behind multiple products, the "one model, many behavioral contracts" scenario is not hypothetical—it is happening right now. The paper articulates this deployment pain point clearly.

  ![ELI5: A real problem: today one model must follow many products' rules.](visuals/ACL_ARR_2026_March/10_strength.png)

- CITA's objective is theoretically grounded. Making the preference loss conditional on the alignment instruction I (i.e., learning π(Y|I,X)) rather than learning a single implicit preference regime π(Y|X) is a principled departure from standard DPO. The mandatory KL anchor is structurally important here—without it, gradients from competing instructions would interfere or collapse into a single dominant mode. The self-quenching and directional purity analysis in the gradient derivation adds depth.

  ![ELI5: A solid idea: the answer depends on the rule, and a KL anchor keeps rules from collapsing into one.](visuals/ACL_ARR_2026_March/11_strength.png)

- The ECLIPTICA benchmark is carefully designed. Holding the user prompt X constant while varying only I is the right way to isolate instruction-conditioned alignment from superficial instruction following. The instruction synthesis pipeline (5 judge models → BERTScore filtering → human quality gate) is more rigorous than hand-writing a few tone keywords.

  ![ELI5: A careful test: the question stays the same, only the rule changes, and the rules were built in steps.](visuals/ACL_ARR_2026_March/12_strength.png)

- The evaluation is broad. Five different benchmarks (ECLIPTICA, TruthfulQA, Conditional Safety, Length Control, LITMUS) cover truthfulness, safety, verbosity control, and general alignment quality—not just one narrow dimension.

  ![ELI5: Broad testing: five benchmarks, not just one.](visuals/ACL_ARR_2026_March/13_strength.png)

### ⚠️ Summary Of Weaknesses:

- The core distinction from standard instruction following is murky. The authors repeatedly claim they are doing "instruction-conditioned alignment" rather than "prompt hacks," but at inference time CITA still concatenates the alignment instruction with the user prompt (Table 1 essentially shows system-prompt-like instructions prepended to the user query). While the training objective is indeed conditional, the runtime switching mechanism is textually indistinguishable from asking a model "Respond concisely and professionally." The paper needs to more clearly articulate what CITA learns that a well-tuned model cannot already do via careful system prompt engineering. The bad cases shown for DPO/PPO/GRPO in Figure 1 look more like alignment failures than inherent limitations of static alignment.

  ![ELI5: Is this more than a good system prompt? At run time both look the same.](visuals/ACL_ARR_2026_March/14_weakness.png)

- No discussion of training cost. CITA requires preference quadruples (I, X, Y+, Y−) across multiple instruction conditions. How much more data and compute does this need compared to standard DPO? The Fisher metric computation and KL anchoring add overhead—are these negligible or prohibitive at larger scales? Without this, it is hard to judge whether the switchability gains are worth the cost.

  ![ELI5: How much does it cost? More data and compute than DPO?](visuals/ACL_ARR_2026_March/15_weakness.png)

- Only one model size is tested. All experiments are on Llama-3.1-8B. For a method whose main selling point is deployment flexibility, the absence of results on larger models (e.g., 70B) or smaller ones (e.g., 3B) is a significant gap. Does switchability degrade or improve with scale? The community needs to know.

  ![ELI5: Only one model size. Does switching get better or worse with size?](visuals/ACL_ARR_2026_March/16_weakness.png)

- The benchmark coverage is narrow in domain. The 300 prompts are all drawn from HH-RLHF, which skews toward safety/helpfulness scenarios. Creative writing, coding assistance, and educational tutoring—domains where style switching is arguably even more valuable—are underrepresented. Also, 10 instruction types may not capture the richness of real deployment needs.

  ![ELI5: All questions come from one place, and there are only 10 rule types.](visuals/ACL_ARR_2026_March/17_weakness.png)

- No analysis of interference across many instructions. The paper shows the model can switch among 10 instructions, but what happens at 50 or 100? Does CITA's KL anchor still suffice, or do instructions start bleeding into each other? Scalability of the switchable policy space is a crucial question for deployment and is not addressed.

  ![ELI5: 10 rules work. What about 50 or 100? Do they start to bleed together?](visuals/ACL_ARR_2026_March/18_weakness.png)

### 💡 Comments Suggestions And Typos:

- Table 1 is an effective teaser. However, clarify in the caption whether all responses come from a single trained checkpoint or different ones.

  ![ELI5: Say in the Table 1 caption: one trained model, or several?](visuals/ACL_ARR_2026_March/19_ask.png)

- The gradient derivation (self-quenching, directional purity) is relegated to the appendix, but its key intuitions deserve a sentence or two in the main text for readers who skip math.

  ![ELI5: Put one or two plain sentences of the gradient idea in the main text.](visuals/ACL_ARR_2026_March/20_ask.png)

- Figure 5 shows CITA_Instruct and CITA_NoInstruct have a clear gap, but DPO_Instruct and DPO_NoInstruct barely differ. If this means DPO effectively ignores the instruction signal, that is a strong finding—call it out explicitly.

  ![ELI5: Say it loudly: DPO seems to ignore the rule, and CITA does not.](visuals/ACL_ARR_2026_March/21_ask.png)

- 4.The "shared manifold neighborhood" / "Riemannian chart" language is elegant but could use a concrete intuition for non-geometry readers. Minor: "shared manifold neighborhood" is used before being formally defined; Figure 3 caption has some rendering issues with ∆θ.

  ![ELI5: Explain the geometry words simply, and fix a figure caption.](visuals/ACL_ARR_2026_March/22_ask.png)

### 🎯 Scores and declarations

- **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
- **Soundness:** 4 = Strong: This study provides sufficient support for all of its claims. Some extra experiments could be nice, but not essential.
- **Excitement:** 3.5
- **Overall Assessment:** 3.5 = Borderline Conference

  ![ELI5: Reviewer KpHA: borderline, and finds the work sound.](visuals/ACL_ARR_2026_March/23_scores.png)

- **Ethical Concerns:** There are no concerns with this submission
- **Reproducibility:** 4 = They could mostly reproduce the results, but there may be some variation because of sample variance or minor variations in their interpretation of the protocol or method.
- **Datasets:** 4 = Useful: I would recommend the new datasets to other researchers or developers for their ongoing work.
- **Software:** 3 = Potentially useful: Someone might find the new software useful for their work.
- **Knowledge Of Or Educated Guess At Author Identity:** No
- **Knowledge Of Paper:** N/A, I do not know anything about the paper from outside sources
- **Knowledge Of Paper Source:** N/A, I do not know anything about the paper from outside sources
- **Impact Of Knowledge Of Paper:** N/A, I do not know anything about the paper from outside sources
- **Reviewer Certification:** I certify that the review I entered accurately reflects my assessment of the work. If you used any type of automated tool to help you craft your review, I hereby certify that its use was restricted to improving grammar and style, and the substance of the review is either my own work or the work of an acknowledged secondary reviewer.
- **Publication Ethics Policy Compliance:** I used a privacy-preserving tool exclusively for the use case(s) approved by PEC policy, such as language edits

## 📝 Official Review of Submission500 by Reviewer shuX

Official Reviewby Reviewer shuX20 Apr 2026, 12:38 (modified: 03 May 2026, 04:53)Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer shuXRevisions

### 📋 Paper Summary:

This paper proposes ECLIPTICA, a framework for treating alignment as an instruction-conditioned, runtime-controllable interface, and CITA, a preference optimization method that incorporates instruction conditioning with an explicit KL anchor. The key idea is to enable a single model to switch between multiple behavioral policies (e.g., safety, tone, verbosity) using natural language instructions. The paper also introduces a benchmark that isolates instruction effects by holding prompts constant. Experiments on Llama-3.1-8B show improved instruction sensitivity over DPO, PPO, and GRPO across several benchmarks.

### 💪 Summary Of Strengths:

- Timely and relevant problem formulation: Treating alignment as a runtime control interface is a compelling direction, particularly for agentic systems and multi-policy deployment settings where a single model must adapt to different behavioral contracts.

  ![ELI5: Timely: alignment as a control you can switch while the model runs.](visuals/ACL_ARR_2026_March/24_strength.png)

- Empirical improvements: The method demonstrates consistent gains in instruction sensitivity across multiple benchmarks, particularly on calibration and alignment-quality metrics.

  ![ELI5: Steady gains: the model follows the rule better across benchmarks.](visuals/ACL_ARR_2026_March/25_strength.png)

- Benchmark contribution: The introduction of a prompt-held-constant benchmark to isolate instruction-conditioned behavior is a meaningful contribution. The dataset construction pipeline is also interesting; if validated carefully (e.g., ruling out shortcut learning), it has the potential to be a useful resource for the community.

  ![ELI5: A useful test set, once shortcuts are ruled out.](visuals/ACL_ARR_2026_March/26_strength.png)

### ⚠️ Summary Of Weaknesses:

- Limited evaluation scope: Results are restricted to a single backbone (Llama-3.1-8B), limiting claims of generality across architectures and scales.

  ![ELI5: Only one model, so we cannot say it works everywhere.](visuals/ACL_ARR_2026_March/27_weakness.png)

- Missing capability evaluation: The paper does not assess standard capabilities (e.g., MMLU, GSM8K, HumanEval). Given known trade-offs in alignment tuning, it is important to verify that base capabilities are preserved.

  ![ELI5: Did the model forget its skills? Check knowledge, math and coding.](visuals/ACL_ARR_2026_March/28_weakness.png)

- Unclear novelty over prior work: The method is closely related to DPO with instruction conditioning and explicit KL regularization. The paper does not clearly demonstrate behavior beyond existing approaches.

  ![ELI5: It looks like DPO, plus the rule in the input, plus KL. What is new?](visuals/ACL_ARR_2026_March/29_weakness.png)

- KL contribution not fully substantiated: While the paper emphasizes a “mandatory KL” anchor, KL-based stabilization is standard in prior work. The current experiments do not convincingly establish that this component is uniquely necessary.

  ![ELI5: KL anchors are common; show that ours is truly needed.](visuals/ACL_ARR_2026_March/30_weakness.png)

- Theoretical overstatement: The gradient analysis largely follows standard DPO formulations, and the claimed properties do not appear specific to the proposed method.

  ![ELI5: The gradient math mostly follows DPO; its properties are not special to CITA.](visuals/ACL_ARR_2026_March/31_weakness.png)

- Lack of statistical rigor: Key ablations are single-seed and do not report variance.

  ![ELI5: Key tests ran only once; show how much the results wobble.](visuals/ACL_ARR_2026_March/32_weakness.png)

- Benchmark construction concerns: Instruction types are derived from query-specific preference pairs and then clustered into fixed categories. This raises the possibility that instruction classes may encode latent biases from their source distribution (e.g., certain instructions correlating with particular query types), which weakens the claim of clean causal control.

  ![ELI5: Rule types may carry hidden hints from the questions they came from.](visuals/ACL_ARR_2026_March/33_weakness.png)

- Potential shortcut learning: Because both training and evaluation vary instructions while holding the query fixed, the setup does not fully rule out degenerate solutions where the model maps instructions directly to response patterns, rather than learning genuine interaction between instruction and query.

  ![ELI5: The model might map rule to answer style without reading the question.](visuals/ACL_ARR_2026_March/34_weakness.png)

- Presentation: The paper contains repeated high-level framing that obscures the core technical contribution.

  ![ELI5: Too much repeated big-picture talk hides the core idea.](visuals/ACL_ARR_2026_March/35_weakness.png)

### 💡 Comments Suggestions And Typos:

- (1) Evaluate capability preservation:(e.g., MMLU, GSM8K, HumanEval)

  ![ELI5: Ask 1: check that knowledge, math and coding skills survive.](visuals/ACL_ARR_2026_March/36_ask.png)

- (2) Isolate the contribution of KL: Perform a controlled ablation along with a joint (β,λ) sweep and multi-seed results to establish whether KL plays a uniquely necessary role.

  ![ELI5: Ask 2: turn KL off and on, sweep β, λ together, and use several seeds.](visuals/ACL_ARR_2026_March/37_ask.png)

- (3) Test instruction–query interaction explicitly: Add a diagnostic such as: query-scrambled evaluation (replace X while keeping I fixed), or instruction-only evaluation to verify that the model depends jointly on (I,X) rather than instruction shortcuts.

  ![ELI5: Ask 3: swap the question but keep the rule. Does the answer still fit?](visuals/ACL_ARR_2026_March/38_ask.png)

- (4) Analyze instruction distribution: Provide statistics showing that instruction types are balanced across query categories and that their semantics are not biased by the underlying data distribution.

  ![ELI5: Ask 4: show that rule types are spread evenly across kinds of questions.](visuals/ACL_ARR_2026_March/39_ask.png)

- (5) Evaluate multi-regime stability: Report per-instruction performance, loss curves, or interference analysis to demonstrate stable learning across multiple alignment regimes.

  ![ELI5: Ask 5: show results for each rule, and check the rules do not clash.](visuals/ACL_ARR_2026_March/40_ask.png)

- (6) Evaluate on more models, variations in backbone and size.

  ![ELI5: Ask 6: test more models, of other families and sizes.](visuals/ACL_ARR_2026_March/41_ask.png)

- (7) Report inter-annotator agreements for LLM judges as well as humans, even for the rejected samples.

  ![ELI5: Ask 7: report how often the judges agree, and how often people agree.](visuals/ACL_ARR_2026_March/42_ask.png)

- (7) Tighten presentation

  ![ELI5: Ask 8: tighten the writing.](visuals/ACL_ARR_2026_March/43_ask.png)

### 🎯 Scores and declarations

- **Confidence:** 3 =  Pretty sure, but there's a chance I missed something. Although I have a good feel for this area in general, I did not carefully check the paper's details, e.g., the math or experimental design.
- **Soundness:** 2.5
- **Excitement:** 3 = Interesting: I might mention some points of this paper to others and/or attend its presentation in a conference if there's time.
- **Overall Assessment:** 2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.

  ![ELI5: Reviewer shuX: resubmit, with middling soundness.](visuals/ACL_ARR_2026_March/44_scores.png)

- **Limitations And Societal Impact:** The societal impact or broad impact is not mentioned. However the authors do a good job of highlighting the limitations. One cannot be fixed all of them in a single paper, but clearly stating them helps the community
- **Ethical Concerns:** There are no concerns with this submission
- **Needs Ethics Review:** No
- **Reproducibility:** 3 = They could reproduce the results with some difficulty. The settings of parameters are underspecified or subjectively determined, and/or the training/evaluation data are not widely available.
- **Datasets:** 4 = Useful: I would recommend the new datasets to other researchers or developers for their ongoing work.
- **Software:** 4 = Useful: I would recommend the new software to other researchers or developers for their ongoing work.
- **Knowledge Of Or Educated Guess At Author Identity:** Yes
- **Knowledge Of Paper:** After the review process started
- **Knowledge Of Paper Source:** other (specify)
- **Knowledge Of Paper Source Other:** One of the reviewer posted a link to the paper
- **Impact Of Knowledge Of Paper:** Not at all
- **Knowledge Of Authors Guess:** The preprint is not anonymized.
- **Reviewer Certification:** I certify that the review I entered accurately reflects my assessment of the work. If you used any type of automated tool to help you craft your review, I hereby certify that its use was restricted to improving grammar and style, and the substance of the review is either my own work or the work of an acknowledged secondary reviewer.
- **Publication Ethics Policy Compliance:** I used the Revas tool to check for review issues (https://revas.mbzuai.ac.ae)

## 📝 Official Review of Submission500 by Reviewer gMno

Official Reviewby Reviewer gMno19 Apr 2026, 13:33 (modified: 03 May 2026, 04:53)Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer gMnoRevisions

### 📋 Paper Summary:

This paper studies instruction conditioned alignment to enable switchable alignment policies for LLMs.

### 💪 Summary Of Strengths:

- This paper studies an important problem that fits within the scope of *ACL.

  ![ELI5: An important problem that fits the conference.](visuals/ACL_ARR_2026_March/45_strength.png)

- Empirical studies are applied to demonstrate the usefulness of CITA.

  ![ELI5: Experiments show that CITA is useful.](visuals/ACL_ARR_2026_March/46_strength.png)

### ⚠️ Summary Of Weaknesses:

- The paper overstates its novelty. The paper could benefit from comparison with
  - SimPO, KTO which use regularization to trade-off policies
  - Multi-objective decoding

  ![ELI5: It claims too much newness; compare with SimPO, KTO and multi-objective decoding.](visuals/ACL_ARR_2026_March/47_weakness.png)

- Instruction set has 10 types, which is very limited. Multilingual analysis is missing.

  ![ELI5: Only 10 rule types, and no other languages.](visuals/ACL_ARR_2026_March/48_weakness.png)

- Empirical studies uses Llama-3.11-8B. More models should be used for evaluations to demonstrate generalizability.

  ![ELI5: One model only; test more models to show it generalizes.](visuals/ACL_ARR_2026_March/49_weakness.png)

- Trade-off analysis on helpfulness, safety when using switchable policy should be more detailed.

  ![ELI5: Show the trade-off: when the rule switches, how much help is traded for safety?](visuals/ACL_ARR_2026_March/50_weakness.png)

- The paper could benefit from comparison with other safety baselines.

  ![ELI5: Compare with other safety methods.](visuals/ACL_ARR_2026_March/51_weakness.png)

- CITA should be tested against SOTA attacks such as jailbreak attacks.

  ![ELI5: Attack it: does the switch hold up against jailbreaks?](visuals/ACL_ARR_2026_March/52_weakness.png)

- The paper needs significant and careful proofreading. The paper contains repeated references such as TruthfulQA, RLHF, hallucinated reference (OPT-IML).

  ![ELI5: Proofread: some references repeat, and one looks invented.](visuals/ACL_ARR_2026_March/53_weakness.png)

### 💡 Comments Suggestions And Typos:

The paper manipulates the space between main body text and figure/table captions, which makes the paper hard to read than it should.

![ELI5: Squeezed spacing around figures and tables makes it hard to read.](visuals/ACL_ARR_2026_March/54_ask.png)

### 🎯 Scores and declarations

- **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
- **Soundness:** 2 = Poor: Some of the main claims are not sufficiently supported. There are major technical/methodological problems.
- **Excitement:** 2 = Potentially Interesting: this paper does not resonate with me, but it might with others in the *ACL community.
- **Overall Assessment:** 2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.

  ![ELI5: Reviewer gMno: resubmit, low soundness, and quite sure.](visuals/ACL_ARR_2026_March/55_scores.png)

- **Ethical Concerns:** There are no concerns with this submission
- **Needs Ethics Review:** No
- **Reproducibility:** 2 = They would be hard pressed to reproduce the results: The contribution depends on data that are simply not available outside the author's institution or consortium and/or not enough details are provided.
- **Datasets:** 3 = Potentially useful: Someone might find the new datasets useful for their work.
- **Software:** 3 = Potentially useful: Someone might find the new software useful for their work.
- **Knowledge Of Or Educated Guess At Author Identity:** No
- **Knowledge Of Paper:** N/A, I do not know anything about the paper from outside sources
- **Knowledge Of Paper Source:** N/A, I do not know anything about the paper from outside sources
- **Impact Of Knowledge Of Paper:** N/A, I do not know anything about the paper from outside sources
- **Reviewer Certification:** I certify that the review I entered accurately reflects my assessment of the work. If you used any type of automated tool to help you craft your review, I hereby certify that its use was restricted to improving grammar and style, and the substance of the review is either my own work or the work of an acknowledged secondary reviewer.
- **Publication Ethics Policy Compliance:** I used a privacy-preserving tool exclusively for the use case(s) approved by PEC policy, such as language edits
