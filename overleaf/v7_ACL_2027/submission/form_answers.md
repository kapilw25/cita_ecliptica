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
A deployer who rewrites a safety contract in the system message expects a contract-conditioned model to change its behavior. We show when preference training can deliver that switch. When each contract has its own parameters, a contract-conditioned preference loss splits into one term per contract. Training on one contract then says nothing about the switch between two unseen contracts, which moves only if the contracts share parameters. On Llama-3.1-8B, two contracts per request open a large switch on the trained contract pair (judge gap +0.50), while one contract at matched steps opens almost none. Two office notes that say nothing about refusing open one just as large, and two writing styles open one as well. The switch needs a contrast, not a contract. Why, then, did models trained on one contract look switchable? We trace most of the switch an earlier evaluation reported to the evaluation itself: it loaded each model without the adapters it was trained on and counted refusals by phrases, and the two errors amplify each other. The trained switch is also narrow. It nearly vanishes outside its own safety boundary, while simply prompting an instruction-tuned model switches it the right way on all five contract pairs it never saw. On ECLIPTICA-30K, our benchmark of 100 contract types, models trained on one contract barely respond to any kind of contract. Contract switching must be trained as a contrast, and measured on the checkpoint that ships.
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
