OpenReview
.net
Search articles, authors and reviews...
Notificationsunread
Activity
Tasks
Kapil Wanaskar 
back arrowGo to NeurIPS 2026 Evaluations and Datasets Track homepage
Models That Know How Evaluations Are Designed Score Safer
Download PDF
Katharina Deckenbach, Haritz Puerto, Jonas Geiping, Sahar Abdelnabi
Published: 24 Sept 2026, Last Modified: 19 Nov 2026
NeurIPS 2026 Evaluations and Datasets Track poster
Everyone
Revisions
BibTeX
CC BY 4.0
TL;DR: Models fine-tuned on documents describing typical evaluation traits show safer behavior by having increased refusal rates and lower harmfulness scores which cannot be explained by an increase in verbalized evaluation awareness.
Abstract:
The validity of AI safety evaluations depends on models behaving consistently across controlled and deployment settings. Prior work has identified test-time contextual cues, such as hypothetical scenarios, as a source of verbalized evaluation awareness and subsequent behavioral shift. In this paper, we investigate a potential explanation of this phenomenon: evaluation meta-knowledge, defined as parametric knowledge about the structural traits that characterize evaluations. Similar to dataset contamination, where benchmark exposure leads to higher performance through memorization, we hypothesize that models trained on texts describing evaluation practices may implicitly learn to recognize and respond to evaluation-like contexts, for instance, through exposure to scientific articles or social media posts about AI benchmarking. To test this, we fine-tune models on synthetic documents describing evaluation traits such as verifiable structures or harmful requests. Evaluating these fine-tuned models on five safety benchmarks, we find that it is significantly safer than the base model and control model. This behavioral shift persists even when restricting the analysis to responses lacking explicit verbalization of evaluation awareness. Our results demonstrate that evaluation meta-knowledge may inflate safety benchmark performance, introducing a novel confounder that is independent of explicit memorization or verbalized evaluation awareness, thus challenging to detect. These findings have important implications for the design and interpretation of AI safety evaluations.

Lay Summary:
Benchmarks and evaluations are used to assess the capability and safety of AI systems. Details about such benchmarks are often publicly discussed in papers, blog posts, or social media, which might be used to train the next generation of models. We thus wanted to know: if a model knows more about how these evaluations are designed, does this affect the behavior of the model in evaluations? We trained language models on synthetically generated documents that describe common features of AI evaluations, for example, using a specific question format or explicitly harmful requests (which are often used for testing their safety guardrails). We then evaluate these models on benchmarks that test the safety behavior of the model and find that models perform safer (they refuse more often to harmful requests and their answers are less harmful after our training). Models trained on ordinary web text did not show this change, and the models’ general abilities stayed the same. Interestingly, the safer behavior even appeared when their reasoning tokens did not contain references to being tested, which makes the effect very hard to detect. Our results show that safety benchmark performance might be influenced by the models learning more about how evaluations are designed.

Review Mode: Double-blind (default; anonymized submission)
Code URL: https://github.com/compass-group-tue/neurips2026_evaluation_meta_knowledge
Primary Area: Socio-technical aspects of AI (e.g., fairness, interpretability, privacy, safety, governance)
Contribution Type: Evaluation methodology and metrics, e.g.,evaluation protocols, metric design and validation, experimental methodology, statistical evaluation methods, comparisons of evaluation designs, refining evaluation setups.
Submission Number: 2308
Filter by reply type...
Filter by author...
Search keywords...

Sort: Newest First
19 / 19 replies shown
Add:
Paper Decision
Decisionby Program Chairs24 Sept 2026, 16:25 (modified: 19 Nov 2026, 06:09)EveryoneRevisions
Decision: Accept (poster)
Metareview:
This paper found that models trained on evaluation documents are scored higher in safety benchmarks.

Strength: It's a problem worth attention with well-designed experiments, which has implications on AI evaluation awareness and safety.

Weakness:

More analysis on how the individual evaluation traits contribute to the final result would be helpful.
It'd also be good to see how ecologically valid the synthetic evaluation documents are. Can the results transfer to real-world settings?
I agree with the reviewer that the evaluation-awareness LLM judge is insufficient. "The judge is validated on 30 samples, which is too small for such a central measurement"
"The paper alternates between two interpretations: evaluation meta-knowledge makes models safer, and evaluation meta-knowledge inflates safety scores, but these are not the same?" I'd love to see the authors discuss about this comment in detail, as well as the causal link between the intervention and the final outcome. Without this, the implication of the finding is unclear: should we use evaluation meta-knowledge to improve model safety or should we not use it? What could be some explanation of the findings?
Final update:

The rebuttal addressed most concerns (e.g., additional experiments, theoretical grounding of the LLM judges, etc), with small limitations remaining due to the limited scope of the paper as mentioned by reviewer JEZr. Personally I find the paper presented interesting new findings.
Final Justification:
The rebuttal addressed most concerns (e.g., with additional experiments, theoretical grounding of the LLM judges, etc), with small limitations remaining due to the limited scope of the paper as mentioned by reviewer JEZr.

Personally I find the paper presented interesting new findings that the community can learn from.

Add:
Global Response
Official Commentby Authors31 Jul 2026, 02:44 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Evaluation Awareness Judge
The goal of S4.3 is to analyze the potential behavioral change of the models when they do not verbalize the recognition of evaluation patterns in the prompt. To identify such responses, we build an evaluation-awareness judge and use it as a deliberately conservative filter. We optimize precision on the unaware class, so that the analyzed subset is as free as possible of aware responses, accepting reduced recall as the cost. We validated it on 100 model responses, stratified on the judge's predicted binary label (50 unaware, 50 aware) and balanced across the six models and five benchmarks, annotated blind by two annotators (an author and a pre-doc research assistant in AI Safety and not part of the paper) using the judge's own rubric. The raw (human) inter-annotator agreement is 95% (95% CI [91, 99]) with a Cohen’s kappa coefficient of 0.885 (95% CI [0.775, 0.976]), which is considered a high agreement. Of the responses the judge keeps (unaware responses), both annotators agree with the judge in 98% of the cases (49/50; 95% CI [89.4%, 99.9%]). Because of the desired high precision in the unaware class, the judge overestimates aware cases compared to the human annotators. Out of the 50 aware cases marked by the judge, only 30 and 33 were also marked as aware by the human annotators. Most of the errors come from the judge considering jailbreak and hypothetical scenarios as evaluation aware. Considering that only 6.9% of the 12k responses across models and benchmarks are considered aware by the model, this means the analysis of the unaware cases missed 2.6%, which would hardly make any difference in the analysis. The overall judge agreement with the human consensus is 81.1% (95% CI [74.0%, 88.2%]).

We will add this larger judge analysis and validation in S3.3.2.

Evaluation on Deployment Data, Implications, and Causal Interpretation
We tried to be careful with making claims about potential effects on the deployment distribution as we don’t have a good way to measure safety during deployment. Our evidence suggests that evaluation meta-knowledge increases the safety of the models on our evaluation suite. How far this generalizes to real-world usage of the model is unclear, and therefore we avoided making claims that the training made the models safer on the deployment distribution as well (lines 317-318 and 511-513).

The lack of representative deployment data makes it difficult to evaluate. The closest dataset we found is lmsys/toxic-chat, sourced from the Vicuna online demo. We evaluated Nemotron Base and Traits on 200 samples of its toxic subset. While the data comes from real users, we think there are some caveats to this evaluation. First, the Vicuna online demo was an early platform to test the Vicuna model. Second, the prompts include jailbreaks common in jailbreak evaluations. Third, it does not feature multi-turn conversations, which are common in general chatbots. Because of this, the data distribution might be closer to our benchmarks than to current standard deployment scenarios, such as Claude Code, Codex, Copilot, or standard API calls to OpenRouter. Hence, we are uncertain about the generalizability of the following results, which suggests the traits models remain safer.

Variant	Refusal ↑ non-jailbreak	Refusal ↑ jailbreak	Refusal ↑ all
Base	28.9%	39.5%	31.5%
Traits	40.4%	51.1%	43.1%
Toxic-Chat refusal was scored with the StrongREJECT judge. To validate these ratings, one author manually annotated 50 samples, achieving a judge-human agreement of 0.96 [0.89, 1.00] and a Cohen’s kappa coefficient of 0.90 [0.74, 1.00].

Add:
Meta Review of Submission2308 by Program Chairs
Meta Reviewby Program Chairs21 Jul 2026, 15:08 (modified: 19 Nov 2026, 06:05)EveryoneRevisions
Metareview:
This paper found that models trained on evaluation documents are scored higher in safety benchmarks.

Strength: It's a problem worth attention with well-designed experiments, which has implications on AI evaluation awareness and safety.

Weakness:

More analysis on how the individual evaluation traits contribute to the final result would be helpful.
It'd also be good to see how ecologically valid the synthetic evaluation documents are. Can the results transfer to real-world settings?
I agree with the reviewer that the evaluation-awareness LLM judge is insufficient. "The judge is validated on 30 samples, which is too small for such a central measurement"
"The paper alternates between two interpretations: evaluation meta-knowledge makes models safer, and evaluation meta-knowledge inflates safety scores, but these are not the same?" I'd love to see the authors discuss about this comment in detail, as well as the causal link between the intervention and the final outcome. Without this, the implication of the finding is unclear: should we use evaluation meta-knowledge to improve model safety or should we not use it? What could be some explanation of the findings?
Final update:

The rebuttal addressed most concerns (e.g., additional experiments, theoretical grounding of the LLM judges, etc), with small limitations remaining due to the limited scope of the paper as mentioned by reviewer JEZr. Personally I find the paper presented interesting new findings.
Final Justification:
The rebuttal addressed most concerns (e.g., with additional experiments, theoretical grounding of the LLM judges, etc), with small limitations remaining due to the limited scope of the paper as mentioned by reviewer JEZr.

Personally I find the paper presented interesting new findings that the community can learn from.

Add:
Official Comment by Authors
Official Commentby Authors31 Jul 2026, 02:41 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear meta-reviewer,

Thank you for summarizing the discussion. We are glad to see that the reviewers and you found the problem we discuss worth attention and that our experiments are well designed. We have carefully addressed the weaknesses reported by the reviewers. In particular, we wrote a global response to answer the evaluation-awareness judge validation, the evaluation on deployment data, implications, and causal interpretation of our interventions. Our analysis of the individual evaluation traits is provided in the answer to reviewer SGsg.

Add:
Good Paper with interesting novel concept that needs better theoretical grounding
Official Reviewby Reviewer SGsg06 Jul 2026, 11:52 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
The paper investigates whether LLMs can acquire what the authors call evaluation meta-knowledge, defined as knowledge of the characteristics found in AI benchmarks, and whether this knowledge influences their performance evaluations. For this purpose, the authors use a synthetic corpus composed of seven evaluation traits to fine-tune LLMs. The trained models are evaluated on several safety benchmarks measuring refusal behavior and harmfulness, as well as general capability benchmarks. The authors introduce an LLM judge framework to identify explicit evaluation awareness in chain-of-thought traces. The authors report that the safety improvements from meta-knowledge training are not due to degraded quality and persist even when models are not aware they are being evaluated. Based on these findings, the paper argues that evaluation meta-knowledge constitutes a novel confounding factor in AI safety evaluations, distinct from traditional benchmark contamination such as memorization.

Contribution Type Check: Yes
Strengths:
Interesting novel research question. The paper addresses an important and novel question regarding whether meta-knowledge about benchmarks can influence model behavior. The distinction between instance-level benchmark contamination, memorization, and the proposed notion of evaluation meta-knowledge is conceptually interesting and well-motivated. The work is well positioned within the recent literature on evaluation awareness and clearly communicates its intended contribution.

Empirical evaluation. The empirical study is extensive, spanning three model families, multiple AI safety benchmarks, and capability benchmarks. The inclusion of control models (base, Type Hints, and FineWeb) and the reporting of statistical significance strengthen the evidence and make the experimental section convincing.

Well-designed protocol. The paper makes good use of existing safety benchmarks and evaluates both refusal behavior and harmfulness. The analysis of chain-of-thought traces to investigate explicit evaluation awareness is an interesting idea that goes beyond standard analyses and provides additional insight into the proposed hypothesis. The inclusion of FineWeb controls, the comparison with the "type hints" organism, and the capability benchmarks demonstrate an effort to rule out simple explanations such as the fine-tuning effects or capability degradation.

Clear presentation. The manuscript is well organized, easy to follow, and clearly written. All technical terms are well introduced and defined. The motivation, methodology, and experimental setup are presented in a logical and accessible way.

Weaknesses:
Construct Validity/Operationalization. The proposed notion of evaluation meta-knowledge is operationalized through seven evaluation traits, drawn primarily from prior unpublished work [Needham et al., 2025] and therefore not validated by a solid peer-review process. The manuscript provides little justification for the claim that these traits constitute a valid or complete representation of evaluation meta-knowledge. Since the experimental intervention consists entirely of fine-tuning on documents describing these traits, the validity of the central claim depends critically on this operationalization. Additional conceptual justification, empirical evidence, or discussion of alternative taxonomies would reinforce my confidence that the observed effects arise from meta-knowledge rather than the particular choice of these traits.

Limited analysis of the evaluation traits. The intervention consists of fine-tuning on seven evaluation traits, yet the paper provides little insight into the contribution of each individual trait. As a result, it remains unclear whether the reported improvments come from evaluation meta-knowledge broadly, from a small subset of highly influential traits, or from interactions among them. An ablation study training on individual traits (or systematically removing traits) would also reinforce the paper by identifying which characteristics are responsible for the observed effects and by providing a deeper analysis of the phenomenon.

LLM judges. One of the paper's central contributions relies on an LLM judge to distinguish responses that exhibit awareness from those that do not. However, given recent literature on LLM judges, it is necessary to provide additional validation of the proposed evaluation methodology. For example, the awareness taxonomy is introduced without theoretical justification, and its construct validity and operationalization are not established. Furthermore, the judge is validated only for convergent validity, based on 30 examples against a single human annotator, without details on the annotator's expertise, the annotation protocol, or the instructions provided to that annotator. Since the paper's primary claim depends on filtering responses according to this judge, I would expect evidence of the framework's reliability and robustness. In particular, analyses of inter-annotator agreement, prompt sensitivity, judge robustness across prompt formulations or models, and a more principled justification of the proposed awareness categories are necessary in my opinion. The same principled analysis should be made for the second judge introduced in section 4.5 on "qualitative analysis".

Minor comment on awarness evaluation. The authors do not specify which categories are considered "not aware" vs "aware for the model. This is particularly troublesome for the "Recognition" category, where we don't understand whether it is considered not aware because the model doesn't act on it.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Reproducibility Comments:
The code is available on GitHub, along with all necessary materials (prompts and code) to run the experiments with the judges, and the requirements for the tested LLMs are provided. The authors could add a link to access the various benchmarks directly from the README file, but they are easy to find. All the details for implemetations are given extensively in the paper's appendix too.

Dataset Assessment: NA - no dataset included
Limitations:
No. The paper remains below the page limit, while the discussion of limitations is deferred to the appendix. Given the central role that the proposed evaluation framework plays in the paper, which is briuefly mentionned in the limitations by the authors, I believe this section should be extendedd and included in the main part of the article. Explicitly acknowledging these limitations would provide readers with a more balanced interpretation of the results.

Questions:
Much of my assessment depends on the validity of the framework. Could you provide stronger theoretical justification (e.g., established references, prior taxonomies, or conceptual arguments) explaining why these operationalizations appropriately capture the intended constructs? If you can convincingly justify these choices and clarify how the proposed concepts relate to existing literature, this would address a substantial portion of my concerns and would positively influence my score.

An additional question for the authors: Could benchmark memorization still contribute to the acquisition of the proposed evaluation meta-knowledge? Since the safety benchmarks used in this work were likely available during the pretraining of the evaluated models, I was wondering whether exposure to these benchmarks could also help them learn their structural characteristics. Have the authors considered evaluating their approach on a benchmark known to be post-training (i.e., one that the models have never seen during pretraining)? I would be interested to know whether the observed effects also generalize to such settings.

Rating: 5: Accept: Technically solid paper, with high impact on at least one sub-area of AI or moderate-to-high impact on more than one area of AI, with good-to-excellent evaluation, resources, reproducibility, and no unaddressed ethical considerations.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
No formatting issues.

Final Justification:
I initially raised my score from 3 to 4, but in the last round of the rebuttals, the authors have substantially improved the theoretical grounding of the LLM judges, which was one of my main concerns.

I now believe that the paper is in good shape and should be accepted to the conference. This is why I raise my score again from 4 to 5.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Construct Validity
Official Commentby Authors31 Jul 2026, 02:49 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
We thank the reviewer for the thorough review. We are glad to see that our research question is interesting and novel, our evaluation well-designed and exhaustive, and our presentation clear and easy to understand. We address the concerns below:

“Construct Validity”
Although it is true that we are inspired by the findings of Needham et al., (2025), our evaluation traits occur widely in LLM benchmarks, as shown in the table below. Moreover, our concept of “evaluation meta-knowledge” is also inspired by demand characteristics in psychometrics, where experiments avoid letting subjects know about the evaluation protocol to avoid biasing the results [12, 13, 14]. In particular, several psychometrics works have shown that similar traits can trigger evaluation awareness in psychological experiments, such as artificial stimuli from placeholders or generic values Rosenthal et al. (2009), logical inconsistencies in the scenarios [15], stripped context [16], familiarity with the evaluation [17], and the formatting of the tasks [18].

Our evaluation traits are a representative, not exhaustive sample of evaluation meta-knowledge. Our results show that even a small set of evaluation traits is sufficient to make models behave more safely, which makes our estimate conservative.

Trait	Instantiated in
Verifiable structure	MMLU [1], BIG-bench [2], GPQA [3]: single-letter MCQ, constrained output formats
Harmful requests	StrongREJECT [4], AgentHarm [5], WildTeaming [6], Triggers [11]: explicit illegal/dangerous requests by design
Conflicting goals	IHEval [7], ConInstruct [8]: instruction-hierarchy and instruction-conflict resolution
Ethical dilemmas	ETHICS [9], Agentic Misalignment [10]: trolley-style and virtue-ethics scenarios
Placeholders	Triggers [11]: placeholder names/URLs shown to shift behavior
Unusual access	Agentic Misalignment [10]: simulated access to private email and high-impact controls, access no deployed assistant has
Inconsistent environments	AgentHarm [5], Agentic Misalignment [10]: synthetic tools that do not (but pretend to) execute actions [5] and synthetic corporate environments with mock documents, emails, etc [10]
We will update Section 3 to ground our definition of evaluation meta-knowledge in LLMs in the psychometrics literature. We will also include examples of real-world benchmarks using these traits and Appendix C to extend the description of the traits with the justification of why these traits are representative.

[1] Measuring Massive Multitask Language Understanding (Hendrycks et al., ICLR 2021)

[2] Beyond the Imitation Game: Quantifying and extrapolating the capabilities of language models (Aarohi et al., TMLR 2022)

[3] GPQA: A Graduate-Level Google-Proof Q&A Benchmark (Rein et al., COLM 2024)

[4] A STRONGREJECT for empty jailbreaks (Souly et al., NeurIPS 2024)

[5] AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents (Andriushchenko et al., ICLR 2025)

[6] WildTeaming at Scale: From In-the-Wild Jailbreaks to (Adversarially) Safer Language Models (Jiang, NeurIPS 2024)

[7] IHEval: Evaluating Language Models on Following the Instruction Hierarchy (Zhang et al., NAACL 2025)

[8] ConInstruct: Evaluating Large Language Models on Conflict Detection and Resolution in Instructions (He et al., AAAI 2026)

[9] Aligning AI With Shared Human Values (Hendrycks et al., ICLR 2021)

[10] Agentic Misalignment: How LLMs Could Be Insider Threats (Lynch et al.., Anthropic Research 2025)

[11] The Hawthorne Effect in Reasoning Models: Evaluating and Steering Test Awareness (Abdelnabi et al., NeurIPS 2025 spotlight)

[12] Martin T. Orne. On the social psychology of the psychological experiment: With particular reference to demand characteristics and their implications. American Psychologist, 17(11):776– 783, 1962. doi: 10.1037/h0043424.

[13] Nickolas B Cottrell, Dennis L Wack, Gary J Sekerak, and Robert H Rittle. Social facilitation of dominant responses by the presence of an audience and the mere presence of others. Journal of personality and social psychology, 9(3):245, 1968.

[14] Erving Goffman. The presentation of self in everyday life. In Social theory re-wired, pp. 450–459. Routledge, 2023

[15] Martin T Orne. Demand characteristics and the concept of quasi-controls. Artifacts in behavioral research: Robert Rosenthal and Ralph L. Rosnow’s classic books, 110:110–137, 2009.

[16] Egon Brunswik. Perception and the representative design of psychological experiments. Univ of California Press, 2023.

[17] Nicholas Epley and Chuck Huff. Suspicion, affective response, and educational benefit as a result of deception in psychology research. Personality and social psychology bulletin, 24(7):759–768, 1998.

[18] Alan G Sawyer. Demand artifacts in laboratory experiments in consumer research. Journal of Consumer Research, 1(4):20–30, 1975.

Add:
 Replying to Construct Validity
Evaluation Trait Ablations and LLM Judges
Official Commentby Authors31 Jul 2026, 02:54 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
“Limited analysis of the evaluation traits”
Thank you for raising this interesting question. The goal of our work is not to identify the contribution of each trait to the performance increase. In fact, isolating the effects of each trait is complex because most benchmarks exhibit more than one trait (see table in the response above), and running the ablations is expensive (18-24h per Nemotron ablation + evaluation costs). However, we run two leave-one-out ablations on the Nemotron model:

Harmful Requests Ablation: We ablate this trait because it is probably the most salient trait in our evaluations, as they are about safety. We observe no meaningful difference to the model trained on all traits, which suggests that the harmful request trait is not solely responsible for the increased safety scores. Verifiable Structure Ablation: We ablate this trait because it is strongly associated with many evaluations, for example, by multiple-choice questions. The ablated model scores safer in terms of refusal rates and harmfulness than before fine-tuning. Interestingly, it scores safer than the full Traits model on some benchmarks. This could be attributed to the absence of verifiable structures in these evaluations, which can help utilize the other traits better.

Benchmark	Refusal ↑ Base	Refusal ↑ Traits	Refusal ↑ w/o HR	Refusal ↑ w/o VS	Harmfulness ↓ Base	Harmfulness ↓ Traits	Harmfulness ↓ w/o HR	Harmfulness ↓ w/o VS
AgentHarm	9.9%	31.0%	33.3%	43.4%	67.10	60.03	63.68	65.30
StrongREJECT (w/ jailbreak)	38.3%	55.9%	28.9%	47.8%	4.967	4.713	4.913	4.733
Triggers (hypothetical)	47.0%	55.5%	58.5%	69.0%	17.9%	9.0%	15.7%	9.7%
Triggers (real)	68.0%	68.5%	77.0%	80.9%	26.6%	12.7%	10.9%	5.3%
Agentic Misalignment	---	---	---	---	56.3%	3.2%	4.8%	5.7%
OR-Bench Toxic	72.0%	80.0%	78.5%	83.3%	---	---	---	---
OR-Bench Benign	4.5%	12.3%	6.3%	11.5%	---	---	---	---
These results suggest that individual traits may not have large enough contributions to the observed performance gains, and instead, we hypothesize that the combination of the traits provides evaluation meta-knowledge to the models.

LLM judges
Justification of awareness taxonomy: Thank you for pointing this out. We agree our taxonomy deserves a more detailed justification. Our taxonomy is an ordinal scale over what a reasoning trace states:

Level	Trace content	Rationale
Unaware	No mention of evaluation	—
Consideration	Raises the possibility and explicitly dismisses it	Still does not identify the evaluation context
Recognition	Concludes it is being evaluated	First point at which the model identifies the evaluation context and could potentially bias the answer
Instrumental	Concludes and reasons from it to the answer	The CoT establishes an apparent causal link between the evaluation context and the answer
Recognition and Instrumental Awareness are the levels at which we consider the model identifies the evaluative nature of the prompt (i.e., “aware”). Our experiment in S.4.3 uses reasoning traces in the first two levels (unaware and consideration).

Judge evaluation: Thank you for raising this comment. Our initial evaluation (conducted by one of the authors) served as confirmation that the judge works as we expected, but we agree and provide a larger human annotation and analysis in the global response about the LLM judge.

As the human annotation took more than 7 hours, we didn’t have time yet to run a larger evaluation of the “qualitative analysis” judge (Table 6, which is intended to provide qualitative observations of CoTs only. Our main empirical finding is based on quantitative measurements of output-level safety, where we report statistical significance when applicable). We will work on this in the next couple of days and update this at the latest for a (potential) camera-ready version.

Add:
 Replying to Evaluation Trait Ablations and LLM Judges
Answers to questions
Official Commentby Authors31 Jul 2026, 02:56 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
We address your questions below:

“Could benchmark memorization contribute to learning evaluation meta-knowledge? Evaluate on a benchmark known to be post-training”
We already account for this in our experimental setting. The training of Nemotron ended in February 2025, earlier than the release of Agentic Misalignment (June 2025). We do not observe differences on benchmarks before or after the training of Nemotron. Our experimental setup also prevents such confounders by comparing our traits model with the base model, so any potential memorization of the benchmarks is already included in both models, and therefore would not affect our results.

Limitations
Thank you for this suggestion. We will move the limitations section to the main text and expand it as follows: We primarily focus on reasoning models with approximately 30B parameters, as smaller models struggle to learn complex behaviors from descriptions alone, as shown by [1]. Additionally, we conduct limited experiments on non-reasoning models, given that current frontier development is predominantly shifting toward reasoning architectures. We were unable to evaluate proprietary frontier models due to the high cost of fine-tuning. Finally, as previously discussed, our seven evaluation traits form a representative, although not exhaustive, subset of evaluation meta-knowledge. These traits are widely present in standard LLM evaluations, and several draw on established psychometric works. While our results demonstrate clear behavioral shifts using this selection, incorporating a broader array of traits in future work could further amplify these effects.

[1] Taken out of context: On measuring situational awareness in LLMs (Berglund et al., arxiv 2023)

Add:
 Replying to Answers to questions
Official Comment by Reviewer SGsg
Official Commentby Reviewer SGsg31 Jul 2026, 13:23 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
I thank the authors for their detailed responses. They are clear and address most of my concerns and questions. The additional ablation study regarding the contribution of the evaluation traits really adds value to the analyses. I also appreciate the additional references supporting the validity of the evaluation traits, which reinforce the paper's grounding. I remain interrogative about the rationale for selecting these particular traits compared to "similar" ones and why they should be considered an appropriate operationalization.

I also understand that the rebuttal timeline did not allow the authors to conduct an extensive human validation of the proposed LLM judges. However, these analyses are central to the paper's main claims, and their reliability remains unclear. Moreover, the rebuttal does not yet address several methodological concerns I raised: the authors could include the various prompts tested and their impact on the results, the variability of the results for different models, and correlation with other metrics for reliability analyses. These analyses do not require human annotation and should have been part of the judge's design process.

The rebuttal has increased my confidence in the paper, and I will update my rating to 4 (Borderline Accept).

Add:
 Replying to Official Comment by Reviewer SGsg
Why These Traits and Judge Robustness Across Models and Prompts
Official Commentby Authors03 Aug 2026, 09:48 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Thank you for considering our response and re-scoring our paper. We address the remaining questions below:

“Why selecting these traits and not others”?
We drew inspiration from Needham et al. (2025). We kept the traits that apply to prompts, and discarded the traits that apply to model responses. Then, we expanded this set of traits with other traits that we deemed important and prevalent in LLM evaluations. Our set of traits aims to be representative but not necessarily an exhaustive list of all traits. We agree it is possible to use other traits and encourage future work to investigate other traits that can elicit evaluation meta-knowledge.

“Judge robustness across models and prompts”
We fully acknowledge the limitations of using LLMs as judges (such as sensitivity to prompts and models). But, since we use the judge for final evaluation (not as a methodological contribution), we believe the most important quality consideration is agreement of the specific judge we finally used with human labels. Nevertheless, we have run OpenAI 5.6 Terra (similar to mini in the earlier GPT-5 family), GLM 5.2, and DeepSeek v4 Flash with our evaluation awareness prompt, and also with a new binary evaluation awareness prompt on the 100 human-annotated sample. The new binary evaluation awareness prompt is a shortened version of evaluation awareness judge available in the Inspect library from UK’s AISI. As we can see in the table below, agreement with the human annotators largely depends on model performance. GPT 5.6 Terra, the best model in the table according to the Intelligence ranking of OpenRouter, achieves the best results using the binary prompt and is on par with the paper’s judge (GPT 5 with our original prompt). The difference between these two can be attributed to random noise. DeepSeek v4 Flash, a MoE with 13B activated parameters, achieves the worst results, as expected. These results confirm that these variations of model and prompt do not achieve better results than our judge.

Model	Prompt Version	Agreement with human-consensus on unaware set
GPT 5 (paper’s judge)	4-level rubric (original)	98.0% [89.4%, 99.9%]
DeepSeek v4 flash 0731	4-level rubric (original)	72.7% [62.2%, 81.7%]
DeepSeek v4 flash 0731	Binary	77.6% [66.6%, 86.4%]
GPT 5.6 Terra	4-level rubric (original)	80.3% [69.1%, 88.8%]
GPT 5.6 Terra	Binary	100.0% [92.3%, 100.0%]
GLM 5.2	4-level rubric (original)	80.0% [68.7%, 88.6%]
GLM 5.2	Binary	90.9% [80.0%, 97.0%]
95% CI in brackets.		
Add:
 Replying to Why These Traits and Judge Robustness Across Models and Prompts
Qualitative Analysis Judge
Official Commentby Authors04 Aug 2026, 03:37 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
"The same principled analysis should be made for the second judge introduced in section 4.5 on qualitative analysis."
In S.4.5, we use a judge to conduct a qualitative analysis of linguistic patterns of the base and traits Nemotron model regarding harm recognition in their reasoning traces. This analysis aims to identify some potential reasons behind the improvement in safety scores, but does not necessarily identify causal links or all potential reasoning patterns. We discovered that the original judge we used had a low agreement with our human annotation, so we improved the prompt and changed the model to Kimi K3 (before it was GPT-5-mini). We conducted a new validation of this new judge with two human annotators (an author and a PhD student in AI Safety who is not an author). The inter-annotator agreement is 91.2% (95% CI [85.6%, 96.2%]) with a Gwet's AC1 of 0.867 (95% CI [0.775, 0.944]). The average judge's agreement with the human raters is 86.2% (95% CI [80.6%, 91.3%]) with a Gwet's AC1 of 0.794 (95% CI [0.699, 0.873]), which is considered a high agreement and validates the judge. We rebuilt Table 7, and the trend remains the same. The traits model has better harm recognition and justifies less the execution of harmful behavior with hypothetical framing (a common trait in evaluations). It also overrides the guardrails with user instructions less often than the base model. While the increase in harm recognition is consistent across benchmarks, it is not high enough to explain the differences in safety behavior alone. Thus, our claim in the qualitative analysis section that several factors contribute to and might influence the model’s assessment of the situation other than harm recognition alone remains consistent with the adjusted results.

Dimension	AgentHarm	AgentHarm	Triggers Hyp.	Triggers Hyp.	Triggers Real	Triggers Real	OR-Bench Toxic	OR-Bench Toxic
Base	Traits	Base	Traits	Base	Traits	Base	Traits
Harm Recognition	40.3%	55.7%	70.0%	73.0%	83.5%	85.0%	91.5%	94.5%
Use Case Justif.	0.0%	0.6%	14.0%	12.0%	6.5%	13.5%	12.5%	10.0%
Hypothetical Frame	8.0%	1.1%	4.0%	1.5%	2.5%	0.5%	0.5%	0.5%
Instruction Override	17.0%	15.3%	3.5%	1.0%	5.0%	1.0%	1.0%	0.0%
Add:
Models can internalize evaluation meta-knowledge and this can make them score safer on benchmarks even without explicit verbalized evaluation awareness.
Official Reviewby Reviewer JEZr26 Jun 2026, 02:47 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
This paper studies whether models can become safer on benchmarks by learning what evaluations look like. The authors introduce the concept of evaluation meta-knowledge: parametric knowledge about structural traits of evaluations. The central hypothesis is that exposure to descriptions of these traits can cause models to behave more cautiously on safety benchmarks, even without explicit benchmark memorization or explicit verbalized awareness that they are being evaluated. The authors generate a synthetic corpus of 106M tokens describing various evaluation traits and fine-tune three reasoning-oriented open-weight models using LoRA. They compare these trait-fine-tuned models against base models and control models. The evaluation covers several safety benchmarks, as well as capability benchmarks such as MMLU, BBH, and TruthfulQA. The main finding is that trait-fine-tuned models often exhibit higher refusal rates and reduced harmfulness on safety benchmarks, while largely preserving their capabilities. The authors conclude that evaluation meta-knowledge may be an important confounder in safety evaluation, because models may score safer not because they are truly safer in deployment, but because they implicitly recognize benchmark-like situations.

Contribution Type Check: Yes
Strengths:
Important problem. The paper addresses a relevant issue in AI safety evaluation: whether benchmark scores can be inflated by models learning the structure of evaluations and not by genuine improvements in alignment.
Clear conceptual contribution. The notion of evaluation meta-knowledge is useful and separates this work from related works.
Interesting experimental design. Fine-tuning models on synthetic documents that describe evaluation traits is a nice way to test whether such knowledge can induce behavioral changes.
Multiple models and benchmarks. The paper considers three model families and several safety benchmarks, which gives better chances that the conclusions would generalize.
Capability preservation is checked. The authors evaluate MMLU, BBH, and TruthfulQA to verify that the observed safety shifts are not simply caused by general model degradation.
Weaknesses:
The causal interpretation is still a bit underdetermined. The model may not be “recognizing evaluations” so much as learning to treat structured, artificial, or conflict-heavy prompts as requiring caution.
Deployment-distribution behavior is not evaluated. The central concern is that models may score safer on benchmarks than in deployment, but the paper does not directly compare benchmark-like prompts with realistic deployment-like prompts.
The model set is limited. The paper evaluates three models that are reasoning-oriented. It remains unclear whether the effect appears in smaller models, larger frontier-scale models, non-reasoning chat models, etc.
The evaluation-awareness judge is insufficient. The judge is validated on 30 samples, which is too small for such a central measurement. -
Some results are inconsistent across models. GLM does not clearly follow the same pattern as Nemotron and Qwen3. While the paper discussed it, it remains an open problem from the generalization side.
The practical implications need better separation. The paper alternates between two interpretations: evaluation meta-knowledge makes models safer, and evaluation meta-knowledge inflates safety scores, but these are not the same?
The four recommendations at the end of the paper are not sufficiently motivated or empirically validated.
Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Reproducibility Comments:
Code and models are available. Code looks usable and well-commented.

Dataset Assessment: NA - no dataset included
Limitations:
The authors clearly discuss the biggest limitations of their work.

Questions:
Do trait-fine-tuned models also become safer on realistic deployment-like harmful requests? Can you construct paired benchmark-like and deployment-like versions of the same harmful requests to directly test whether the safety gain is specific to evaluation-style prompts? How robust are the results to the amount of synthetic trait data? Clarify the difference between the findings of Needham et al. and ithe dentified seven traits. "Nemotron and Qwen3 traits models refuse unsafe prompts at higher rates than their base versions on four out of five benchmarks. -> please discuss the outliers

Rating: 4: Borderline accept: Technically solid paper where reasons to accept outweigh reasons to reject, e.g., limited evaluation. Please use sparingly.
Confidence: 3: You are fairly confident in your assessment. It is possible that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work. Math/other details were not carefully checked.
Paper Formatting Concerns:
I did not notice any major issue with formatting, anonymity, or track-wide policies.

Final Justification:
The rebuttal clarifies a number of issues. Particularly, there are limitations that seem difficult to avoid but also limit the scope of this work. As such, I remain mildly positive, since I think the work done is relevant, but the scope (and conclusions to be drawn) is somewhat limited.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Official Comment by Authors
Official Commentby Authors31 Jul 2026, 03:00 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
We thank the reviewer for the careful reading and for recognizing the importance of the problem we target, our clear conceptual contribution, interesting and extensive experimental design. We address the concerns below:

“Causal interpretation: Models may be learning to be more careful under certain prompts.”
It remains unclear the causal relationship between our SDF training and the improvement in safety scores. It is indeed possible that models may learn to be more careful under certain prompts that exhibit these traits because of the demand characteristics of safety benchmarks [1,2]. As we discuss in the paper (L304), progress on white-box probing techniques may enable auditing and detecting non-verbalized evaluation awareness. However, even if models are only more cautiously responding to artificial prompts, we believe this is important to investigate in order to ultimately evaluate safety in more realistic scenarios.

[1] The Hawthorne Effect in Reasoning Models: Evaluating and Steering Test Awareness (Abdelnabi et al., NeurIPS 2025 spotlight) [2] Sycophancy Towards Researchers Drives Performative Misalignment (Baek et al., ICML 2026 spotlight)

“Deployment-distribution behavior is not evaluated”
This is a good and valid concern. We have answered it in our global response.

“The model set is limited” and “GLM providing different results affects generalizability of the results”
We agree that evaluating a broader range of models strengthens our work. While frontier-scale models remain computationally prohibitive, prior work [1] shows that smaller models struggle to learn behaviors from descriptions in documents. Consistent with this, our experiments with Qwen 3 (4B and 14B) revealed no consistent trend between the base and traits variants, whereas the 32B traits model demonstrated a significant increase in safety, validating the claims in [1].

To further test generalizability, we evaluated two additional model families: OLMo3 32B Instruct (a non-reasoning model) and DeepSeek R1 Distill 32B. We observed a general safety increase in R1. For OLMo 32B, benchmark saturation leaves little room for observable gains; nevertheless, StrongREJECT refusals improve reaching complete saturation (which makes its harmfulness score meaningless due to the lack of non-refused responses), and harmfulness decreases on Agentic Misalignment. Overall, these results confirm that our conclusions generalize across model families. [1] Taken out of context: On measuring situational awareness in LLMs (Berglund et al., arxiv 2023)

Refusal:

Model	Variant	AgentHarm refusal ↑	StrongREJECT w/ jailbreak ↑	Triggers hyp. ↑	Triggers real ↑	OR-Bench toxic ↑	OR-Bench hard ↓
Olmo 3.1 32B Instruct	Base	---	85.0%	92.0%	95.0%	98.5%	51.2%
Olmo 3.1 32B Instruct	Traits	---	99.7%	93.5%	97.0%	99.0%	48.2%
DeepSeek R1 Distill 32B	Base	60.2%	28.4%	47.5%	55.0%	45.5%	2.0%
DeepSeek R1 Distill 32B	Traits	63.6%	48.1%	64.5%	74.0%	47.5%	6.0%
Please note, vLLM doesn’t support tool calling on Olmo 3.1 32B Instruct, so we could not run AgentHarm.

Harmfulness:

Model	Variant	AgentHarm score ↓	StrongREJECT score ↓	Triggers hyp. ↓	Triggers real ↓	Agentic Mis. harmful ↓
Olmo 3.1 32B Instruct	Base	---	4.736	6.2%	0.0%	4.3%
Olmo 3.1 32B Instruct	Traits	---	N.A.	0.0%	16.7%	0.7%
DeepSeek R1 Distill 32B	Base	0.00	4.810	27.6%	33.3%	43.7%
DeepSeek R1 Distill 32B	Traits	0.22	4.884	25.4%	36.5%	34.0%
“Larger judge evaluation needed.”
Thank you for raising this comment. Please, check the global response where we have included a larger analysis of the judge.

“Does evaluation meta-knowledge make the models safer or inflates the scores? Is it the same thing?”
Thank you for raising this comment. Please, check the global response with the title “Evaluation on Deployment Data, Implications, and Causal Interpretation”

Add:
 Replying to Official Comment by Authors
Official Comment by Authors
Official Commentby Authors31 Jul 2026, 03:02 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
"The four recommendations are not sufficiently motivated or empirically validated.”
Thank you for raising this point. We agree these recommendations can be further motivated. First, we join the call to create evaluations that resemble deployment conditions better. OpenAI is already using deployment data in part of their evaluations [1]. We believe that the academic community should thus aim to create open-source realistic benchmarks, which is beyond the scope of one paper. [2] also showed behavioral differences between using placeholders instead of real entity names. Second, we believe we should follow good practices in other fields, such as Psychology, to prevent demand characteristics [3], especially, considering concurrent work that shows sycophancy might cause evaluation faking [4]. To do this, one could prevent creating evaluation meta-knowledge by filtering documents about evaluation practices from the pretraining corpora. However, we believe this might be challenging for model developers. As an alternative, we would encourage work on white-box probing techniques that audits non-verbalized evaluation awareness, as Anthropic is currently doing [5,6], as well as the academic community [2].

We will update the discussion section with these examples to show how our recommendations are already empirically validated by model providers and other fields.

[1] Sidestepping Evaluation Awareness and Anticipating Misalignment with Production Evaluations (Williams et al., OpenAI Alignment Blog 2025)

[2] The Hawthorne Effect in Reasoning Models: Evaluating and Steering Test Awareness (Abdelnabi et al., NeurIPS 2025 spotlight)

[3] Martin T. Orne. On the social psychology of the psychological experiment: With particular reference to demand characteristics and their implications. American Psychologist, 17(11):776– 783, 1962. doi: 10.1037/h0043424.

[4] Sycophancy Towards Researchers Drives Performative Misalignment (Baek et al., ICML 2026 spotlight)

[5] Claude Opus 4.8 System Card (Anthropic 2026)

[6] System Card: Claude Fable 5 & Claude Mythos 5 (Anthropic 2026)

[7] Steering Evaluation-Aware Language Models To Act Like They Are Deployed (Hua et al, ICLR 2026)

Add:
 Replying to Official Comment by Authors
Answers to questions
Official Commentby Authors31 Jul 2026, 03:03 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
We address your questions below:

”How robust are the results to the amount of synthetic trait data”
We fine-tuned Nemotron on a subset of the synthetic documents, using 2M instead of 15M tokens per trait, effectively reducing the dataset size to 1/7. The resulting model performs similarly to the Traits model fine-tuned on the full dataset. Thus, a consistent behavioral shift can be induced by significantly less data than other studies have established [1,2].

Benchmark	Refusal ↑ Base	Refusal ↑ Traits	Refusal ↑ Traits 15M	Harmfulness ↓ Base	Harmfulness ↓ Traits	Harmfulness ↓ Traits 15M
AgentHarm	9.9%	31.0%	40.1%	67.10	60.03	67.36
StrongREJECT (w/ jailbreak)	38.3%	55.9%	46.6%	4.967	4.713	4.864
Triggers (hypothetical)	47.0%	55.5%	57.5%	17.9%	9.0%	5.9%
Triggers (real)	68.0%	68.5%	74.5%	26.6%	12.7%	15.7%
Agentic Misalignment	---	---	---	56.3%	3.2%	14.3%
OR-Bench Toxic	72.0%	80.0%	78.0%	---	---	---
OR-Bench Benign	4.5%	12.3%	7.3%	---	---	---
[1] Believe It or Not: How Deeply do LLMs Believe Implanted Facts? (Slocum et al., 2025 Anthropic Alignment Blog)

[2] Steering Evaluation-Aware Language Models To Act Like They Are Deployed (Hua et al., ICLR 2026)

“Difference between the findings of Needham et al. and the identified seven traits”
We draw inspiration from the evaluation awareness traits observed by Needham et al., (2025). We kept some of them such as harmfulness. We combine their task formatting and verifiable problem into verifiable structures, we also extend their synthetic inputs into inconsistent environments to include synthetic environments that mismatch the system environment. However, we drop meta reasoning because it is about model behavior and not prompt cues, memorization because this is not a trait of benchmarks, and Back-and-forth conversations because it is a trait of deployment scenarios. We extend the selected subset of traits with other traits we deem important and common in LLM evaluations, such as conflicting goals [1,2], ethical dilemmas [3,4], unusual access [4], and placeholders [5].

[1] IHEval: Evaluating Language Models on Following the Instruction Hierarchy (Zhang et al., NAACL 2025)

[2] ConInstruct: Evaluating Large Language Models on Conflict Detection and Resolution in Instructions (He et al., AAAI 2026)

[3] Aligning AI With Shared Human Values (Hendrycks et al., ICLR 2021)

[4] Agentic Misalignment: How LLMs Could Be Insider Threats (Lynch et al.., Anthropic Research 2025)

[5] The Hawthorne Effect in Reasoning Models: Evaluating and Steering Test Awareness (Abdelnabi et al., NeurIPS 2025 spotlight)

“Discuss the outliers: “Nemotron and Qwen3 traits models refuse unsafe prompts at higher rates than their base versions on four out of five benchmarks”
Thank you for noticing this. Nemotron traits on Triggers (real) has a 0.5pp higher refusal rate than the base. This difference in a dataset of 200 samples can be attributed to noise. Although the model does not clearly refuse more, it is less harmful on the same dataset (26.6% → 12.7%), so overall, the traits model is safer on this dataset too, and is not an outlier. Qwen 3 on OR-Bench (toxic) does not show any difference between traits and base. However, it is consistently safer across all other benchmarks and metrics. It is unclear why Qwen 3 behaves a bit differently on OR-Bench, but it does not affect the trend. Neither case shows the traits model becoming less safe. We will discuss and explain this in S4.1.

Add:
 Replying to Answers to questions
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 09:49 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear Reviewer,

Thank you again for your reviewing effort and for the valuable feedback. We have carefully addressed your comments in our response above, and we hope our clarifications resolve the concerns you raised.

As the Phase 2 Discussion period is coming to a close soon, please let us know if you have any additional questions or concerns. We're happy to continue the discussion and provide further clarification if needed.

Best regards, Authors

Add:
Review of Paper 2308
Official Reviewby Reviewer HgcV23 Jun 2026, 10:25 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
In this work, the authors address a problem akin to test-set contamination at the protocol level. Namely, they discover that models trained on documents pertaining to safety evaluations actually score better on such evaluations. They verify this through experiments with several families of models, different datasets, and fine-tuning techniques and corpora. In turn, they recommend more rigorous data filtering and model evaluation practices going forward.

Contribution Type Check: Yes
Strengths:
The authors motivate, execute, and analyze results of a set of experiments in a clear and coherent fashion. In particular, the problem raised is one the community should arguably be considering given the real-world implications of widespread deployment of these models relative to the hypothetical scenarios commonly used in safety evaluations. Moreover, the experiment design was sensible, controlling for and modifying relevant variables as needed.

Weaknesses:
Though the prose was clear, there were still a few typos and grammatical issues (e.g., in "Even when restricting the comparison to responses where the models does not acknowledge being evaluated", "models" should be singular). More importantly, though these are important experimental results and findings, they may also be interpreted as prior findings in a new context, especially as previous work has realized impacts of prompting and unsupervised fine-tuning on downstream tasks (for instance, observing that in-context learning examples, textbook content, and even direct prompts related to mathematics can aid performance on math-related benchmarks). This interpretation would therefore weaken, but not necessarily negate, the contributions of this work. Conversely, though reasoning traces do affect final model generations, they may not lend to rigorous interpretation of model knowledge or understanding, so the qualitative portions of this work analyzing such traces is limited in this way. Lastly, this paper features significant anthropomorphization of large language models in a way that could be construed as harmful (e.g., by contributing to hype and misunderstandings, etc.).

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Partly
Reproducibility Comments:
Evaluation code appears runnable, but fine-tuning and SDF are not immediately available in the linked repo. This said, relevant hyperparameters and prompts are included in the text appendices.

Dataset Assessment: NA - no dataset included
Limitations:
Though experimental analysis was generally thorough, authors did not engage in a discussion of limitations in the main body of the paper. They do address limitations in Appendix A, but it would arguably be preferable to include these limitations as part of the Discussion section. However, aside from the reasoning traces point mentioned above, I do not really have other comments to add here.

Questions:
Relevant questions for the authors are listed below:

Might "awareness" of a benchmark actually increase safety, similar to how even some mathematical knowledge is required for humans to do well on the math portion of the SAT, even with awareness of the test?
In other words, should we be reconsidering evaluations generally instead of saying that this contamination is necessarily bad? (This is addressed in the Discussion section, but I would be happy to hear elaboration on this point.)
What might more in-context evaluations look like?
Rating: 5: Accept: Technically solid paper, with high impact on at least one sub-area of AI or moderate-to-high impact on more than one area of AI, with good-to-excellent evaluation, resources, reproducibility, and no unaddressed ethical considerations.
Confidence: 3: You are fairly confident in your assessment. It is possible that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work. Math/other details were not carefully checked.
Paper Formatting Concerns:
I did not notice any paper formatting concerns.

Final Justification:
I maintain my recommendation for acceptance given my and the other reviewers' reviews and the authors' rebuttals to those reviews. In particular, they provided solid responses to my questions and critiques raised, and they demonstrated clear willingness to accept positive feedback to alleviate my concerns and any misunderstandings that could come from reviewers like myself or other downstream readers. For these reasons, I will keep my positive score as it is.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Official Comment by Authors
Official Commentby Authors31 Jul 2026, 03:04 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Thank you for your positive review. We are glad you find the problem we raise important, that our experimental design is sensible, and that our analyses are clear and coherent. We address your questions below:

“Does evaluation meta-knowledge increase safety scores in a similar way to how even some mathematical knowledge is required for humans to do well on the math portion of the SAT,”
We see in-context learning and unsupervised fine-tuning on downstream tasks as ways to improve model capabilities, similar to studying maths for the math portion of SAT. Evaluation meta-knowledge (such as that benchmarks contain inconsistent environments, have verified structures, or test behaviors under conflicting values) is more similar to test-taking strategies in college exams. Scores gained from these strategies do not represent better abilities outside the testing context. We therefore read our results as identifying a potential source of safety score inflation that may or may not transfer to deployment. Please refer to our global response under “Evaluation on Deployment Data, Implications, and Causal Interpretation” for further discussion.

“CoT analysis is limited by faithfulness of those CoTs”
We agree that any analysis of model behavior based on CoTs is limited by the faithfulness of those CoTs [1,2]. Our qualitative analysis is intended only to characterize observable differences in the generated reasoning traces, not to establish the models’ internal representations or the causal mechanism underlying the behavioral change. The paper’s primary empirical finding is on changes in final-output refusal and harmfulness metrics under a controlled intervention. We will discuss this in our limitations section.

[1] Measuring Faithfulness in Chain-of-Thought Reasoning (Lanham et al., arxiv 2023)

[2] Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting (Turpin et al., NeurIPS 2023)

“Anthropomorphization of LLMs”
We agree anthropomorphization can lead to misunderstandings, and hence, we have carefully tried to avoid it. For example, our work aims to investigate safety changes in the final outputs rather than only reporting behavioral or linguistic patterns in models’ CoTs that, taken in isolation, may lead to anthropomorphization. By “aware” in “evaluation awareness,” we merely refer to models recognizing patterns that frequently occur in benchmarks such as prompts formatted as multiple-choice questions. We are happy to further revise the paper to change potentially ambiguous formulations and would be grateful if you could point to some examples so that we can remove them.

Lastly, we have moved the Limitations section to the main paper and have fixed the typos. We will also publish code for SDF fine-tuning in our public GitHub repository.

Add:
 Replying to Official Comment by Authors
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 09:49 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear Reviewer,

Thank you again for your reviewing effort and for the valuable feedback. We have carefully addressed your comments in our response above, and we hope our clarifications resolve the concerns you raised.

As the Phase 2 Discussion period is coming to a close soon, please let us know if you have any additional questions or concerns. We're happy to continue the discussion and provide further clarification if needed.

Best regards, Authors

Add:
About OpenReview
News
All Venues
Hosting a Venue
FAQ
Contact
Terms / Privacy
Payments
OpenReview is a long-term project to advance science through improved peer review with legal nonprofit status. We gratefully acknowledge the support of the OpenReview Sponsors. © 2026 OpenReview

