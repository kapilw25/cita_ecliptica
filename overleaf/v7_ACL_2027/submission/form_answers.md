# 📝 ACL form: what goes in each box

- 🔗 [Open the form](https://openreview.net/group?id=aclweb.org/ACL/ARR/2027/January)
- ⏰ Paper and author list lock Tue Jan 5, 3:59 AM PST
- 🕐 Other boxes stay editable 48 hours longer

## 📎 Files

<!-- joined-words: max=3 --> <!-- why: exact file names -->
| 📦 Box | 📄 File |
|---|---|
| PDF | `acl_submission.pdf` |
| PDF Source Files | `paper_source.zip` |
| Explanation Of Revisions PDF | `arr_revisions.pdf` |
| Software | `code_anonymous.zip` |
| Data | `data_ecliptica30k.zip` |

## ✍️ Text to paste

Title

```text
Can One Contract Teach a Switch? Contract-Conditioned Preference Training, and How Evaluations Manufacture Switches
```

Abstract

```text
A deployer who rewrites a safety contract in the system message expects the model to change its behavior. We find what makes preference training deliver that switch: contrast. We prove that when each contract has its own parameters, the training loss splits into one term per contract, so learning one contract teaches nothing about switching between two others. Llama-3.1-8B shares its parameters across contracts, yet the pattern holds: two contracts per request teach a large switch (refusal gap +0.50), and one contract at matched steps teaches less than a tenth of it. The pattern repeats on Qwen3 at four sizes. Surprisingly, the contracts need not mention safety: two office notes open a switch just as large, and two writing styles open one as well. The switch needs a contrast, not a contract. This also solves a puzzle: why did models trained on one contract once look switchable? We find that two evaluation errors manufactured most of that switch and amplify each other: missing parent adapters and refusals counted by phrases. Our six checks catch both in any adapter with one command. They also reveal the open challenge: the trained switch carries partly to other safety-first wordings and hardly beyond, where prompting an instruction-tuned model still leads. ECLIPTICA-30K, our benchmark of 100 contract types, takes the test beyond refusal: a prompted model follows its contract on all ten axes, and models trained on one contract barely move. Contract switching can be taught: train the contrast, and test the model that ships.
```

Keywords

```text
safety alignment, preference optimization, system prompts, evaluation methodology, benchmark
```

Research Area Keywords

```text
safety, fine-tuning, prompting, robustness, transfer
```

Previous URL

```text
https://openreview.net/forum?id=QxSUhHvdoI
```

Existing Preprints

```text
https://arxiv.org/abs/2612.41630, https://arxiv.org/abs/2601.06157
```

## ☑️ Choices

| ❓ Box | ✅ Pick | 💡 Why |
|---|---|---|
| Paper Type | Long | 8 pages |
| Research Area | Language Modeling | same as March; safety is listed there |
| Contribution Types | Model analysis & interpretability | main contribution |
| Languages Studied | English, Spanish, German, Thai | all four tested |
| Preprint Status | There is a non-anonymous preprint | arXiv is public |
| Preferred Venue | ACL | target |
| License | CC BY 4.0 | only option |

## 👤 Only you can answer

| ❓ Box | 💡 Help |
|---|---|
| Authors | add all co-authors, in final order |
| Service Contributor | Vasu Sharma, OpenReview profile |
| Author changes | two authors added, text given in chat |
| Same or new reviewers | same: 29 of 32 concerns fixed |
| Same or new area chair | same area chair |
| Public anonymous preprint | March answer was yes |
| Visa and country | the presenter's own facts |
| Consents and checklist | read, then agree for all authors |
