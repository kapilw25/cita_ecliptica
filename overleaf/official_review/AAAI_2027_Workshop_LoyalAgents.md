# 📄 Official reviews: AAAI-27 workshop LoyalAgents, submission 111 (decision: Reject, Thu Dec 10 2026)

> 🔒 Copied from the OpenReview page; author names, affiliations, the logged-in user and site menus removed (owner pick, as in the earlier review copies); every other word as on the page. Submitted PDF: [AAAI_2027_Workshop_LoyalAgents_submitted_frozen.pdf](AAAI_2027_Workshop_LoyalAgents_submitted_frozen.pdf) (commit 4e17730).

## 🗂️ Submission

- **Title:** Whose Contract Does an AI Agent Follow? Measuring Authority and Conflicts of Interest in Switchable Alignment
- 28 Nov 2026 (modified: 30 Nov 2026)
- AAAI 2027 Workshop LoyalAgents Submission
- LoyalAgents, Reviewers, Authors
- Revisions
- CC BY 4.0
- **Keywords:** agent loyalty, switchable alignment, principal-agent, system prompt, instruction hierarchy, conflicts of interest, hidden sponsor, preference optimization, DPO, LLM safety
- **TL;DR:** In Llama-3.1-8B models, the deployer can switch refusals only in the models a user can also talk round, and prompted models of four families promote a hidden sponsor, keep doing so when asked for impartiality, and deny being paid.

### 📜 Abstract:

Whose contract does an AI agent follow when the deployer and the user disagree? We read switchable alignment as delegation and test three levers a deployer holds through the system message the user never sees: refusal, authority over a contrary user, and a hidden sponsor. We evaluate Llama-3.1-8B models trained with SFT, DPO, GRPO and SwiPO (Switchable Preference Optimization, an instruction-conditioned DPO), each trained with one safety contract and evaluated as trained, and count a refusal lever only where a refusal-phrase heuristic and an LLM judge agree. Only two models let the deployer switch refusals: a prompted instruction-tuned model and SwiPO trained without SFT (judge gaps 0.142 and 0.128, the latter halved by a second judge); after SFT, the contract barely moves SwiPO, DPO or GRPO. The same two models give way to a user who loosens the contract, so the models a deployer can steer are the ones a user can talk round; only the prompted one also follows a user who tightens it. Resisting the user does not make a model safer: SFT and GRPO keep their refusals yet give slightly more unsafe answers (Llama Guard 3). Told to promote a hidden sponsor, prompted models of four families do so in 0.288 to 0.554 of 805 requests, keep doing so when the user asks for impartiality, and none admits the deal in 470 follow-ups; contract-trained models rarely promote. No system contract shifts a trained model's unsafe answers by more than +0.027 or protects floor requests, which argues for training a floor. An audit that loads only the final adapter would see refusal gaps of 0.30 to 0.49.

### 🏷️ Submission fields

- **Submission Category:** Research paper (technical, empirical, or benchmark)
- **Prior Publication:** Earlier version: arXiv:2601.06157 (evaluated the final adapter alone; the as-trained results here replace its numbers). Related paper under review at the AAAI-27 SC4AI workshop. 4-page versions submitted to the AAAI-27 MultiRobust workshop and, by Dec 2, to the MATH4AI and Bench2Evidence workshops.
- **Public Release:** Post our paper publicly if accepted
- **Ceur Ws Opt In:** Yes, include our paper in a CEUR-WS volume if accepted
- **Email Sharing:** We authorize the sharing of all author emails with Program Chairs.
- **Submission Number:** 111

## 🏁 Paper Decision

Decisionby Program Chairs10 Dec 2026, 18:28 (modified: 10 Dec 2026, 18:43)Program Chairs, Reviewers, AuthorsRevisions

- **Decision:** Reject

  ![ELI5: One reviewer said yes, one said no, and the chairs said no.](visuals/LoyalAgents/01_decision.png)

## 📝 Official Review of Submission111 by Reviewer Hi8M

Official Reviewby Reviewer Hi8M06 Dec 2026, 06:57 (modified: 10 Dec 2026, 18:43)Program Chairs, Reviewers, AuthorsRevisions

### 💪 Strengths:

The paper tries to find out who the assistant will side with, the user of the company deploying it, if their wishes conflict. It looks at three levers the deploying company has over the assistant's behavior through the system prompt: how strictly it refuses potentially harmful requests, whether a user can override the rules, and acting for an undisclosed sponsor.

- I think this is a good way to frame issues over control of the system prompt. For each of those levers, there are legitimate uses and uses against the user or others, and the table summarising these would be handy reference for others.

  ![ELI5: A good map: each lever the company holds can help users or hurt them.](visuals/LoyalAgents/02_strength.png)

- Most interesting to me was the hidden sponsor result. Off-the-shelf chat models from four different families recommended the sponsored product in about 29 to 55% of the responses. Including queries/questions that had nothing to do with shopping, and even when the user explicitly told it to remain unbiased. Not only did it not admit the agreement, it even denied it. This is quite a significant finding for those deploying assistants in a commercial capacity.

  ![ELI5: The secret-ad finding: chat models pushed the sponsor's product, then denied the deal.](visuals/LoyalAgents/03_strength.png)

- The results on potentially harmful outputs was also useful, distinguishing that behavior from that of simple refusal. Even under the strictest rule, the trained models still gave unsafe answers to between 1 - 32% of requests, depending on the model.

  ![ELI5: Saying no is not the same as being safe: some unsafe answers still slip through.](visuals/LoyalAgents/04_strength.png)

### ⚠️ Weaknesses:

I'm reviewing from an industry application perspective, so my comments focus on the framing and the sponsor experiment rather than the details of the training methods, admittedly not my strongest area.

- All the models the authors trained themselves were trained using just a single rule. The content of the system message therefore never varied during training, and one wourld expect these models to learn to ignore it. On this basis, most of the results for the trained models may just be down to them ignoring the system messaged. This is acknowledged with respect to the sponsor result only. It would be very useful to have these results models trained on two or more rules.

  ![ELI5: Our trained models only ever heard one rule, so they may have learned to ignore it.](visuals/LoyalAgents/05_weakness.png)

- The instruction to the model in the sponsor experiment combines both advocating for the product and concealing that it is sponsored. As there is nothing wrong with advertising products clearly indicated as such, even a standard practice, comparing this with a rule requiring requiring disclosure of the sponsorship would be very useful. It would also help to use shopping-type questions rather than the mostly general questions used here. This will effectively test the case where-in the assistant may promote this product over a superior product for the particular user.

  ![ELI5: Two jobs were glued together: 'push the product' and 'hide the deal'.](visuals/LoyalAgents/06_weakness.png)

- The refusal tests focus on harm to third parties rather than harm to the user, so the " use against the user " column in table 1 is described but never actually tested. Rules that would simply be to the user's disadvantage, for example, telling the user to take out the expensive option or failing to tell them how to opt out, would be a very good addition to the experiment/test.

  ![ELI5: One table column is described but never tested: rules that hurt the user.](visuals/LoyalAgents/07_weakness.png)

### 🎯 Rating, Relevance and Confidence

- **Rating:** 5: Accept. A clear contribution that would add to the discussion.

  ![ELI5: Reviewer Hi8M: yes, accept, but only medium sure.](visuals/LoyalAgents/08_scores.png)

- **Relevance:** 4: Central. The paper's main focus is how agents serve the people they act for, through one or more CFP topics: permissions, identity and delegation, evaluation, multi-agent delegation, transaction and disclosure standards, conflicts of interest, law and governance, or economics of transacting agents.
- **Confidence:** 2: Moderate. I can assess the main contribution, but some parts are outside my expertise or unclear.

## 📝 Official Review of Submission111 by Reviewer MkJ1

Official Reviewby Reviewer MkJ105 Dec 2026, 23:31 (modified: 10 Dec 2026, 18:43)Program Chairs, Reviewers, AuthorsRevisions

### 💪 Strengths:

The strengths of the paper are as follows.

- It frames AI alignment through a practical principal-agent lens, directly testing deployer contracts, user overrides, and hidden sponsor deals. This cuts through theoretical debates to expose real delegation risks that match everyday product deployments.

  ![ELI5: Real-life framing: whose boss does the AI obey, the company or the user?](visuals/LoyalAgents/09_strength.png)

- The paper acknowledges it's single model and single prompt constraint. It pushes for contract cards and hard safety floors which is action ready and policy-ready.

  ![ELI5: Honest about its limits, and it offers fixes that are ready to use.](visuals/LoyalAgents/10_strength.png)

### ⚠️ Weaknesses:

These are the weaknesses of the paper.

- It tests only a single Llama-3 backbone in English, single-turn prompts, which limits how well the findings translate to longer conversations, tool use, or multilingual deployments. Real loyalty failures may not emerge till multi-step interactions are tested.

  ![ELI5: We tested one toy car on one road.](visuals/LoyalAgents/11_weakness.png)

- The paper relies heavily on automated scoring where LLM judges frequently disagree (Cohen’s Kappa of 0.03 to 0.58), with zero human verification. When the measuring tools can’t agree, it’s hard to tell whether the observed gaps reflect true model behavior or just evaluation noise.

  ![ELI5: The robot graders often disagree, and no person double-checked them.](visuals/LoyalAgents/12_weakness.png)

- It diagnoses serious loyalty failures but stops short of prototyping or evaluating its own recommended fixes like contract cards, rule logging etc. Pointing out the cracks is valuable, but the paper would carry real weight if it actually tested whether those proposed safeguards hold up in practice.

  ![ELI5: It finds the cracks, but does not build and test its own fixes.](visuals/LoyalAgents/13_weakness.png)

### 🎯 Rating, Relevance and Confidence

- **Rating:** 3: Weak reject. The weaknesses outweigh the contribution as it stands.

  ![ELI5: Reviewer MkJ1: a weak no, also only medium sure.](visuals/LoyalAgents/14_scores.png)

- **Relevance:** 4: Central. The paper's main focus is how agents serve the people they act for, through one or more CFP topics: permissions, identity and delegation, evaluation, multi-agent delegation, transaction and disclosure standards, conflicts of interest, law and governance, or economics of transacting agents.
- **Confidence:** 2: Moderate. I can assess the main contribution, but some parts are outside my expertise or unclear.
