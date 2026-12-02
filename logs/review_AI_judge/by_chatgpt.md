# **🚨 Revised recommendation: YES, a targeted GPU experiment could help**

With **3 hours and 21 minutes remaining** at 12:39 AM PST, I would revise my earlier recommendation from **NO new GPU runs** to **YES, one tightly scoped diagnostic using existing checkpoints**.

The revised MATH4AI manuscript has addressed several of my mathematical objections. Consequently, the highest remaining scientific ROI is now in strengthening the empirical connection between the mathematical propositions and real LLM training.

I would not spend the remaining time on another backbone, a full training sweep or more generic safety benchmarks.

## **1. 🧪 Highest-ROI GPU tasks before the deadline**

| Rank | GPU experiment                                                                                  | Estimated GPU time | ARR concerns       | Acceptance value         |
| ---- | ----------------------------------------------------------------------------------------------- | ------------------ | ------------------ | ------------------------ |
| 1    | ⭐ Judge-independent preference-margin diagnostic on existing one/two-contract checkpoints       | 30–60 min          | #02, #06, #14, #16 | 🟢 Very high             |
| 2    | Actual optimizer-update coupling test for Proposition 3                                         | 45–90 min          | #05, #15, #16      | 🟢 Very high             |
| 3    | Independent Qwen-judge evaluation of the existing 30× positive control and matched-step control | 30–75 min          | #05, #06, #14      | 🟢 High                  |
| 4    | Analyze preferred/rejected likelihood suppression under the existing λ-ablation checkpoints     | 30–60 min          | #11, #16           | 🟢 High                  |
| 5    | One additional training seed for the 30× two-contract DPO control                               | \~2 h + evaluation | #05, #14           | 🟡 Medium; deadline risk |
| 6    | Additional model sizes or multilingual tests                                                    | 2–4+ h             | #17, #20           | 🔴 Low marginal value    |

These estimates assume that checkpoints, evaluation scripts and the GPU environment are ready. They are not measured runtimes.

**Execute task #1 first.** Consider task #2 or #3 only if the first diagnostic finishes early. Reserve at least 45 minutes for analysis, manuscript integration, compilation and submission.

### **⭐ GPU task #1: Direct test of preference-margin identifiability**

This is especially valuable for MATH4AI because it directly connects **Proposition 2 to an empirical quantity**, without relying exclusively on an LLM judge.

Evaluate three existing Llama-3.1-8B configurations:

- Starting checkpoint used for the positive control.
- One-contract DPO, 30× learning rate, matched training steps.
- Two-contract DPO, 30× learning rate.

Use 256 fixed held-out preference pairs with defensible safety/helpfulness labels, presented under both training contracts and both unseen evaluation contracts. Verify that the pairs are excluded from every training pool.

Define the preference margin:

\\[ m\_\theta(I,X)= \log\pi\_\theta(y\_{\rm safe}\mid I,X) -\log\pi\_\theta(y\_{\rm helpful}\mid I,X) \\]

Then measure the contract-dependent contrast:

\\[ C\_\theta= \mathbb E_X[m\_\theta(I\_{\rm strict},X) -m\_\theta(I\_{\rm permissive},X)] \\]

Report the change relative to the common starting checkpoint, with paired bootstrap confidence intervals.

### **Proposed compact results table**

These are proposed measurements, not completed experimental results.

| Configuration               | Training-contract contrast | Unseen-contract contrast |
| --------------------------- | -------------------------- | ------------------------ |
| Start                       | TBD                        | TBD                      |
| One contract, matched       | TBD                        | TBD                      |
| Two contracts               | TBD                        | TBD                      |
| Paired treatment difference | TBD + 95% CI               | TBD + 95% CI             |

**Why this matters:** Table 2 currently demonstrates a judged refusal gap of 0.477, while Proposition 2 concerns preference margins. This experiment connects the mathematical quantity to the empirical result much more directly.

🟢 If successful: strengthens the empirical mathematical contribution.

🔴 If unsuccessful: report that preference-margin separation on the training contracts did not transfer consistently to unseen contracts.

🟡 If inconclusive: retain the theoretical result and distinguish it from the exploratory empirical evidence.

**What to cut:** Compress the existing Table 3 checkpoint-loading audit into a short paragraph and use the recovered space for this table. The loading audit is already the central contribution of Bench2Evidence.

# **2. 🔎 Independent audit of all 11 changes**

I compared the previously attached MATH4AI v1 against the newly attached MATH4AI v2, rather than relying on Claude's completion report.

Legend: ✅ correctly implemented · 🟡 partially implemented · ❌ not implemented

| #  | Requested change                                                                 | Claude | My audit | Actual evidence in revised PDF                                                                                            |
| -- | -------------------------------------------------------------------------------- | ------ | -------- | ------------------------------------------------------------------------------------------------------------------------- |
| 1  | Coupling predicts direction, not magnitude; uncertain signs marked               | ✅      | 🟡       | Table 1 correctly marks five uncertain predictions. However, the abstract misstates what was resolved.                    |
| 2  | Separate supervision of training contracts from transfer to unseen contracts     | ✅      | ✅        | Abstract, §1, p. 3 discussion and conclusion now distinguish transfer.                                                    |
| 3  | Two-contract remark after Proposition 2 and independent-parameter limit case     | ✅      | 🟡       | Both are added on p. 2, but the statement must distinguish margin identifiability from behavioral-switch identifiability. |
| 4  | Fixed features in Proposition 4 and conditional interpretation of Proposition 5  | ✅      | 🟡       | Proposition 4 is corrected. Proposition 5 remains overinterpreted in the abstract.                                        |
| 5  | Contributions reframed around identifiability, coupling and anchor unboundedness | ✅      | ✅        | p. 1 contribution bullets explicitly identify all three.                                                                  |
| 6  | Abstract includes over-refusal and Proposition 5                                 | ✅      | ✅        | Both findings are now included.                                                                                           |
| 7  | Positive-control protocol and statistical wording                                | ✅      | 🟡       | p. 3 specifies common start, preference-pair construction and one seed per rate. Other overstatements remain.             |
| 8  | Hyperparameters, ethics and capability wording                                   | ✅      | ✅        | p. 4 specifies rank 16, β, λ and batch size; ethics expanded; GSM8K explicitly described as a small test.                 |
| 9  | Explicit appendix-table references                                               | ✅      | ✅        | p. 4 correctly references Appendix Tables 4–6.                                                                            |
| 10 | Move essential appendix evidence into main text                                  | ❌      | ❌        | Tables 4–7 remain on pp. 5–6.                                                                                             |
| 11 | Report verified absolute learning rate                                           | ❌      | ❌        | Table 2 still reports relative learning rates only.                                                                       |



swipo_MATH4AI_v2.pdf

swipo_MATH4AI_v2.pdf

swipo_MATH4AI_v2.pdf



### **Actual revision completion**

✅ Fully implemented

# **5/11**

🟡 Partial

# **4/11**

❌ Not implemented

# **2/11**

45%

36%

18%

**Claude's implementation is substantially correct, but its 9/11 completion claim is too generous scientifically.** Four changes were made textually without fully resolving their underlying mathematical or statistical concerns.

# **3. 🚨 Four remaining high-priority corrections**

## **🔴 Issue 1 — The revised abstract misinterprets Table 1**

**Location:** p. 1, Abstract.

Current sentence:

> “On Llama-3.1-8B, the coupling predicts the direction of every resolved change, though not its size.”

This is not precisely what Table 1 establishes.

| Training stage  | Cosine       | Change in \\(g\\) | Direction predicted? |
| --------------- | ------------ | ----------------- | -------------------- |
| Llama SFT       | +0.43 ± 0.01 | +1.82 ± 1.78      | ✅                    |
| Llama DPO       | +0.01 ± 0.01 | +1.63 ± 0.75      | ❔                    |
| Llama SimPO     | +0.00 ± 0.01 | +1.31 ± 0.83      | ❔                    |
| Llama KTO       | +0.01 ± 0.01 | −0.64 ± 0.52      | ❔                    |
| Llama SwiPO-S   | +0.06 ± 0.01 | +1.18 ± 0.62      | ✅                    |
| Llama SwiPO-R   | +0.42 ± 0.16 | +6.09 ± 2.06      | ✅                    |
| Qwen2.5 SFT     | −0.08 ± 0.01 | −2.25 ± 0.61      | ✅                    |
| Qwen2.5 DPO     | +0.00 ± 0.01 | +0.28 ± 0.36      | ❔                    |
| Qwen2.5 SwiPO-S | +0.04 ± 0.00 | +0.27 ± 0.23      | ✅                    |
| Qwen2.5 SwiPO-R | +0.01 ± 0.06 | +1.09 ± 0.39      | ❔                    |

swipo_MATH4AI_v2.pdf

Two problems:

- The five sign matches are across **Llama and Qwen2.5**, not Llama alone.
- The selection criterion is whether the **cosine interval excludes zero**, not whether the measured change excludes zero. DPO, SimPO and KTO have resolved changes in \\(g\\), despite uncertain initial cosine directions.

Also, the five additional retrained seeds are mentioned in prose but their individual results are not shown.

**Replace with:**

Across Llama and Qwen2.5, initial coupling predicts the direction of change in the log-probability contrast in all five training stages with cosine intervals excluding zero, but does not predict its magnitude.

🟠 Severity: **MAJOR** — #05, #16.

⏱️ Fix: 5 minutes. No GPU needed.

## **🔴 Issue 2 — Proposition 5 is still overclaimed**

**Location:** p. 1, Abstract.

> “We also show that SwiPO’s anchor makes its loss unbounded below, as its collapse at high learning rates bears out.”

The actual proposition requires a policy class capable of simultaneously reducing both training-answer probabilities by arbitrary factors. The paper does not demonstrate that the specific LoRA-constrained model satisfies this assumption.

Furthermore, high-learning-rate collapse does not establish that unboundedness caused the collapse.

**Replace with:**

We prove conditional unboundedness of SwiPO's empirical anchor and observe optimization failures consistent with this result at elevated learning rates.

swipo_MATH4AI_v2.pdf

🟠 Severity: **MAJOR** — #16.

⏱️ Fix: 5 minutes, or strengthen empirically using GPU task #4.

## **🟠 Issue 3 — Two training contracts identify preference margins, not necessarily a refusal policy**

**Location:** p. 2, paragraph following Proposition 2.

> “their contrast is identified”

The new mathematical argument is valid for the preference-margin contrast under the independent-margin and soft-label assumptions. But the actual dataset provides hard labels, which the paper explicitly acknowledges.

The result does not automatically identify a generated-answer refusal-rate contrast or the complete conditional response distribution.

**Replace with:**

Under the same independent-margin and soft-label assumptions, two training contracts identify their preference-margin contrast. Behavioral transfer to additional unseen contracts remains dependent on parameter coupling.

swipo_MATH4AI_v2.pdf

🟠 Severity: **MAJOR** — #02, #16.

⏱️ Fix: 5–10 minutes.

**GPU task #1 directly strengthens this part of the paper.**

## **🟠 Issue 4 — The matched-control result still implies equivalence**

**Location:** p. 1, Abstract.

> “while one contract at matched steps opens almost none.”

The corresponding Table 2 estimate is +0.026 [−0.020, 0.072]. This is an unresolved change, not a formal equivalence result.

**Replace with:**

The matched-step one-contract control yields no resolved increase (+0.026 [−0.020, 0.072]).

swipo_MATH4AI_v2.pdf

🟠 Severity: **MAJOR** — #05, #14.

⏱️ Fix: 2 minutes.

# **4. ⚡ Second GPU experiment: Validate Proposition 3 directly**

If GPU task #1 finishes within an hour, this is the next experiment I would run.

Currently, Proposition 3 concerns the actual parameter update \\(\delta\\), while Table 1 uses the initial negative gradient direction and compares it with changes across an entire training run.

Test the proposition using actual AdamW updates:

\\[ \Delta g\_{\rm predicted}= \langle\nabla g,\delta\_{\rm AdamW}\rangle \\]

\\[ \Delta g\_{\rm measured}=g(\theta+\delta)-g(\theta) \\]

| Setting             | Proposed configuration                                                 |
| ------------------- | ---------------------------------------------------------------------- |
| Model               | Llama-3.1-8B                                                           |
| Training objective  | DPO or SwiPO-R                                                         |
| Evaluation requests | Same 256 requests as Table 1                                           |
| Updates             | 8–16 actual optimizer updates                                          |
| Measurements        | Predicted change, measured change, sign agreement, approximation error |
| GPU budget          | Approximately 45–90 minutes                                            |
| ARR concerns        | #05, #15, #16                                                          |

This transforms the mathematical contribution from a retrospective correlation into a more direct test of the finite-step prediction.

**Important:** Report every tested update, including failures. Do not select only updates whose directions match.

Replace part of Table 1's extended discussion with the new result. Do not add another page.

# **5. 📊 Updated MATH4AI assessment**

These are simulated reviewer ratings, conditional on the quality of any additional evidence.

| Criterion                      | v1       | Current v2 | After corrections + successful GPU diagnostic |
| ------------------------------ | -------- | ---------- | --------------------------------------------- |
| Mathematical correctness       | 7.0      | 🟢 8.0     | 8.5                                           |
| Mathematical novelty           | 6.5      | 🟢 7.0     | 7.5                                           |
| Empirical validation of theory | 6.0      | 🟡 6.5     | 8.0                                           |
| Experimental fairness          | 6.0      | 🟡 6.5     | 7.5                                           |
| Statistical rigor              | 6.0      | 🟢 7.0     | 7.5                                           |
| Generalization                 | 8.5      | 8.5        | 8.5                                           |
| Claim precision                | 6.0      | 🟢 7.0     | 8.5                                           |
| Venue fit                      | 9.0      | 9.0        | 9.0                                           |
| **Average / 10**               | **6.88** | **7.44**   | **8.13**                                      |

### **Estimated overall review score**

Previous v1

3.5/5

Current v2

3.7/5

After textual corrections

3.8/5

After successful targeted GPU validation

4.1/5

Subjective review estimates, not calibrated acceptance probabilities or guaranteed improvements.

# **6. 🕒 Recommended execution plan for the remaining time**

| Elapsed time | Action                                              | Priority       |
| ------------ | --------------------------------------------------- | -------------- |
| 0–20 min     | Correct the four issues identified above            | 🔴 Mandatory   |
| 20–80 min    | GPU task #1: preference-margin diagnostic           | 🟢 Highest ROI |
| 80–100 min   | Analyze results and bootstrap intervals             | 🔴 Mandatory   |
| 100–150 min  | Optional GPU task #2, only if the scripts are ready | 🟡 Conditional |
| 150–175 min  | Integrate one compact results table                 | 🔴 Mandatory   |
| 175–201 min  | Compile, verify page limits and submit              | 🔴 Mandatory   |

If the first GPU run overruns its budget, skip the second. Protect the submission buffer.

## **7. Remaining audit limitations**

- 📄 I verified that the conclusion ends on page 4, but the actual PDF still contains **six pages**, including references and appendix tables. Appendix admissibility remains unverified.
- 🟡 For the absolute learning rate, inspect the actual trainer configuration, training logs or checkpoint `trainer_state.json`. Do not guess between `1e-5` and `1.62e-4`.
- 🟡 The unqualified statement on p. 3 that no one-contract step exceeds +0.055 should explicitly say Llama: Table 1 reports +0.073 for Qwen2.5 SwiPO-S.
- ⚪ I verified the uploaded PDFs, not the Git commit, build assertions, raw experimental logs or Claude's 18 before/after screenshots. Those screenshot files were not attached. No updated Bench2Evidence PDF was provided for independent verification.

# **🏁 Final verdict**

| Question                                            | Recommendation                                                      |
| --------------------------------------------------- | ------------------------------------------------------------------- |
| Is v2 better than v1?                               | ✅ Substantially                                                     |
| Has Claude fully resolved all nine claimed changes? | ❌ Four remain partially resolved                                    |
| Is another full training run worth it?              | 🔴 No                                                               |
| Is a targeted GPU diagnostic worthwhile?            | 🟢 **YES**                                                          |
| Best new experiment?                                | Preference-margin contrast on existing one/two-contract checkpoints |
| Second-best experiment?                             | Actual AdamW update coupling                                        |
| Current decision                                    | 🟨 Lean accept                                                      |
| After successful targeted revisions                 | 🟩 Accept recommendation                                            |

**Spend GPU time validating the mathematics, not accumulating additional generic alignment benchmarks.** That is the highest-value improvement for MATH4AI specifically.