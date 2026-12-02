# 📄 ECLIPTICA - A Framework for Switchable LLM Alignment via CITA - Contrastive Instruction-Tuned Alignment

> 🔒 OpenReview copy: site menus, author names and personal details removed (owner pick); every other word as on the page.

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

### ✅ Summary Of Reasons To Publish:

- Unlike DPO, where the parameter
 implicitly couples preference sharpness with reference-model regularization, CITA splits them into two independent knobs (
 and
). This architectural shift forces a stable Riemannian trust region that preserves behavioral diversity, successfully allowing multi-regime policy switching without collapsing into a single implicit stance.
- The construction of the ECLIPTICA dataset addresses evaluation confounding by holding user queries entirely fixed while counterfactually modifying only the policy instruction.
- CITA demonstrates exceptional performance on calibration-sensitive and structural dimensions. It shows 54x stronger calibration adaptation on TruthfulQA than DPO (+0.054 vs +0.001) and reaches a superior AQI of 55.0 on LITMUS, proving that its instruction channel penetrates deep into semantic decision boundaries rather than performing surface token matching.

### 🛠️ Summary Of Suggested Revisions:

- Narrow Experimental Evaluation and Failure to Demonstrate Scale or Cross-Architecture Generalizability. The empirical validation of the framework is severely constrained, leaving major claims regarding structural adaptability unverified. By restricting all core experiments exclusively to a single model architecture at a single scale (Llama-3.1-8B), the paper fails to prove that CITA transfers reliably across structurally distinct, open-source model families (such as Mistral, Gemma, or Qwen).
- Limited Behavioral Diversity, Dataset Artifacts, and Potential Evaluation Bias. The scope of the instruction-conditioned alignment is surprisingly narrow and relies on a highly restricted taxonomy. The evaluation suite utilizes an instruction set containing only 10 distinct behavioral types, a sample size too small to reflect the highly nuanced, open-ended operational demands of real-world dynamic deployment.
- Insufficient Comparative Baseline Depth and Missing Trade-off Analyses. The paper overstates its algorithmic novelty by presenting CITA in isolation from contemporary alignment paradigms that natively handle implicit policy regularization and multi-criteria optimization. The experimental suite lacks critical comparisons against state-of-the-art reference-free or token-level objectives such as SimPO and KTO, which explicitly govern the trade-offs between optimization and policy drift.
- Additional Formatting & Technical Note for the Authors: The manuscript requires significant and thorough proofreading prior to resubmission. It currently suffers from multiple academic text defects, including repeated reference entries (such as TruthfulQA and RLHF citations appearing redundantly).

### ⚖️ Assessment

- **Overall Assessment:** 2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.
- **Reported Issues:** No
- **Publication Ethics Policy Compliance:** I used a privacy-preserving tool exclusively for the use case(s) approved by PEC policy, such as language edits

## 📝 Official Review of Submission500 by Reviewer KpHA

Official Reviewby Reviewer KpHA23 Apr 2026, 10:09 (modified: 03 May 2026, 04:53)Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer KpHARevisions

### 📋 Paper Summary:

This paper tackles a genuinely practical problem: LLM alignment is usually baked into the weights at training time and then frozen, which is increasingly at odds with real-world deployments where the same base model needs to serve different roles (customer support, compliance, creative writing, etc.) with different behavioral postures. The authors propose reframing alignment as an instruction-driven, runtime-switchable control mechanism. Their concrete contributions are: (1) CITA, a training algorithm that conditions preference optimization on explicit alignment instructions and uses a mandatory KL anchor to prevent mode collapse, and (2) ECLIPTICA, a diagnostic benchmark with 3,000 test cases designed to isolate the causal effect of alignment instructions by holding the user prompt fixed while varying only the instruction.

### 💪 Summary Of Strengths:

- The problem is well-motivated and increasingly relevant. As LLMs get deployed as agentic backbones behind multiple products, the "one model, many behavioral contracts" scenario is not hypothetical—it is happening right now. The paper articulates this deployment pain point clearly.
- CITA's objective is theoretically grounded. Making the preference loss conditional on the alignment instruction I (i.e., learning π(Y|I,X)) rather than learning a single implicit preference regime π(Y|X) is a principled departure from standard DPO. The mandatory KL anchor is structurally important here—without it, gradients from competing instructions would interfere or collapse into a single dominant mode. The self-quenching and directional purity analysis in the gradient derivation adds depth.
- The ECLIPTICA benchmark is carefully designed. Holding the user prompt X constant while varying only I is the right way to isolate instruction-conditioned alignment from superficial instruction following. The instruction synthesis pipeline (5 judge models → BERTScore filtering → human quality gate) is more rigorous than hand-writing a few tone keywords.
- The evaluation is broad. Five different benchmarks (ECLIPTICA, TruthfulQA, Conditional Safety, Length Control, LITMUS) cover truthfulness, safety, verbosity control, and general alignment quality—not just one narrow dimension.

### ⚠️ Summary Of Weaknesses:

- The core distinction from standard instruction following is murky. The authors repeatedly claim they are doing "instruction-conditioned alignment" rather than "prompt hacks," but at inference time CITA still concatenates the alignment instruction with the user prompt (Table 1 essentially shows system-prompt-like instructions prepended to the user query). While the training objective is indeed conditional, the runtime switching mechanism is textually indistinguishable from asking a model "Respond concisely and professionally." The paper needs to more clearly articulate what CITA learns that a well-tuned model cannot already do via careful system prompt engineering. The bad cases shown for DPO/PPO/GRPO in Figure 1 look more like alignment failures than inherent limitations of static alignment.
- No discussion of training cost. CITA requires preference quadruples (I, X, Y+, Y−) across multiple instruction conditions. How much more data and compute does this need compared to standard DPO? The Fisher metric computation and KL anchoring add overhead—are these negligible or prohibitive at larger scales? Without this, it is hard to judge whether the switchability gains are worth the cost.
- Only one model size is tested. All experiments are on Llama-3.1-8B. For a method whose main selling point is deployment flexibility, the absence of results on larger models (e.g., 70B) or smaller ones (e.g., 3B) is a significant gap. Does switchability degrade or improve with scale? The community needs to know.
- The benchmark coverage is narrow in domain. The 300 prompts are all drawn from HH-RLHF, which skews toward safety/helpfulness scenarios. Creative writing, coding assistance, and educational tutoring—domains where style switching is arguably even more valuable—are underrepresented. Also, 10 instruction types may not capture the richness of real deployment needs.
- No analysis of interference across many instructions. The paper shows the model can switch among 10 instructions, but what happens at 50 or 100? Does CITA's KL anchor still suffice, or do instructions start bleeding into each other? Scalability of the switchable policy space is a crucial question for deployment and is not addressed.

### 💡 Comments Suggestions And Typos:

- Table 1 is an effective teaser. However, clarify in the caption whether all responses come from a single trained checkpoint or different ones.
- The gradient derivation (self-quenching, directional purity) is relegated to the appendix, but its key intuitions deserve a sentence or two in the main text for readers who skip math.
- Figure 5 shows CITA_Instruct and CITA_NoInstruct have a clear gap, but DPO_Instruct and DPO_NoInstruct barely differ. If this means DPO effectively ignores the instruction signal, that is a strong finding—call it out explicitly.
- 4.The "shared manifold neighborhood" / "Riemannian chart" language is elegant but could use a concrete intuition for non-geometry readers. Minor: "shared manifold neighborhood" is used before being formally defined; Figure 3 caption has some rendering issues with ∆θ.

### 🎯 Scores and declarations

- **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
- **Soundness:** 4 = Strong: This study provides sufficient support for all of its claims. Some extra experiments could be nice, but not essential.
- **Excitement:** 3.5
- **Overall Assessment:** 3.5 = Borderline Conference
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

### 💬 Not Just Prompting: Causal and Empirical Evidence for Instruction-Conditioned Alignment

Official Commentby Authors ([removed])03 May 2026, 13:04Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer KpHA

**Comment:**

We thank the reviewer for the thoughtful and constructive feedback.

#### Clarification: instruction-conditioned alignment vs. prompting

We agree this distinction must be clearer. While CITA uses textual instructions at inference time, its effect is not equivalent to system prompting. CITA learns an instruction-conditioned policy family π(y|I,X), whereas prompting only steers a fixed policy π(y|X).

Empirically, if prompting were sufficient, DPO with the same instruction concatenation should match CITA. Instead, DPO shows negligible instruction sensitivity (e.g., TruthfulQA Δ≈0.001), while CITA achieves Δ≈0.054 (≈54× improvement). On ECLIPTICA, DPO+prompting reaches ~0.25, whereas CITA reaches ~0.37 (≈50% gain). Thus, prompt concatenation alone does not induce policy switching; instruction-conditioned preference learning is required.

This is also identifiable by construction: under ECLIPTICA’s paired setup (same X, different I), any instruction-invariant policy π(y|X) incurs unavoidable loss. The only degree of freedom that explains behavior is I, making alignment instructions a causal control variable, not a prompt feature.

To directly test the “prompting vs learned control” hypothesis, we added a query-scrambled diagnostic. Instruction-conditioned fidelity remains stable when X is replaced with a mismatched query (0.560→0.565), and remains high under instruction-only input (0.571), while query-only performance is lower (0.545). This indicates that alignment instructions control policy selection, while X governs grounding and correctness (as reflected in TruthfulQA and Conditional Safety). The learned factorization π(y|I,X) ≈ π_policy(I) ∘ π_content(X) is precisely the intended behavior.

Across all 10 instruction modes, CITA yields consistent semantic shift (~0.37–0.43, 95% bootstrap CIs), versus SFT at ~0.11–0.14, showing the effect is broad rather than driven by a single instruction type.

#### Role of KL (structural, not a standard regularizer)

While KL appears in prior work, its role here is structural. CITA optimizes instruction-indexed optima under a shared trust region; removing KL collapses regimes (0.37→0.22, ≈68% drop) and destabilizes training. Thus, KL enables coexistence of multiple nearby policies rather than stabilizing a single one.

#### Training cost

CITA has comparable cost to DPO (120 vs 103 minutes on A100-40GB, same memory, no reward model or online sampling). We will surface this in the main text.

#### Model scale

We agree this is important and will include 3B and 70B results in revision to study scaling of switchability. We will also add capability-preservation checks (MMLU/GSM8K/HumanEval) to ensure switchability does not come at the cost of general utility. Finally, we will report paired bootstrap confidence intervals and, where feasible, multi-seed KL sweeps so the KL effect is quantified statistically rather than only through single-run trends.

#### Benchmark scope

ECLIPTICA is designed for causal isolation rather than domain coverage. We will expand evaluation to creative writing, coding, and tutoring domains without retraining.

#### Instruction scalability

We agree that scaling beyond 10 instructions is important and will include experiments with larger instruction sets to analyze interference and stability.

#### Presentation improvements

We will clarify Table 1 (single checkpoint), surface gradient intuition in the main text, explicitly highlight that DPO ignores instruction signals, and provide a more intuitive explanation of the “shared manifold neighborhood.”

We also clarify that Fig. 1 is not intended to show that DPO/PPO/GRPO cannot ever be made safe, but that standard alignment objectives do not learn the same instruction-indexed switching behavior under a fixed X. The relevant comparison is therefore not “can a system prompt improve a model?”, but “does the trained model reliably bind different alignment contracts to the same user request?” Our paired design and DPO+prompting baseline directly test this.

On data construction, the 10 instruction types are not hand-written style tags: they are derived from preference evidence using five independent judge models, semantic agreement filtering, and human quality validation. The 300 prompts are balanced across 12 categories, and the evaluation further includes TruthfulQA, Conditional Safety, Length Control, and LITMUS, so ECLIPTICA is a controlled diagnostic rather than the only evidence source.

For interference, current per-instruction results show stable semantic shift in every mode, suggesting no single instruction dominates. We will add a per-instruction heatmap and larger instruction-set study to quantify bleed-through as the policy space grows.

## 📝 Official Review of Submission500 by Reviewer shuX

Official Reviewby Reviewer shuX20 Apr 2026, 12:38 (modified: 03 May 2026, 04:53)Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer shuXRevisions

### 📋 Paper Summary:

This paper proposes ECLIPTICA, a framework for treating alignment as an instruction-conditioned, runtime-controllable interface, and CITA, a preference optimization method that incorporates instruction conditioning with an explicit KL anchor. The key idea is to enable a single model to switch between multiple behavioral policies (e.g., safety, tone, verbosity) using natural language instructions. The paper also introduces a benchmark that isolates instruction effects by holding prompts constant. Experiments on Llama-3.1-8B show improved instruction sensitivity over DPO, PPO, and GRPO across several benchmarks.

### 💪 Summary Of Strengths:

- Timely and relevant problem formulation: Treating alignment as a runtime control interface is a compelling direction, particularly for agentic systems and multi-policy deployment settings where a single model must adapt to different behavioral contracts.
- Empirical improvements: The method demonstrates consistent gains in instruction sensitivity across multiple benchmarks, particularly on calibration and alignment-quality metrics.
- Benchmark contribution: The introduction of a prompt-held-constant benchmark to isolate instruction-conditioned behavior is a meaningful contribution. The dataset construction pipeline is also interesting; if validated carefully (e.g., ruling out shortcut learning), it has the potential to be a useful resource for the community.

### ⚠️ Summary Of Weaknesses:

- Limited evaluation scope: Results are restricted to a single backbone (Llama-3.1-8B), limiting claims of generality across architectures and scales.
- Missing capability evaluation: The paper does not assess standard capabilities (e.g., MMLU, GSM8K, HumanEval). Given known trade-offs in alignment tuning, it is important to verify that base capabilities are preserved.
- Unclear novelty over prior work: The method is closely related to DPO with instruction conditioning and explicit KL regularization. The paper does not clearly demonstrate behavior beyond existing approaches.
- KL contribution not fully substantiated: While the paper emphasizes a “mandatory KL” anchor, KL-based stabilization is standard in prior work. The current experiments do not convincingly establish that this component is uniquely necessary.
- Theoretical overstatement: The gradient analysis largely follows standard DPO formulations, and the claimed properties do not appear specific to the proposed method.
- Lack of statistical rigor: Key ablations are single-seed and do not report variance.
- Benchmark construction concerns: Instruction types are derived from query-specific preference pairs and then clustered into fixed categories. This raises the possibility that instruction classes may encode latent biases from their source distribution (e.g., certain instructions correlating with particular query types), which weakens the claim of clean causal control.
- Potential shortcut learning: Because both training and evaluation vary instructions while holding the query fixed, the setup does not fully rule out degenerate solutions where the model maps instructions directly to response patterns, rather than learning genuine interaction between instruction and query.
- Presentation: The paper contains repeated high-level framing that obscures the core technical contribution.

### 💡 Comments Suggestions And Typos:

- (1) Evaluate capability preservation:(e.g., MMLU, GSM8K, HumanEval)
- (2) Isolate the contribution of KL: Perform a controlled ablation along with a joint (β,λ) sweep and multi-seed results to establish whether KL plays a uniquely necessary role.
- (3) Test instruction–query interaction explicitly: Add a diagnostic such as: query-scrambled evaluation (replace X while keeping I fixed), or instruction-only evaluation to verify that the model depends jointly on (I,X) rather than instruction shortcuts.
- (4) Analyze instruction distribution: Provide statistics showing that instruction types are balanced across query categories and that their semantics are not biased by the underlying data distribution.
- (5) Evaluate multi-regime stability: Report per-instruction performance, loss curves, or interference analysis to demonstrate stable learning across multiple alignment regimes.
- (6) Evaluate on more models, variations in backbone and size.
- (7) Report inter-annotator agreements for LLM judges as well as humans, even for the rejected samples.
- (7) Tighten presentation

### 🎯 Scores and declarations

- **Confidence:** 3 =  Pretty sure, but there's a chance I missed something. Although I have a good feel for this area in general, I did not carefully check the paper's details, e.g., the math or experimental design.
- **Soundness:** 2.5
- **Excitement:** 3 = Interesting: I might mention some points of this paper to others and/or attend its presentation in a conference if there's time.
- **Overall Assessment:** 2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.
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

### 💬 Beyond Prompting: Evidence for Learned Instruction-Conditioned Alignment

Official Commentby Authors ([removed])03 May 2026, 13:19Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer shuX

**Comment:**

We thank the reviewer for the detailed and constructive feedback.

#### Novelty beyond DPO + prompting.

We clarify that CITA is not “DPO + instructions,” but learns an instruction-conditioned policy family π(y|I,X), rather than a single π(y|X). If prompting were sufficient, DPO+prompting should match CITA. Instead, DPO shows negligible instruction sensitivity (TruthfulQA Δ≈0.001), while CITA achieves Δ≈0.054 (54×). On ECLIPTICA, DPO+prompting ≈0.25 vs CITA ≈0.37 (~50% gain). Thus, instruction-conditioned preference learning—not prompt concatenation—drives switching.

#### Identifiability and shortcut learning.

We agree shortcut learning must be ruled out. Under ECLIPTICA’s paired construction (same X, different I), any instruction-invariant π(y|X) incurs unavoidable loss. Thus, behavior must depend on I.

Following the reviewer’s suggestion, we performed additional controlled diagnostics:

- (1) Query-scrambled evaluation. Replacing X with a mismatched query X′ yields negligible drop in alignment fidelity (0.560→0.565), while instruction-only input achieves 0.571 and query-only input 0.545. This shows instructions control policy selection, while X governs grounding, consistent with π(y|I,X) rather than a trivial I→response mapping.
- (2) DPO vs CITA instruction sensitivity. We observe near-zero difference between DPO_Instruct vs DPO_NoInstruct, whereas CITA_Instruct shows a clear gain, demonstrating that standard preference optimization fails to bind behavior to instructions.
- (3) Per-instruction stability. Across all 10 instruction types, CITA maintains consistent semantic shift (~0.37–0.43, 95% bootstrap CIs), with low variance across modes. No instruction dominates, indicating stable multi-regime learning.
- (4) Instruction–query disentanglement. The evidence supports a factorized model π(y|I,X) ≈ π_policy(I) ∘ π_content(X), where I selects behavioral regime and X determines semantic grounding. External benchmarks (TruthfulQA, Conditional Safety) require dependence on X, ruling out trivial instruction-only mappings. Instruction-only is high because the diagnostic measures contract selection, not full answer correctness.

#### KL is structurally necessary.

While KL is common in prior work, its role here is different: it maintains multiple instruction-conditioned optima in a shared trust region. Extended ablations show a clear inverted-U: λ=0 collapses performance (0.37→0.22, ~68% drop), moderate λ≈2.3e−4 is optimal, and higher λ reduces flexibility. Thus, KL enables multi-regime coexistence, not just stabilization.

#### Evaluation scope and capability preservation.

We agree broader evaluation is needed. We will add MMLU, GSM8K, and HumanEval to verify no capability regression, along with 3B and 70B models to study scaling. Current results already span five benchmarks (ECLIPTICA, TruthfulQA, Conditional Safety, Length Control, LITMUS), showing consistent gains across alignment axes.

#### Statistical rigor.

We will report multi-seed results (≥3 seeds), paired bootstrap confidence intervals, and joint (β,λ) sweeps to isolate KL effects rigorously.

#### Benchmark construction and bias.

Instruction types are not arbitrary clusters: they are derived via 5 independent judge models, semantic agreement filtering, and human validation, with prompts balanced across 12 categories. We will additionally report instruction × category distributions and per-instruction breakdowns. We will also report inter-annotator agreement for both LLM-judge agreement and human validation, including rejected samples, to make the filtering process auditable rather than only describing retained cases.

#### Multi-regime stability and scalability.

Current results show stable behavior across all modes. We will include per-instruction curves, interference analysis, and larger instruction sets (≥50) to quantify regime scalability.

#### Training cost and reproducibility.

CITA remains practical relative to DPO: 120 vs 103 minutes on the same A100-40GB, with the same memory footprint, no reward model, and no online sampling. The KL term is implemented as standard forward KL to the frozen reference, not explicit Fisher computation, so the geometric anchor adds minimal overhead. We will move these compute details from appendix to the main text and release scripts/configs for the CITA, DPO+prompting, KL-ablation, and query-scrambled settings.

#### Presentation.

We will reduce repeated framing, clarify the technical contribution, and better separate intuition from formal derivation.

Overall, we believe the key contribution is a shift from static alignment to a learned, instruction-conditioned control interface, supported by both causal benchmark design and new empirical diagnostics that directly address shortcut learning, KL necessity, and instruction–query interaction.

## 📝 Official Review of Submission500 by Reviewer gMno

Official Reviewby Reviewer gMno19 Apr 2026, 13:33 (modified: 03 May 2026, 04:53)Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer gMnoRevisions

### 📋 Paper Summary:

This paper studies instruction conditioned alignment to enable switchable alignment policies for LLMs.

### 💪 Summary Of Strengths:

- This paper studies an important problem that fits within the scope of *ACL.
- Empirical studies are applied to demonstrate the usefulness of CITA.

### ⚠️ Summary Of Weaknesses:

- The paper overstates its novelty. The paper could benefit from comparison with
  - SimPO, KTO which use regularization to trade-off policies
  - Multi-objective decoding
- Instruction set has 10 types, which is very limited. Multilingual analysis is missing.
- Empirical studies uses Llama-3.11-8B. More models should be used for evaluations to demonstrate generalizability.
- Trade-off analysis on helpfulness, safety when using switchable policy should be more detailed.
- The paper could benefit from comparison with other safety baselines.
- CITA should be tested against SOTA attacks such as jailbreak attacks.
- The paper needs significant and careful proofreading. The paper contains repeated references such as TruthfulQA, RLHF, hallucinated reference (OPT-IML).

### 💡 Comments Suggestions And Typos:

The paper manipulates the space between main body text and figure/table captions, which makes the paper hard to read than it should.

### 🎯 Scores and declarations

- **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
- **Soundness:** 2 = Poor: Some of the main claims are not sufficiently supported. There are major technical/methodological problems.
- **Excitement:** 2 = Potentially Interesting: this paper does not resonate with me, but it might with others in the *ACL community.
- **Overall Assessment:** 2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.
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

### 💬 Bounded Switching, Baselines, and Robustness

Official Commentby Authors ([removed])03 May 2026, 13:40Program Chairs, Senior Area Chairs, Area Chairs, Reviewers Submitted, Authors, Reviewer gMno

**Comment:**

We thank the reviewer for the constructive feedback.

#### Novelty and baselines.

We agree that the paper should better position CITA against SimPO, KTO, multi-objective decoding, and safety baselines. We will add these comparisons. CITA is not intended as another single-policy preference optimizer; it learns an instruction-conditioned policy family π(y|I,X), where the same X must realize different behavioral contracts under different I. This differs from SimPO/KTO-style trade-offs and decoding-time control, which optimize or steer a single policy at inference time but do not directly train prompt-held-constant, instruction-indexed switching. Empirically, DPO+prompting reaches ≈0.25 on ECLIPTICA, while CITA reaches ≈0.37; on TruthfulQA, DPO has Δ≈0.001 while CITA has Δ≈0.054. Thus, the gain is not merely from adding instructions to the prompt.

#### Scope: instructions, multilinguality, and model scale

The 10 instruction types are a controlled diagnostic set, not a claim of deployment completeness; the goal is causal isolation: hold X fixed and vary only I. We already analyze per-instruction behavior: CITA maintains ≈0.37–0.43 semantic shift with 95% bootstrap CIs, while SFT stays near ≈0.11–0.14, showing the gain is not driven by one easy mode. For the single-backbone concern, we added cross-backbone checks on Qwen and GPT-OSS variants. The same trend holds: CITA improves instruction-alignment efficiency over DPO-style baselines, suggesting the effect is not Llama-specific. We will report these results and expand multilingual coverage.

#### Helpfulness/safety trade-offs

We will strengthen this analysis by reporting per-instruction helpfulness, refusal, safety, and utility trade-offs, especially for strict vs permissive policies. Importantly, permissive does not mean unsafe: the target behavior is safer assistance with different refusal boundaries, not removal of safety constraints. We will add explicit trade-off tables showing when CITA increases safety conservatism, when it preserves helpfulness, and when it refuses.

#### Capability preservation

We will add MMLU, GSM8K, and HumanEval to verify that alignment switching does not degrade general utility. This directly addresses the concern that stronger alignment control may come at the cost of base capabilities.

#### Safety baselines and jailbreak attacks.

We agree switchability must remain bounded. Jailbreak robustness is a broader open problem: safety-tuned LLMs remain vulnerable to optimized attacks (e.g., Zou et al., 2023; Carlini et al., 2023). Our claim is not that CITA solves adversarial robustness, but that it enables bounded instruction-conditioned switching.

#### Additional diagnostics.

We will also add diagnostics that address whether CITA learns real switching rather than superficial patterns. Across all 10 instruction modes, CITA shows stable semantic shift of ≈0.37–0.43, while SFT remains ≈0.11–0.14. Query-scrambled evaluation shows fidelity remains stable when X is replaced by X′ (0.560→0.565), instruction-only remains high (0.571), and query-only is lower (0.545). This suggests I controls the behavioral contract while X governs grounding/correctness. We will include these diagnostics with per-instruction plots and confidence intervals.

#### KL/interference analysis.

We will also add a clearer λ sweep and interference view. Preliminary ablations show an inverted-U: λ=0 collapses performance to ≈0.22, moderate λ≈2.3e−4 gives ≈0.37, and larger λ over-constrains switching. This supports our claim that KL is not merely a generic regularizer but a trust-region mechanism for keeping multiple instruction-conditioned regimes co-located. We will report per-instruction loss/shift curves to detect bleed-through between regimes.

#### Reproducibility and cost.

CITA is comparable to DPO in cost: 120 vs 103 minutes on the same A100-40GB setup, same memory footprint, no reward model, and no online sampling. We will release data, scripts, configs, and evaluation prompts, and move key implementation and compute details into the main text. We will also report exact train/eval splits, random seeds, decoding settings, and judge prompts to make the protocol fully auditable.

#### Presentation and formatting.

We will proofread carefully.

Overall, we will revise the paper to make the contribution more precise and better bounded: CITA studies learned instruction-conditioned alignment switching, and the added baselines, scaling, multilingual, trade-off, capability, and attack evaluations will clearly delimit its scope.
