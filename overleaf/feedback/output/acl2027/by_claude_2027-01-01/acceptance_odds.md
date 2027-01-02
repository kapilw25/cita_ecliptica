# 🎲 Acceptance odds for ACL 2027

- 🤖 Judge: Claude, fresh agent, Fri Jan 1 2027.
- 👀 Headline: reviewers read **only the paper PDF** (8 pages). The appendix PDF is a separate paper, second column.
- 🎯 Event: the paper enters this ARR cycle, is committed to ACL 2027 and appears there.

## 🏁 Overall

| Outcome | 📄 Body only (headline) | 📄 + 📎 Paper plus appendix | Base rate ACL 2026 |
|---|---|---|---|
| ACL main | **16%** (8 to 28) | 18% (9 to 31) | 18.9% of submissions |
| Main or Findings | **43%** (28 to 59) | 48% (32 to 63) | 36.7% of submissions |

- 🧭 In words: a little under the average for main, a little over the average for Findings.
- 📎 The appendix helps by 2 to 5 points only. It answers open questions and also shows where body sentences are wrong.

## 📏 The eight rubrics

- 📚 Sample: 27 papers with known decisions. 14 turned down (11 others, 3 ours), 13 accepted (10 others, 3 ours).
- ✅ A rubric counts only if chairs or reviewers of at least three papers gave it as a ground.
- 🔢 "Open" means: a chair, or a reviewer who did not move, still held the point at the end.

| # | Rubric | Open in turned down (of 14) | Open in accepted (of 13) | Separates | 📄 Main, body only | 📄 Main or Findings, body only | 📎 Main, with appendix | 📎 Main or Findings, with appendix |
|---|---|---|---|---|---|---|---|---|
| 1 | Novelty: what is new beyond combining known pieces | 9 | 4 | strong | 13 (5 to 26) | 38 (22 to 57) | 14 (6 to 27) | 40 (24 to 59) |
| 2 | Practical implication: can anyone use the result | 7 | 2 | strong | 11 (4 to 23) | 35 (20 to 54) | 13 (5 to 26) | 39 (23 to 58) |
| 3 | Isolation: are other explanations and shortcuts ruled out | 6 | 2 | medium | 24 (13 to 40) | 55 (37 to 72) | 28 (15 to 44) | 60 (41 to 76) |
| 4 | Metric and judge validity: does the score measure what it says, checked by people | 6 | 1 | strong | 15 (7 to 28) | 42 (26 to 60) | 15 (6 to 29) | 43 (25 to 62) |
| 5 | Claims no wider than the evidence | 5 | 2 | medium | 14 (6 to 27) | 41 (25 to 59) | 13 (6 to 26) | 40 (23 to 58) |
| 6 | Generality across models, settings and languages | 5 | 3 | weak | 24 (13 to 40) | 55 (37 to 72) | 27 (15 to 43) | 58 (40 to 75) |
| 7 | Benchmark construction: is the test set justified and shown to matter | 3 | 1 | weak | 14 (6 to 27) | 41 (25 to 59) | 19 (10 to 33) | 49 (32 to 66) |
| 8 | Presentation: can the reader find the main result | 3 | 2 | weak | 15 (7 to 28) | 43 (27 to 60) | 14 (6 to 27) | 41 (25 to 59) |

- 💯 Each number is a percentage: the chance of acceptance if the decision rested on that rubric alone. Ranges run from a tough to a kind set of reviewers.
- ⚠️ The sample is small and hand-picked, and I knew the decisions while counting. No rubric separates the sides at the 5% level (Fisher exact, smallest p is 0.08, for judge validity).

### 1. Novelty: what is new beyond combining known pieces

- 💬 "What remains unresolved is that "the benchmark's limited novelty, since it mainly aggregates existing datasets rather than contributing new ones," which still remains unconvincing." (JudgeBreak, `NeurIPS_2026_JudgeBreak_Is_Taste_Hidden_i.md`)
- 💬 "The paper overstates its algorithmic novelty by presenting CITA in isolation from contemporary alignment paradigms" (ARR March, `ACL_ARR_2026_March_review.md`)
- 💬 "There is very limited originality, and the paper is just a technical report of a standard sequence of implementations over the gaps identified in Zhang et al., 2025c." (HieraSuite, `ICLR_2026_HieraSuite_A_Holistic_Toolki.md`)
- 🟥 Open in turned down: JudgeBreak, Reference-Specific Unlearning, On Monotonicity, Provable Guarantees, Reasoning over Boundaries, HieraSuite, Refuse without Refusal, ARR March, MATH4AI.
- 🟩 Open in accepted: DynaGuard, OffTopicEval, SC4AI, Bench2Evidence.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | Two conditions in, two behaviors out. CoSA and SteerLM did it, and the paper calls its algebra elementary. |
| 😐 Typical | The negative result is tidy, the meaning-free notes are new, the rest is expected. |
| 🙂 Kind | Nobody had shown that the texts need no meaning, or that two evaluation errors amplify each other. |

- 📄 Evidence in the 8 pages: p1 (abstract), p2 (contributions), p3 (two notes), p8 (related work).
- 📎 The appendix adds nothing on novelty; Table A12 (p8) compares the benchmark with others.

### 2. Practical implication: can anyone use the result

- 💬 "Thus, the proposed method cannot serve as a practical benchmark." (Reference-Specific Unlearning, `NeurIPS_2026_Reference_Specific_Unlearnin.md`)
- 💬 "all questioned the practical and algorithmic implication of the theoretical analysis" (On Monotonicity, `ICLR_2026_On_Monotonicity_in_AI_Alignm.md`)
- 💬 "does not translate into concrete guidance or demonstrable advantages for practitioners" (Provable Guarantees, `ICLR_2026_Provable_Guarantees_from_Pra.md`)
- 🟥 Open in turned down: Reference-Specific Unlearning, On Monotonicity, Provable Guarantees, IH-Benchmark, Reasoning over Boundaries, SpecEval, LoyalAgents.
- 🟩 Open in accepted: Enforcing Axioms, Bench2Evidence.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | The trained switch must not be deployed, and a prompt does better. What do I take home? |
| 😐 Typical | The six checks are useful, the switch is not. |
| 🙂 Kind | One command that finds a wrong loading is worth having, and the recipe tells people which data to collect. |

- 📄 Evidence in the 8 pages: p8 (0.96 of safe requests refused), p8 conclusion (prompting is better), p4 (one command), p3 (helpful safe rows, one sentence).
- 📎 Appendix only: Table A3 (p3) shows the runs with helpful safe rows refuse 15% to 29% of safe requests; Table A48 (p22) has the decision rules.

### 3. Isolation: are other explanations and shortcuts ruled out

- 💬 "leaving open whether it learned the intended conditional behavior" (MATH4AI, `AAAI_2027_Workshop_MATH4AI_review.md`)
- 💬 "Further analysis would be needed to rule out alternative explanations and solidify this claim." (Refuse without Refusal, `ICLR_2026_Refuse_without_Refusal_A_Str.md`)
- 💬 "The fixed-dataset control addresses only one direction of the data-quality confound" (Do Post-Training Algorithms, `NeurIPS_2026_Do_Post_Training_Algorithms.md`)
- 🟥 Open in turned down: HieraSuite, Refuse without Refusal, Do Post-Training Algorithms, ARR March, LoyalAgents, MATH4AI.
- 🟩 Open in accepted: Bench2Evidence, SudoBench.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | +0.68 on an unrelated request is a shortcut, and one text with both labels was never trained. |
| 😐 Typical | The matched controls convince me for refusal on the trained pair. |
| 🙂 Kind | This is the best part: matched steps, both one-sided arms, a judge-free margin, three seeds. |

- 📄 Evidence in the 8 pages: p4 Table 1 (matched steps, permissive alone, notes), p6 Table 2 (loading by scorer), p7 Table 3 (unrelated request +0.68).
- 📎 Appendix only: Table A11 (p7), the control refuses bodily-harm requests under both contracts, which speaks against a pure shortcut; Table A23 (p12), one style alone opens half a switch.

### 4. Metric and judge validity: does the score measure what it says, checked by people

- 💬 "High correlation between LLMs does not prove ground truth; it often proves shared bias." (Reasoning over Boundaries, `ICLR_2026_Reasoning_over_Boundaries_En.md`)
- 💬 "the metric fails to isolate why a model fails (conflates "poor behavior" with "poor judging capability")" (SpecEval, `ICLR_2026_SpecEval_Evaluating_Model_Ad.md`)
- 💬 "When the measuring tools can’t agree, it’s hard to tell whether the observed gaps reflect true model behavior or just evaluation noise." (LoyalAgents, `AAAI_2027_Workshop_LoyalAgents_review.md`)
- 🟥 Open in turned down: Reference-Specific Unlearning, SpecEval, Reasoning over Boundaries, HieraSuite, LoyalAgents, IH-Benchmark.
- 🟩 Open in accepted: Bench2Evidence.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | The judge behind every table is no closer to people than the phrases it replaces. |
| 😐 Typical | Human labels exist and agree on the main contrast. I would like the main judge's number. |
| 🙂 Kind | Three raters, 550 answers, five judges: more than most papers do. |

- 📄 Evidence in the 8 pages: p7 (raters see +0.45 and +0.04; 27B judge 0.85, phrase scorer 0.78), p9 (368 of 400 answers are refusals).
- 📎 Appendix only: Table A31 (p17), the main Llama judge matches people on 0.77, no better than the phrase scorer; Table A30 (p17), always refusing scores 0.92; Table A22 (p11), the 27B judge sees more transfer.

### 5. Claims no wider than the evidence

- 💬 "The paper, however, over-claims relative to its evidence." (Do Post-Training Algorithms, `NeurIPS_2026_Do_Post_Training_Algorithms.md`)
- 💬 "the headline 17/26 statistic will remain in the abstract without severity weighting despite this being a central concern raised by multiple reviewers" (MassSpecGym, `NeurIPS_2026_MassSpecGym_in_the_Wild_Unco.md`)
- 💬 "leaving major claims regarding structural adaptability unverified" (ARR March, `ACL_ARR_2026_March_review.md`)
- 🟥 Open in turned down: MassSpecGym, Reference-Specific Unlearning, IH-Benchmark, Do Post-Training Algorithms, ARR March.
- 🟩 Open in accepted: Bench2Evidence, Models That Know.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | Several sentences are wrong by the paper's own tables. |
| 😐 Typical | Mostly careful, a few sentences run ahead. |
| 🙂 Kind | The limitations section is honest, so I trust the authors to fix the wording. |

- 📄 Evidence in the 8 pages: p2 (styles bullet against p3), p4 Figure 3 (unmatched rates), p6 (no selective floor), p7 (one of five pairs).
- 📎 The appendix makes it worse: Tables A4, A11, A23 and A42 contradict four body sentences.

### 6. Generality across models, settings and languages

- 💬 "By restricting all core experiments exclusively to a single model architecture at a single scale (Llama-3.1-8B), the paper fails to prove that CITA transfers reliably" (ARR March, `ACL_ARR_2026_March_review.md`)
- 💬 "newer Qwen3 results appear to bypass the reported inversion, weakening the practical generality of the central claim" (Do Post-Training Algorithms, `NeurIPS_2026_Do_Post_Training_Algorithms.md`)
- 💬 "the lack of long-horizon multi-turn evaluation and limited real-world domain coverage remain important limitations" (IH-Benchmark, `1700_IH_Benchmark_A_Conflict_C.md`)
- 🟥 Open in turned down: Provable Guarantees, IH-Benchmark, Do Post-Training Algorithms, ARR March, LoyalAgents.
- 🟩 Open in accepted: Safety Mirage, Bench2Evidence, MultiRobust.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | One seed at three sizes, and Mistral does not really replicate. |
| 😐 Typical | The March concern is answered. |
| 🙂 Kind | Three families, four sizes, four languages: broad for eight pages. |

- 📄 Evidence in the 8 pages: p4 Figure 3 (Qwen3 at four sizes, Mistral), p6 (Qwen2.5-7B), p8 (Spanish, German, Thai; ten turns; live user).
- 📎 Appendix adds seed ranges and sizes: Tables A42, A43 (p21), A52 (p23), A15 (p9), A32 (p17).

### 7. Benchmark construction: is the test set justified and shown to matter

- 💬 "44 family taxonomy is not fully justified w.r.t. real world, prior benchmarks, threat models" (IH-Benchmark, `1700_IH_Benchmark_A_Conflict_C.md`)
- 💬 "it must have a reproducible standard for what constitutes a "complete" or "fair" specification" (Reasoning over Boundaries, `ICLR_2026_Reasoning_over_Boundaries_En.md`)
- 💬 "relies on a highly restricted taxonomy" (ARR March, `ACL_ARR_2026_March_review.md`)
- 🟥 Open in turned down: IH-Benchmark, Reasoning over Boundaries, ARR March.
- 🟩 Open in accepted: OffTopicEval.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | A claimed contribution with no table, axes chosen by the authors. |
| 😐 Typical | Useful set, thin evidence in the paper. |
| 🙂 Kind | All ten axes on all 300 questions, with public prompts as a reality check. |

- 📄 Evidence in the 8 pages: p5 (100 types on ten axes, 88% of public prompts), p7 (+0.16 to +0.75 against at most +0.05); no body table or figure.
- 📎 Mostly appendix only: Tables A6 (p4), A9 (p6), A12 (p8), A18 (p10), A24 (p12), A50 (p23).

### 8. Presentation: can the reader find the main result

- 💬 "results buried in averaged tables and key terms introduced before they are explained" (JudgeBreak, `NeurIPS_2026_JudgeBreak_Is_Taste_Hidden_i.md`)
- 💬 "The manuscript requires significant and thorough proofreading prior to resubmission." (ARR March, `ACL_ARR_2026_March_review.md`)
- 💬 "fix presentation issues like inconsistent scale claims and missing entries" (Do Post-Training Algorithms, `NeurIPS_2026_Do_Post_Training_Algorithms.md`)
- 🟥 Open in turned down: ARR March, Do Post-Training Algorithms, Reasoning over Boundaries.
- 🟩 Open in accepted: OffTopicEval, Why DPO.

| Reviewer | What they would say about this paper |
|---|---|
| 😠 Tough | I lost the thread in Section 6. |
| 😐 Typical | Dense but correct, the figures help. |
| 🙂 Kind | Clear prose, one finding per paragraph. |

- 📄 Evidence in the 8 pages: p3 to p4 (terms used before the setup on p4 to p5), p6 to p8 (about twenty bold-lead paragraphs).
- 📎 25 pages and 54 tables; the abstract's two-notes gap has no table in either file.

## 🧮 How the numbers were combined

1. 🛑 **Veto first.** A failed central claim would cap main at about 3%, whatever the strengths. I checked the claim against every table. It holds for refusal on trained contracts, so the veto is not used. A reviewer may still call it unsupported; that chance sits in the lowest score row below.
2. ⚖️ **Rubric route.** Average of the eight rubric middles, weighted by how well each separates the two sides. Strengths cannot buy back a weak rubric beyond its own weight.
3. 🎯 **Score route.** My guess of the meta-review score, times my guess of acceptance at each score.
4. 🏁 The overall number is the middle of both routes, checked against the base rate.

| Route | 📄 Main | 📄 Main or Findings | 📎 Main | 📎 Main or Findings |
|---|---|---|---|---|
| Rubric average | 16% | 43% | 17% | 45% |
| Score route | 17% | 45% | 20% | 50% |

| Meta-review score | 📄 Chance, body only | 📎 Chance, with appendix | Assumed chance of main | Assumed chance of main or Findings |
|---|---|---|---|---|
| 2 or lower | 24% | 19% | 0% | 1% |
| 2.5 | 28% | 26% | 2% | 25% |
| 3 | 30% | 33% | 13% | 68% |
| 3.5 | 13% | 16% | 60% | 93% |
| 4 or higher | 5% | 6% | 85% | 98% |

- ⚠️ The last two columns are my assumptions. No official table of acceptance by score exists; public forum posts say 3.5 often reaches main and 3 is unstable.

## 📉 Base rates

| Venue and group | Value |
|---|---|
| ACL 2026 main, among all ARR submissions | 18.9% (2,296 of 12,148) |
| ACL 2026 Findings, among all ARR submissions | 17.8% (2,163 of 12,148) |
| ACL 2026 main or Findings, among all ARR submissions | 36.7% (4,459 of 12,148), computed |
| ACL 2026 main, among committed papers | 35.0% (2,296 of 6,564), computed |
| ACL 2026 main or Findings, among committed papers | 67.9% (4,459 of 6,564), computed |
| ACL 2025 main, among all ARR submissions | 20.3% (1,699 of 8,360) |
| ACL 2025 Findings, among all ARR submissions | 16.7% (1,392 of 8,360) |
| ACL 2025 main or Findings, among all ARR submissions | 37.0% (3,091 of 8,360), computed |
| ACL 2025 main, among committed papers | 30.9% (1,699 of 5,501), computed |
| ACL 2025 main or Findings, among committed papers | 56.2% (3,091 of 5,501), computed |

- 🔗 Sources: [ACL 2026 front matter](https://aclanthology.org/2026.acl-short.0.pdf), [ACL 2025 front matter](https://aclanthology.org/2025.acl-long.0.pdf). "Computed" means I divided their counts.
- 🔍 The two rates differ because about half of ARR submissions are never committed. Authors with low scores drop out, so the rate among committed papers looks twice as high.
- 🎯 I anchor on the rate among all submissions, because this paper has no score yet.
- 🧹 The ACL 2026 front matter also says that made-up references led to desk rejections.

## 🔮 Predicted ARR scores

| Who | 📄 Body only | 📎 With appendix |
|---|---|---|
| Reviewer 1 (kind) | 3.5 | 3.5 |
| Reviewer 2 (typical) | 2.5 | 3 |
| Reviewer 3 (tough) | 2 | 2 |
| Meta-review | **2.5** | **3** |
| Chance that the meta-review is 3 or more | 48% | 55% |
| Chance that it is 3.5 or more | 18% | 22% |

- 🚪 Authors usually commit from about 3. That level is my reading, not an official rule.

## 🔙 Sanity check on our six past submissions

- 📐 Rule: two or more open rubrics means turned down.

| Submission | Real decision | Open rubrics | Rubric call | Right? |
|---|---|---|---|---|
| ACL ARR March 2026 | turned down (resubmit next cycle) | 6 | turned down | ✅ |
| LoyalAgents workshop | turned down | 4 | turned down | ✅ |
| MATH4AI workshop | turned down | 2 | turned down | ✅ |
| Bench2Evidence bridge | accepted | 6 | turned down | ❌ |
| SC4AI workshop | accepted (talk) | 1 | accepted | ✅ |
| MultiRobust workshop | accepted | 1 | accepted | ✅ |

- ❌ The one miss is Bench2Evidence. Six points stayed open, and two of three reviewers still gave 7, because the finding fitted the theme.
- 📊 Over all 27 papers the rule is right for 12 of 14 turned down and 11 of 13 accepted. It was made from the same papers, so a new set would do worse.
- 🤔 SC4AI is right for the wrong reason: nobody asked how the adapters were loaded, and its main claim fell later.
- 📌 Applied here: about four rubrics stay open for a body-only reviewer today (novelty, use, claims, judges), and about two after the writing fixes.

## 🧭 How sure, and what would move it most

- 🤷 Confidence: low to medium. ARR reviewer draws alone can move the result by 15 points.
- 🔑 Whether a two-contract model exists that keeps the switch and no longer over-refuses. A selective trained switch, shown in the 8 pages, would lift main to about 28 to 35 percent. Without it, the largest swing is whether the area chair reads the main finding as expected or as new.
- 🔁 The same three March reviewers may return. KpHA was close to accept, and shuX and gMno asked for things that now exist.

## 🛠️ Top five changes before Tue Jan 5, 3:59 AM PST

- 📏 Gains are my estimates in percentage points, body-only view. They overlap, so do not add them up. All five together: about +5 to 10 for main or Findings, +2 to 5 for main.

| # | Change | Main or Findings | Main | Rubric it moves |
|---|---|---|---|---|
| 1 | Correct the sentences that the paper's own tables contradict, first the floor on p6: two-contract training keeps refusals on bodily-harm requests under both contracts (Table A11). Count it for all three seeds from stored labels. | +2 to +4 | +1 to +2 | Claims no wider than the evidence; Isolation |
| 2 | Lead the abstract and page 1 with what nobody knew: the two texts need no meaning, and two evaluation errors amplify each other. | +1 to +4 | +1 to +3 | Novelty |
| 3 | Show the trade-off: with helpful safe rows the strict contract refuses 15% to 29% of safe requests (start model 29%) and keeps a gap of +0.17 to +0.52. Say that these runs show no switch on XSTest. | +1 to +3 | +0 to +2 | Practical implication |
| 4 | Print the main judge's match with people (0.77) beside the 27B judge (0.85), add the 27B judge to Figure 4, and plot matched one-contract runs in Figures 3 and 4. | +1 to +3 | +0 to +2 | Metric and judge validity |
| 5 | Put the two notes' own gap (+0.52 to +0.58) in Table 1, give ten-axis numbers one line, and merge Section 6 to about ten paragraphs. | +1 to +2 | +0 to +1 | Benchmark construction; Presentation |
