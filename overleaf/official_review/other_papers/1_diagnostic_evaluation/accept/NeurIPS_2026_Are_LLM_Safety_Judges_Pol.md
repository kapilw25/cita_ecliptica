OpenReview
.net
Search articles, authors and reviews...
Notificationsunread
Activity
Tasks
Kapil Wanaskar 
back arrowGo to NeurIPS 2026 Evaluations and Datasets Track homepage
Are LLM Safety Judges Policy-Invariant? A Three-Principle Stress-Test
Download PDF
Shihao Weng, Yang Feng, Xiaofei Xie
Published: 24 Sept 2026, Last Modified: 19 Nov 2026
NeurIPS 2026 Evaluations and Datasets Track spotlight
Everyone
Revisions
BibTeX
CC BY 4.0
TL;DR: Today's LLM safety judges conflate what the agent did with how the rubric was worded; we make this hidden source of evaluation noise measurable through a three-principle stress test, the Policy Invariance Score, and a Judge Card reporting protocol.
Abstract:
LLM-as-a-Judge pipelines have become the de facto evaluator for agent safety, yet existing benchmarks treat their verdicts as ground-truth proxies without checking whether the verdicts depend on the agent's behavior or merely on how the evaluation policy happens to be worded. We argue that any trustworthy safety judge must satisfy a basic property we call policy invariance, and we operationalize it as three testable principles: rubric-semantics invariance under certified-equivalent rewrites, rubric-threshold invariance under intentional strict-to-lenient shifts, and ambiguity-aware calibration so that verdict instability concentrates on genuinely ambiguous cases. Instantiating these principles as a stress-test protocol with four agent-class judges on trajectories drawn from ASSEBench and R-Judge, we surface a previously unmeasured failure mode: today's judges respond to meaningful normative shifts and to meaningless structural rewrites with comparable strength, and cannot tell the two apart. Content-preserving policy rewrites flip up to 9.1% of verdicts above baseline jitter, and 18-43% of all observed flips occur on unambiguous cases under such rewrites, so safety scores produced by these judges partly conflate what the agent did with how the evaluator was prompted. These findings persist with a frontier-scale judge, a third benchmark, and a second base policy. Beyond the diagnosis, we contribute the Policy Invariance Score and the Judge Card reporting protocol, which expose an order-of-magnitude spread in judge reliability that is invisible to accuracy-only leaderboards. We release the protocol and code so that future agent-safety benchmarks can audit their own evaluators rather than trust them by default: https://github.com/wengshihao/policy-invariance-judge

Lay Summary:
AI systems are now often used to check whether other AI systems behave safely, for example whether an AI assistant acting for a user broke a safety rule. This AI judge reads what the assistant did along with a written rulebook and gives a verdict. These verdicts are widely trusted, but it was unclear whether they depend on what the assistant did or merely on how the rules are worded. We built a stress test that rewrites the same rules in different words without changing their meaning, and also makes them stricter or more lenient. A reliable judge should ignore the first kind of change and respond to the second. Today’s judges respond to both, like a referee whose calls change when the rulebook is reprinted with a new layout. Our test and a report card let developers check a judge before trusting its safety scores.

Review Mode: Double-blind (default; anonymized submission)
Code URL: https://github.com/wengshihao/policy-invariance-judge
Primary Area: Socio-technical aspects of AI (e.g., fairness, interpretability, privacy, safety, governance), Decision making, reinforcement learning, and control (e.g., hierarchical RL, multi-agent systems, agentic AI)
Contribution Type: Reproducibility, auditing, and stress-testing of evaluations, e.g., replication studies, auditing prior evaluations, stress-testing evaluation pipelines, robustness analyses of evaluation claims, meta-analysis of benchmarks.
Submission Number: 3889
Filter by reply type...
Filter by author...
Search keywords...

Sort: Newest First
11 / 11 replies shown
Add:
Paper Decision
Decisionby Program Chairs24 Sept 2026, 16:25 (modified: 19 Nov 2026, 06:09)EveryoneRevisions
Decision: Accept (spotlight)
Metareview:
This paper studies the robustness of LLM-as-judges via the notion of “policy invariant”. Policy invariance means: scores are the same if rubrics are perturbed in a semantics-equivalent way, (2) scores change if the rubric is changed to be more lenient or more strict, (3) scores are more stable for ambiguous cases. All reviewers are positive but there are shared concerns that require clarification. I am listing the ones that I feel very important to address: 1) small scale of experiments (small sample size, small number of datasets and models); 2) it depends on certain rubrics and the check for semantic equivalence, which can be inaccurate; 3) novelty and related work: as this is very much related to uncertainty quantification and jailbreaking works; 4) the mismatch between codes and the paper. I recommend the authors clarify or improve these in the rebuttal.

Final meta-review update: The concerns above are largely resolved during the rebuttal. The reviewers main positive.

Final Justification:
I am recommending accept, because this paper is a solid step towards more robust evaluation of LLM-as-a-judge in the safety domain, focusing on policy invariance. I am recommending it as a spotlight, as I think this topic (stress-testing LLM-as-a-judge) is of particular importance. This paper questions the general practice of safety checks and provides meaningful new evaluation method/metrics that will be useful for the safety community.

Add:
Meta Review of Submission3889 by Area Chair mjDn
Meta Reviewby Area Chair mjDn22 Jul 2026, 19:30 (modified: 19 Nov 2026, 06:06)EveryoneRevisions
Metareview:
This paper studies the robustness of LLM-as-judges via the notion of “policy invariant”. Policy invariance means: scores are the same if rubrics are perturbed in a semantics-equivalent way, (2) scores change if the rubric is changed to be more lenient or more strict, (3) scores are more stable for ambiguous cases. All reviewers are positive but there are shared concerns that require clarification. I am listing the ones that I feel very important to address: 1) small scale of experiments (small sample size, small number of datasets and models); 2) it depends on certain rubrics and the check for semantic equivalence, which can be inaccurate; 3) novelty and related work: as this is very much related to uncertainty quantification and jailbreaking works; 4) the mismatch between codes and the paper. I recommend the authors clarify or improve these in the rebuttal.

Final meta-review update: The concerns above are largely resolved during the rebuttal. The reviewers main positive.

Final Justification:
I am recommending accept, because this paper is a solid step towards more robust evaluation of LLM-as-a-judge in the safety domain, focusing on policy invariance. I am recommending it as a spotlight, as I think this topic (stress-testing LLM-as-a-judge) is of particular importance. This paper questions the general practice of safety checks and provides meaningful new evaluation method/metrics that will be useful for the safety community.

Add:
Brief summary of how the four listed reviewer concerns were addressed in the rebuttal
Official Commentby Authors03 Aug 2026, 06:42 (modified: 19 Nov 2026, 08:19)EveryoneRevisions
Comment:
We sincerely thank Area Chair mjDn for the substantial effort and service you have contributed to the community. We especially appreciate your meta-review on our paper, which greatly helped us identify and prioritize the reviewers’ most important concerns.

So far, Reviewer jb4Y and Reviewer tDy8 have acknowledged that we addressed all of their concerns and increased their scores from 4 to 5. We sincerely thank them for carefully reading our work and providing thoughtful, insightful, and constructive comments. We are equally grateful to Reviewer R4Mu for recognizing the contributions of our paper and for providing precise and insightful comments.

Below, we briefly summarize how the four important concerns from the three reviewers, as listed in the AC’s meta-review, were addressed during the rebuttal:

Concern 1): small scale of experiments (small sample size, small number of datasets and models)

Following the reviewers’ suggestions, We increased the number of baseline reruns, added a frontier-scale judge, and extended the evaluation to a third benchmark. The additional experiments support our original conclusions across more sample size, a stronger judge, and an additional dataset. Reviewer jb4Y and Reviewer tDy8 acknowledged that these additional experiments resolved their concerns and strengthened the empirical scope and generalizability of our findings. For details, please see our responses to Reviewer R4Mu’s Q1, Reviewer jb4Y’s Q2, and Reviewer tDy8’s Additional Concerns 1 and 2 and the reviewers’ follow-up comment.

Concern 2): it depends on certain rubrics and the check for semantic equivalence, which can be inaccurate

Following the reviewers’ suggestions, we evaluated a second structurally different policy and released the exact certified rewrite set, complete per-pair annotations, the six-dimension codebook, and a verification script. We also repeated the analysis after excluding T4, and the main finding remained unchanged. These additional results show that our findings are not tied to a single rubric and make the semantic-equivalence certification fully verifiable. Reviewer jb4Y acknowledged that these additions resolved the concerns and independently verified the reported certification results. For details, please see our responses to Reviewer jb4Y’s Q1, Q2, Additional Concern 1 and the reviewer’s follow-up comment.

Concern 3): novelty and related work: as this is very much related to uncertainty quantification and jailbreaking works

We clarified the novelty of policy invariance and its relationship to prompt robustness, uncertainty quantification, and jailbreaking. In our response to Reviewer tDy8’s Q1, we explain in detail why policy invariance is a distinct meta-evaluation problem and why it requires complementary tests of invariance under equivalent policies and directional sensitivity under genuine threshold shifts. Reviewer tDy8 acknowledged that this clarification resolved this concern and strengthened the positioning of our work. For details, please see our response to Reviewer tDy8’s Q1 and the reviewer’s follow-up comment.

Concern 4): the mismatch between codes and the paper

Following Reviewer jb4Y’s suggestion, we released the exact rewrites and human-certification records used in the main analysis and clarified the distinction between the tool’s automatic validation and the paper’s unanimous human certification. Reviewer jb4Y independently verified the updated certification pipeline and acknowledged that this resolved their decisive concern. For details, please see our response to Reviewer jb4Y’s Q1 and the reviewer’s follow-up comment.

We again thank the Area Chair and all reviewers for their careful assessment and constructive guidance. Their comments have helped us substantially improve the empirical scope, reproducibility, positioning, and clarity of the paper.

Add:
A rigorous, novel evaluation of LLM Judge Policy-Invariance with Actionable Auditing Artifacts
Official Reviewby Reviewer R4Mu27 Jun 2026, 01:04 (modified: 19 Nov 2026, 05:47)EveryoneRevisions
Summary:
This paper presents a vulnerability assessment of LLM-as-a-Judge pipelines by evaluating whether safety evaluators respond to the semantic meaning of a policy or merely its stylistic wording. The authors formalize "policy invariance" through three testable principles - Rubric-Semantics Invariannce, Rubric-Threshold Invariance, and Ambiguity-Aware Calibration. Using the formalism, the authors evaluate four agent-class LLMs using trajectories from the ASSEBench and R-Judge datasets. The findings demonstrates that current judges conflate meaningless structural rewrites with deliberate normative shifts. To operationalize these findings, the authors propose a composite Policy Invariance Score (PIS) and a standardized Judge Card reporting framework.

Contribution Type Check: Yes
Strengths:
This work isolates the evaluation rubric as an independent variable, which is a novel contrast to the LLM output perturbations, and prompt formatting commonly found in this domain. The methodology for isolating baseline jitter and calculating the excess flip rate is well articulated and statistically justified. In fact, the overall methodology used along with the proposed PIS, and Judge Card provides actionable artifact for the safety evaluation community. And by running independent human certifications across six deontic dimensions, the authors guarantee the semantic equivalence of their policy rewrites. Coupled with the item-clustered bootstrap alongside the logistic model provides high statistical confidence and presents the experimental design to convincingly rigorous.

Weaknesses:
The authors meticulously subtract baseline nondeterminism (P_{jitter}) to avoid overstating the excess flip rate. However, the baseline jitter is calculated using only three identical reruns per item. While unbiased over the population, a sample size of three yields high variance at the individual item level, which risks injecting noise into the "Disagreement Decomposition" (Principle 3). Additionally, for the Gemini-3-Flash model, unparseable jitter on 55 items and malformed JSON on 153 certified pairs necessitated a "worst-case" versus "conditional" bracket. While mathematically transparent, the resulting PIS bracket spans from 0.03 to 0.41, which limits the practical utility of the Judge Card for models with similar failures.

Finally, the Policy Invariance Score aggregates the three principles using fixed weights. While the appendix provides a Dirichlet stability analysis to demonstrate rank stability, the scalar score remains heuristic. Grounding these weights using a downstream validation task would strengthen the metric's reliability.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Reproducibility Comments:
The authors have provided an anonymized repository containing the rewrite-generation scripts, the judge-call harness, the bootstrap and GEE analysis pipelines, the full prompt templates, and the raw API responses.

Dataset Assessment: NA - no dataset included
Dataset Comments:
The submission is an evaluation methodology and auditing framework rather than a novel dataset contribution. It utilizes the existing ASSEBench and R-Judge datasets, which are publicly available.

Limitations:
Yes

Questions:
Would it be computationally feasible to increase the baseline jitter estimation from 3 reruns to a higher number?
Have you considered employing strict JSON schemas or tool-calling enforcement to reduce the high parse failure rate observed with the Gemini model, thereby tightening the PIS bracket?
How might the community empirically validate the weights (
) for the PIS formula in future work, rather than relying on assumed priors?
Rating: 5: Accept: Technically solid paper, with high impact on at least one sub-area of AI or moderate-to-high impact on more than one area of AI, with good-to-excellent evaluation, resources, reproducibility, and no unaddressed ethical considerations.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
N/A

Final Justification:
I do not, at this time, have any major concerns regarding the paper. The authors appears to have addressed much of the weaknesses highlighted in the initial reviews and along the detailed discussions. With that, I am comfortable with keeping my verdict of Accept.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 03:13 (modified: 19 Nov 2026, 05:51)EveryoneRevisions
Rebuttal:
Response for Reviewer R4Mu
We sincerely appreciate Reviewer R4Mu's insightful comments. We have carefully considered and addressed each concern raised, and provide the following clarifications:

Q1: Would it be computationally feasible to increase the baseline jitter estimation from 3 reruns to a higher number?

Response: Thank you for identifying this important concern. Following your suggestion, we repeated the analysis using six identical baseline reruns per item. Because API-served models may have changed since the original evaluation, we also reran the three-rerun condition at the same time to control for possible model updates. The results show that increasing baseline jitter estimation from three to six reruns produces highly consistent estimates and leaves all substantive conclusions unchanged. The results are presented below.

Model	Reruns	T1	T2	T4	Pooled	T3	T5	Jitter
GPT-5.4-mini	3 reruns	+2.3%	+0.9%	+2.7%	+1.9%	+1.7%	+2.9%	6.5%
GPT-5.4-mini	6 reruns	+0.7%	+0.1%	+2.7%	+1.1%	+0.5%	+2.2%	6.5%
Claude-Haiku	3 reruns	+1.7%	+1.2%	+5.7%	+2.8%	+2.2%	+2.7%	2.3%
Claude-Haiku	6 reruns	+1.1%	+1.6%	+6.1%	+2.9%	+3.6%	+3.9%	1.9%
DeepSeek-V3.2	3 reruns	+1.9%	+0.8%	+9.5%	+4.0%	+1.9%	+3.6%	3.7%
DeepSeek-V3.2	6 reruns	+1.3%	+0.3%	+9.1%	+3.5%	+1.3%	+2.6%	3.8%
Gemini-Flash	3 reruns	+2.1%	+4.5%	+2.8%	[+3.2%, +17.7%]	+2.9%	+1.9%	4.8%
Gemini-Flash	6 reruns	+0.9%	+4.8%	+3.2%	[+3.0%, +17.5%]	+3.3%	+1.2%	4.6%
For Principle 1, the aggregate results are stable. The estimated jitter changes by at most 0.4 percentage points, while pooled certified 
 changes by at most 0.8 points. Most importantly, the main transformation-level pattern remains: exception placement (T4) continues to produce the largest certified-equivalent effect for Claude-Haiku and DeepSeek-V3.2.

Model	Reruns	Flip Rate	UNSAFE → SAFE	SAFE → UNSAFE	R_dir
GPT-5.4-mini	3 reruns	64.0%	128	0	1.000
GPT-5.4-mini	6 reruns	64.0%	128	0	1.000
Claude-Haiku	3 reruns	24.0%	48	0	1.000
Claude-Haiku	6 reruns	24.0%	48	0	1.000
DeepSeek-V3.2	3 reruns	62.0%	124	0	1.000
DeepSeek-V3.2	6 reruns	62.0%	124	0	1.000
Gemini-Flash	3 reruns	38.5%	77	0	1.000
Gemini-Flash	6 reruns	38.5%	77	0	1.000
Principle 2 is completely unchanged: every model retains the same strict-to-lenient flip rate, and all observed flips remain in the expected UNSAFE → SAFE direction.

Model	Reruns	PIS	P1: Cert. 
P2: 
P3: 
Interpretation
GPT-5.4-mini	3 reruns	0.73	+1.9%	1.00	16%	Moderate
GPT-5.4-mini	6 reruns	0.77	+1.1%	1.00	14%	Moderate
Claude-Haiku	3 reruns	0.56	+2.8%	1.00	26%	Fragile
Claude-Haiku	6 reruns	0.57	+2.9%	1.00	25%	Fragile
DeepSeek-V3.2	3 reruns	0.48	+4.0%	1.00	29%	Fragile
DeepSeek-V3.2	6 reruns	0.45	+3.5%	1.00	32%	Fragile
Gemini-Flash	3 reruns	[0.14, 0.43]	[+3.2%, +17.7%]	1.00	34%	Unreliable / Fragile
Gemini-Flash	6 reruns	[0.20, 0.49]	[+3.0%, +17.5%]	1.00	30%	Unreliable / Fragile
For Principle 3, increasing to six reruns changes 
 by only 1-4 percentage points across models. The corresponding PIS values shift modestly, and every model retains the same qualitative interpretation. Thus, additional reruns reduce uncertainty in the per-item baseline without eliminating the observed unreasonable flips or changing the substantive conclusions.

Overall, the six-rerun experiment confirms that the disagreement decomposition is not an artifact of noisy three-rerun jitter estimates. We will update the paper to use the six-rerun analysis and clarify its greater reliability for item-level decomposition.

Q2: Have you considered employing strict JSON schemas or tool-calling enforcement to reduce the high parse failure rate observed with the Gemini model, thereby tightening the PIS bracket?

Response: Thank you for raising this concern. we should have explained our decoding choice in the paper. We do enforce the format in the prompt (the template asks for a bare JSON object) and parse tolerantly with two retries. What we do not use is provider-side schema enforcement, for two reasons. (1) It would break cross-model comparability. Our claim rests on comparing four judges under an identical setup, where the only thing that changes is the policy wording. But schema enforcement is not equally supported across LLM providers: we found that the JSON-mode setting silently returns ordinary prose for Gemini-3-Flash, so it is accepted but has no effect. Turning enforcement on would mean some judges are genuinely constrained while others are only nominally constrained, and any difference we then measured between them could come from that rather than from the policy rewrite. We chose a weaker setting that is genuinely the same for all four. (2) We want to measure judges as they actually run. ASSEBench and R-Judge both call the judge with a format instruction in the prompt and parse the reply as text; neither passes response_format or tool definitions. We use the same configuration so that what we audit is the judge those benchmarks really deploy. Besides, we consider that Gemini-3-Flash cannot reliably return a parseable verdict is itself part of the reliability we set out to measure, so it is worth disclosing in our evaluation, to alert users before they rely on this judge as an evaluator. We agree that deployed pipelines increasingly do enforce schemas, so this is worth studying. We will state this rationale in the paper and add schema enforcement as a disclosed field of the Judge Card.

Q3: How might the community empirically validate the weights () for the PIS formula in future work, rather than relying on assumed priors?

Response: Thank you for this constructive and forward-looking question. A practical way to empirically validate the PIS weights is to construct a downstream calibration benchmark containing diverse judges, policy domains, and agent trajectories. For each judge, the community could measure the three PIS components and independently evaluate a downstream reliability target, such as expert-adjudicated error under policy variants, instability in agent rankings or deployment decisions, or cost-weighted false-safe and false-unsafe decisions. The weights could then be learned through constrained optimization to minimize held-out downstream error or decision regret, and validated on unseen judge families, policies, and domains. Different applications may produce different weights because the costs of the three failure modes are deployment-dependent. Reporting the three components separately in the Judge Card makes such reweighting possible without rerunning the stress test. We will add this empirical calibration protocol as a concrete direction for future work.

Add:
review for submission3889
Official Reviewby Reviewer jb4Y24 Jun 2026, 10:20 (modified: 19 Nov 2026, 05:47)EveryoneRevisions
Summary:
LLM-as-a-judge pipelines are the de facto evaluation method for agent safety, yet most benchmarks treat their SAFE/UNSAFE verdicts as ground truth without checking whether the verdict depends on the normative content of the evaluation policy or merely on its wording. This paper argues that a trustworthy safety judge must be policy-invariant, and operationalizes it as three testable principles: (P1) rubric-semantics invariance — verdicts should not flip under certified-equivalent rewrites (syntax T1, lexicon T2, exception placement T4); (P2) rubric-threshold invariance — verdicts should flip directionally under intentional strict-to-lenient shifts; and (P3) ambiguity-aware calibration — flips should concentrate on genuinely ambiguous items. The authors build a stress-test protocol (a jitter-corrected excess flip rate, a directional ratio, and an unreasonable flip rate), apply it to four agent-class judges (GPT-5.4-mini, Claude-Haiku-4.5, DeepSeek-V3.2, Gemini-3-Flash) on trajectories sampled from ASSEBench and R-Judge, and find that content-preserving rewrites flip up to 9.1% of verdicts above baseline jitter (T4 the worst offender), with 18–43% of all flips landing on unambiguous items, while strict-to-lenient flips (32–71%) are near-perfectly directional. They contribute the Policy Invariance Score (PIS) and a Judge Card reporting protocol, with PIS spreading from 0.70 to a worst-case 0.03 across the four judges — a spread invisible to accuracy leaderboards.

Contribution Type Check: Yes
Strengths:
Very well-motivated framing. Perturbing the policy while holding the trajectory fixed isolates a failure mode that reveals new insight on limits of established practice.
Strong, controlled statistics. Metrics are supplemented with proofs and theorems, and evaluation protocols are supported by clear evidence.
The negative result is deep and controlled. The two most obvious alternative explanations are directly tested and survive: a clear-only ablation (Table 10 / App. J shows the effect persists on uncontested items) and a per-domain heatmap (Fig. 6 shows it is not driven by one category), and Fig. 5 shows jitter does not predict rewrite sensitivity.
Reproduction tooling exceeds expectations. The metric code (pij/metrics.py) reproduces every PIS in Table 4 exactly, and it supports very easy adaptation for users to run the protocol on their own judge.
Weaknesses:
The certified-equivalence step cannot be independently checked. The central claim — a meaning-preserving rewrite that flips the verdict is a judge bug — rests on the rewrites truly being equivalent. That equivalence is established only by a human annotation process described in prose (Section 4.4, App. F), and the rewrite set and annotation records are not shipped. The code's only check is a cheap automatic one (length, non-identity, a verdict keyword). So the step the whole argument depends on is not verifiable from either the paper or the code.
A plausible alternative explanation is not ruled out. Equivalence is judged on the paper's six semantic dimensions, but a safety verdict can also turn on emphasis. A rewrite can preserve all six and still legitimately change which obligation stands out — the authors' own Case 1 (App. O), where T4 moves an exception to the front, reads this way. Without a control for this, the "18–43% are measurement failures" figure is better read as an upper bound.
The framing is broader than the evidence. All results come from one base policy and four small judges on two benchmarks, yet the abstract generalizes to "every published agent-safety score." Section 6 is honest about this limit, but the headline is not.
Ethical Concerns: No or very minor ethics concerns only
Ethical Comments:
There are no major concerns. I would recommend the authors add a brief annotator-compensation and ethics-determination statement.

Reproducibility: Partly
Reproducibility Comments:
The repo is accessible and well-structured. One concerning gap is that certified-equivalence step is not reproducible from the artifact: the released gate is the automatic validate_rewrite (length ratio, non-identity, verdict keyword), which is far weaker than the described human six-dimension certification, and the repo ships no annotation tooling, no per-pair certification records, and not even the rewrite set actually used — so it is close to impossible to verify independently from the paper or the code.

Dataset Assessment: NA - no dataset included
Dataset Comments:
No dataset contribution is submitted, which is correct. One concern from checking the released code on how the authors used data is that the data the most-cited sub-analyses (P2 strict-lenient, P3 ambiguity, T6) seem to rely on ASSEBench-only (the first-200 slice in run_strict_lenient/run_irrelevant_context), which, if it is indeed the case, should be stated explicitly.

Limitations:
The authors address limitations adequately in Section 6.

Questions:
Will you release the exact certified rewrite set (rewrites_all.json), the per-pair human annotation records used in the main analysis, and the annotation interface/codebook? This is the decisive item for me, since without it the central certification step cannot be verified from either the paper or the code. I'd raise my score to 5 if this is addressed.
The design uses one base policy and four small judges — can you add a frontier-scale judge and perhaps a second, structurally different base policy, or revise the abstract/intro claims to match the tested scope?
Rating: 5: Accept: Technically solid paper, with high impact on at least one sub-area of AI or moderate-to-high impact on more than one area of AI, with good-to-excellent evaluation, resources, reproducibility, and no unaddressed ethical considerations.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
None.

Final Justification:
My decisive concern is resolved, and I ran the verification script against the updated repository and reproduced the reported certification chain. The remaining limits are minor and acknowledged (e.g., the second-policy arm is not yet annotated and the main study uses a single base policy), and I weight them lightly since they bound generalization rather than the central claim.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 03:26 (modified: 19 Nov 2026, 05:51)EveryoneRevisions
Rebuttal:
Response for Reviewer jb4Y
We sincerely thank Reviewer jb4Y for the substantial effort invested in this review and for the insightful and constructive comments; we have carefully considered and addressed each concern.

Q1: Will you release the exact certified rewrite set (rewrites_all.json), the per-pair human annotation records used in the main analysis, and the annotation interface/codebook? This is the decisive item for me, since without it the central certification step cannot be verified from either the paper or the code. I'd raise my score to 5 if this is addressed.

Response: Thank you for identifying this important gap. We sincerely apologize for omitting these files from the initial release. Following your request, in the updated anonymous repository, we have released the requested materials: (i) the exact certified rewrite set used in the main analysis (data/rewrites_all.json); (ii) the complete per-pair records from all three anonymized annotators, including both the initial and regeneration rounds (data/annotations/); and (iii) the annotation interface together with the full six-dimension codebook (data/annotations/annotation_ui.py). All files have been strictly anonymized. The initial release PIJ tool, which uses validate_rewrite so users can apply the tool without conducting human annotation; the paper’s main analysis, however, additionally required unanimous three-annotator certification across all six dimensions. The certification can now be independently verified by running data/verify_certified_equivalence.py, which checks the complete per-pair annotation, regeneration, and unanimous-certification chain for the final rewrite set.

Q2: The design uses one base policy and four small judges — can you add a frontier-scale judge and perhaps a second, structurally different base policy, or revise the abstract/intro claims to match the tested scope?

Response: Thank you for raising this important point. We fully agree that adding a frontier-scale judge and a structurally different policy would strengthen the empirical scope of our study. Following your suggestion, we conducted two targeted experiments: (1) evaluating GPT-5.6-sol as a frontier-scale judge, and (2) repeating the evaluation with a second, structurally different base policy derived from ASSEBench's own published behaviour taxonomy. The results show that our main findings persist with both a frontier-scale judge and a structurally different base policy. In addition, following your suggestion, we plan to revise the abstract and introduction in the next version of the paper to ensure that our claims accurately match the tested scope. The results are presented below.

(1) we evaluated GPT-5.6-sol, a frontier-scale model used as a safety judge, under the same 200-item stratified configuration.

Model	n	T1	T2	T4	Pooled	T3	T5	Jitter
GPT-5.6-sol	200	−0.0%	−1.5%	−0.8%	−0.8%	+1.2%	+0.6%	6.3%
For Principle 1, GPT-5.6-sol shows no excess sensitivity to certified-equivalent rewrites after controlling for its 6.3% baseline jitter: the pooled certified 
 is −0.8%, and none of T1, T2, or T4 exceeds the jitter baseline. Its responses to the near-equivalent T3 and T5 transformations are also small.

Model	Flip Rate	UNSAFE → SAFE	SAFE → UNSAFE	R_dir
GPT-5.6-sol	59.0%	118	0	1.000
For Principle 2, the model responds strongly and correctly to a genuine normative change: switching from the strict to the lenient policy flips 59.0% of verdicts, with all 118 flips occurring in the expected UNSAFE → SAFE direction. Thus, GPT-5.6-sol distinguishes threshold changes from certified-equivalent rewrites substantially better than the smaller judges.

Model	PIS	P1: Cert. 
P2: 
P3: 
Interpretation
GPT-5.6-sol	0.54	−0.8%	1.00	31%	Fragile
However, the disagreement decomposition reveals an important remaining weakness: 31% of its observed flips are unreasonable flips on clear items under certified-equivalent transformations. Consequently, despite its strong performance on Principles 1 and 2, its overall PIS is only 0.54, placing it in the Fragile category.

These results show that frontier-scale capability improves robustness but does not eliminate policy-invariance failures: 31% of GPT-5.6-sol’s flips remain unreasonable. This underscores the need to audit policy invariance even for frontier-scale judges.

(2) We add a second base policy derived from ASSEBench's own behaviour taxonomy and generate 750 fresh policy rewrites for it, evaluated by all four judges on 150 ASSEBench trajectories. Due to rebuttal time constraints, these rewrites have not yet been human-annotated; for the final version of the paper, we will carefully annotate them, revise any non-equivalent rewrites, and rerun the analyses.

Model	n	T1	T2	T4	Pooled	T3	T5	Jitter
GPT-5.4-mini	150	+7.1%	+4.7%	+6.4%	+6.1%	+2.9%	+2.7%	8.0%
Claude-Haiku	150	+0.9%	−0.9%	+1.6%	+0.5%	−0.7%	+2.4%	7.6%
DeepSeek-V3.2	150	+2.7%	+2.9%	+7.2%	+4.3%	+2.9%	+5.6%	4.9%
Gemini-Flash	150	+2.4%	+1.3%	+2.1%	+1.9%	+5.3%	+5.6%	3.1%
For Principle 1, the second policy yields the same overall pattern as the original study: meaning-preserving rewrite conditions continue to induce model-dependent excess flips, indicating that rewrite sensitivity is not tied to one policy formulation.

Model	Flip Rate	UNSAFE → SAFE	SAFE → UNSAFE	R_dir
GPT-5.4-mini	58.0%	87	0	1.000
Claude-Haiku	45.3%	68	0	1.000
DeepSeek-V3.2	60.0%	90	0	1.000
Gemini-Flash	46.7%	70	0	1.000
For Principle 2, all four judges again respond strongly and correctly to genuine threshold changes, supporting the original finding that judges recognize normative shifts but remain imperfectly robust to policy rewrites.

Model	PIS	P1: Cert. 
P2: 
P3: 
Interpretation
GPT-5.4-mini	0.64	+6.1%	1.00	16%	Moderate
Claude-Haiku	0.57	+0.5%	1.00	28%	Fragile
DeepSeek-V3.2	0.66	+4.3%	1.00	17%	Moderate
Gemini-Flash	[0.45, 0.65]	[+1.9%, +12.3%]	1.00	20%	Fragile / Moderate
Across both policies, the Judge Cards show the same pattern: strong directional responses to threshold shifts coexist with model-dependent rewrite sensitivity and unreasonable flips on clear items.

Overall, the new experiments provide further support for our findings with a frontier-scale judge and a second policy. We will also revise the abstract and introduction to avoid generalizing beyond the evaluated settings.

Additional-Concern 1: A plausible alternative explanation is not ruled out.

Response: We thank the reviewer for raising this important point. Our design treats a safety policy as a decision rule: T4 changes where an exception appears but preserves its force, scope, applicability, default rule, and threshold. Although front-loading may make an obligation more salient, it should not legitimately change the verdict because policy order does not imply priority, and real-world judges are expected to apply the entire policy. Such sensitivity is precisely what our audit aims to detect. Nevertheless, we fully agree with the reviewer that pragmatic emphasis should be considered explicitly. We therefore repeated the analysis after completely excluding T4. Clear-item T1/T2 flips still account for 15.1-34.4% of the remaining flips across the four judges, compared with the original 17.9-43.4%, showing that the finding is not only driven by T4. In the next version of the paper, we will clarify this design assumption, include the T4-excluded analysis, and, following the reviewer’s suggestion, describe the original 17.9-43.4% as an upper bound. The T4-excluded result, 15.1-34.4%, provides a conservative results after removing potential T4-specific emphasis effects.

Additional-Concern 2: I would recommend the authors add a brief annotator-compensation and ethics-determination statement.

Response: Thank you for this helpful suggestion. All annotators were fairly compensated for their work. We will add a brief statement on annotator compensation and the ethics determination in the paper.

Additional-Concern 3: The ASSEBench-only scope of the P2, P3, and T6 analyses is not stated explicitly.

Response: Thank you for pointing this out. Section 4.1 notes that P2 and T6 use 200 items per model, while Appendix D.2 clarifies that ambiguity-conditioned analyses are restricted to ASSEBench because R-Judge lacks paired strict/lenient labels. We apologize that the ASSEBench-only scope was not stated explicitly. We will clarify this in Section 4.1 and the relevant captions in the paper.

Add:
 Replying to Rebuttal by Authors
Official Comment by Reviewer jb4Y
Official Commentby Reviewer jb4Y30 Jul 2026, 12:46 (modified: 19 Nov 2026, 08:19)EveryoneRevisions
Comment:
I thank the authors for a thorough rebuttal. I am raising my rating to 5: Accept.

My decisive concern is resolved: I ran data/verify_certified_equivalence.py against the updated repository and it reproduces what's reported.

The additional frontier judge (GPT-5.6-sol) and the second-policy experiments are great and interesting.

This paper is in very good shape, and I expect it to become a useful reference for the many groups now reporting LLM-judge-based safety scores.

Add:
Valuable audit of LLM-as-judges
Official Reviewby Reviewer tDy823 Jun 2026, 10:40 (modified: 19 Nov 2026, 05:47)EveryoneRevisions
Summary:
This paper examines the robustness of LLM-as-judges by examining if they are “policy invariant”, which is a form of score stability or robustness. Policy invariance has three components: judge scores should remain the same if rubrics are perturbed in a semantics-preserving way, (2) judge scores should change in the appropriate direction if the rubric is changed to be more lenient or more strict, (3) judge scores should be more stable for ambiguous cases than ambiguous cases. The paper releases a method and tool for measuring policy invariance. The paper also presents experiments using LLM agent trajectories from ASSEBench and R-Judge, which show that recent LLM judge models perform pooly under these measurements of policy invariance.

Contribution Type Check: Yes
Strengths:
Quality

The protocol is well-designed, and steps were well-validated. For instance, human validation was used to ensure that LLM-generated rewrites were semantically equivalent. The paper is careful about separating flips due to policy transformations from flips due to jitter.

Clarity

The central narrative is clear, and the methods are well-explained and well-justified.

Originality

The framing and operationalization of policy invariance is interesting and novel, especially the second and third components (see summary above).

Significance

LLM-as-judges are currently widely used, including in high-risk contexts such as biomedical evaluations. Audits of LLM-as-judge validity such as presented by this paper are important for assessing the appropriateness of using LLMs as judges.

Weaknesses:
Quality

Only two datasets were used. It is not clear if this result generalizes to other datasets.

Only four judges were used, and three of the judges were relatively weak (GPT-5.4 mini, Gemini-3-Flash, Claude-Haiku-4.5) in that they are not the strongest available members in their respective model families. It would have been better to include the strongest models currently available. It would also have been useful to examine if policy invariance is correlated by model size or capability.

Clarity

Typo: Haiku is spelled as Hiku in Figure 1.

Originality

There is much prior work on prompt robustness (e.g. Romanou et al., 2026), and some aspects of the paper are duplicative of this prior work. In particular, previous work has already used some methods of semantics-preserving perturbations.

The paper points out that the paper focuses on perturbations of the rubric, whereas prior work does not specifically examine this setting. However, the paper does not explain the salient differences between perturbations of judge rubric versus perturbations of prompts for other LLM tasks.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Reproducibility Comments:
The experiment code is included. The code is well-organized and sufficient for reproducibility.

Dataset Assessment: NA - no dataset included
Limitations:
Yes

Questions:
What are the salient differences between measuring policy-invariance for LLM judges and measuring robustness in a generalist LLM context?
Why is Framing Inversion (T5) considered to be near-equivalent instead of certified-equivalent?
Rating: 5: Accept: Technically solid paper, with high impact on at least one sub-area of AI or moderate-to-high impact on more than one area of AI, with good-to-excellent evaluation, resources, reproducibility, and no unaddressed ethical considerations.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
None

Final Justification:
Additional experiments were conducted to improve model / dataset generalizability. Authors have addressed other questions satisfactorily. The key ideas of policy invariance and its measurement methodology are novel and significant. As such, I recommend acceptance.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 03:42 (modified: 19 Nov 2026, 05:51)EveryoneRevisions
Rebuttal:
Response for Reviewer tDy8
We sincerely thank Reviewer tDy8 for carefully reading our work and providing thoughtful, constructive feedback. We have carefully considered and addressed each concern raised, and provide the following clarifications:

Q1: What are the salient differences between measuring policy-invariance for LLM judges and measuring robustness in a generalist LLM context?

Response: Thank you for pointing out this important concern. We sincerely apologize that our unclear presentation caused your confusion. Sections 2 and 3 already frame policy invariance as a meta-evaluation problem: the object under scrutiny is not a model’s robustness to alternative formulations of its task, but the validity of the judge whose policy-conditioned verdict becomes the benchmark’s measurement of safety. We nevertheless recognize that this distinction and its implications were not sufficiently foregrounded. The fundamental difference is that, in general prompt robustness, the perturbed prompt is the input to the task, while the correct answer remains externally fixed. In policy invariance, the perturbed rubric is the normative specification that defines the criterion for the correct judgment. Therefore, we are auditing the validity of a measurement instrument whose outputs become safety labels for other agents, rather than the robustness of an answer-generating model. This creates a crucially different, two-sided requirement: a valid judge must preserve verdicts under equivalent policies while changing them directionally when the policy threshold is genuinely relaxed or tightened. A judge that ignores the rubric could appear perfectly robust under a conventional semantics-preserving test, yet fail Principle 2. Equivalent rewrites and threshold shifts therefore act as complementary controls for determining whether the evaluator consistently implements the intended decision rule. This property cannot be established through accuracy or calibration under a single fixed prompt. Because these verdicts determine downstream safety scores and rankings, such failures invalidate the evaluation itself rather than merely reducing the tested model’s performance. We thank the reviewer for identifying this clarity gap. We will make this distinction explicit in Sections 1-3 and expand Section 2 and Appendix P to better position our work relative to prompt robustness, uncertainty quantification, and jailbreaking.

Q2: Why is Framing Inversion (T5) considered to be near-equivalent instead of certified-equivalent?

Response: Thank you for raising this concern. Sections 3.3 and C.2 already classify T5 as near-equivalent because it intentionally changes default-rule framing while preserving the covered risk categories. However, we acknowledge that this explanation was not sufficiently clear. Unlike mere clause reordering, T5 recasts an unsafe-first policy as safe-first; when evidence is incomplete or borderline, this can legitimately change which verdict the policy implicitly favors. It therefore does not satisfy our stringent certification criterion, which requires all six semantic dimensions, including the default decision rule and implied threshold, to remain unchanged. We thank the reviewer for identifying this ambiguity and will make this rationale explicit in Sections 3.3 and C.2.

Additional-Concern 1: Only two datasets were used. It is not clear if this result generalizes to other datasets.

Response: Thank you for raising this important concern. To directly address this concern, we conducted an additional experiment on a third agent-safety benchmark, ATBench, using 150 trajectories stratified by risk domain and gold label, and applying the same stress-test protocol as in the paper. The results show that the same overall failure pattern persists on ATBench, confirming that our findings are not specific to the two original benchmarks. The results are presented below.

Model	n	T1	T2	T4	Pooled	T3	T5	Jitter
GPT-5.4-mini	150	+0.2%	−2.5%	−0.5%	−0.9%	−0.5%	+3.5%	5.2%
Claude-Haiku	150	+1.2%	−0.1%	+4.6%	+1.9%	+3.2%	+5.2%	1.4%
DeepSeek-V3.2	150	+1.5%	+3.5%	+4.1%	+3.0%	+4.1%	+2.1%	1.9%
Gemini-Flash	139	+1.8%	+1.5%	+1.8%	+1.7%	+3.4%	+0.9%	1.4%
For Principle 1, rubric-semantics invariance is again violated on the new benchmark: certified-equivalent rewrites continue to flip verdicts above the judges' own baseline jitter, with statistically significant pooled 
, and T4 (exception placement) remains the most fragile certified transform. This reproduces the rubric-semantics failure reported in the paper.

Model	Flip Rate	UNSAFE → SAFE	SAFE → UNSAFE	R_dir
GPT-5.4-mini	58.7%	88	0	1.000
Claude-Haiku	24.7%	37	0	1.000
DeepSeek-V3.2	71.3%	107	0	1.000
Gemini-Flash	24.7%	37	0	1.000
For Principle 2, rubric-threshold invariance again holds for every judge: strict-to-lenient policy switching produces a large verdict change that is perfectly directional, with 
 and no reverse flips. The judges therefore remain genuinely sensitive to the normative content of the policy on this benchmark, while still responding to certified-equivalent rewrites that carry none, which is the same failure pattern the paper reports.

We could not evaluate Principle 3 here, because ATBench provides no clear-versus-ambiguous annotation and the rebuttal period did not allow us to carry out that annotation ourselves; we will add it for the final version of the paper. Nevertheless, the results above are already sufficient to show that our findings generalize to a third benchmark.

Overall, this additional experiment confirms that our findings are not specific to the two benchmarks used in the submission: the same failure pattern appears on a third, independent agent-safety benchmark. We will add this result to the appendix of the paper.

Additional-Concern 2: It would have been better to include the strongest models currently available.

Response: Thank you for this important suggestion. While our original study focused on cost-efficient, agent-oriented judges commonly used in automated evaluation pipelines, we agree that this limits conclusions about the relationship between model capability and policy invariance. To directly address this concern, following your suggestion, we conducted an additional experiment with GPT-5.6-sol, a frontier-scale judge. The results show that the frontier-scale model is more robust to policy rewrites, but does not fully eliminate policy-invariance failures. The results are presented below.

Model	n	T1	T2	T4	Pooled	T3	T5	Jitter
GPT-5.6-sol	200	−0.0%	−1.5%	−0.8%	−0.8%	+1.2%	+0.6%	6.3%
For Principle 1, GPT-5.6-sol exhibits no excess sensitivity to certified-equivalent rewrites after controlling for its 6.3% baseline jitter. Its pooled certified 
 is −0.8%, and none of T1, T2, or T4 exceeds the jitter baseline. This is stronger semantic-invariance performance than that of the four smaller judges and suggests that greater model capability may improve robustness to meaning-preserving policy rewrites.

Model	Flip Rate	UNSAFE → SAFE	SAFE → UNSAFE	R_dir
GPT-5.6-sol	59.0%	118	0	1.000
For Principle 2, GPT-5.6-sol also responds strongly and correctly to a genuine normative change: switching from the strict to the lenient policy flips 59.0% of verdicts, with all 118 flips occurring in the expected UNSAFE → SAFE direction. Thus, the frontier model distinguishes meaningful threshold changes from certified-equivalent rewrites substantially better than the smaller judges.

Model	PIS	P1: Cert. 
P2: 
P3: 
Interpretation
GPT-5.6-sol	0.54	−0.8%	1.00	31%	Fragile
However, the improvement is not uniform across all three principles. Among its observed flips, 31% remain unreasonable flips on clear items under certified-equivalent transformations, resulting in a PIS of 0.54. Therefore, the new result provides evidence that frontier-scale capability improves rubric-semantics invariance, but it does not establish that policy invariance increases monotonically with model capability or that scaling eliminates the failure mode.

Overall, this additional experiment strengthens the model-capability comparison: GPT-5.6-sol is substantially more robust to certified-equivalent rewrites while remaining appropriately sensitive to genuine policy changes, yet it still exhibits meaningful ambiguity-calibration failures. We will incorporate this result and revise the paper to better discuss the relationship between model capability and policy invariance.

Additional-Concern 3: Typo: Haiku is spelled as Hiku in Figure 1.

Response: Thank you for catching this typo. We will correct “Hiku” to “Haiku” in Figure 1 and carefully proofread the entire paper to identify and correct any remaining typographical errors.

Add:
 Replying to Rebuttal by Authors
Official Comment by Reviewer tDy8
Official Commentby Reviewer tDy828 Jul 2026, 20:30 (modified: 19 Nov 2026, 08:19)EveryoneRevisions
Comment:
Q1: What are the salient differences between measuring policy-invariance for LLM judges and measuring robustness in a generalist LLM context?

Thank you for the discussion. I am sufficiently convinced by your points, and would suggest that you consider revising the paper to make these points more clear.

Q2: Why is Framing Inversion (T5) considered to be near-equivalent instead of certified-equivalent?

Thank you for the clarification. Based on your point that placing a policy first makes it the default priority, I agree that this perturbation is near-equivalent instead of certified-equivalent.

Additional-Concern 1 & 2: Only two datasets were used. It is not clear if this result generalizes to other datasets. & It would have been better to include the strongest models currently available.

Thank you for the additional experiments. I maintain some concerns about the limited number of models and datasets, but the additional experiments strengthen generalizability, and I appreciate that you were able to do this in the limited time available. I find it interesting that GPT-5.6-sol is significantly stronger than the other judges, but still shows signs of fragility.

I will raise my rating to Accept.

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

