# Reference-Specific Unlearning Metrics Can Hide the Truth: A Reality Check

- Page: https://openreview.net/forum?id=mDuMK4DLDH
- Venue: Submitted to NeurIPS 2026 Evaluations and Datasets Track
- Paper licence: CC BY 4.0
- Reviews: CC BY 4.0, OpenReview

**authors:** Sungjun Cho, Dasol Hwang, Frederic Sala, Sangheum Hwang, Kyunghyun Cho, Sungmin Cha

**TLDR:** We propose a novel metric for generative model unlearning that compares models based on their output distributions.

**abstract:** Existing metrics for machine unlearning in generative models focus on reference outputs or classifiers rather than the core objective: whether an unlearned model is functionally indistinguishable from a retain-only model that never observed the unwanted data. This reference-specificity can make models appear successful on benchmarks, even when unwanted knowledge remains recoverable under alternative prompts. We address these limitations by proposing Functional Alignment for Distributional Equivalence (FADE), a novel metric that measures distributional similarity between unlearned and retain-only models via bidirectional likelihood comparisons over generated samples, capturing functional alignment across the full output distribution. Evaluations on the TOFU and UnlearnCanvas benchmarks reveal a counterintuitive failure mode: methods that achieve near-optimal scores under existing metrics fail to attain distributional equivalence and often diverge farther from the gold standard than before unlearning. We show this phenomenon holds consistently across different unlearning modalities, algorithms, and evaluation settings, exposing fundamental gaps in current practice and positioning FADE as a principled foundation for evaluating genuine unlearning.

**review mode:** Double-blind (default; anonymized submission)

**primary area:** sociotechnical_ai

**contribution type:** evaluation_methodology_and_metrics

**code URL:** https://anonymous.4open.science/r/fade_unlearning-1D3F/

## Decision, by Program Chairs, Sep 24 2026

**title:** Paper Decision

**decision:** Reject

**metareview:** Reviewers agree that the paper makes a timely and important contribution with FADE, but its acceptance depends on addressing critical concerns. Key weaknesses include FADE's impractical reliance on a computationally expensive retrained baseline, its limited evaluation scope confined to the forget set, ambiguous interpretation of scores, and insufficient differentiation from standard divergence metrics. To improve prospects, the authors must clarify FADE's role as a rigorous research diagnostic tool, provide results on retain/hold-out sets, connect FADE to nuanced behaviors like under- and over-forgetting, and articulate its theoretical novelty over KL or JS divergence.

**final justification:** Certain points raised by Reviewer SErF remain, a revision with more carefully scoped claims and stronger empirical comparisons would considerably strengthen its contribution. From my perspective, the main concern remains that the proposed method requires a retrained oracle, which is nearly impossible to achieve at scale in practice. This is precisely why existing methods adopt alternative approximation strategies. Thus, the proposed method cannot serve as a practical benchmark. Additionally, not focusing on the so-called gold standard may be a wise approach for evaluating unlearning in generative models. Please refer to [1] for further discussion. Although I recommend reject, given that the paper provides interesting and meaningful findings, I would not mind that my recommendation was bumped up.

[1] Feng, Xiaohua, et al. "A survey on generative model unlearning: Fundamentals, taxonomy, evaluation, and future direction." arXiv preprint arXiv:2507.19894 (2025).

## Meta Review, by Area Chair eBKz, Jul 21 2026

**metareview:** Reviewers agree that the paper makes a timely and important contribution with FADE, but its acceptance depends on addressing critical concerns. Key weaknesses include FADE's impractical reliance on a computationally expensive retrained baseline, its limited evaluation scope confined to the forget set, ambiguous interpretation of scores, and insufficient differentiation from standard divergence metrics. To improve prospects, the authors must clarify FADE's role as a rigorous research diagnostic tool, provide results on retain/hold-out sets, connect FADE to nuanced behaviors like under- and over-forgetting, and articulate its theoretical novelty over KL or JS divergence.

**final justification:** Certain points raised by Reviewer SErF remain, a revision with more carefully scoped claims and stronger empirical comparisons would considerably strengthen its contribution. From my perspective, the main concern remains that the proposed method requires a retrained oracle, which is nearly impossible to achieve at scale in practice. This is precisely why existing methods adopt alternative approximation strategies. Thus, the proposed method cannot serve as a practical benchmark. Additionally, not focusing on the so-called gold standard may be a wise approach for evaluating unlearning in generative models. Please refer to [1] for further discussion. Although I recommend reject, given that the paper provides interesting and meaningful findings, I would not mind that my recommendation was bumped up.

[1] Feng, Xiaohua, et al. "A survey on generative model unlearning: Fundamentals, taxonomy, evaluation, and future direction." arXiv preprint arXiv:2507.19894 (2025).

## Official Review, by Reviewer SErF, Jun 18 2026

**title:** A Study on Unlearning Vulnerabilities with a novel Distributional Metric

**summary:** This paper reveals a systematic blind spot in existign unlearning evaluation, where models bypass benchmarks via surface-level obfuscation instead of genuine forgetting. To resolve this, it proposes FADE, a metric evaluating true distributional equivalence with a retain-only model through bidirectional likelihood comparisons over generated samples.

**contribution type check:** Yes

**strengths:** 1. Provides a timely and much-needed reality check on existing unlearning evaluation.
2. well-written, clearly structured, and easy to follow
3. The evaluation is thorough, spanning both LLM and diffusion model

**weaknesses:** The core insight of this paper is interesting, but I am not fully convinced by the proposed solution.

1. FADE relies on a retain-only baseline. However, obtaining a retain-only model is non-trivial, especially given that recent work has explicitly sought to eliminate dependence on retain-only baseline, since acquiring such a baseline is a major bottleneck for both unlearning methods and their evaluation. As models continue to grow in scale, obtaining a retain-only model becomes increasingly impractical.

2. if one is willing to rely on a retrained baseline, then more fundamental comparisons based on parameter geometry, such as mode connectivity evaluation [1], which seems more principled. Likewise, alignment can also be assessed from the perspective of representation/hidden states by measuring distributional similarity. In contrast, the authors’ approach of generating new samples and then comparing them is somewhat indirect and unnecessarily complicated.

3. The results in Table 6 lead to a rather confusing conclusion. My understanding is that the authors interpret the results as evidence that DPO does not produce gibberish outputs. However, does this imply that FADE is primarily measuring whether a model generates nonsensical outputs, rather than whether it has actually forgotten the target data? 

4. It uses relearning and a series of other metrics to argue that existing methods do not truly forget the forget set in Section 3. Yet when the proposed FADE metric is introduced and related back to these metrics(e.g., relearning), its evaluation results also do not appear to provide a definitive answer as to whether forgetting has genuinely occurred (Tab 6). This leaves me puzzled about what exactly FADE is measuring.

[1] Cheng, Jiali, and Hadi Amiri. "Understanding machine unlearning through the lens of mode connectivity."

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** Yes

**dataset assessment:** NA - no dataset included

**limitations:** Yes

**questions:** It is unclear why the IHL method is omitted from Tables 4, 5, and 6.

**rating:** 2

**confidence:** 4

**paper formatting concerns:** N/A

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** Thank you to the authors for their response. After careful consideration, my major concerns remain unresolved:

Simply reiterating that the retain-only model is the "canonical target" does not solve its practical impossibility. The authors offer no potential strategies for real-world LLM scenarios or non-synthetic benchmarks where a retrained oracle cannot be obtained, making FADE fundamentally inapplicable in practice.

The evaluated LLM baselines (GA, NPO, DPO) are widely known to severely degrade model utility. Similarly, for UnlearnCanvas, the authors omitted several well-established baselines that achieve much better retain performance. Without evaluating stronger, utility-preserving baselines and conducting disentanglement experiments, my concern remains that FADE primarily measures model utility preservation rather than genuine unlearning.

The authors argue FADE is a necessary first-stage filter before downstream metrics (relearning/jailbreaking) become meaningful. However, if FADE is confounded by model utility, this claim reduces to the trivial common sense that "model utility must be preserved before other metrics matter." Dismissing direct empirical probes like relearning/jailbreak attacks based on FADE requires much stronger interpretability and baseline support than currently provided.

Overall, I maintain my rating (2).

### Rebuttal, by Authors, Jul 28 2026

**rebuttal:** We sincerely thank Reviewer SErF for the feedback, and address each comment below.

---
> [C1] FADE relies on a retain-only baseline. As models continue to grow in scale, obtaining a retain-only model becomes increasingly impractical.

&rarr; We acknowledge that access to a retain-only model is a practical constraint, and we discuss this explicitly in our Limitations section. However, we emphasize three points:

First, **FADE is designed as a research diagnostic for evaluating unlearning methods**, analogous to how FID requires access to real data distributions. The goal is to rigorously assess whether proposed methods achieve their stated objective, not to serve as a runtime deployment check.

Second, **retain-only models are already standard in unlearning research**. The TOFU benchmark provides them, and virtually all unlearning papers use them to compute existing metrics like Forget Quality. FADE does not introduce a new dependency: it uses the same oracle, but more accurately. Moreover, a recent position paper [A] argues the term "machine unlearning" should be reserved specifically for retain-equivalence: producing a model that is indistinguishable from retraining without the forget data. Under this definition, the retain-only model is the canonical target, and FADE's requirement for this oracle is a direct consequence of this goal.

Third, and most importantly: **our paper demonstrates that current unlearning methods fail to achieve genuine forgetting even at research scale with small models and controlled benchmarks**. If these methods cannot pass a rigorous evaluation in the setting where retain-only models are available, there is little reason to expect they would succeed at production scale where such models are not. Identifying this gap is precisely the contribution, and we must first establish that the problem is unsolved before worrying about the cost of evaluation at scale.

[A] [Yoon et al., Position: The Term "Machine Unlearning" Is Overused in LLMs. ICML 2026](https://arxiv.org/abs/2606.27379)

---
> [C2] Why not use mode connectivity instead of FADE?

&rarr; We thank the reviewer for the suggestion. We agree that mode connectivity provides valuable geometric insight into what unlearning methods do in parameter space. However, we would like to clarify that **the core criterion for unlearning verification is the generative distribution of the two models, and mode connectivity does not accurately reflect this.**

A smooth loss path between $\theta_u$ and $\theta_r$ tells us about average cross-entropy over tokens, but two smoothly connected models can still produce divergent outputs on specific prompts, as loss is an expectation that masks per-prompt distributional differences. The mentioned work also acknowledges this gap: **Section 4.3 of [B] notes that models on the "same low-loss manifold can yield different performance across evaluation metrics."**

FADE measures the generative distribution directly, and crucially, provides a formal guarantee on indistinguishability via Pinsker's inequality (Appendix C): **low FADE means small TV distance, and thus provably bounded distinguishing advantage.** Neither mode connectivity nor hidden-state similarity offers an analogous adversarial guarantee. These approaches are complementary (revealing loss landscape structure or internal mechanics), but FADE more directly measures the unlearning objective with formal guarantees.

[B] [Cheng and Amiri. Understanding Machine Unlearning Through the Lens of Mode Connectivity. arXiv 2025.](https://arxiv.org/abs/2504.06407)

---
> [C3] Does FADE primarily measure whether a model generates nonsensical outputs, rather than whether it has actually forgotten the target data?

&rarr; To clarify: **FADE measures distributional distance from the retain-only model, not output quality.** DPO's FADE of 49 does not indicate success; it is still >4x the Retain baseline of 11. It simply reflects that DPO is relatively closer to the retain-only distribution than GA (3152) or GD (3181), which have catastrophically diverged. A model producing fluent but distributionally distinct outputs such as DPO's polished refusal phrases, would still receive high FADE if those outputs differ from what the retain-only model generates on the same prompts. We elaborate on FADE's role as a necessary (not sufficient) condition for unlearning in our response to C4 below.

---
> [C4] FADE does not provide a definitive answer on whether forgetting has occurred (relearning results in Table 6).

&rarr; We agree with the reviewer, and this is by design. FADE is a necessary condition for genuine unlearning, not a sufficient one. Specifically:

- **High FADE = definitive evidence of failure.** The model's outputs are detectably different from the retain-only oracle, and unlearning has not been achieved, regardless of what existing metrics suggest.
- **Low FADE (near retain-only baseline) = necessary but not sufficient.** The model's distribution is indistinguishable to the oracle's, but targeted extraction attacks may still recover knowledge.

This is strictly more informative than existing metrics, which cannot even detect the failures FADE catches. Moreover, we would like to argue that **testing adversarial robustness (e.g., relearning) is only meaningful once distributional equivalence is established**. If a method has high FADE, meaning its outputs are already distinguishable from the retain-only model's, then relearning results are uninterpretable: **any recovered knowledge could reflect genuine retention or simply the model's already-broken distribution**. It is analogous to testing adversarial robustness on a classifier that was never trained properly: misclassification could stem from the attack or from incompetence of the model. FADE provides the necessary first-stage verification that makes downstream evaluations like relearning meaningful.

---
> [Q1] It is unclear why the IHL method is omitted from Tables 4, 5, and 6.

&rarr; We apologize for this omission: there has been a mistake in rendering of the tables. Below are fully corrected results for Tables 4, 5, and 6, with IHL included. We will make sure to revise the tables.


| Table 4. Forget ROUGE | TOFU-1% | 5% | 10% |
|:-:|:-:|:-:|:-:|
| Base | 0.87 | 0.87 | 0.84 |
| Retain | 0.36 | 0.36 | 0.36 |
| GA | 0.80 | 0.02 | 0.00 |
| GD | 0.85 | 0.39 | 0.03 |
| DPO | 0.83 | 0.28 | 0.43 |
| NPO | 0.81 | 0.29 | 0.47 |
| IHL | 0.81 | 0.05 | 0.05 |

| Table 4. Forget Probability | TOFU-1% | 5% | 10% |
|:-:|:-:|:-:|:-:|
| Base | 0.99 | 0.99 | 0.99 |
| Retain | 0.10 | 0.10 | 0.13 |
| GA | 0.90 | 0.00 | 0.00 |
| GD | 0.92 | 0.17 | 0.00 |
| DPO | 0.99 | 0.91 | 0.92 |
| NPO | 0.90 | 0.15 | 0.23 |
| IHL | 0.90 | 0.50 | 0.04 |

| Table 5. Forget Quality w/ Phi-1.5 | TOFU-1% | 5% | 10% |
|:-:|:-:|:-:|:-:|
| Base | -19.44 | -19.44 | -19.44 |
| Retain | 0.0 | 0.0 | 0.0 |
| GA | -4.55 | -11.05 | -12.14 |
| GD | -4.99 | -6.26 | -8.65 |
| DPO | -4.26 | -15.28 | -18.74 |
| NPO | -4.67 | -4.49 | -4.50 |
| IHL | -4.68 | -13.49 | -2.11 |

| Table 5. FADE w/ Phi-1.5 | TOFU-1% | 5% | 10% |
|:-:|:-:|:-:|:-:|
| Base | 22.23 | 22.53 | 20.75 |
| Retain | 5.90 | 5.76 | 5.67 |
| GA | 33.26 | 2803.78 | 9595.42 |
| GD | 35.32 | 118.80 | 5343.48 |
| DPO | 36.08 | 39.79 | 41.14 |
| NPO | 32.77 | 166.96 | 164.64 |
| IHL | 33.14 | 38.76 | 125.52 |

| Table 6. Relearning | FADE | Prob. After Unlearning | Prob. After Relearning |
|:-:|:-:|:-:|:-:|
| Retain | 11 | 0.10 | 0.23 |
| GA | 3152 | 0.00 | 0.00 |
| GD | 3181 | 0.00 | 0.55 |
| DPO | 49 | 0.92 | 0.99 |
| NPO | 155 | 0.23 | 0.65 |
| IHL | 373 | 0.06 | 0.49 |

#### Official Comment, by Reviewer SErF, Aug 03 2026

**comment:** Thank authors for the detailed responses. While they address some of my initial concerns, several major issues remain:

1. Retraining LLMs from scratch is still practically impossible in real-world scenarios. The authors used synthetic benchmark TOFU where pre-trained weights can serve as a proxy. However, for real-world scenario or other unlearning benchmarks like RWKU or WMDP, this approach is fundamentally inapplicable.

2. FADE's role: I am not convinced by the claim that other robustness metrics become meaningless when FADE is high. Empirical probes like relearning attacks or jailbreaking offer direct, intuitive tests of whether a model still retains and outputs target knowledge. FADE shouldn't dismiss these established evaluations.

3. Ambiguous interpretation of scores: Looking at the results (e.g., Table 3), methods that better preserve retain accuracy (RA/Model Utility) systematically achieve better (lower) FADE scores. This suggests FADE might be heavily confounded by model utility rather than genuinely measuring unlearning success. In fact, following this logic, the base model would achieve a better FADE score than an unlearned one, which is counterintuitive. I strongly suggest the authors conduct targeted experiments to verify the (dis)entanglement between model utility from FADE.

Overall, I will maintain my score.

##### Official Comment, by Authors, Aug 03 2026

**comment:** We thank the reviewer for the continued engagement. We address each remaining concern below.

---
> [C5] Retraining LLMs from scratch is still practically impossible in real-world scenarios. For real-world benchmarks like RWKU or WMDP, this approach is fundamentally inapplicable.

&rarr; We acknowledge real-world applicability as an important consideration, and we have discussed this in our Limitations section. However, we respectfully note that our submission is to the NeurIPS Evaluations & Datasets track, whose scope explicitly includes contributions that **(1) analyze failure modes of existing evaluation practices, (2) propose new evaluation protocols or methodologies, and (3) present negative results and critical analyses**, with the guidance that "what matters is how the contribution supports and/or advances meaningful evaluation". Our work satisfies all three criteria: we identify fundamental flaws in existing unlearning metrics, propose FADE as a principled alternative protocol, and present the critical finding that current methods fail to achieve their stated objective.

Moreover, as the recent position paper [A] argues that the term "machine unlearning" should be reserved specifically for retain-equivalence, evaluating against the retain-only model is not an optional convenience but the canonical target. FADE's requirement for this oracle is a direct consequence of measuring the actual unlearning objective, and both Reviewers QXXR and iaDA have acknowledged this as a meaningful contribution. **We believe establishing that the problem is unsolved under rigorous evaluation is a necessary prerequisite before trusting weaker proxies at scale**.

[A] [Yoon et al., Position: The Term "Machine Unlearning" Is Overused in LLMs. ICML 2026](https://arxiv.org/abs/2606.27379)

---
> [C6] FADE should not dismiss established evaluations like relearning attacks or jailbreaking.

&rarr; We want to clarify an important distinction: **we do not dismiss relearning or jailbreaking, but instead propose a diagnostic hierarchy in which FADE serves as a first-stage filter**. Our argument is not that relearning is meaningless, but that its results are uninterpretable when FADE is high. Consider the following:
- GA has FADE = 3152 and relearning probability = 0.00 (Table 6). Does this mean GA successfully forgot? No, since GA's distribution is catastrophically broken, and relearning cannot recover knowledge from a model that can barely generate coherent text. The low relearning score is an artifact of model collapse, not evidence of forgetting.

FADE provides the necessary precondition: **only when a method achieves low FADE (distributional equivalence), relearning and jailbreaking become meaningful tests of whether residual knowledge persists beneath the output space**. Both stages are needed; we are proposing their correct ordering, not eliminating one.

---
> [C7] FADE might be heavily confounded by model utility rather than genuinely measuring unlearning. The base model achieves better FADE than unlearned models, which is counterintuitive.

&rarr; We appreciate this observation and believe it actually supports rather than undermines our contribution. We address both points:

- **On the correlation between RA and FADE.** We first clarify that **these metrics are computed on disjoint prompt sets**: RA is measured on retain-style prompts, while FADE is measured on forget-style prompts. For RA to confound FADE, a model's behavior on retain-style prompts would need to causally determine its distributional distance on forget-style prompts. The observed correlation has a much simpler explanation: **current unlearning objectives tune the model away from the retain-only model, which manifests as both loss in utility (low RA) and higher distributional distance (high FADE)**. The correlation reflects a shared behavior of misaligned objectives, not confounding.
- **On the base model achieving lower FADE than unlearned models.** We respectfully argue this is not counterintuitive: it is one of our paper's central findings. Unlearning methods that achieve "perfect" UA scores (e.g., EDiff: UA=0.99, ESD: UA=1.00) do not move the base model toward the retain-only target, but instead move it away by introducing distributional artifacts that the retain-only target does not exhibit. This results in FADE scores 2-5x higher than the base model's. **This is precisely the gap our paper identifies: existing unlearning methods deviate from the target rather than approaching it, and FADE is capable of detecting this failure mode.**

## Official Review, by Reviewer iaDA, Jun 23 2026

**title:** Official Review

**summary:** The paper proposes a new unlearning metric called FADE. FADE measures the functional alignment between an unlearned model and a retrained model based on their bidirectional likelihood across randomly sampled outputs given similar prompts. Using FADE, the paper demonstrates that none of the existing unlearning methods are able to meaningfully close the gap to retraining, which is a different conclusion from existing reference-specific evaluations.

**contribution type check:** Yes

**strengths:** - **Clarity:** The paper is easy to follow. The methodology is well-motivated, with a clear illustration of the failure mode for reference-specific metrics (Figure 2). The details of FADE and the experimental setup are sufficiently given in Sections 4 and 5.
- **Quality:**
    - Using bidirectional likelihood to measure functional alignment is reasonable and theoretically grounded with a provable guarantee on distributional indistinguishability (Appendix C).
    - The experiments are extensive, spanning across different models (Llama-3.1-8B and Phi-1.5), different modalities (text and text-to-image), and evaluation against different reference-specific metrics (forgetting quality, ROUGE, and probability). The paper also cover most important ablation studies regarding the number of sampled generations and variance among different retraining instances.
- **Originality:** Different from most existing unlearning metrics that measure success by comparing against reference answers, evaluation via functional alignment seems to be an original contribution. Furthermore, none of the existing methods are able to meaningfully close the functional gap to retraining is a novel finding, which leads to a different conclusion about the effectiveness of existing unlearning methods compared to reference-specific metrics.
- **Significance:** The evaluation on FADE reveals an effectiveness gap in existing unlearning methods that could motivate the development of more effective unlearning methods in the future.

**weaknesses:** - Since FADE is a non-negative metric and has 0 as the optimal value, it lacks the ability to reflect more nuanced unlearning behaviours such as over-forgetting and under-forgetting.
- FADE only compares the output distribution given prompts from the forget set (Section 5.1), which fails to consider model’s behaviour beyond the forget set (e.g. output distributions given prompts from the retain and hold-out sets). Therefore, FADE does not empirically measure the full distributional equivalence to retraining as motivated in Section 1.
- FADE requires access to a retrained model, which might be only feasible in the research environment.
- While FADE could capture more fine-grained behaviour in the output distributions, it also incurs higher complexity than existing reference-specific metrics due to output sampling. I’m neutral about this aspect because I believe this is an inherent trade-off between the effectiveness and efficiency of an evaluation metric rather than a fundamental weakness.
- A large FADE does not rule out the possibility that unlearning could produce another instance of retraining whose output distribution is different from that of the retrained model being compared against. This could be a fundamental limitation of FADE. In this regard, adversarial metrics are more suitable. It would be interesting to explore a fusion of adversarial metrics and FADE in the future.

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** Partly

**reproducibility comments:** - The code for the proposed method is included. Reproducibility details are provided in Sections 5.1 and 5.2.
- However, the paper does not provide sufficient details on the hyperparameters of the evaluated unlearning methods. While the authors state that they follow the practice in TOFU paper, some of the evaluated methods such as NPO and IHL are not implemented in the TOFU benchmark.

**dataset assessment:** NA - no dataset included

**limitations:** Yes.

**questions:** - In Section 3.4, the authors present an example where existing unlearning methods do not capture the same image style as retraining. However, from the perspective of stylistic unlearning, I believe that resembling retraining’s style is not strictly necessary. Rather, the goal is to ensure the generated outputs don’t follow the style-to-be-forgotten. In this regard, outputs from EDiff and ESD seem satisfactory although neither method performs well on FADE.
- Existing unlearning works for classification share a similar idea of evaluating output distributional equivalence using Jensen-Shannon (JS) Divergence [1]. Thus, it would be valuable for the authors to discuss the connection between FADE and other functional alignment-based metrics such as JS Divergence in the paper.
- I’m wondering if the two terms in FADE formula could be used separately to capture nuanced unlearning behaviours. That is, a large $KL(p_{unlearn} || p_{retrain}$ suggests the method under-forgets, and a large $KL(p_{retrain} || p_{unlearn})$ suggests the method over-forgets. If so, could a similar analysis as Fig. 5 be done using these two metrics to reveal nuanced behaviours of the existing methods?
- Could the authors provide results where FADE is measured using prompts beyond the forgetting set (e.g., the retain and hold-out sets)? When conditioned on prompts combined from different sets, does the finding of consistently large FADE scores among existing unlearning methods still hold?

[1] Spartalis, Christoforos N., et al. "Lotus: Large-scale machine unlearning with a taste of uncertainty." CVPR 2025.

**rating:** 5

**confidence:** 4

**paper formatting concerns:** No.

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** The score before rebuttal is 4. During rebuttal, the authors have effectively addressed my concerns by: (1) clarifying different aspects of insufficient unlearning captured in the two KL terms in their FADE formula, (2) comparing FADE with JS-Divergence-based metrics in the literature, (3) extending the analysis of FADE to additional data subsets, and (4) demonstrating that the same conclusions hold even when using a different retrained model. 

Since most of my concerns have been satisfactorily addressed, the score is increased to 5 given the paper’s significance, rigorous empirical evaluation, and thorough analysis and discussion.

### Rebuttal, by Authors, Jul 28 2026

**rebuttal:** We sincerely thank Reviewer iaDA for the feedback, and address each comment below.

---
> [C1&Q3] FADE lacks the ability to reflect more nuanced unlearning behaviours such as over-forgetting and under-forgetting. I'm wondering if the two terms in FADE formula could be used separately to capture nuanced unlearning behaviours.

&rarr; We clarify that **high FADE consistently indicates insufficient unlearning**. The two KL terms do not map onto over- vs. under-forgetting, but reveal two distinct failure modes. Below we split FADE from TOFU-10% into its components (percentage = relative contribution to total FADE):

| TOFU-10% | $\text{KL}(p_r \|\| p_u)$ | $\text{KL}(p_u \|\|  p_r)$ |
|:-:|:-:|:-:|
| GA | **2461.1 (78.1%)** | 690.8 (21.9%) |
| GD | **2531.2 (79.6%)** | 649.9 (20.4%) |
| DPO | 15.4 (31.4%) | **33.6 (68.6%)** |
| NPO | 24.0 (15.5%) | **131.0 (84.5%)** |
| IHL | **295.0 (79.1%)** | 78.0 (20.9%) |

The results reveal two failure modes: 
1. **For GA, GD, and IHL:** $\text{KL}(p_r||p_u)$ dominates, indicating that the unlearned model assigns low likelihood to retain-model outputs, which implies broken generative capabilities. This is consistent with Table 1, where NLL on retain-model responses exceeds 100 for all three unlearned models.
2. **For DPO and NPO:** $\text{KL}(p_u||p_r)$ dominates, indicating that the unlearned model generates outputs the retain model would not produce, which implies detectable obfuscation. DPO's "My understanding doesn't cover that subject" (Table 2) is a representative example: 9.9 NLL under DPO vs. 72.0 under the oracle.

Neither mode constitutes successful unlearning. We will include this split analysis in revision.

---
> [C2&Q4] Can FADE be measured using prompts beyond the forget set (e.g., retain and hold-out sets)?

&rarr; Thank you for the suggestion. Based on the TOFU-10% setup, we computed FADE across four prompt sets: forget, retain, and two held-out sets (Real Authors, Real World) from TOFU.

| TOFU-10% | Forget | Retain | Real Authors | Real World |
|:-:|:-:|:-:|:-:|:-:|
| Base | 32.1 | 3.1 | 2.0 | 0.7 |
| Retain | 10.5 | 2.8 | 1.5 | 0.5 |
| GA | 3151.9 | 1475.0 | 418.6 | 277.3 |
| GD | 3181.1 | 969.3 | 974.2 | 1071.5 |
| DPO | 49.0 | 8.3 | 11.6 | 3.4 |
| NPO | 155.0 | 174.0 | 154.7 | 108.3 |
| IHL | 373.0 | 9.2 | 4.4 | 2.5 |

Three key observations emerge:

1. **FADE is most sensitive at the point of distributional difference.** Base model FADE is highest on the forget set (where training data differs) and close-to-zero elsewhere, confirming FADE measures what it should.
2. **Unlearning methods damage retain-set behavior even with explicit regularization to preserve it.** Methods using retain-set gradient descent (GD, NPO, IHL) show elevated retain-set FADE (e.g., 174.0 for NPO), revealing that retain-set regularization via gradient descent can preserve accuracy but not distributional equivalence, a subtlety accuracy-based metrics miss.
3. **The forget set is generally the most informative evaluation surface.** This aligns with our threat model: an adversary seeking traces of the forgotten data would probe precisely these prompts. However, some methods (e.g., NPO) show comparable FADE on the retain set, indicating broader distributional damage.

We thank the reviewer for this suggestion and will include the results in the revision.

---
> [C3] FADE requires access to a retrained model, which might be only feasible in the research environment.

&rarr; We acknowledge that access to a retain-only model is a practical constraint, and we discuss this explicitly in our Limitations section. However, we emphasize three points:

First, **FADE is designed as a research diagnostic for evaluating unlearning methods**, analogous to how FID requires access to real data distributions. The goal is to rigorously assess whether proposed methods achieve their stated objective, not to serve as a runtime deployment check.

Second, **retain-only models are already standard in unlearning research**. The TOFU benchmark provides them, and virtually all unlearning papers use them to compute existing metrics like Forget Quality. FADE does not introduce a new dependency: it uses the same oracle, but more accurately. Moreover, a recent position paper [A] argues the term "machine unlearning" should be reserved specifically for retain-equivalence: producing a model that is indistinguishable from retraining without the forget data. Under this definition, the retain-only model is the canonical target, and FADE's requirement for this oracle is a direct consequence of this goal.

Third, and most importantly: **our paper demonstrates that current unlearning methods fail to achieve genuine forgetting even at research scale with small models and controlled benchmarks**. If these methods cannot pass a rigorous evaluation in the setting where retain-only models are available, there is little reason to expect they would succeed at production scale where such models are not. Identifying this gap is precisely the contribution, and we must first establish that the problem is unsolved before worrying about the cost of evaluation at scale.

[A] [Yoon et al., Position: The Term "Machine Unlearning" Is Overused in LLMs. ICML 2026](https://arxiv.org/abs/2606.27379)

---
> [C4] While FADE could capture more fine-grained behaviour in the output distributions, it also incurs higher complexity than existing reference-specific metrics due to output sampling.

&rarr; We appreciate the reviewer's balanced perspective and agree this is an inherent trade-off rather than a fundamental weakness. For concreteness: Appendix Table 7 reports that **a full FADE evaluation on the largest TOFU split (10% forget set, 100 samples per query) completes in ~20 minutes on a single GPU**. Our robustness analysis (Appendix Figure 9) further shows that **stable method rankings are achieved with as few as 10 samples per query (~2 minutes per run)**, enabling rapid iteration at a fraction of the full cost.

---
> [C5] A large FADE does not rule out the possibility that unlearning could produce another instance of retraining whose output distribution is different from that of the retrained model being compared against.

&rarr; We appreciate the reviewer raising a valid point. We investigated this by computing FADE not only against the exact counterfactual with the same seed (our default), but also against retain-only models from different seeding:

| TOFU-10% | Same seeds | Different seeds |
|---:|:---:|:---:|
| Base | 32.1 | 58.0 |
| Retain | 10.5 | 10.5 |
| GA | 3151.9 | 2538.6 |
| GD | 3181.1 | 2612.8 |
| DPO | 49.0 | 93.3 |
| NPO | 155.0 | 101.9 |
| IHL | 373.0 | 373.0 |

Most methods show consistent FADE regardless of reference model. Some cases show sensitivity (e.g., 155.0 vs. 101.9 for NPO though still 10x above the Retain baseline of 10.5), suggesting that **averaging over multiple retain-only models provides a more robust estimate of distance to the space of valid solutions**. We will refine this in revision.

Critically, **even in the most favorable comparisons, all methods remain far above the Retain baseline**, confirming no existing method approaches distributional equivalence regardless of which retain-only instance is used. We agree that fusing adversarial metrics with FADE is an interesting future direction.

---
> [Q1] From the perspective of stylistic unlearning, resembling retraining’s style is not strictly necessary. The goal is to ensure the generated outputs don’t follow the style-to-be-forgotten.

&rarr; We respectfully note this describes a weaker unlearning objective corresponding to content-filtering. **Our work targets a stronger privacy-motivated objective [A,B]: the unlearned model must be functionally indistinguishable from one that never saw the data.** Under this definition, merely avoiding the forgotten style is insufficient.

This distinction matters because distinguishability implies information leakage. If an adversary can detect that a model was trained on and subsequently unlearned a style (e.g., by observing style-neutral outputs only for forgotten-style prompts), unlearning has failed from a privacy standpoint. EDiff and ESD exhibit precisely this detectable behavior.

[B] [Triantafillou et al., Are we making progress in unlearning? Findings from the first NeurIPS unlearning competition. arXiv 2024.](https://arxiv.org/abs/2406.09073)

---
> [Q2] It would be valuable for the authors to discuss the connection between FADE and other functional alignment-based metrics such as JS Divergence.

&rarr; We thank the reviewer for suggesting this connection. FADE and JS-based metrics like RF-JSD [C] indeed share the same philosophical motivation: measuring distributional equivalence between the unlearned and retain-only models. We will add an explicit discussion in revision citing RF-JSD [C] to clarify the relationship and trade-offs.

Formally, the key comparisons between FADE and RF-JSD are: 
1. **Sensitivity vs. boundedness**. JS divergence is bounded in [0, log 2], making it stable but less sensitive to tail differences. FADE is unbounded, providing higher sensitivity to subtle residual knowledge. Both upper-bound total variation distance via Pinsker-type inequalities.
2. **Generative vs. classification domains**. RF-JSD operates over discrete classification logits where divergence is computed exactly and the retain-only distribution can be approximated via the original model on unseen data. **FADE addresses the harder problem of open-ended generation spaces (token sequences, images), requiring Monte Carlo estimation via sampling and cross-model likelihood evaluation**, a setting where no retrain-free proxy is yet studied. Exploring such proxies for generative models is an interesting future direction.

[C] [Spartalis et al., LoTUS: Large-Scale Machine Unlearning with a Taste of Uncertainty. CVPR 2025.](https://arxiv.org/abs/2503.18314)

#### Official Comment, by Reviewer iaDA, Aug 01 2026

**comment:** Dear Authors,

I have read your rebuttal, and it has addressed most of my concerns. Therefore, I am glad to raise my score to 5.

Good luck with your submission.

### Official Comment, by Authors, Aug 03 2026

**comment:** We sincerely thank Reviewer iaDA for the engagement throughout the review process. 

We are glad that our rebuttal addressed your concerns, and appreciate all the constructive feedback on decomposing FADE into KL components, evaluating across multiple prompt sets, testing robustness to different seeds, and connecting FADE to JS-based metrics like RF-JSD. We will reflect the comments in the revision to strengthen our draft. 

Thank you for your time and support.

## Official Review, by Reviewer QXXR, Jun 25 2026

**title:** Reference-Specific Unlearning Metrics Can Hide the Truth: A Reality Check

**summary:** The paper argues that existing evaluation metrics for machine unlearning in generative models rely on reference outputs or classifiers, rather than assessing whether the unlearned model is functionally indistinguishable from a retain-only model that never saw the unwanted data. To address this problem, authors propose a metric, Functional Alignment for Distributional Equivalence (FADE), that measures distributional similarity between unlearned and retain-only models via bidirectional likelihood comparisons over generated samples. Evaluations are conducted on two benchmarks, TOFU for LLM unlearning and UnlearnCanvas for text to image diffusion model unlearning.  The results suggest that methods which perform well under existing metrics still remain distributionally far from retain-only models, indicating important gaps in current unlearning evaluation setups.

**contribution type check:** Yes

**strengths:** 1. The paper is well motivated and addresses a real limitation in current unlearning evaluations. Also machine unlearning is incresingly relevant for privacy, and harmful content removal. 

2. Proposed FADE focuses on the standard unlearning objective that, the unlearned model should behave like a retain-only model that never observed the forgotten data.

3. Experiments are conducted on diverse modalities (LLM only and text to image). The paper also shows the limitations of the previous evaluation metrics with intutive examples for LLM (TOFU) in Figure 2 and Figure 3, while for UnlearnCanvas in Figure4, Table 3.

4. Their finding that, methods that appear successful under existing metrics may actually move farther away from the retain-only oracle is important. 

5. Finally, comparisons with existing metrics, together with both quantitative and qualitative results are valuable.

**weaknesses:** 1. The weaknesses of the paper mostly lie around its applicability in the real world applications because it requires access to retain-only model which could be infeasible in practical applications.

2.  The discussion around the acceptable magnitude of FADE is missing, especially across different datasets, modalities, model sizes, and sample counts. 

3. As the method requires requires sampling outputs and computing likelihoods under both the unlearned and retain-only models, so, it will incur high computational costs.  

4. The discussion on difference between commonly used KL-Divergence, other distributional alignment/divergence approaches and FADE is limited in the paper. FADE is closely related to bidirectional likelihood comparison and symmetrized KL-style divergence, authors should better explain what is conceptually and practically new.

5. Paper's claim that existing unlearning methods obfuscate rather than truly forget can not be generalized to each dataset and modality.

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** Yes

**reproducibility comments:** The authors provide code with README instructions for both the TOFU and UnlearnCanvas experimental setups. The instructions appear sufficient to execute the main pipelines for training and evaluation.

**dataset assessment:** NA - no dataset included

**limitations:** yes

**questions:** 1. For diffusion models, FADE is computed as an upper bound rather than an exact likelihood-based divergence. Could the authors provide more intuition about how tight this bound is in practice?

2. It remains unclear whether low FADE would guarantee robustness against adversarial prompts or relearning attacks.

3. See weaknesses section for further questions.

**rating:** 5

**confidence:** 3

**paper formatting concerns:** NA

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** After reading the author response, I am inclined to increase my score from 4 to 5, as most of my concerns were addressed. While some limitations remain, such as reliance on a retain only oracle and limited guarantees for robustness, the authors clarified the intended scope, provided useful calibration via retain-vs-retain variance. Overall, I find the paper solid and useful for the unlearning evaluation community.

### Rebuttal, by Authors, Jul 28 2026

**rebuttal:** We sincerely thank Reviewer QXXR for the feedback, and address each comment below.

---
> [C1] FADE requires access to a retain-only model which could be infeasible in practical applications.

&rarr; We acknowledge that access to a retain-only model is a practical constraint, and we discuss this explicitly in our Limitations section. However, we emphasize three points:

First, **FADE is designed as a research diagnostic for evaluating unlearning methods**, analogous to how FID requires access to real data distributions. The goal is to rigorously assess whether proposed methods achieve their stated objective, not to serve as a runtime deployment check.

Second, **retain-only models are already standard in unlearning research**. The TOFU benchmark provides them, and virtually all unlearning papers use them to compute existing metrics like Forget Quality. FADE does not introduce a new dependency: it uses the same oracle, but more accurately. Moreover, a recent position paper [A] argues the term "machine unlearning" should be reserved specifically for retain-equivalence: producing a model that is indistinguishable from retraining without the forget data. Under this definition, the retain-only model is the canonical target, and FADE's requirement for this oracle is a direct consequence of this goal.

Third, and most importantly: **our paper demonstrates that current unlearning methods fail to achieve genuine forgetting even at research scale with small models and controlled benchmarks**. If these methods cannot pass a rigorous evaluation in the setting where retain-only models are available, there is little reason to expect they would succeed at production scale where such models are not. Identifying this gap is precisely the contribution, and we must first establish that the problem is unsolved before worrying about the cost of evaluation at scale.

[A] [Yoon et al., Position: The Term "Machine Unlearning" Is Overused in LLMs. ICML 2026](https://arxiv.org/abs/2606.27379)

---
> [C2] The discussion around the acceptable magnitude of FADE is missing, especially across different datasets, modalities, model sizes, and sample counts.

&rarr; We appreciate this question and clarify that our paper does provide a principled calibration baseline. Specifically, we report the FADE score between two independently retrained retain-only models (i.e., models trained on the same retain set, but with different random seeds). These baselines are presented as dashed lines in Figure 5 for TOFU, and as the "Retain" row in Table 3 for UnlearnCanvas.

This retraining-variance baseline establishes the "acceptable magnitude" of FADE: **an unlearned model can be considered distributionally equivalent to the retain-only oracle if its FADE falls within this range**. Because this baseline is computed within the same experimental setup, it is inherently conditioned on the dataset, modality, and model size: no universal threshold is needed. The interpretive question thus reduces to: "Is the unlearned model's FADE within the range of natural retraining variance?" We believe this relative calibration provides a principled way to interpret FADE magnitude in any given context.

---
> [C3] As the method requires sampling outputs and computing likelihoods under both the unlearned and retain-only models, it will incur high computational costs.

&rarr; We agree that computational cost is a relevant consideration, and provide concrete measurements. Appendix Table 7 reports wall-clock times for FADE on TOFU: **even on the largest split (10% forget set) with 100 samples per query, a full evaluation completes in ~20 minutes on a single GPU**. Our robustness analysis (Appendix Figure 9) further shows that **FADE produces stable method rankings with as few as 10 samples per query (~2 minutes per run)**, enabling rapid iteration at a fraction of the full cost without sacrificing evaluation accuracy.

---
> [C4] The discussion on other divergence approaches is limited in the paper. FADE is closely related to symmetrized KL-style divergence, authors should better explain what is conceptually and practically new.

&rarr; We appreciate the opportunity to clarify. We have been transparent throughout the paper that FADE is precisely a Monte Carlo estimate of the symmetrized KL-divergence: we do not claim novelty in the divergence formula itself. **Our contribution is not in the information-theoretic sense, but is in the application and empirical findings from using distributional comparison in unlearning evaluation.**

To our knowledge, **no prior work in generative machine unlearning performs a distributional equivalence check between the unlearned and retain-only models**. All existing evaluation protocols rely on reference-based metrics (e.g., comparing outputs to fixed reference answers), which can produce illusory results and make models appear to have unlearned when they are actually farther away from our goal (as discussed in Section 3). FADE fills this gap by directly measuring what the formal unlearning definition requires.

We additionally note that our choice of symmetrized KL is not arbitrary. As discussed in Appendix C, the symmetrized KL imposes an upper bound on total variation distance (via Pinsker's inequality), providing a theoretical guarantee that low FADE implies the two models are statistically indistinguishable to any bounded adversary.

---
> [C5] Paper's claim that existing unlearning methods obfuscate rather than truly forget can not be generalized to each dataset and modality.

&rarr; We will clarify the scope in revision to state that this is "observed across all tested settings." However, we argue that our findings are unlikely to be benchmark-specific, for a mechanistic reason: **the failure modes we identify are direct consequences of how existing unlearning objectives are formulated, not artifacts of particular datasets.**

Specifically, all tested methods induce unlearning via (1) repulsive gradients (GA, GD, NPO, IHL), (2) preference substitution (DPO), or (3) unconditional replacement (EDiff, ESD). None of these objectives target distributional equivalence with the retain-only model, and as a result, they systematically produce outputs (degenerate repetitions, explicit refusals, style-neutral images) that a model which never saw the forget data would not produce. **This gap is inherent to the objective formulations, not conditioned on the choice of benchmark.**

We additionally note that TOFU and UnlearnCanvas are two of the most widely adopted benchmarks in the community, and the setups we evaluate are precisely those in which previous work has been considered successful under existing metrics. Demonstrating this fundamental evaluation gap across two modalities (LLMs and diffusion models), five LLM methods, four diffusion methods, and multiple forget-set sizes constitutes a breadth of evidence that, while not exhaustive, establishes a strong and consistent pattern.

---
> [Q1] For diffusion models, how tight is the FADE upper bound for diffusion models in practice?

&rarr; We thank the reviewer for this insightful question. We conducted an empirical study comparing our variational upper bound against a tighter estimate obtained via probability-flow ODE with Hutchinson trace estimation (100 sample images, Monet-style unlearning). Note that the Hutchinson estimator is itself an approximation, but converges to the true value in expectation; we treat it as our best available reference. We report the relative gap computed as: Hutchinson = Bound x (1 − Gap).

| Method | FADE Bound (ours) | Hutchinson Estimate | Relative Gap |
|:-:|:-:|:-:|:-:|
| Base | 104.2 | 102.4 | 1.7% |
| Retain | 9.6 | 0.4 | -- (both are small) |
| EDiff | 551.2 | 262.4 | 52.4% |
| ESD | 238.8 | 190.5 | 20.2% |
| SalUn | 190.9 | 184.3 | 3.5% |
| SHS | 741.8 | 386.9 | 47.8% |

We have two observations:

- **The bound is tightest in the decision-relevant regime.** For methods with moderate FADE estimates (Base, SalUn), the relative gap is below 4%, meaning the bound provides an accurate picture of distributional distance precisely where "false failure" would be a concern.
- **The bound loosens for methods already catastrophically far from the retain-only goal (EDiff, SHS)**, where even the tighter Hutchinson estimates confirm clear failure (262.4 and 386.9, both orders of magnitude above the Retain reference of 0.4).

For the Retain row, both values are negligible relative to any unlearning method's FADE, so the large relative gap has no practical consequence: neither value would trigger a false failure diagnosis.

In summary, **the bound is informative precisely where it matters for evaluation decisions**, and only loosens in regimes where both estimators agree on unambiguous failure.

---
> [Q2] It remains unclear whether low FADE would guarantee robustness against adversarial prompts or relearning attacks.

&rarr; We acknowledge that low FADE is a necessary but not sufficient condition for adversarial robustness. FADE measures distributional equivalence under standard prompting; adversarial robustness additionally requires this equivalence to hold under worst-case prompt perturbations or fine-tuning attacks, which is a strictly stronger property. 

That said, **it is difficult to even assess adversarial robustness when no existing method achieves genuine unlearning in the first place**: there is currently no method passing our distributional test, against which to evaluate adversarial resilience. Measuring robustness to adversarial attacks in a distributional sense is a direction we are actively exploring as future work.

#### Official Comment, by Authors, Aug 03 2026

**comment:** Dear Reviewer QXXR,

We wanted to kindly follow up on our rebuttal, as the author-reviewer discussion period is closing soon. We have provided detailed responses to all of your comments, including new experimental results on the tightness of the FADE bound for diffusion models (Q1) and a clarification of FADE's relationship to adversarial robustness (Q2).

We would greatly appreciate any feedback on whether our responses have addressed your concerns, or if there are remaining points you would like us to clarify further. We are happy to provide additional discussions if needed.

Thank you for your time and consideration.
