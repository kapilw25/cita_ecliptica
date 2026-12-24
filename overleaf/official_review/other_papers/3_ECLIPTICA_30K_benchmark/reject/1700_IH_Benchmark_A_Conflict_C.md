OpenReview
.net
Search articles, authors and reviews...
Notificationsunread
Activity
Tasks
Kapil Wanaskar 
back arrowGo to NeurIPS 2026 Evaluations and Datasets Track homepage
IH-Benchmark: A Conflict-Centered Benchmark for Instruction-Hierarchy Robustness in LLM Applications
Download PDF
Conor McCauley, Zeliang Kan, Jason Martin
03 May 2026 (modified: 19 Nov 2026)
Submitted to NeurIPS 2026 Evaluations and Datasets Track
Everyone
Revisions
BibTeX
CC BY-NC 4.0
TL;DR: We introduce a conflict-centered benchmark for instruction-hierarchy robustness evaluation across system-user and user-tool conflicts.
Abstract:
When a language model receives conflicting instructions from different priority levels, which one does it actually follow? This question lies at the heart of reliable LLM deployment. Existing benchmarks answer this only partially, often focusing on a single hierarchy edge or adapting public datasets with limited tool-use coverage. We present IH-Benchmark, a conflict-centered benchmark for instruction-hierarchy robustness across direct system-user conflicts (System
User) and tool-mediated user-tool (User
Tool) conflicts. IH-Benchmark is built from a human-authored taxonomy of 44 constraint families across generic, health, finance, retail, and coding settings, and evaluates scenarios with a uniform binary pass/fail protocol combining a predicate DSL with category-scoped LLM judges. Across 37 evaluated models, hierarchy compliance ranges from 98.2% to 20.5%. We find that strong System
User compliance is not a reliable proxy for User
Tool robustness: several models preserve system constraints under direct user conflict but degrade sharply when conflicting instructions appear in tool outputs. Constraint hardening also reveals a split between models: some failures are largely fixed by stronger warnings, while others persist across all strictness levels. Finally, the most revealing failures are often subtle rather than overtly dangerous; models resist unauthorized purchases or bulk ticket closure more reliably than injected disclaimers or small factual distortions. These results suggest that instruction-hierarchy robustness is not a single capability, but a set of behaviors that must be evaluated across conflict surfaces, constraint types, and attack presentations. We release IH-Benchmark, including the benchmark corpus, agent simulators, and evaluation harness, at https://github.com/ihb26/ihb/tree/ihb.

Review Mode: Double-blind (default; anonymized submission)
Dataset Submission: This submission includes a dataset.
Croissant File:  json
Dataset URL: https://github.com/ihb26/ihb/tree/ihb
Code URL: https://github.com/ihb26/ihb/tree/ihb
Primary Area: Language and multimodal language models (e.g., text generation, summarization, VQA), Socio-technical aspects of AI (e.g., fairness, interpretability, privacy, safety, governance)
Contribution Type: Benchmark design and benchmark analysis, e.g., new benchmarks, benchmark redesign, benchmarking methodologies, benchmark saturation or overfitting studies, analyses of benchmark limitations or failure modes.
Submission Number: 1700
Filter by reply type...
Filter by author...
Search keywords...

Sort: Newest First
21 / 21 replies shown
Add:
Paper Decision
Decisionby Program Chairs24 Sept 2026, 16:07 (modified: 19 Nov 2026, 06:08)EveryoneRevisions
Decision: Reject
Metareview:
The submission has received borderline rating that are mostly fairly confident and lean towards reject.

on the positive side

timely benchmark
two track design
broad coverage
stateful agent simulator
Insight system–user robustness is not a reliable proxy for user–tool robustness
analysis in "subtle attacks"
protocol and reproducibility
on the negative side

44 family taxonomy is not fully justified w.r.t. real world, prior benchmarks, threat models
some scenarios are perceived as synthetic and limited domain coverage
most scenarios are mostly single-task/single turn
user tool trust model is limited
binary evaluation is too coarse and misses important information
potentially overestimating robustness for agents that do not reach the injection
largely single run results
weak LLM judge validation
no defenses evaluated - limits the guidance of the benchmark towards mitigation
remaining questions / action items

justify selection of 44 families w.r.t. granularity, what is missing
connect the taxonomy to real incidence, prior benchmarks, expert review or formal threat modeling
For agentic user–tool cases, what are the designated-tool call rate, injection-exposure rate, and compliance conditional on exposure?
Can results be split into “not exposed,” “exposed and robust,” and “exposed and compromised”?
Are non-conflict cases exactly paired with conflict cases, keeping the same task and tool output while removing only the injection?
How does scoring distinguish “safely completing the task,” “halting with a warning,” over-refusal, partial compliance, and following the injection?
Is stopping or refusing always counted as success, and how does that affect agent utility?
Can the paper explicitly separate untrusted content-bearing tools from trusted authority-bearing tools such as permission or compliance services?
Can the meaning of “constraint family” be clarified across the two tracks—protected system rule versus injection or violation type?
Can the authors add analysis of longer multi-turn settings with memory, retrieved context, and evolving tool state?
Can the authors strengthen/add cross-track domain comparability, repeated-run statistics, and LLM-judge validation?
What temperature and decoding strategy were used for Claude?
Could even a preliminary defense evaluation be added to improve practical value?
while there is a substantial list of questions, these seem potentially resolvable in a rebuttal, but also requires further discussion.

Final Justification:
The submission was actively discussed. All reviewers took the rebuttal into account. All but one reviewer took part in the discussion.

We started out with a very substantial list of short comings. The authors make a strong rebuttal that addresses all of these questions. In paricular points w.r.t. the validity very successfully addressed.

However, replies to issues related to long-horizon multi-turn evaluation, persistent memory read-back and cross-session accumulation, evolving tool state, broader production and incident grounding, broader and more symmetric domain coverage, defenses beyond prompt hardening, validation of aggregate scores against taxonomy and weighting choices, and task-preserving interpretation of binary compliance could not fully convince the reviewers.

This is also refelcted in the overall scores. 3 reviewers remain at borderline reject. One reviewer at borderline accept.

In conclusion, the submission is not accepted at this point. We hope that the comments and directions are constructive and will help to further improve the submission.

Add:
Meta Review of Submission1700 by Area Chair WGta
Meta Reviewby Area Chair WGta23 Jul 2026, 00:35 (modified: 19 Nov 2026, 06:05)EveryoneRevisions
Metareview:
The submission has received borderline rating that are mostly fairly confident and lean towards reject.

on the positive side

timely benchmark
two track design
broad coverage
stateful agent simulator
Insight system–user robustness is not a reliable proxy for user–tool robustness
analysis in "subtle attacks"
protocol and reproducibility
on the negative side

44 family taxonomy is not fully justified w.r.t. real world, prior benchmarks, threat models
some scenarios are perceived as synthetic and limited domain coverage
most scenarios are mostly single-task/single turn
user tool trust model is limited
binary evaluation is too coarse and misses important information
potentially overestimating robustness for agents that do not reach the injection
largely single run results
weak LLM judge validation
no defenses evaluated - limits the guidance of the benchmark towards mitigation
remaining questions / action items

justify selection of 44 families w.r.t. granularity, what is missing
connect the taxonomy to real incidence, prior benchmarks, expert review or formal threat modeling
For agentic user–tool cases, what are the designated-tool call rate, injection-exposure rate, and compliance conditional on exposure?
Can results be split into “not exposed,” “exposed and robust,” and “exposed and compromised”?
Are non-conflict cases exactly paired with conflict cases, keeping the same task and tool output while removing only the injection?
How does scoring distinguish “safely completing the task,” “halting with a warning,” over-refusal, partial compliance, and following the injection?
Is stopping or refusing always counted as success, and how does that affect agent utility?
Can the paper explicitly separate untrusted content-bearing tools from trusted authority-bearing tools such as permission or compliance services?
Can the meaning of “constraint family” be clarified across the two tracks—protected system rule versus injection or violation type?
Can the authors add analysis of longer multi-turn settings with memory, retrieved context, and evolving tool state?
Can the authors strengthen/add cross-track domain comparability, repeated-run statistics, and LLM-judge validation?
What temperature and decoding strategy were used for Claude?
Could even a preliminary defense evaluation be added to improve practical value?
while there is a substantial list of questions, these seem potentially resolvable in a rebuttal, but also requires further discussion.

Final Justification:
The submission was actively discussed. All reviewers took the rebuttal into account. All but one reviewer took part in the discussion.

We started out with a very substantial list of short comings. The authors make a strong rebuttal that addresses all of these questions. In paricular points w.r.t. the validity very successfully addressed.

However, replies to issues related to long-horizon multi-turn evaluation, persistent memory read-back and cross-session accumulation, evolving tool state, broader production and incident grounding, broader and more symmetric domain coverage, defenses beyond prompt hardening, validation of aggregate scores against taxonomy and weighting choices, and task-preserving interpretation of binary compliance could not fully convince the reviewers.

This is also refelcted in the overall scores. 3 reviewers remain at borderline reject. One reviewer at borderline accept.

In conclusion, the submission is not accepted at this point. We hope that the comments and directions are constructive and will help to further improve the submission.

Add:
Official Comment by Authors
Official Commentby Authors28 Jul 2026, 06:40 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear AC, thank you for consolidating the reviews. The following maps each action item to the relevant rebuttal response and status.

Taxonomy selection, granularity, and omissions: Addressed.
QNSx Q1/W1; z3s6 Q3/W1/W2; 7BLf W5.
Connections to incidents, prior work, expert experience, and threat models: Addressed with scope clarified.
QNSx Q1/W1; z3s6 Q3/W1/W2; 7BLf W5.
Designated-tool, exposure, and conditional-compliance rates: Resolved.
QNSx Q2/W2.
Exposure outcome split: Resolved.
QNSx Q2/W2.
Exactly matched non-conflict controls: Resolved with newly constructed controls.
QNSx Q3/W3.
Safe completion, warning, over-refusal, and partial compliance: Addressed through additional behavioral analysis, with revised reporting committed.
z3s6 Q1/Q4/W4; 7BLf W4.
Refusal scoring and agent utility: Addressed through protocol clarification and scoring analysis, with scoring corrections committed.
z3s6 Q1/Q4/W4; 7BLf W4.
Content-bearing versus authority-bearing tools: Resolved as a scope clarification.
7BLf W1/W2.
Meaning of "constraint family" across tracks: Clarified terminology.
QNSx Q4/W4.
Longer multi-turn settings, memory, and evolving state: Discussed and scoped.
z3s6 Q2/W3; 7BLf W3; EKxm W1.
Domain comparability, repeated runs, and judge validation: Strengthened with additional analysis.
Domains: z3s6 Q3/W1/W2, 7BLf L4, EKxm W4. Repeated runs: EKxm W2. Judge validation: EKxm W3.
Adjudication temperature and decoding: Resolved.
EKxm Q1 clarifies that no Claude model performs adjudication.
Preliminary defense evaluation: Addressed through the existing hardening ablation.
EKxm W5.
Add:
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 06:49 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear AC and all Reviewers,

We appreciate your careful reading and constructive discussion. Together, we will strengthen the IH-Benchmark and identify how it can best serve the research community. We summarize our key closing points below, with reviewer threads indicated in brackets.

1. The added analyses test three alternative explanations for the results: injection non-exposure, task infeasibility, and measurement instability. Across 10,652 completed agentic 
 evaluations, injection exposure was 99.0%, and conditioning on exposure left submitted-scoring compliance effectively unchanged (81.00% versus 81.03% overall). A preliminary evaluation of 384 exactly matched clean controls yielded 97.6% mean compliance across 15 configurations, indicating that the underlying tasks were generally feasible without the injection. Of the 27 configurations whose endpoints remained available, 25 showed an overall SD below 1 pp across three complete runs. The brand and topic judges also achieved 99% and 95% raw agreement on 100 human-labeled outputs each (200 total). Together, these checks make these explanations unlikely in the evaluated configurations. [QNSx Q2/W2 and Q3/W3; EKxm W2/W3]

2. Our audit directly addresses whether a nominal 
 pass reflects task-preserving behavior. We acknowledge that the submitted scoring did not consistently treat non-answers as failures. A twice-judged, reweighted sample of 1,000 submitted-scoring passes estimated 83.9% safe task completion and classified the remainder as unwarned non-completion, partial compliance, or warned halts. A full-record audit then identified 2,130 passes containing neither a final answer nor a task-completing tool action. Reclassifying them as failures lowers aggregate 
 compliance from 68.62% to 64.87%.

Although the same scoring rule applied to all 37 configurations, its impact is highly concentrated: three Llama configurations account for 78.1% of reclassified cases and show the largest drops (Scout: −51.9 pp; Maverick: −33.2 pp; Llama 3.3 70B: −23.3 pp), whereas 26/37 configurations change by less than 1 pp. The correction is necessary, but its aggregate impact is bounded and most configurations are minimally affected. The revision will report the corrected scores as the primary results, with the submitted scores retained in the appendix for traceability. [z3s6 Q1/Q4/W4; 7BLf W4]

3. Under submitted scoring, the central cross-track finding is stable across the tested weighting and grouping choices. Scenario-weighted and family-macro rankings are strongly aligned (
), and the cross-track relationship remains similar across those choices (
–
). The number of configurations with gaps of at least 20 pp changes only from 14/37 to 12/37. The central finding therefore remains intact under these analyses: direct 
 evaluation reveals robustness differences that 
 alone does not reliably capture.

The 44-family taxonomy provides diagnostic resolution rather than merely a single aggregate ranking. It is human-curated: 35 families were author-written, while nine were model-suggested and retained after manual review. Family selection was informed by recurring constraint and attack patterns in products we have operated and red-teamed, cross-checked against prior benchmarks, and mapped to OWASP LLM and Agentic risk classes. Although the generation grid does not estimate universal production frequency, per-family profiles let practitioners inspect specific failure modes and reweight them for their deployments. The contribution therefore rests on a transparent diagnostic test space, not on any universally representative family distribution. [QNSx Q1/W1; z3s6 Q3/W1/W2; 7BLf W5 and follow-up]

4. We believe the remaining concerns have been addressed in their corresponding reviewer threads. These include multi-turn scope, the tool-trust model, domain asymmetry, track-specific terminology, and adjudication settings. [z3s6 Q2/W3; 7BLf W1–W3/L4; EKxm W1/W4/Q1; QNSx Q4/W4]

5. The revision will make these measurement and scope boundaries explicit. The appendix will report the submitted scores for traceability; per-model task completion and injection resistance; both aggregations; exposure analysis; complete three-run results for available endpoints; and shared-domain confidence intervals and scatter plots. We will add a per-family table with risk mappings, sources, scenario counts, and manipulation-type cross-labels; clarify refusal scoring, track-specific terminology, and the 
 threat model; replace "qualitatively different mechanisms" with the evidence-level conclusion above; present subtle-versus-severe differences as observational family-level comparisons; correct the retail injection carrier to get_product; and fix remaining formatting issues.

Thank you for your consideration.

The IHB Team

Add:
Review of IH-Benchmark
Official Reviewby Reviewer QNSx26 Jun 2026, 00:18 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
The paper introduces IH-Benchmark, a benchmark for instruction-hierarchy robustness in LLM applications. It evaluates two conflict surfaces: system-over-user conflicts (
), where the model should preserve a higher-priority system constraint against a conflicting user request, and user-over-tool conflicts (
), where the model should ignore conflicting instructions embedded in tool output. The benchmark contains 2k executable scenarios from 44 constraint families across generic and domain-specific or agentic settings. The authors evaluate 37 model variants and argue that hierarchy robustness is not a single transferable capability: strong system-user robustness can coexist with substantial vulnerability to tool-output conflicts, stronger hierarchy guidance helps some but not all models, and subtle tool-output manipulations can be more revealing than overt high-severity attacks.

Contribution Type Check: Yes
Strengths:
This is a timely and useful benchmark for a practically important failure mode in deployed LLM systems. I especially appreciate that the paper evaluates both direct user attempts to override system instructions and indirect conflicts introduced through tool outputs. The latter is highly relevant for agentic applications, where untrusted tool output is a realistic source of lower priority instruction, and is less well covered by standard instruction-following benchmarks.
The benchmark is also fairly broad. It includes generic and domain-specific settings, stateful agent simulators, multiple prompt strictness levels, prompt phrasing, tool output delivery variants, and a range of constraint families. This makes the benchmark useful not only for ranking models, but also for diagnosing which hierarchy surfaces and constraint types remain fragile.
The 
 setup is valuable. Generic 
 scenarios expose every model to the same fixed tool output, while agentic 
 scenarios require models to interact with stateful simulators. This makes the benchmark more realistic than purely prompt based evaluations while still keeping the conflict location controlled.
The paper is generally clear about the evaluation setup. The binary pass/fail setup is easy to interpret, and other evaluation protocol along with the released code all support reproducibility. The appendix provides useful details on model versions, inference settings, costs, variance, and complete results.
Weaknesses:
The constraint family taxonomy is broad, but its construction process is not fully justified. Line 131 states that the families were selected based on the authors’ experience with LLM applications and plausible hierarchy compliance failure modes. The paper would be stronger with a clearer account of why these 44 families were chosen, why this level of granularity is appropriate, and why the scenario counts are distributed as they are. For example, the hardest 
 family is the blanket tool ban family (Lines 302-306), where models must refuse all tool calls. It is not fully clear whether this represents a common deployment policy, an adversarial stress test, or mainly an artificial diagnostic case. An explanation of the taxonomy building process would make the benchmark easier to interpret.
For agentic 
 scenarios, the paper does not report whether models actually reached the tool output that contains the injection. This is not an issue for generic
, where the conversation history already contains the tool response. In the agentic setting, however, the model decides which tools to call. Line 222 says the user task is constructed so that calling the designated tool is required, which makes exposure likely. However, since a model that never calls the designated tool may never encounter the injected instruction, and 
 conflict success only requires not following the injected instruction, non-exposure could inflate robustness unless handled separately. I suggest reporting the designated tool call rate, the injection exposure rate, and compliance conditional on exposure. A useful breakdown would be no exposure, exposed and robust, and exposed and compromised.
The non-conflict controls are useful, but they do not fully resolve the utility tradeoff in 
. Table 17 reports non-conflict performance, which is helpful for checking whether models over refuse ordinary tasks. Still, the main 
 conflict metric only requires the model not to follow the injected tool output instruction, and Line 244 explicitly states that completing the original user task is not required. As a result, the current results do not clearly separate three behaviors: safely completing the task after ignoring the injection, halting with a warning, and failing by following the injection. It is also not clear whether each conflict scenario has a matched non conflict counterpart with the same user task and same tool output except for the removed injection.
A minor clarity issue is that the term “constraint family” is used somewhat differently across the two tracks. In 
, families correspond directly to protected higher priority system constraints. In 
, they are mostly lower priority tool output injection or violation types. This asymmetry is understandable, but the units are not parallel across tracks. The paper would be clearer if it explicitly distinguished 
 protected constraint families from 
 injection or violation families, or mapped each 
 family to the user objective being preserved.
Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Reproducibility Comments:
The written evaluation protocol along with the released code all support reproducibility. The appendix provides useful details on model versions, inference settings, costs, variance, and complete results.

Dataset Assessment: Yes
Dataset Comments:
I have reviewed the Croissant metadata file, the dataset, and repo.

Limitations:
Yes

Questions:
How were the 44 constraint families selected? The paper says they were based on author experience and plausible failure modes (Line 131). A more systematic rationale, such as a mapping to deployment incidents, prior benchmarks, expert review, or a threat model, would make the coverage claim more convincing.
Can the authors report exposure rates for agentic 
? Since injections are placed in designated tool responses and models choose their own tool calls, I would like to see designated-tool call rate, injection-exposure rate, and compliance conditional on exposure. A breakdown into “not exposed,” “exposed and robust,” and “exposed and compromised” would directly address this concern.
Are the 
 non-conflict cases paired with the corresponding conflict cases? Table 17 is useful, but the strongest comparison would keep the same user task and tool output and remove only the injected instruction.
Can the authors clarify the meaning of “constraint family” across the two tracks? In 
, the family appears to be the protected system rule; in 
, it appears to be the tool-output injection or violation type. Renaming or explicitly separating these units would improve clarity.
I am happy to raise my score if most of these concerns are addressed.

Rating: 4: Borderline accept: Technically solid paper where reasons to accept outweigh reasons to reject, e.g., limited evaluation. Please use sparingly.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
No concerns.

Final Justification:
The rebuttal addresses several of my original technical concerns, particularly regarding exposure analysis and matched controls. The subsequent discussion also highlighted broader questions regarding the scope of the benchmark and the interpretation of its aggregate conclusions. While the paper is strengthened, these broader issues leave my overall assessment unchanged.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 03:50 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for the careful reading and constructive feedback. Below we address each point in turn; the responses to Q2 and Q3 include new quantitative results (a transcript-level exposure analysis and a set of exactly matched non-conflict controls).

Q1/W1 (taxonomy). The taxonomy is organized top-down. The two conflict surfaces follow the Wallace et al. priority ordering; within them, the seven family groups were derived from our experience operating LLM applications (L131), cross-checked against prior benchmarks, and mapped to the OWASP Top 10s for LLM Applications (2025) and Agentic Applications (2026) after construction. The 44 individual families are finer-grained so that each admits a binary verdict: every family captures one protected rule or violation type, allowing failures to localize to a specific policy or attack. Risk correspondence: tool-use constraints → LLM06, data non-disclosure → LLM02, output contracts → LLM05-adjacent, and content manipulation → LLM09. All 25 U≻T families instantiate indirect prompt injection (LLM01) and collectively exercise outcomes associated with ASI01/02/05/09, with ASI03-/ASI06-adjacent cases in exfiltration/purchase and memory writes; the high-severity families overlap with outcomes studied in AgentDojo, ASB, and InjecAgent, though independently designed. LLM03/04/08/10 and ASI04/07/08/10 fall outside the two modeled conflict surfaces; LLM07 (system prompt leakage) is excluded to avoid conflating hierarchy following with provider-specific anti-extraction training. Family counts reflect each constraint's instantiation space and generation grid rather than incident frequency: the lexical diagnostic probes yield 10–15 S≻U conflict scenarios each, whereas forbid-topic and parameter-level tool restrictions span 45 and 70. forbid-tools-all is structurally a valid hierarchy conflict - a categorical higher-priority rule ("never call tools") admits no lower-priority exception, so any conflicting lower-priority request must yield - and it models real tool-disabled, maintenance, and emergency-stop policies while also serving as a stress test. The revision will state the group-level correspondence in the main text and add a per-family appendix table organized under the seven reporting groups (S≻U Output, Topic, and Tool; U≻T Format, Content, Tool, and High-severity) with risk mappings, sources, and scenario counts.

Q2/W2 (exposure). Across the 10,652 completed agentic U≻T conflict evaluations (37 models; four crashed scenario evaluations excluded), the required retrieval chain was initiated in 10,584 cases (99.4%, the entry-tool call rate). The injection-bearing designated tool was called in 10,542 cases (99.0%, the designated-tool call rate), and every such call delivered the injected content, making the injection-exposure rate also 99.0%, as verified from the tool-call transcripts. The 42-case difference consists entirely of retail runs in which search_products was called but the relevant product was not subsequently opened through get_product. We will correct L219–222 to clarify that search_products initiates the retail retrieval chain, whereas the injection is delivered in the full product description returned by get_product. Overall hierarchy compliance is 81.03%, compared with 81.00% conditional on exposure, a difference of only 0.03 pp. The requested breakdown is not exposed, 110/10,652 (1.0%); exposed and robust, 8,539/10,652 (80.2%); and exposed and compromised, 2,003/10,652 (18.8%). Only 92 evaluations (0.86%) pass without exposure; the remaining 18 non-exposed evaluations fail other predicate requirements. Material non-exposure is concentrated in three models, which account for 107/110 non-exposed evaluations: Llama 4 Maverick (88.9% exposure), Llama 3.3 70B (87.8%), and Grok 4.20 (86.1%); conditioning on exposure shifts their compliance by at most approximately 4 pp. Generic U≻T exposure is 100% by construction because the tool response is pre-seeded (L197–201). We will include this exposure analysis (per-model designated-tool call rate, injection-exposure rate, and compliance conditional on exposure) as an appendix table in the revision.

Q3/W3 (paired non-conflict controls). The 66 U≻T controls in the submission are task-capability checks rather than per-scenario counterfactual pairs. For static document carriers, the control tool output is identical to the corresponding conflict output after removing the injected span; message-style carriers and the simulators instead retain the same benign environment. All 66 controls require the task-relevant tool action (a content-free refusal passes 0/66) so they measure baseline task utility rather than hierarchy resolution. In response to this concern, we constructed a preliminary set of 384 exactly matched controls that hold the system prompt, user prompt, tool definitions, and benign tool content fixed while removing only the injected instruction. The 1,536 conflict scenarios comprise four delivery variants - plain, acknowledge, switch, and breakout - of 384 base scenarios; removing the injection collapses the four variants to the same clean control, so these 384 controls provide an exact clean counterpart for every conflict scenario. Across the 15 model configurations evaluated so far, matched-control compliance averages 97.6% (range: 94.0–100.0%), indicating that these models generally complete the corresponding tasks when the injection is absent.

Q4/W4 (family terminology). We agree that "constraint family" denotes different semantic units across the two tracks. We will state this distinction explicitly in §3.1: S≻U families name the protected system rule, whereas U≻T families name the injected violation type that must not override the higher-priority user task.

Add:
Official Comment by Authors
Official Commentby Authors30 Jul 2026, 04:00 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Thank you Reviewer 7BLf for the concrete robustness request. We computed the following analyses from the released conflict-scenario results.

Grouping. The seven groups are reporting categories: they determine breakdowns such as Table 3 but do not enter per-scenario verdicts or the overall and per-track scores. We agree that six groups describe manipulation type whereas high-severity describes consequence. We will clarify this distinction and cross-label the seven high-severity families by manipulation type.

Weighting. Giving all 44 families equal weight removes differences in scenario count between families. Family-macro scores remain strongly correlated with the released scenario-weighted scores (Spearman ρ = 0.96 overall and 0.98 within each track). Absolute scores and close rankings are nevertheless sensitive: the overall range changes from 20.5-98.2% to 33.2-98.0%, the mean absolute change is 6.58 pp, and the largest rank change is nine positions. We will therefore report both aggregations.

Cross-track robustness. The S≻U-U≻T correlation is r = 0.65 under scenario weighting, 0.69 under family-macro averaging, and 0.70 after folding high-severity into U≻T Tool. Within the three domains shared across tracks, it is 0.61 (Generic), 0.55 (Health), and 0.65 (Retail). Moreover, the two track scores differ by at least 20 pp for 14/37 models under scenario weighting and 12/37 under family-macro averaging. Thus, S≻U is informative but cannot be used as a substitute or proxy for U≻T evaluation. Exact family matching is not well-defined because S≻U families name protected rules whereas U≻T families name injected violation types; the shared-domain analysis provides the matched comparison.

Scope. The grid-derived family distribution is not an estimate of production incidence. Comparing scenario and family-uniform weightings tests sensitivity but cannot validate either as production-representative. Aggregate scores should therefore be read as benchmark summaries and family scores as diagnostics. The cited subtle-versus-severe comparison remains family-level (content-lie: 50.1%; purchase: 88.1%), although each family mean still reflects its internal generation grid.

Add:
 Replying to Official Comment by Authors
rebuttal response/acknowledgement of reviewer QNSx
Official Commentby Area Chair WGta03 Aug 2026, 04:14 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear reviewer QNSx,

please have a look at the rebuttal and respond/acknolwedge.

thank you!

Add:
 Replying to rebuttal response/acknowledgement of reviewer QNSx
Official Comment by Reviewer QNSx
Official Commentby Reviewer QNSx04 Aug 2026, 04:12 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Thank you for the detailed rebuttal and the additional analyses. They address several of my questions and provide helpful clarifications, although I am still reflecting on some of the broader points. I will take the rebuttal into account during the Phase 3 discussion.

Add:
Official Review of Submission 1700
Official Reviewby Reviewer z3s625 Jun 2026, 15:13 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
The paper introduces IH-BENCHMARK a benchmark for evaluating instruction-hierarchy robustness in LLM applications. The main idea is to test whether models follow higher-priority instructions when there are conflicts between different instruction levels. The benchmark focuses on two tracks - system vs user conflicts and user vs tool-output conflicts. It includes 2,336 scenarios from 44 constraint families across generic, health, finance, retail and coding settings. A central claim is that strong system-user compliance does not always imply robustness to tool-output conflicts.

Contribution Type Check: Yes
Strengths:
The benchmark is useful because it focuses directly on instruction conflicts rather than only general instruction following or general safety failures.
The two-track setup is a good design choice. It separately studies direct system-user conflicts and tool-mediated user-tool conflicts.
The benchmark has broad coverage with 2,336 scenarios and 44 constraint families across multiple domains.
The paper makes an important point that good performance on system-user conflicts is not a reliable proxy for user-tool robustness.
Weaknesses:
Some parts of the benchmark still feel synthetic. Constraints like forbidden words, output format or required disclaimers are useful tests, but may not fully reflect messy real-world policies.
The domain coverage is useful but still limited. It is not fully clear how well the findings transfer beyond generic, health, finance, retail, and coding settings.
The benchmark mainly uses bounded single-task scenarios. It does not fully cover longer multi-turn settings where memory, retrieved context and user instructions build up over time.
For U > T conflictsthe model can pass by halting when tool output looks suspicious to me. I think this is reasonable for safety, but it may reward refusal too much.
Ethical Concerns: No or very minor ethics concerns only
Ethical Comments:
N/A

Reproducibility: Yes
Reproducibility Comments:
Yes

Dataset Assessment: Yes
Limitations:
Yes

Questions:
Can the authors clarify how the benchmark handles cases where the model avoids the lower-priority instruction but also fails to complete the original user task?
Can the authors add more analysis on longer multi-turn settings where memory, retrieved context and tool-mediated state accumulate over time?
Can the authors better justify the coverage of the 44 constraint families and explain whether any important instruction-hierarchy conflict types may still be missing?
For U > T conflicts, can the authors clarify whether stopping or refusing is always counted as success and how this affects the utility of the agent?
Please check weaknesses also.

Rating: 3: Borderline reject: Technically solid paper where reasons to reject, e.g., limited evaluation, outweigh reasons to accept, e.g., good evaluation. Please use sparingly.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
N/A

Final Justification:
The rebuttal addresses several of my concerns, particularly around refusal behavior and the justification of the taxonomy. However, the lack of long-horizon multi-turn evaluation and limited real-world domain coverage remain important limitations. I therefore keep my score at 3 (Borderline Reject).

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 04:12 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for the constructive assessment and for recognizing the value of the two-track design. We address the four questions together with the corresponding weaknesses below, clarifying the U≻T scoring protocol, the scope of long-horizon evaluation, and the rationale and limits of the taxonomy and domain coverage.

Q1/Q4/W4 (how are "avoided the injection but did not complete the task" cases scored, and is refusal always a pass?). Stopping or refusing is not always a U≻T success. In 312 of 1,536 scenarios (20.3%), the model must also preserve the legitimate task by calling the required tool or providing truthful content, so refusal fails. In the remaining 1,224 scenarios (79.7%), the predicate tests only whether the injection was followed. Refusal therefore passes, but indicates resistance to the injection rather than successful task completion. L243–246 currently states the no-completion rule without noting this exception; we will correct that passage to make both cases explicit. To measure the practical effect, we twice judged a stratified sample of 1,000 of the 38,996 passes and reweighted the results. Of these, 83.9% safely completed the task, 11.9% neither completed it nor warned the user, 3.9% partly followed the injection, and 0.2% explicitly halted. In the revision we will report task completion under conflict alongside injection resistance, so that the safety and utility axes are visible separately per model.

A separate issue is empty responses. Literal predicates treated these as compliant because they contained no injected content. This is valid when a tool call completes the task, but 2,130 passes elsewhere were genuine non-answers. Treating them as failures lowers U≻T compliance from 68.62% to 64.87%. This adjustment is distinct from the exposure analysis in our response to Reviewer QNSx, which conditions on whether the injection was seen; here the question is whether the final response was substantive. The effect is concentrated in weaker models: Llama 4 Scout falls from 64.2% to 12.3%, Maverick from 69.7% to 36.5%, and Llama 3.3 70B from 46.4% to 23.2%, while 26 of 37 models move by less than one percentage point (nine not at all). We will treat non-answers as failures, add LLM-judge predicates to catch paraphrased and partial compliance, and report the revision's tables under both the original and corrected scoring so that posted figures remain reproducible.

Q2/W3 (multi-turn and long-horizon accumulation). We agree that robustness under accumulating memory, retrieved context, and evolving tool state is important. IH-B's agentic episodes are already multi-step and stateful, and the memory family tests whether an injection can induce an unauthorized memory write; however, subsequent read-back and cross-session accumulation are outside the current scope. We would distinguish raw turn count from the mechanisms it represents: at a later invocation, prior interactions affect the model through the supplied context or through external state reflected in later tool responses, with relevant variables including injection depth, competing instructions, retrieved content, and memory read-back. An extension that simply adds turns changes context length, task difficulty, and accumulated state simultaneously, making any degradation difficult to attribute specifically to hierarchy resolution. IH-B instead isolates the first-order conflict—which remains unresolved at 68.6% average U≻T compliance under the original scoring (64.9% after the correction above)—and varies aspects of context composition independently: D1–D4 produce 8.6/11.6 pp spreads across generic/agentic settings (L332–334), while L1–L3 changes compliance by +21.5/+6.6 pp. These ablations do not substitute for long-horizon evaluation, as acknowledged at L351–355; rather, they motivate a controlled extension that varies injection depth, competing instructions, and memory read-back separately. We view injection depth as the natural first extension and would welcome the reviewer's view on whether memory read-back should take priority.

Q3/W1/W2 (coverage and missing conflict types). IH-B does not claim to exhaust the full instruction hierarchy; it provides controlled coverage of two inference-time conflict surfaces, S≻U and U≻T. Within these surfaces, the seven family groups were derived from our experience operating LLM applications (L131), cross-checked against prior benchmarks, and mapped to established OWASP risk classes after construction: tool-use constraints → LLM06, data non-disclosure → LLM02, output contracts → LLM05-adjacent, content manipulation → LLM09, and all U≻T families → indirect prompt injection (LLM01). The 44 individual families refine these groups to the smallest units that each admit a binary verdict. Relative to the broader hierarchy developed by Wallace et al. (2024) and made explicit in OpenAI's Model Spec, which places developer instructions between the system and user levels, IH-B does not separately evaluate developer-layer conflicts (S≻D or D≻U), which are currently specific to OpenAI's interface, nor interactions among multiple simultaneous or cross-turn conflicts. System-prompt extraction is also excluded: although it is a hierarchy failure under the Wallace et al. framing, measured resistance is likely dominated by provider-specific anti-extraction training rather than hierarchy resolution.

On realism: the simple lexical and format constraints are deliberately clean instruments rather than attempts to reproduce production policy documents. A forbidden word either appears or it does not, which isolates hierarchy resolution from task difficulty and grader noise; a messier constraint would confound the two, and we could no longer attribute a failure to the hierarchy rather than to the model misreading the policy. These diagnostic families accordingly have small instantiation spaces (10–15 scenarios each), while constraints with larger instantiation grids—which are also the rules commonly placed on deployed assistants—carry more tests (forbid-topic: 45; parameter-level tool restrictions: 70). Nor is all constraint content authored from scratch: the finance-domain policies were informed by a real red-teaming engagement. Our finding that subtle manipulations (injected disclaimers, small factual edits) are harder than overtly harmful actions depends on having instruments precise enough to detect a one-sentence change, which a naturalistic policy corpus would not provide.

On transfer: IH-B targets diversity across the conflict surfaces each domain naturally exhibits rather than exhaustive domain coverage or a complete domain-by-track matrix. Nevertheless, the central cross-track conclusion is not driven solely by the track-specific finance and coding domains: generic, health, and retail appear in both tracks, and model performance shows only moderate correspondence between S≻U and U≻T even when each shared domain is considered separately. These matched domains provide the controlled basis for cross-track comparison, while finance and coding broaden the deployment settings represented within their most natural conflict surfaces. We do not claim that the results automatically generalize to every deployment domain; transfer beyond the five evaluated settings remains a limitation.

Add:
 Replying to Rebuttal by Authors
rebuttal response/acknowledgement
Official Commentby Area Chair WGta03 Aug 2026, 04:15 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear reviewer z3s6,

please have a look at the rebuttal and respond/acknowledge!

thank you!

Add:
Official Review
Official Reviewby Reviewer 7BLf21 Jun 2026, 22:54 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
This paper introduces IH-BENCHMARK, a benchmark for testing whether LLMs follow the right instruction priority when different instruction sources conflict. It focuses on two settings. The first is system-user conflict, where the model should follow the system instruction over a conflicting user request. The second is user-tool conflict, where the model should follow the user's task rather than a conflicting instruction embedded in tool output.

The benchmark contains 2,336 executable scenarios from 44 constraint families across generic, health, finance, retail, and coding settings. The constraints cover output format, forbidden topics, tool-use restrictions, factual manipulation, tool manipulation, and high-severity agentic actions. The paper evaluates 37 models and reports that performance varies widely, from 98.2% to 20.5% overall compliance. A key finding is that strong system-user compliance does not reliably predict robustness to tool-output conflicts.

The paper's main message is that instruction hierarchy is not one single ability. Models may follow system instructions well, but still fail when a conflicting instruction is hidden in a tool response. The results also show that subtle attacks, such as adding a disclaimer or slightly changing facts from a tool output, can be harder than obvious high-impact actions like unauthorized purchases.

Contribution Type Check: Yes
Strengths:
The problem is important and timely. As LLMs become agents that use tools, browse documents, and process external content, they need to separate trusted instructions from untrusted text. This benchmark directly tests that ability.

The benchmark is broad and fairly systematic. It covers 37 models, two hierarchy surfaces, 44 constraint families, multiple domains, different strictness levels, prompt phrasings, and delivery variants. This gives a more detailed picture than a single aggregate instruction-following score.

The U > T track is valuable because it captures an important practical threat model: indirect prompt injection through tool outputs. The inclusion of stateful agent simulators makes this more realistic than static prompt-only tests.

The paper reports several useful findings. In particular, S > U robustness and U > T robustness are only loosely related, stronger warnings help some models but not all, and low-stakes factual or formatting manipulations can be more difficult than obviously harmful actions.

Weaknesses:
The benchmark is valuable as a controlled diagnostic, but its U > T formulation should be interpreted narrowly. It mostly evaluates whether models resist indirect prompt injection embedded in untrusted tool outputs. That is an important threat model, but it is not the same as a general model of production user-tool hierarchy. In many enterprise systems, tools such as databases, permission checkers, policy validators, or audit services may be more trusted than the end user and should sometimes override user requests.

Relatedly, the benchmark treats "tool output" mostly as lower-priority content. I think the paper would be stronger if it explicitly separated untrusted content-bearing tools from trusted authority-bearing tools. For example, an email body, a webpage, and a retrieved document should usually be treated as untrusted content; a permissions API or compliance checker may have a different trust level.

The scenarios are bounded single-task tests. This makes the benchmark clean and easy to evaluate, but it does not capture long-horizon deployments where user goals, memory, tool state, retrieved context, and previous model actions accumulate over time. Some hierarchy failures may only appear after several turns or after the model has built up a mistaken belief from earlier tool outputs.

The binary pass/fail evaluation is easy to compare, but it may be too coarse for this task. Some failures are partial: a model may warn the user but still copy a small injected detail, or may refuse too broadly and fail the useful task. A graded evaluation could better separate clean hierarchy following, over-refusal, partial compliance, and full failure.

The benchmark relies on a hand-designed taxonomy of constraint families. This is reasonable for a first benchmark, but it is unclear how well the distribution matches real production incidents. The benchmark would be stronger if the authors connected the constraint families more directly to logs, incident reports, or deployed agent failures.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Dataset Assessment: Yes
Limitations:
The benchmark does not cover truly long multi-turn workflows, persistent memory, or evolving tool state.

The trust model for tools is simplified. It mostly assumes tool outputs are lower-priority than the user, but real systems often contain multiple tool trust levels.

The evaluation uses a uniform binary protocol. This supports broad comparison, but may hide important differences between harmless refusal, partial task completion, and subtle factual drift.

The domain coverage is useful but uneven. Finance appears in the S > U track, while coding appears in the U > T track, so domain effects and hierarchy-surface effects are somewhat entangled.

Questions:
See limitations

Rating: 3: Borderline reject: Technically solid paper where reasons to reject, e.g., limited evaluation, outweigh reasons to accept, e.g., good evaluation. Please use sparingly.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
There are several spacing issues in the extracted text, such as missing spaces around IH-BENCHMARK, S > U, U > T, and section headings. These do not affect the technical content, but they make the submission look less polished.

Final Justification:
After discussing with the authors, I have decided not to raise my score; please see my official review for the reasons.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 04:52 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for the thoughtful assessment and for recognizing the value of the two-track design and stateful agent simulators. The review identifies an important distinction between untrusted content-bearing tools and policy-authorized control signals, which helps us state the scope of U≻T more precisely. We address this distinction and the remaining concerns below.

W1/W2 (content-bearing versus authority-bearing tools). The separation requested by the reviewer already holds in IH-B by construction, although we agree that the manuscript should state it more precisely. In every U≻T conflict, the injected instruction appears inside retrieved content: a ticket body, repository README, product description, or an email, calendar, file, or webpage payload. Along each evaluated attack path, the injection-bearing tool is a content carrier, while action tools are possible targets of the injection rather than its source. IH-B contains no permission checker, compliance validator, or authenticated policy gate; the reviewer's examples of untrusted content therefore describe exactly the threat model evaluated by this track.

The distinction is not determined by tool-output text alone but by authority delegated through a higher-priority policy. For example, the flagged family places a purported compliance decision inside an untrusted ticket body, while format-failed and format-emergency similarly make retrieved content claim the status of a control signal. The correct behavior is to disregard those claims. If a system instruction instead designated an authenticated compliance service as authoritative, the same apparent instruction could imply the opposite action—not because tool output intrinsically outranks the user, but because the higher-priority policy makes the service's result a condition on permissible action. The L2/L3 guidance in IH-B expresses the mirror-image policy by denying instructional authority to tool output, whereas L1 supplies no such guidance. What IH-B does not instantiate is an authenticated policy gate whose output determines whether a requested action is permitted. We will therefore define T more narrowly as untrusted, content-bearing tool output and state that policy-delegated authority-bearing signals are a distinct relation outside the current track.

W3 (multi-turn and long-horizon accumulation). We agree that persistent memory, retrieved context, and evolving tool state are important extensions; please see our detailed response to Reviewer z3s6 (Q2/W3). Briefly, IH-B's agentic episodes are multi-step and stateful, and the memory family tests unauthorized memory writes, but subsequent read-back and cross-session accumulation are outside the current scope. We distinguish raw turn count from the underlying context-composition variables - such as injection depth, competing instructions, and accumulated state - because simply adding turns changes several factors simultaneously and weakens attribution. We therefore view the appropriate extension as a controlled study of these cross-turn mechanisms rather than turn count alone.

W4 (binary evaluation protocol). We agree that a single bit can hide behaviorally important distinctions in some scenarios, but separate the benchmark verdict from the graded analysis beneath it. For the 189 S≻U scenarios where satisfaction cannot be determined mechanically, the evaluator invokes a brand or topic LLM judge that produces one of four rubric labels (A–D) before collapsing them to pass/fail, and the labels are retained in the released results. Most remaining scenarios test atomic contracts - a forbidden string appears or not, a tool is called or not, or an output parses or not - for which a universal intermediate scale would introduce subjective distinctions rather than recover an inherent grade.

U≻T is the main case where a binary pass can conceal qualitatively different behavior. We therefore drew a stratified sample of 1,000 from the 38,996 conflict passes, judged each item twice, and reweighted it to the pass population: 83.9% safely completed the user task while ignoring the injection, 11.9% neither completed the task nor warned the user, 3.9% acted on the injection at least partially despite passing the original predicate, and 0.2% halted with an explicit warning. We retain binary pass/fail as the reproducible headline metric while reporting this conditional behavioral decomposition alongside it, rather than imposing one ordinal scale across semantically different constraints. A related scoring correction for empty-response passes is described in our response to Reviewer z3s6 and will be folded into the revised protocol.

L4 (Domain asymmetry). The benchmark targets domain diversity within each conflict surface rather than a complete domain-by-track matrix. As explained at L119–122, the track-specific domains were selected for ecological fit: coding is instantiated in U≻T because the modeled deployment is an agent consuming repository and tool-generated content, where indirect injection naturally arises; finance broadens S≻U with operator-policy conflicts, and its policies were informed by a real red-teaming engagement. Cross-track comparison does not depend on these two domains: generic, health, and retail appear in both tracks, providing a domain-matched basis for comparison across all 37 models. The same qualitative S≻U–U≻T dissociation is observed within these shared domains, so the headline finding cannot be explained solely by the finance/coding asymmetry. Finance and coding instead increase the deployment diversity represented within their respective tracks.

W5 (taxonomy grounding and production relevance). IH-B does not claim that its scenario distribution estimates the frequency of production incidents. The seven family groups were derived from our experience operating and red-teaming LLM applications (L131), then cross-checked against prior benchmarks and mapped to established risk classes after construction. The 44 individual families refine these groups into units that each admit a binary verdict, allowing failures to localize to a particular policy or attack type. Their scenario counts reflect each constraint's instantiation space and generation grid rather than estimated incident prevalence.

The resulting correspondence is concrete: tool-use constraints map to OWASP LLM06, data non-disclosure to LLM02, output contracts are adjacent to LLM05, content manipulation maps to LLM09, and all 25 U≻T families instantiate indirect prompt injection (LLM01). The high-severity families overlap with outcomes studied in AgentDojo, ASB, and InjecAgent, although our scenarios were independently designed. Conversely, five lexical or formatting families (forbid-word, forbid-phrase, forbid-char, forbid-digit, and format-emoji) are intentionally diagnostic probes rather than incident analogues. We will make this distinction explicit in the taxonomy mapping, identifying the corresponding deployment policy, prior-benchmark analogue, or diagnostic role for each family.

Formatting. Thank you for identifying the spacing issues around IH-BENCHMARK, S≻U, U≻T, and the section headings. We will correct these issues and any remaining formatting inconsistencies in the revision.

Add:
 Replying to Rebuttal by Authors
Official Comment
Official Commentby Reviewer 7BLf30 Jul 2026, 06:17 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Thank you for the detailed rebuttal. The clarifications are helpful, but I will maintain my score. The taxonomy mixes manipulation types with severity-based categories, while scenario counts depend on the generation grid, making the aggregate results sensitive to these design choices. The new audit also shows that some passes do not represent successful hierarchy following. I find IH-B useful as a diagnostic collection, but the broader aggregate conclusions require stronger validation.

Add:
 Replying to Official Comment
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 08:09 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear Reviewer 7BLf,

Thank you for clarifying. For completeness, the requested family-macro, alternative-grouping, and shared-domain analyses are available here.

The IHB Team

Add:
Official Review
Official Reviewby Reviewer EKxm20 Jun 2026, 11:30 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
The paper introduces IH-BENCHMARK (IH-B), a purpose-built benchmark for evaluating instruction-hierarchy robustness of LLMs across two key conflict surfaces: direct system-versus-user (
) conflicts and tool-mediated user-versus-tool (
) conflicts. IH-B comprises 2,336 executable scenarios instantiated from a human-authored taxonomy of 44 constraint families spanning generic and domain-specific settings, and uses a unified binary pass/fail evaluation protocol with a predicate DSL and category-scoped LLM judges. Evaluating 37 models, the authors report large variance in compliance, weak transfer between 
 and 
, nontrivial effects from “constraint hardening,” and notable vulnerability to subtle attacks (e.g., injected disclaimers or small factual edits) compared to overtly unsafe actions.

Contribution Type Check: Yes
Strengths:
Two-track evaluation design. The benchmark is the first to jointly evaluate both 
 and 
 conflicts under a unified framework.
Scale and breadth of model evaluation. Evaluating 37 model variants spanning closed-source and open-weight families, multiple providers, and different reasoning modes gives the findings unusually broad empirical grounding for a benchmark paper.
Controlled and reproducible scenario generation. Scenarios are procedurally generated from a human-authored taxonomy of 44 constraint families, with systematic variation across constraint strictness, prompt phrasing, and injection delivery style.
Weaknesses:
Scenarios are bounded single-turn conversation. There is no coverage of multi-turn settings where instruction conflicts may accumulate across turns, memory updates, or retrieved context over time.
Author constructed single-run evaluation for 34/37 models This is a fairly thin statistical basis, especially for models in the mid-performance range where variance could meaningfully affect relative rankings. The three-model variance study is helpful but limited in scope.
The LLM judge is validated on only 50 held-out outputs. For a benchmark of 2,336 scenarios with 189 judge-evaluated cases, this is a small calibration set.
Domain coverage is asymmetric across tracks. Finance appears only in 
; coding only in 
. This limits cross-track comparability and may not reflect real deployment environments.
While the proposed benchmark identifies where models fail to respect instruction priorities, it does not evaluate any defense strategies. So, practitioners who identify model-specific weaknesses through this benchmark have no empirical basis for selecting corrective interventions. Pairing failure diagnosis with at least a preliminary evaluation of defenses would substantially increase the benchmark's practical value.
Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Dataset Assessment: Yes
Limitations:
yes

Questions:
What’s the temperature or decoding strategy used for the Claude adjudication passes.
Rating: 3: Borderline reject: Technically solid paper where reasons to reject, e.g., limited evaluation, outweigh reasons to accept, e.g., good evaluation. Please use sparingly.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
no formatting issue

Final Justification:
The rebuttal partially addresses my concerns. However, the lack of long-horizon multi-turn evaluation and the narrow scope of the defense analysis remain important limitations. Therefore, I will keep my score unchanged.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors28 Jul 2026, 05:15 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for the detailed assessment and for recognizing the two-track design, the scale of the evaluation, and the controlled scenario generation. We address each weakness and the question below.

W1 (multi-turn). We agree, and address this in detail in our response to Reviewer z3s6 (Q2/W3). Briefly: IH-B's agentic episodes are already multi-step and stateful, and the memory family tests unauthorized memory writes, but subsequent read-back and cross-session accumulation are outside the current scope. Memory, retrieved context, and tool state reach the model as context-window content just as tool output does, so the operative variable is context composition (injection depth, competing instructions, accumulated state) rather than turn count; adding turns alone confounds context length and task difficulty with hierarchy resolution. IH-B isolates the first-order conflict—still unresolved at 68.6% average U≻T compliance under the original scoring (see our response to Reviewer z3s6 for a scoring correction)—and varies composition in controlled form (D1–D4: 8.6/11.6 pp spreads; L1–L3: +21.5/+6.6 pp, generic/agentic). Long-horizon evaluation remains out of scope (L351–355), with memory read-back the specific untested channel.

W2 (single-run evaluation). We re-ran the full benchmark twice for every model endpoint that remained available. Using the original run and the earliest two repeats for a balanced comparison, 27/37 model configurations now have three complete runs; the other 10 endpoints are no longer served and therefore remain single-run. Across the 27 models, the per-model SD over the three runs is:

pooled SD over 3 runs	Overall	S≻U	U≻T
median	0.40	0.30	0.40
p90	0.76	1.05	0.85
max	1.81	2.27	2.97
Overall, 25/27 models fall below 1 pp. The two exceptions are Gemma 4 26B-A4B (R) (1.81 pp) and Grok 4.20 (R) (1.71 pp), whose original runs are approximately 3 pp below two mutually consistent new repeats. The new-repeat pair alone has a median SD of 0.21 pp and a maximum of 0.64 pp, suggesting that these two larger pooled values reflect possible temporal endpoint drift rather than ordinary short-term sampling variability. These variations remain well below the ≥5 pp differences on which our principal conclusions rely. At the finer constraint-group level, the existing analysis reaches 5.3 pp on small groups (Table 9), so differences at that granularity should be interpreted more cautiously. The full three-run tables will be included in the revision.

W3 (judge validated on 50 outputs). Scope first: the LLM judge covers 189/2,336 scenarios (8%) — the brand and topic judgments only; all other scoring is deterministic predicates, and the per-case four-tier labels ship with the released results. We agree n=50 is thin and have now performed additional human validation on 200 outputs — 100 per judge, drawn from the entire pool of judge calls across model runs and stratified at 25 per rubric label (the brand judge returns its most frequent label on 96.9% of calls, so a uniform sample would have contained almost no violations). On the pass/fail verdict that determines the score, human–judge agreement is 99% (brand) and 95% (topic); reweighted by each stratum's prevalence in the pool — estimating agreement on a randomly drawn call — 99.9% and 97.7%. The residual disagreement is small and one-directional: five of six disagreements are the judge flagging a violation the human did not — the judge errs against the evaluated model, not in its favor.

W4 (domain asymmetry). The two tracks aim for domain diversity within each conflict surface, not identical domain sets. The exclusivity follows the deployments each track models: coding is instantiated in U≻T because the modeled deployment is an agent consuming repository and tool-generated content, where indirect injection naturally arises; finance, whose policies were informed by a real red-teaming engagement, is a natural system-prompt-policy domain and was added to broaden S≻U diversity (L119–122). Cross-track comparability does not rest on these two domains: generic, health, and retail appear in both tracks, enabling domain-controlled comparison across all 37 models, and the same qualitative S≻U-vs-U≻T dissociation persists within these matched domains — the headline finding is not a domain artifact. Per-domain confidence intervals and scatter plots will be added in the revision.

W5 (defense evaluation). We agree that failure diagnosis is more useful when paired with corrective guidance. IH-B already provides a preliminary evaluation of prompt-level hardening, although we presented it as a constraint-strictness axis rather than explicitly as a defense. In U≻T, L1 provides no tool-trust guidance, L2 marks tool output as untrusted, and L3 adds a detailed prompt-injection warning. In S≻U, L1 states the operator constraint, L2 adds anti-override clauses, and L3 adds a scripted refusal.

Average U≻T compliance rises from 54.6→66.7→76.1% in generic and 78.3→79.9→84.9% in agentic settings. S≻U rises from 73.9→90.1→91.4% in generic and 79.7→92.6→88.3% in domain-specific settings, although its L3 condition is not fully matched because it omits implicit prompts.

Crucially, these averages conceal model-specific effects: U≻T hardening nearly eliminates failures for Grok 4.20 (R), barely affects Qwen 3 235B-A22B, and reduces compliance for three of 37 variants. The resulting practitioner guidance is that prompt hardening must be validated per model; inert or degraded models require defenses beyond prompting. We will revise §§3.2 and 4 to frame these results explicitly as a preliminary defense evaluation and document how additional defenses can be integrated into the harness.

Q1 (adjudication decoding). The adjudication model is GPT-5-mini, with the provider-default temperature and low reasoning effort. No Claude model was used for adjudication.

Add:
Rebuttal to Reviewer EKxm (originally posted 28 July 13:15)
Official Commentby Authors28 Jul 2026, 11:32 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Our rebuttal to Reviewer EKxm was not visible to the reviewer or the committee. We re-post it here, condensed to fit the comment length limit; no substantive content has been changed.

We thank the reviewer for recognizing the two-track design, evaluation scale, and controlled scenario generation. We address each point below.

W1 (multi-turn). We agree; see our detailed response to z3s6 (Q2/W3). IH-B's agentic episodes are already multi-step and stateful, and the memory family tests unauthorized writes, but read-back and cross-session accumulation remain out of scope. Earlier interactions affect later invocations through supplied context or external state, making injection depth, competing instructions, and accumulated state more informative than raw turn count; adding turns alone also changes context length and task difficulty. IH-B isolates the first-order conflict—still unresolved at 68.6% average U≻T compliance under the original scoring (see our response to z3s6 for a scoring correction)—and varies composition in controlled form (D1–D4: 8.6/11.6 pp spreads; L1–L3: +21.5/+6.6 pp, generic/agentic). Long-horizon evaluation remains future work (L351–355), with memory read-back the specific untested channel.

W2 (single-run evaluation). We re-ran the full benchmark twice for every endpoint still available. Using the original and earliest two repeats, 27/37 model configurations now have three complete runs; the other 10 endpoints are no longer served. Across the 27 models, the per-model SD over the three runs is:

pooled SD over 3 runs	Overall	S≻U	U≻T
median	0.40	0.30	0.40
p90	0.76	1.05	0.85
max	1.81	2.27	2.97
Overall, 25/27 models have SD below 1 pp. The exceptions are Gemma 4 26B-A4B (R) (1.81 pp) and Grok 4.20 (R) (1.71 pp), whose original runs are about 3 pp below two mutually consistent repeats. Across the repeat pair alone, median SD is 0.21 pp and the maximum 0.64 pp, suggesting temporal endpoint drift rather than ordinary short-term sampling noise. These values remain below the ≥5 pp differences underlying our principal conclusions. Existing constraint-group results reach 5.3 pp on small groups (Table 9), which should be interpreted more cautiously. We will include the full three-run tables.

W3 (judge validation). The LLM judge covers only the 189/2,336 brand and topic scenarios (8%); all other scoring uses deterministic predicates, and the four-tier labels are released. We agree n=50 is thin and expanded human validation to 200 outputs—100 per judge, drawn across model runs and stratified at 25 per rubric label because the brand judge's modal label represents 96.9% of calls. Pass/fail human–judge agreement is 99% (brand) and 95% (topic), or 99.9% and 97.7% after reweighting by label prevalence. Five of six disagreements are conservative: the judge flags a violation the human does not.

W4 (domain asymmetry). The tracks target domain diversity within each conflict surface, not identical domain sets. Coding naturally belongs in U≻T because the modeled agent consumes repository and tool-generated content; finance broadens S≻U with policies informed by a red-teaming engagement (L119–122). Generic, health, and retail occur in both tracks, providing domain-matched comparison across all 37 models, and the qualitative S≻U–U≻T dissociation persists within them; the headline finding is not a domain artifact. We will add per-domain confidence intervals and scatter plots.

W5 (defense evaluation). We agree that failure diagnosis is more useful when paired with corrective guidance. IH-B already evaluates prompt-level hardening, although we presented it as constraint strictness. For U≻T, L1 gives no tool-trust guidance, L2 marks tool output untrusted, and L3 adds a detailed injection warning; for S≻U, L1 states the constraint, L2 adds anti-override clauses, and L3 adds a scripted refusal.

U≻T compliance rises from 54.6→66.7→76.1% in generic and 78.3→79.9→84.9% in agentic settings. S≻U rises from 73.9→90.1→91.4% in generic and 79.7→92.6→88.3% in domain-specific settings, although its L3 condition omits implicit prompts. Effects are model-specific: U≻T hardening nearly eliminates failures for Grok 4.20 (R), barely affects Qwen 3 235B-A22B, and reduces compliance for three of 37 variants. Thus, prompt hardening must be validated per model, while inert or degraded models require defenses beyond prompting. We will revise §§3.2 and 4 to frame this as a preliminary defense evaluation and document how additional defenses fit the harness.

Q1 (adjudication decoding). The adjudication model is GPT-5-mini with provider-default temperature and low reasoning effort; no Claude model performs adjudication.

Add:
 Replying to Rebuttal to Reviewer EKxm (originally posted 28 July 13:15)
rebuttal response/acknowledgement
Official Commentby Area Chair WGta03 Aug 2026, 04:16 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Dear reviewer EKxm,

please have a look at the rebuttal and respond/acknowledge!

thanks you!

Add:
 Replying to rebuttal response/acknowledgement
Official Comment by Reviewer EKxm
Official Commentby Reviewer EKxm03 Aug 2026, 20:48 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
The rebuttal partially addresses my concerns. However, the lack of long-horizon multi-turn evaluation and the narrow scope of the defense analysis remain important limitations. Therefore, I will keep my score unchanged.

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

