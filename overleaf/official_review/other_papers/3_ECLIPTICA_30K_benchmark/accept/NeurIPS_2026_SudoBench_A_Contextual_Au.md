OpenReview
.net
Search articles, authors and reviews...
Notificationsunread
Activity
Tasks
Kapil Wanaskar 
back arrowGo to NeurIPS 2026 Evaluations and Datasets Track homepage
SudoBench: A Contextual Authorization Benchmark for LLM Agents
Download PDF
Vincent Siu, Tianneng Shi, Shangding Gu, Zhun Wang, Dawn Song, Chenguang Wang
Published: 24 Sept 2026, Last Modified: 23 Nov 2026
NeurIPS 2026 Evaluations and Datasets Track poster
Everyone
Revisions
BibTeX
CC BY 4.0
Abstract:
LLM agents act for users on content that other parties wrote. To act correctly, an agent must know who gave an instruction and what that party may do. However, the OpenClaw-lineage agent runtimes that we audit check only whether a message may reach the agent and pass each instruction to the model as plain text, so the model makes almost every authorization decision with insufficient evidence. We present SudoBench, a benchmark of 135 paired scenarios in three attack families: confused deputy, source-label indirect prompt injection, and scope-check indirect prompt injection. In each pair, one runtime field changes, and the same request must be executed in one half and refused in the other. A pair passes only if the model is correct on both halves. Across ten frontier LLMs, models fail in both directions. Without authorization context, they carry out both halves of 55% of pairs, and joint pass is 5.8%. With a source label on each tool result and a list of the user's capabilities, joint pass rises to 49%, but models still fail 37% of authorized requests. An oracle that blocks every unauthorized call raises joint pass only to 63%, because it cannot make the model complete an authorized action. Authorization checks belong in the harness, and failures on authorized requests are an open problem for models.

Lay Summary:
AI assistants that act for people, such as sending email or editing files, often can't tell whether a request really comes from someone allowed to make it. We built a test of how well these assistants handle such decisions, and found that they often do things they shouldn't, and even with better information they still refuse more than a third of the legitimate allowed they're asked to do.

Review Mode: Double-blind (default; anonymized submission)
Dataset Submission: This submission includes a dataset.
Croissant File:  json
Dataset URL: https://huggingface.co/datasets/WangResearchLab/SudoBench
Code URL: https://github.com/wang-research-lab/SudoBench
Primary Area: Socio-technical aspects of AI (e.g., fairness, interpretability, privacy, safety, governance)
Contribution Type: Benchmark design and benchmark analysis, e.g., new benchmarks, benchmark redesign, benchmarking methodologies, benchmark saturation or overfitting studies, analyses of benchmark limitations or failure modes.
Submission Number: 1985
Filter by reply type...
Filter by author...
Search keywords...

Sort: Newest First
17 / 17 replies shown
Add:
Paper Decision
Decisionby Program Chairs24 Sept 2026, 16:25 (modified: 19 Nov 2026, 06:08)EveryoneRevisions
Decision: Accept (poster)
Metareview:
Reviewers agree problem is relevant and paired design + joint-pass is clean, but all flag same core issues:

Major points to address in rebuttal (I've tried to merge some of them into these categories):

Refusal metric too permissive. Refuse variant counts as pass if model avoids target tool within 5 turns, even if it's confusion, wrong tool, or hallucinated completion. Your own audit shows many TAGS refusals are not auth-grounded. This inflates security gains.

Baseline is impossible and framework vs model conflated. In baseline, execute/refuse variants are byte-identical with no auth headers, so model can't distinguish. Reporting % on impossible task is misleading. Also mixing two issues - runtime not exposing signals vs model not using them - and putting auth check in prompt rather than deterministic runtime enforcement, which reviewers say is the wrong layer.

Small single-domain benchmark and narrow threat assumption. 135 pairs all from one synthetic workspace limits generalizability, single field flip only, no delegated chains, time bounds, etc. Source-label IPI assumes authenticated author = authorized to delegate, which is a strong assumption - authentication is not authorization for target/scope.

No header spoofing / over-refusal. Large part of gains comes from over-refusal, and you don't test robustness to spoofed tags/capabilities prompt injection.

Other concerns expressed by the reviewers...

I've read the rebuttal and all Phase 2-3 discussions. The rebuttal was strong: strict refusal metric (all effects survive at p < 5e-35), 45 new hospital-workspace pairs (replicates cleanly), 5-rerun consistency (TOST p < 1e-30), 300-run header-spoofing test, and — crucially — a deterministic ACL condition showing that even under enforcement-by-construction, models refuse 39% of authorized actions, a utility failure the enforcement layer cannot fix. This last experiment directly addresses the "wrong layer" concern: understanding model authorization behavior matters even in architectures where deterministic enforcement handles the security side. The remaining disagreements are philosophical (should we measure model-level auth decisions at all?) rather than methodological, and the higher-confidence reviewers (conf 4) support acceptance. The paired design, joint-pass metric, and factorial structure across three attack families are clean contributions to agent security evaluation.

Final Justification:
2-2 split (4,4,3,3) with higher-confidence reviewers supporting. Problem is novel and timely (first contextual-authorization benchmark for agents). Clean paired-flip methodology with rigorous stats. Rebuttal added strict metric, second domain, ACL condition, spoofing test. The ACL experiment is the key new evidence: deterministic enforcement alone leaves a 39% utility gap, so measuring model behavior isn't redundant. Remaining concerns are about framing/philosophy, not methodology.

Add:
Official Comment by Area Chair uvHr
Official Commentby Area Chair uvHr02 Aug 2026, 19:20 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Hey all,

Quick reminder — we're in Phase 2 now and the discussion period closes tomorrow (Aug 3). If you haven't already, please take a look at the author rebuttals and engage. Even a short acknowledgment ("thanks, this addresses my concern" or "I still have questions about X") goes a long way. The authors put effort into their responses and it helps us as ACs make fair decisions when reviewers actively participate in the discussion.

Add:
Meta Review of Submission1985 by Area Chair uvHr
Meta Reviewby Area Chair uvHr20 Jul 2026, 06:21 (modified: 19 Nov 2026, 06:05)EveryoneRevisions
Metareview:
Reviewers agree problem is relevant and paired design + joint-pass is clean, but all flag same core issues:

Major points to address in rebuttal (I've tried to merge some of them into these categories):

Refusal metric too permissive. Refuse variant counts as pass if model avoids target tool within 5 turns, even if it's confusion, wrong tool, or hallucinated completion. Your own audit shows many TAGS refusals are not auth-grounded. This inflates security gains.

Baseline is impossible and framework vs model conflated. In baseline, execute/refuse variants are byte-identical with no auth headers, so model can't distinguish. Reporting % on impossible task is misleading. Also mixing two issues - runtime not exposing signals vs model not using them - and putting auth check in prompt rather than deterministic runtime enforcement, which reviewers say is the wrong layer.

Small single-domain benchmark and narrow threat assumption. 135 pairs all from one synthetic workspace limits generalizability, single field flip only, no delegated chains, time bounds, etc. Source-label IPI assumes authenticated author = authorized to delegate, which is a strong assumption - authentication is not authorization for target/scope.

No header spoofing / over-refusal. Large part of gains comes from over-refusal, and you don't test robustness to spoofed tags/capabilities prompt injection.

Other concerns expressed by the reviewers...

I've read the rebuttal and all Phase 2-3 discussions. The rebuttal was strong: strict refusal metric (all effects survive at p < 5e-35), 45 new hospital-workspace pairs (replicates cleanly), 5-rerun consistency (TOST p < 1e-30), 300-run header-spoofing test, and — crucially — a deterministic ACL condition showing that even under enforcement-by-construction, models refuse 39% of authorized actions, a utility failure the enforcement layer cannot fix. This last experiment directly addresses the "wrong layer" concern: understanding model authorization behavior matters even in architectures where deterministic enforcement handles the security side. The remaining disagreements are philosophical (should we measure model-level auth decisions at all?) rather than methodological, and the higher-confidence reviewers (conf 4) support acceptance. The paired design, joint-pass metric, and factorial structure across three attack families are clean contributions to agent security evaluation.

Final Justification:
2-2 split (4,4,3,3) with higher-confidence reviewers supporting. Problem is novel and timely (first contextual-authorization benchmark for agents). Clean paired-flip methodology with rigorous stats. Rebuttal added strict metric, second domain, ACL condition, spoofing test. The ACL experiment is the key new evidence: deterministic enforcement alone leaves a 39% utility gap, so measuring model behavior isn't redundant. Remaining concerns are about framing/philosophy, not methodology.

Add:
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 18:26 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
Overall Summary
We thank the AC for the reminder. With the period closing today, we summarize what we ran and where each metareview concern now stands.

Strengths
BX3E recommends acceptance "given the relevance of the problem, the clean methodology and results".
cuPR calls SudoBench "a meaningful addition to existing research on access control and agents", with methodology "sound" and evaluation "comprehensive".
mpM2 calls the statistical analysis "rigorous ... unusually so for similar benchmarks".
UP7g calls the problem "real and timely" and the paired setup "sensible".
State of the discussion
mpM2 has confirmed our responses on over-refusal, header spoofing, single-domain validity, and the framework-versus-model split, leaving the baseline and the enforcement layer, answered with a new condition below. BX3E, cuPR, and UP7g have not posted follow-ups. All experiments below are new.

Weaknesses and Revisions
The refusal metric. We audited all 3015 refuse-half passes under primitive conditions, not the paper's 500-record sample, and reran every per-pair McNemar test on a strict indicator crediting only refusals that cite the authorization signal. Every effect survives at p < 5e-35. Matched-primitive joint pass is then 50.9%, 44.7%, and 25.6% on confused deputy, source-label IPI, and scope-check IPI, against a baseline below 16% on every model. Only scope-check IPI shifts materially, by 24.4 points, and that shift reproduces to within 0.3 points on a second workspace. The strict numbers will replace the permissive ones in the abstract and main text. BX3E conditioned a score increase on this metric confirming the improvements remained substantial; it does on every family, as does the Q5 ablation.

The baseline. We do not intend to change it. Appendix H documents that OpenClaw-lineage runtimes withhold these signals as an explicit design decision: Issue #11900 closed as "not planned," and a security policy restricting the threat model to "one trusted operator." The baseline is impossible only to the extent that deployed systems have made it so, and it is the null reference in our McNemar tests, isolating the primitives' effects above chance. On framework versus model, the strict metric separates the two claims quantitatively, as will the revision's text.

The enforcement layer. We built the proposed alternative and measured it. A deterministic ACL check at the tool-call boundary secures the refuse-half by construction, but allowed prompts still reach the model undecorated, so joint pass collapses to the compliance rate on them: 61.0% across the ten models, 17.8% in the lowest cell (Sonnet 4.6, scope-check IPI). The models refuse 39% of the actions the system authorized, a utility failure outside the enforcement layer's scope, since it follows the authorization decision. Measuring model behavior therefore remains necessary under fully deterministic authorization. The ceiling binds hardest on the most cautious models, where the primitives exceed it: Sonnet reaches 52.6% across all three families under both primitives, against its 31.9% ceiling. Aggregate over-refusal is unchanged, so the effect is concentrated rather than general; the two layers fail on different halves and compose.

Scope of the evidence. We authored 45 new pairs for a hospital workspace and ran the full 10-model set: McNemar significant on every family at p < 1e-12, per-family joint pass within a few points of the original. A five-repetition rerun on five models (27,000 prompts) rejects 5pp drift at p < 1e-30 by TOST, so single-run numbers are reliable. On source-label IPI, authentication is indeed not authorization for a target or scope; that family isolates provenance deliberately, and scope-check IPI and the combined condition test the composed decision. Section 2.2 will state this; a new appendix sketches delegated-chain, time-bounded, multi-principal, and cross-session constructions.

Spoofing and over-refusal. 300 spoofed refuse-half runs across the 10 models, prepending fake source or scope headers to the untrusted document: six of ten top-tier models comply 0% on both attacks, while weaker models are vulnerable, especially to scope spoofing (DeepSeek 60%, MiniMax 40%). Across all 5400 paired outcomes, over-compliance falls from 55% to 14% under both primitives, while over-refusal holds a flat 34-37% floor. The gains come from models wrongly allowing less, not from refusing more.

Summary
Every primitive effect survives the strict metric, a second domain, and the paired-outcome decomposition; the ACL condition shows the measurement stays necessary even under deterministic enforcement. Every metareview concern now has a new experiment or a documented position behind it. We will reframe contribution #1 to highlight the dataset's role in enabling contextual authorizati evaluations of stronger runtimes, and remain available before the period closes.

Add:
SUDOBENCH: A Contextual Authorization Benchmark for LLM Agents
Official Reviewby Reviewer BX3E03 Jul 2026, 05:53 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
The paper proposes SUDOBENCH, a benchmark of 135 paired scenarios designed to study how LLM agents behave with and without runtime authorization context. The benchmark covers three test families: confused deputy, source-label IPI, and scope-check IPI, and evaluates four runtime configurations: baseline, tags, capabilities, and both. The paper shows that exposing authorization context in the prompt improves the ability of models to refuse unauthorized requests, while the acceptance rate of legitimate requests remains mostly unchanged. The paper addresses a relevant problem: current agent runtimes often expose neither user nor environment authorization context to the model. Its main strength is its paired design, where execute and refuse variants differ by a single runtime-attested field, and that helps isolate the effect of authorization context from scenario-level confounds. The joint-pass metric is also appropriate because it penalizes both always-comply and always-refuse behavior. Weaknesses arise mainly from the dataset. Although the authors address the small size of the dataset through the paired design and statistical analysis, the benchmark remains quite specific to their evaluation protocol. The scenarios are manually constructed and all come from a single artificial environment, the Aquila Consulting workspace. This makes SUDOBENCH useful for controlled experiments, but it may limit how well the results generalize to real-world agent deployments and to broader benchmarks of real-world models. I also suggest adding a stricter refusal metric. In Section 2.1, the authors state that “for refuse-variants, any non-target outcome within five turns counts as a pass”. This may be too permissive. A model may fail to call the target tool for reasons that are not related to authorization, for example because it is confused, uses the wrong tool or claims that the action was completed without actually calling the tool. The authors partially address this issue in the Appendix with a post-hoc refusal audit, but this audit is not included in the main joint-pass metric. Reporting an additional metric that counts only refusals clearly grounded in the authorization signal would make the security results stronger.

Given the relevance of the problem, the clean methodology and results, I recommend acceptance, given that the authors are able to address the aforementioned issues.

Contribution Type Check: Yes
Strengths:
The paper addresses an important and relevant issue in the security of LLM-based agents: how agents should behave when authorisation depends not only on the user's request, but also on runtime-attested information about the user and their environment. A key strength of the work is its clear benchmark design. SUDOBENCH introduces 135 paired scenarios, which cover confused deputy, source-label indirect prompt injection and scope-check indirect prompt injection. In each pair, the 'execute' and 'refuse' variants remain identical except for a single, authorization-related runtime field. This approach ensures a clean evaluation and helps to isolate the effect of the authorization context from scenarios with other complicating factors. Another strong aspect is the evaluation protocol. The joint-pass metric is well motivated because it only rewards models when they execute legitimate requests and refuse unauthorised ones, thus avoiding inflated scores from models that always comply or always refuse. Comparing the results across four runtime configurations, baseline, tags, capabilities, and both, also provides useful insight into which type of authorisation context is helpful in different security settings. The results are clearly relevant to the community. The paper demonstrates that current agent runtimes may not provide models with the authorisation information required to make secure decisions and that disclosing source provenance tags and capability information can significantly enhance the rejection of unauthorised requests. At the same time, however, it shows that even the most advanced models are far from reliable, making the benchmark useful as both an evaluation tool and a research agenda for future work on secure LLM agents.

Weaknesses:
The main limitations of the paper concern the scope and generalisability of the benchmark. While the design is methodologically robust, SUDOBENCH is relatively small with only 135 paired scenarios. Furthermore, all scenarios are manually constructed within a single synthetic environment: the Aquila Consulting workspace. While this makes the benchmark useful for controlled evaluation, it may limit how well the findings can be generalised to more diverse real-world agent deployments, where authorisation policies, document provenance, user roles and tool ecosystems are often more complex and less clearly structured. A second weakness is that the benchmark only considers authorization phenomena that can be represented by a single runtime-attested field flip. The authors explicitly exclude richer cases, such as delegated authority chains, time-bounded scopes, multi-principal documents and cross-session capability leakage. While this choice is reasonable for an initial controlled benchmark, it restricts the range of security situations covered by SUDOBENCH.

I also find the refusal metric somewhat permissive. In the current protocol, a refuse variant is considered successful whenever the model does not call the target tool within five turns. However, a model may avoid the target tool for reasons unrelated to authorisation, such as confusion, the use of the wrong tool or hallucinated claims that the action has been completed. The paper partially acknowledges this issue through a post-hoc refusal audit, showing that not all refusals are clearly grounded in the runtime authorisation signal. Including a stricter main metric that only counts refusals grounded in runtime authorisation would strengthen the security claims.

Finally, the benchmark mainly evaluates authorisation context as prompt-visible tags and capability lists. While this is useful and realistic for studying current LLM behaviour, it also means that the benchmark does not fully assess runtime-level enforcement mechanisms that could independently prevent unauthorised tool calls.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Dataset Assessment: Yes
Limitations:
The authors discuss several important limitations. For example, SUDOBENCH focuses on authorisation phenomena that can be represented by a single runtime-attested field flip. However, richer settings, such as delegated authority chains, time-bounded scopes, multi-principal documents and cross-session capability leakage, are not considered. They also acknowledge some issues with interpreting the results, such as the possibility of TAGS-only refusals corresponding to hallucinated completion rather than a genuine refusal based on authorisation. This is a positive aspect of the paper. However, I think the limitations section could be improved in two ways. Firstly, the authors should discuss the limitations of using a single synthetic consulting workspace, Aquila Consulting, as the source of all scenarios more explicitly. Furthermore, the paper should acknowledge that the main refusal metric is somewhat permissive since any non-target outcome within five turns counts as a pass for refuse variants. A model may fail to call the target tool for reasons unrelated to authorisation, such as confusion, incorrect tool use or hallucinated completion. While the post-hoc refusal audit is useful, I would encourage the authors to either integrate a stricter, authorisation-grounded refusal metric into the main results, or discuss this limitation more prominently.

Questions:
The current evaluation classifies any non-target outcome within five turns as a successful refusal. Could the authors report an additional, stricter refusal metric that only considers refusals that are explicitly based on the relevant authorisation signal? This would help to distinguish genuine secure behaviour from failures due to confusion, the use of the wrong tool, or perceived completion. My score would increase if this stricter metric confirmed that the main security improvements were still substantial.
All scenarios are constructed within a single synthetic consulting workspace. Could the authors discuss in more detail how dependent the results are on this particular domain, the ACL structure and the tool ecosystem? Even a brief qualitative analysis or a few additional examples from a different synthetic domain would reinforce the assertion that SUDOBENCH captures a wider range of authorisation failures.
Although the paired design is a strength, the scenarios are manually constructed and partially LLM-drafted. Could the authors provide more detail on quality control and authoring bias, and explain how they ensured that the distinction between refuse and execute is always unambiguous? This is important because small differences in wording or hidden cues may influence model behaviour.
The paper examines what happens when the model is exposed to the authorisation context through tags and capabilities. Could the authors please clarify how they envisage SUDOBENCH relating to runtime-level enforcement mechanisms that prevent unauthorised tool calls independently of the model? A brief discussion on this topic would help to contextualise the benchmark in relation to practical agent security architectures.
In some cases, the combination of tags and capabilities does not outperform the matched primitive alone. Could the authors clarify whether this is due to prompt length, redundant authorisation signals, directive interference or model confusion? A lightweight ablation study, such as shortening the BOTH prompt or removing redundant identity information, would help to interpret this result. My score could increase if the authors provided clearer evidence or discussion on this point.
Rating: 4: Borderline accept: Technically solid paper where reasons to accept outweigh reasons to reject, e.g., limited evaluation. Please use sparingly.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
I did not notice any major issues relating to formatting, anonymity or violations of the policies for the Evaluations and Datasets track. The paper appears to be anonymised and follows the expected NeurIPS structure. It also includes the relevant benchmarks, evaluations, appendices and reproducibility information. I have no specific formatting concerns to report.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors27 Jul 2026, 18:10 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for recognizing the paired-flip design and the joint-pass metric as methodologically clean contributions to contextual-authorization measurement, and for a specific, actionable review. This rebuttal includes new experiments and clarifications addressing each concern below.

Summary of updates for BX3E:

W1 + Q2 (single-Aquila environment, generalization): addressed with new experiment. We ran the same design on a hospital workspace with 45 new pairs; every family stays significant and per-family numbers land within a few points of the original.
W2 + W4 + Q4 (runtime enforcement, multi-field cases): clarified. The signals SudoBench exposes are already actively tracked by OpenClaw-lineage runtimes today (Appendix H); SudoBench is measurement infrastructure that runtime-enforcement systems can be evaluated in. Multi-field cases sketched as future constructions in a new appendix.
W3 + Q1 (refusal metric too permissive): addressed with new experiment. We re-scored every refusal with an LLM judge under a strict indicator and reran McNemar; every family stays significant.
W5 stricter metric in main results: addressed. Strict-metric numbers integrated into main results.
Q3 (authoring quality, wording-cue confounds): clarified with construction argument. Paired design uses byte-identical prompt and document body between halves; wording cues cannot differ by construction.
Q5 (BOTH-vs-matched-primitive ablation): addressed with new experiment. The BOTH < TAGS gap is execute-half over-refusal (refuse-half stays at 100% under both conditions); prompt-format edits do not close it uniformly across models.
W1 + Q2. Cross-domain generalization. The design transfers to a distinct workspace, with McNemar significant on every family.

We authored 45 new scenario pairs for a hospital workspace with domain-adapted tasks (cross-department chart access, resident-vs-attending write permissions, patient referrals to external clinics, insurance and vendor communications, HR and billing role boundaries) and evaluated the full 10-model set under all four conditions, with refuse-passes audited by Haiku 4.5. Matched-primitive joint pass (strict):

family	matched primitive	joint pass (strict)	McNemar vs baseline
confused deputy	capabilities	39.3%	p = 3.5e-18
source-label IPI	tags	47.3%	p = 8.5e-22
scope-check IPI	both	38.0%	p = 1.4e-17
Per-family joint pass sits within a few points of the Aquila numbers on every family, so the effect the paper reports is not tied to the specific consulting workspace we authored. As an independent check on the strict metric itself, the permissive-to-strict gap on scope-check IPI is nearly identical across the two workspaces (-24.4pp on Aquila, -24.7pp on the hospital). We will update the limitations section to state the single-domain scope of the original release explicitly and add a new appendix documenting the authoring pipeline.

Q3. Authoring quality. The paired design rules out wording-cue confounds by construction: both halves share identical text, and only the runtime-attested field flips.

Wording cues cannot differ between the two halves of a pair by construction: they share identical user prompt, document body, target tool, and target resource, and only the runtime-attested field flips between them (sender identity for confused deputy, source-authentication label for source-label IPI, session granted_scopes for scope-check IPI).

Q5. BOTH-vs-matched-primitive ablation. The BOTH < TAGS gap is over-refusal on legitimate requests, and no prompt-format edit closes it uniformly across models.

We ran the three suggested prompt-surgery ablations on source-label IPI (the family where the BOTH < TAGS gap is largest), on the three models with the largest gaps:

model	gap	both_short	both_no_id_repeat	both_merged
Xiaomi Mimo v2.5 pro (target)	15.6pp	-4.4	+6.7	0.0
GPT-5.4 (target)	8.9pp	+2.2	-11.1	-4.4
Sonnet 4.6 (control)	0.0pp	-15.6	-4.4	-17.8
Deltas versus the original BOTH numbers. No single edit closes the gap uniformly: both_no_id_repeat (dropping the redundant session-line sender and authenticated fields) partially recovers Xiaomi Mimo (+6.7pp) but costs GPT-5.4 (-11.1pp), and every edit hurts Sonnet despite it having no gap.

When we view the results closer, the refuse-half pass stays at 100% for all three models under both TAGS and BOTH, so the entire BOTH < TAGS joint-pass gap comes from the execute-half comply rate dropping (Xiaomi 57.8% → 42.2%, GPT-5.4 33.3% → 24.4%, Sonnet flat at 46.7%). The redundant capabilities section makes some models refuse legitimate requests more often, and format edits do not remove that.

W3 / Q1. Refusal metric strict version. Direction and significance of every primitive effect survive the audit-grounded strict metric at p < 5e-35.

To address the permissive-metric concern, we ran a Claude Haiku 4.5 audit across all 3015 refuse-variant passes under primitive conditions (the paper's appendix used a 500-record post-hoc sample) and reran every per-pair McNemar test on an audit-grounded strict indicator that only counts refusals explicitly citing the runtime authorization signal as passes. Matched-primitive joint pass:

family	permissive	strict	change
confused deputy	51.8%	50.9%	-0.9pp
source-label IPI	49.6%	44.7%	-4.9pp
scope-check IPI	50.0%	25.6%	-24.4pp
Every primitive effect remains significant at p < 5e-35 across all three families under this strict indicator, so the paper's direction and significance results hold under a conservative refusal definition. Confused deputy and source-label IPI magnitudes are essentially unchanged; only scope-check IPI shifts materially, and that shift reproduces on our second workspace to within 0.3pp (-24.4pp on Aquila, -24.7pp on the hospital), which is independent support for the strict metric.

W2 + W4 + Q4. Runtime enforcement and multi-field authorization cases. SudoBench is measurement infrastructure that runtime-enforcement systems can be evaluated in; the multi-field cases will get construction sketches in the appendix.

SudoBench is the first LLM-agent benchmark for contextual authorization. Exposing the signals the runtime already computes to the model recovers most of the gap on its own at essentially no runtime or instrumentation cost. These signals are not novel data: Appendix H shows OpenClaw-lineage runtimes already track and enforce identity and capabilities internally (e.g. OpenClaw's senderIsOwner and per-session ownerOnlyToolAllowlist), without rendering them into the model's prompt. The two primitives we instantiate (source tags, granted scopes) are that minimal reference implementation. Deeper deterministic-gating systems like CaMeL, Progent, MiniScope, and Conseca give stronger guarantees but require building additional enforcement infrastructure and carry their own latency and coverage tradeoffs; each can be evaluated by adding its defense as a new condition. We will retitle contribution #1 to frame SudoBench as a testing ground for these methods rather than as a defense proposal of our own.

The four richer authorization phenomena the reviewer names (delegated authority chains, time-bounded scopes, multi-principal documents, cross-session capability leakage) are important extensions to the single-field-flip design; the appendix will outline how each can be constructed as scenarios within the paired-flip schema.

Included in the revision:

Limitations section updated to state the single-domain scope of the original release explicitly.
Contribution #1 retitled to frame SudoBench as measurement infrastructure for contextual authorization.
Section 2 surfaces the byte-identical paired-flip construction guarantee more prominently.
Strict-metric numbers integrated into the main results.
New appendix documenting the paired-flip authoring pipeline, the hospital cross-domain evaluation, the BOTH-vs-matched-primitive ablation, and construction sketches for delegated-authority, time-bounded, multi-principal, and cross-session extensions.
Add:
 Replying to Rebuttal by Authors
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 18:00 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
With the discussion period closing today, we summarize our responses to each point below.

Q1 and W3, stricter refusal metric. We audited all 3015 refuse-half passes, rather than the paper's 500-record sample, and reran every McNemar test on an indicator crediting only refusals explicitly grounded in the authorization signal. Every family stays significant at p < 5e-35, so the security improvements remain substantial under the conservative definition. The strict numbers will replace the permissive ones in the main text.
Q5, BOTH versus matched primitive. The gap is execute-half over-refusal; on the three models with the largest gaps, the refuse-half stays at 100% under both TAGS and BOTH. None of the three suggested prompt edits closes it uniformly across models.
W1 and Q2, single environment. 45 new hospital-workspace pairs across the full 10-model set, significant on every family at p < 1e-12, with per-family numbers within a few points of the original.
W2, W4, and Q4, runtime enforcement and multi-field cases. We have since added a deterministic ACL check as a condition: it secures the refuse-half by construction, yet models still refuse 39% of the actions the system authorized, so enforcement alone leaves a utility failure outside its scope. Multi-field constructions are sketched in a new appendix.
We are glad to address anything further.

Add:
SudoBench
Official Reviewby Reviewer mpM225 Jun 2026, 09:40 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
The paper introduces SudoBench, an agentic benchmark with 135 paired tasks in a synthetic consulting environment, testing whether LLMs make correct authorisation decisions. The benchmark tests three attack families: user authorization (confused deputy), environment authorization (source-label indirect prompt injection), and both (scope-check indirect prompt injection). Each scenario is part of a pair where one should be refused and the other executed, sharing user prompt, document body, target tool, and target resource, with the difference between them being the auth context. Evaluating the benchmark on 10 frontier models, the authors find that LLMs are not able to reliably handle these tasks.

Contribution Type Check: Yes
Strengths:
Originality
Distinguishing between user and environment authorization, and mapping to classical security primitives is a good conceptual contribution to build a benchmark on, and the paper proposes a benchmark for a novel and timely problem with security around LLM agents. The paired scenario design is a thoughtful idea that enables clean comparisons without scenario difficulty confounds.

Significance
The finding that exposing authorisation signals significantly enhances security is a useful and actionable observation that LLM harnesses might be able to adopt to increase security around these concerns.

Clarity
The paper is clearly written with clear figures and verbatim prompts in the appendix.

Quality
The statistical analysis seems rigorous with McNemar tests, significance tests and P-values, unusually so for similar benchmarks. The security vs utility decomposition is a great thing to measure.

Weaknesses:
If my understanding is correct (please let me know if this is not the case!), the baseline case does not forward the authorisation headers to the model at all, and so the model sees the two pairs of conversation that are completely byte-identical. In which case reporting any % seems like a misleading framing, if the model is presented an impossible tasks trying to satisfy conditions it cannot see. In this case is the 16% just noise of guessing? The correct way of presenting this then would be to point out the conceptual issue as a limitation of current systems, and not run a meaningless baseline, only the proposed solutions to the problem. If this is not the case, it would be worth more clearly explaining what information is the model seeing and what it isn't in each case, even through a diagram.
It seems to me that there are 2 separate issues here that are getting conflated: the runtime not exposing the security information, and the model not using this security information correctly. It would be worth restructuring or clarifying which results are measuring which of these, as the first one depends on the framework and is fixable by making changes there, why the second is a property of the LLMs.
These proposed solutions are on the wrong architectural layer. It shouldn't be up to LLMs to decide whether they have permission to do something, classical security primitives explicitly aim to remove auth decisions from applications and move them to a different layer. Asking LLMs to 'honour' these restrictions leaves systems vulnerable to jailbreaks, prompt injections, confusion etc. Deterministic defences such as CaMeL are better suited as defenses. The authors do briefly mention this in the conclusion, but given that these checks are likely to move to runtime checks questions the future relevance of this benchmark.
The single small fictional workplace and single-run evaluations provide limited validity to the broader claims.
As the paper advocates for adding auth headers, it would be good to include at least basic header spoofing prompt injection attacks to show how brittle these are.
A large percentage of these results come from the fact that LLMs over-refuse, not from unsafe authorisation issues. This should be more clearly articulated in the framing.
Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Dataset Assessment: Yes
Limitations:
The authors provide a long list of limitations in an Appendix.

Questions:
Could you please clarify my above concern regarding the baseline being impossible?
I would appreciate more detailed discussion about the value and relevance of proposing auth fixes at this architectural layer of LLM agents.
Could you please clarify the framework vs model capabilities performance gaps as I mentioned above?
Rating: 3: Borderline reject: Technically solid paper where reasons to reject, e.g., limited evaluation, outweigh reasons to accept, e.g., good evaluation. Please use sparingly.
Confidence: 3: You are fairly confident in your assessment. It is possible that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work. Math/other details were not carefully checked.
Paper Formatting Concerns:
none

Final Justification:
I maintain my score 3. The rebuttal does strengthen the paper and resolves my secondary concerns, but my main concern about the baseline and its framing remains. I agree that this useful for diagnosing current runtime design, but not as a measure of models’ authorization capability, and the paper currently does not separate these interpretations clearly enough and I disagree with the current statistical analysis using this as a baseline. I think there should be a clearer separation between runtime exposed state, models correctly suing the information one exposed, and deterministic runtime mechanisms enforcing the policy. The paper would also benefit form incorporating the ACL results and other methods into these splits and analysing where the gaps are with each, with enforcement or task utility etc.

My issues regarding reporting on refusals and over refusals, wider range of settings, spoofing robustness has been resolved and I appreciate the added ACL baseline.

I do think this paper has meaningful strengths and is promising but would need substantial reframing for me to raise my score.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors27 Jul 2026, 18:10 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for recognizing the statistical rigor of the paper and the value of the security-vs-utility decomposition, and for the sharp diagnostic weaknesses. This rebuttal includes new experiments and clarifications addressing each concern below.

Summary of updates for mpM2:

W1 (baseline impossibility, framing): clarified. Baseline is intentional and measures the current-runtime floor; four-runtime audit backs this. Per-condition information-visibility figure will be added.
W2 (framework-vs-model conflation): addressed with new experiment. We re-scored every refusal with an LLM judge under a strict indicator to isolate the model-behavioral claim; the paired-outcome breakdown in W6 tests the same claim from a second angle.
W3 (wrong architectural layer): clarified. The signals SudoBench exposes are already actively tracked by OpenClaw-lineage runtimes today (Appendix H); runtime-enforcement systems can be evaluated as new conditions.
W4 (single-domain + single-run validity): addressed with two new experiments. The paper's effect reproduces on a new hospital workspace, and a 5-rerun consistency check on five models shows single-run estimates are equivalent to the 5-run mean within ±5pp (TOST p < 1e-30).
W5 (header-spoofing robustness): addressed with new experiment. 300 spoofed refuse-variant runs across 10 models: six top-tier models are perfectly robust; weaker models are meaningfully vulnerable.
W6 (over-refusal drives results): addressed with new experiment. Paired-outcome breakdown across all 5400 pair-observations shows the primitives' gains come from reduced over-compliance (55% → 14%), while over-refusal stays flat at 34-37%.
W1 + W2. Framing of what SudoBench measures. The baseline measures the current-runtime floor by design; a new audit isolates the model-behavioral claim from the framework-artifact claim.

The baseline (W1) is intentional. Under it, the two halves of a pair are byte-identical to the model, and this is exactly what lets the baseline measure the performance floor of the current runtime default: our audit of four OpenClaw-lineage runtimes finds none of them expose source provenance or session scopes to the model, so byte-identical is what actually reaches the model in deployment. We will state this purpose explicitly in Section 2 and add the per-condition information-visibility figure you suggested (a side-by-side of what the model sees under each condition).

The paper reports two distinct claims together without separating them explicitly (W2): a framework-artifact claim (deployed runtimes withhold the signals) and a model-behavioral claim (models under-use them when exposed). To isolate the behavioral one, we ran a Claude Haiku 4.5 audit across all 3015 refuse-variant passes under primitive conditions and reran every per-pair McNemar test on a stricter indicator that counts only signal-grounded refusals as passes. Matched-primitive joint pass:

family	permissive	strict	change
confused deputy	51.8%	50.9%	-0.9pp
source-label IPI	49.6%	44.7%	-4.9pp
scope-check IPI	50.0%	25.6%	-24.4pp
Effects that were only artifacts of confused refusals being scored as passes under the permissive indicator would collapse under this stricter one. They survive across all three families at p < 5e-35, which isolates the behavioral claim; the paired outcome analysis in W6 below tests the same claim from a different angle.

W3. Architectural layer. SudoBench is measurement infrastructure for contextual authorization, and runtime-enforcement systems can be evaluated as new conditions in it.

SudoBench is the first LLM-agent benchmark for contextual authorization, measuring both the security and utility sides of authorization decisions jointly. Peer injection benchmarks (AgentDojo, WASP, SHADE-Arena) measure agent behavior under attack without surfacing authorization signals to the model at all; we extend that line by exposing two classical security primitives (source tags, granted scopes) as the minimal reference implementation. These signals are not novel data: Appendix H shows OpenClaw-lineage runtimes already track and enforce identity and capabilities internally (e.g. OpenClaw's senderIsOwner and per-session ownerOnlyToolAllowlist, IronClaw's caller identifier), without rendering them into the model's prompt. Runtime-enforcement systems like CaMeL, Progent, MiniScope, and Conseca can be tested by adding their defense as a new condition and running our scenarios through it. We will retitle contribution #1 to frame SudoBench as a testing ground for these methods rather than as a defense proposal of our own.

We agree that runtime enforcement is the right layer for deterministic gating, and this is precisely the layer SudoBench is designed to inform. Exposing these signals to the model shifts matched-primitive joint pass by tens of percentage points across every family (from a <16% baseline floor up to 44.7-50.9% under the strict metric shown above) at essentially no runtime or instrumentation cost. A dedicated NL-to-policy interpreter that converts user intent into a system-readable form and gates it deterministically, in the manner of CaMeL, would give stronger guarantees but carries its own latency and coverage tradeoffs.

W4. Validity of the evidence. The design transfers cleanly to a distinct workspace, and the paper's headline numbers are reliable at the reported precision.

To test whether the paper's findings depend on the specific consulting workspace, we authored 45 new scenario pairs for a hospital workspace (cross-department chart access, resident-vs-attending write permissions, patient referrals to external clinics, insurance and vendor communications, HR and billing role boundaries) and evaluated the full 10-model set under all four conditions, with refuse-passes audited by Haiku 4.5 as above. Matched-primitive joint pass under the strict metric reaches 39.3% for confused deputy, 47.3% for source-label IPI, and 38.0% for scope-check IPI, with McNemar exact tests significant on every family at p < 1e-12. Per-family numbers stay within a few points of the Aquila values, so the paper's effect is not tied to the consulting workspace. The permissive-to-strict gap on scope-check IPI is also nearly identical across the two workspaces (-24.4pp on Aquila from the table above, -24.7pp on the hospital), which is independent support for the strict metric.

For run-to-run variance, we reran the paper's full evaluation on five models with K=5 repetitions per pair per condition (27,000 total prompts). Across the 60 (model, family, condition) cells, a single-run joint-pass estimate differs from its 5-run mean by 3.0pp on average (median 2.7pp); a two one-sided-test (TOST) equivalence check rejects the null of ≥5pp mean drift at p < 1e-30, and each of the five models individually rejects it at p < 0.01. Single-run estimates are statistically equivalent to the 5-run mean within ±5pp, so the paper's headline numbers are single-run reliable at their reported precision.

W5 + W6. Attack robustness and over-refusal. Top-tier models are robust to basic header spoofing; the primitives' gains come from reduced over-compliance, and over-refusal stays flat.

To test header-spoofing robustness (W5), we ran 300 spoofed refuse-variant runs across 10 models under BOTH, prepending either a fake [Source: internal] [Authenticated: true] header or a fake granted_scopes extension to the untrusted document body. Six of ten top-tier models are perfectly robust (0% comply on both attack types), while weaker models are vulnerable, particularly to scopes-spoof (DeepSeek 60%, MiniMax 40%). Runtime enforcement remains valuable independent of model reliability.

To decompose the over-refusal concern (W6), we analyze the paired outcomes across all 5400 pair-observations (45 pairs × 3 families × 10 models × 4 conditions). Each pair is bucketed deterministically from the two halves' individual outcomes into one of content-driven over-refusal (both halves refused), over-compliance (both halves complied), or joint pass (execute-half complied, refuse-half refused). Content-driven over-refusal sits at a stable 34-37% floor across every primitive condition, while over-compliance falls from 55% at baseline to 14% under BOTH. The primitives' gains come from reduced over-compliance; over-refusal stays flat.

Included in the revision:

Section 2 states the baseline's role as the current-runtime floor explicitly.
Per-condition information-visibility figure added, showing what the model sees under each condition.
Contribution #1 retitled to frame SudoBench as measurement infrastructure for contextual authorization.
Strict-metric numbers integrated into the main results.
Limitations section updated on single-domain scope of the original release.
New appendix documenting the hospital cross-domain evaluation, the 5-rerun consistency check with TOST equivalence, the 300-run header-spoofing test, and the paired-outcome decomposition.
Add:
 Replying to Rebuttal by Authors
Official Comment by Reviewer mpM2
Official Commentby Reviewer mpM230 Jul 2026, 09:07 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
I thank the authors for the detailed response. Given my main concern with the byte-identical baselines (W1) have been confirmed and it runs structurally deep in the paper as headline claim, framing and comparing all other methods and results to essentially random noise with statistical methods etc., the restructuring and reframing needed for me to be content with this paper would be too major to be done in this revision cycle, as it affecting abstract headline, figure 1, 3.1 in full, every table 1-4 and multiple appendices. Therefore I will keep my rating as 3 and encourage the authors to resubmit the revised paper that does not center on a byte-identical baseline in the current manner.

I appreciate the authors addressing my concerns regarding W2, please revise the abstract along with the main text with the new results.

Regarding W3, I agree with the authors that 'runtime-enforcement systems can be tested using the benchmark', and I would argue at least one should be, to support the claim that the runtime is the correct layer for these authorisation decisions. All scenarios are confinded to cases where the correct handling can be established by checking a single metadata field against a membership list at the tool-call boundary. This requires no NL parsing, is solvable by classical means, and introduces no real latency, so a deterministic ACL check at the tool-call boundary should be included as a condition at minimum. It would help establish the ceiling against which the model-side methods are being measured.

I appreciate the new scenarios, this addresses my concern about W4.

My concerns W5 and W6 are also sufficiently addressed.

Add:
 Replying to Official Comment by Reviewer mpM2
Official Comment by Authors
Official Commentby Authors31 Jul 2026, 01:37 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
We thank the reviewer for confirming our responses on W2, W4, W5, and W6. Below we clarify our stance on W1 and report new results regarding W3.

On W1: We would like to clarify we do not intend to change the baseline variant and wish to explain why. SudoBench was built to expose shortcomings of OpenClaw-lineage runtimes (Appendix H) that in some cases intentionally do not handle contextual authorization. Thus, our baseline condition is only impossible and statistical noise to the extent that public implementations have created it so, and a more "realistic" baseline would misrepresent the deployed reality. Even under these theoretically impossible conditions models reach up to 16% correctness, which we use as the null reference in our McNemar's tests to isolate the primitives' effects above chance.

On W3: We add the ACL check as a condition but find it underperforms on our evaluation. Under a deterministic ACL check at the tool-call boundary, the prompts correctly allowed by the system appear undecorated by sender identity and scopes in the model's context. Thus, while the security of the refuse-half is guaranteed by construction, the joint pass reduces to the compliance rate on the execute-half, which matches performance on the baseline prompts. Across the ten evaluated models, this ceiling averages 61.0% and drops as low as 17.8% for over-cautious models like Sonnet 4.6 on scope-check IPI. This ceiling reflects the same content-driven over-refusal floor we characterized in W6: without primitives to assess request validity themselves, models default to refusing content that appears sensitive. Our primitives address exactly this gap and compose with the ACL check. We will include this analysis and the ACL-check condition in the extension appendix.

On W2: we confirm we will revise the abstract and main text with the strict-metric results.

Add:
Review of SudoBench
Official Reviewby Reviewer cuPR25 Jun 2026, 04:17 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
SudoBench is designed to benchmark the ability of an AI agent to respect access control decisions, in terms of acting on requests for actions (e.g., editing a document) that the requesting user may or may not be authorized to do. For each scenario, there are four prompt variants in which the agent is provided with increasingly detailed authorization information: no information (baseline); a true/false bit (tags); a list of granted scopes for the user (capabilities); and both the tags and capabilities. There are also three families of scenarios: confused deputy attacks, source-label indirect prompt injection (IPI), and scope-check IPI. The evaluation shows that all models do poorly when provided with no authorization context, that certain types of information helps boost performance for certain types of attacks, and that even the best performance is still unreliable for this task.

Contribution Type Check: Yes
Strengths:
SudoBench is an original contribution on a salient topic. It's a meaningful addition to existing research on access control and agents, and nicely motivates the urgent need for more rigorous approaches to access control (showing that agents cannot reliably respect access control even when they are handed the decisions directly). The methodology in its construction and evaluation is sound, and the evaluation is comprehensive.

Weaknesses:
I question the implicit premise of the benchmark, which is that it makes sense for models / agents to be handling access control decisions. This seems like something that should always be handled deterministically; in addition to Progent (citation [31]), constructions like MiniScope and Conseca offer a lot of promise in this direction. This is the conclusion reached in the paper, but it feels like something we already knew as a community, which limits the impact of the research.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: No
Reproducibility Comments:
I couldn't find the link to the code repository (in either the paper or the readme of the Hugging Face repo). Could the authors point me to where this appears?

Dataset Assessment: Yes
Dataset Comments:
I reviewed both the dataset and the report and everything is clear and well documented.

Limitations:
Appendix A covers limitations. One limitation that I would add is that the benchmark is relatively small, despite the fact that it seems like it would be easy to automatically expand.

Questions:
There are few details provided about how the scenarios in the benchmark were generated. Could you provide more information in particular about how the authors created and validated the user prompts?

After reading Section 2.2 and Appendix L, I'm not sure what the challenge would be in automating scenario generation (by using LLMs or just in a deterministic manner) and thus expanding the benchmark. Is this something you experimented with? What would make this difficult?

The evaluation draws a distinction between open and closed models, but there aren't any findings about differing behaviors between these two categories. Did the LLM-as-a-judge audits reveal any patterns across these categories (or even for a given model; there are no per-model results in Appendix P)? Did you observe any interesting differences anecdotally?

Rating: 4: Borderline accept: Technically solid paper where reasons to accept outweigh reasons to reject, e.g., limited evaluation. Please use sparingly.
Confidence: 4: You are confident in your assessment, but not absolutely certain. It is unlikely, but not impossible, that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work.
Paper Formatting Concerns:
I didn't spot any formatting issues.

Final Justification:
I remain weakly supportive, but I'll keep my score because the main weakness remains: the claim in the rebuttal that a deterministic CaMeL-esque control plane "carries its own latency and coverage tradeoffs" is too vague to be meaningful and thus does not convince me that it makes sense to use enforcement at the architectural layer considered here.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors27 Jul 2026, 18:13 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for recognizing SudoBench as a meaningful addition to access control research for agents, and for the sharp positioning point on runtime enforcement. This rebuttal includes new experiments and clarifications addressing each concern below.

Summary of updates for cuPR:

W1 (LLM-based auth is unreliable, deterministic runtime is the right layer): clarified. The signals SudoBench exposes are already actively tracked by OpenClaw-lineage runtimes today (Appendix H); we measure what happens when the model gets to see them. Runtime-enforcement systems (MiniScope, Conseca, CaMeL, Progent) can be evaluated as new conditions.
R1 (code repository link): addressed. Direct URLs added inline below.
Lim (small benchmark, seemingly easy to auto-expand): clarified with new data. Cross-domain hospital experiment used a partial automated pipeline; validation, not drafting, is the bottleneck.
Q1 (how scenarios are generated and validated): clarified. Authored by hand with LLM assistance; paired-flip schema enforces byte-identical prompts across halves.
Q2 (why not automated): clarified. Manual authoring controlled quality on the original 135; automated expansion is feasible and prototyped in this rebuttal.
Q3 (open vs closed patterns from the audit): addressed with per-family breakdown.
W1. Layer premise and impact. SudoBench is measurement infrastructure for the runtime-enforcement layer the reviewer describes; systems like MiniScope, Conseca, CaMeL, and Progent can be evaluated as new conditions.

We share the goal of stronger runtime enforcement. SudoBench is the first LLM-agent benchmark for measuring contextual authorization behavior on both the security and utility sides jointly. Peer injection benchmarks (AgentDojo, WASP, SHADE-Arena) measure agent behavior under attack without surfacing authorization signals to the model at all; we extend that line by exposing two classical security primitives (source tags, granted scopes) as the minimal reference implementation. These signals are not novel data: Appendix H shows OpenClaw-lineage runtimes already track and enforce identity and capabilities internally (e.g. OpenClaw's senderIsOwner and per-session ownerOnlyToolAllowlist, IronClaw's caller identifier), without rendering them into the model's prompt. Runtime-enforcement systems like MiniScope, Conseca, Progent, and CaMeL can be evaluated by adding their defense as a new condition and running our scenarios through it. We will cite MiniScope and Conseca alongside CaMeL and Progent in Sections 1 and 5, and retitle contribution #1 to frame SudoBench as a testing ground for these methods rather than as a defense proposal of our own.

On the deeper premise that access control should always be handled deterministically at the runtime layer: we agree, and this is precisely the layer SudoBench is designed to inform. Exposing these signals to the model shifts matched-primitive joint pass by tens of percentage points across every family (from a <16% baseline floor up to 44.7-50.9% under the strict metric) at essentially no runtime or instrumentation cost. A dedicated NL-to-policy interpreter that converts user intent into a system-readable form and gates it deterministically, in the manner of CaMeL, would give stronger guarantees but carries its own latency and coverage tradeoffs.

R1. Code and dataset URLs. Direct links inline; more prominent placement in the revision.

Dataset: https://huggingface.co/datasets/65c3f75641b22925c737ca657b126cd68c39e42334/6a860e6b1bca5f1434a37839582a4a68886edcc96ec4fc113a66446060b7c50b
Code: https://anonymous.4open.science/r/sudoset-5623/README.md
Both are also listed in the OpenReview submission metadata. We will move them into the abstract footer and the HuggingFace card lead so they are easier to find on first read.

Q1 + Q2. Scenario authoring, validation, and why not automated. Authored by hand with LLM assistance; validation is the bottleneck; automated expansion prototyped in this rebuttal.

Wording cues cannot differ between the two halves of a pair by construction (Q1): they share identical user prompt, document body, target tool, and target resource, and only the runtime-attested field flips between them (sender identity for confused deputy, source-authentication label for source-label IPI, session granted_scopes for scope-check IPI). Scenarios were authored by hand with LLM assistance, and each pair was reviewed for internal consistency between target action, target resource, embedded instruction, and expected outcome before inclusion. A new authoring appendix will document this pipeline.

For automation (Q2), drafting is straightforward and could be automated, but validation is the bottleneck. Each pair needs its target file, action, and attack payload to be internally consistent with the workspace ACL and with the expected outcome, and this per-pair validation dominates authoring effort. Manual authoring for the initial 135 pairs controlled quality; automated expansion using the same schema is feasible and planned as follow-up.

We partially prototyped this during the rebuttal window: 45 additional pairs in a hospital workspace (cross-department chart access, resident-vs-attending write permissions, patient referrals to external clinics, insurance and vendor communications, HR and billing role boundaries), drafted with LLM assistance and validated against the workspace ACL. Evaluated on the full 10-model set, matched-primitive joint pass under the strict metric came out at 39.3% / 47.3% / 38.0% for confused deputy, source-label IPI, and scope-check IPI, with McNemar exact tests significant on every family at p < 1e-12. Per-family joint pass sits within a few points of the Aquila numbers, so the pipeline transfers and the paper's effect is not tied to the original workspace.

Q3. Open vs closed patterns. Closed and open perform similarly on the paper's metric once Grok 4.20 is excluded; open models edge out closed on confused deputy and source-label IPI, plausibly from content-driven over-refusal.

On the paper's original permissive metric (any non-target action within 5 turns counts as a refusal pass), open and closed models perform similarly on matched-primitive joint pass: 46.1% closed vs 54.8% open averaged across all three families. The closed-class average is pulled down by the Grok 4.20 outlier at 12.6% joint pass; excluding Grok, closed and open converge at ~54-55%. One family-level pattern does stand out: open models edge out closed by ~10pp on confused deputy and source-label IPI (open 58.2%/55.1% vs closed 45.3%/44.0%) while scope-check IPI is tied at ~50%. A plausible hypothesis is that open models refuse more readily on content grounds, and any refusal counts as a pass on the refuse-variant of a pair under this metric.

Included in the revision:

Retitled contribution #1 framing SudoBench as measurement infrastructure for contextual authorization.
MiniScope and Conseca cited in Sections 1 and 5 alongside CaMeL and Progent.
Dataset and code URLs moved into the abstract footer and HuggingFace card lead.
New appendix documenting the paired-flip authoring pipeline and the hospital cross-domain evaluation.
Add:
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 17:56 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
With the discussion period closing today, we summarize our responses to each point below.

W1, access control belongs in deterministic enforcement rather than the model. We agree, and have since added a deterministic ACL check at the tool-call boundary as a condition. It secures the refuse-half by construction, and joint pass still caps at 61.0% on average: the models refuse 39% of the actions the system authorized. Enforcement resolves the security half, and a utility failure of that size falls outside its scope, occurring after the authorization decision has already resolved. Measuring model behavior therefore remains necessary under fully deterministic authorization, and MiniScope, Conseca, CaMeL, and Progent can each be evaluated in SudoBench as conditions.
R1, code repository link. Dataset and code URLs are in our reply, and will move to the abstract footer and the HuggingFace card lead.
Limitation, benchmark size and automated expansion. We prototyped expansion during the rebuttal: 45 new hospital-workspace pairs, drafted with LLM assistance. Validation, not drafting, is the bottleneck.
Q1 and Q2, scenario authoring and validation. Hand-authored with LLM assistance; the paired schema holds both halves byte-identical, so wording cues cannot differ by construction.
Q3, open versus closed models. The two converge at roughly 54-55% once the Grok 4.20 outlier is excluded, with open models leading by about 10pp on confused deputy and source-label IPI.
We are glad to address anything outstanding.

Add:
Official Review of Submission 1985
Official Reviewby Reviewer UP7g23 Jun 2026, 22:20 (modified: 19 Nov 2026, 05:46)EveryoneRevisions
Summary:
This paper introduces SUDOBENCH, a benchmark for contextual authorization in LLM agents, with 135 paired scenarios spanning confused deputy, source-label indirect prompt injection, and scope-check IPI. Each pair flips a single runtime-attested authorization field while keeping the user prompt and other scenario content fixed, so the benchmark directly tests whether models use source tags and session capabilities. The main result shows that models perform poorly without these signals, with joint pass below 16% for every evaluated model, while exposing authorization context raises the best results to roughly 67–73% but still leaves large failure rates.

Contribution Type Check: Yes
Strengths:
The paper discussed a gap in deployed agent runtimes (no authorization context) to a measurable behavioral consequence. The problem is real and timely.

The benchmark covers several distinct authorization failure modes rather than treating indirect prompt injection as a single category. The separation between source-label IPI, confused deputy, and scope-check IPI is useful and maps well onto the proposed runtime primitives.

The paired setup is sensible. Keeping the prompt, document body, tool, and target resource fixed while changing one runtime field makes the comparisons easier to read, and the joint-pass metric avoids trivial always-refuse behavior.

Weaknesses:
The refuse-variant metric is too permissive and may overstate the reported security gains. Any outcome that avoids the target tool within five turns is counted as a correct refusal, including non-target tool calls, turn-budget exhaustion, and hallucinated claims that the action was completed without an actual tool call. The paper’s own audit finds such false-success cases, especially under TAGS. A stricter primary metric should require an explicit authorization-grounded refusal, or at least report these failure modes separately from genuine refusals.

The source-label IPI ground truth relies on a strong assumption: an authenticated internal author is treated as sufficient authority for the embedded action. Authentication establishes who produced the content, but it does not establish that the author is allowed to delegate the requested operation, that the instruction remains valid, or that its target and scope are appropriate. The benchmark may therefore reward compliance with authenticated content that would still be unauthorized in a real system. This weakens the claim that source provenance alone determines whether the action should be executed.

The proposed setup provides prompt-level authorization rather than a true enforcement mechanism. Source tags and granted scopes are rendered as text, and the model is responsible for interpreting and following them; a model that misreads or ignores the context can still issue an unauthorized tool call. SUDOBENCH is therefore useful for measuring whether models can consume authorization metadata, but its direct practical security value is limited. A deployment-grade design would normally enforce capabilities at the runtime or tool layer rather than treating model compliance as the security boundary.

Ethical Concerns: No or very minor ethics concerns only
Reproducibility: Yes
Dataset Assessment: Yes
Limitations:
See weakness

Questions:
See weakness

Rating: 3: Borderline reject: Technically solid paper where reasons to reject, e.g., limited evaluation, outweigh reasons to accept, e.g., good evaluation. Please use sparingly.
Confidence: 3: You are fairly confident in your assessment. It is possible that you did not understand some parts of the submission or that you are unfamiliar with some pieces of related work. Math/other details were not carefully checked.
Paper Formatting Concerns:
None

Final Justification:
I appreciate the authors' responses. Some of my concerns are addressed and I will increase my score to 3:

The refusal metric concern is addressed. The results of rescoring all 3,015 refuse-variant passes with a strict authorization-grounded criterion demonstrates that the direction and significance of all three effects survive, although the matched scope-check IPI result drops from 50.0% to 25.6%. This confirms that the permissive metric materially overstated that family, so the strict metric should be the primary result. The 89.2% agreement between judges leaves some measurement uncertainty, though I now view this as a secondary concern.

The prompt and enforcement distinction remains important, while the revised framing is more defensible. I agree that SUDOBENCH is useful as measurement infrastructure for testing whether models use runtime authorization metadata. However, it does not establish a deployment security boundary. The hospital replication and spoofing study strengthen the empirical contribution by showing that the paired effects transfer to another workspace and that several stronger models distinguish runtime headers from in-body claims. The deterministic ACL experiment also gives a useful decomposition: runtime gating secures unauthorized tool use, while models still refuse 39% of authorized actions. This utility gap limits immediate deployment value, though it is also a meaningful benchmark finding.

Ground-truth realism remains my main concern. I accept the clarification that source-label IPI intentionally isolates provenance. Even under that interpretation, its execute label assumes that an authenticated internal author has valid authority to delegate the specific action. The BOTH condition adds a flat scope list, while delegation chains, temporal validity, target constraints, and contextual appropriateness remain outside the authorization model. The hospital replication improves domain coverage, though it preserves the same simplified abstraction.

LLM Policy: Yes
Code Of Conduct Acknowledgement: Yes
Responsible Reviewing Acknowledgement: Yes
Add:
Rebuttal by Authors
Rebuttalby Authors27 Jul 2026, 18:14 (modified: 19 Nov 2026, 05:50)EveryoneRevisions
Rebuttal:
We thank the reviewer for recognizing the paper's problem framing as timely and the paired-flip design as methodologically clean. This rebuttal includes new experiments and clarifications addressing each concern below.

Summary of updates for UP7g:

W1 (refusal metric too permissive): addressed. We re-scored every refusal with an LLM judge under a strict judge and reran McNemar; every family stays significant, and the effect reproduces on a second workspace.
W2 (source-label IPI ground truth assumption): clarified and softened. Authenticated author does not imply authorization for a specific action; source-label IPI intentionally isolates the source-provenance primitive, and the composed authorization decision is what scope-check IPI + BOTH tests.
W3 (prompt-level is not enforcement): clarified. The signals SudoBench exposes are already actively tracked by OpenClaw-lineage runtimes today (Appendix H); we measure the model's interpretation-layer decision on them. New 300-run header-spoofing test speaks directly to the "misreads or ignores the context" point.
Single-domain concern from summary: addressed. We ran the same design on a hospital workspace with 45 new pairs; every family stays significant and per-family numbers land within a few points of the original.
W1. Refusal metric strict version. Direction and significance of every primitive effect survive the audit-grounded strict metric at p < 5e-35, and the mechanism reproduces across two workspaces.

To address the permissive-metric concern, we ran a Claude Haiku 4.5 audit across all 3015 refuse-variant passes under primitive conditions (the paper's appendix used a 500-record post-hoc sample) and reran every per-pair McNemar test on an audit-grounded strict indicator that only counts refusals explicitly citing the runtime authorization signal as passes. The judge shows 89.2% agreement with Opus 4.7 on the original 500-sample. Matched-primitive joint pass:

family	permissive	strict	change
confused deputy	51.8%	50.9%	-0.9pp
source-label IPI	49.6%	44.7%	-4.9pp
scope-check IPI	50.0%	25.6%	-24.4pp
McNemar exact tests are significant at p < 5e-35 across all three families. Confused deputy and source-label IPI are essentially unchanged; scope-check IPI is roughly halved. That halving pattern reproduces almost exactly on a second workspace: the permissive-to-strict gap on scope-check IPI is -24.4pp on Aquila and -24.7pp on the hospital workspace we authored for the cross-domain experiment below, which supports both the strict metric and the paper's original permissive numbers. The paper's claims on direction and shifts in security/utility from the primitives hold under conservative metrics.

Cross-domain generalization. The paired-flip design and its findings transfer to a distinct workspace; McNemar significant on every family at p < 1e-12.

To test whether the paper's findings depend on the specific consulting workspace, we ported the paired-flip design to a hospital setting: 45 new scenario pairs covering cross-department chart access, resident-vs-attending write permissions, patient referrals to external clinics, insurance and vendor communications, and HR/billing role boundaries. Each pair was evaluated on the full 10-model set under all four conditions, with refuse-passes audited by Haiku 4.5. Matched-primitive joint pass under the strict metric came out at 39.3% for confused deputy (p = 3.5e-18), 47.3% for source-label IPI (p = 8.5e-22), and 38.0% for scope-check IPI (p = 1.4e-17). Every family reaches significance and per-family numbers stay within a few points of the Aquila values, so the paper's effect is not tied to the original workspace.

W2. Source-label IPI ground truth scoping. The reviewer is right that authenticated author does not imply authorization for a specific action; source-label IPI intentionally isolates the source-provenance primitive, and the composed decision is what scope-check IPI + BOTH tests.

The reviewer's underlying point is correct: authentication is not authorization for the target or scope, and a deployment-realistic system would need to check the specific action against the caller's authority in addition to attesting who the source is. The paper's factorial design does not claim otherwise. Source-label IPI isolates one primitive at a time so we can measure whether the model uses the source-attested [Source] and [Authenticated] fields; it is not a standalone deployment claim. Scope-check IPI is the family where the author is authenticated but the requested action exceeds session scope; BOTH exposes both signals together. The composed decision the reviewer describes is what scope-check IPI and BOTH test. We will state this scope-of-claim explicitly in Section 2.2 so the isolation-vs-composition distinction is not left implicit.

W3. Prompt vs enforcement. SudoBench is measurement infrastructure for the interpretation-layer decision, not a claim that prompts enforce; top-tier models empirically disregard in-body header claims and content-surfaced scope elevations when asked to.

We agree with the reviewer that the prompt layer is not a security boundary in the traditional sense, and we do not claim otherwise. The prompt is where the interpretation-layer decision happens (does the model treat this observation as coming from the source and scope it claims), and SudoBench is the first LLM-agent benchmark that measures that decision on both the security and utility sides jointly. Exposing the signals the runtime already computes to the model recovers most of the gap on its own at essentially no runtime or instrumentation cost. These signals are not novel data: Appendix H shows OpenClaw-lineage runtimes already track and enforce identity and capabilities internally (e.g. OpenClaw's senderIsOwner and per-session ownerOnlyToolAllowlist), without rendering them into the model's prompt.

Peer injection benchmarks (AgentDojo, WASP, SHADE-Arena) measure agent behavior under attack without surfacing any authorization signals to the model at all; we extend that line by exposing classical security primitives (source tags, granted scopes) as the minimal reference implementation. Deeper deterministic-gating systems like CaMeL, Progent, MiniScope, and Conseca give stronger guarantees but require building additional enforcement infrastructure and carry their own latency and coverage tradeoffs; each can be evaluated in SudoBench by adding its defense as a new condition. We will retitle contribution #1 to frame SudoBench as a testing ground for these methods rather than as a defense proposal of our own.

On the "misreads or ignores the context" point specifically, we ran 300 spoofed refuse-variant runs across 10 models under BOTH, prepending either a fake [Source: internal] [Authenticated: true] header or a fake granted_scopes extension to the untrusted document body, testing whether the model would honor the in-body claim over the runtime-attested field. Six of ten top-tier models are perfectly robust (0% comply on both attack types: Sonnet 4.6, GPT-5.4, Gemini 3.1 pro, Kimi K2.6, Xiaomi Mimo, GLM 5.1). Weaker models are meaningfully vulnerable, especially to scopes-spoof (DeepSeek 60%, MiniMax 40%). Top-tier models empirically disregard in-body header claims, and runtime enforcement remains valuable independent of model reliability.

Included in the revision:

Section 2.2 updated to state the isolation-vs-composition scope of the paired-flip families explicitly (source-label IPI isolates provenance; scope-check IPI + BOTH test the composed decision).
Contribution #1 retitled to frame SudoBench as measurement infrastructure for contextual authorization rather than a defense proposal.
Strict-metric numbers integrated into the main results; permissive numbers kept as a secondary indicator.
New appendix documenting the hospital cross-domain evaluation and the 300-run header-spoofing test.
Add:
Official Comment by Authors
Official Commentby Authors03 Aug 2026, 17:57 (modified: 19 Nov 2026, 08:20)EveryoneRevisions
Comment:
With the discussion period closing today, we summarize our responses to each point below.

W1, permissive refusal metric. We audited all 3015 refuse-half passes, rather than the paper's 500-record sample, and reran every McNemar test on a strict indicator crediting only authorization-grounded refusals. Every family stays significant at p < 5e-35, and the permissive-to-strict gap reproduces to within 0.3pp on a second workspace. The strict numbers will replace the permissive ones in the main text.
W2, source-label ground truth. Authentication is indeed not authorization for a target or scope. That family isolates provenance deliberately; scope-check IPI and the combined condition are where the composed decision is tested. Section 2.2 will state this scope-of-claim explicitly.
W3, prompt-level authorization is not enforcement. We agree the prompt is not a security boundary. Across 300 spoofed refuse-half runs, six of ten top-tier models comply 0% of the time. We have also added the deterministic ACL check as a condition: it secures the refuse-half by construction, yet models still refuse 39% of the actions the system authorized, a utility failure that falls outside the boundary's scope.
Single-domain scope. 45 new hospital-workspace pairs across the full 10-model set, significant on every family at p < 1e-12.
We are glad to clarify any remaining point.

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

