# JudgeBreak: Is Taste Hidden in the Layers? Stress-Testing Reward Models and LLM Judges with Representation-Based Subjective Evaluation

- Page: https://openreview.net/forum?id=PqcNF2LxM9
- Venue: Submitted to NeurIPS 2026 Evaluations and Datasets Track
- Paper licence: CC BY 4.0
- Reviews: CC BY 4.0, OpenReview

**authors:** Vanya Bannihatti Kumar, Anish Narang, Mayank Anand, Akhil Eppa, Divyanshu Goyal

**abstract:** Reward models and LLM judges are the default for text evaluation, yet linear
probes on LLM hidden states, a far simpler alternative remain overlooked. We
introduce JudgeBreak, a benchmark of 95 evaluation settings spanning creative
writing, summarization, safety, 10 languages, and 33 writing genres. Hidden-state
probes with cross-validated layer selection on Qwen3-32B achieve 78.1% mean
pairwise accuracy versus 70.1% for the best reward model or zero-shot GPT-5.4
judge, winning 43 of 95 settings. A DSPy-optimized GPT-5.4 judge narrows the
gap on some tasks but remains order-sensitive and still trails probes on the hardest
creative and specialized domains. Gains are largest where external judges fail most:
on expert-annotated creative writing, probes reach 96% per-dimension accuracy
while reward models are systematically inverted at 11–15%, preferring lower-
quality text across all 14 dimensions, an 80-point gap suggesting RLHF-trained
signals can anti-correlate with expert aesthetic judgment. On specialized domains
like academic review and advertising copy, probes similarly dominate (85% vs.
57%). Two factors explain these results. First, domain proximity: reward models
encode a narrow quality signal shaped by their training distribution, whereas probes
recover broader concepts from internal representations. Layer selection is crucial,
improving accuracy by 8 points on average and generalizing across six models from
four families (7B–32B), though selected layers do not transfer across architectures.
Second, label coherence: when annotators disagree about quality, all methods
plateau near chance, cross-cultural data from PRISM and creativity criteria from
Chatbot Arena both cap at 57%. Together, these findings show that text quality is
often more recoverable from internal representations than from external evaluators,
especially for subjective and domain-specialized tasks.

**review mode:** Double-blind (default; anonymized submission)

**primary area:** LLMs, ai_4_creatives

**contribution type:** evaluation_methodology_and_metrics

**TLDR:** JudgeBreak stress-tests text-quality evaluation and finds that hidden-state readouts often outperform reward models and LLM judges on subjective or domain-specialized tasks, while label incoherence limits all evaluators.

## Decision, by Program Chairs, Sep 24 2026

**title:** Paper Decision

**decision:** Reject

**metareview:** This paper introduces JudgeBreak, a benchmark of 95 evaluation settings that tests whether hidden-state probes can outperform reward models and LLM judges for text quality evaluation. Overall, the reviewers agree that the research question is important and underexplored, and that the paper delivers striking evidence: hidden-state probes recover a true quality signal even where reward models systematically fail. Reviewers also value the label coherence framing, which helps separate evaluator failure from genuine disagreement in human labels. However, the main concerns include the benchmark's limited novelty, since it mainly aggregates existing datasets rather than contributing new ones. Reviewers also flag incomplete reproducibility, as some data and code are not released. Some reviewers question how much the headline result depends on a small subset of tasks rather than holding broadly across the benchmark. Finally, reviewers describe the presentation as unclear, with results buried in averaged tables and key terms introduced before they are explained.

**final justification:** The authors have made considerable efforts to address the reviewers' concerns during the rebuttal period, which resolved the majority of the reviewers' concerns. What remains unresolved is that "the benchmark's limited novelty, since it mainly aggregates existing datasets rather than contributing new ones," which still remains unconvincing.

## Meta Review, by Area Chair UKeD, Jul 22 2026

**metareview:** This paper introduces JudgeBreak, a benchmark of 95 evaluation settings that tests whether hidden-state probes can outperform reward models and LLM judges for text quality evaluation. Overall, the reviewers agree that the research question is important and underexplored, and that the paper delivers striking evidence: hidden-state probes recover a true quality signal even where reward models systematically fail. Reviewers also value the label coherence framing, which helps separate evaluator failure from genuine disagreement in human labels. However, the main concerns include the benchmark's limited novelty, since it mainly aggregates existing datasets rather than contributing new ones. Reviewers also flag incomplete reproducibility, as some data and code are not released. Some reviewers question how much the headline result depends on a small subset of tasks rather than holding broadly across the benchmark. Finally, reviewers describe the presentation as unclear, with results buried in averaged tables and key terms introduced before they are explained.

**final justification:** The authors have made considerable efforts to address the reviewers' concerns during the rebuttal period, which resolved the majority of the reviewers' concerns. What remains unresolved is that "the benchmark's limited novelty, since it mainly aggregates existing datasets rather than contributing new ones," which still remains unconvincing.

## Official Review, by Reviewer ejHR, Jun 26 2026

**title:** Review of Submission 3145

**summary:** This paper introduces a probing evaluation paradigm for improving preference modeling. The authors train a variety of probes (steering vector, PCA, linear, and MLP) on a frozen LLM to get scalar preference rewards. They compare their approach to the traditional LLM-as-a-Judge and reward models. They show improved performance in many of the 95 tasks that are evaluated on.

**contribution type check:** Yes

**strengths:** - I like the idea of applying probes to hidden states for preference modeling. A lot of modern ML research simply uses last layer embeddings or tokens and doesn't look beyond that. Many recent papers (and many old papers!) have shown that there is a lot of rich signal in the intermediate layers and hidden states. So this paper is on a strong and promising direction. 
- To my knowledge, applying probes for preference modeling is underexplored.

**weaknesses:** - The choice to average all results in Table 2 makes it difficult to see what models do better on which datasets. As you mention in line 163, the "[the] average hides an important split: reward models remain competitive on standardized preference tasks, while hidden-state readouts dominate subjective and domain-specialized tasks". I would rather see that claim in the table. Additionally, the results you discuss in in Sections 3.2 are also obscured by the average. Overall, the lack of visibility into the fine-grained results is detrimental.
- The most striking result of the paper is arguably that hidden-state probes drastically outperform judges for TTCW creative judges. However, the Section 3.3 which discusses this result barely gets into the details. Why is the difference so drastic? Is there prior work that shows the poor performance of judges for this task? You should do the due diligence to convince readers that it is not an error in the results.
- You mention training linear probe and MLP, but I can't find any details on how this was done in the main text or appendix.
- Parts of the paper, such as the introduction, are hard to follow due to lack of references and naming concepts before they are properly introduced.

**ethical concerns:** No or very minor ethics concerns only

**ethical comments:** - You mention that you do cross-validation to find the best layer. Which layers were best? You could reference some recent literature that investigates intermediate layer representation quality, e.g. Jin, Mingyu, et al. "Exploring concept depth: How large language models acquire knowledge and concept at different layers?." and related works.
- Why do you not discuss other literature that trains probes? e.g. Radharapu, Bhaktipriya, et al. "Calibrating LLM Judges: Linear Probes for Fast and Reliable Uncertainty Estimation." I don't think the other literature weakens your novelty, but its worth a discussion.

**reproducibility:** No

**reproducibility comments:** No code is provided, though they say it will be available at rebuttal time. Regardless, the idea seems straightforward enough to reproduce if someone wanted to.

**dataset assessment:** NA - no dataset included

**limitations:** yes

**questions:** Questions
- You mention that you do cross-validation to find the best layer. Which layers were best? You could reference some recent literature that investigates intermediate layer representation quality, e.g. Jin, Mingyu, et al. "Exploring concept depth: How large language models acquire knowledge and concept at different layers?." and related works.
- Why do you not discuss other literature that trains probes? e.g. Radharapu, Bhaktipriya, et al. "Calibrating LLM Judges: Linear Probes for Fast and Reliable Uncertainty Estimation." I don't think the other literature weakens your novelty, but its worth a discussion.
- Why only try one external judge, GPT? The results would be more convincing with others.

Minor Comments:
- (suggestion) in Figure 1 in the middle column, each row should have "Reward Models", "Hidden-State" and "LLM Judges" in the same order. It's more confusing to swap them in each row
- (suggestion) It would be nice to have dataset samples in the Appendix.
- Table 2 is too long and runs over the right-side margin.

Missing References:
 - WritingPreferenceBench on line 75 needs a citation
- The paragraph from lines 47-59 needs many more references. FsfairX, UltraFeedback, RINOBench are mentioned without explanation or citation.
- The paragraph from lines 60-71 needs citations for TTCW and PRISM.
 - No references for steering vectors until section 5.
- All of the above missing references seem to indicate you should move Section 5 to earlier to help the flow and readability.

Confusing Terminology
- What is "staged workflow" in line 72. I'm not familiar with this terminology and it is not mentioned anywhere in the paper.
- What is "scalar evaluators" in line 70? Is this just an evaluation method that returns a scalar? This sentence is nearly identical to line 193, the only other mention of "scalar evaluator"
- What is "heterogeneous preference aggregation" in line 69. This is the only mention of "aggregation" in the paper.
- You call Qwen-72B a "judge" in line 173, but everywhere else in the paper it is referred to a "hidden state probe". This is confusing because you have been using the "judge" terminology for LLM-as-a-Judge GPT-5.4.


Note to Authors:
In it's current form, I am recommending a borderline reject. However, if my feedback is fully addressed (especially improving the presentation of results in the tables, and the suggested experiments), then I would be willing to raise it. I am also anticipating the release of the code which I plan to look at.

**rating:** 4

**confidence:** 3

**paper formatting concerns:** N/A

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** All of my main issues were resolved. The main ones in particular were: confusing introduction due to lack of references, averaging in tables that obscured results, lack of critical analysis on certain results, and missing details about training. These were all addressed thoroughly by the authors. I am raising my score from 3 to 4.

### Official Comment, by Authors, Aug 03 2026

**comment:** Thank you for the thorough review of our paper!

> The choice to average all results in Table 2 makes it difficult to see what models do better on which datasets. As you mention in line 163, the "[the] average hides an important split: reward models remain competitive on standardized preference tasks, while hidden-state readouts dominate subjective and domain-specialized tasks". I would rather see that claim in the table. Additionally, the results you discuss in in Sections 3.2 are also obscured by the average. Overall, the lack of visibility into the fine-grained results is detrimental.

We agree that the aggregate numbers in Table 2 obscure the regime-level split that drives our main claim. We will restructure Table 2 and the accompanying discussion in Sections 3.1–3.2 around three explicit blocks: standardized preference tasks, subjective/domain-specialized tasks, and heterogeneous preference tasks. Each block will report the best hidden-state method and best external evaluator side by side, followed by dataset-level rows.

Concretely, the revised table will make the following results directly visible:

 - Standardized preference tasks: external evaluators remain competitive or best on several tasks. For example, FsfairX reaches 0.900 on UltraFeedback versus 0.720 for the best hidden-state readout; Skywork reaches 0.987 on RewardBench Safety versus 0.953; and Skywork reaches 0.900 on M-RewardBench versus 0.785.
 - Subjective/domain-specialized tasks: hidden-state readouts have the largest advantages. They reach 0.955 versus 0.383 for the best zero-shot external judge on TTCW, 0.893 versus 0.540 on RINoBench, 0.720 versus 0.660 on ICLR review quality, and 0.800 versus 0.733 on WritingPreferenceBench. On the advertising tasks summarized in the main text, the corresponding comparison is approximately 0.85 versus 0.57.
 - Heterogeneous preference tasks: no method is consistently strong. The best result is 0.570 on PRISM and 0.647 on Arena Creative, substantially below performance on the more coherent standardized or specialized tasks.

We will also add a column naming the winning method—SV/PCA/LP/MLP or Skywork/ArmoRM/FsfairX/GPT-5.4—for each dataset. This will make the domain-proximity pattern legible from the main table rather than requiring readers to reconstruct it from the appendix.

#### Official Comment, by Authors, Aug 03 2026

**comment:** >The most striking result of the paper is arguably that hidden-state probes drastically outperform judges for TTCW creative judges. However, the Section 3.3 which discusses this result barely gets into the details. Why is the difference so drastic? Is there prior work that shows the poor performance of judges for this task? You should do the due diligence to convince readers that it is not an error in the results.

We agree that the TTCW result requires substantially more analysis. We will expand Section 3.3 to include quantitative sanity checks, prior evidence, and matched qualitative examples.

First, this result is reproduced across multiple evaluator families rather than arising from one anomalous baseline. On the 14 TTCW dimensions, Qwen3-32B readouts obtain 0.941 with SV, 0.941 with PCA, 0.936 with LP, and 0.955 with MLP. By comparison, Skywork, ArmoRM, and FsfairX obtain 0.181, 0.175, and 0.099, respectively, while zero-shot GPT-5.4 obtains 0.383. The reward-model results are not merely close to chance: reversing their preference direction would yield 0.819, 0.825, and 0.901, indicating systematic anti-correlation with the expert labels rather than random noise.

The pattern also persists with a substantially larger generative judge. Under an equal 50-example budget, Qwen-72B obtains 0.424 zero-shot and 0.369 after fine-tuning, while the best Qwen3-32B hidden-state readout obtains 0.989. Prompt optimization helps GPT-5.4, but does not eliminate the gap: the DSPy-optimized judge reaches 0.831 in the canonical ordering and 0.774 after swapping candidate order, compared with approximately 0.95–0.96 for the hidden-state methods. Its mean verdict consistency under swapping is 0.867. We will distinguish clearly between the severe reward-model inversion and the smaller, but still substantial, failure of optimized generative judges.

Second, the original TTCW paper evaluated LLMs as automated assessors and reported that none of the tested assessors positively correlated with the expert judgments. Our results therefore reproduce and extend a previously documented limitation: we compare additional contemporary judges and reward models, while showing that the relevant signal remains recoverable from internal representations.

Third, we will add concrete matched examples. For Maintenance, Hvidovre, experts unanimously judged the professional story positively for literary-device use, structural flexibility, originality in thought, originality in theme, and rhetorical complexity. The story represents postpartum disorientation indirectly through the switched child, the repeated question “Did you see my kid?”, the surreal scene of bleeding mothers whitewashing the hospital, and images such as “The red and the white couldn’t agree.”

The generated version explains the protagonist’s emotions directly and repeatedly uses conventional formulations such as “Laura’s heart shattered into pieces” and “the fragility of life.” All three experts rejected this version for literary-device use, originality in form, originality in theme, rhetorical complexity, and character development. The experts specifically identify clichés, explicit emotional exposition, and the removal of interpretive ambiguity. Thus, the two versions may be similarly fluent at the surface level while differing sharply on the criterion-specific literary properties TTCW measures.

These examples are consistent with the following interpretation: **generic preference evaluators may favor explicit affect, conventional resolution, and immediately legible coherence, whereas TTCW experts reward subtext, productive ambiguity, structural risk, and dimension-specific literary technique**. We agree that the current paper presents this interpretation too causally. We will replace language such as “two factors explain” with “the results are consistent with” and present the examples as evidence for a hypothesis rather than proof of mechanism.

##### Official Comment, by Authors, Aug 03 2026

**comment:** > You mention training linear probe and MLP, but I can't find any details on how this was done in the main text or appendix.

We agree, and will add a complete “Probe Training Details” subsection to Appendix A.

For both probes, the language model remains frozen. We extract the final non-padding token representation from the candidate text at each candidate layer. Layer selection is performed using 5-fold cross-validation exclusively on the training split, after which the selected layer is fixed before held-out test evaluation.

Each preference pair contributes two pointwise training examples: the preferred candidate receives label 1 and the dispreferred candidate label 0. Representations are standardized using a StandardScaler fitted only on the training representations. At evaluation time, the two candidates are scored independently and the pair is counted as correct when

$$
P(y=1 \\mid h_{\\mathrm{preferred}}) > P(y=1 \\mid h_{\\mathrm{dispreferred}})
$$

The linear probe is logistic regression with:

L-BFGS optimization;
C=1.0;
a maximum of 5,000 iterations; and
predicted preferred-class probability as the scalar score.

The MLP probe has architecture

$$
d_{model}→256→64→2,
$$

with ReLU activations, Adam optimization, a maximum of 1,000 iterations, early stopping, a 15% validation fraction, and random seed 42. No language-model weights are updated.

We will also add a table listing the selected layer for each dataset and readout. The main observation is not that one fixed layer is universally best: the selected layers vary across tasks and model architectures, and Section 4.3 finds that the layer-selection procedure transfers across models while the absolute selected index does not. We will connect this result to prior layer-wise probing work such as Jin et al., which finds that the depth at which a concept is most decodable varies with its complexity

##### Official Comment, by Authors, Aug 03 2026

**comment:** > Parts of the paper, such as the introduction, are hard to follow due to lack of references and naming concepts before they are properly introduced.


We agree. The introduction currently uses dataset names, evaluator families, and several analytical terms before defining them, while many of the corresponding citations appear only in Sections 2 or 5.

We will revise the organization in four ways.

First, we will add a short positioning subsection immediately after the motivation that defines the three evaluator families before presenting any results:

reward models: supervised models that map a candidate response to a scalar preference score;
generative LLM judges: prompted models that compare candidates or produce evaluation judgments; and
representation-based readouts: SV, PCA, linear, or MLP functions applied to frozen hidden states.

Second, every dataset and baseline will be cited at first mention. This includes FsfairX, UltraFeedback, RINoBench, TTCW, PRISM, WritingPreferenceBench, steering vectors, RepEval, and prior trained-probe work. We will move the most directly relevant material from Section 5 earlier so that readers see the relationship to representation engineering and hidden-state evaluation before our contributions are stated.

Third, we will replace or define the terminology identified by the reviewer:

“staged workflow” will become “practical model-selection workflow”;
“scalar evaluator” will be defined once as “a method assigning each candidate a scalar quality score”;
“heterogeneous preference aggregation” will become “a target that pools different annotators or latent quality criteria into one label”; and
Qwen-72B will consistently be called a “generative judge,” never a hidden-state probe.

Fourth, we will expand the related-work discussion of trained probes. In particular, we will discuss Radharapu et al., who use linear probes over judge hidden states to estimate calibrated uncertainty. Their goal is complementary to ours: they predict when a generative judge is reliable, whereas JudgeBreak scores candidate-text representations directly and tests whether these scores recover human preferences when external evaluators fail.

##### Official Comment, by Authors, Aug 03 2026

**comment:** > You mention that you do cross-validation to find the best layer. Which layers were best? You could reference some recent literature that investigates intermediate layer representation quality, e.g. Jin, Mingyu, et al. "Exploring concept depth: How large language models acquire knowledge and concept at different layers?." and related works.

We agree that reporting the layer-selection procedure without reporting the selected layers is insufficient. We will add a table containing the selected layer for every dataset and readout, together with the corresponding cross-validation performance.

For the TTCW analysis, selected layers span **L2--L27**, with a median of **L14** and a mean of **L13.0** across the 19 expert--criterion settings. The selections are distributed across L2 (5 settings), L9 (3), L14 (5), L18 (2), L23 (1), and L27 (3), rather than concentrating at a single depth. For example, world building for expert E3 reaches **94.4% at L2**, language proficiency and literary devices for E9 reaches **94.4% at L23**, and narrative pacing and originality in thought for E9 each reach **94.2% at L14**.

The selected layer can also differ for the same criterion under different expert targets. Narrative pacing selects L9 for E3 but L14 for E9; narrative ending selects L14 for E3 but L2 for E9; and character development selects L2 for E3 but L27 for E9. Thus, our results do not identify a universal "creativity layer." Instead, the most decodable representation depends on the specific criterion and preference target.

We will relate this result to Jin et al.'s concept-depth analysis, which similarly studies how the layer at which information is most decodable depends on the target concept. Our evidence supports the broader conclusion that layer-wise representation quality is task-dependent. However, we will avoid claiming that more subjective or complex criteria necessarily occur deeper in the model: TTCW contains high-performing settings at both early and later layers, including 94.4% accuracy at both L2 and L23.

We will also clarify that all selections are performed using training-fold validation only, before evaluation on the held-out test data.

##### Official Comment, by Authors, Aug 03 2026

**comment:** > Why do you not discuss other literature that trains probes? E.g., Radharapu et al., “Calibrating LLM Judges: Linear Probes for Fast and Reliable Uncertainty Estimation.”

Thank you for pointing us to this closely related work. We agree that it should be discussed and will add it to the hidden-state evaluation subsection.

Radharapu et al. train linear probes on the hidden states of reasoning judges to estimate calibrated uncertainty about the judge’s prediction, using a Brier-score-based objective. Their probes are therefore designed to determine when an existing generative judge should be trusted. JudgeBreak instead extracts representations of the candidate texts themselves and uses SV/PCA/LP/MLP readouts to produce the preference score directly. Our central question is whether the desired quality signal remains recoverable from candidate representations when an external reward model or generative judge fails.

The two works are therefore complementary: Radharapu et al. improve the calibration and selective reliability of LLM judges, while JudgeBreak compares representation-based scoring against external evaluators across standardized, subjective, and heterogeneous preference settings. We will revise the related-work discussion to make this distinction explicit.

> Why only try one external judge, GPT? The results would be more convincing with others.

We agree that the current organization makes the generative-judge evaluation appear narrower than it is. In addition to zero-shot and DSPy-optimized GPT-5.4, we evaluate a Qwen-72B generative judge in both zero-shot and task-specific fine-tuned settings. We will move this comparison from Section 4.2 into the main results table and identify Qwen-72B consistently as a generative judge.

The Qwen-72B results also provide an important qualification to our claim. Qwen-72B remains competitive or stronger on multilingual and cultural-accuracy benchmarks, showing that representation-based evaluation is not universally superior. However, on the 14 TTCW dimensions, Qwen-72B achieves 0.424 zero-shot and 0.369 after fine-tuning on 50 preference examples, whereas the best hidden-state readout trained using the same 50-example budget reaches 0.989. Thus, the TTCW gap persists across two distinct generative-judge families and is not explained solely by GPT-specific prompting or by the absence of task-specific supervision.


> Minor presentation comments regarding Figure 1, dataset examples, and Table 2.

We agree with these presentation suggestions. We will use the same evaluator-family ordering : Reward Models, Hidden-State Readouts, and LLM Judges, in every row of Figure 1. We will add representative dataset examples to the appendix, including matched TTCW examples illustrating expert-preferred and dispreferred writing. Finally, we will replace the current over-wide Table 2 with the regime-stratified table described above and move the complete per-dataset matrix to a properly sized appendix table.


> Missing references and confusing terminology.

We agree and will conduct a complete citation and terminology pass. WritingPreferenceBench, FsfairX, UltraFeedback, RINoBench, TTCW, PRISM, and steering-vector methods will be cited at first mention. We will also move the most directly relevant discussion of reward models, representation engineering, and hidden-state evaluation earlier so that the evaluator families and their relationship to prior work are established before the empirical claims.

We will make the following terminology changes:

“staged workflow” → “practical model-selection workflow”;
“scalar evaluator” → “a method assigning each candidate a scalar quality score”;
“heterogeneous preference aggregation” → “a target that combines preferences from annotators or latent criteria that may not share one quality ordering”; and
Qwen-72B → “generative judge” throughout.

We will also remove the duplicated explanation of scalar evaluators and ensure that the terms “judge,” “reward model,” and “hidden-state readout” refer to mutually distinct evaluator families.

## Official Review, by Reviewer eWuV, Jun 26 2026

**title:** JudgeBreak

**summary:** JudgeBreak combines existing benchmark task to a universal evaluation setup, spanning 95 settings in 10 different languages. The work compares a range of evaluators, including specialized reward models, current LLMs and representation-based readouts from frozen LLMs on JudgeBreak. Hidden State probes achieve the highest resutls on JudgeBreak outperforming a GPT-5.4 judge and spezialised reward models. Wins are especially significant in creative and specialised domains, such as academic review and advertising-copying.

**contribution type check:** Yes

**strengths:** The work asks the relevant question wheter hidden state representations, such as steering vectors, PCA directions, linear probes, and MLP probes can outperform specialised reward models or LLM as judge methods when evaluating text quality. To answer this question it compares the various evaluators on a broad selection of tasks.

The work does provide interesting findings on the use of Linear probs as evaluators. If rescoped with a clear focus on this it could be an interesting workshop paper.

**weaknesses:** The paper explores the use of hidden state representations as evaluators in comparison to reward based models and LLMs. However this scope is not always clear when reading the paper which starts out with a focus on building an evaluation benchmark. Overall the writing is difficult to follow and there is no clear storyline from teh scoping of the adressed research question to the main results.

Results are not represented clearly in the main section of the paper. I would expect the central figure to be a table highlighting results on JudgeBreak across all evaluated datasets and evaluators. This table could serve as a central reference point supporting the claims and conclusions drawn in the results section of the paper. Instead of a clear representation of the main results majority of space is given to supplementary experiments (e.g. ablations on the number of training samples). The existing table 2
seems unfinished.

While the work provides an interesting comparison and evaluation it does not make any novel contributions or fill an existing gap in literature. 
The work frames JudgeBreak as one of its main contributions, however the benchmark is purely a combination of already existing benchmarks, with no contribution by the authors, apart from the addtition of a proprietary advertising-copy dataset that is not further described or motivated. 
While the evaluation is thorough and poses some interesting conclusions neither the use of hidden layers as evaluators nor the explored methodologies extend the current litearture. 
Some of the findings seems trivial, e.g. reward models not performing well outside of their specialised domains and label incoherence decreasing performance. 

The results seem very dependent on the selection of the correct layers.

Due to the lack of clear scoping, presentation of the results and novel contributions acceptance is not recommended.

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** Yes

**dataset assessment:** Yes

**dataset comments:** yes

**limitations:** yes

**questions:** No additional questions

**rating:** 4

**confidence:** 4

**paper formatting concerns:** No concerns

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** The authors have provided a thorough rebuttal, I will adjust my score.

### Official Comment, by Authors, Aug 03 2026

**comment:** Thank you for the detailed review and for recognizing the value of representation-based evaluators.

> The scope is not always clear: the paper begins as a benchmark paper but later focuses on hidden-state representations. The writing lacks a clear storyline.

JudgeBreak is not intended as a new probing method or a new source dataset. Its central research question is:

When external reward models or LLM judges fail under domain shift, is the relevant quality signal absent from the model, or recoverable from its internal representations?

The 95-setting benchmark is the experimental instrument used to answer this question across standardized, subjective/specialized, multilingual, and heterogeneous preference regimes. We will revise the introduction to state this question first, present JudgeBreak as the evaluation framework, and organize the paper around three findings:

reward models remain strong on standardized preference tasks;
hidden-state readouts can recover signals missed in subjective and specialized domains; and
all evaluator families remain weak when the target labels are heterogeneous or incoherent.

We will move secondary ablations after the main comparative results and remove terminology that obscures this storyline.

> The main results are not clearly presented. Table 2 appears unfinished, while substantial space is devoted to supplementary experiments.

We will replace Table 2 with a complete dataset-by-evaluator table covering the main JudgeBreak results. It will report, for each dataset, SV, PCA, LP, MLP, Skywork, ArmoRM, FsfairX, and the generative judges, grouped into:

standardized preference tasks;
subjective/domain-specialized tasks; and
heterogeneous preference tasks.

This table will make the regime-specific result explicit. For example, reward models lead on UltraFeedback, RewardBench Safety, and M-RewardBench, whereas hidden-state readouts reach 89.3% versus 54.0% on RINoBench, 72.0% versus 66.0% on ICLR reviews, 80.0% versus 73.3% on WritingPreferenceBench, and approximately 85% versus 57% on advertising-copy evaluation. TTCW will be presented separately because its reward-model inversion is unusually large. The sample-efficiency and other diagnostic ablations will be moved after this central table.

> JudgeBreak combines existing benchmarks, and the probing methods themselves are not novel. Some findings, such as out-of-domain degradation and label incoherence, appear expected.

Our contribution is a systematic evaluation and diagnostic study rather than a new probe architecture. Existing work has shown that hidden states can encode evaluative signals; what remains insufficiently characterized is when these signals are more reliable than deployed reward models and generative judges.

JudgeBreak contributes a common protocol across 95 settings, including decompositions by creative criterion, language, culture, locale, and writing genre. This exposes empirical behavior that is not apparent from standard reward-model benchmarks:

- reward models can become systematically anti-correlated, rather than merely weaker, on expert creative-writing criteria;
- hidden-state readouts recover strong signals on several specialized tasks where external evaluators remain near chance;
- prompt optimization improves a generative judge but does not remove candidate-order sensitivity;
- label coherence, rather than model capacity alone, predicts when all evaluator families plateau near chance; and
- the same diagnostic pattern generalizes across six representation models from multiple model families.

We will revise the contribution claims accordingly: JudgeBreak is a stress-testing framework and empirical characterization, not a claim of methodological novelty or a wholly new dataset. The proprietary advertising-copy settings will be clearly separated as supplementary application evidence.

#### Official Comment, by Authors, Aug 03 2026

**comment:** > The results seem highly dependent on selecting the correct layer.

Layer dependence is an empirical finding of the study, not an unreported test-set tuning step. Layers are selected using five-fold cross-validation on the training split and fixed before held-out evaluation. Cross-validated layer selection improves accuracy by approximately 8 percentage points on average, but no single layer is universally optimal.

For TTCW, for example, selected layers range from L2 to L27, with median L14 across 19 expert–criterion settings. High-performing settings occur at both early and later layers: world building reaches 94.4% at L2, literary-device evaluation reaches 94.4% at L23, and narrative pacing and originality in thought each reach 94.2% at L14. The same criterion can also select different layers for different expert preference targets.

Across model families, the selected absolute layer does not transfer, but the layer-selection procedure does. Our conclusion is therefore not that a particular layer universally represents quality; it is that evaluator-relevant information is distributed differently across tasks and architectures, making training-only layer selection an important part of representation-based evaluation. We will report the selected layers more prominently and connect this result to prior work on concept depth.

## Official Review, by Reviewer RWrV, Jun 26 2026

**title:** JudgeBreak review

**summary:** Authors of this paper present JudgeBreak, an approach to stress-testing text-quality evaluators outside their training distribution. They have assembled 95 pairwise-preference "settings" and compared three evaluator families: SOTA open reward models (Skywork, ArmoRM, FsfairX), a API-based GPT-5.4 judge (zero-shot and DSPy/MIPROv2-optimized), and representation-based scores on frozen-LLM (Qwen3-32B) hidden states. Results demonstrate that hidden-state scores reach 78.1% mean pairwise accuracy vs. 70.1% for the best reward model or zero-shot judge. Authors report, among other things, that reward models do well in-distribution but degrade under subjective/specialized shift.

**contribution type check:** Yes

**strengths:** S1. Authors identify label coherence as a common evaluation quality limiting factor across evaluator families. While the idea of data quality impacting model performance isn't new, authors design and implement applied diagnostic approach based on it: they are using multi-evaluator agreement-at-chance in the judge setting as a sort of indicator of incoherence.
S2. The proposed approach used in this study appears genuinely simple yet effective enough. Analyzing several scores based on a same single set of model hidden states allows to better understand whether the quality signal is present in the model or not.

**weaknesses:** W1. Reward model results on TTCW as well as CCS results in Table 11 look suspiciously low. Explanations provided in the paper would have explain somewhat smaller scores but not complete degradation. Which in turn might be an artifact of incorrect use.
W2. Authors state that hidden-state based scores outperform trained reward models. But the main component of the numbers behind that claim is the aforementioned TTCW. Should this be proven falsy or simply removed from comparison, we would be looking near identical performance of hidden-state scores and reward models.

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** No

**reproducibility comments:** Nothing is released - neither data nor code. Would be happy to amend if code actually becomes available during the rebuttal phase.

**dataset assessment:** No

**dataset comments:** Dataset exists, but authors refuse to release it.

**limitations:** yes

**questions:** Q1. What would happen if you inverse decisions made by reward models on ttcw dataset?

**rating:** 4

**confidence:** 4

**paper formatting concerns:** -

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** - This paper presents intriguing results regarding performance of several NLG evaluation methods in challenging settings
- The main concern stemmed from the anomalous results on TTCW, but after discussion with authors, it is clear that this was a simple inversion of judgment.
- However, such weird pattern occurring on one dataset, but not on others leads to overall concerns with reliability of the obtained results.

### Official Comment, by Authors, Aug 03 2026

**comment:** > Reward model results on TTCW as well as CCS results in Table 11 look suspiciously low. Explanations provided in the paper would explain somewhat smaller scores but not complete degradation, which might instead be an artifact of incorrect use.

The inversion is specific to the creative-preference domain, not a global scoring error. On TTCW, Skywork, ArmoRM, and FsfairX score 18.1%, 17.5%, and 9.9%; after inversion, these become 81.9%, 82.5%, and 90.1%. Thus, the reward models learn a strong but reversed ordering relative to TTCW’s expert literary judgments.

The same models do not invert on standardized preference, safety, summarization, or multilingual tasks, where they remain competitive or best. We will clarify that reward-model preferences transfer well in-distribution but can become anti-correlated with expert creative-writing criteria. The matched Maintenance, Hvidovre example supports this interpretation: experts prefer the ambiguous, subtext-heavy story, while rejecting the more explicit and clichéd generated version.

Concrete example: For Maintenance, Hvidovre, experts unanimously judged the professional story positively for literary-device use, structural flexibility, originality in thought, originality in theme, and rhetorical complexity. The story represents postpartum disorientation indirectly through the switched child, the repeated question “Did you see my kid?”, the surreal scene of bleeding mothers whitewashing the hospital, and images such as “The red and the white couldn’t agree.”

The generated version explains the protagonist’s emotions directly and repeatedly uses conventional formulations such as “Laura’s heart shattered into pieces” and “the fragility of life.” All three experts rejected this version for literary-device use, originality in form, originality in theme, rhetorical complexity, and character development. The experts specifically identify clichés, explicit emotional exposition, and the removal of interpretive ambiguity. Thus, the two versions may be similarly fluent at the surface level while differing sharply on the criterion-specific literary properties TTCW measures.

These examples are consistent with the following interpretation: generic preference evaluators may favor explicit affect, conventional resolution, and immediately legible coherence, whereas TTCW experts reward subtext, productive ambiguity, structural risk, and dimension-specific literary technique. 

> Authors state that hidden-state based scores outperform trained reward models. But the main component of the numbers behind that claim is the aforementioned TTCW. Should this be proven falsy or simply removed from comparison, we would be looking near identical performance of hidden-state scores and reward models.

Our claim is not that hidden-state readouts universally outperform reward models. Rather, evaluator performance depends on the evaluation regime: reward models remain strong on standardized preference tasks, while hidden-state readouts can recover signals missed in subjective and domain-specialized settings.

Excluding TTCW, the aggregate performances are indeed nearly identical: approximately 75.1% for hidden-state methods versus 75.6% for the best external evaluator. However, the regime-specific pattern remains visible beyond TTCW: hidden-state methods reach 89.3% versus 54.0% on RINoBench, 72.0% versus 66.0% on ICLR reviews, 80.0% versus 73.3% on WritingPreferenceBench, and approximately 85% versus 57% on advertising-copy tasks. Conversely, reward models lead on UltraFeedback, M-RewardBench, and RewardBench Safety.

We will revise the presentation to emphasize this regime-dependent result rather than the overall average.

### Official Comment, by Authors, Aug 03 2026

**comment:** > Reward model results on TTCW as well as CCS results in Table 11 look suspiciously low. Explanations provided in the paper would explain somewhat smaller scores but not complete degradation, which might instead be an artifact of incorrect use.

The inversion is specific to the creative-preference domain, not a global scoring error. On TTCW, Skywork, ArmoRM, and FsfairX score 18.1%, 17.5%, and 9.9%; after inversion, these become 81.9%, 82.5%, and 90.1%. Thus, the reward models learn a strong but reversed ordering relative to TTCW’s expert literary judgments.

The same models do not invert on standardized preference, safety, summarization, or multilingual tasks, where they remain competitive or best. We will clarify that reward-model preferences transfer well in-distribution but can become anti-correlated with expert creative-writing criteria. The matched Maintenance, Hvidovre example supports this interpretation: experts prefer the ambiguous, subtext-heavy story, while rejecting the more explicit and clichéd generated version.

Concrete example: For Maintenance, Hvidovre, experts unanimously judged the professional story positively for literary-device use, structural flexibility, originality in thought, originality in theme, and rhetorical complexity. The story represents postpartum disorientation indirectly through the switched child, the repeated question “Did you see my kid?”, the surreal scene of bleeding mothers whitewashing the hospital, and images such as “The red and the white couldn’t agree.”

The generated version explains the protagonist’s emotions directly and repeatedly uses conventional formulations such as “Laura’s heart shattered into pieces” and “the fragility of life.” All three experts rejected this version for literary-device use, originality in form, originality in theme, rhetorical complexity, and character development. The experts specifically identify clichés, explicit emotional exposition, and the removal of interpretive ambiguity. Thus, the two versions may be similarly fluent at the surface level while differing sharply on the criterion-specific literary properties TTCW measures.

These examples are consistent with the following interpretation: generic preference evaluators may favor explicit affect, conventional resolution, and immediately legible coherence, whereas TTCW experts reward subtext, productive ambiguity, structural risk, and dimension-specific literary technique. 

> Authors state that hidden-state based scores outperform trained reward models. But the main component of the numbers behind that claim is the aforementioned TTCW. Should this be proven falsy or simply removed from comparison, we would be looking near identical performance of hidden-state scores and reward models.

Our claim is not that hidden-state readouts universally outperform reward models. Rather, evaluator performance depends on the evaluation regime: reward models remain strong on standardized preference tasks, while hidden-state readouts can recover signals missed in subjective and domain-specialized settings.

Excluding TTCW, the aggregate performances are indeed nearly identical: approximately 75.1% for hidden-state methods versus 75.6% for the best external evaluator. However, the regime-specific pattern remains visible beyond TTCW: hidden-state methods reach 89.3% versus 54.0% on RINoBench, 72.0% versus 66.0% on ICLR reviews, 80.0% versus 73.3% on WritingPreferenceBench, and approximately 85% versus 57% on advertising-copy tasks. Conversely, reward models lead on UltraFeedback, M-RewardBench, and RewardBench Safety.

We will revise the presentation to emphasize this regime-dependent result rather than the overall average.

## Official Review, by Reviewer 4xCD, Jun 29 2026

**title:** Official Review of Submission3145

**summary:** This work tackles the fundamental challenge of evaluating subjective and domain-specific text quality by introducing JudgeBreak, a benchmark with 95 settings that compares standard reward models and LLM judges with readouts based on internal representations. They showed that hidden-state probes dramatically outperform external evaluators on creative and expert domains, often recovering signals when reward models are systematically inverted and find label coherence to be a critical performance bottleneck. Overall, I find this to be a rigorous and insightful line of investigation that makes a case for representation-based evaluation as an important diagnostic tool for robust model evaluation.

**contribution type check:** Yes

**strengths:** 1. Unprecedented Depth of Benchmarks:  We tackle the core problem of rigorous stress-testing LLM evaluators in this work by introducing JudgeBreak, a large benchmark comprising 95 settings in 10 languages and 33 genres. The empirical setup is very thorough, with cross-validated layer selection, and cross-model generalization tests across 6 different models from 3 families (Qwen, DeepSeek, Gemma).

2. RLHF blind spots insights: (1/2) The authors find a striking failure mode: state-of-the-art reward models systematically invert on expert creative writing (only 11-15%), but simple hidden-state probes recover the true signal at ~96% accuracy. It sharpens the blind spots of RLHF trained scoring heads, and exposes the positional fragility of generative judges.

3. Initial conceptualization of label consistency: The paper’s novel framing of “label coherence” is intellectually strong and significantly bolsters the claims, offering a diagnostic lens to tell apart a model that doesn't have a quality signal versus a dataset that aggregates incompatible human preferences (e.g. PRISM, Arena). This is a big step forward for future dataset design.

4. Practical Utility in Action: The findings of the paper are grounded in immediate utility. Its concrete “staged recipe” for practitioners is this: deploy steering vectors in low data regimes, scale to supervised probes (LP/MLP) as data grows, and rethink label definitions if readouts fail. In sum, I think this submission is a very pragmatic, transparent and rigorous contribution to the evaluation ecosystem.

**weaknesses:** 1.The authors clearly mention that their main methodology (using hidden-state representations for extracting preferences) is an extension of previous works (e.g., Sheng et al., 2024; Maiya et al., 2025; ELHSR, 2025). To substantially improve the paper, it would be useful to be more explicit about what new empirical insight the paper offers that was not already revealed by prior work. The main contribution seems to be the scope and thoroughness of the evaluation but the manuscript should more clearly specify which results are truly novel discoveries enabled specifically because of this new benchmark.

2. The dataset contribution appears rather limited but the evaluation methodology is useful. The benchmark seems incremental, mostly composed of existing open source datasets by aggregation and decomposition. The submission would be stronger with a better articulation of the dataset-specific novelty and unique value.

3. The paper claims to introduce a “95-setting benchmark” multiple times (e.g. Table 1). However, this subset of the 3 advertising-copy settings is proprietary and the community cannot verify, reproduce or build upon it. This somewhat reduces its inclusion in an open benchmark suite.

4. The layer selection procedure (based on 5-fold cross-validation) is described in the manuscript, but the stability of the selected layers across folds is not reported. The representation-based probes are sensitive to the layer depth, so it would be useful to report the layer selection variance and perform a sensitivity analysis of the performance when the layer choice is suboptimal, which would improve the robustness and reproducibility of the proposed approach.

5. The authors show that representation-based readouts eschew positional bias (Section 4.4), but it is unknown how sensitive the proposed methods (Steering Vectors, PCA, and Linear Probes) are to the specific prompt framing or 'wrapper' used to feed the candidate text to the frozen LLM. In the context of representation extraction, small changes in input format (e.g., instruction-based wrappers vs raw text) can lead to drastic differences in geometries of hidden states. Without an ablation study on prompt-template sensitivity, it is hard to tell if the recovered ‘quality signal’ is a robust property of the model’s internal knowledge or an artifact of a specific extraction context.

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** No

**reproducibility comments:** The inclusion of three proprietary advertising datasets, without public release, reduces the reproducibility and accessibility of the evaluation.

**dataset assessment:** Partly

**limitations:** Yes

**questions:** Please examine the weaknesses.

**rating:** 4

**confidence:** 3

**paper formatting concerns:** No

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** The authors satisfactorily clarified the benchmark’s harmonization value, committed to release 92/95 open settings with layer-selection diagnostics, and narrowed the proprietary-data concern. However, their robustness is only partially verified without prompt-framing ablation on hidden-state readouts. I keep my Borderline Accept rating based on the empirical depth of the paper and its clear utility for evaluation methodology.

### Official Comment, by Authors, Jul 30 2026

**comment:** Thank you for the positive review!

> The authors clearly mention that their main methodology (using hidden-state representations for extracting preferences) is an extension of previous works (e.g., Sheng et al., 2024; Maiya et al., 2025; ELHSR, 2025). To substantially improve the paper, it would be useful to be more explicit about what new empirical insight the paper offers that was not already revealed by prior work. The main contribution seems to be the scope and thoroughness of the evaluation but the manuscript should more clearly specify which results are truly novel discoveries enabled specifically because of this new benchmark.

Thank you for the suggestion, we will highlight the main empirical contribution of massive improvements in subjective quality evaluation metrics, label-coherence framework etc 

>The dataset contribution appears rather limited but the evaluation methodology is useful. The benchmark seems incremental, mostly composed of existing open source datasets by aggregation and decomposition. The submission would be stronger with a better articulation of the dataset-specific novelty and unique value.

Most of JudgeBreak's data is indeed drawn from existing public sources, and we will fix the framing so "a 95-setting benchmark" doesn't overstate this — but the contribution is the construction, not the source data: to our knowledge no existing benchmark evaluates the same evaluator families (reward models, judges, hidden-state readouts) identically across standardized, subjective, and heterogeneous regimes, and this harmonization is what makes the domain-proximity and label-coherence findings visible in the first place. Critically, several datasets (TTCW, PRISM, CARE, M-RewardBench, Arena, WritingPreferenceBench) are evaluated per sub-dimension rather than pooled specifically because pooling collapses the label-coherence signal (Appendix A) — a naively aggregated version of the same data would not have surfaced the TTCW inversion or PRISM/Arena chance ceiling, both central claims rather than incidental findings. We will add a paragraph to Sec 2.1 making this new-vs-reused distinction explicit.

>The paper claims to introduce a “95-setting benchmark” multiple times (e.g. Table 1). However, this subset of the 3 advertising-copy settings is proprietary and the community cannot verify, reproduce or build upon it. This somewhat reduces its inclusion in an open benchmark suite.

Thank you for pointing this out, we will clearly state that 92 of 95 settings are fully public and reproducible, with the 3 ad-copy settings explicitly scoped as proprietary application evidence (already the case in Limitations, but we'll surface it in the main text too). None of the paper's headline claims — the 78.1%/70.1% aggregate, the 43/95 win count, the TTCW inversion, or the label-coherence argument depend on the ad-copy subset, so dropping it entirely leaves every central result intact. We will also release code and data-loading scripts for all 92 open settings at camera-ready so the community can verify and extend the reproducible portion directly.

>The layer selection procedure (based on 5-fold cross-validation) is described in the manuscript, but the stability of the selected layers across folds is not reported. The representation-based probes are sensitive to the layer depth, so it would be useful to report the layer selection variance and perform a sensitivity analysis of the performance when the layer choice is suboptimal, which would improve the robustness and reproducibility of the proposed approach.

Agreed, and we have the data to address this, per-fold selected layer (5-fold CV, train-split only) across four datasets shows the variance is informative rather than uniform — e.g. RewardBench-Safety's SV folds were [56, 52, 52, 52, 52] (near-unanimous), while RINoBench's were [52, 12, 56, 63, 8] (spanning nearly the full network depth), with CCS consistently clustering near specific low layers across every dataset we checked. We will report this fold-level distribution per method/dataset in the appendix rather than only a point estimate, since tight vs. wide clustering is itself a useful robustness signal. We will pair this with a sensitivity curve (accuracy vs. layer depth) for a representative subset of datasets to show how much accuracy degrades away from the selected layer.
