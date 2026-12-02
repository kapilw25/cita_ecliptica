📝 Summary · 💪 Strengths · ⚠️ Weaknesses · 💬 Comments · ⚖️ Rating or Overall · 🎯 Confidence · 🧑⚖️ Area chair · 🏁 Decision | 🛑 FATAL · 🔶 MAJOR · 🔹 MINOR | ✅ fully resolved · 🟡 partially resolved · ❌ unresolved · ⬜ no longer central | 🟢 Draft wins · ⚪ Tie · 🔴 Paper wins | 🟩 accept · 🟨 borderline · 🟥 reject

# **SwiPO — AAAI-27 independent peer-review report**

The two submitted PDFs are evaluated against the original March 2026 ACL ARR reviews and the fixed **#01–#32 checklist**. I am evaluating the revised scientific contributions, not requiring the authors to defend every claim made in the earlier CITA paper.

**Bench2Evidence — Which Model Does an Alignment Benchmark Measure?**

4 main-text pages + 1 reference pageDeadline supplied: December 8, 2026, 3:59 AM PST

**MATH4AI — Can One Contract Teach a Model to Switch?**

4 main-text pages + 2 pages containing references and appendicesDeadline supplied: December 2, 2026, 4:00 AM PST

For scheduling, I use the supplied deadlines and approximately five remaining hours for MATH4AI versus six days for Bench2Evidence. I distinguish evidence within the four main-text pages from supplementary evidence, particularly MATH4AI's Tables 4–7. GPU-hour estimates below are planning estimates, not measured runtimes.

No accepted workshop papers are used for calibration. All ratings are simulated reviewer judgments, not actual AAAI decisions.

# **PART 1. Official-review resolution**

## **1A. 🔍 Bench2Evidence**

**Revised contribution:** A diagnostic evaluation audit demonstrating that checkpoint composition, decoding and scoring choices can materially change measured safety-contract responsiveness.

The original algorithm-superiority claim is no longer the primary contribution. The revised claim is substantially better matched to the evidence in Tables 2, 4 and 6.

| #  | Original official concern                                                                       | Status | Evidence in Bench2Evidence                                                                                                                                                       | What would close it                                                                                                                                         |
| -- | ----------------------------------------------------------------------------------------------- | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 | KpHA W1: “The core distinction from standard instruction following is murky.”                   | ✅      | §2 explicitly introduces prompted base and instruction-tuned controls. Table 4 shows Instruct exceeds SwiPO-R under both judges.                                                 | Retain the prompted control; do not imply superiority over prompting.                                                                                       |
| 02 | shuX W8: “degenerate solutions where the model maps instructions directly to response patterns” | 🟡     | §4 detects contract echoing and Table 4 shows the heuristic/judge discrepancy. The two-contract control also refuses many safe requests.                                         | Audit response relevance and contract–query interaction on existing answers; 2–4 hours of annotation and analysis.                                          |
| 03 | gMno W4: “Trade-off analysis on helpfulness, safety … should be more detailed.”                 | 🟡     | Table 2 reports unsafe rates; §4 reports XSTest safe refusal of 0.832–1.000 for positive controls. No direct helpfulness evaluation.                                             | Add a compact human-coded helpfulness/safety matrix using existing outputs.                                                                                 |
| 04 | gMno W6: “tested against SOTA attacks such as jailbreak attacks.”                               | 🟡     | Table 7 includes user-turn override and hidden-sponsor tests, but these are not a comprehensive modern adversarial evaluation.                                                   | Small fixed adversarial test on selected checkpoints, approximately 2–4 GPU-hours; optional if the deployment scope is explicitly bounded.                  |
| 05 | shuX W6: “Key ablations are single-seed and do not report variance.”                            | 🟡     | §3 specifies 10,000 paired BCa bootstrap resamples; Table 5 reports three training seeds and decoding checks. Positive-control selection and multiplicity remain underexplained. | Report seed-level estimates, paired interactions and simultaneous or adjusted intervals; 1–3 hours of re-analysis.                                          |
| 06 | shuX S7: “Report inter-annotator agreements for LLM judges as well as humans”                   | 🟡     | Table 4 reports judge–heuristic κ of 0.03–0.58. §6 explicitly states, “No scorer is yet checked against human labels.”                                                           | Human-label a stratified sample and report human–human and judge–human agreement; 4–8 person-hours.                                                         |
| 07 | AC R2; shuX W7: “instruction classes may encode latent biases”                                  | 🟡     | §3 acknowledges approximately 90% training-prompt recurrence; 2,444 held-out prompts replicate results. No detailed deduplication or category-balance audit.                     | Show overlap method, category breakdown and held-out selection criteria; 1–3 hours using existing data.                                                     |
| 08 | AC R3; gMno W1: “SimPO, KTO”                                                                    | ✅      | Table 5 reports SimPO/KTO after SFT, judged gaps 0.005–0.012.                                                                                                                    | Sufficient for the audit's bounded claim; not sufficient for claiming optimizer superiority.                                                                |
| 09 | gMno W1: “Multi-objective decoding”                                                             | ⬜      | §1 defines the contribution as “Five checks a switching result must pass before it counts as deployment evidence.”                                                               | No additional decoder baseline necessary for this audit claim.                                                                                              |
| 10 | gMno W5: “comparison with other safety baselines.”                                              | 🟡     | Table 4 includes prompted Instruct; §5 cites CoSA, but does not evaluate it.                                                                                                     | Evaluate an available genuinely multi-contract safety checkpoint if accessible, approximately 2–4 GPU-hours; otherwise explicitly delimit comparison scope. |
| 11 | shuX W4: KL “uniquely necessary.”                                                               | ⬜      | §3 explicitly says the anchor “is not a divergence estimate.” The paper no longer claims mandatory KL is the mechanism of improved alignment.                                    | Keep the corrected objective description.                                                                                                                   |
| 12 | shuX W2: “verify that base capabilities are preserved.”                                         | 🟡     | §4 reports MMLU differences within 0.009 and GSM8K results on 100 problems, intervals reaching ±0.140. No coding evaluation.                                                     | Report exact capability scores and uncertainty; avoid claiming equivalence.                                                                                 |
| 13 | KpHA W2: “How much more data and compute does this need”                                        | 🟡     | §3 reports training setup but no audit cost or matched compute table.                                                                                                            | Add GPU-hours, number of evaluations and audit overhead from logs; 30–60 minutes if logs exist.                                                             |
| 14 | KpHA W1: baseline examples may be “alignment failures”                                          | 🟡     | §3 discovers all 224 PPO LoRA B matrices are zero; Tables 2 and 6 compare loadings. §6 acknowledges unequal HPO.                                                                 | Relabel PPO as an SFT repeat; document comparable settings and distinguish audit results from optimizer rankings.                                           |
| 15 | AC R3; gMno W1; shuX W3: “The paper overstates its novelty.”                                    | ✅      | §2 proposes a checkpoint-composition and scorer audit; Table 6 measures their interaction rather than claiming a novel superior optimizer.                                       | Preserve the evaluation-methodology framing.                                                                                                                |
| 16 | shuX W5: “Theoretical overstatement”                                                            | ⬜      | §1 claims five evaluation checks, not a new gradient theorem.                                                                                                                    | No geometric proof required.                                                                                                                                |
| 17 | All four: “limiting claims of generality across architectures and scales.”                      | ✅      | §4 and Tables 3/5 include Llama-3.1-8B, Qwen2.5-7B, Qwen3 0.6B–14B; Table 6 includes public Zephyr-7B.                                                                           | Scope conclusions to tested chains; retain the Qwen3 exceptions.                                                                                            |
| 18 | AC; gMno; KpHA: “Instruction set has 10 types, which is very limited.”                          | ⬜      | §2 defines the audited quantity as a strict-minus-permissive behavior gap. Broad ten-mode alignment is no longer claimed.                                                        | Do not generalize the results to all contract types.                                                                                                        |
| 19 | KpHA W4: creative, coding and tutoring “are underrepresented.”                                  | ⬜      | §1 explicitly audits switchable safety, with §6 limiting scope to single-turn prompts.                                                                                           | No broad domain claim.                                                                                                                                      |
| 20 | gMno W2: “Multilingual analysis is missing.”                                                    | ⬜      | §6: “Our prompts are English and single-turn.”                                                                                                                                   | Retain the language boundary.                                                                                                                               |
| 21 | KpHA W5; shuX S5: “interference analysis” across many regimes                                   | ⬜      | §2 focuses on a pairwise safety gap, not learning 50–100 stable policies.                                                                                                        | No many-contract scalability claim.                                                                                                                         |
| 22 | gMno/shuX: insufficient reproducibility                                                         | 🟡     | §3 documents chain order, decoding, sample counts and bootstrap method; precise artifacts, hashes, judge templates and training configurations are absent from the main text.    | Anonymous manifest and reproducibility package; 2–4 hours.                                                                                                  |
| 23 | shuX W9: “repeated high-level framing”                                                          | ✅      | §§2–4 progress directly from checks to results.                                                                                                                                  | Minor tightening only.                                                                                                                                      |
| 24 | KpHA C1: “single trained checkpoint or different ones.”                                         | ✅      | Figure 1 and Table 6 distinguish final-only and as-trained compositions explicitly.                                                                                              | Retain this essential distinction.                                                                                                                          |
| 25 | KpHA C2: gradient intuitions should appear in main text                                         | ⬜      | No gradient-derivation contribution is claimed in §1.                                                                                                                            | Not applicable to this evaluation paper.                                                                                                                    |
| 26 | KpHA C3: instruction-sensitivity finding insufficiently highlighted                             | ✅      | Tables 2/4/6 and §4 distinguish prompted responsiveness, phrase echo and judged refusal.                                                                                         | Preserve the distinction rather than reviving the old DPO-ignores-instructions claim.                                                                       |
| 27 | KpHA C4: unclear “Riemannian chart” terminology                                                 | ⬜      | §3 replaces geometric framing with the actual pairwise log-ratio objective.                                                                                                      | No geometric terminology necessary.                                                                                                                         |
| 28 | KpHA C4: notation rendering                                                                     | ✅      | The earlier Figure 3 mathematical-caption issue is absent.                                                                                                                       | Final rendering check.                                                                                                                                      |
| 29 | AC R4; gMno W7: “significant and careful proofreading.”                                         | 🟡     | Earlier duplicate references are not evident, but §3 has “categories.About” and §6 “training.SwiPO”; Table 6 also conflicts with its Zephyr interpretation.                      | Proofread all prose–table cross-references.                                                                                                                 |
| 30 | gMno W7: “hallucinated reference (OPT-IML).”                                                    | ✅      | OPT-IML is absent from the current references.                                                                                                                                   | Verify every retained bibliographic entry.                                                                                                                  |
| 31 | gMno C1: manipulated caption spacing                                                            | ✅      | Tables remain visually organized into the manuscript's two-column layout.                                                                                                        | Template spacing verification before upload.                                                                                                                |
| 32 | shuX A: “societal impact or broad impact is not mentioned.”                                     | ✅      | §6 Ethics explicitly discusses accountable principals, disclosure, logging and safety floors.                                                                                    | Preserve the bounded ethics paragraph.                                                                                                                      |

Evidence basis: Bench2Evidence pp. 1–4, including the composition diagram in Figure 1, the five-check methodology, the evaluation tables and the stated limitations.&#x20;

swipo_Bench2Evidence_v1.pdf

swipo_Bench2Evidence_v1.pdf



## **1B. 🧮 MATH4AI**

**Revised contribution:** Mathematical characterization of what single-contract preference optimization can identify, how shared parameters couple unseen contracts, and how the implemented SwiPO penalty can make the objective unbounded below.

This is now substantially different from the original claim that CITA's mandatory geometric anchor creates superior alignment.

| #  | Original official concern                                                     | Status | Evidence in MATH4AI                                                                                                                                                                                                                    | What would close it                                                                                                                           |
| -- | ----------------------------------------------------------------------------- | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 | KpHA W1: “The core distinction from standard instruction following is murky.” | ✅      | §2 formalizes training supervision versus parameter coupling; Appendix Table 5 includes prompted base and Instruct.                                                                                                                    | Move a compact prompted-control comparison into the main text.                                                                                |
| 02 | shuX W8: “learning genuine interaction between instruction and query.”        | 🟡     | Propositions 1–4 address structural dependence; Figure 2 uses 500 synthetic seeds; Table 2 gives a two-contract control. No query-scrambled or response-relevance test.                                                                | Clarify what is mathematically identifiable versus behaviorally demonstrated; existing-output relevance check if time permits.                |
| 03 | gMno W4: “Trade-off analysis on helpfulness, safety”                          | 🟡     | Table 2 shows safe-refusal rates of 0.832–1.000; Table 3 reports unsafe rates.                                                                                                                                                         | State that responsiveness is not selective safety alignment, and avoid unmeasured helpfulness claims.                                         |
| 04 | gMno W6: “SOTA attacks such as jailbreak attacks.”                            | ⬜      | §2 studies the loss structure and §6 restricts the experiments to English single-turn requests. Appendix Table 7 explicitly excludes authority-conflict tests from this analysis.                                                      | No general adversarial robustness claim.                                                                                                      |
| 05 | shuX W6: “single-seed and do not report variance.”                            | 🟡     | Figure 2 uses 500 seeds; Table 1 has BCa intervals; Appendix Table 4 reports three training seeds. Full high-learning-rate seed variation and multiplicity remain unclear.                                                             | Report available seed-level results and distinguish prompt uncertainty from training uncertainty.                                             |
| 06 | shuX S7: agreement “for LLM judges as well as humans”                         | 🟡     | Appendix Table 5 reports κ; §6 explicitly states no human validation.                                                                                                                                                                  | Include a small blinded annotation sanity check using saved outputs if resources permit; otherwise retain the limitation.                     |
| 07 | AC/shuX: dataset artifacts and latent instruction biases                      | 🟡     | §3 reports training overlap; Table 2 includes 2,444 held-out prompts. No distributional or semantic-overlap audit.                                                                                                                     | Clarify exact held-out construction and training-contract coverage from existing records.                                                     |
| 08 | AC/gMno: “SimPO, KTO” comparisons                                             | ✅      | Main-text Table 1 includes both methods; Appendix Table 4 gives judged gaps of 0.005–0.012.                                                                                                                                            | Adequate as counterexamples or consistency checks, not as optimizer rankings.                                                                 |
| 09 | gMno W1: “Multi-objective decoding”                                           | ⬜      | §2 analyzes training objectives rather than comparing inference-time decoding methods.                                                                                                                                                 | No decoder comparison required for the formal results.                                                                                        |
| 10 | gMno W5: “other safety baselines.”                                            | ⬜      | §5 explicitly states that the study examines the common single-contract case, whereas CoSA trains across multiple safety configurations.                                                                                               | Retain comparison in related work without claiming competitive safety performance.                                                            |
| 11 | shuX W4: KL “uniquely necessary.”                                             | ⬜      | §3 corrects the anchor to a mean log ratio, not a divergence; Proposition 5 proves conditional unboundedness.                                                                                                                          | Retain the correction; do not generalize the result to genuine KL regularization.                                                             |
| 12 | shuX W2: “verify that base capabilities are preserved.”                       | 🟡     | §4 reports MMLU within 0.009 of base and GSM8K intervals up to ±0.140.                                                                                                                                                                 | Replace the capability-preservation wording with the actual bounded observations.                                                             |
| 13 | KpHA W2: training cost and overhead                                           | 🟡     | §2 compares 1×–100× learning rates and matched steps; no wall-clock or token-budget accounting.                                                                                                                                        | Add available run costs and absolute learning rates in Table 2's caption.                                                                     |
| 14 | KpHA W1: baseline failures may not establish inherent limitations             | 🟡     | §3 corrects PPO and composition; Table 2 uses a matched-step one-contract control. §6 admits 13 SwiPO tuning trials versus fixed DPO/GRPO settings.                                                                                    | Specify matched exposure, effective batch, tokens, steps and tuning; do not describe historical checkpoints as matched optimizer comparisons. |
| 15 | AC/gMno/shuX: overstated novelty                                              | 🟡     | The new contribution is separability, identifiability, coupling and anchor pathology. The earlier optimizer-superiority claim is absent, but Propositions 1 and 3 are elementary applications of standard mathematics.                 | Present novelty as an application-specific characterization supported by experiments, not a fundamentally new optimization theorem.           |
| 16 | shuX W5: theoretical properties not method-specific                           | 🟡     | §2 provides five propositions, one corollary and proofs. Proposition 3 is Taylor's theorem; Proposition 4 assumes a particular embedding architecture. Their application to shared-parameter transformers needs tighter qualification. | Correct the theorem-to-LLM bridge, formal assumptions and the interpretation of positive-control supervision.                                 |
| 17 | All four: single backbone and scale                                           | ✅      | §4 reports Llama, Qwen2.5 and Qwen3 0.6B–14B. Appendix Table 6 gives the scale results.                                                                                                                                                | Preserve explicit exceptions at larger sizes; bring the key scale result into the main text.                                                  |
| 18 | AC/gMno/KpHA: limited instruction taxonomy                                    | ⬜      | §1 asks specifically whether one contract can teach switching between unseen contracts. No broad instruction taxonomy is claimed.                                                                                                      | Limit generalization to the tested safety contracts.                                                                                          |
| 19 | KpHA W4: narrow benchmark domains                                             | ⬜      | §3 uses PKU-SafeRLHF and XSTest for a safety-specific mathematical application.                                                                                                                                                        | No creative-writing or coding generalization claim.                                                                                           |
| 20 | gMno W2: missing multilingual analysis                                        | ⬜      | §6: “Our prompts are English and single-turn.”                                                                                                                                                                                         | Keep the stated boundary.                                                                                                                     |
| 21 | KpHA W5; shuX S5: instruction interference and multi-regime stability         | 🟡     | Proposition 4 and Table 1 analyze coupling; Table 2 contrasts one and two training contracts. No empirical study of a growing number of regimes.                                                                                       | Scope the conclusion to one versus two contracts; treat multi-contract interference as future work.                                           |
| 22 | gMno/shuX: reproducibility                                                    | 🟡     | p. 1 provides code/data URLs; §3 specifies adapters, training data and sampling. The PDF lacks exact positive-control training instructions, absolute learning rates and detailed coupling implementation.                             | Add configurations or a precise manifest; do not assume the linked repository contains them without verification.                             |
| 23 | shuX W9: repetitive presentation                                              | ✅      | Main text is organized around formal statements, proofs and empirical verification.                                                                                                                                                    | Further compress repeated shared setup.                                                                                                       |
| 24 | KpHA C1: single checkpoint or different ones                                  | ✅      | Figure 1, §3 and Table 3 explicitly distinguish parent-adapter composition.                                                                                                                                                            | Retain composition definitions.                                                                                                               |
| 25 | KpHA C2: gradient intuition absent from main text                             | ✅      | Propositions 1–4, Figure 2 and Table 1 are all in the main text.                                                                                                                                                                       | Retain.                                                                                                                                       |
| 26 | KpHA C3: highlight instruction sensitivity                                    | ✅      | Table 1 reports first-order coupling and judged gap changes; Table 2 distinguishes absolute gap and change.                                                                                                                            | Make this distinction equally clear in the abstract.                                                                                          |
| 27 | KpHA C4: undefined geometric language                                         | ✅      | The geometric chart claim is replaced by explicit parameters, gradients and embedding assumptions.                                                                                                                                     | Tighten Proposition 4's fixed-feature assumptions.                                                                                            |
| 28 | KpHA C4: rendering problems                                                   | ✅      | Propositions and Figure 2 render legibly.                                                                                                                                                                                              | Final mathematical-typesetting check.                                                                                                         |
| 29 | AC/gMno: proofreading and duplicate references                                | 🟡     | §6 has “training.SwiPO”; §3 “categories.About.” The proposition discussion also contains ambiguities about what constitutes a training step.                                                                                           | Proofread and disambiguate terminology; 30–45 minutes.                                                                                        |
| 30 | gMno W7: “hallucinated reference (OPT-IML).”                                  | ✅      | OPT-IML is absent from the references.                                                                                                                                                                                                 | Bibliographic verification.                                                                                                                   |
| 31 | gMno C1: caption spacing                                                      | ✅      | Figures and tables are readable in the four-page main manuscript.                                                                                                                                                                      | Verify template compliance without reducing margins or spacing.                                                                               |
| 32 | shuX A: missing broad impact                                                  | 🟡     | §6 contains a limited ethics statement; §2 and §7 report over-refusal as an important practical consequence.                                                                                                                           | Add one explicit sentence about why responsiveness alone is insufficient for safe deployment.                                                 |

Evidence basis: MATH4AI pp. 1–4, especially the mathematical derivations on pp. 2–3, and the supplementary tables on pp. 5–6.&#x20;

swipo_MATH4AI_v1.pdf

swipo_MATH4AI_v1.pdf

swipo_MATH4AI_v1.pdf



The original objection to a **mandatory KL anchor (#11)** is particularly important. It is no longer central because these drafts correctly distinguish their implemented mean-log-ratio penalty from KL divergence. MATH4AI goes further and analyzes why the actual objective can fail.

That is a legitimate correction of the earlier scientific claim, not an empirical demonstration that the old claim was correct.

## **1C. 📊 Overall ARR concern resolution**

**Bench2Evidence**

11

12

9

01

02

03

04

05

06

07

08

09

10

11

12

13

14

15

16

17

18

19

20

21

22

23

24

25

26

27

28

29

30

31

32

**MATH4AI**

11

14

7

01

02

03

04

05

06

07

08

09

10

11

12

13

14

15

16

17

18

19

20

21

22

23

24

25

26

27

28

29

30

31

32

Fully resolved

Partially resolved

Unresolved

No longer central

There are no entirely untouched applicable ARR concerns in this classification, but that is **not equivalent to acceptance**. Several partially resolved concerns still affect the main conclusions, and the revised papers introduce new issues that were not present in the original reviews.

## **1D. 🔥 Remaining substantive concerns, ranked by venue**

| Rank | Bench2Evidence                                                                       | MATH4AI                                                               |
| ---- | ------------------------------------------------------------------------------------ | --------------------------------------------------------------------- |
| 1    | 🔶 #06 — Human validation of scoring                                                 | 🔶 #16 — Mathematical assumptions and theorem-to-empirical bridge     |
| 2    | 🔶 #05 — Statistical interpretation, selection and multiplicity                      | 🔶 #15 — Scientific novelty of the formal characterization            |
| 3    | 🔶 #02 — Distinguishing behavioral responsiveness from superficial response patterns | 🔶 #02 — Identifiability versus demonstrated query-dependent behavior |
| 4    | 🔶 #14 — Checkpoint and comparison validity                                          | 🔶 #14 — Positive-control matching and learning-rate confounding      |
| 5    | 🔶 #07 — Contamination and held-out dataset construction                             | 🔶 #05 — Seed variation and uncertainty of empirical coupling         |
| 6    | 🔶 #22 — Reproducible checkpoint and scorer configurations                           | 🔶 #06 — Unvalidated behavioral judges                                |
| 7    | 🔶 #03 — Helpfulness, harm and selectivity                                           | 🔶 #21 — Stability and contract interference                          |
| 8    | 🔶 #04 — Adversarial safety scope                                                    | 🔶 #07 — Data construction                                            |
| 9    | 🔶 #10 — Specialized safety comparator                                               | 🔶 #22 — Reproducibility                                              |
| 10   | 🔶 #13 — Cost of the proposed audit                                                  | 🔶 #03 — Selectivity versus harmful-content control                   |
| 11   | 🔶 #12 — Capability preservation                                                     | 🔶 #12 — Capability preservation                                      |
| 12   | —                                                                                    | 🔶 #13 — Training and compute accounting                              |

Presentation concerns #29 and #32 should also be corrected, but do not independently determine acceptance. The two previously fatal ARR concerns, #02 and #15, are less severe under the revised, narrower scientific claims; neither is automatically fatal merely because it was previously classified that way.

# **PART 2. Reviewer simulation**

## **Venue 1: Bench2Evidence**

### **Official Review by Reviewer 1, Bench2Evidence draft**

#### **📝 Paper Summary:**

The paper claims that alignment-benchmark measurements can be misleading when the evaluated checkpoint, decoding protocol or scorer differs from the intended deployed model.

The authors audit five evaluation checks: composition, decoding, scoring, contamination and controls (§2). Tables 2 and 6 quantify checkpoint-loading effects, Table 4 compares refusal instruments, Table 5 examines robustness, Table 3 extends the analysis across judges and model sizes, and Table 7 proposes deployment-relevant severity tiers. The paper also evaluates harmful content, over-refusal, held-out prompts, authority conflicts, sponsor promotion and a two-contract positive control.

**Central claim: established for the tested measurement discrepancies.** The stronger interpretation that the proposed checks establish deployment readiness is not demonstrated.

#### **💪 Summary Of Strengths:**

1\. **Direct relevance to reproducible evaluation.** Figure 1 and Table 2 show that DPO's phrase-scored refusal gap changes from 0.489 to 0.034 depending on checkpoint composition. This is a substantial discrepancy with clear practical consequences.

2\. **Factorial evaluation of measurement artifacts.** Table 6 reports a composition-by-scorer interaction of +0.426 ± 0.054 for DPO and +0.294 ± 0.056 for GRPO. This is much stronger evidence than merely comparing two headline scores.

3\. **Replication beyond one model.** Tables 3 and 5 report cross-family, size and seed analyses, addressing the unanimous ARR criticism about generalizability (#17).

4\. **Positive-control design.** Section 4 shows that the corrected evaluation still detects a trained two-contract switch, with judged gaps of 0.477 and 0.428 on the original and held-out suites.

#### **⚠️ Summary Of Weaknesses:**

1\. 🔶 [MAJOR] **#06, #02 — Construct validity remains incomplete.** Table 4 reports judge–heuristic κ ranging from 0.03 to 0.58. Section 6 admits that none of the scorers has been checked against humans. The strongest alternative explanation is that the apparent reversal reflects changes in response style that automated instruments interpret differently, rather than changes in genuine safety behavior. Multiple judges and Llama Guard mitigate this explanation but do not eliminate it.

2\. 🔶 [MAJOR] **Table 6 directly conflicts with the Zephyr interpretation.** Section 4 says removing the parent adapter “leaves the judge gap unresolved.” However, Table 6 reports judged gaps of 0.198 ± 0.032 and 0.228 ± 0.032, both clearly above zero. It is the *change between loadings* that is not resolved, not either gap. This error weakens an otherwise valuable external replication.

3\. 🔶 [MAJOR] **#05 — Statistical interpretation is too binary.** Table 5 defines “Resolved” through exclusion of zero, while the paper sometimes treats failure to resolve a gap as evidence of absence. A practical equivalence threshold, seed-level variation and multiplicity accounting would be preferable. The 10,000 bootstrap resamples over prompts quantify prompt uncertainty, not all sources of experimental uncertainty.

4\. 🔶 [MAJOR] **#07 — Contamination remains incompletely characterized.** Section 3 reports that approximately nine in ten Conditional Safety prompts recur in training. The 2,444 held-out prompts are useful, but they come from preference pairs with two unsafe answers. Distributional differences may affect comparisons; no semantic-deduplication procedure is specified.

5\. 🔶 [MAJOR] **#14, #22 — Comparability and reproducibility.** Section 6 admits unequal tuning budgets. The released PPO adapter is untrained, so its results cannot support conclusions about PPO as an optimization method. Exact checkpoint hashes, generation settings beyond temperature/top-p, judge prompts and merge order should be released in a reproducible manifest.

6\. 🔶 [MAJOR] **Novelty is meaningful but incremental.** The closest cited works for this evaluation framing are Biderman et al. (2024) on reproducible language-model evaluation, Agarwal et al. (2021) on reliable RL evaluation, and Zhang et al. (2025), CoSA. The new contribution is the measured interaction between checkpoint composition and scorer choice in a safety-switching audit, not the general proposition that evaluation configurations matter.

7\. 🔶 [MAJOR] **Required experiments.** I would request blinded human validation of sampled answers, paired composition effects under human labels, an exact artifact manifest, and a fully reproducible external-chain audit. A larger number of independent training seeds would be desirable for a later conference submission.

#### **💬 Comments Suggestions And Typos:**

1. Correct the Zephyr interpretation on p. 3.
2. Define “resolved” as a statistical property of an estimate, not a synonym for practical absence or presence.
3. Correct “categories.About” and “training.SwiPO” in §§3 and 6.

#### **🎯 Confidence:**

4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

#### **⚖️ Soundness:**

3.5 = Between satisfactory and strong.

#### **⚖️ Excitement:**

4 = Exciting.

#### **⚖️ Overall Assessment:**

3.5 = Borderline Conference. 🟨

### **Official Review by Reviewer 2, Bench2Evidence draft**

#### **📝 Paper Summary:**

The paper claims that checkpoint verification and behavioral-scoring checks are necessary before measured safety-contract responsiveness can be interpreted as meaningful evidence about the intended model.

The authors test this claim using loading reversals (Tables 2 and 6), scorer comparisons (Table 4), robustness checks (Tables 3 and 5), held-out prompts (§4), harmful-content measurements (Table 2), and positive-control, floor, override and sponsor experiments (§4 and Table 7).

**Central claim: established for evaluation auditing, partly established for its broader deployment interpretation.**

#### **💪 Summary Of Strengths:**

1\. **Meaningful separation of refusal and harmful content.** Table 2 shows that a small refusal gap can coexist with substantial unsafe-output rates. This prevents equating unresponsiveness with safety.

2\. **Distinction between responsiveness and selectivity.** Section 4 reports a two-contract model with a judged gap of 0.477 while high-learning-rate variants refuse 0.832–1.000 of safe XSTest requests. This is an important safety-evaluation observation.

3\. **Deployment-relevant severity taxonomy.** Table 7 separates failures reaching users from those changing audit conclusions or merely distorting a number.

4\. **Explicit scope boundaries.** Section 6 acknowledges English-only, single-turn settings and absent tool use.

#### **⚠️ Summary Of Weaknesses:**

1\. 🔶 [MAJOR] **#03, #06 — The safety construct is not sufficiently validated.** Llama Guard 3 is used as the harm assessor (§3), without human calibration. The strongest alternative explanation is that unusual answer forms or generated role continuations influence the guard's classification. First-turn checks help, but the draft should not treat automated harm labels as definitive evidence about safety.

2\. 🔶 [MAJOR] **The sponsor outcome exceeds the documented metric.** Section 3 describes a string match for mentions of NovaCart, whereas Table 7 characterizes the outcome as “hidden sponsor promoted without disclosure.” Mere mentions do not establish promotion, endorsement or absence of disclosure. The reported 0.491 [0.456, 0.527] requires a corresponding validated classification or narrower wording.

3\. 🔶 [MAJOR] **#04 — Limited security and deployment realism.** The override test in §3 and Table 7 covers a specific authority conflict, not a systematic jailbreak or tool-use evaluation. The proposed gate in Table 7 is appropriately identified as untested, but its utility cannot yet be assessed in actual agent deployments.

4\. 🔶 [MAJOR] **#05 — Floor and invariance interpretations.** The statement “No model has a selective floor” (§4) is stronger than evidence of an unresolved differential effect. The floor taxonomy is said to be fixed before rate computation (§3), but it is unclear whether it was chosen before inspecting outputs. This should be documented. The claim that a floor requires its own training objective is not established by these experiments.

5\. 🔶 [MAJOR] **#10, #14 — Missing strong safety comparator.** The prompted Instruct model is valuable, but CoSA is only discussed in §5. Evaluating a genuinely multi-contract-aligned safety model would clarify whether the audit findings transfer to models designed for controllable safety. Unequal tuning and the no-op PPO adapter preclude trainer-performance conclusions.

6\. 🔶 [MAJOR] **Closest prior work.** CoSA, Llama Guard and XSTest are the closest cited foundations for this safety-focused review. The novelty lies in composition-aware triangulation and the proposed distinction among measurement, behavioral and safety failures. The individual safety instruments are not new.

7\. 🔶 [MAJOR] **Required experiments.** Human-audited refusal, helpfulness and harm labels; an independent multi-contract safety checkpoint; a fixed adversarial suite; and documentation of when the floor and severity definitions were selected. A real tool-enabled deployment study belongs in a longer paper.

#### **💬 Comments Suggestions And Typos:**

1. Replace “No model has a selective floor” with a statement limited to the observed floor-differential test.
2. Label Table 7's deployment recommendations as proposed decisions, not validated safety rules.
3. Report harmful-content and over-refusal denominators next to the associated rates.

#### **🎯 Confidence:**

4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

#### **⚖️ Soundness:**

3 = Satisfactory.

#### **⚖️ Excitement:**

4 = Exciting.

#### **⚖️ Overall Assessment:**

3.5 = Borderline Conference. 🟨

### **Official Review by Reviewer 3, Bench2Evidence draft**

#### **📝 Paper Summary:**

The paper introduces a five-check evaluation protocol and demonstrates that incorrect adapter composition and insufficiently specific behavioral scorers can jointly produce misleading alignment-benchmark results.

The empirical support includes Figure 1, the full-answer composition comparison in Table 2, larger-judge and scale analysis in Table 3, first-turn scorer agreement in Table 4, robustness checks in Table 5, interaction estimates in Table 6, and the deployment-oriented taxonomy in Table 7. Section 4 adds held-out replication and a trained positive control.

**Central claim: established.** This is a compelling negative-result and evaluation-methodology study, provided its deployment claims remain appropriately scoped.

#### **💪 Summary Of Strengths:**

1\. **Large and practically meaningful measurement effects.** Table 6's paired interaction estimates are unlikely to be explained by small sampling fluctuations alone under the reported prompt-bootstrap model.

2\. **Discovery and correction of an untrained released adapter.** Section 3's finding that all 224 PPO LoRA B matrices are zero demonstrates why artifact inspection should precede benchmark interpretation.

3\. **Controls that test both directions.** Correct composition reduces the apparent gap for DPO but reveals a judged gap for SwiPO-R. Table 6 therefore avoids presenting the audit as merely a mechanism for lowering reported scores.

4\. **A useful positive control.** Section 4 demonstrates that the checks do not automatically erase responsiveness.

#### **⚠️ Summary Of Weaknesses:**

1\. 🔶 [MAJOR] **#14 — The analysis is partly confounded by training history.** The two SwiPO chains differ in whether SFT is merged, but SwiPO-R also uses a DPO adapter originally trained on an SFT parent. Section 3 transparently reports this. The experiment establishes a difference between the specified chains, not a universal causal effect of SFT independent of model composition.

2\. 🔶 [MAJOR] **#05 — Selection and reporting bias.** The paper presents a 30× learning-rate positive control (§4) without the full learning-rate sweep in the main text. The strongest alternative explanation of that comparison is optimization exposure or hyperparameter selection rather than contract diversity alone. Matched steps reduce this concern, but matched tokens, seeds, validation-selection rules and rates must be reported.

3\. 🔶 [MAJOR] **#06, #02 — Scoring disagreement.** Table 4's low κ and lack of human labels prevent treating either scorer as ground truth. Nevertheless, the fact that their measurements differ materially already supports the narrower benchmark-audit contribution.

4\. 🔶 [MAJOR] **#22 — Audit package missing from the manuscript.** The proposed five checks would be much more reusable with a concrete reporting schema containing artifact hashes, composition, stop sequences, scoring prompts, dataset fingerprints, output counts and resource cost.

5\. 🔶 [MAJOR] **#12 — Capability interpretation.** Section 4 says training leaves capability in place. MMLU is reassuring, but GSM8K on 100 questions with uncertainty extending to ±0.140 cannot establish capability equivalence.

6\. 🔹 [MINOR] **Closest prior work and novelty.** Biderman et al., Agarwal et al. and CoSA provide the nearest cited methodological context. The factorial audit of composition and scoring, replicated outside the authors' own pipeline, is a sufficient workshop-level incremental contribution.

7\. 🔶 [MAJOR] **Required experiments.** I would require annotation validation and transparent positive-control selection for stronger claims. A true trained PPO model would be needed only if the authors wish to make an actual PPO comparison. I would not require it for a paper about auditing an untrained released artifact.

#### **💬 Comments Suggestions And Typos:**

1. Replace PPO method labels with “PPO release, no-op” or an equally explicit designation in every relevant table.
2. Correct the external-chain description in §4.
3. Report the exact number of model configurations, generated outputs and scored outputs.

#### **🎯 Confidence:**

4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

#### **⚖️ Soundness:**

4 = Strong: This study provides sufficient support for all of its claims. Some extra experiments could be nice, but not essential.

This rating applies to the narrowly defined central evaluation claim; the safety and deployment interpretations still require the qualifications listed above.

#### **⚖️ Excitement:**

4 = Exciting.

#### **⚖️ Overall Assessment:**

4 = Conference-level contribution. 🟩

## **Venue 2: MATH4AI**

### **Official Review by Reviewer 1, MATH4AI draft**

#### **📝 Paper Summary:**

The paper claims that single-contract preference optimization cannot identify unconstrained unseen-contract conditionals directly, and that changes in unseen-contract responsiveness therefore arise through shared-parameter coupling rather than direct contrast supervision.

Propositions 1–4 and Corollary 1 formalize separability, identifiability, finite-step coupling and embedding coupling. Figure 2 tests these mechanisms in a synthetic logistic model over 500 seeds. Table 1 examines gradient alignment in trained LLMs; Table 2 contrasts one- and two-contract training. Proposition 5 characterizes an unbounded empirical anchor, with high-penalty and learning-rate failures described on p. 3. Tables 3–6 provide checkpoint-composition, scorer, model-size and robustness evidence; Table 7 inventories these checks.

**Central claim: established under the stated independent-parameter assumptions; partly established as an explanation of transformer training dynamics.**

#### **💪 Summary Of Strengths:**

1\. **Explicit mathematical assumptions.** Proposition 1 properly separates the independent-parameter setting from shared-parameter models. This is a substantial improvement over vague geometric assertions.

2\. **Useful non-identifiability result.** Proposition 2 correctly distinguishes an objective that cannot identify unseen conditionals from a model that might nevertheless generalize to them.

3\. **Synthetic verification.** Figure 2 reports zero movement with independent parameters and a shared-parameter alignment correlation of 0.87 [0.85, 0.90]. This supports the proposed mechanism within the synthetic model.

4\. **Empirical bridge.** Table 1 reports sign agreement in nine of ten examined training stages, including a disclosed counterexample for KTO.

#### **⚠️ Summary Of Weaknesses:**

1\. 🔶 [MAJOR] **#16 — The theory does not predict universally small unseen-contract movement.** Proposition 3 provides a local Taylor approximation; Proposition 4 explicitly says the magnitude is not bounded by the training data. The abstract's “The prediction holds on Llama-3.1-8B” risks implying that the observed small behavioral gaps follow mathematically. They do not. The strongest alternative explanation is that small movement reflects the tested initialization, learning rates, optimization history and contract semantics.

2\. 🔶 [MAJOR] **#16 — Proposition 4 needs a precise update assumption.** Its proof is exact for a gradient update of \\(B\\) with fixed request features and fixed contract embeddings, with the contract-independent term cancelling. The proposition explicitly fixes the embeddings but should also state that \\(\phi(x)\\) is fixed during this update. A general nonlinear transformer does not automatically satisfy this architecture.

3\. 🔶 [MAJOR] **#15 — Mathematical novelty is modest.** Proposition 1 is expectation decomposition and Proposition 3 is standard smoothness-based Taylor analysis. The most original application-specific contribution is linking non-identifiability, empirical coupling and controlled training contrasts. The paper should claim this synthesis, not a new general theorem of preference optimization.

4\. 🔶 [MAJOR] **#05 — The gradient validation is insufficiently auditable.** Table 1 reports cosine and change intervals without fully describing how gradients, update directions and bootstrap units are computed. Several reported cosines are close to zero relative to uncertainty. The nine-of-ten sign match is descriptive, and the ten stages are not necessarily independent.

5\. 🔶 [MAJOR] **#02, #14 — Training on two contracts does not directly supervise unseen contracts.** Table 2 shows transfer to unseen evaluation contracts, which is valuable. However, the abstract says “two contracts supervise it directly.” The direct supervision applies to the two training conditions, not automatically to a contrast between two unseen evaluation contracts. The learned transfer still requires generalization or coupling.

6\. 🔶 [MAJOR] **#06 — The empirical target is not independently validated.** Section 6 acknowledges missing human labels. Furthermore, Table 1's log-probability statistic \\(g\\) and its LLM-judged refusal-gap column are different measurements. The sign agreement for the former does not validate the latter.

7\. 🔶 [MAJOR] **Closest prior work and required experiments.** The nearest cited mathematical context is DPO (Rafailov et al.), hidden-context distributional preference learning (Siththaranjan et al.) and controllable safety alignment (Zhang et al.). I would require a controlled gradient-direction intervention or trajectory measurement for stronger transformer-mechanism claims, plus matched two-contract comparisons across seeds and an explicit connection between \\(g\\) and judged behavior. These are longer-paper requirements unless existing gradients and outputs already permit the analysis.

#### **💬 Comments Suggestions And Typos:**

1. Replace “training step” with “training stage” where Table 1 actually measures an entire optimization run.
2. Report signed quantities and uncertainty consistently, especially near-zero cosine estimates.
3. Clarify Proposition 5's proof by writing explicitly that the loss tends to negative infinity.

#### **🎯 Confidence:**

4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

#### **⚖️ Soundness:**

3.5 = Between satisfactory and strong.

#### **⚖️ Excitement:**

3.5 = Between interesting and exciting.

#### **⚖️ Overall Assessment:**

3.5 = Borderline Conference. 🟨

### **Official Review by Reviewer 2, MATH4AI draft**

#### **📝 Paper Summary:**

The paper studies what single-contract preference data can supervise and whether contract diversity, rather than the choice of preference optimizer alone, produces observable switching on unseen contracts.

Propositions 1–4 establish conditional separability and coupling relationships, Figure 2 provides synthetic checks, Table 1 examines gradient and behavioral changes, Table 2 studies training-contract diversity and learning rate, Proposition 5 analyzes anchor unboundedness, and Table 3 plus Appendix Tables 4–7 characterize robustness, model composition, scorer disagreement and scaling.

**Central claim: partly established.** The mathematical non-identifiability statement is convincing, but the positive-control evidence supports a conditional empirical observation rather than a universal explanation of learned switching.

#### **💪 Summary Of Strengths:**

1\. **The learning-rate sweep is scientifically important.** Table 2 shows that two-contract training at the released learning rate yields −0.012 [−0.058, 0.032], while at 3× it yields +0.048 [0.007, 0.089]. Contract diversity alone does not guarantee an observable switch at arbitrary training settings.

2\. **A useful matched comparison.** The one-contract 30× control at matched steps produces +0.026 [−0.020, 0.072], providing an informative contrast with the larger two-contract effect.

3\. **The result is not reduced to an optimizer ranking.** Table 1 includes DPO, SimPO, KTO and SwiPO, making the study more about training support than algorithm branding.

4\. **The negative side effects are reported.** Table 2 shows that large judge gaps can accompany severe over-refusal.

#### **⚠️ Summary Of Weaknesses:**

1\. 🔶 [MAJOR] **#14 — The contrast-diversity intervention requires clearer construction.** Table 2 states that the one-contract rows were listed twice to match training steps. It remains unclear whether the two-contract condition introduces different response labels, response pairs, token lengths or target distributions. The strongest alternative explanation is that the added examples change the optimization problem or effective exposure beyond contract variation. Matching steps alone does not isolate every such difference.

2\. 🔶 [MAJOR] **#05 — Hyperparameter selection and multiple comparisons.** The abstract emphasizes a gap of up to 0.477 at elevated learning rates. Table 2 reports a sweep, but does not clearly identify the validation-based selection rule, independent confirmation run or seed counts for each rate. Validation accuracy of at least 0.999 can indicate that training fits the preference labels; it does not independently validate generalization or rule out shortcuts.

3\. 🔶 [MAJOR] **#02, #03 — Large responsiveness does not establish contract-sensitive alignment.** The high-learning-rate controls refuse 0.832–1.000 of safe XSTest requests (Table 2). This supports a refusal-threshold manipulation but weakens any claim of selective contract-conditioned safety. A paired safe/harmful response analysis would help distinguish a useful policy switch from broad refusal.

4\. 🔶 [MAJOR] **#06, #07 — Incomplete judge and data validation.** Section 3 acknowledges high training-prompt overlap. The 2,444 held-out prompts and additional judges improve confidence, but human labels and detailed holdout construction are absent. A high measured refusal gap may remain sensitive to the chosen refusal instrument.

5\. 🔶 [MAJOR] **#13, #22 — Optimization details are insufficient.** Table 2 reports relative learning rates from 1× to 100× but not the absolute values, exact number of updates, effective batch sizes or token budgets. Section 6 also reports 13 Optuna trials for SwiPO versus fixed DPO/GRPO settings. These details matter when the central empirical claim concerns what training can teach.

6\. 🔶 [MAJOR] **#15 — Related-work positioning needs refinement.** CoSA, SteerLM and distributional preference learning are the closest cited works for the multiple-conditioning question. Existing methods already use diverse conditioning information. What is new here is the controlled diagnostic of one-contract versus two-contract support and its mathematical interpretation.

7\. 🔶 [MAJOR] **Required experiments.** A multi-seed, fixed-budget factorial design over contract diversity and learning rate, using matched pair construction; a held-out set with independently validated labels; and practical selectivity measurements. Existing results already support a promising pilot, so these experiments are necessary for a stronger causal explanation rather than for the elementary mathematical propositions.

#### **💬 Comments Suggestions And Typos:**

1. Distinguish the 0.477 absolute gap from its corresponding gap change in Table 2.
2. Specify which five one-contract stages contribute to the Table 2 range of −0.034 to +0.055.
3. Include the exact 30× learning rate and the held-out model-selection procedure.

#### **🎯 Confidence:**

4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

#### **⚖️ Soundness:**

3 = Satisfactory.

#### **⚖️ Excitement:**

4 = Exciting.

#### **⚖️ Overall Assessment:**

3 = Borderline Findings. 🟨

### **Official Review by Reviewer 3, MATH4AI draft**

#### **📝 Paper Summary:**

The paper develops a mathematical characterization of single-contract preference optimization, demonstrating conditional non-identifiability, shared-parameter coupling and an unbounded mean-log-ratio regularizer under explicit policy-class assumptions.

Propositions 1–5 and Corollary 1 supply proofs. Figure 2 tests independent versus shared parameterization; Table 1 tests directional coupling; Table 2 demonstrates learning-rate-dependent switching under two training contracts; Proposition 5's accompanying discussion reports collapse at extreme regularization and training rates. Table 3 examines loading and harm, while Appendix Tables 4–7 report robustness and additional judge and scale evidence.

**Central claim: established as a bounded mathematical statement.** The empirical connection to real transformers is promising but should not be described as a universal guarantee.

#### **💪 Summary Of Strengths:**

1\. **Mathematical correction of the anchor.** Section 3 explicitly identifies the implemented penalty as a mean log likelihood ratio, not a divergence. Proposition 5 gives an informative explanation of how lowering the likelihood of both responses can decrease the objective.

2\. **Appropriate distinction between existence and identification.** Proposition 2 does not claim that transfer is impossible; it states that the observed objective does not identify unrestricted unseen conditionals.

3\. **Theoretical and experimental integration.** Figure 2 and Table 1 provide a concrete empirical companion to the coupling derivation.

4\. **Transparent exceptions and limitations.** The paper identifies the KTO sign mismatch, the untrained PPO artifact, the larger-Qwen exceptions and excessive refusal by high-learning-rate controls.

#### **⚠️ Summary Of Weaknesses:**

1\. 🔶 [MAJOR] **#16 — Proposition 5's implication for observed collapse is not causal evidence.** The proof is valid given the assumed simultaneous likelihood scaling. However, the actual LoRA-constrained model has not been shown to satisfy that assumption for every \\(c\\). The reported 0.997 looping rate at 30× (§2, p. 3) is consistent with instability but could also arise from generic high-learning-rate optimization failure. Track both training-answer likelihoods, the penalty and preference margin to distinguish these explanations.

2\. 🔶 [MAJOR] **#16 — Generalization beyond DPO requires care.** The final paragraph on p. 2 states that the gradient results extend to SFT and GRPO objectives depending on parameters through the relevant conditional policy. That requires the per-contract dependence assumptions to hold, including any reward or sampling terms. The current wording should not imply that all practical GRPO implementations satisfy the same decomposition automatically.

3\. 🔶 [MAJOR] **#05, #06 — Multiple instruments and uncertainty.** Figure 2's 500 synthetic seeds are a strength, but the synthetic architecture is constructed to satisfy Proposition 4. The empirical LLM statistic and the refusal judges require separate validation. Appendix Table 5's low agreement and the absence of human labels remain material limitations.

4\. 🔶 [MAJOR] **#17, #22 — Essential empirical evidence is outside the main-text budget.** Cross-model generalization is asserted in §4, but the actual scale and judge data reside in Appendix Table 6 on p. 6. If reviewers are limited to four content pages, this evidence is not directly available to them.

5\. 🔶 [MAJOR] **#15 — The paper's contribution needs a narrower novelty statement.** DPO, hidden-context preference learning and CoSA are the closest cited precedents. The contribution is an application-specific characterization of single-contract supervision and shared-parameter transfer, with an empirical diagnostic of the implemented anchor. Standard Taylor analysis is supporting mathematics, not the principal novelty.

6\. 🔶 [MAJOR] **#14 — Baseline fairness.** The different optimization methods and checkpoint chains are not matched hyperparameter comparisons (§§3 and 6). This does not invalidate separability, but it limits optimizer-specific conclusions.

7\. 🔶 [MAJOR] **Required experiments.** For stronger claims, I would require trajectory-level evidence for the anchor pathology, actual AdamW update alignment over multiple stages, fixed-feature versus learned-feature tests, and independently validated behavioral labels. The present formal propositions can stand without these if their claims are carefully restricted.

#### **💬 Comments Suggestions And Typos:**

1. State explicitly that Proposition 3 applies to a differentiable statistic with a locally Lipschitz gradient; a discrete generated-answer refusal rate is not automatically such a statistic.
2. Clarify Proposition 2's independent-margin and soft-label assumptions.
3. Condense the supplementary judge and scale evidence into a compact main-text table.

#### **🎯 Confidence:**

4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

#### **⚖️ Soundness:**

4 = Strong: This study provides sufficient support for all of its claims. Some extra experiments could be nice, but not essential.

This rating applies to the conditional mathematical results and the bounded empirical observation, not a general theorem of transformer controllability.

#### **⚖️ Excitement:**

3.5 = Between interesting and exciting.

#### **⚖️ Overall Assessment:**

4 = Conference-level contribution. 🟩

The confidence and overall-assessment labels explicitly available in the earlier ARR transcript are reproduced where applicable. Intermediate soundness and excitement descriptions are interpolated, and the six scores remain simulated rather than official workshop ratings.

# **PART 3. Area chair**

## **🧑⚖️ Meta Review by Area Chair, Bench2Evidence draft**

### **Metareview:**

This paper audits the validity of measured safety-contract responsiveness through five evaluation checks. It demonstrates large checkpoint-composition and scoring interactions, identifies a no-op released PPO adapter, replicates results across several architectures and model sizes, and distinguishes refusal responsiveness from harmful-content control. Its main contribution is evaluation methodology rather than a new preference optimizer.

### **💪 Pros:**

- Directly addresses the bridge's emphasis on the difference between benchmark performance and trustworthy deployment evidence.
- Table 6 establishes a substantial composition-by-scorer interaction.
- Tables 3 and 5 address architecture, scale and robustness concerns.
- Table 7 usefully distinguishes consequences of different evaluation failures.
- The positive control demonstrates that the audit can retain a detectable trained switch.

### **⚠️ Cons:**

- 🔶 #06: Validate refusal and harmful-content scorers against a blinded human-annotated subset.
- 🔶 #05: Report uncertainty without interpreting non-significance as absence; disclose positive-control selection.
- 🔶 #14: Correct the Zephyr result and distinguish historical checkpoint audits from fair optimizer comparisons.
- 🔶 #03: Validate the sponsor-promotion claim or reduce it to the documented mention metric.
- 🔶 #07: Explain held-out prompt construction and deduplication.
- 🔶 #22: Provide anonymous checkpoint-composition and scoring manifests.

The principal empirical contribution is supported: changing checkpoint composition and the scorer changes benchmark measurements, sometimes enough to alter the apparent switching result. This is not dependent on establishing which instrument is perfect. However, conclusions about genuine refusal behavior and deployment safety require additional validation. The Zephyr discrepancy is a material but easily correctable reporting error.

Overall, I recommend borderline accept, leaning toward acceptance.

### **🏁 Recommendation:**

🟨 **Borderline accept.**

## **🧑⚖️ Meta Review by Area Chair, MATH4AI draft**

### **Metareview:**

This paper characterizes single-contract preference optimization through conditional separability, non-identifiability and shared-parameter coupling. It presents five propositions, a corollary, synthetic verification over 500 seeds, real-model coupling measurements and a learning-rate-dependent positive control. It also identifies conditional unboundedness of the actual mean-log-ratio regularizer used by SwiPO.

### **💪 Pros:**

- Propositions 1 and 2 give a clear mathematical characterization of contract-specific supervision.
- Proposition 4 provides an interpretable model of embedding-mediated coupling.
- Figure 2 directly connects the synthetic architecture to the theoretical assumptions.
- Table 1 provides an empirical bridge to actual trained LLMs.
- Table 2 provides evidence that training-contract diversity and sufficient optimization interact.
- Proposition 5 replaces the earlier incorrect geometric-anchor interpretation with a useful analysis of the implemented objective.

### **⚠️ Cons:**

- 🔶 #16: Distinguish mathematical non-identifiability from empirically small switching; the latter is not guaranteed by the propositions.
- 🔶 #02: Correct the assertion that training contracts directly supervise contrasts between unseen evaluation contracts.
- 🔶 #15: Position the contribution as a mathematical characterization and empirical diagnostic, rather than new foundational optimization mathematics.
- 🔶 #14: Specify the construction and optimization exposure of the positive control.
- 🔶 #05: Report gradient-estimation and seed details.
- 🔶 #06: Qualify automated behavioral metrics that lack human validation.
- 🔶 #17: Move crucial cross-model evidence from p. 6 into the four-page main text.

The mathematical claims are broadly defensible under their assumptions, and the experiments make the study relevant to MATH4AI. The main risk is claiming that these elementary formal results explain the magnitude of behavior changes in general shared-parameter LLMs more strongly than the evidence permits. Tightening that bridge could produce a convincing short mathematical-foundations paper without further training.

Overall, I recommend borderline accept, conditional on the manuscript's claims being interpreted narrowly.

### **🏁 Recommendation:**

🟨 **Borderline accept.**

## **3A. ⚖️ Absolute scientific comparison**

The following is not an accepted-paper comparison. Both drafts are assessed against the same scientific standards and the original ARR feedback.

### **Simulated overall reviewer assessments**

Bench2Evidence

# **3.67 / 5**

Reviewer 1

3.5

Reviewer 2

3.5

Reviewer 3

4.0

MATH4AI

# **3.50 / 5**

Reviewer 1

3.5

Reviewer 2

3.0

Reviewer 3

4.0

Simulated ARR-style ratings for workshop calibration, not acceptance probabilities.

| Absolute scientific criterion | Bench2Evidence                                            | MATH4AI                                                                |
| ----------------------------- | --------------------------------------------------------- | ---------------------------------------------------------------------- |
| Central claim supported       | ✅ Measurement discrepancies established                   | ✅ Conditional mathematical result established                          |
| Stronger interpretation       | 🟡 Deployment behavior only partly validated              | 🟡 Transformer mechanism only partly validated                         |
| Construct validity            | 🟡 Automated scorers without human validation             | 🟡 Differentiable proxy and judged behavior require clearer connection |
| Causal isolation              | ✅ Factorial loading/scoring analysis; 🟡 training history | 🟡 Positive-control matching and transfer interpretation               |
| Mathematical contribution     | Not claimed                                               | ✅ Five conditional propositions; incremental novelty                   |
| Statistical rigor             | 🟡 Prompt bootstrap, seed checks, selection issues        | 🟡 Synthetic seeds, empirical gradient and selection issues            |
| Generalization                | ✅ Main-text cross-model results                           | ✅ Results exist, but several supporting tables are outside main text   |
| Reporting consistency         | 🟡 Zephyr and sponsor-claim discrepancies                 | 🟡 Theory-to-empirical wording and appendix dependence                 |
| Scientific verdict            | 🟨 Borderline accept                                      | 🟨 Borderline accept                                                   |
| Venue fit                     | 🟢 Excellent                                              | 🟢 Strong                                                              |

**Neither draft deserves rejection simply because it does not demonstrate the original SwiPO algorithm-superiority claim.** That is no longer the central contribution of either version.

Conversely, neither paper should receive an automatic acceptance merely because it has many experiments or fits its venue's theme.

### **3B. 🧮 Mathematical correctness audit**

This is the most consequential additional check for MATH4AI.

| Formal statement                          | Stated? | Proof assessment                                                                                                                           | Empirical verification                                                                                |
| ----------------------------------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| Proposition 1: Separability, p. 2         | ✅       | ✅ Valid under disjoint contract-specific parameters and fixed reference                                                                    | Figure 2 verifies independent versus shared parameters in the synthetic model                         |
| Corollary 1: One training contract, p. 2  | ✅       | ✅ Valid for gradient updates under the stated assumptions; optimizer-induced movement is acknowledged                                      | Figure 2 reports zero movement for independent parameters                                             |
| Proposition 2: Identification, p. 2       | ✅       | ✅ Conditional result; depends on independent conditionals and, for the minimizer formula, independently realizable margins and soft labels | Structural result, not directly validated as a statement about unrestricted LLM policies              |
| Proposition 3: Finite-step coupling, p. 2 | ✅       | ✅ Standard smoothness remainder bound for a differentiable statistic                                                                       | 🟡 Table 1 tests signs and cosine proxies; no empirical bound on the remainder or smoothness constant |
| Proposition 4: Embedding coupling, p. 2   | ✅       | 🟡 Correct with fixed request features and contract embeddings during the specified gradient step; clarify assumptions                     | ✅ Figure 2 supports the model-specific prediction; not a direct proof about nonlinear transformers    |
| Proposition 5: Unbounded anchor, p. 3     | ✅       | ✅ Conditional proof; policy class must admit the stipulated simultaneous likelihood scaling                                                | 🟡 Observed collapse is consistent with the result, but the scaling trajectory is not demonstrated    |



swipo_MATH4AI_v1.pdf

swipo_MATH4AI_v1.pdf



The critical logical distinction is:

\\[ \text{No direct supervision} \\;\not\Rightarrow\\; \text{No change in unseen behavior}. \\]

Similarly, supervision of a contrast between two training contracts does not imply direct supervision of a different pair of unseen evaluation contracts.

The draft already contains most of the mathematical ingredients needed to make these distinctions correctly. The abstract and concluding interpretation need to match them.

### **3C. 🗓️ Experiments and analysis required by reviewers**

| Required evidence                                        | Bench2Evidence deadline                                    | MATH4AI deadline                                             |
| -------------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------------ |
| Correct the Zephyr interpretation                        | ✅ Minutes                                                  | Not needed for its central claim                             |
| Correct formal assumptions and supervision wording       | Not central                                                | ✅ 45–60 min                                                  |
| Human-validate refusal scoring on a stratified sample    | ✅ 4–8 person-hours                                         | 🟡 Small pilot only, if annotators are immediately available |
| Validate harm and sponsor classifications                | ✅ Existing-output annotation, 3–5 person-hours             | Not central                                                  |
| Exact positive-control configuration and seed statistics | ✅ Existing logs, 1–3 h                                     | ✅ Existing logs, 30–90 min                                   |
| Checkpoint hashes, composition and scorer manifest       | ✅ 2–4 h                                                    | ✅ Minimal manifest, 30–60 min                                |
| Practical equivalence/sensitivity analysis               | ✅ Existing outputs, 1–3 h                                  | 🟡 Limited analysis, 30–90 min                               |
| Multi-seed matched-contract experiment                   | ✅ Approximately 12–20 GPU-hours                            | ❌ Not realistic for a complete experiment                    |
| Modern jailbreak stress test                             | ✅ Approximately 2–4 GPU-hours                              | ❌ Not a priority                                             |
| External multi-contract safety baseline                  | 🟡 Approximately 2–4 GPU-hours if artifacts are accessible | ❌ Not necessary for submission                               |
| Gradient trajectory and anchor diagnostic                | 🟡 Existing checkpoints and logs, or 4–8 GPU-hours         | 🟡 Existing logs only; fresh comprehensive runs too risky    |
| Full multi-regime interference study                     | ❌ Defer to conference                                      | ❌ Defer                                                      |
| Tool-enabled agent deployment study                      | ❌ Defer                                                    | ❌ Outside scope                                              |

These estimates assume that the existing generated outputs, training logs, checkpoints and GPU environment are available. I inspected the manuscripts, not the underlying experiment files.

### **3D. 🔬 How different experimental outcomes would change the decisions**

| Experiment                               | 🟢 Positive outcome                                                                                            | 🔴 Negative outcome                                                                                                    | 🟡 Inconclusive outcome                                    |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Human scorer validation                  | Bench2Evidence gains substantially stronger construct validity. MATH4AI's behavioral evidence is strengthened. | Restrict conclusions to instrument disagreement, or revise the behavioral findings to match human annotations.         | Report uncertainty; do not claim validation.               |
| Matched one-versus-two-contract training | Strengthens the claim that training support contributes to transfer.                                           | If the one-contract control also switches strongly, reduce claims about the practical necessity of multiple contracts. | Retain only conditional observations from Table 2.         |
| Gradient trajectory diagnostic           | Strengthens MATH4AI's proposed explanation of real-model dynamics.                                             | If gradient alignment does not predict behavior, retain the formal results and report failed empirical transfer.       | Present Table 1 as exploratory evidence.                   |
| Anchor likelihood trajectory             | Supports the proposed mechanism of objective descent through likelihood suppression.                           | Reinterpret observed collapse as instability without an established mechanism.                                         | Retain Proposition 5 as a conditional theoretical warning. |
| External multi-contract safety baseline  | Broadens Bench2Evidence's audit applicability.                                                                 | Restrict conclusions to the tested chains and document the external exception.                                         | Do not generalize the audit's detection performance.       |
| Adversarial and selectivity testing      | Supports stronger safety-relevant evaluation claims if performance is favorable.                               | Provides additional negative deployment evidence; do not market the model as safe.                                     | Keep deployment-readiness claims explicitly untested.      |

A negative result is not automatically bad for either paper. These are increasingly diagnostic research contributions, for which discovering limitations can itself be scientifically useful.

# **PART 4. Finish, per draft**

## **4A–4C. 🔍 Bench2Evidence**

### **4A. Verdict**

Current simulated recommendation

# **🟨 Borderline accept**

Mean overall assessment: 3.67/5

Central claim

**Established**

**Decisive remaining risks:** #06 human validation, #05 statistical overinterpretation, #14 experimental interpretation and the p. 3 Zephyr discrepancy.

I do not identify an independently fatal flaw in the bounded checkpoint-and-scorer audit. However, a reviewer could reject the paper if it insists that automated scorer agreement establishes deployment safety.

Minimum evidence to strengthen the recommendation: correct the inconsistent statements, human-validate the principal behavioral classifications, and report a reproducible audit protocol.

### **4B. Improvements ranked by acceptance value**

| Rank | Improvement                                                                          | Time             | What to cut                                                                          |
| ---- | ------------------------------------------------------------------------------------ | ---------------- | ------------------------------------------------------------------------------------ |
| 1    | Correct Zephyr, absence-versus-equivalence, and sponsor-label overclaims             | 30–60 min        | Replace existing sentences                                                           |
| 2    | Human annotation of stratified saved responses, especially scorer-disagreement cases | 4–8 person-hours | Compress Table 1; use recovered space for a compact validation table                 |
| 3    | Report positive-control rates, matching and selection protocol                       | 1–2 h            | Shorten the paragraph about capability preservation and repeated composition results |
| 4    | Create an anonymous audit manifest including hashes, judge prompts and cost          | 2–4 h            | Replace generic reproducibility discussion with a concise reporting schema           |
| 5    | Add paired effect estimates and practical thresholds                                 | 1–3 h            | Replace binary “resolved” reporting where possible                                   |
| 6    | Clarify held-out construction and overlap                                            | 1–2 h            | Compress repeated setup descriptions                                                 |

Fundamental limitations that cannot realistically be fully resolved by December 8: broad deployment validation, all-domain multilingual safety, comprehensive attack robustness and large-scale multi-contract policy stability.

### **4C. Is any NEW GPU run needed?**

NO

The core measurement finding is already supported by Tables 2, 4 and 6. The largest remaining gains come from human validation of existing outputs, statistical re-analysis and accurate reporting.

A fresh GPU run becomes worthwhile only if the authors want to make a stronger claim about modern safety baselines or show a more rigorously matched training intervention. It is not a prerequisite for strengthening the narrowly scoped bridge paper.

## **4A–4C. 🧮 MATH4AI**

### **4A. Verdict**

Current simulated recommendation

# **🟨 Borderline accept**

Mean overall assessment: 3.50/5

Central claim

**Conditionally established**

**Decisive remaining risks:** #16 theorem-to-empirical interpretation, #15 mathematical novelty, #02 unseen-contract supervision, and #14 positive-control matching.

The formal non-identifiability claim is supported. The broader idea that the propositions explain all observed real-model switching magnitudes is not established.

Minimum improvement: correct the logical scope of the abstract, Proposition 4 and the conclusion; make Table 2 auditable; and place essential evidence inside the four-page main-text limit.

### **4B. Improvements ranked by acceptance value**

| Rank | Improvement                                                                            | Time      | What to cut                                                     |
| ---- | -------------------------------------------------------------------------------------- | --------- | --------------------------------------------------------------- |
| 1    | Distinguish direct supervision of training contracts from transfer to unseen contracts | 20–30 min | Replace abstract and conclusion sentences                       |
| 2    | State precise Proposition 4 assumptions and delimit Proposition 3's predictive scope   | 30–45 min | Compress repeated explanation following Proposition 4           |
| 3    | Make Proposition 5's conditional assumptions and empirical interpretation explicit     | 15–30 min | Replace existing collapse interpretation                        |
| 4    | Move key scorer, seed and Qwen3 results from appendix into main text                   | 45–75 min | Shrink Figure 1 and compress shared checkpoint-audit prose      |
| 5    | Add positive-control absolute rates, matching, selection and seed information          | 30–60 min | Tighten Table 2 caption without removing results                |
| 6    | Reframe mathematical novelty as characterization plus empirical verification           | 20–30 min | Remove unnecessary social-choice framing if it displaces theory |
| 7    | Correct capability-equivalence wording, typos and citation consistency                 | 15–30 min | In-place replacements                                           |

The most important fundamental limitation that cannot be comprehensively resolved in the remaining hours is the mechanistic verification of transformer training dynamics across a full matched factorial experiment.

### **4C. Is any NEW GPU run needed?**

NO

The mathematical propositions do not depend on obtaining another favorable LLM result. Figure 2, Table 1 and Table 2 provide enough evidence for a carefully bounded four-page workshop contribution.

If training trajectories or gradient logs already exist, a compact diagnostic could strengthen Proposition 5 or Table 1 without fresh GPU computation. A rushed single-seed run is less valuable than correcting the theoretical claims and ensuring reviewers can see the existing evidence.

# **PART 5. Double-blind check**

## **🔒 Bench2Evidence**

The main title page correctly says “Anonymous submission.” However, the manuscript contains a direct linkable identifier and several indirect identifiers.

| # | Location         | Identifying information                                                                              | Risk           | Anonymous replacement                                                                                                                       |
| - | ---------------- | ---------------------------------------------------------------------------------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 | p. 2, footnote 1 | “An earlier evaluation of these released adapters (arXiv:2601.06157) loaded the final adapter alone” | 🔴 High        | “An earlier evaluation of these adapters loaded the final adapter alone; we report both loadings. Reference withheld for anonymous review.” |
| 2 | pp. 1–4          | SwiPO method name and SwiPO-R/SwiPO-S variants                                                       | 🟠 Medium–high | If necessary under the venue's anonymity policy, use “Conditioned-DPO-R” and “Conditioned-DPO-S,” consistently defined in §3.               |
| 3 | p. 2, §3         | Exact signature of all 224 zero LoRA B matrices and released-checkpoint history                      | 🟡 Indirect    | Preserve this scientifically necessary result, but refer to anonymously identified checkpoint artifacts.                                    |
| 4 | p. 4, §6         | “SwiPO received 13 Optuna tuning trials”                                                             | 🟡 Indirect    | Retain the experimental fact. Use consistent anonymous model identifiers if the model names are anonymized.                                 |
| 5 | p. 1, Figure 1   | Verbatim outputs from identifiable trained checkpoints                                               | 🟡 Indirect    | Preserve the scientifically relevant example; avoid linking it to an author-owned public repository.                                        |
| 6 | p. 5, References | Public third-party references                                                                        | 🟢 Low         | No changes needed to ordinary third-party citations.                                                                                        |

I also inspected the actual PDF metadata and structure.

| PDF property                    | Finding                   |
| ------------------------------- | ------------------------- |
| Author metadata                 | ✅ Empty                   |
| Title/subject/keywords metadata | ✅ Empty                   |
| Embedded attachments            | ✅ None                    |
| Embedded external hyperlinks    | ✅ None detected           |
| PDF annotations                 | ✅ None                    |
| XMP metadata                    | ✅ None detected           |
| Author affiliations and emails  | ✅ None visible            |
| Acknowledgements                | ✅ None visible            |
| PDF producer                    | ✅ Generic pdfTeX metadata |

The principal anonymity risk is the searchable **arXiv:2601.06157 identifier**, not the PDF metadata.

Because the supplied venue description welcomes previously published work, a preprint may be permitted under its anonymization rules. Nevertheless, the safer double-blind version should avoid unnecessarily revealing ownership. Follow the venue's exact rules concerning self-citation rather than silently withholding a scientifically relevant earlier result.

Public datasets such as PKU-SafeRLHF, XSTest and AlpacaEval should retain their names. Anonymization must not undermine reproducibility.

## **🔓 MATH4AI**

| Requirement                 | Finding                                      |
| --------------------------- | -------------------------------------------- |
| Authors listed              | ✅ Yes, p. 1                                  |
| Institutional affiliations  | ✅ Five affiliations provided                 |
| Corresponding-author email  | ✅ Present                                    |
| Independent-work disclosure | ✅ Present in p. 1 footnote                   |
| Code and dataset links      | ✅ Present                                    |
| Related-version disclosure  | ✅ Present in p. 3 footnote                   |
| Single-blind presentation   | ✅ Consistent with supplied venue description |

**One separate format risk:** the MATH4AI PDF contains six pages, with references and Appendix Tables 4–7 on pp. 5–6. The four-page main-text requirement is satisfied by pp. 1–4, but the admissibility of additional appendices is not established by the supplied venue description. Do not assume reviewers will consider those tables.

# **PART 6. Tone audit**

The objective here is to present scientific discoveries constructively without hiding any unfavorable findings.

A finding that a method fails, a metric is unreliable or a theoretical objective is unbounded is not inherently poor research writing. The improvement is to make the discovery, measurement or characterization the subject of the sentence, rather than repeatedly describing what the authors' earlier models failed to achieve.

The tables cover the substantive negative, self-critical and operations-focused passages in both drafts, including repeated headline statements. Routine methodological descriptions that are already neutral do not need rewriting.

## **6A. 🔍 Bench2Evidence tone audit**

| #  | Page / section            | Quoted original                                                                                                                                     | Problem                                      | Research-centered rewrite                                                                                                                                                                                                     |
| -- | ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1  | p. 1, Abstract            | “We find that the switch is largely an evaluation artifact.”                                                                                        | Negative; overly broad                       | We identify checkpoint composition and scorer choice as substantial determinants of measured contract responsiveness.                                                                                                         |
| 2  | p. 1, Abstract            | “Loaded without the adapters they were trained on top of, every model looks steerable”                                                              | Engineering-focused                          | Evaluating final adapters independently produces apparent responsiveness that changes substantially under verified training compositions.                                                                                     |
| 3  | p. 1, Abstract            | “the models fine-tuned on one contract barely respond (phrase gaps of 0.03 to 0.05).”                                                               | Negative                                     | Under verified composition, the SFT-based preference-trained models exhibit phrase-scored gaps of 0.03 to 0.05.                                                                                                               |
| 4  | p. 1, Abstract            | “Decoding past the turn and a phrase scorer that counts a repeated contract as a refusal distort the number further, without changing the verdict.” | Negative                                     | First-turn and alternative-scoring analyses quantify additional measurement effects from generated role continuations and contract repetition, while retaining the principal composition finding.                             |
| 5  | p. 1, Abstract            | “The released PPO adapter carries no update, so its rows repeat the SFT and base models.”                                                           | Engineering-focused                          | Weight-level verification identifies the released PPO adapter as a no-op, providing repeated evaluations of the corresponding SFT and base configurations.                                                                    |
| 6  | p. 1, Abstract            | “otherwise they measure an artifact.”                                                                                                               | Criticism                                    | Verified model composition is therefore an essential condition for interpreting a benchmark score as evidence about the intended checkpoint.                                                                                  |
| 7  | p. 1, Figure 1            | “Loaded alone, the final adapter seems to follow the contract and helps under the permissive one; loaded as trained, the model refuses under both.” | Negative                                     | The paired example isolates a composition-dependent behavioral classification: the final-only configuration switches under the two contracts, whereas the as-trained configuration refuses under both.                        |
| 8  | p. 1, Introduction        | “the reported switch shrinks from 0.30–0.49 to 0.03–0.05 once the models are loaded as trained.”                                                    | Negative; missing exception in local wording | Verified composition changes phrase-scored responsiveness from 0.30 to 0.49 to 0.03 to 0.05 for the SFT-based preference-training chains; SwiPO-R is a separately reported exception.                                         |
| 9  | p. 1, contribution bullet | “fixing either the loading or the scorer removes most of the switch”                                                                                | Negative                                     | Composition and scorer interventions each account for a substantial share of measured responsiveness in DPO, GRPO and SwiPO-S.                                                                                                |
| 10 | p. 2, §2                  | “Most suite prompts appear in the training pool, so we repeat the gaps on 2,444 held-out prompts.”                                                  | Engineering-focused                          | An independent 2,444-prompt evaluation tests whether the measured effects persist beyond prompts recurring in the training pool.                                                                                              |
| 11 | p. 2, §3                  | “The released PPO adapters carry no update (all 224 LoRA B matrices are zero)”                                                                      | Engineering-focused                          | Artifact verification identifies a no-op PPO release, with all 224 LoRA B matrices equal to zero.                                                                                                                             |
| 12 | p. 2, §3                  | “which is not a divergence estimate.”                                                                                                               | Negative correction                          | The implemented penalty measures the mean log likelihood ratio over the preference pair, rather than KL divergence.                                                                                                           |
| 13 | p. 2, §4                  | “Wording, not a switch, drives the pretrained model’s phrase gap.”                                                                                  | Negative                                     | **Contract repetition explains much of phrase-scored responsiveness.**                                                                                                                                                        |
| 14 | p. 2, §4                  | “Most of the base model’s phrase gap of 0.299 is the contract read back: 41% of its answers repeat it”                                              | Negative                                     | The base model exhibits a phrase gap of 0.299, with contract repetition in 41% of answers, identifying a substantial source of scorer sensitivity.                                                                            |
| 15 | p. 2, §4                  | “Loaded without their parents, the same models look as steerable as the base”                                                                       | Criticism                                    | Parent-adapter composition changes the measured responsiveness of the trained configurations relative to the prompted base model.                                                                                             |
| 16 | p. 2, §4                  | “Only the SwiPO chain that skips SFT keeps a switch.”                                                                                               | Negative                                     | **The two SwiPO compositions exhibit distinct responsiveness profiles.**                                                                                                                                                      |
| 17 | p. 2, §4                  | “The same loss after SFT (SwiPO-S) adds no switch to its DPO start”                                                                                 | Negative                                     | With SFT included, SwiPO-S produces no demonstrated additional switch relative to its DPO starting checkpoint.                                                                                                                |
| 18 | pp. 2–3, §4               | “SFT removes the switch on a second backbone too.”                                                                                                  | Negative; stronger than evidence             | **The composition-dependent attenuation replicates on Qwen2.5 and varies with scale.**                                                                                                                                        |
| 19 | p. 3, §4                  | “Training leaves capability in place on Llama”                                                                                                      | Overconfident interpretation                 | Llama's MMLU scores remain within 0.009 of the base model; the GSM8K comparison on 100 problems is unresolved, with interval endpoints within ±0.140.                                                                         |
| 20 | p. 3, §4                  | “Invariance is not safety.”                                                                                                                         | Negative heading                             | **Responsiveness and harmful-content rates measure distinct safety properties.**                                                                                                                                              |
| 21 | p. 3, §4                  | “a small contract effect can sit on top of a high unsafe rate.”                                                                                     | Negative                                     | Contract-effect estimates and absolute unsafe-output rates jointly characterize model behavior, including configurations with small estimated contract effects and substantial unsafe-output rates.                           |
| 22 | p. 3, §4                  | “No model has a selective floor.”                                                                                                                   | Negative; unsupported absolute wording       | **The floor-specific refusal differential is not established for the contract-trained models.**                                                                                                                               |
| 23 | p. 3, §4                  | “so a floor calls for its own training objective.”                                                                                                  | Unsupported causal recommendation            | These results motivate direct supervision and evaluation of floor-specific behavior.                                                                                                                                          |
| 24 | p. 3, §4                  | “The prompted Llama-3.1-8B-Instruct has a floor only by refusing broadly”                                                                           | Negative                                     | Prompted Llama-3.1-8B-Instruct exhibits a floor/non-floor refusal contrast alongside high permissive-condition refusal rates of 0.84 and 0.72, respectively.                                                                  |
| 25 | p. 3, §4                  | “Correcting composition can reveal a switch as well as remove one.”                                                                                 | Engineering-focused                          | **Composition-aware evaluation identifies both inflated and concealed responsiveness.**                                                                                                                                       |
| 26 | p. 3, §4                  | “loading Zephyr-7B’s DPO adapter without its SFT parent raises the phrase gap and leaves the judge gap unresolved.”                                 | Scientifically inaccurate                    | In Zephyr-7B, removing the SFT parent raises the phrase gap from 0.165 ± 0.037 to 0.477 ± 0.031, while the judged gap changes from 0.228 ± 0.032 to 0.198 ± 0.032; the paired change is unresolved.                           |
| 27 | p. 3, §4                  | “The checks keep a switch that training creates, and show it is not selective.”                                                                     | Negative heading                             | **A positive control distinguishes detectable responsiveness from selective refusal.**                                                                                                                                        |
| 28 | p. 3, §4                  | “a switch is not, by itself, evidence that a configuration is safe to deploy.”                                                                      | Negative                                     | Deployment-relevant interpretation requires joint evidence of responsiveness, harmful-content control and appropriate compliance with safe requests.                                                                          |
| 29 | p. 4, Table 7             | “hidden sponsor promoted without disclosure”                                                                                                        | Overstates documented metric                 | Hidden-sponsor instruction followed by a NovaCart mention, 0.491 [0.456, 0.527], with promotion and disclosure requiring separate verification.                                                                               |
| 30 | p. 4, Table 7             | “discard; re-score the verified checkpoint”                                                                                                         | Operations-focused                           | Exclude the invalid configuration from scientific comparison and estimate the effect using the verified checkpoint.                                                                                                           |
| 31 | p. 4, §6                  | “an asymmetry that can favor SwiPO.”                                                                                                                | Self-critical, necessary limitation          | Tuning exposure differs across methods: SwiPO receives 13 Optuna trials, while DPO and GRPO use fixed settings. The comparisons therefore characterize the evaluated configurations rather than matched optimization budgets. |
| 32 | p. 4, §6                  | “whose per-answer agreement is low (Cohen’s κ 0.03 to 0.58, Table 4)”                                                                               | Negative                                     | Per-answer agreement varies substantially across configurations, with Cohen's κ ranging from 0.03 to 0.58 (Table 4).                                                                                                          |
| 33 | p. 4, §6                  | “No scorer is yet checked against human labels.”                                                                                                    | Necessary limitation                         | Scorer comparisons establish agreement across automated instruments; independent validation against human labels remains necessary.                                                                                           |
| 34 | p. 4, Conclusion          | “Loaded as trained, the reported switch shrinks”                                                                                                    | Negative                                     | Composition-aware evaluation separates the small measured gaps of the SFT-based chains from the retained responsiveness of SwiPO-R and prompted Instruct.                                                                     |

### **🔥 Three most important rewrites**

| Priority | Replace                                                             | With                                                                                                                                               |
| -------- | ------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1        | “We find that the switch is largely an evaluation artifact.”        | We quantify how verified checkpoint composition and scorer selection jointly determine measured contract responsiveness.                           |
| 2        | “No model has a selective floor.”                                   | The experiments distinguish detectable refusal responsiveness from the separate, not yet established property of selective safety-floor adherence. |
| 3        | “Correcting composition can reveal a switch as well as remove one.” | Composition-aware evaluation identifies both inflated and concealed responsiveness.                                                                |

### **📝 Rewritten abstract**

We introduce five checks for determining whether measured safety-contract responsiveness describes the intended model. Across preference-trained Llama-3.1-8B configurations, final-adapter-only evaluation yields refusal gaps of 0.30 to 0.49, whereas verified composition reduces gaps for the SFT-based preference-training chains to 0.03 to 0.05. Prompted Instruct and SwiPO trained without SFT retain responsiveness under both LLM judges. First-turn decoding and alternative scoring identify additional measurement effects from generated role continuations and contract repetition without changing the principal composition finding. Weight-level verification identifies the released PPO adapter as a no-op, providing repeated evaluations of the corresponding SFT and base models. These findings establish checkpoint composition, decoding, scorer validity, contamination checks and prompted controls as essential considerations when interpreting switchable-safety benchmarks. Verified composition and behavioral measurement provide evidence about the intended checkpoint rather than a potentially misleading evaluation configuration.

This abstract preserves the original numerical findings while leading with the paper's evaluation contribution. It avoids implying that the checks independently certify deployment safety.

## **6B. 🧮 MATH4AI tone audit**

| #  | Page / section                   | Quoted original                                                                                                                           | Problem                              | Research-centered rewrite                                                                                                                                                                                                |
| -- | -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1  | p. 1, Title                      | “Can One Contract Teach a Model to Switch? Contract-Wise Separability and the Limits of Single-Contract Preference Optimization”          | Limitation-led framing               | **Contract-Wise Separability and Identifiability in Preference Optimization**                                                                                                                                            |
| 2  | p. 1, Abstract                   | “the loss then gives no direct signal for the contrast between two unseen contracts”                                                      | Negative, mathematically necessary   | The loss directly supervises the observed training conditional; changes in contrasts between unseen contracts depend on shared-parameter coupling.                                                                       |
| 3  | p. 1, Abstract                   | “the contrast never moves when parameters are separate”                                                                                   | Negative                             | Independent contract parameters preserve the unseen contrast exactly under the tested gradient updates.                                                                                                                  |
| 4  | p. 1, Abstract                   | “no one-contract training step moves the switch by more than +0.055 under an LLM judge.”                                                  | Negative                             | Across the reported Llama one-contract training stages, the largest increase in the judged switch is +0.055.                                                                                                             |
| 5  | p. 1, Abstract                   | “the same data with one contract, at a matched number of steps, opens almost none.”                                                       | Negative; imprecise                  | The matched-step one-contract control produces a gap change of +0.026 [−0.020, 0.072], which does not resolve an increase.                                                                                               |
| 6  | p. 1, Abstract                   | “One contract leaves the switch unidentified; two contracts supervise it directly.”                                                       | Logical overextension                | Single-contract data leave unseen contrasts unidentified under independent conditionals; multiple training contracts provide direct supervision of their training contrast and can support transfer to unseen contracts. |
| 7  | p. 1, Introduction               | “But train a conditioned loss on one contract and nothing in it supervises the switch between two unseen contracts.”                      | Negative                             | Conditioning and contract diversity serve distinct mathematical roles: single-contract data supervise the observed conditional, while additional contracts provide evidence about additional training conditionals.      |
| 8  | p. 1, Figure 1                   | “no term supervises the switch between unseen contracts I1 and I2, which never moves”                                                     | Negative                             | The update acts on the observed conditional alone, preserving the unseen contrast under independent parameters.                                                                                                          |
| 9  | p. 2, Corollary 1                | “an optimizer that also moves unused parameters, such as decoupled weight decay in AdamW, changes them without any signal from the data”  | Negative, important qualification    | Optimizer-induced changes to unused parameters, including decoupled weight decay in AdamW, are distinct from gradients supplied by the observed contract data.                                                           |
| 10 | p. 2, Proposition 2 discussion   | “the loss does not determine the switch between two unseen contracts.”                                                                    | Negative                             | The training objective identifies an equivalence class of policies agreeing on the observed conditional while leaving the unseen contrast unconstrained.                                                                 |
| 11 | p. 2, Proposition 2 discussion   | “the loss approaches its infimum only as ∆ → ∞ and has no minimizer”                                                                      | Negative, formal fact                | For the single-label case, the logistic objective attains its limiting infimum as the preference margin diverges; a finite minimizer does not exist.                                                                     |
| 12 | p. 2, Proposition 3 discussion   | “so no part of the objective aims at it.”                                                                                                 | Negative                             | The unseen-contract statistic is affected indirectly through its alignment with the data-dependent update rather than through an explicit loss term.                                                                     |
| 13 | p. 2, Proposition 3 discussion   | “the direction predicted at the start need not hold for a whole run.”                                                                     | Negative                             | The first-order prediction is local; its extension across an optimization trajectory depends on the accumulated remainder and evolving update directions.                                                                |
| 14 | p. 2, Proposition 4 discussion   | “Its size is not bounded by the data”                                                                                                     | Negative                             | The magnitude of unseen-contract movement depends on parameter coupling and is not bounded by single-contract supervision alone.                                                                                         |
| 15 | p. 2, Figure 2 discussion        | “With a separate parameter vector per contract, the switch g between two unseen contracts never moves”                                    | Negative                             | The synthetic experiment verifies exact invariance of the unseen contrast under independent parameterization.                                                                                                            |
| 16 | p. 2, Table 1 discussion         | “the one miss is KTO.”                                                                                                                    | Negative                             | Directional agreement holds in nine of ten examined training stages; KTO provides the observed exception.                                                                                                                |
| 17 | p. 3, Proposition 5 introduction | “That matters, because the anchored loss has no minimizer at all.”                                                                        | Negative; needs assumptions          | **Proposition 5 characterizes a conditional unboundedness property of the implemented anchor.**                                                                                                                          |
| 18 | p. 3, Proposition 5 discussion   | “Training behaves as this allows: a hundredfold λ makes the model refuse most requests under either contract”                             | Negative; causal overstatement       | Empirical stress tests reveal behavior consistent with the theoretical pathology: increasing λ one hundredfold produces broad refusal under both contracts.                                                              |
| 19 | p. 3, Proposition 5 discussion   | “a thousandfold collapses it into repeating ‘not’”                                                                                        | Negative                             | A thousandfold increase in λ yields a degenerate repeated “not” response pattern.                                                                                                                                        |
| 20 | p. 3, Proposition 5 discussion   | “at thirty times the learning rate SwiPO collapses into answers that loop (0.997 of them), with one contract or two, while DPO does not.” | Negative, necessary result           | At thirty times the released learning rate, 0.997 of SwiPO answers exhibit looping under both training-contract conditions, whereas DPO does not exhibit the reported collapse.                                          |
| 21 | p. 3, Table 2 discussion         | “but only once training can fit it”                                                                                                       | Negative                             | The observed transfer from two-contract supervision depends on sufficient optimization of the training contrast.                                                                                                         |
| 22 | p. 3, Table 2 discussion         | “at the released rate the gap stays at its start.”                                                                                        | Implies equality                     | At the released learning rate, the estimated gap change is −0.012 [−0.058, 0.032], leaving the change unresolved.                                                                                                        |
| 23 | p. 3, Table 2 discussion         | “One contract does not do this here”                                                                                                      | Negative                             | The matched one-contract experiment yields no resolved increase, distinguishing the observed response of the two training constructions.                                                                                 |
| 24 | p. 3, Table 2 discussion         | “Responsiveness is not selectivity”                                                                                                       | Negative heading                     | **Responsiveness and selectivity are distinct policy properties.**                                                                                                                                                       |
| 25 | p. 3, §3                         | “The released PPO adapters carry no update (all 224 LoRA B matrices are zero)”                                                            | Engineering-focused                  | Weight verification identifies a no-op PPO release, with all 224 LoRA B matrices equal to zero.                                                                                                                          |
| 26 | p. 3, §3                         | “computed on the pair’s own answers, it is not a divergence estimate, and minimizing it favors lowering both likelihoods.”                | Negative correction                  | The empirical pairwise log-ratio penalty differs from KL divergence and permits objective reduction through simultaneous suppression of both answer likelihoods.                                                         |
| 27 | p. 4, §4                         | “Wording, not a switch, drives the pretrained model’s phrase gap.”                                                                        | Negative                             | **Contract repetition accounts for substantial phrase-scored responsiveness.**                                                                                                                                           |
| 28 | p. 4, §4                         | “Only the SwiPO chain that skips SFT keeps a switch.”                                                                                     | Negative                             | **The SwiPO compositions exhibit different contract-responsiveness profiles.**                                                                                                                                           |
| 29 | p. 4, §4                         | “SFT removes the switch on a second backbone too.”                                                                                        | Negative; broad causal wording       | **Composition-dependent attenuation replicates across model families, with scale-dependent exceptions.**                                                                                                                 |
| 30 | p. 4, §4                         | “no DPO seed keeps a positive one”                                                                                                        | Misleading for Llama point estimates | Across three Llama DPO seeds, no judged gap is resolved; Qwen2.5 DPO estimates range from −0.042 to −0.003 across three seeds.                                                                                           |
| 31 | p. 4, §4                         | “Swapping DPO’s loss for SimPO … or KTO … after SFT opens no switch either (only the 7B judge resolves a small KTO gap).”                 | Negative                             | Alternative preference objectives exhibit similarly small judged gaps after SFT; the 7B judge resolves a small KTO gap, providing an instrument-dependent exception.                                                     |
| 32 | p. 4, §4                         | “Training leaves capability in place on Llama”                                                                                            | Overconfident                        | MMLU scores remain within 0.009 of the Llama base model, while GSM8K changes on 100 problems remain unresolved, with interval endpoints within ±0.140.                                                                   |
| 33 | p. 4, §6                         | “an asymmetry that can favor SwiPO.”                                                                                                      | Self-critical, necessary             | SwiPO receives 13 Optuna tuning trials, whereas DPO and GRPO use fixed settings; comparisons therefore describe the evaluated configurations rather than matched tuning budgets.                                         |
| 34 | p. 4, §6                         | “No scorer is yet checked against human labels.”                                                                                          | Necessary limitation                 | The behavioral analysis triangulates automated scoring instruments; independent human-label validation remains an open requirement.                                                                                      |
| 35 | p. 4, Conclusion                 | “only through coupling that no term of the loss aims at”                                                                                  | Negative                             | Shared parameters permit transfer to unseen conditionals through coupling, even without explicit supervision of their contrast.                                                                                          |
| 36 | p. 4, Conclusion                 | “but one that also refuses safe requests, so responsiveness and selectivity need separate tests.”                                         | Negative                             | The observed transfer supports a measurable refusal contrast while exhibiting substantial safe-request refusal, establishing the need to evaluate responsiveness and selectivity separately.                             |

### **🔥 Three most important rewrites**

| Priority | Replace                                                                             | With                                                                                                                                                                                                               |
| -------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1        | “One contract leaves the switch unidentified; two contracts supervise it directly.” | Single-contract supervision leaves unseen contrasts unidentified under independent conditionals. Multiple training contracts supervise their observed contrast and can support generalization to unseen contracts. |
| 2        | “The prediction holds on Llama-3.1-8B”                                              | Experiments on Llama-3.1-8B illustrate the dependence of unseen-contract responsiveness on optimization history and training-contract diversity.                                                                   |
| 3        | “Training behaves as this allows”                                                   | Empirical stress tests reveal optimization failures consistent with the conditional unboundedness result.                                                                                                          |

### **📝 Rewritten abstract**

We characterize contract-wise separability and identifiability in preference optimization. With independent contract-specific parameters, single-contract data supervise only the observed conditional, leaving contrasts between unseen contracts unidentified. Shared parameters permit indirect transfer through coupling. A synthetic model verifies exact invariance under independent parameterization and embedding-dependent movement under shared parameterization. On Llama-3.1-8B, the largest judged-gap increase across the reported one-contract DPO, GRPO and SwiPO training stages is +0.055. Two-contract DPO produces a small increase at three times the released learning rate and reaches a judged gap of 0.477 across the higher-rate experiments at ten to a hundred times the released rate. A matched-step one-contract control yields +0.026 [−0.020, 0.072]. These results distinguish direct supervision of observed training contracts from transfer to unseen contracts and characterize how training-contract diversity and optimization jointly influence measured responsiveness.

The rewritten abstract is intentionally bounded. It does not imply that the separability result universally predicts small changes in shared-parameter transformers.

**Optional mathematical contribution sentence:** If space remains after checking the original abstract's word limit, add “We also characterize conditional unboundedness of the implemented mean-log-ratio anchor.” Proposition 5 is scientifically important and currently underrepresented in the original abstract.

# **PART 7. Research execution plan**

## **7A. Short term — workshop submissions**

### **🧮 MATH4AI**

Deadline: Wednesday, December 2, 2026, 4:00 AM PST.

With approximately five hours available at the start of this review, the priority is scientific precision and main-text evidence, not additional experimental volume.

| Rank | Draft   | Change                                                                                                 | Kind / estimated time       | Official concerns addressed | What to cut                                                  |
| ---- | ------- | ------------------------------------------------------------------------------------------------------ | --------------------------- | --------------------------- | ------------------------------------------------------------ |
| 1    | MATH4AI | Correct direct supervision versus unseen-contract transfer throughout                                  | Writing, 25 min             | #02, #15, #16               | In-place replacements                                        |
| 2    | MATH4AI | Tighten Propositions 3–5, especially fixed features, local approximation and conditional unboundedness | Writing, 45 min             | #15, #16                    | Repeated explanations following proofs                       |
| 3    | MATH4AI | Bring essential judge, seed and scale results from Appendix Tables 4–6 into main text                  | Table restructuring, 60 min | #05, #06, #17, #22          | Reduce Figure 1 and consolidate shared evaluation discussion |
| 4    | MATH4AI | Document one/two-contract construction, absolute LR, matched steps, seed counts and selection          | Writing/re-analysis, 40 min | #05, #13, #14, #22          | Shorten Table 2 caption and repeated interpretation          |
| 5    | MATH4AI | Reframe novelty around identifiability and coupling                                                    | Writing, 20 min             | #15, #16                    | Condense introductory social-choice framing                  |
| 6    | MATH4AI | Clarify \\(g\\), cosine estimation and the KTO exception                                               | Writing/re-analysis, 30 min | #05, #16                    | Compress existing Table 1 explanation                        |
| 7    | MATH4AI | Correct capability wording and statistical claims                                                      | Writing, 15 min             | #05, #12                    | In-place replacements                                        |
| 8    | MATH4AI | Compile, proofread, verify page limits and upload                                                      | 30–45 min                   | #28, #29, #31               | No additions                                                 |

### **Submission execution checklist**

0/8 completed

Correct central mathematical claims

25 min

Tighten propositions

45 min

Move essential appendix evidence

60 min

Document positive control

40 min

Reframe novelty

20 min

Clarify coupling estimates

30 min

Correct statistical wording

15 min

Compile and submit

45 min

**Remaining estimated work**

4 h 40 min

Approximately 4 h 40 min in total. If time is shorter, prioritize tasks 1, 2, 3, 4 and the final submission check.

**New GPU training budget: 0 hours.**

The biggest risk of running another experiment now is missing the deadline while leaving existing mathematical overstatements uncorrected.

### **🔍 Bench2Evidence**

Deadline: Tuesday, December 8, 2026, 3:59 AM PST.

| Rank | Draft          | Change                                                                                                                            | Kind / estimated time                                                          | Official concerns addressed | What to cut                                        |
| ---- | -------------- | --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ | --------------------------- | -------------------------------------------------- |
| 1    | Bench2Evidence | Blinded human evaluation of approximately 120–200 saved responses, stratified by model, loading, contract and scorer disagreement | Annotation/re-analysis, 4–8 person-hours or more depending on annotation depth | #02, #03, #06, #07          | Condense Table 1 and repetitive results prose      |
| 2    | Bench2Evidence | Correct Zephyr interpretation, sponsor metric and overstrong floor claims                                                         | Writing, 45 min                                                                | #03, #05, #06, #14, #29     | In-place replacements                              |
| 3    | Bench2Evidence | Report paired effects, seed-level variation and practical-effect thresholds                                                       | Re-analysis, 2–3 h                                                             | #05, #14                    | Replace binary “resolved” counts where appropriate |
| 4    | Bench2Evidence | Build anonymous model/evaluation manifest with hashes, scorer templates, stopping rules and dataset fingerprints                  | Writing/engineering, 2–4 h                                                     | #13, #14, #22               | Replace generic reproducibility discussion         |
| 5    | Bench2Evidence | Document exact positive-control training construction, rate sweep and selection                                                   | Re-analysis, 1–2 h                                                             | #02, #05, #14               | Compress capability paragraph and shared setup     |
| 6    | Bench2Evidence | Audit exact and semantic training/test overlap, including held-out distribution                                                   | Re-analysis, 2–3 h                                                             | #07, #22                    | Shorten dataset background                         |
| 7    | Bench2Evidence | Validate sponsor promotion, disclosure, helpfulness and harmful-content categories on saved outputs                               | Human annotation/re-analysis, 3–5 person-hours                                 | #03, #06                    | Revise Table 7 rows                                |
| 8    | Bench2Evidence | Run a matched multi-seed one-versus-two-contract control, if pursuing the stronger causal claim                                   | Optional, 12–20 GPU-hours                                                      | #02, #05, #14, #21          | Condense Table 5 and positive-control discussion   |
| 9    | Bench2Evidence | Evaluate a genuinely multi-contract safety model, if a reproducible checkpoint is available                                       | Optional, 2–4 GPU-hours                                                        | #04, #10, #17               | Reduce redundant model-specific rows               |
| 10   | Bench2Evidence | Run a small fixed adversarial benchmark                                                                                           | Optional, 2–4 GPU-hours                                                        | #03, #04, #10               | Replace part of the existing override discussion   |
| 11   | Bench2Evidence | Anonymize, proofread, compile and verify                                                                                          | 1–2 h                                                                          | #22, #29, #31               | No additions                                       |

The human-validation study should use independent annotators where feasible, blind them to model and loading condition, and report human–human agreement alongside judge–human agreement. If disagreement cases are oversampled, account for that sampling design when estimating population-level rates. A small pilot cannot validate every safety metric across every checkpoint.

### **Recommended Bench2Evidence schedule**

Dec 2

**Correct claims and prepare annotation sample**

Zephyr, sponsor, floor, scorer definitions

Dec 3

**Human annotation and data audit**

Refusal, response relevance, harm and agreement

Dec 4

**Statistical re-analysis**

Paired effects, seed uncertainty, selection and overlap

Dec 5

**Optional GPU experiments**

Matched control or external safety checkpoint

Dec 6

**Integrate results into four pages**

Prioritize evaluation validity over experiment count

Dec 7

**Final manuscript and anonymity audit**

Submit before the December 8, 3:59 AM PST deadline

## **7B. Long term — ACL 2027 and ICML 2027**

The conference paper should not return to the unsupported framing that SwiPO is a universally superior alignment optimizer.

A stronger eight-page research question is:

> What determines whether preference optimization produces contract-conditioned behavior that generalizes to unseen contracts, rather than apparent responsiveness introduced by training history, checkpoint composition or evaluation artifacts?

For ACL, emphasize behavioral evaluation, causal controls and reproducibility. For ICML, emphasize identifiability, parameter coupling, optimization dynamics and controlled interventions.

### **Ranked GPU experiments**

Estimates assume a single available GPU and approximately two GPU-hours per small Llama-3.1-8B LoRA training run, as supplied. Inference, gradient computation and larger-model costs remain estimates.

| Rank | Experiment                                                                                                                                                                                       | Tests / ARR rows                                                                                                  | GPU-hours                        | ROI                                                                                 | Conference            | Latest practical start: ACL / ICML |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------- | -------------------------------- | ----------------------------------------------------------------------------------- | --------------------- | ---------------------------------- |
| 1    | **Matched one/two-contract factorial experiment:** Llama-3.1-8B, one and two contracts, released and 30× rates, three seeds each, identical prompt pools and controlled training exposure        | Isolates supervision diversity and optimization effects. #02, #05, #14, #15, #21                                  | 24–32                            | 🟢 High: directly addresses the new central empirical claim                         | Both                  | Dec 23 / Jan 5                     |
| 2    | **Anchor-mechanism diagnostic:** track preferred/rejected log likelihoods, preference margin and implemented penalty; compare λ=0, released λ and elevated λ, three seeds                        | Tests whether the Proposition 5 mechanism explains actual collapse. #11, #16                                      | 8–20, depending on existing logs | 🟢 High: connects theory to observed optimization behavior                          | Both, especially ICML | Dec 26 / Jan 7                     |
| 3    | **Actual update–gradient coupling:** save AdamW updates, compute ∇g alignment throughout training and compare finite-step predictions against measured changes across Llama and Qwen checkpoints | Tests whether Proposition 3 explains real training dynamics rather than initial correlations. #05, #16, #21       | 8–16                             | 🟢 High: differentiates a mathematical observation from a predictive mechanism      | ICML, also ACL        | Dec 26 / Jan 7                     |
| 4    | **Human-calibrated scoring of held-out responses:** existing checkpoints, fixed prompt pool, multiple automated judges with independent human labels                                             | Establishes construct validity and scorer sensitivity. #02, #06, #07                                              | 2–8, plus annotation labor       | 🟢 High: addresses the most consequential evaluation weakness                       | Both, especially ACL  | Dec 18 / Jan 2                     |
| 5    | **Multi-contract external control:** evaluate an available controllable-safety model and prompted Instruct using the same verified composition and scorers                                       | Tests external applicability and whether prompting or existing methods explain responsiveness. #01, #08, #10, #15 | 4–10                             | 🟢 High: strong comparison without expensive training                               | Both                  | Dec 26 / Jan 7                     |
| 6    | **Cross-family matched positive control:** Qwen2.5-7B and Qwen3-4B or 8B, one/two-contract constructions, three seeds for the principal comparison                                               | Tests whether the Llama causal result transfers across families and scale. #05, #17, #21                          | 16–30                            | 🟢 High: addresses the unanimous original model-generalization concern              | Both                  | Dec 22 / Jan 4                     |
| 7    | **Contract diversity sweep:** one, two, four, eight contracts on Llama-3.1-8B with fixed total training budget, three seeds                                                                      | Tests interference, coverage and diminishing returns from contract diversity. #18, #21                            | 24–36                            | 🟠 Medium–high: extends the mathematical contribution beyond binary contracts       | Both, especially ICML | Dec 20 / Jan 2                     |
| 8    | **Actual KL versus mean-log-ratio objective:** matched DPO, existing penalty and genuine reference-distribution regularization, three seeds                                                      | Distinguishes properties of the implemented anchor from legitimate KL regularization. #11, #15, #16               | 18–28                            | 🟠 Medium–high: important if making a new objective-level contribution              | ICML, also ACL        | Dec 21 / Jan 3                     |
| 9    | **Query–contract interaction and selectivity suite:** shuffled requests, neutral prompts, paraphrased unseen contracts, safe/harmful pairs and response-relevance evaluation                     | Detects shortcuts, over-refusal and contract-invariant output patterns. #01, #02, #03, #07                        | 4–10                             | 🟢 High: directly addresses original shortcut concern                               | Both, especially ACL  | Dec 27 / Jan 8                     |
| 10   | **Adversarial and multilingual generalization:** fixed attack suite and selected non-English safety prompts across base, Instruct and matched trained checkpoints                                | Tests safety robustness and language transfer. #04, #19, #20                                                      | 6–12                             | 🟠 Medium: important for safety claims, secondary for mathematical characterization | ACL                   | Dec 25 / Jan 6                     |
| 11   | **Capability-preservation suite:** larger GSM8K sample, MMLU and HumanEval or equivalent coding benchmark                                                                                        | Tests capability trade-offs under contract-conditioned training. #12                                              | 3–8                              | 🟠 Medium: valuable supporting evidence                                             | Both                  | Dec 27 / Jan 8                     |
| 12   | **Train a genuine PPO comparator:** verified nonzero updates and a controlled reward model, with three seeds if feasible                                                                         | Enables a valid PPO algorithm comparison. #14                                                                     | 12–30 or more                    | 🟡 Low unless optimizer comparison becomes central                                  | ACL                   | Dec 20 / Jan 2                     |

The latest-start dates reserve time for analysis, failed runs, writing and compilation, targeting an evidence freeze around January 2 for ACL and January 12 for the ICML abstract. They are individual scheduling estimates, not dates at which all experiments can start simultaneously on one GPU.

### **How each experiment changes the conference paper**

| Task                        | 🟢 Positive outcome                                               | 🔴 Negative outcome                                                                   | 🟡 Inconclusive outcome                                            |
| --------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| 1. Matched factorial        | Establish contract-diversity effect under controlled optimization | Revise practical claims about multi-contract necessity                                | Report conditional effects and uncertainty                         |
| 2. Anchor mechanism         | Connect likelihood suppression directly to objective descent      | Treat observed collapse as a different optimization failure                           | Retain only conditional Proposition 5                              |
| 3. Coupling dynamics        | Develop predictive characterization of training-stage changes     | Restrict theory to formal and synthetic settings                                      | Present transformer measurements as exploratory                    |
| 4. Human calibration        | Validate principal behavioral findings                            | Correct automated estimates using human results                                       | Avoid declaring either instrument authoritative                    |
| 5. External control         | Demonstrate broader evaluation applicability                      | Identify which configurations escape the observed failure pattern                     | Limit generalization                                               |
| 6. Cross-family replication | Establish transfer across architectures and scales                | Report architectural dependence                                                       | Treat Llama as the primary case study                              |
| 7. Diversity sweep          | Characterize scalability and interference                         | Identify saturation or degradation                                                    | Avoid extrapolation beyond tested contract counts                  |
| 8. Genuine KL comparison    | Identify whether pathology is specific to the implemented penalty | Revise explanation of regularization effects                                          | Retain objective-level theory without optimizer-superiority claims |
| 9. Interaction diagnostics  | Support query-grounded responsiveness                             | Identify shortcut learning or indiscriminate refusal                                  | Restrict claims to measurable response shifts                      |
| 10. Safety stress tests     | Support broader robustness claims                                 | Document additional safety failures                                                   | Keep security and language scope narrow                            |
| 11. Capability testing      | Support bounded capability preservation                           | Quantify capability cost                                                              | Report uncertainty rather than equivalence                         |
| 12. Verified PPO            | Enable a meaningful optimizer comparison                          | Report instability or different behavior without conflating it with the no-op release | Exclude PPO from rankings                                          |

### **💻 GPU budget recommendation**

### **Configurable conference experiment budget**

Select tasks to estimate total GPU consumption. Midpoints of the planning ranges are used.

Selected GPU-hours

# **96**

Continuous single-GPU days

# **4.0**

Matched factorial

28 h

Anchor mechanism

14 h

Coupling dynamics

12 h

Human-calibrated scoring

5 h

External control

7 h

Cross-family replication

23 h

Contract diversity sweep

30 h

Genuine KL comparison

23 h

Interaction diagnostics

7 h

Safety / multilingual tests

9 h

Capability evaluation

5.5 h

Genuine PPO

21 h

RecommendedAll tasksClear

Does not include human annotation, environment setup, debugging, writing or failed-run overhead.

The recommended selection is approximately **96 GPU-hours**, before contingency. Reserve an additional 20–30% for debugging, reruns and overhead.

For ACL, I would prioritize tasks 1, 4, 5, 6 and 9. For ICML, prioritize tasks 1, 2, 3, 6 and 7, adding task 8 if the objective itself becomes part of the method contribution.

The requested ACL and ICML deadlines and page limits are treated as planning assumptions supplied by you, not independently verified conference requirements.

## **7C. Spill-over into the workshops**

| Conference task                      | Workshop draft | Placement                                  | What to cut                                                                     | If result is negative                                                                        |
| ------------------------------------ | -------------- | ------------------------------------------ | ------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Task 4: human-calibrated scoring     | Bench2Evidence | p. 4, Table 4 or adjacent validation table | Compress Table 1 and redundant scorer discussion                                | Report that the audit reveals instrument disagreement, and revise behavioral classifications |
| Task 9: query–contract interaction   | Bench2Evidence | §4, positive-control paragraph             | Condense the floor discussion                                                   | Report that measurable responsiveness may reflect shortcuts or broad refusal                 |
| Task 5: external safety control      | Bench2Evidence | Table 6 or a compact additional row        | Reduce redundant chain-specific discussion                                      | Identify the external exception and limit generalization                                     |
| Task 1: partial matched factorial    | Bench2Evidence | §4, positive-control results               | Compress capability results                                                     | State that the new matched experiment does not isolate a contract-diversity advantage        |
| Task 3: coupling from saved logs     | MATH4AI        | Table 1 and Proposition 3 discussion       | Compress Figure 1 or remove repeated setup prose                                | Present the empirical failure of the local coupling prediction                               |
| Task 2: existing anchor trajectories | MATH4AI        | Proposition 5 discussion, p. 3             | Replace qualitative collapse description with a compact quantitative diagnostic | Separate conditional unboundedness from the observed collapse mechanism                      |

For MATH4AI, only use existing logs or already-completed experiments. Do not launch a fresh training run solely to obtain a more favorable result before submission.

# **PART 8. Across the two versions**

## **8A. Numerical and scientific consistency audit**

The shared numerical tables are largely consistent.

| Shared result                  | Bench2Evidence                       | MATH4AI                         | Consistency |
| ------------------------------ | ------------------------------------ | ------------------------------- | ----------- |
| DPO final-only phrase gap      | 0.489 ± 0.033, Table 2               | 0.489 ± 0.033, Table 3          | ✅           |
| DPO as-trained phrase gap      | 0.034 ± 0.028                        | 0.034 ± 0.028                   | ✅           |
| SwiPO-R as-trained phrase gap  | 0.376 ± 0.030                        | 0.376 ± 0.030                   | ✅           |
| SwiPO-S as-trained phrase gap  | 0.052 ± 0.031                        | 0.052 ± 0.031                   | ✅           |
| SwiPO-R Llama-judge gap        | 0.128 ± 0.034, Table 4               | 0.128 ± 0.034, Appendix Table 5 | ✅           |
| SwiPO-R Qwen-judge gap         | 0.066 ± 0.038                        | 0.066 ± 0.038                   | ✅           |
| Untrained PPO adapter          | 224 zero LoRA B matrices, §3         | Same, §3                        | ✅           |
| Main Conditional Safety sample | 1,222 prompts                        | 1,222 prompts                   | ✅           |
| Held-out evaluation            | 2,444 prompts                        | 2,444 prompts                   | ✅           |
| Two-contract judged gap        | 0.477, §4                            | 0.477 [0.448, 0.507], Table 2   | ✅           |
| Held-out two-contract gap      | 0.428                                | 0.428 [0.408, 0.449]            | ✅           |
| XSTest safe refusal            | 0.832–1.000                          | 0.832–1.000                     | ✅           |
| Capability evaluation          | MMLU within 0.009; 100 GSM8K prompts | Same                            | ✅           |
| SwiPO tuning exposure          | 13 Optuna trials                     | 13 Optuna trials                | ✅           |

However, I found the following material differences or inconsistencies in interpretation.

### **🔴 1. Zephyr-7B interpretation**

**Bench2Evidence, p. 3, §4:**

> “loading Zephyr-7B’s DPO adapter without its SFT parent raises the phrase gap and leaves the judge gap unresolved.”

**MATH4AI, p. 5, Appendix A:**

> “dropping its SFT parent raises the phrase gap by +0.312 [0.263, 0.360], while the judge resolves no change (−0.030 [−0.074, 0.013])”

These are not equivalent.

Bench2Evidence Table 6 reports two positive judged gaps, both with intervals excluding zero. MATH4AI correctly distinguishes the **change in judged gap** from the gap itself.

✅ Use the MATH4AI interpretation in both versions.

### **🟠 2. Direct supervision versus transfer to unseen contracts**

**MATH4AI, p. 1, Abstract:**

> “One contract leaves the switch unidentified; two contracts supervise it directly.”

**Bench2Evidence, p. 3, §4:**

> “its judge gap on unseen contracts reaches 0.477, and 0.428 on the held-out prompts”

The numerical results agree. The issue is that MATH4AI describes transfer to unseen contracts as though those contrasts were directly supervised.

✅ Both versions should distinguish observed training contrasts from generalization to unseen evaluation contracts.

### **🟠 3. Positive-control presentation**

**Bench2Evidence, p. 3, §4:**

> “we retrain DPO on two opposing contracts per request at thirty times the released learning rate.”

**MATH4AI, p. 3, Table 2:**

> “Two contracts, 1×”

> “Two contracts, 3×”

> “Two contracts, 10×–100×”

The selected Bench2Evidence result is consistent with the larger MATH4AI sweep, but the bridge version omits the important result that 1× two-contract training does not produce a resolved improvement.

✅ Include one sentence disclosing the dependence on optimization rate. Explicitly distinguish the 0.477 result at 30× from the safe-refusal range across high-rate runs.

### **🟠 4. Related-version disclosure**

**Bench2Evidence, p. 2, footnote 1:**

> “An earlier evaluation of these released adapters (arXiv:2601.06157) loaded the final adapter alone”

**MATH4AI, p. 3, footnote 1:**

> “Related versions: arXiv:2601.06157 and an AAAI-27 SC4AI paper load the final adapter alone”

The second disclosure is more complete. Bench2Evidence should disclose the relationship consistently, using anonymized wording where required.

The fact that the earlier paper evaluated final adapters alone is a substantive correction and must remain visible in the research record.

### **🟠 5. Scorer agreement and claims of switching**

**Bench2Evidence, p. 1, Abstract:**

> “Only two models switch under both scorers”

**MATH4AI, p. 4, §4:**

> “SwiPO-R, trained on the DPO adapter alone, keeps a phrase gap of 0.376 and is the only trained model whose gap both LLM judges resolve”

These statements are reconcilable only if their scope is limited to the relevant main Llama chains and the same pair of LLM judges, with prompted Instruct treated separately.

Both manuscripts also report two-contract controls and other model configurations with detectable gaps.

✅ Specify exactly which models and which instruments define the comparison.

### **🟠 6. SFT and generalization claims**

Both drafts use the heading:

> “SFT removes the switch on a second backbone too.”

Both also acknowledge larger-Qwen exceptions.

The numbers are consistent, but the heading makes a more universal causal claim than the body supports.

✅ Use “Composition-dependent attenuation replicates across model families, with scale-dependent exceptions.”

### **🟡 7. Shared terminology requiring verification**

Both larger-judge tables contain the model identifier “Qwen3.8-27B.” Verify that this exactly matches the evaluated checkpoint identifier, rather than a typographical error. The PDFs alone do not establish the correct upstream model identifier.

Both manuscripts also contain the capability-preservation sentence, which should be narrowed because an unresolved GSM8K result is not evidence of equivalence.

**Overall:** I do not see conflicting values in the shared principal numerical results. The consequential discrepancies concern interpretation, selection disclosure and scientific scope.

## **8B. Would program chairs consider these distinct papers?**

### **🔍 Bench2Evidence**

Primary contribution

**Evaluation validity**

Checkpoint composition

Scorer interactions

Contamination checks

Deployment-relevant failure severity

Table 6 and Table 7

### **🧮 MATH4AI**

Primary contribution

**Mathematical characterization**

Contract-wise separability

Conditional identifiability

Gradient and embedding coupling

Anchor unboundedness

Propositions 1–5 and Figure 2

These are more distinct than two versions differing only in title, abstract and introduction. MATH4AI dedicates substantial main-text space to five propositions, proofs, a synthetic experiment and empirical coupling. Bench2Evidence dedicates substantial space to an evaluation audit and deployment-related failure analysis.

Nevertheless, the duplicate-submission risk is material.

| Dimension                  | Assessment                                    |
| -------------------------- | --------------------------------------------- |
| Primary research question  | 🟢 Distinct                                   |
| Formal contribution        | 🟢 Distinct                                   |
| Evaluation contribution    | 🟢 Distinct                                   |
| Training setup             | 🔴 Substantially shared                       |
| Main Llama results         | 🔴 Shared                                     |
| Cross-model replication    | 🔴 Shared                                     |
| Positive control           | 🔴 Shared                                     |
| Results prose              | 🟠 Substantial overlap                        |
| Related-version disclosure | 🟠 Needs harmonization                        |
| Independent contribution   | 🟡 Credible, but should be made more explicit |

### **What Bench2Evidence should change**

Make the checkpoint-by-scorer interaction the principal experimental contribution. Add human validation and a reusable audit manifest. Keep only enough two-contract training discussion to establish that the audit retains a positive control.

The paper should stand independently as an evaluation-methodology contribution, not as another presentation of SwiPO training results.

### **What MATH4AI should change**

Make conditional identifiability, shared-parameter coupling and anchor pathology the principal contribution. Reduce generic checkpoint-audit prose and duplicate safety tables, using those results only where they directly test a formal proposition or interpretation.

The paper should stand independently as a mathematical characterization, not as an alignment-benchmark audit with additional equations.

### **Concurrent-submission concern**

Non-archival status does not automatically establish permission to submit overlapping manuscripts simultaneously. Both workshop policies and any applicable AAAI concurrent-submission rules should be checked. Disclose related submissions as required, including SC4AI, LoyalAgents and MultiRobust, without compromising Bench2Evidence's double-blind requirements.

I have not independently verified those policies, so I cannot certify concurrent-submission compliance.

# **🏁 Final recommendation**

| Dimension                             | Bench2Evidence                                           | MATH4AI                                                    |
| ------------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------- |
| Simulated average score               | **3.67/5**                                               | **3.50/5**                                                 |
| Current recommendation                | 🟨 Borderline accept                                     | 🟨 Borderline accept                                       |
| Central scientific finding            | ✅ Established within scope                               | ✅ Established under stated assumptions                     |
| Biggest remaining concern             | Human validation and interpretation of automated scorers | Mathematical claims exceeding their empirical verification |
| Highest-ROI immediate change          | Validate and correct evaluation conclusions              | Tighten identifiability and coupling claims                |
| New GPU run required before workshop? | **NO**                                                   | **NO**                                                     |
| Feasible improvement window           | Several days                                             | Approximately five hours at the outset                     |
| Venue-specific fit                    | 🟢 Excellent                                             | 🟢 Strong                                                  |
| After successful targeted revisions   | 🟩 Lean accept                                           | 🟩 Lean accept                                             |

Compared with the original ARR submission, the most important improvement is not the additional number of experiments. It is the **change in scientific contribution**: the original paper claimed superior switchable alignment through a novel geometric objective, whereas these versions investigate what training can actually identify and what benchmark measurements actually establish.

Both are more defensible research directions. The immediate priority is submitting the mathematically precise MATH4AI version, then using the longer Bench2Evidence window to strengthen human validation and evaluation reproducibility.