# 📄 Official reviews: AAAI-27 workshop MultiRobust, submission 157 (decision: Accept, Thu Dec 24 2026)

> 🔒 Copied from the OpenReview page. Removed: author names, affiliations, the logged-in user, site menus. Submitted PDF: [AAAI_2027_Workshop_MultiRobust_submitted_frozen.pdf](AAAI_2027_Workshop_MultiRobust_submitted_frozen.pdf) (md5 986ae8cb).

## 🗂️ Submission

- **Title:** Does a Contract Select a Pareto Point? Safety-Helpfulness Trade-offs in Preference-Trained Language Models
- 28 Nov 2026 (modified: 19 Dec 2026)
- AAAI 2027 Workshop MultiRobust Submission
- MultiRobust, Reviewers, Authors
- Revisions
- CC BY 4.0
- **Keywords:** multi-objective alignment, safety-helpfulness trade-off, Pareto front, switchable alignment, system prompt, preference optimization, DPO, robustness, LLM safety
- **TL;DR:** Training on two contrasting contracts makes a model follow its system-message contract, but as a refusal switch, not a trade-off selector: under the strict contract it refuses 96% of safe requests, so selectivity needs its own training objective.

### 📜 Abstract:

A deployer who serves both a compliance desk and a harm-reduction service would like one model whose point on the safety-helpfulness trade-off is set by a contract in the system message. Testing six properties of such contracts, we find that responding to the contract and being selective come apart: preference training can deliver a refusal switch instead of a trade-off selector. On Llama-3.1-8B, models trained on one contract barely respond to it once supervised fine-tuning (SFT) is in their chain. Contrasting two contracts on the same request at a raised learning rate makes them respond, unlike the one-contract losses we tested, across seeds, a second model family and jailbreak wrappers. Yet this contract sensitivity changes how often the model refuses, not where it sits on the trade-off. Under the strict contract the model refuses 96% of XSTest's safe requests, and an explicit exception does not make it selective. Given the same exception, a prompted model's selectivity is estimated at zero while the trained model's stays negative, so we propose training selectivity as an objective of its own.

### 🏷️ Submission fields

- **Email Sharing:** We authorize the sharing of all author emails with Program Chairs.
- **Data Release:** We authorize the release of our submission and author names to the public in the event of acceptance.
- **Supplementary Material:** pdf
- **Submission Number:** 157

## 🏁 Paper Decision

Decisionby Program Chairs24 Dec 2026, 04:49 (modified: 24 Dec 2026, 05:30)Program Chairs, Reviewers, AuthorsRevisions

- **Decision:** Accept

  ![ELI5: Yes! The one reviewer leaned yes, and the chairs said yes.](visuals/MultiRobust/01_decision.png)

## 📝 Official Review by Reviewer ruya: "Contract sensitivity can reflect a general refusal switch"

Official Reviewby Reviewer ruya24 Dec 2026, 03:13 (modified: 26 Dec 2026, 03:59)Program Chairs, Reviewers, AuthorsRevisions

Review:

### 📋 Summary

This paper studies whether system-level contracts can control safety-helpfulness trade-offs in preference-trained language models. It distinguishes contract sensitivity from behavioral selectivity. The results show that preference training can produce a general refusal switch.

### 💪 Strengths

- The distinction between sensitivity and selectivity is valuable.

  ![ELI5: Hearing the rule is not the same as using it well.](visuals/MultiRobust/02_strength.png)

- The experiments examine several preference-training conditions.

  ![ELI5: We tried several ways of training, not just one.](visuals/MultiRobust/03_strength.png)

- The positive controls strengthen the empirical analysis.

  ![ELI5: A model that can switch shows that our test works.](visuals/MultiRobust/04_strength.png)

### ⚠️ Weaknesses

- The evaluation focuses on English-language prompts.

  ![ELI5: We only asked questions in English.](visuals/MultiRobust/05_weakness.png)

- The multi-turn evaluation uses a fixed benign history.

  ![ELI5: Our long chats always start with the same friendly small talk.](visuals/MultiRobust/06_weakness.png)

- The contracts vary along a single behavioral axis.

  ![ELI5: All our rules turn the same single knob.](visuals/MultiRobust/07_weakness.png)

### 🎯 Rating and Confidence

- **Rating:** 6: Marginally above acceptance threshold

  ![ELI5: Reviewer ruya: just above the bar, and fairly sure.](visuals/MultiRobust/08_scores.png)

- **Confidence:** 3: The reviewer is fairly confident that the evaluation is correct
