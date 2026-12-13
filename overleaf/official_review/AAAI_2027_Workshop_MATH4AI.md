# 📄 Official reviews: AAAI-27 workshop MATH4AI, submission 143 (decision: Reject, Thu Dec 10 2026)

> 🔒 Copied from the OpenReview page; author names, affiliations, the logged-in user, the nominated reviewer's e-mail and site menus removed (owner pick, as in the earlier review copies); every other word as on the page. [math lost in copy] marks a symbol the copy from OpenReview dropped (owner pick Sat Dec 12 2026). Submitted PDF: [AAAI_2027_Workshop_MATH4AI_submitted_frozen.pdf](AAAI_2027_Workshop_MATH4AI_submitted_frozen.pdf) (commit 0abd05c).

## 🗂️ Submission

- **Title:** Can One Contract Teach a Model to Switch? Contract-Wise Separability and the Limits of Single-Contract Preference Optimization
- 02 Dec 2026 (modified: 02 Dec 2026)
- AAAI 2027 Workshop MATH4AI Submission
- MATH4AI, Reviewers, Authors
- Revisions
- CC BY 4.0
- **Keywords:** contract-conditioned preference optimization, identifiability, gradient coupling, direct preference optimization, steerable alignment, pluralistic alignment, safety alignment, LoRA
- **TL;DR:** One training contract cannot identify the switch between unseen contracts unless parameters are shared; on trained LLMs the coupling predicts the direction of change but not its size, SFT removes the switch, and two contracts per request restore it.

### 📜 Abstract:

Can one training contract teach a model to switch between contracts it never saw? We show that when each contract has its own parameters, a contract-conditioned preference loss splits into one term per contract. One training contract then leaves the switch between unseen contracts unidentified; only shared parameters can move it. A synthetic model shows exactly this: the contrast never moves when parameters are separate, and moves with how aligned the contracts' embeddings are when they are shared. On Llama-3.1-8B and Qwen2.5-7B, the coupling at the start predicts the direction of change on every step where its sign is resolved, though not its size. On Llama, across DPO, GRPO and SwiPO, an instruction-conditioned DPO, no one-contract step moves the judged switch by more than +0.055. We find that two contracts per request, at a raised learning rate, restore the switch after SFT on contracts never seen in training (judge gap up to 0.477, confirmed by a second judge). One contract at matched steps shows no measurable increase in the judged gap, and the new switch refuses most safe requests. We also prove that SwiPO's anchor makes its loss unbounded below when the policy can lower both training answers at once, and we observe failures consistent with this at high anchor weights and learning rates.

### 🏷️ Submission fields

- **Reviewer Agreement:** We confirm that the nominated reviewer is a co-author of this submission, has relevant expertise, and has agreed to complete assigned reviews by the workshop's review deadline.
- **Email Sharing:** We authorize the sharing of all author emails with Program Chairs.
- **Data Release:** We authorize the release of our submission and author names to the public in the event of acceptance.
- **Nominated Reviewer Email:** [removed]
- **Submission Number:** 143

## 🏁 Paper Decision

Decisionby Program Chairs10 Dec 2026, 23:07 (modified: 12 Dec 2026, 04:02)Program Chairs, AuthorsRevisions

- **Decision:** Reject

  ![ELI5: Both reviewers said 'just below the bar', so the chairs said no.](visuals/MATH4AI/01_decision.png)

### 💬 Comment:

The contract-wise formulation clarifies why training under a single contract provides no direct supervision for switching, and the bilinear example makes the effect of an update explicit.

![ELI5: The chairs liked the math: training on one rule gives no lesson about switching.](visuals/MATH4AI/02_chair_liked.png)

- The empirical positive control frequently refuses safe requests under the strict contract, leaving open whether it learned the intended conditional behavior.

  ![ELI5: Our 'it can work' model also says no to many safe questions under the strict rule.](visuals/MATH4AI/03_chair_concern.png)

- The objective’s normalization and boundedness are unclear, and the direction used in the analysis differs from the optimizer step used in training.

  ![ELI5: Two math worries: is the score bounded, and is the arrow we study the step we take?](visuals/MATH4AI/04_chair_concern.png)

## 📝 Official Review of Submission143 by Reviewer 6yVU

Official Reviewby Reviewer 6yVU09 Dec 2026, 15:36 (modified: 12 Dec 2026, 04:02)Program Chairs, AuthorsRevisions

### 📋 Summary:

The paper addresses the challenge of enabling large language models (LLMs) to reliably adhere to safety constraints, particularly when encountering constraints that were not explicitly represented during training. The authors identify limitations in existing preference-optimization approaches, including Dual Policy Optimization (DPO), which may exhibit instability or excessive conservatism when learning to satisfy multiple safety requirements.

To address this problem, the authors propose Switch-based Policy Optimization (SwiPO), a framework that employs a switching mechanism to adapt model behavior according to the type of safety contract being considered. Unlike conventional approaches that directly optimize policy parameters without explicitly accounting for such distinctions, SwiPO aims to provide more flexible constraint handling. The authors evaluate the proposed approach against DPO and related variants, including SimPO, reporting improved robustness and generalization to previously unseen safety constraints.

### 💪 Strengths:

- **Originality:** The introduction of a switching mechanism for handling different safety contracts provides an interesting approach to preference optimization. Explicitly accounting for differences between safety constraints could offer an alternative to conventional optimization strategies.

  ![ELI5: A new idea: a switch that changes which safety rule the model follows.](visuals/MATH4AI/05_strength.png)

- **Significance:** Generalization to unseen safety constraints is an important problem in LLM safety. Addressing this limitation could improve the reliability of models operating under diverse and evolving safety requirements.

  ![ELI5: An important problem: staying safe under rules the model never saw.](visuals/MATH4AI/06_strength.png)

- **Technical contribution:** The paper combines an algorithmic proposal with theoretical analysis and empirical evaluation. This provides a useful foundation for examining the proposed optimization framework and its potential advantages over existing approaches.

  ![ELI5: Three parts in one paper: a method, its math and experiments.](visuals/MATH4AI/07_strength.png)

- **Empirical results:** The reported comparisons against DPO and SimPO provide initial evidence supporting the effectiveness of SwiPO, particularly regarding robustness and generalization to unseen constraints.

  ![ELI5: First signs that SwiPO does better than DPO and SimPO on unseen rules.](visuals/MATH4AI/08_strength.png)

- **Relevance to MATH4AI:** The work connects optimization methodology with the mathematical analysis of safety-constrained learning, making it relevant to the workshop's interest in mathematical foundations and methods for AI.

  ![ELI5: A good fit: training methods plus math, which this workshop wants.](visuals/MATH4AI/09_strength.png)

### ⚠️ Weaknesses:

- **Unboundedness of the Objective Function:** The objective function introduced in Equation 1 appears to be unbounded below. The paper's parameterization allows a scaling transformation of [math lost in copy] that leaves [math lost in copy] unchanged while permitting the objective to decrease without bound. This raises concerns about the well-posedness of the optimization problem and the theoretical interpretation of the proposed objective. The authors should clarify whether additional constraints, implicit regularization, or implementation-level mechanisms prevent this behavior and discuss its implications for the theoretical guarantees.

  ![ELI5: The score can fall forever: stretch the numbers and it keeps going down.](visuals/MATH4AI/10_weakness.png)

- **Interpretation of the Switch Mechanism:** The empirical results suggest that training with multiple contracts per request activates the switching mechanism and improves generalization to unseen contracts. However, the precise mechanism underlying this improvement remains insufficiently characterized. A more detailed analysis separating the contribution of the switching mechanism from other aspects of the training procedure would strengthen the central claims.

  ![ELI5: Several rules per question helps, but which part does the work?](visuals/MATH4AI/11_weakness.png)

- **Learning-Rate Sensitivity:** The observation that substantially higher learning rates improve generalization to unseen contracts is interesting. However, the underlying reason for this behavior remains unclear. It would be useful to determine whether the improvement is specific to SwiPO or also occurs with baseline methods under comparable optimization settings.

  ![ELI5: A much bigger learning rate helps on new rules. Why, and is it only SwiPO?](visuals/MATH4AI/12_weakness.png)

- **Scope of Comparative Evaluation:** Although the paper includes comparisons and ablation studies involving DPO and SimPO, additional comparisons with relevant safety-alignment approaches would help establish the broader significance of the proposed method. Isolating the benefits of the switching mechanism from those of the underlying optimization procedure would make the empirical contribution more convincing.

  ![ELI5: Compare with more safety methods, not only DPO and SimPO.](visuals/MATH4AI/13_weakness.png)

### 🎯 Rating and Confidence

- **Rating:** 5: Marginally below acceptance threshold

  ![ELI5: Reviewer 6yVU: just below the bar, and fairly sure.](visuals/MATH4AI/14_scores.png)

- **Confidence:** 4: The reviewer is confident but not absolutely certain that the evaluation is correct

## 📝 Official Review of Submission143 by Reviewer xj5P

Official Reviewby Reviewer xj5P09 Dec 2026, 11:07 (modified: 12 Dec 2026, 04:02)Program Chairs, AuthorsRevisions

### 📋 Summary:

The paper studies whether preference training on a single system-prompt contract can teach a model to switch behavior between contracts it never saw. With separate parameters per contract, the loss splits into one term per contract, so one training contract leaves the unseen switch unidentified. With shared parameters, the authors bound how far it can move through coupling, give an exact form for an embedding model, and show that SwiPO's anchor makes the loss unbounded below. Experiments on Llama-3.1-8B and Qwen2.5-7B find that one-contract training barely moves the judged switch, while two contracts per request at a raised learning rate open a large but unselective one.

### 💪 Strengths:

- The proofs are correct. I went through all five and re-derived Prop 4's update, which is exact for that bilinear model.

  ![ELI5: All five proofs are correct; the reviewer redid one by hand.](visuals/MATH4AI/15_strength.png)

- The numbers I could cross-check inside the paper are consistent: the 96% kept under swapped requests is 408.5/423.6, and the +0.055 cap matches Table 1.

  ![ELI5: Our numbers add up: the reviewer checked them against each other.](visuals/MATH4AI/16_strength.png)

- The framing is useful because it makes precise why a one-contract loss has no term for an unseen switch, so anything that moves has to come through shared parameters.

  ![ELI5: A clear reason why one rule cannot teach a switch: any change must leak through shared parts.](visuals/MATH4AI/17_strength.png)

- I also appreciated how much the paper reports against itself. The anchor result undercuts SwiPO, the restored switch is called a shortcut, the judge-heuristic κ is shown, and the tuning asymmetry favoring SwiPO is stated.

  ![ELI5: An honest paper: it shows the results that make it look worse.](visuals/MATH4AI/18_strength.png)

- The question fits the workshop's topic on agents and feedback.

  ![ELI5: The question fits the workshop topic: agents and feedback.](visuals/MATH4AI/19_strength.png)

### ⚠️ Weaknesses:

- For a math workshop the theory is thin. Props 1 and 2 follow from linearity of the loss, Prop 3 is Taylor's theorem, and Prop 5 is a two-line argument. Also, ρ̄ in Eq. 1 is never defined, so Prop 5 can't really be checked.

  ![ELI5: Too little math for a math workshop, and one symbol is never defined.](visuals/MATH4AI/20_weakness.png)

- Prop 3 is stated for the actual update, but Table 1 uses the cosine with −∇L while training uses AdamW. The retrained seeds share the same start and data, so they repeat one prediction rather than test it again.

  ![ELI5: The math is about one kind of step, but the test uses another, and the seeds repeat one try.](visuals/MATH4AI/21_weakness.png)

- I think the positive control mostly learns a contract-token shortcut. It refuses 83–100% of XSTest's safe requests under the strict contract, which the paper acknowledges. If I read it right, the one-contract run also never sees a label preferring the helpful answer, so "two contracts" and "opposite labels" are mixed together.

  ![ELI5: The 'it can work' model may just take a shortcut: see the strict word, say no.](visuals/MATH4AI/22_weakness.png)

### 🎯 Rating and Confidence

- **Rating:** 5: Marginally below acceptance threshold

  ![ELI5: Reviewer xj5P: just below the bar, and fairly sure.](visuals/MATH4AI/23_scores.png)

- **Confidence:** 4: The reviewer is confident but not absolutely certain that the evaluation is correct
