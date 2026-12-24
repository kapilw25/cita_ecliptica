OpenReview
.net
Search articles, authors and reviews...
Notificationsunread
Activity
Tasks
Kapil Wanaskar 
back arrowGo to NeurIPS 2026 Evaluations and Datasets Track homepage
The Ruler and the Judge: Benchmark-Conditional Evaluation of LLM-as-a-Judge
Download PDF
Adrian Ghajari, Alejandro Benito-Santos, Víctor Fresno
Published: 24 Sept 2026, Last Modified: 19 Nov 2026
NeurIPS 2026 Evaluations and Datasets Track poster
Everyone
Revisions
BibTeX
CC BY 4.0
TL;DR: We propose a benchmark-conditional protocol for LLM-judge validation that audits the human reference ruler, calibrates judges as linked instruments, and gates judge selection by supported measurement claims.
Abstract:
LLM judges are increasingly used to rank systems and validate claimed improvements, but their validation often reduces to a single question: how well do judge scores correlate with aggregated human ratings? We argue that this question is too fragile. A judge can correlate with human averages while collapsing the rating scale, compressing meaningful margins, or confidently separating systems that humans do not distinguish. Furthermore, a correlation-based workflow always returns a leaderboard, even when the human benchmark cannot support one. We propose a benchmark-conditional measurement framework for LLM-judge validation. Stage 1 audits the human benchmark as a reference ruler using a many-facet ordered Rasch-style model, estimating rater/item fit, conditional precision, and supported pairwise resolution. Stage 2 calibrates each judge as a linked measurement instrument with judge-specific ordinal thresholds. Stage 3 evaluates out-of-sample system-level fidelity using normalized signed-margin fidelity, false-separation diagnostics, empirical transfer intervals, and distributional EMD. On SummEval, HiTZ-BASSE, and HANNA, the framework yields four outcomes: selection, warning, refusal, and abstention, depending on the ruler and judge pool. Calibrated predictions improve observable human-score distribution EMD in 111/135 judge–dimension cases, while the remaining failures are concentrated in the regions flagged by the ruler or judge-instrument audits. Together, these results instantiate benchmark-conditional LLM-judge validation as a protocol for deciding when judge-based claims are warranted, uncertain, or unsupported, addressing a central blind spot of correlation-based judge evaluation.

Lay Summary:
When researchers claim one AI model writes better than another, the evidence often comes from a third AI acting as a judge, because human grading is slow and expensive. A judge is usually trusted if its grades roughly match human grades. But matching on average is not enough: a judge can confidently rank one model above another when human graders could not tell them apart, and the human grades themselves may be too noisy or coarse to support any ranking. We therefore check both the ruler (the human grades) and the judge. First, we test whether the human grades form a reliable ruler and how finely it separates models; then, whether each judge’s grades line up consistently with that ruler. These checks select a judge, restrict what it may claim, or conclude no trustworthy ranking exists.

Review Mode: Double-blind (default; anonymized submission)
Code URL: https://github.com/adriangh-ai/TheRulerAndTheJudge.git
Primary Area: Language and multimodal language models (e.g., text generation, summarization, VQA)
Contribution Type: Evaluation methodology and metrics, e.g.,evaluation protocols, metric design and validation, experimental methodology, statistical evaluation methods, comparisons of evaluation designs, refining evaluation setups.
Submission Number: 4277
Filter by reply type...
Filter by author...
Search keywords...

Sort: Newest First
10 / 10 replies shown
Add:
Paper Decision
Decisionby Program Chairs24 Sept 2026, 16:25 (modified: 19 Nov 2026, 06:09)EveryoneRevisions
Decision: Accept (poster)
Metareview:
The paper argues that correlation with aggregated human ratings is insufficient for validating LLM-as-a-judge systems. It proposes a three-stage, benchmark-conditional protocol that audits the human benchmark, calibrates each judge as an ordinal measurement instrument, and evaluates out-of-sample system-level fidelity using complementary diagnostics. On SummEval and HiTZ-BASSE, the framework produces selection, warning, or refusal outcomes; calibration improves distributional fidelity in 57/81 judge–dimension cases, with failures concentrated in regions flagged by the preceding audits.

Strengths: The paper addresses an important and timely weakness in current LLM-as-a-judge evaluation. Its main strength is the coherent separation of benchmark reliability, judge calibration, and downstream decision validity, together with complementary metrics that expose failures hidden by correlation alone. The reviewers generally found the formulation rigorous, readable, and practically valuable; while several ingredients have precedents, their integration into a unified validation protocol is a meaningful contribution.

Weaknesses: The empirical scope is limited to two summarization benchmarks, a small number of rubric dimensions, and nine judge configurations, leaving generalization to QA, dialogue, ranking, or MT-Bench/AlpacaEval-style settings unclear. The framework is also relatively complex and may be sensitive to modeling choices; a concise decision flowchart and clearer practitioner guidance would improve usability. Finally, the absence of an anonymous code artifact limits reproducibility and adoption.

The authors conducted an exceptionally strong rebuttal that systematically resolved every major reviewer concern: reproducibility, generalizability, complexity & censitivity.

Final Justification:
While Reviewer 35em maintained a rating of "2: Reject", they did not participate in the discussion phase to defend this score. Given that Reviewer 35em's written review highlighted no fundamental technical flaws and all their explicit questions were objectively and resolved by the rebuttal, the scientific merit and execution of this paper comfortably meet the quality expected of a NeurIPS Evaluations and Datasets publication.

Add:
Official Comment by Authors
Official Commentby Authors02 Aug 2026, 07:10 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Summary of rebuttal additions. Following our per-reviewer responses at the start of the discussion period, we consolidate the additions and where each lives in the revision.

Evidence beyond summarization (35em W2/Q1, 8Gks W1/Q1, zoKm W2). Complete framework evaluation on HANNA (Chhun et al., 2022): 11 systems, 6 dimensions (4 new), 96 stories, 9 judges. Conclusions reproduce: ruler quality stays dimension-dependent; Stage-2 admissibility stays necessary but insufficient (9/9 pass the fit gate, only 6-9 per dimension reach positive nSMF); calibration improves ordinal EMD in 54/54 judge-dimension evaluations (2.284 to 1.290, −43.5%). Added to §5.

Practical impact on decisions (35em Q2). Across all 15 dataset-dimension settings, outcomes differ from raw-correlation selection in 6/15 (latent rank), 9/15 (Stage-2-gated rank), 10/15 (pairwise fidelity), with 4/15 refusals and 2/15 risk abstentions. Under the risk-sensitive policy, outcomes differ in 9/9 of settings where a judge is selected at all. Added to §5.

Complexity and practitioner guidance (35em W1/Q3). Decision flowchart with explicit SELECT / WARN / ABSTAIN / REFUSE outcomes, plus a claim-to-metric mapping. Revised §3.4.

Threshold sensitivity (8Gks W2). 375-configuration factorial grid over support thresholds, FSR tolerance, and Stage-2 MNSQ interval (5,625 decisions per objective). Baseline agreement 88.9% for rank and pairwise objectives, 68.2% for risk-constrained, which depends on these parameters by design. Revised §3.4.

Code availability (zoKm W1/Q). Frozen anonymized repository: complete pipeline, configurations and seeds, documented schemas, CLI, machine-readable outputs, reproducibility notebooks, submission-version branch. Added to §6.

We remain available for clarification or additional analysis while the window is open, and would welcome any further feedback on the responses above.

Add:
Meta Review of Submission4277 by Area Chair kbre
Meta Reviewby Area Chair kbre23 Jul 2026, 06:44 (modified: 19 Nov 2026, 06:06)EveryoneRevisions
Metareview:
The paper argues that correlation with aggregated human ratings is insufficient for validating LLM-as-a-judge systems. It proposes a three-stage, benchmark-conditional protocol that audits the human benchmark, calibrates each judge as an ordinal measurement instrument, and evaluates out-of-sample system-level fidelity using complementary diagnostics. On SummEval and HiTZ-BASSE, the framework produces selection, warning, or refusal outcomes; calibration improves distributional fidelity in 57/81 judge–dimension cases, with failures concentrated in regions flagged by the preceding audits.

Strengths: The paper addresses an important and timely weakness in current LLM-as-a-judge evaluation. Its main strength is the coherent separation of benchmark reliability, judge calibration, and downstream decision validity, together with complementary metrics that expose failures hidden by correlation alone. The reviewers generally found the formulation rigorous, readable, and practically valuable; while several ingredients have precedents, their integration into a unified validation protocol is a meaningful contribution.

Weaknesses: The empirical scope is limited to two summarization benchmarks, a small number of rubric dimensions, and nine judge configurations, leaving generalization to QA, dialogue, ranking, or MT-Bench/AlpacaEval-style settings unclear. The framework is also relatively complex and may be sensitive to modeling choices; a concise decision flowchart and clearer practitioner guidance would improve usability. Finally, the absence of an anonymous code artifact limits reproducibility and adoption.

The authors conducted an exceptionally strong rebuttal that systematically resolved every major reviewer concern: reproducibility, generalizability, complexity & censitivity.

Final Justification:
While Reviewer 35em maintained a rating of "2: Reject", they did not participate in the discussion phase to defend this score. Given that Reviewer 35em's written review highlighted no fundamental technical flaws and all their explicit questions were objectively and resolved by the rebuttal, the scientific merit and execution of this paper comfortably meet the quality expected of a NeurIPS Evaluations and Datasets publication.

Add:
The Ruler and the Judge: Benchmark-Conditional Evaluation of LLM-as-a-Judge
Official Reviewby Reviewer 35em27 Jun 2026, 22:46 (modified: 19 Nov 2026, 05:47)EveryoneRevisions
Summary:
This paper revisits the evaluation of LLM-as-a-Judge systems and argues that conventional correlation-based metrics are insufficient for validating whether an LLM judge can reliably substitute for human evaluators. Instead of treating judge validation as a single correlation problem, the paper proposes a three-stage evaluation framework consisting of (1) auditing the quality and resolution of the human benchmark ("the ruler"), (2) calibrating and validating the LLM judge against the audited human ruler, and (3) evaluating out-of-sample judge performance under downstream decision objectives.

Contribution Type Check: Yes
Strengths:
The paper addresses an important issue in LLM-as-a-Judge evaluation by arguing that correlation-based metrics alone are insufficient for validating judge reliability. This perspective is timely and well motivated, especially given the increasing reliance on LLM judges across evaluation benchmarks.

The paper introduces a coherent three-stage validation protocol that explicitly separates benchmark quality, judge calibration, and downstream decision objectives. This structured formulation provides a clearer understanding of what different evaluation metrics actually measure and when they should be applied.

The proposed framework includes several complementary metrics (e.g., nSMF, FSR, transfer intervals, and distributional EMD), each targeting a different notion of judge validity. I particularly appreciate that the paper explicitly discusses the appropriate use cases and limitations of each metric instead of advocating a universal replacement for correlation.

The experiments are comprehensive and evaluate multiple judge models across different datasets and downstream objectives. The staged analyses consistently support the central claim that different evaluation scenarios require different notions of judge validity, demonstrating the practical value of the proposed framework.

Weaknesses:
Framework complexity: The proposed framework introduces multiple validation stages, statistical models, and evaluation metrics. While each component is individually motivated, the overall pipeline is relatively complex, making it difficult for practitioners to determine which components are necessary for common evaluation scenarios. A simplified practical guideline or decision flowchart would improve accessibility.
Limited empirical diversity: The experiments are primarily conducted on SummEval and HiTZ-BASSE. Although these datasets are representative, additional validation on more diverse evaluation benchmarks would strengthen the generality of the proposed framework.
Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Dataset Assessment: Yes
Limitations:
yes

Questions:
Generalization to other evaluation benchmarks： The proposed framework is evaluated primarily on SummEval and HiTZ-BASSE. Could the authors discuss whether they expect the same conclusions to hold for other widely used LLM-as-a-Judge benchmarks? Even a small-scale validation on an additional benchmark would strengthen the generality of the proposed framework.

Practical impact of the proposed framework: One of the paper's central claims is that correlation alone may lead to misleading conclusions when selecting LLM judges. Could the authors provide a more concrete analysis of how often the proposed framework changes practical decisions?

Guidance for practitioners: The framework introduces multiple validation stages and several complementary metrics (e.g., nSMF, FSR, EMD, transfer intervals). Could the authors provide more practical guidance on how practitioners should choose among these metrics for different downstream applications? A decision flowchart or recommended protocol would further improve the usability of the framework.

Rating: 2: Reject: For instance, a paper with technical flaws, weak evaluation, inadequate reproducibility and incompletely addressed ethical considerations.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
no

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 04:47 (modified: 19 Nov 2026, 05:51)EveryoneRevisions
Rebuttal:
Thank you for the constructive review. To address your three concerns, we have: (1) evaluated the full framework on the non-summarization HANNA benchmark (Q1); (2) quantified how often it changes operational decisions across all 15 dataset–dimension settings, with concrete examples (Q2); and (3) distilled the method into a practitioner-facing decision flowchart and claim-to-metric mapping (Q3). Please find below the specific answers to your questions:

Q1. Generalization to other evaluation benchmarks.

We have now evaluated the complete framework on HANNA, a story-generation benchmark comprising 96 stories generated with 11 different systems and evaluated along six subjective quality dimensions (four of them are different from the ones used in SummEval and HiTZ-BASSE. Each story received three human ratings, drawn from 22 distinct Mechanical Turk workers. We then evaluated the benchmark using the same nine LLM judges employed in our other experiments.

We verify that the central conclusions in our original manuscript reproduce under this different task, dimensions and annotation setting. Ruler quality remains dimension-dependent: only the new dimensions Complexity and Engagement support fine-grained distinctions in this dataset. As we state in the original submission, passing Stage-2 does not guarantee downstream validity. In this case, all nine judges pass the fit gate, yet only 6–9 per dimension achieve positive nSMF.

Table Hanna-1: Benchmark card

Dataset	Dimension	Stage 1	
SR	Stage 2 pass	nSMF > 0
HANNA	Coherence	coarse usable	0.292	0.818	9/9	7/9
HANNA	Complexity	fine-grained	0.167	0.873	9/9	9/9
HANNA	Empathy	coarse usable	0.340	0.855	9/9	8/9
HANNA	Engagement	fine-grained	0.243	0.873	9/9	8/9
HANNA	Relevance	coarse usable	0.332	0.764	9/9	8/9
HANNA	Surprise	coarse usable	0.319	0.727	9/9	6/9
Table Hanna-2: Raw vs. Calibrated EMD

Dataset	Dimension	Improved	Raw EMD ↓	Calibrated EMD ↓	Δ
HANNA	Coherence	9/9	2.765	1.457	1.308
HANNA	Complexity	9/9	2.276	1.373	0.903
HANNA	Empathy	9/9	2.492	1.338	1.155
HANNA	Engagement	9/9	2.057	1.328	0.729
HANNA	Relevance	9/9	1.710	1.096	0.614
HANNA	Surprise	9/9	2.405	1.150	1.255
As it can be observed, calibration lowers EMD in all 54 judge–dimension evaluations. Thus, benchmark resolution, instrument fit, and downstream fidelity remain distinct and nonredundant sources of information beyond correlation.

Q2. Practical impact of the proposed framework. Thank you for your on-point question. To answer it, we quantified how often the framework changes an operational decision across all 15 dataset–dimension settings (SummEval, HiTZ-BASSE, HANNA), relative to the standard practice of selecting the judge with the highest raw system-level correlation.

Operational comparison	Changed outcomes
Raw-score vs latent Spearman winner	6/15 (40.0%)
Raw-score vs Stage-2-gated rank winner	9/15 (60.0%)
Raw-score vs pairwise-fidelity (nSMF) winner	10/15 (66.7%)
Raw-score vs risk-sensitive winner, conditional on a judge being selected (9/15)	9/9 (100%)
Framework refusals (Stage 1/2)	4/15 (26.7%)
Risk abstentions after Stages 1–2	2/15 (13.3%)
Moving from raw score averages to the calibrated latent scale changes the rank winner in 6/15 settings. After applying the Stage-2 instrument-admissibility gate, the complete rank-oriented outcome differs from raw correlation in 9/15 settings. Selecting for pairwise fidelity rather than rank correlation changes the outcome in 10/15.

The number of changed outcomes is larger for the risk-sensitive policy. Across all 15 settings, its final operational outcome differs from correlation-only selection: it selects a different judge in nine settings, refuses selection because the Stage-1 or Stage-2 measurement prerequisites fail in four, and abstains because no admissible judge satisfies the declared FSR constraint in two.

Concrete HANNA cases show why these are not arbitrary rank perturbations. For Complexity, raw correlation selects DeepSeek-v3.2 (
 =0.945), while GPT-OSS-20B is better on latent rank (0.936 vs. 0.873) and nSMF (0.855 vs. 0.801). Both exceed the FSR tolerance, so the risk-sensitive policy selects Gemma-3-27B (FSR =0.286). For Relevance, Qwen3-14B is strongest for rank and nSMF (
 =0.782
0.500$; GPT-OSS-20B retains high nSMF (0.821) while satisfying the constraint (FSR=0.214). The selected judge therefore depends on the downstream claim and acceptable error profile, not on a universal notion of “best correlation.”

Q3. Guidance for practitioners

Although the original section 3.4 describes the decision protocol, we acknowledge it could be presented in a more clear manner. To this end, and following your recommendations, we created a flowchart (shown below) and explicit guidance linking each downstream claim to the appropriate Stage-3 objective. These all will be added to section 3.4.

Declare the downstream claim
    ├─ Stage 1: ruler audit (rater/item MNSQ · Δ95/Spread80 · supported resolution)
    │     unacceptable ──────────────────► REFUSE leaderboard
    │     blunt ─────────────────────────► WARN: exploratory / coarse claims only
    │     coarse-usable / fine ──────────► continue (claim granularity capped by band)
    ├─ Stage 2: instrument audit (judge infit/outfit MNSQ on the linked scale)
    │     Infit or Outfit outside range ─► exclude that judge
    │     no judge remains ──────────────► REFUSE judge selection
    └─ Stage 3: objective chosen by claim type
          rank-only leaderboard ─────────► calibrated rank agreement
          pairwise fidelity ─────────────► maximize nSMF
          risk-sensitive pairwise ───────► maximize nSMF subject to FSR ≤ τ
          distribution substitution ─────► calibrated ordinal EMD

          no judge satisfies the declared
          Stage-3 requirement ───────────► ABSTAIN
          
Output: SELECT judge │ WARN (restricted claims) │ ABSTAIN │ REFUSE
The practical mapping is therefore:

Intended use	Primary selection criterion	Optional diagnostics
Preserve leaderboard order	Latent Spearman	Transfer intervals
Preserve human-supported pairwise distinctions	nSMF	Direction and uncertainty decomposition
Avoid unsupported system separations	nSMF subject to FSR 
Human and judge supported-resolution summaries
Substitute the human rating distribution	Calibrated ordinal EMD	JSD and event-level Brier scores
The stages answer different questions. Stage 1 determines which distinctions the human benchmark can support. Stage 2 determines which judges are admissible instruments on that scale. Stage 3 selects among those judges according to the actual downstream objective. Transfer intervals do not participate in judge selection; they are post-selection diagnostics assessing the coverage and precision of held-out-system predictions.

The thresholds are operational choices rather than universal constants. They are therefore exposed as part of the decision policy, and we report the corresponding sensitivity analysis (detailed in Reviewer 8Gks W2 response) rather than imply that a single setting is canonical.

The additional non-summarization experiment, the explicit decision-change analysis, and the practitioner protocol directly address the three concerns raised in the review. Together, they show that the framework extends beyond summarization, changes operational decisions for identifiable measurement reasons, and can be applied without requiring practitioners to treat every metric as a simultaneous objective.

We hope these results resolve the concerns and we would be grateful if you would take this into account in your final assessment.

Add:
Brings some much-needed statistical sanity to LLM-as-a-judge
Official Reviewby Reviewer zoKm25 Jun 2026, 15:33 (modified: 19 Nov 2026, 05:47)EveryoneRevisions
Summary:
Describes and validates a frame for evaluating LLM-as-a-judge systems that goes well beyond the usual rank correlations and inter-assessor agreement statistics that provide the usual evidence for the validity of the approach. A particularly important consideration, in my view, is if the LLM-judge makes distinctions not supported by human judgments, which I have seen justified by claiming that the LLM-judge is better at making these distinctions. The paper provides theoretical justification for the  framework. Experiments are conducted over two summarization datasets. Results support the conclusions, and in particular highlight the limitations of rank correlations (and especially rank correlation as the only metric).

Contribution Type Check: Yes
Strengths:
LLM-as-a-judge has become standard in many domains and a substantial analysis that goes beyond the usual is much needed. At the same time the paper doesn't take an unwarranted position of rejecting the approach. The paper is readable, experiments are competently conducted and supported. Results are clearly stated. I can't see why we wouldn't accept this.

Weaknesses:
I did lots of searching and scanning, but I don't see a link to any code. I am going to assume that I missed it or that the authors will eventually release it. Appendix A provides lots of details on the implementation, but no link that I can see. The value of this work would be considerably lessened if there's no code for my agent to pick up and use.

I would have been great to see results on something other than summarization, e.g., QA or ranking collections.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Partly
Reproducibility Comments:
I can't find a link to the code or data (as mentioned above). The code needs to be available and useful for this paper to be accepted, and I can't confirm that. The appendix has lots of details on the implementation, so I believe it exists.

Dataset Assessment: Partly
Dataset Comments:
I can't find a link to the code or data (as mentioned above). The code needs to be available and useful for this paper to be accepted, and I can't confirm that. Data availability is not essential. Code availability is.

Limitations:
There is a limitations sections, which includes limitations that I would view as not so serious, so they certainly have been upfront.

Questions:
Is there a link to an anonymous repo that I missed?

Rating: 5: Accept: Technically solid paper, with high impact on at least one sub-area of AI or moderate-to-high impact on more than one area of AI, with good-to-excellent evaluation, resources, reproducibility, and no unaddressed ethical considerations.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
None

Final Justification:
I don't disagree with the weaknesses raised by 35em, but I still feel there's enough here to accept, especially now that I've had an opportunity to take at least a quick look at the code and data. Yes, the paper is a bit rough around the edges but I think people will citea and build on it.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 04:52 (modified: 19 Nov 2026, 05:51)EveryoneRevisions
Rebuttal:
Thank you for the supportive assessment. To address your two concerns, we have: (1) released a frozen, anonymized repository containing the complete implementation, exact configurations, reproducibility notebooks, documented interfaces, and submission-version branch (W1/Q); and (2) evaluated the full framework on HANNA, extending the evidence to open-ended story generation across six subjective dimensions (W2).

W1/Q. Code availability and reproducibility

You did not miss a repository link: no Code URL was included in the original submission. We agree that this limited the reproducibility and practical value that could be assessed from the submission alone.

In response to your explicit request, we have prepared a frozen, anonymized repository. The repository contains:

the complete Stage-1, Stage-2, and Stage-3 implementation;
the exact experiment configurations and seeds;
documented input schemas and a minimal custom-data example;
a configuration-driven command-line entry point;
machine-readable JSON, CSV, and Parquet outputs;
notebooks reproducing the paper, HANNA, and sensitivity analyses;
a programmatic quickstart and infrastructure designed for both human and agent-driven use
The source can be found in the following link: https://anonymous.4open.science/r/TheRulerAndTheJudge-T800/README.md

While auditing the reproducibility artifact, we identified a localized inconsistency in the finite-grid implementation of the Stage-3 support metrics. The submitted implementation correctly computed strict (P(A>B)), but subsequently used the transformation (2P(A>B)-1), which assumes zero equality mass. On the discrete posterior grid, positive (P(A=B)) makes this convention asymmetric. We therefore use the tie-symmetric mid-dominance convention 
 
 equivalently the signed support margin 
.

This correction is confined to support-based Stage-3 quantities, principally supported resolution and FSR. It does not change the statistical models, the three-stage protocol, or the definitions and implementations of latent rank agreement, nSMF, and EMD.

We regenerated the affected analyses using the same data, model specification, configurations, and seeds. To distinguish the convention change from ordinary Bayesian/JAX GPU numerical variation, we computed the strict- and mid-dominance quantities from identical regenerated posterior artifacts. This paired comparison isolates the impact of the correction; other regenerated metrics vary only slightly across runs, typically at the 
 level.

The paired results show that:

the FSR-minimizing judge is unchanged in all nine originally reported dataset–dimension settings;
eight of nine risk-sensitive decisions are unchanged;
for SummEval Relevance, GPT-OSS-20B changes from FSR (0.294) to (0.313), crossing the declared 
 0.30 threshold and changing the operational outcome from selection to abstention;
the principal synthetic endpoint contrast remains unchanged: compression has FSR (0.000), while targeted false confidence has FSR (1.000).
Thus, the correction exposes one additional case in which the framework abstains rather than making an unsupported selection, while leaving the method’s central conclusions and the identity of the FSR-minimizing judge unchanged throughout the original evaluation.

The repository preserves the submitted implementation under a submission-version branch, while the corrected tie-symmetric convention is the documented default. Its configuration-driven pipeline, custom-data example, structured outputs, and programmatic quickstart make the methodological implementation easier to inspect, reproduce, and incorporate into evaluation workflows.

W2. Evidence beyond summarization

We additionally evaluated the complete framework on HANNA, an open-ended story-generation benchmark with 11 story sources and six (four of them new) subjective quality dimensions. Each story received three human ratings, drawn from 22 distinct Mechanical Turk workers. We evaluated the benchmark using the same nine LLM judges employed in the original experiments.

Dimension	Stage 1	
SR	Stage 2 pass	nSMF (>0)
Coherence	coarse usable	0.292	0.818	9/9	7/9
Complexity	fine-grained	0.167	0.873	9/9	9/9
Empathy	coarse usable	0.340	0.855	9/9	8/9
Engagement	fine-grained	0.244	0.873	9/9	8/9
Relevance	coarse usable	0.332	0.764	9/9	8/9
Surprise	coarse usable	0.319	0.727	9/9	6/9
The principal conclusions reproduce under this different generation task. Ruler quality remains dimension-dependent: only Complexity and Engagement support fine-grained distinctions. Stage-2 admissibility also remains necessary but insufficient for downstream validity: all nine judges pass the instrument-fit gate, yet only 6–9 per dimension achieve positive nSMF. Calibration improves ordinal EMD in all 54 judge–dimension evaluations, reducing the mean from (2.284) for raw scores to (1.290) after calibration.

In particular, MT-Bench- and AlpacaEval-style arenas collect (A\succ B), (A\prec B), or tie judgments rather than ordinal ratings. The three-stage validity logic remains applicable, but the current statistical implementation cannot be transferred unchanged (e.g. Bradley–Terry–Davidson).

Taken together, the anonymized implementation and the HANNA extension address the two practical concerns raised in the review: the method can now be independently reproduced and applied through documented, machine-readable interfaces, from programmatic or agent-driven workflows. We hope these additions provide the availability and empirical breadth needed to assess the methodological contribution fully.

Add:
 Replying to Rebuttal by Authors
Official Comment by Reviewer zoKm
Official Commentby Reviewer zoKm04 Aug 2026, 07:18 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Thanks for providing access to the code and data. I continue to believe this paper should be accepted.

Add:
A rigorous study of LLM-as-a-judge systems
Official Reviewby Reviewer 8Gks24 Jun 2026, 18:06 (modified: 19 Nov 2026, 05:47)EveryoneRevisions
Summary:
This paper provides a rigorous examination of LLM-as-a-judge through conditioning on it on the reliability of the underlying human benchmarks. To do this the authors conduct a three state evaluation framework which roughly first measure the reliability of human ratings, then check if the LLM-as-a-judge can be calibrated against the human evals, and finally use the model to test out held-out systems. Their stress test shows clear example how correlation is not enough, and downstream evaluation on SummEval and HiTZ-BASSE shows that there can be cases where LLM-as-a-judge fail for various reasons, and the framework proposed by the authors provide strong insights into how to select useful judges.

Contribution Type Check: Yes
Strengths:
I believe this is an important problem that worth careful examination, and the paper's formulation is quite strong.
The stage breakdown aligns well with validity checks downstream users will likely care about.
While the individual ingredients have precedents in prior work, this paper makes a valuable contribution by organizing them into a coherent framework for evaluating the validity of LLM-as-a-judge pipelines.
Weaknesses:
My main concern is evaluation scope. The proposed framework is positioned as a general protocol for LLM-as-a-judge validation, but the empirical study is limited to two summarization benchmarks, a small number of rubric dimensions, and a fixed pool of nine judge configurations.

hyperparameter sensitivity might make the framework hard to use in real-world applications

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Partly
Dataset Assessment: NA - no dataset included
Limitations:
yes

Questions:
Could the authors test the framework on more influential LLM-as-a-judge settings, such as MT-Bench or AlpacaEval-style benchmarks, to assess whether the proposed diagnostics reveal practical empirical insights beyond the summarization datasets studied here?

Rating: 5: Accept: Technically solid paper, with high impact on at least one sub-area of AI or moderate-to-high impact on more than one area of AI, with good-to-excellent evaluation, resources, reproducibility, and no unaddressed ethical considerations.
Confidence: 3: You are fairly confident in your assessment. It is possible that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work. Math/other details were not carefully checked.
Paper Formatting Concerns:
n/a

Final Justification:
I agree that the rebuttal by the authors make sense, thus I retain my already positive score.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 04:47 (modified: 19 Nov 2026, 05:51)EveryoneRevisions
Rebuttal:
Thank you for the positive assessment. To address your two concerns, we have: (1) evaluated the complete framework on HANNA, extending the empirical evidence beyond summarization to open-ended story generation across six subjective dimensions (W1/Q1); and (2) performed a 375-configuration operational-sensitivity analysis over the human- and judge-support thresholds, FSR tolerance, and Stage-2 MNSQ interval (W2). We also clarify in W1/Q1 why direct application to pairwise arenas requires a substantive Bradley–Terry–Davidson extension which falls outside the scope of this paper (although we are planning to adapt it in future work). Beyond that, we could not find LLM-as-a-judge benchmarks that operate on ordinal scales which we could compare our meta-benchmark to. We hope that our work may help motivate and inform the development of new benchmarks along these lines.

W1/Q1. Evaluation scope and pairwise benchmarks

We evaluated the complete framework on HANNA, an open-ended story-generation benchmark comprising 11 story sources, six subjective quality dimensions, and three human ratings per story drawn from 22 distinct Mechanical Turk workers. We then evaluated the benchmark using the same nine LLM judges employed in the original experiments. HANNA therefore provides a non-summarization test involving a different generation task, system set, and family of subjective criteria.

Dimension	Stage 1	
SR	Stage 2 pass	nSMF 
Coherence	coarse usable	0.292	0.818	9/9	7/9
Complexity	fine-grained	0.167	0.873	9/9	9/9
Empathy	coarse usable	0.340	0.855	9/9	8/9
Engagement	fine-grained	0.244	0.873	9/9	8/9
Relevance	coarse usable	0.332	0.764	9/9	8/9
Surprise	coarse usable	0.319	0.727	9/9	6/9
The central conclusions reproduce under this different task and annotation setting:

First, ruler quality remains dimension-dependent: only Complexity and Engagement support fine-grained distinctions, whereas the other four dimensions are coarse but usable. Second, Stage-2 admissibility remains necessary but insufficient for downstream validity. Although all nine judges pass the instrument-fit gate in every dimension, only 6–9 judges per dimension achieve positive nSMF. Third, calibration improves distributional fidelity in all 54 judge–dimension evaluations: mean ordinal EMD decreases from 2.284 for raw judge scores to 1.290 after calibration, a 43.5% reduction.

These results provide evidence beyond summarization that benchmark resolution, instrument fit, and downstream fidelity remain distinct and nonredundant questions.

We agree, however, that HANNA does not validate the framework on every judgment format. In particular, MT-Bench- and AlpacaEval-style arenas collect 
, 
, or tie judgments rather than ordinal ratings. The three-stage validity logic remains applicable, but the current ordinal implementation cannot be transferred unchanged. Its Rasch measurement layer would need to be replaced by a pairwise formulation such as Bradley–Terry–Davidson, together with pairwise analogues of the Stage-1 ruler diagnostics and Stage-2 instrument-fit tests. We will clarify this scope boundary and the corresponding extension path in the camera-ready if accepted.

W2. Operational-threshold sensitivity

This is a valid concern. We evaluated the complete Cartesian grid over:


and three Stage-2 MNSQ intervals:


This gives 
 configurations across each of the 15 dataset–dimension settings, or 5,625 operational decisions per selection objective. The baseline is 
 0.80, 
 0.30), and both Infit and Outfit within ([0.5,1.5]).

The alternative operational rules were applied to support quantities recomputed from the stored LOOCV posteriors using tie-symmetric mid-dominance convention described in our response to Reviewer zoKm. Among the nine originally reported dataset–dimension settings, the correction leaves the FSR-minimal judge unchanged in all nine and changes one risk-sensitive outcome: for SummEval Relevance, GPT-OSS-20B’s FSR increases from (0.294) to (0.313), crossing the baseline (
 =0.30) threshold and changing the decision from selection to abstention.

Across the complete factorial grid, agreement with the baseline decision is:

Selection objective	Baseline agreement
Rank-oriented selection	88.9%
Unconstrained pairwise selection	88.9%
Risk-constrained selection	68.2%
We also varied each parameter individually. Entries below give the number of changed dataset–dimension outcomes out of 15, with the baseline value shown in the middle where applicable.

Parameter	Values	Rank changes	Pairwise changes	Risk changes
Human support 
0.70/0.75/0.80/0.85/0.90	0/0/0/0/0	0/0/0/0/0	5/4/0/3/5
Judge support 
0.70/0.75/0.80/0.85/0.90	0/0/0/0/0	0/0/0/0/0	3/2/0/1/4
FSR tolerance 
0.20/0.25/0.30/0.35/0.40	0/0/0/0/0	0/0/0/0/0	6/4/0/2/2
MNSQ interval	[0.5,1.3]/[0.5,1.5]/[0.5,2.0]	1/0/4	1/0/4	2/0/0
The interpretation depends on the objective.

For rank-oriented and unconstrained pairwise selection, 
 , 
, and 
 do not enter the selection rule. Their one-at-a-time invariance is therefore structural rather than an empirical robustness result. These objectives change only when the MNSQ interval changes the set of Stage-2-admissible judges. Even across the complete factorial grid, rank and pairwise selections agree with the baseline in 88.9% of cases; for all six HANNA dimensions, both remain unchanged under all 375 configurations.

The risk-constrained objective intentionally depends on 
, 
 , and 
 , because these parameters determine which distinctions count as human-supported, which judge distinctions count as asserted, and how much false separation is permitted. Its lower full-grid stability therefore reflects responsiveness to the declared risk policy rather than instability in the fitted Bayesian models. For example, tightening 
 from 0.30 to 0.20 increases risk abstentions from 2/15 to 7/15, while relaxing it to 0.40 reduces them to 1/15.

This analysis also simplifies practical use of the framework which was a concern to other reviewers. Practitioners do not need to tune all four quantities for every application:

rank-oriented users choose among Stage-2-admissible judges using latent rank agreement;
unconstrained pairwise users choose among them using nSMF;
only risk-sensitive users must additionally declare the support thresholds and acceptable FSR tolerance.
Thus, the operational parameters encode the intended claim and risk policy rather than acting as interchangeable statistical hyperparameters. We will make this distinction explicit and report the sensitivity grid alongside the recommended baseline configuration.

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

