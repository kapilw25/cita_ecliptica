# MassSpecGym in the Wild: Uncovering and Correcting Evaluation Pitfalls in AI-Driven Molecule Discovery

- Page: https://openreview.net/forum?id=Q7875xoAZP
- Venue: Submitted to NeurIPS 2026 Evaluations and Datasets Track
- Paper licence: CC BY 4.0
- Reviews: CC BY 4.0, OpenReview

**authors:** Hongxuan Liu, Roman Bushuiev, Ivy Lightheart, Mrunali Manjrekar, Anton Bushuiev, Magdalena Lederbauer, Filip Jozefov, Yinkai Wang, Soha Hassoun, Josef Sivic, James Taylor, Runzhong Wang, David Healey, Tomas Pluskal, Connor W. Coley

**abstract:** Reliable in silico benchmarking is critical for developing machine learning models for tandem mass spectrometry (MS/MS) based metabolite identification. Subtle issues in experimental design and model evaluation procedures can degrade the trustworthiness of such benchmarks and lead to erroneous conclusions. We conduct a thorough review of model evaluation issues in the recent MS/MS machine learning literature, using the standard MassSpecGym benchmark suite as a case study to illustrate the impact of these issues. We find evaluation issues in at least 17 of 26 papers reporting MassSpecGym benchmark results in the first year of its adoption. We isolate three classes of failures: (i) data leakage, (ii) shortcut learning, and (iii) implementation bugs and metric divergence. Through extensive experimentation and code replication, we quantify the impact of these issues and show how they corrupt the evaluation standards MassSpecGym was designed to enforce. We distill our findings into recommendations generalizable to MS/MS challenges, benchmarks, and custom evaluation setups. We also release MassSpecGym v1.5, an implementation of our recommendations in the MassSpecGym benchmarking suite which addresses the failure modes identified in this audit.

**review mode:** Single-blind (allowed ONLY for dataset-centered submissions)

**code URL:** https://anonymous.4open.science/r/MassSpecGym-40AD

**primary area:** ai_4_physical_sciences, ai_4_health

**contribution type:** reproducibility_auditing_and_stress_testing_of_evaluations

**croissant file:** /attachment/ad5ad03c4a574de6d2a94930ffeaa27626f6be0b.json

**dataset URL:** https://huggingface.co/datasets/roman-bushuiev/MassSpecGym

## Decision, by Program Chairs, Sep 24 2026

**title:** Paper Decision

**decision:** Reject

**metareview:** Rigorous evaluation data are critical to progress in machine learning and AI. This paper presents a systematic audit of the MassSpecGym system, identifies several recurring issues in the benchmark and related literature, and proposes a revised release, MassSpecGym v1.5. However, after rebuttal, there are still the substantive concerns, thus, I recommend a borderline-reject.

**final justification:** see above

## Meta Review, by Area Chair qXhY, Jul 20 2026

**metareview:** Rigorous evaluation data are critical to progress in machine learning and AI. This paper presents a systematic audit of the MassSpecGym system, identifies several recurring issues in the benchmark and related literature, and proposes a revised release, MassSpecGym v1.5. However, after rebuttal, there are still the substantive concerns, thus, I recommend a borderline-reject.

**final justification:** see above

### Official Comment, by Authors, Aug 04 2026

**comment:** We sincerely thank the Area Chair for overseeing the discussion and all reviewers for their assessments.

## 1. Audit transparency, evidence, and severity

In response to Reviewers SAKT and X52M, we released the audit table for all 34 surveyed papers, 26 of which report MassSpecGym results. It records the affected component, issue category, evidence and provenance, code availability, and severity. We distinguish findings confirmed through released implementations or faithful reproductions from those supported by papers, model cards, configurations, or other public documentation. For every affected method quantitatively analyzed or corrected, including all affected leaderboard entries, we contacted the relevant authors; all but one group responded.

The revision will make the audit protocol, criteria, evidence provenance, and outreach explicit. It will clarify that 17/26 counts papers containing at least one issue; it is not severity-weighted and does not imply equal impact. Each case study will be labeled as (i) directly reproduced/confirmed or (ii) a controlled illustrative/adversarial experiment. We also reorganized findings by whether they show a vulnerability in principle, affect a published result, or change method ordering after correction.

## 2. Metric-divergence claim

Reviewer X52M correctly noted that Table 8 shows changes in values assigned to identical predictions, but not a direct pairwise rank reversal. We therefore withdraw the stronger wording and will replace it with:

“Implementation-level choices in Tanimoto and MCES computation can materially alter the metric values assigned to identical model predictions. Consequently, cross-paper comparisons may be unreliable when different implementations are used. Although differences of this magnitude may affect apparent rankings across submissions, the present experiment demonstrates metric-value sensitivity rather than a direct pairwise rank reversal.”

We will make the same distinction in the discussion and caption, noting that InChIKey-14 versus full-InChIKey has a relatively moderate effect for the examined DiffMS predictions, whereas fingerprint and MCES configurations produce substantial differences. Pinned metrics are therefore justified by the supported conclusion that results are not reliably comparable without a common implementation.

## 3. Pretraining-contamination analysis

We clarified that the 2.5M-corpus result concerns removing close structural analogues after exact matches are excluded, not evidence that smaller corpora are intrinsically more leakage-sensitive. Because corpus size, source composition, and analogue concentration are confounded, we will separate exact-match from close-neighbor exposure, remove claims of a purely scale-dependent effect, and present the Tanimoto threshold as an empirical operating point rather than a universal boundary. Threshold and similarity-measure selection remain open questions.

## 4. v1.5 infrastructure and PubChem bias

In response to Reviewer 45BU, we evaluated the LLM-augmented workflow on implementations available through released code or faithful reproduction. It detected the relevant issue in all 15 evaluable cases. We will report its limitations: the sample is small, covers only represented failure modes, and may miss issues not exposed in code or documentation.

For PubChem ranking bias, we clarified that v1.5 does not eliminate the distribution shift. It adds spectrum-blind baselines and recommends masked-spectrum controls, so methods are compared against an explicit shortcut-learning floor rather than only random ranking. We will also discuss matched or generative decoys and the need for more balanced reference data. Reviewer 45BU stated that all concerns were resolved and maintained the high assessment.

Beyond these concerns, we respectfully ask the Area Chair to consider the contribution’s broader significance. The paper systematically audits an evolving benchmark ecosystem; demonstrates leakage through pretraining data, simulators, and formula annotators; identifies severe spectrum-independent retrieval shortcuts; traces a propagated bug to a concrete code-level mechanism; and converts these findings into an operational benchmark revision.

MassSpecGym v1.5 provides canonicalized candidates, safer pretraining resources and auxiliary models, corrected and pinned evaluation, updated reference results, spectrum-blind controls, and an automated-plus-human review workflow. This combination of diagnosis, causal evidence, corrected resources, and durable infrastructure is strongly aligned with the Evaluations and Datasets Track and has value beyond MassSpecGym.

We thank the Area Chair and reviewers again. We believe the discussion has resolved factual ambiguities, narrowed claims appropriately, and strengthened the manuscript. We respectfully hope that these responses and the paper’s contributions will support a positive final assessment.

## Official Review, by Reviewer X52M, Jun 24 2026

**title:** Review of "MassSpecGym in the Wild: Uncovering and Correcting Evaluation  Pitfalls in AI-Driven Molecule Discovery"

**summary:** This paper presents an audit of the MassSpecGym benchmark ecosystem during its 
first year of adoption, examining 34 papers that used the benchmark and 
identifying evaluation issues in 17 of the 26 papers that report results on it. 
The authors organize the identified failure modes into three categories: data 
leakage from external pretraining data and shared auxiliary components (e.g., 
spectrum-to-fingerprint decoders trained on weakly filtered external corpora, 
spectral simulators such as ICEBERG reused across train/test boundaries, and 
formula annotators that transitively leak ground-truth information into the 
mass-based retrieval challenge), shortcut learning in the retrieval task 
(arising from inconsistent SMILES canonicalization between ground-truth and 
candidate molecules, and from non-uniform sampling of experimentally 
characterized molecules relative to PubChem), and implementation bugs or 
metric-definition divergence (including a padding-mask error in the widely 
reused MIST encoder and sensitivity of reported Tanimoto and MCES values to 
fingerprint and solver configuration choices). For each category, the authors 
present controlled experiments that retrain or reconfigure the relevant models 
to quantify the magnitude of the resulting performance inflation. Based on 
these findings, the paper releases MassSpecGym v1.5, which provides uniformly 
canonicalized candidate sets, retrained leakage-free versions of commonly 
reused auxiliary components (MIST-CF, ICEBERG, DreaMS), pinned metric 
implementations, additional pretraining corpora that exclude close structural 
analogs to the test set, and an automated review workflow intended to catch 
similar issues in future leaderboard submissions.

**contribution type check:** Yes

**strengths:** This paper addresses a problem that is reflexive to the Evaluations and 
Datasets track itself: whether a widely adopted benchmark continues to measure 
genuine progress as a surrounding ecosystem of reused components and inherited 
implementation choices grows around it. This is a different and complementary 
type of contribution to a new benchmark or dataset, and its significance lies 
in testing whether MassSpecGym's leakage and evaluation guarantees hold up 
under real conditions of reuse, rather than under the more controlled 
conditions of original release.

The originality of the work is strongest in Section 5.1, where the authors 
identify and quantify a shortcut arising from inconsistent SMILES 
canonicalization between ground-truth molecules and PubChem-derived candidate 
decoys. This finding is demonstrated with a spectrum-blind classifier (Table 3, 
Method 3) that achieves a 99.66% hit rate at top-1 using only the candidate 
SMILES string, without any spectral input, giving a direct and quantified sense 
of how much originally reported performance reflected formatting artifacts 
rather than spectrum-to-structure reasoning.

The paper's treatment of transitive leakage through shared auxiliary 
components (Sections 4.2-4.3) is a clear contribution to how leakage can be 
reasoned about in this domain: rather than treating leakage as a property only 
of the primary train/test split, the authors trace how a spectral simulator 
(ICEBERG) or formula annotator (MIST-CF) trained without respecting that split 
can reintroduce test-set information into downstream models. Table 2 isolates 
this mechanism cleanly, with bootstrapped confidence intervals distinguishing a 
ground-truth-formula upper bound, a clean baseline, and progressively 
contaminated variants.

The padding-mask bug identified in the MIST encoder (Section 6.1.1) is a 
further strength in terms of evidentiary quality: the authors identify the 
specific code-level mechanism (an unconverted boolean attention mask) and 
quantify its effect through a controlled batch-size comparison (Table 4). This 
level of causal specificity is not extended uniformly to every issue raised in 
the paper (discussed under Weaknesses).

**weaknesses:** The paper's central quantitative claim, that evaluation issues were identified
in 17 of 26 papers (Abstract, Figure 1), is reported as a binary count without
a severity breakdown. The issues documented across Sections 4-6 vary widely in
demonstrated consequence: some are supported by a clear causal mechanism and
quantified impact (e.g., the MIST padding-mask bug, Section 6.1.1, Table 4),
while others appear to have no measurable effect in the reported example (e.g.,
the InChIKey-14 versus full-InChIKey comparison in Table 8, where both values
are 0.0246 to the reported precision). Categorizing the 17 cases by demonstrated
severity, rather than reporting a single aggregate count, would clarify how
many are demonstrated to have materially affected reported results or conclusions.

Section 6.2 states that metric-implementation divergence "is sufficient to
reorder leaderboard rankings on identical predictions" (line 296-297). The
supporting evidence (Table 8) varies metric configuration for a single model
(DiffMS) and shows that the absolute reported value changes substantially
across configurations, but does not show a reordering between models, since
no second model is evaluated under the same configurations. Extending this
sensitivity analysis to at least one additional model already reported in
Table 3 would directly support the reordering claim.

Section 4.1 attributes the strongest leakage sensitivity to the 2.5M-molecule
pretraining corpus, stating that it exhibits the "worst-case performance
gradient with respect to splitting criterion" (line 692-693). However, the
relationship between this claim and the results reported in Table 6 is not
immediately apparent. For example, the absolute performance difference between
the INCLUDE_ALL and EXCLUDE_EXACT conditions is larger for the 10M corpus
(Δ=3.4pp) than for the 2.5M corpus (Δ=0.6pp). Table 5 further shows that the
2.5M corpus, which is drawn from a different source than the 10M and 50M
corpora (Appendix A.1.1), contains a proportionally larger concentration of
close structural analogs to the test set. Clarifying how the reported gradient
is computed, and to what extent the observed effect is attributable to corpus
scale versus differences in analog concentration or source composition, would
strengthen the interpretation of the leakage-sensitivity analysis.

**ethical concerns:** Concerns that can be addressed directly with the authors

**reproducibility:** Yes

**reproducibility comments:** The paper releases audit code via an anonymized repository, and the underlying 
MassSpecGym dataset is publicly accessible under an MIT license with the 
documented schema.

**dataset assessment:** Yes

**dataset comments:** The MassSpecGym dataset is publicly accessible and well documented on Hugging 
Face, consistent with the schema described in the paper.

**limitations:** The authors acknowledge in Section 7 that the audit covers only the first year 
of MassSpecGym adoption (34 papers), that the quantitative findings in Section 
4 may shift as more models are analyzed, and that the PubChem ranking bias 
(Section 5.2) remains an open design problem rather than one resolved by 
MassSpecGym v1.5.

One point is not addressed as a limitation: the paper does not note that the 
17/26 figure aggregates issues of differing demonstrated severity into a single 
count. Stating this scope explicitly, alongside the existing limitations in 
Section 7, would more accurately convey what the headline statistic represents.

**questions:** 1. Regarding the central claim that issues were identified in 17 of 26 papers (Abstract, Figure 1): could the authors provide a summary table categorizing the identified issues according to (i) demonstrated benchmark vulnerability (the issue is shown to be exploitable in principle, e.g., the stress-test baselines in Section 5), (ii) demonstrated impact on at least one published model (e.g., the MIST padding-mask bug in Section 6.1.1, or the models flagged with an asterisk in Table 3), and (iii) demonstrated leaderboard reordering after correction? Such a breakdown would help assess how the severity of the identified issues is distributed across the reported 17/26 cases. For example, Table 8 includes an InChIKey configuration for which the corrected and uncorrected metric values are identical to the reported precision (0.0246 in both rows), suggesting that not all identified issues necessarily have comparable practical impact.

2. Regarding the metric-divergence claim in Section 6.2 (line 296-297) that "implementation-level divergence in metric computation... is sufficient to reorder leaderboard rankings on identical predictions": Table 8 demonstrates that metric configuration substantially changes the absolute value reported for a single model (DiffMS), but does not demonstrate a reordering between models, since only one model's predictions are evaluated. Could the authors provide the equivalent metric-sensitivity breakdown (varying fingerprint radius/bit-length and MCES parameters) for at least one additional model already included in Table 3, to confirm whether the relative ranking between models changes depending on the metric configuration used, rather than only the absolute value for a single model changing?

3. Regarding the data-leakage sensitivity analysis in Section 4.1 (Figure 2c, Table 6): the text states that the 2.5M-molecule model "shows the worst-case performance gradient with respect to splitting criterion" (line 692-693). However, this is not immediately apparent from the INCLUDE_ALL versus EXCLUDE_EXACT comparison in Table 6, where the largest absolute change appears for the 10M model (Δ=3.4pp versus Δ=0.6pp for the 2.5M model). Table 5 also shows that the 2.5M corpus contains a substantially higher concentration of close structural analogs to the test set relative to its total size than the 10M or 50M corpora. Could the authors clarify whether the claimed scale-dependent sensitivity to leakage is distinguishable from differences in analog concentration across the three pretraining corpora, given that the 2.5M corpus is drawn from a different source than the other two (Appendix A.1.1)?

**rating:** 3

**confidence:** 4

**paper formatting concerns:** No major formatting, anonymity, or track-wide policy violations identified.

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** I thank the authors for the detailed responses. However, my assessment remains unchanged.

On Q1, the severity-oriented reorganization confirms that the majority of the 17 identified cases fall under "demonstrated benchmark vulnerability in principle" rather than "correction changes relative method ordering." Several entries in the released audit table are supported by probabilistic inference rather than direct verification, and the headline 17/26 statistic will remain in the abstract without severity weighting despite this being a central concern raised by multiple reviewers.

On Q2, the authors commit to removing the reordering claim from the camera-ready version rather than supplying the missing experiment. This means that leaderboard reordering due to metric divergence is no longer a demonstrated contribution of the paper. The empirical motivation for v1.5's pinned metric standardization component is consequently reduced to value-sensitivity evidence for a single model, which represents a material reduction in the scope of what the paper claims to establish for that specific contribution.

On Q3, the clarification is accepted and the proposed textual revisions are appropriate.

The paper's strongest contributions remain intact: the canonicalization shortcut analysis, the MIST padding-mask bug, and the v1.5 infrastructure. However, with the reordering claim removed rather than demonstrated, and the headline statistic retaining its current form in the abstract, I leave my rating at borderline reject.

### Rebuttal, by Authors, Jul 28 2026

**rebuttal:** We sincerely thank the reviewer for the careful and constructive assessment of our work. We particularly appreciate the reviewer’s recognition of the benchmark-level significance of this audit and the evidentiary strength of several of our controlled studies. We address the three concerns below.

## 1. Severity breakdown of the 17 affected papers

We thank the reviewer for this important suggestion. The headline **17/26** statistic was intended to summarize the prevalence of evaluation issues across the ecosystem, rather than to imply that all identified cases have the same practical severity.

Internally, we maintain a comprehensive audit table covering all 34 papers included in the study. It records:

- the unified inclusion and exclusion criteria;
- the specific method or component affected;
- the corresponding issue categories and labels;
- the evidence supporting each label;
- whether the evidence was obtained from released code, the paper or model-card description, or our faithful reimplementation;
- the observed effect on reported metrics or conclusions; and
- a severity assessment.

As discussed in our **response to Reviewer SAKT**, our original motivation for reporting only aggregate statistics was to avoid publicly singling out (and criticizing) individual method developers and instead characterize recurring ecosystem-level failure modes. However, given that multiple reviewers consider a detailed audit record and severity-oriented breakdown necessary for evaluating the central claim, we have now included the complete paper-level audit table attached to our **response to Reviewer 45BU**. The table covers all audited papers and identifies the specific issue or issues associated with each affected method. We warmly invite the reviewer to examine these materials.

We additionally reorganize all issues identified in the manuscript according to the three dimensions proposed by the reviewer:

| Category | Issues |
|---|---|
| Demonstrated benchmark vulnerability in principle | Pretraining-data leakage; leakage through synthetic data and auxiliary components; formula-information leakage in the mass-based challenge; MassSpecGym candidate-set canonicalization; PubChem ranking shortcut; MIST checkpoint reproducibility and inference bugs; metric-implementation errors |
| Demonstrated impact on at least one published implementation or reported conclusion | Pretraining-data leakage; leakage through synthetic data and auxiliary components; formula-information leakage in the mass-based challenge; MassSpecGym candidate-set canonicalization; MIST checkpoint reproducibility and inference bugs; metric-implementation errors |
| Correction changes the relative ordering of methods | Pretraining-data leakage; MassSpecGym candidate-set canonicalization; MIST checkpoint reproducibility and inference bugs |

Because of the response-length limit, the full audit table provided in our response includes only paper-by-paper analysis showing exactly which of the 17 affected papers provides evidence for each issue category, but not with very detailed numerical consequences for every single work. We would be happy to discuss comparisons on specific published works in greater detail during the remaining discussion period if this would assist the review.

We reiterate that the purpose of this disclosure is not to assign blame to individual authors. We believe that most of these evaluation failures were unintentional. In many cases, the underlying causes are better understood as ecosystem-level problems arising from shortcut signals or ambiguities in the original benchmark, or from inherited issues in upstream models, repositories, and shared evaluation components.

We will also explicitly clarify in the abstract and limitations that the **17/26** figure counts papers containing at least one identified evaluation issue and is not a severity-weighted statistic.

## 2. Metric divergence and leaderboard reordering

We thank the reviewer for identifying that our current phrasing is stronger than what the single-model sensitivity table directly demonstrates.

Our intended point was to emphasize that implementation choices that may appear minor—such as fingerprint radius and bit length or MCES solver parameters—can produce substantial differences in the numerical values reported for exactly the same predictions. For example, the DiffMS Tanimoto and MCES values vary considerably across the configurations in the current table. Differences of this magnitude can exceed the margins separating methods in a leaderboard and therefore make cross-paper rankings unreliable when different submissions silently use different metric implementations.

The purpose of this analysis was thus to raise awareness that leaderboard comparisons require a single pinned metric implementation, rather than to claim that the current DiffMS-only table itself constitutes a direct experimental demonstration of a pairwise rank reversal. We will refine Section 6.2 accordingly, replacing the categorical reordering statement with the narrower conclusion that metric divergence can materially change reported values and may consequently change apparent rankings when different implementations are used across submissions. We will also clarify that the InChIKey-14 versus full-InChIKey choice happens to have no measurable effect for this particular DiffMS prediction set, whereas the fingerprint and MCES configurations do.

## 3. Interpretation of the 2.5M pretraining-corpus sensitivity

We thank the reviewer for highlighting the ambiguity in our description of the “worst-case performance gradient.”

Our intended comparison was not the transition from `INCLUDE_ALL` to `EXCLUDE_EXACT`, which measures the effect of directly inserting exact test structures. As the reviewer correctly observes, that absolute change is largest for the 10M corpus. Instead, we intended to highlight the additional performance reduction that occurs **after exact matches have already been excluded**, when progressively closer structural analogues are removed. In particular, moving from `EXCLUDE_EXACT` to `EXCLUDE_TANI070` reduces the 2.5M model’s top-1 accuracy from 11.0% to 8.0%, whereas the corresponding changes for the 10M and 50M models are much smaller. These comparisons probe two related but distinct phenomena: direct exposure to exact test structures and exposure to close structural analogues.

Importantly, we did not intend to claim that this sensitivity is caused purely by pretraining-corpus scale. As Table 5 already notes, the 2.5M corpus is drawn from a different collection of specialized databases and contains a substantially higher concentration of close analogues to the MassSpecGym test structures. The present experiments therefore do not fully disentangle corpus size from source composition or analogue concentration.

The broader point we intended to emphasize is that exact-match exclusion alone may not guarantee meaningful generalization and that the chemical-neighborhood composition of a pretraining corpus can matter substantially. We will revise the relevant text in Section 4.1 and Appendix A.1.3 to distinguish the exact-match and close-analogue effects explicitly, remove wording that could be interpreted as establishing a purely scale-dependent relationship, and state more clearly that separating corpus-scale effects from source-composition effects remains an important direction for further study.

We again thank the reviewer for these precise and constructive comments. We believe that the proposed audit breakdown and the clarified claims will substantially improve the precision and transparency of the manuscript. Given that the reviewer finds the paper technically solid and considers the reasons for acceptance to outweigh those for rejection, we would be grateful if the reviewer would consider raising their score in light of these clarifications and planned revisions.

#### Official Comment, by Reviewer X52M, Aug 03 2026

**title:** Response to the Authors' Rebuttal

**comment:** I thank the authors for the detailed and candid responses. Having reviewed the complete audit table and the additional analyses, my assessment is as follows.

On Q1, the severity-oriented reorganization confirms that the majority of the 17 identified cases fall under "demonstrated benchmark vulnerability in principle" rather than "correction changes relative method ordering." Several entries in the released audit table are supported by probabilistic inference rather than direct verification, and the headline 17/26 statistic will remain in the abstract without severity weighting. The commitment to address this in the limitations section is noted.

On Q2, I appreciate the acknowledgment that lines 296-297 overstate the evidence. However, the proposed remedy is to weaken the claim rather than supply the missing experiment. Could the authors state the specific revised claim they intend to include in the camera-ready version? This would help assess whether the proposed revision adequately reflects what Table 8 actually demonstrates.

On Q3, the clarification resolves the numerical inconsistency I identified, and the acknowledgment that corpus scale and source composition remain confounded is appropriate. The proposed textual revision is noted.

The paper's strongest contributions remain intact: the canonicalization shortcut analysis, the MIST padding-mask bug, and the v1.5 infrastructure. However, with the reordering claim in Q2 unresolved, one of the motivating arguments for v1.5's metric standardization component rests on a weaker empirical basis than originally presented. Two of the three claims I questioned are being addressed through textual revision rather than experimental clarification. I maintain my rating of borderline.

##### Official Comment, by Authors, Aug 04 2026

**comment:** We sincerely thank the reviewer for the careful follow-up, the candid assessment of our response, and the continued recognition of the paper’s strongest contributions. We also appreciate the reviewer’s acknowledgment that our clarification resolves the numerical inconsistency in Q3.

Regarding Q2, we agree that Table 8 demonstrates sensitivity of the reported metric values, but does not directly demonstrate a pairwise rank reversal between two models. To ensure that the camera-ready claim precisely matches the available evidence, we will remove the original statement that metric divergence is “sufficient to reorder leaderboard rankings” and replace it with the following:

> **“Implementation-level choices in Tanimoto and MCES computation can materially alter the metric values assigned to identical model predictions. Consequently, cross-paper comparisons may be unreliable when different implementations are used. Although differences of this magnitude may affect apparent rankings across submissions, Table 8 demonstrates metric-value sensitivity rather than a direct pairwise rank reversal.”**

We will make the same distinction in the surrounding discussion and in the Table 8 caption. We will also state explicitly that the InChIKey-14 versus full-InChIKey choice produces no measurable difference for the particular DiffMS prediction set examined, whereas the fingerprint and MCES configurations produce substantial numerical differences.

We understand the reviewer’s concern that this revision narrows the claim rather than adding the requested multi-model experiment. Our intention is therefore not to present leaderboard reordering as an experimentally established result of Table 8, but to retain only the conclusion directly supported by the current evidence: pinned metric implementations are necessary for meaningful and reproducible cross-paper comparison.

Thank you again for helping us identify and correct the overstatement. The reviewer’s precise feedback will make the final manuscript more rigorous and transparent.

## Official Review, by Reviewer 45BU, Jun 25 2026

**title:** Official review

**summary:** The authors review recent usage of a well-established MassSpecGym benchmark for MS/MS spectra modelling and pinpoint several sources of inflated evaluation performance: (1) data leakage from external pretraining and synthetic datasets; (2) shortcut learning due to SMILES canonicalisation and the MS/MS experimental bias; and (3) metric implementation inconsistencies and code bugs. The authors thoroughly analyse the impact of each case on evaluation metrics. The results show that the evaluation metrics can be severely compromised depending on the source. To address these pitfalls, the authors release MassSpecGym v1.5 with evaluation recommendations, unified metric implementation, leakage-safe pretraining datasets, leakage-safe pretrained models, and an automated check to flag potential issues identified in this work.

**contribution type check:** Yes

**strengths:** - This work addresses the central challenge of silent benchmark corruption in a rapidly growing MS/MS spectra modelling field. The audit is timely and its scope is broad: 26 papers evaluated within one year of benchmark adoption, with evaluation issues identified in at least 17 of them.
- Each identified failure mode is supported by controlled experiments that quantify the magnitude of the effect. The canonicalisation shortcut (Hit rate@1 inflating from $\sim$7\% to 82\%), the formula leakage (corrected random baseline performance of 0.43\% vs inflated 12.98\%), and the MIST batching bug (Top-1 accuracy inflating from 10.73\% to 31.75\%) are all demonstrated with concrete, reproducible numbers.
- MassSpecGym v1.5 is a genuine contribution beyond the audit itself: leakage-safe pretraining corpora at two scales (2.5M and 50M molecules), retrained data-safe versions of MIST-CF, ICEBERG, and DreaMS, pinned metric implementations, and an LLM-augmented agentic workflow for automated leaderboard review. This substantially lowers the barrier for the community to adopt correct evaluation practice.

**weaknesses:** - The LLM workflow for automated leaderboard review (Section A.6) is a very useful infrastructure contribution, but the characterisation of its  false-negative rate would strengthen the paper even more. What fraction of the 17 issues identified by manual audit would pass the automated system, and under what conditions might it fail silently?
- The PubChem ranking bias (Section 5.2) is surprisingly pronounced and well characterised in the paper - a spectrum-blind baseline achieves a 49\% Hit rate@1. The authors acknowledge that a remedy to this problem is an open question, but a short discussion on a possible direction that would at least lower it would strengthen the contribution.

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** Yes

**dataset assessment:** NA - no dataset included

**limitations:** yes

**questions:** See weaknesses section.

**rating:** 6

**confidence:** 3

**paper formatting concerns:** None

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** The paper audits recent use of the MassSpecGym benchmark, identifying data leakage, shortcut learning, and metric inconsistencies across 26 papers, and releases MassSpecGym v1.5 with leakage-safe pretraining and models, unified metric implementations, and an automated leaderboard-review workflow.

I raised two minor points: (1) the false-negative rate of the LLM review workflow, and (2) possible directions for mitigating the PubChem ranking bias. The authors resolved both, reporting 0/15 false negatives across all evaluable implementations along with an honest account of the workflow's coverage limits, providing a full paper-level audit table, and adding a discussion of generative decoy construction and standing spectrum-blind baselines as partial remedies.

Each failure mode is demonstrated with concrete, reproducible numbers, and the v1.5 release is a particularly well-executed contribution to evaluation practice in the field. I am happy to retain my high score of 6 (strong accept).

### Rebuttal, by Authors, Jul 28 2026

**rebuttal:** We sincerely thank the reviewer for the highly positive assessment of our work. We appreciate the two constructive questions and are happy to address both below.

## 1. False negatives in the LLM-augmented leaderboard-review workflow

We fully agree with the reviewer that reporting the empirical performance of the LLM workflow in detecting evaluation issues would be informative. One clarification is that not all 17 affected papers provide reproducible open-source implementations: only 9 released public code. Among the remaining papers, a substantial fraction of the evaluation pitfalls could be identified with high confidence directly from their descriptions of the methodology or data-curation pipeline; we therefore did not exhaustively reimplement every such method.

Across the 15 implementations for which executable code was available—either through the original public repository or through our faithful reimplementation of the described methodology, which reproduced the reported performance level—the LLM workflow successfully detected the relevant issue in all 15/15 cases, corresponding to a false-negative rate of 0/15 within this evaluable subset.

Nevertheless, these test cases provide only limited coverage. As discussed in the scope of our audit, we do not expect the current system to cover every evaluation failure that has occurred or may arise in the future. Silent failures remain possible when an issue falls outside the failure patterns represented in the workflow, when the submitted code or documentation does not expose the relevant behavior, or when new forms of benchmark exploitation emerge. We expect benchmark improvements, the LLM-based review workflow, and new forms of “reward hacking” to evolve dynamically alongside one another. A broader goal of this work is therefore to raise awareness of evaluation pitfalls among both benchmark maintainers and method developers working on AI for small molecules.

As noted in our **response to Reviewer SAKT**, we initially hesitated to disclose the identities of all affected method developers for several reasons, including our intention not to publicly single out individual works. If the reviewer considers this necessary for evaluating the workflow, we can release all corresponding implementation-result submissions to the MassSpecGym repository, together with the PRs documenting how the LLM workflow identified each problem. Also, since all reviewers have emphasized the value of a complete paper-level audit record for transparency, we also provide the full audit table as follows. We reiterate that the purpose of releasing this information is not to assign blame or single out individual researchers. We believe that most of these evaluation failures were unintentional. In many cases, the underlying causes are better understood as ecosystem-level problems arising from shortcut patterns or ambiguities in the original benchmark, or from inherited issues in upstream models or repositories, rather than from misconduct or negligence by the authors of the affected papers.

Name|Has Repository|Category|Benchmarking on MassSpecGym|Problems|Problems category
-|-|-|-|-|-
Learning from All Views: A Multiview Contrastive Framework for Metabolite Annotation|✅|Retrieval|✅|Using ground-truth formulas in mass-based challenge|Reward hacking
JESTR: Joint Embedding Space Technique for Ranking candidate molecules for the annotation of untargeted metabolomics data|✅|Retrieval|✅||
FLARE: Fine-grained Learning for Alignment of spectra-molecule REpresentation Enhances Metabolite Annotation|❌|Retrieval|✅|Using ground-truth formulas in mass-based challenge|Reward hacking
Breaking the Modality Barrier: Generative Modeling for Accurate Molecule Retrieval from Mass Spectra|❌|Retrieval|✅|SMILES canonicaliztion|Reward hacking
SpecBridge: Bridging Mass Spectrometry and Molecular Representations via Cross-Modal Alignment|❌|Retrieval|✅|SMILES canonicaliztion|Reward hacking
When should we trust the annotation? Selective prediction for molecular structure retrieval from mass spectra|✅|Retrieval|❌||
Reliable Molecular Retrieval from Mass Spectra using Conformal Prediction|✅|Retrieval|❌||
Contrastive Domain Generalization for Cross-Instrument Molecular Identification in Mass Spectrometry|❌|Retrieval|✅|Custom candidate pools|Reproducibility issues
One Small Step with Fingerprints, One Giant Leap for De Novo Molecule Generation from Mass Spectra|❌|De novo|✅|MIST inference bug|Reproducibility issues
MS-BART: Unified Modeling of Mass Spectra and Molecules for Structure Elucidation|✅|De novo|✅||
De novo molecular structure elucidation from mass spectra via flow matching|❌|De novo|✅|MIST inference bug, decoder pre-training leakage?|Data leakage
De Novo Molecular Generation from Mass Spectra via Many-Body Enhanced Diffusion|✅|De novo|✅|Uses inchis (not inchikeys) to exclude MSG test structures, very likely has leakage as a result|Data leakage
Test-Time Tuned Language Models Enable End-to-end De Novo Molecular Structure Generation from MS/MS Spectra|✅|De novo|✅|Leakage from data simulated with ICEBERG|Data leakage
FlowMS: Flow Matching for De Novo Structure Elucidation from Mass Spectra|❌|De novo|✅|DiffMS pretraining set has leakage|Data leakage
Conformal Graph Prediction with Z-Gromov Wasserstein Distances|❌|De novo|❌||
MolSpecFlow: Mass-Constrained Hybrid Flow Matching for Joint Molecular-Spectral Analysis|❌|De novo|✅|likely leakage from pretraining on ZINC|Data leakage
Advancing Molecular Structure Elucidation for Mass Spectrum Interpretation via Cepstral Analysis|✅|De novo|✅||
Optimized De Novo Molecular Generation (OMG) for Mass Spectra Annotation Using Transfer and Reinforcement Learning|✅|De novo|✅|Potential leakage from REINVENT4|Data leakage
Language Models Can Understand Spectra: A Multimodal Model for Molecular Structure Elucidation|✅|De novo|✅|Not reporting all metrics, SMILES-based split, bad reproduction of baselines (e.g., DiffMS)|Reproducibility issues
MSAnchor: De Novo Molecular Generation from Mass Spectrometry Data with Anchor-Extended Molecular Scaffold|❌|De novo|✅||
Generative structural elucidation from mass spectra as an iterative optimization problem|✅|De novo|✅|DiffMS leakage|Data leakage
Neural Graph Matching Improves Retrieval Augmented Generation in Molecular Machine Learning|✅|Simulation|✅|Inconsistent evaluation with baselines, incomplete metrics, potential leakage from NIST|Reproducibility issues
Neural Spectral Prediction for Structure Elucidation with Tandem Mass Spectrometry|✅|Simulation|✅||
VitaMol: Lightweight molecular modality expansion in discrete space for multi-task transfer learning|❌|Simulation|❌||
LSM-MS2: A Foundation Model Bridging Spectral Identification and Biological Interpretation|✅|Other|❌||
Supervised Contrastive Learning Leads to More Reasonable Spectral Embeddings|✅|Other|❌||
MADGEN: Mass-Spec attends to De Novo Molecular generation|✅|De novo|✅||
Small molecule retrieval from tandem mass spectrometry: what are we optimizing for?|✅|Retrieval|❌||
CSU-MS2: A Contrastive Learning Framework for Cross-Modal Compound Identification from MS/MS Spectra to Molecular Structures|✅|Retrieval|❌|Custom random split, leakage from data simulated with ICEBERG|Data leakage
General Intelligence-based Fragmentation (GIF): A framework for peak-labeled spectra simulation|✅|Simulation|✅|Possible leakage from LLMs|
How well can off-the-shelf LLMs elucidate molecular structures from mass spectra using chain-of-thought reasoning?|✅|De novo|✅|Possible leakage from LLMs|
DiffMS: Diffusion Generation of Molecules Conditioned on Mass Spectra|✅|De novo|✅|Inconsistent metric implementations (accuracy, MCES)|Data leakage, reproducibility issues
Structure-informed deep generation enables de novo metabolite annotation in untargeted metabolomics|✅|De novo|✅|diffms pretraining leakage|Data leakage
FRIGID: Scaling Diffusion-Based Molecular Generation from Mass Spectra at Training and Inference Time|✅|De novo|✅||

## 2. Potential directions for mitigating PubChem ranking bias

We thank the reviewer for emphasizing the importance of the data-distribution bias revealed by the PubChem baseline. As discussed in the paper, generatively constructing candidate or decoy sets may provide one promising direction. In particular, Gupta and Skinnider [1] use a generative model to sample decoy structures that are chemically matched to molecules in reference MS/MS libraries, substantially reducing the performance of spectrum-blind baselines.

Separately, we want to be explicit about what MassSpecGym v1.5 does and does not do here. It does not fix the distribution shift itself. What it adds is a measurement: the two spectrum-blind rankers in Table 3 are released as standing baselines on the v1.5 candidate sets, so a new method is compared against an explicit spectrum-blind floor and not only against random. We recommend that authors run the same masked-spectrum control on their own model and report it next to their main result, so it is clear how much of their score would remain if the spectrum were removed entirely. We state this explicitly in Section 5.2 of the revised manuscript.

Ultimately, however, we believe that fully addressing this problem will require collecting and annotating new reference data with broader and more balanced coverage across molecular domains, including metabolites and their analogues, natural products, and diverse drug-like small molecules. The goal should be to prevent the labeled-data distribution from being dominated by the most common and routinely characterized regions of PubChem while underrepresenting the chemical space most relevant to metabolite and natural-product structure elucidation. We have added a brief elaboration of this future direction to 5.2 in the revised manuscript.

[1] Vishu Gupta and Michael A. Skinnider. *Confronting spurious evaluations of computational methods in small molecule mass spectrometry.* bioRxiv, 2026.

#### Official Comment, by Reviewer 45BU, Jul 30 2026

**comment:** I thank the authors for the LLM pipeline evaluation and for the discussion on the PubChem ranking bias.

All my points have been resolved, and I consider this work to be well-motivated, well-executed, and highly valuable for the community. I have no further questions, and I am more than happy to keep my high score.

##### Official Comment, by Authors, Aug 04 2026

**comment:** We sincerely thank the reviewer for the thoughtful follow-up and for confirming that our responses have resolved all of the concerns raised in the review.

We greatly appreciate the reviewer’s positive assessment of the motivation, execution, and broader community value of this work, as well as the willingness to maintain the high score. The reviewer’s suggestions, particularly the request to quantify the false-negative behavior of the LLM-augmented review workflow and to discuss possible directions for mitigating the PubChem ranking bias, helped us substantially improve the clarity and completeness of the paper.

We will incorporate these additional analyses, clarifications, and limitations into the revised manuscript. Thank you again for the careful review, constructive questions, and generous engagement throughout the discussion period.

## Official Review, by Reviewer SAKT, Jun 26 2026

**title:** Review

**summary:** The paper presents a systematic audit of the MassSpecGym evaluation ecosystem for MS/MS-based molecule discovery. It identifies three major categories of failures: leakage through pretraining or auxiliary components, shortcut learning from retrieval candidate artifacts, and implementation or metric divergence. The authors further package their recommendations into a revised benchmark release, MassSpecGym v1.5, with corrected candidate canonicalization, safer auxiliary components, standardized metrics, and a structured submission-review workflow.

**contribution type check:** Yes

**strengths:** 1. The topic is timely and well aligned with the Evaluations and Datasets track. Reliable benchmarking is central to this field, and the paper targets a practically important failure mode rather than proposing yet another model.
2. Several empirical findings are compelling. The canonicalization shortcut experiments, the formula-leakage analysis, and the MIST batching-bug analysis all show that apparently strong benchmark performance can be driven by artifacts unrelated to true spectral reasoning.
3. The appendix provides useful experimental details, including training settings, hardware, runtime, and formal metric definitions.

**weaknesses:** 1. The central audit statistic is not sufficiently transparent. The manuscript should provide a complete list of audited papers, inclusion and exclusion criteria, issue labels, evidence for each label, severity levels, and whether the authors of audited methods were contacted or whether corrections were independently confirmed. Without this, the “17 of 26” conclusion is difficult to verify.
2. Some experiments are illustrative or adversarial rather than direct reproductions of actual published failures. This is useful, but the manuscript should more clearly distinguish demonstrated real-world issues from constructed upper-bound leakage scenarios.
3. The recommended similarity threshold for excluding near-neighbor pretraining examples appears empirically motivated by a limited set of models and corpora. The effect size is not uniform across all reported data scales, so the paper should avoid overgeneralizing this threshold.

**ethical concerns:** No or very minor ethics concerns only

**reproducibility:** Partly

**dataset assessment:** Partly

**limitations:** Please refer to Weaknesses.

**questions:** 1. Can the authors provide a full audit table for all papers included in the 34-paper ecosystem analysis and the 26 benchmark-result subset?
2. How many of the identified issues were confirmed by running the original released code, and how many were inferred from paper text or model-card descriptions?
3. For each corrected leaderboard entry, were the original authors contacted or given a chance to verify the corrected evaluation?

**rating:** 4

**confidence:** 4

**paper formatting concerns:** N/A

**LLM Policy:** Yes

**code of conduct acknowledgement:** Yes

**responsible reviewing acknowledgement:** Yes

**final justification:** I appreciate the authors’ response. After reading the rebuttal, I would like to maintain my positive score.

### Rebuttal, by Authors, Jul 28 2026

**rebuttal:** We sincerely thank the reviewer’s thoughtful feedback and address their main concerns below.

## 1. Transparency of the audit methodology (Weakness 1, Questions 1–3)

We appreciate the reviewer’s request for greater transparency regarding how the literature audit was conducted. Internally, we maintain a comprehensive audit table covering all 34 papers included in our survey. The table applies a consistent protocol across papers, including predefined inclusion and exclusion criteria, standardized issue labels, evidence supporting each label, severity assessments, code-availability information, and the provenance of each finding.

Our decision not to include the paper-level table in the original submission was deliberate. The primary goal of this work is to identify and correct ecosystem-level evaluation problems, rather than to assign blame to individual papers or publicly enumerate mistakes made by specific authors. We therefore presented the findings in aggregate form. However, we agree that paper-level evidence may be valuable for assessing the reproducibility and validity of the audit. In response to the reviewers’ requests, we have now released the complete audit table in our **response to Reviewer 45BU**, and we warmly invite the reviewer to examine it. We also categorize the severity of each issue identified in the manuscript, in the summary table provided in our **response to Reviewer X52M**, thereby offering a clearer account of the practical consequences associated with each failure mode.

We would love to denote that, the internal table distinguishes between issues that were directly confirmed by executing the authors’ publicly released code (i.e., methods with publicly available implementations) and issues inferred from the paper text, model cards, configuration files, or other public documentation. We provide the aggregate breakdown below:

| Audit evidence category | Number of papers |
|---|---:|
| Papers reporting MassSpecGym performance | 26 |
| Papers with publicly available code | 17 |
| Papers without publicly available code | 9 |

We would like to emphasize that, for the papers without publicly available code, the majority of identified issues were nonetheless straightforward to identify with high confidence. In these cases, the issues were directly exposed by the methodology as described in the paper itself—for example, problems evident in the data curation pipeline outlined in the main text, or explicit confirmation that a specific version of the MIST encoder was used—such that textual evidence alone was sufficient to establish the issue with a high degree of confidence. For a small number of papers, we went further and fully reproduced the methodology exactly as described in the paper, obtaining performance levels consistent with those reported by the original authors. This exact reproduction allowed us to confirm, with high confidence, that the reported results were attributable to specific evaluation issues such as retrieval shortcuts.

We also made a good-faith effort to contact the original authors whenever an identified issue concerned a specific method, implementation, or evaluation module. In several cases, the affected component originated from a paper or software package different from the paper reporting the final benchmark result; in such cases, we contacted the authors responsible for the relevant component whenever possible. The aggregate outreach statistics are summarized below:

| Author-outreach status for affected papers (total 17) | Number |
|---|---:|
| Affected papers for which the relevant authors were contacted | 12 |
| Contacted cases for which we received a response | 10 |
| Contacted cases for which we did not receive a response | 2 |
| Affected papers for which the relevant authors were not contacted | 5 |

It is also important to emphasize that, for **all** affected methods that were quantitatively analyzed and corrected in our manuscript (including all affected methods appearing on the leaderboard), we contacted the relevant authors. With the exception of one case in which we did not receive a response, the authors of all these methods included as quantitative case studies replied and were made aware of the identified issue and our analysis.

## 2. Illustrative/adversarial experiments vs. demonstrated real-world failures (Weakness 2)

We agree that the manuscript should distinguish more explicitly between issues directly demonstrated in published implementations and controlled experiments designed to illustrate the consequences of a broader failure mode.

As noted in our response to Weakness 1, some of the case studies in the manuscript are based on concrete implementations from published work, although we did not always identify the corresponding papers explicitly because our intention was to characterize ecosystem-level problems rather than single out individual authors. Whenever the relevant method was clearly specified and publicly implemented, we made every effort to use that actual method or evaluation pipeline as the case study. By contrast, when the released implementation or evaluation procedure was incomplete or insufficiently specified for reliable reproduction, we used controlled ablations or illustrative/adversarial experiments whose effects could be isolated and interpreted more clearly.

Our goal in these experiments was not to reproduce every affected paper under every possible architectural configuration. Rather, it was to demonstrate the underlying evaluation mechanism in a form that is both interpretable and generalizable. Several of the identified pitfalls—such as leakage through ICEBERG-generated synthetic data, incorrect inference settings for MIST checkpoints, and shortcut signals introduced by PubChem candidate ranking—arise from the construction or use of benchmark components and are therefore not specific to a particular downstream architecture. We believe that their potential influence on benchmark performance can be understood without exhaustively testing every model architecture in which those components might appear.

Nevertheless, we agree that the evidentiary status of each experiment should be made clearer. We will revise the manuscript to explicitly label case studies as either: (i) directly reproduced or confirmed from a released implementation, or (ii) controlled illustrative/adversarial experiments intended to isolate and demonstrate a general failure mode. The full audit table described above will provide the corresponding paper-level provenance and supporting evidence.

## 3. Scope of the Tanimoto similarity threshold (Weakness 3)

We agree with the reviewer that the specific similarity threshold discussed in Section 4.1 should not be interpreted as a broadly applicable or universal standard for identifying pretraining-data contamination. The appropriate threshold, and the magnitude of its effect, can depend substantially on the model architecture, training procedure, pretraining corpus, and the distribution of the downstream benchmark.

More generally, throughout the paper we have tried to avoid prescribing a single rigid standard that should be applied uniformly across all methods and datasets. For pretraining-data contamination in particular, whether there exists a uniquely appropriate contamination threshold—and whether it should be defined using Tanimoto similarity, MCES, or another structural measure—remains an important open question for the community.

Our primary goal in Section 4.1 is therefore not to establish a definitive cutoff, but to raise awareness that reported benchmark performance may change materially under different levels of similarity-based filtering. Our recommendation is that, alongside performance on the standard benchmark split, authors consider reporting results under one or more stricter filtering criteria to better characterize true generalization beyond close structural neighbors. The threshold evaluated in our experiments should be understood as an empirically motivated operating point for the models and corpora studied here, rather than as a universally valid boundary.

We will revise Section 4.1 to make this scope explicit, avoid overgeneralizing the particular threshold, and more clearly frame threshold selection and contamination measurement as open methodological questions rather than settled standards. The parenthetical defining “close test structure analogs” in the Recommendation will be presented an example rather than a direct recommendation itself.

We sincerely thank the reviewer again for their careful reading and constructive feedback. We hope these responses have adequately addressed the reviewer's concerns, and we remain happy to provide further clarification or experiments during the discussion period. We would be grateful if the reviewer might consider raising their score in light of these clarifications.
