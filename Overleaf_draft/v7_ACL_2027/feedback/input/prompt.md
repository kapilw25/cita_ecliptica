# Judge prompt: SwiPO for ACL 2027 (main conference, via ARR)

Built Mon Nov 30 2026 (owner: main-conference targets after the AAAI-27 workshops; venue picked by web search, see
Overleaf_draft/v6_AAAI27_workshops/TODOs.md). Same three-step format as the workshop prompt
(Overleaf_draft/v6_AAAI27_workshops/feedback/input/prompt.md).

- STEP 1 attachment: `feedback/input/prev_acceptances/pdf/acl24_00_combined_5main.pdf` (5 papers accepted at ACL 2024 main conference).
  The PDFs are papers by other authors, so they stay local and git-ignored (public repo); fetch them from the arXiv links below.
- STEP 2 attachment: none (venue context only).
- STEP 3 attachment: the SwiPO draft for this venue, `v7_ACL_2027/0_main.pdf` (not built yet).
- Save each judge's answers to `v7_ACL_2027/feedback/outputs/by_<model>/step1.md`, `step2.md`, `step3.md` (`<model>` = chatgpt, claude, gemini).

## STEP 1 (attach the combined PDF of 5 accepted papers)

```text
You are a senior reviewer for ACL 2027 (main conference, via ARR) in LLM alignment and safety. The attached PDF joins 5
papers ACCEPTED at ACL 2024 main conference, in this order:
(1) Navigating the OverKill in Large Language Models (starts page 1; https://arxiv.org/abs/2401.17633)
(2) SafeDecoding: Defending against Jailbreak Attacks via Safety-Aware Decoding (starts page 14; https://arxiv.org/abs/2402.08983)
(3) How Johnny Can Persuade LLMs to Jailbreak Them (starts page 34; https://arxiv.org/abs/2401.06373)
(4) Steering Llama 2 via Contrastive Activation Addition (starts page 64; https://arxiv.org/abs/2312.06681)
(5) Arithmetic Control of LLMs for Diverse User Preferences: Directional Preference Alignment (starts page 83; https://arxiv.org/abs/2402.18571)

Read all 5. Then write a calibration sheet I will use to judge a new paper:
1. For each paper, 3 lines: core claim, the main evidence, and what most likely got it accepted.
2. The common bar for acceptance at this venue: framing, novelty statement, evidence level
   (models, scales, seeds, baselines, human evaluation), statistics, figures, writing tone.
3. What these papers get away with (weaknesses that did NOT block acceptance).
4. The one sentence per paper that best sells its novelty (quote it).
5. How they write about limitations and negative results.
6. How they handle evaluation evidence: repeated runs, intervals, scorer validation, ablations.
7. What a submission must show to be accepted here, and what it may leave to the appendix.

Be concrete, cite page numbers. Do not judge any other paper yet; I will send it next.
```

## STEP 2 (no attachment: the venue)

```text
Next I will send one paper, "SwiPO", for ACL 2027 (main conference, via ARR). Keep this venue context in mind; do not
judge anything yet. Reply with one short paragraph on what its reviewers will look for first.

ACL 2027 reviews through ACL Rolling Review: Soundness (1-5), Excitement (1-5), Overall Assessment, Reproducibility, plus a mandatory Limitations section and the Responsible NLP checklist. Long papers: 8 pages, double-blind, anonymity period rules apply to arXiv versions. Reviewers in the Ethics, Bias and Fairness / Safety and Alignment areas expect careful evaluation of LLM behavior, human validation of automatic scorers, and clear framing against prior work.
Format: long paper, 8 pages of main text; references, Limitations and Ethics sections and appendices do not count. Deadline: ARR submission Mon Jan 4, 2027; confirm the time on 2027.aclweb.org.
The study has earlier non-archival versions at AAAI-27 workshops and an arXiv preprint
(arXiv:2601.06157); an earlier version was reviewed at ARR (March 2026) and not accepted.
```

## STEP 3 (attach the draft PDF; the draft is not built yet)

```text
Now judge the attached SwiPO draft for ACL 2027 (main conference, via ARR). Use your Step 1 calibration sheet as the bar.

Rules: be specific and honest. Cite page, section, table, figure or quoted sentence for every
point. Do not invent results the paper does not contain. Any suggestion must be doable before
the deadline (ARR submission Mon Jan 4, 2027; confirm the time on 2027.aclweb.org) and fit the page limit (long paper, 8 pages of main text; references, Limitations and Ethics sections and appendices do not count); say what to cut for anything you add.
A GPU is available: new evaluation runs on existing checkpoints and small new training runs
(about 2 GPU-hours each on Llama-3.1-8B LoRA) are allowed.

PART A. Acceptance probability: one number (0 to 100%) at ACL 2027 (main conference, via ARR), one paragraph why; the 3
things most likely to make a reviewer reject, and the 3 strongest points.

PART B. Ten rubrics: choose the 10 that ACL 2027 (main conference, via ARR) reviewers weigh most for this paper (justify
each in one line). Table: rubric | why it matters here | score /10 | evidence (page/section) |
the one change that adds the most. Total /100, compared with the 5 accepted papers.

PART C. Improvements before the deadline: up to 5, ranked by expected score gain. For each:
what it shows, what it needs (existing numbers, re-analysis, or a new run with model, data and
GPU hours), where it goes, which rubric it raises and by how much; plus what to CUT.

PART D. Tone audit: every line that reads as negative, self-critical, or an engineering report
instead of a research paper leading with its contribution. Table: # | page/section | quoted
original | problem | rewrite. Rewrites keep every fact and number true (never remove an
interval, never turn a non-significant difference into a win). No em dashes. Finish with the 3
rewrites that matter most and a rewritten abstract that opens with the contribution.

PART E. Prior reviews: for each concern in the 3 ARR reviews below, say whether this draft
answers it (quote where) or not, and what still needs to change.
```

Prior official reviews (ARR, March 2026; the paper was not accepted):
- https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/ARR_feedback/Reviewer_KpHA.md
- https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/ARR_feedback/Reviewer_gMno.md
- https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/ARR_feedback/Reviewer_shuX.md
