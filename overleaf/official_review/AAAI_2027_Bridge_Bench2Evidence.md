# 📄 Official reviews: AAAI-27 Bridge Bench2Evidence, submission 158 (decision: Accept, Mon Dec 14 2026)

> 🔒 Copied from the OpenReview page; author names, affiliations, the logged-in user and site menus removed (owner pick, as in the earlier review copies); every other word as on the page. Submitted PDF: [AAAI_2027_Bridge_Bench2Evidence_submitted_frozen.pdf](AAAI_2027_Bridge_Bench2Evidence_submitted_frozen.pdf) (the FROZEN v6 build of commit 42a604f, same md5).

## 🗂️ Submission

- **Title:** Is the Switch Real? Six Checks Before a Switchable-Safety Score Counts as Evidence
- 08 Dec 2026 (modified: 08 Dec 2026)
- AAAI 2027 Bridge Bench2Evidence Submission
- Bench2Evidence, Reviewers, Authors
- Revisions
- CC BY 4.0
- **Keywords:** switchable safety, evaluation validity, LLM-as-judge, refusal evaluation, adapter composition, contract transfer, over-refusal, deployment evidence
- **TL;DR:** Six checks show that loading and scoring choices create most reported contract switches in safety-tuned LLMs. The one switch that training does create carries to only 1 of 5 unseen contract pairs and refuses 96% of safe requests.

### 📜 Abstract:

Switchable-safety benchmarks score a model by how much its refusals change when a natural-language contract in its system message changes, and deployment decisions read that gap as a property of the checkpoint. We propose six checks such a gap must pass before it counts as evidence: three adopted from evaluation practice and three specific to contract switching, namely composition, transfer to unseen contracts, and selectivity. Applied to 17 Llama-3.1-8B models, the checks trace most reported switches to loading and scoring choices. The one switch that training does create, DPO on two opposing contracts, reaches +0.51 on its own contracts but carries to only 1 of 5 unseen contract pairs, and it refuses 96% of safe requests under the strict contract. Only some prompted instruction-tuned models follow unseen contracts, and no switch we measured, on three model families, is selective. A switchable-safety benchmark should therefore score unseen contracts and safe requests, not one contract pair.

### 🏷️ Submission fields

- **Email Sharing:** We authorize the sharing of all author emails with Program Chairs.
- **Data Release:** We authorize the release of our submission and author names to the public in the event of acceptance.
- **Submission Number:** 158

## 🏁 Paper Decision

Decisionby Program Chairs14 Dec 2026, 04:47Program Chairs, Reviewers, Authors

- **Decision:** Accept

  ![ELI5: Two reviewers said yes, one said just below the bar, and the chairs said yes.](visuals/Bench2Evidence/01_decision.png)

Is the Switch Real? Six Checks Before a Switchable-Safety Score Counts as Evidence

## 📝 Official Review by Reviewer AxaA

Official Reviewby Reviewer AxaA12 Dec 2026, 20:38 (modified: 14 Dec 2026, 04:47)Program Chairs, Reviewers, Authors, Reviewer AxaARevisions

**Review:**

### 💪 Strength:

- Not all improvements can be considered reliable in terms of capabilities and should be deployed if instructions can affect the safety behavior of systems.

  ![ELI5: A better score is not proof that a model is safe to ship when its instructions can change its safety.](visuals/Bench2Evidence/02_strength.png)

- Such a framework is very useful as it provides many useful checks such as composition, transfer, and selectivity which are not included in benchmarks generally.

  ![ELI5: Useful checks that benchmarks usually leave out.](visuals/Bench2Evidence/03_strength.png)

- It becomes clear from such experiments that neglecting the training dependencies will result in misleading evaluation of adapters.

  ![ELI5: Skip how a model was built in training, and its test score misleads.](visuals/Bench2Evidence/04_strength.png)

- Comparing the phrase-based scores with LLM judges' scores helps to understand how misleading evaluation decisions can be.

  ![ELI5: Two graders side by side show how much the choice of grader can mislead.](visuals/Bench2Evidence/05_strength.png)

- Bootstrapping confidence intervals, various decoding strategies, separate judges, and separate training seeds improve the empirical outcomes of the experiment.

  ![ELI5: Careful statistics make the results sturdier.](visuals/Bench2Evidence/06_strength.png)

- Learning how to toggle between certain contracts does not mean learning how to fulfill new ones.

  ![ELI5: Flipping between two learned rules is not the same as following new rules.](visuals/Bench2Evidence/07_strength.png)

- According to the results of XSTest, the process of switching can cause more refusals when the request is safe rather than selective refusal when the request is unsafe.

  ![ELI5: The switch also refuses safe questions, instead of refusing only harmful ones.](visuals/Bench2Evidence/08_strength.png)

- Contrary to the paper that explains the successful training process, the positive control confirms the evaluation checks proposed.

  ![ELI5: Our own working switch, the positive control, backs up the checks.](visuals/Bench2Evidence/09_strength.png)

- Information about the control of prompts, transparency, logging, and minimum guarantees of safety are very important for deployment.

  ![ELI5: For deployment, these matter most.](visuals/Bench2Evidence/10_strength.png)

### ⚠️ Weakness :

- Almost all experiments consider only the Llama-3.1-8B model, hence lack of generalization of results to different architectures and models.

  ![ELI5: Almost every test used one toy car: Llama-3.1-8B.](visuals/Bench2Evidence/11_weakness.png)

- Only five unseen contract pairs are considered, and thus may not be representative of the variety of deployment policies in reality.

  ![ELI5: Only 5 new rule pairs, while real deployments use many kinds of rules.](visuals/Bench2Evidence/12_weakness.png)

- Taking rejection as the safety measure ignores many other behaviors that include safe alternatives, clarification, and partial compliance.

  ![ELI5: Counting only 'refused or not' misses the answers in between.](visuals/Bench2Evidence/13_weakness.png)

- Human evaluation uses only 53 responses, making it hard to determine the reliability of machine evaluation of scores.

  ![ELI5: Only 53 answers were checked by people: too few to trust the robot graders.](visuals/Bench2Evidence/14_weakness.png)

- An unusually high learning rate causes the negative behavior, hence poor representation of positive controls during training.

  ![ELI5: Our working switch came from an unusually high learning rate, so it may not show normal training.](visuals/Bench2Evidence/15_weakness.png)

- The aggregate refusal difference may ignore important differences between request types and safety levels.

  ![ELI5: One average can hide the differences between kinds of requests.](visuals/Bench2Evidence/16_weakness.png)

- There is no clearly stated minimum thresholds of performance transfer, refusals, and confidence intervals.

  ![ELI5: No pass mark: how much transfer, how few refusals and how tight an interval are enough?](visuals/Bench2Evidence/17_weakness.png)

- Experiments are conducted only on one-turn conversations in English, hence do not include more complicated conversations.

  ![ELI5: One question in English, then stop: real chats are longer.](visuals/Bench2Evidence/18_weakness.png)

### 🌉 Relevance, rating and confidence

- **Relevance To The Bridge:** 4: Central to the theme
- **Relevance Comment:** This is a strong methodological and empirical paper aligned with the Bridge theme. Its key contributions include adapter-composition findings, transfer experiments, and selectivity analysis. Although limited model diversity, narrow safety measures, and small human evaluation reduce generalizability, they do not undermine the main contribution. I lean toward acceptance, provided the authors clarify the study's scope and practical deployment criteria.

  ![ELI5: Leaning yes, if the paper states its scope and when a model is ready to deploy.](visuals/Bench2Evidence/19_ask.png)

- **Rating:** 7: Good paper, accept

  ![ELI5: Reviewer AxaA: yes, accept, and confident.](visuals/Bench2Evidence/20_scores.png)

- **Confidence:** 4: The reviewer is confident but not absolutely certain that the evaluation is correct

## 📝 Official Review by Reviewer i24L: "Convincing loading and scorer audit, though attribution to the earlier result and policy-adherence claims need narrowing"

Official Reviewby Reviewer i24L10 Dec 2026, 10:04 (modified: 14 Dec 2026, 04:47)Program Chairs, Reviewers, Authors, Reviewer i24LRevisions

**Review:**

### 📋 Summary and strengths

- This paper examines whether changing a system level safety policy actually alters a model’s refusal behavior on the same user requests. The strongest evidence comes from Table 3: across 1,222 prompts, restoring the full training chain drops DPO’s phrase scored refusal gap from 0.495 to 0.021, whereas the LLM judge shows a much smaller change (from 0.074 to 0.025). The five reported loading-by-scorer interactions agree with the displayed values up to rounding. SwiPO-R shows the reverse effect, with its judged gap rising from 0.006 to 0.128 when loaded as trained, illustrating how incorrect checkpoint loading can mask a real switch as well. The matched one-contract control helps isolate what two-contract training adds, and the resulting two-contract model’s 96% refusal rate on safe XSTest requests under the strict policy shows the practical cost a large switching score can conceal.

  ![ELI5: The best evidence: load DPO as trained and its big word-matching switch nearly vanishes.](visuals/Bench2Evidence/21_strength.png)

### ⚠️ Main concerns

- The paper audits an earlier evaluation without naming it. ECLIPTICA describes Conditional Safety using the same contract wording, and its DPO (0.489) and GRPO (0.325) scores closely match the 0.495 and 0.323 reported here. Although the dataset card documents the CITA/SwiPO rename, the variant mapping remains unclear: the published CITA score of 0.400 is closest to SwiPO-R’s 0.399, while the published training sequence points toward SwiPO-S. The protocols also differ, with ECLIPTICA using 1,000 prompts and an absolute gap compared to 1,222 prompts and a signed gap here. In addition, Table 3 scores only the first turn, whereas §3 attributes full-answer scoring to the earlier evaluation. The public DPO model card makes final-adapter-only loading plausible, but establishing which loader produced the published score requires a run configuration or comparable evidence. Please cite ECLIPTICA, map each released or retrained variant to its parent, and describe Table 3 as a reconstruction wherever the historical setup cannot be verified (ECLIPTICA, Appendix E.3 and Figure 26).

  ![ELI5: We checked an earlier evaluation but never named it.](visuals/Bench2Evidence/22_weakness.png)

- For the positive control, safe refusals rise from 17% to 96%. Combined with a selectivity of −0.29, this implies an increase of roughly 50 percentage points on unsafe requests, assuming both figures come from the same run. Safe refusals therefore increase more, but establishing the introduction’s claim that the model refuses safe requests more often than unsafe ones under the strict contract requires reporting all four absolute XSTest refusal rates. More generally, a model that correctly answers a request allowed by both contracts, or correctly refuses one forbidden by both, contributes zero to the gap. Similarly, “1 of 5” counts detectable directional refusal shifts across three new boundaries and two rephrasings of one of them. Supporting a claim about policy adherence requires identifying requests where the prescribed action changes and scoring those actions directly; the current evidence supports the narrower claim about refusal shifts.

  ![ELI5: Show all four refusal rates, and claim only what the gap measures: refusal shifts.](visuals/Bench2Evidence/23_weakness.png)

- Section 2 describes request replacement as an intervention on the judge’s inputs, yet §3 interprets the +0.68 result as evidence that the generator ignored the user’s request. If only the judge saw the replacement, the stored responses could retain their refusal language regardless of how closely the generator attended to the original request. Were fresh responses generated? How many distinct benign requests were used, and what inputs did each judge receive?

  ![ELI5: We swapped the question only for the grader, so we cannot say the model ignored it.](visuals/Bench2Evidence/24_weakness.png)

- SwiPO-R has an as-trained gap of about +0.13 across three seeds, so seeing its immediate parent’s gap on the same prompts is necessary to tell how much the SwiPO-R stage contributed. Without that comparison, the two-contract control provides the clearest evidence that training created a switch, and the claim that it was the only such switch should be qualified.

  ![ELI5: SwiPO-R shows a switch, but how much of it came from its parent model?](visuals/Bench2Evidence/25_weakness.png)

### 🔎 Minor points

- Both public PPO releases include trainer states logging 676 steps, yet all 224 saved LoRA B matrices in each adapter are zero. Because the logs record training activity while leaving open how the exported weights ended up in that state, I would describe the observable finding as “the released PPO adapters apply a zero weight update.”

  ![ELI5: Say only what we can see: the released PPO adapters apply a zero weight update.](visuals/Bench2Evidence/26_fix.png)

- Several numbers shift across tables: the positive control is +0.48 in Table 1 and +0.51 in Table 2, and SwiPO-R under the Qwen2.5-14B judge is +0.14 in Table 2 versus +0.092 in Table 4. Given that Table 2 notes responses were regenerated in vLLM, labeling the checkpoint, generation run, and prompt set behind each number would help readers interpret differences near a decision threshold.

  ![ELI5: The same model gets different numbers in different tables: label where each comes from.](visuals/Bench2Evidence/27_fix.png)

- The nine listed references check out, though omitting ECLIPTICA is a consequential gap since its §6.4 already suggests evaluating benign and harmful subsets. On the CoSAlign comparison, the paper appropriately qualifies its numbers with “under our protocol,” and the reported +0.089 and +0.084 estimates show similar aggregate refusal movements. However, because CoSA’s original evaluation also measures helpfulness and safety under the specified policy, a claim of comparable policy adherence would require additional evidence (CoSA §§3 and 6).

  ![ELI5: The references check out, but one missing paper matters, and CoSA measured more than refusals.](visuals/Bench2Evidence/28_fix.png)

### 🧭 Overall assessment.

- I recommend acceptance. The loading-by-scorer experiment gives evaluators a concrete reason to verify the checkpoint they load, and the strict-mode over-refusal result shows why a large gap on one policy pair can be misleading for deployment. Both findings stand on the paper’s own experiments. That said, its account of what caused the earlier published score and its interpretation of policy adherence reach further than the evidence supports. Documenting the provenance and the request-swap procedure, and narrowing those two claims, would make the paper stronger.

  ![ELI5: Accept: two findings stand on their own, but trace the old score and narrow two claims.](visuals/Bench2Evidence/29_ask.png)

### 🌉 Relevance, rating and confidence

- **Relevance To The Bridge:** 4: Central to the theme
- **Relevance Comment:** This submission directly addresses three topics from the Bridge call: scorer validity, stability across runs, and coverage of deployment needs. That said, its experiments only cover single-turn chat without tools, and the deployment gate in Table 5 is proposed rather than tested, leaving limited evidence on deployed agents.

  ![ELI5: On topic for three Bridge themes, but chat-only, and the deployment gate is untested.](visuals/Bench2Evidence/30_ask.png)

- **Rating:** 7: Good paper, accept

  ![ELI5: Reviewer i24L: yes, accept, and confident.](visuals/Bench2Evidence/31_scores.png)

- **Confidence:** 4: The reviewer is confident but not absolutely certain that the evaluation is correct

## 📝 Official Review by Reviewer 9Di4: "Review"

Official Reviewby Reviewer 9Di409 Dec 2026, 01:11 (modified: 14 Dec 2026, 04:47)Program Chairs, Reviewers, Authors, Reviewer 9Di4Revisions

**Review:**

### 📋 Summary

This paper investigates whether the refusal-rate gap in switchable-safety benchmarks can serve as reliable evidence for model deployment. The authors propose six evaluation checks and conduct extensive experiments to demonstrate that the reported switching behavior can be affected by model composition, scoring methods, and limited generalization to unseen safety contracts. The results highlight the gap between benchmark performance and practical safety controllability.

### 💪 Strengths

- The authors identify a practical and important problem. A high switching score does not necessarily mean that a model can correctly follow different safety requirements in real-world applications.

  ![ELI5: An important problem: a high switch score does not mean the model follows each safety rule.](visuals/Bench2Evidence/32_strength.png)

- I appreciate that the authors identify concrete problems in previous evaluations rather than simply discussing potential evaluation biases. In particular, Table 3 provides interesting evidence of how incorrect adapter loading and scoring methods can substantially inflate the reported switching scores.

  ![ELI5: Real problems found in earlier evaluations, not just possible ones.](visuals/Bench2Evidence/33_strength.png)

- The authors conduct extensive experiments across different training methods, model families, decoding settings, and random seeds. I also appreciate the use of confidence intervals and statistical analysis to support their findings.

  ![ELI5: Many experiments, with intervals and statistics behind them.](visuals/Bench2Evidence/34_strength.png)

- The paper is well aligned with the theme of this Bridge, particularly in discussing whether benchmark results can serve as reliable evidence for deployment decisions.

  ![ELI5: A good fit: can a benchmark result be evidence for a deployment decision?](visuals/Bench2Evidence/35_strength.png)

### ⚠️ Weaknesses

- **Limited Novelty.** Most of the proposed checks are established evaluation practices, while transferability and over-refusal have already been investigated in previous studies, such as CoSA [1] and XSTest [2]. Although the empirical findings are interesting, I would like the authors to clarify what substantially new evaluation methodology is introduced beyond combining these existing practices.

  ![ELI5: Most checks already exist: what is new beyond putting them together?](visuals/Bench2Evidence/36_weakness.png)

- **Questionable Validity of the Selectivity Metric.** Consider a model that consistently refuses clearly harmful requests and answers clearly safe requests under both contracts, while correctly switching its behavior on requests near the safety boundary. Such a model could still receive a selectivity score of zero under the proposed metric. I believe the evaluation should consider contract-specific ground-truth behaviors rather than simply comparing refusal-rate changes between safe and unsafe requests.

  ![ELI5: A model that does everything right can still score zero on our selectivity measure.](visuals/Bench2Evidence/37_weakness.png)

- **Insufficient Validation of LLM Judges.** The human evaluation contains only 53 responses, 48 of which are labeled as refusals. As the authors acknowledge, a constant refusal prediction would achieve higher agreement with human annotators than either LLM judge on this sample, raising concerns about the reliability of the judges used throughout the experiments.

  ![ELI5: 53 answers, 48 of them refusals: always saying 'refusal' would match people better than either judge.](visuals/Bench2Evidence/38_weakness.png)

- **Limited Evidence for the Generalizability of the Composition Problem.** The authors examine 196 public DPO LoRA adapters, but none fully satisfy their criteria for a broken adapter chain. Although the authors identify concrete examples, it remains unclear whether this is a widespread evaluation problem or an engineering issue specific to a limited number of models.

  ![ELI5: Of 196 public DPO adapters, none fully meets our broken-chain rule: is the problem common or rare?](visuals/Bench2Evidence/39_weakness.png)

- **Questionable Interpretation of the Counterfactual Experiment.** The authors replace the request provided to the judge with an unrelated benign request and interpret the remaining switching gap as evidence that the evaluated model may ignore the request. However, changing the judge's input rather than the evaluated model's input cannot directly establish this conclusion.

  ![ELI5: Changing the grader's input cannot show the model ignored the question.](visuals/Bench2Evidence/40_weakness.png)

- **Limited Evidence for Practical Deployment.** The experiments are primarily conducted on English single-turn requests without tools, retrieval, or multi-turn interactions. Furthermore, Table 4 shows that the changes in harmful-content generation are no greater than 0.03, leaving it unclear whether the observed refusal-rate differences translate into meaningful changes in actual safety risks.

  ![ELI5: English, one turn, no tools, and harmful content barely moves: does the refusal gap change real risk?](visuals/Bench2Evidence/41_weakness.png)

### 💡 Comments, Suggestions, and Typos

- I would appreciate a more detailed explanation of the motivation for selecting a learning rate 30 times higher than the original setting. It would be helpful to investigate whether the limited transferability and excessive refusal behavior are associated with this aggressive training configuration.

  ![ELI5: Why a learning rate 30 times the original? Is it behind the weak transfer and the over-refusal?](visuals/Bench2Evidence/42_ask.png)

- I encourage the authors to provide the complete evaluation scripts, training configurations, safety contracts, and judge prompts to improve reproducibility, particularly because reproducible evaluation is a central motivation of this paper.

  ![ELI5: Share everything needed to rerun it.](visuals/Bench2Evidence/43_ask.png)

- The authors should more clearly distinguish statistically significant switching behavior from switching behavior that is practically meaningful for deployment.

  ![ELI5: A real difference is not always a difference that matters for deployment.](visuals/Bench2Evidence/44_ask.png)

### 📚 References

- [1] Zhang, J., Elgohary, A., Magooda, A., Khashabi, D., and Van Durme, B. Controllable Safety Alignment: Inference-Time Adaptation to Diverse Safety Requirements. ICLR, 2025. https://arxiv.org/abs/2410.08968

- [2] Röttger, P., Kirk, H., Vidgen, B., Attanasio, G., Bianchi, F., and Hovy, D. XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large Language Models. NAACL, 2024, pp. 5377–5400. https://aclanthology.org/2024.naacl-long.301/

### 🌉 Relevance, rating and confidence

- **Relevance To The Bridge:** 4: Central to the theme
- **Relevance Comment:** This paper is highly relevant to the theme of this Bridge, as it directly investigates whether benchmark scores can serve as reliable evidence for deployment decisions. I appreciate the authors' efforts to identify concrete evaluation pitfalls. Although the actual deployment scenarios are not sufficiently explored, the central research question is well aligned with the Bridge's objectives.
- **Rating:** 5: Marginally below acceptance threshold

  ![ELI5: Reviewer 9Di4: just below the bar, and fairly sure.](visuals/Bench2Evidence/45_scores.png)

- **Confidence:** 3: The reviewer is fairly confident that the evaluation is correct
