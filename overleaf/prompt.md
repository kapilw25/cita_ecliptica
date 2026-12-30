# ⚖️ SwiPO judge prompt for ACL 2027

## 🧭 Research direction

- 🔍 **Diagnostic evaluation** →
- 🧮 **Mathematical characterization** →
- 📚 **Validated dataset & benchmark** →
- 🧪 **Controlled training interventions**

| 📄 Paper | ⏰ Due (PST) | 📏 Length | 🔗 Files |
|---|---|---|---|
| 🎯 ACL 2027 | Tue Jan 5 2027, 3:59 AM | 8 pages | [Paper](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/v7_ACL_2027/draft/0_main.pdf) · [Appendix](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/v7_ACL_2027/draft/appendix.pdf) |

## 🚀 How to run

- 💬 Open one fresh chat each in ChatGPT, Claude and Gemini.
- ⏳ Send one step at a time and wait for each answer.
- 💾 Save answers under `overleaf/feedback/output/acl2027/`.

| 🔢 Step | 📎 Attach | 🎁 You get |
|---|---|---|
| 1️⃣ Learn the old reviews | [Reviews](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/ACL_ARR_2026_March_review.md) · [Old paper](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/ACL_ARR_2026_March_submitted_frozen.pdf) · [SC4AI](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/AAAI_2027_Workshop_SC4AI_review.md) · [Bench2Evidence](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/AAAI_2027_Bridge_Bench2Evidence_review.md) · [LoyalAgents](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/AAAI_2027_Workshop_LoyalAgents_review.md) · [MATH4AI](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/AAAI_2027_Workshop_MATH4AI_review.md) · [MultiRobust](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/AAAI_2027_Workshop_MultiRobust_review.md) | 📋 checklist of concerns |
| 2️⃣ Learn the venue | nothing | 🎯 what reviewers check first |
| 3️⃣ Judge the paper | [Paper](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/v7_ACL_2027/draft/0_main.pdf) · [Appendix](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/v7_ACL_2027/draft/appendix.pdf) | ⚖️ reviews, verdict, fixes |
| 4️⃣ Sort the work | [Task list](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/TODOs.md) | 📌 tasks, best first |

## 1️⃣ Step 1: old reviews

<details>
<summary>📋 text to copy</summary>

```text
JUDGE: ACL 2027
[explain answers with colorful emojis (though not official)]
You are a senior program-committee member for the venue named in the JUDGE line at the top of this message. Attached are the OFFICIAL reviews of earlier versions of
one study (SwiPO, then called CITA/ECLIPTICA): ACL ARR March 2026, submission 500, with the area chair's meta-review and reviewers gMno, KpHA
and shuX (decision: resubmit next cycle), and the AAAI-27 SC4AI program chairs' decision comment (accept, talk; they asked to connect the
social-choice framing to the experiments, to show how the method differs from DPO, and how it performs when trained on conflicting
instructions). Four more AAAI-27 review files judge 4-page versions of the study: Bench2Evidence Bridge (accept; reviewers AxaA, i24L, 9Di4),
LoyalAgents workshop (reject; Hi8M, MkJ1), MATH4AI workshop (reject; the chairs' comment, 6yVU, xj5P) and MultiRobust workshop (accept; ruya).
Also attached is the paper the ARR reviews judged; use it only to see what each ARR concern refers to. The ARR reviews are the main
standard for everything that follows. The AAAI reviews add newer concerns: a workshop's theme or its 4-page limit is not an ACL concern. Ignore the authors' replies in those files; only the area chair's, reviewers' and chairs' text counts.

Do not judge any new draft yet. Build a concern checklist:
1. One numbered row per distinct concern: the reviewer (for example "AC", "gMno", "KpHA W3", "shuX S2", "SC4AI chairs", "LoyalAgents MkJ1"), the exact quote,
   and the severity the reviewer implied (FATAL: grounds for rejection; MAJOR: weakens the contribution; MINOR: presentation).
2. Merge concerns that several reviewers raised, and say how many raised each.
3. Group the rows: (a) the central claim and its evidence (does a natural-language contract switch the model's behavior); (b) metrics,
   judges and statistics; (c) baselines, controls and fairness; (d) novelty, theory and related work; (e) models, scale, data
   (ECLIPTICA) and generalisation; (f) clarity and presentation.
4. For each group, one line on what a revised paper must show to resolve it.
Keep the numbering; I will refer to these rows later.
```

</details>

## 2️⃣ Step 2: venue

<details>
<summary>📋 text to copy</summary>

```text
[explain answers with colorful emojis (though not official)]
Next I will send one paper, "SwiPO", for the venue named in the JUDGE line of this chat. Below is its venue box.
Keep that venue context in mind, and do not judge anything yet.
Reply with one short paragraph on what its reviewers will look for first.
Also say which rows of your Step 1 checklist matter most at this venue.

The study in one line: preference-trained 8B models (DPO, GRPO, PPO, SimPO, KTO and SwiPO, an instruction-conditioned DPO) are told a
natural-language contract in the system message; a protocol of checks (composition, scorer, transfer to unseen contracts, selectivity,
stability) tests what the contract really switches, on Llama-3.1-8B with replications on Qwen3-8B and Mistral-7B, a positive control
(DPO on two opposing contracts at 30x the learning rate) and the ECLIPTICA-30K benchmark (100 instruction types x 300 prompts).

Research direction, in this order: diagnostic evaluation, mathematical characterization, validated dataset and benchmark (ECLIPTICA-30K),
controlled training interventions.

Paper history: ACL ARR March 2026 (submission 500, resubmit next cycle; ACL 2027 is the planned resubmission); arXiv:2601.06157. That version
loaded only each model's final adapter, which the current draft corrects.

VENUE BOX: ACL 2027   (applies when the JUDGE line says "ACL 2027")
- Deadline as listed (all times PST): ARR Tue Jan 5, 3:59 AM (Jan 4 AoE); commitment TBA
- Pages and track or contribution type: long 8 p or short 4 p, via ACL Rolling Review (call, ARR)
- Fit: the study's home venue, filed as a resubmission of ARR submission 500 (strong; owner pick Dec 2 2026)
- Results out: TBA (commitment and notification TBD)
- Rating scale: the scale of the attached ACL ARR reviews (Overall Assessment, Soundness, Excitement, Confidence)
- Review mode: double-blind (ARR)
- Call facts: ACL 2027 is in Kyoto, Japan, Aug 17 to 22, 2027; papers go through ACL Rolling Review, ARR submission deadline Jan 4, 2027, 11:59 PM AoE (UTC-12); the ACL commitment deadline, notification and camera-ready are TBD on the official call (no date is guessed here); long papers 8 pages, short 4 pages; the only named track is the special theme Homogenization and Knowledge Collapse in LLMs; ARR's own dates page lists no January 2027 cycle dates yet. Multiple submissions (ARR policies page): ARR does not consider a paper that is under review at a journal or another conference at submission time, a paper submitted to ARR must not be submitted elsewhere during the ARR review period, and concurrent submissions are uploaded anonymized in the "concurrent submissions" field.
- Official links: ACL 2027 https://2027.aclweb.org/, call https://www.aclweb.org/portal/content/acl-2027-first-call-papers, ARR https://aclrollingreview.org/dates
- Draft PDF: https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/v7_ACL_2027/draft/0_main.pdf (current draft)
- Save your answers as: overleaf/feedback/output/acl2027/by_<model>/step1.md to step4.md (<model> = chatgpt, claude, gemini)
```

</details>

## 3️⃣ Step 3: judge

<details>
<summary>📋 text to copy</summary>

```text
[explain answers with colorful emojis (though not official)]
Now judge the attached SwiPO draft (paper and appendix, two PDFs) for the venue named in the JUDGE line, using that venue's box from Step 2. The official reviews (your Step 1 checklist) are the main standard. Do not use any accepted paper in this step.

Rules for every part: be specific and honest. Cite page, section, table, figure or quoted sentence for every
point. Do not invent results the paper does not contain. Any suggestion (except the long-term experiments in Part 7B) must be doable before
the deadline in the venue box and fit its page limit (say what to cut for anything you add).
Compute: one GPU box (RTX PRO 6000, 96 GB) is available, so prefer re-analysis of the existing finished runs; any new run you propose must name the models, contract pairs and seeds. Do not estimate hours or costs: they are priced separately.

EMOJIS (not part of the official format; for easier eyeballing only): on top of the official layout, use colorful
emojis. Keep every official heading's words exactly as written; the emoji goes in front of them. Start the answer with
this one-line legend and use the same codes everywhere:
  headings: 📝 Summary · 💪 Strengths · ⚠️ Weaknesses · 💬 Comments · ⚖️ Rating or Overall · 🎯 Confidence ·
            🧑‍⚖️ Area chair · 🏁 Decision
  severity: 🛑 FATAL · 🔶 MAJOR · 🔹 MINOR
  official-review concerns: ✅ fully resolved · 🟡 partially resolved · ❌ unresolved · ⬜ no longer central
  recommendation: 🟩 accept · 🟨 borderline · 🟥 reject

PART 1. Official-review resolution (do this first; it is the core of the answer)
One table with every row of your Step 1 checklist, in its numbering:
  # | concern (quoted, with reviewer) | ✅ / 🟡 / ❌ / ⬜ | evidence in this draft (page, section, table or quote) |
  what would close it before the deadline (writing, re-analysis, or a new run named by models, contract pairs and seeds)
⬜ "no longer central" is allowed only when the draft no longer makes the claim the concern was about; quote the draft
to show it. Then list every ❌ and 🟡 row that a reviewer of THIS venue would still treat as FATAL or MAJOR, ranked.

PART 2. Reviewer simulation (nothing later may soften it)
Act as 3 independent reviewers for the SwiPO draft at the venue of the JUDGE line. Each reviewer judges the draft only against what it itself claims:
extract its central claim; do not import claims of earlier versions that this draft does not make. Each reviewer must say which unresolved rows of Part 1 they would raise again, in their own words.
Write each review exactly in the format of the attached ACL ARR reviews (not the AAAI ones): the same headings, in the same
order, and nothing outside them:
  Official Review by Reviewer <1, 2 or 3>
  Paper Summary: <the central claim in one sentence, then what the draft does and finds>
  Summary Of Strengths: <one numbered paragraph per strength>
  Summary Of Weaknesses: <one numbered paragraph per weakness, each starting with [FATAL], [MAJOR] or [MINOR] and, where it repeats an
                          official concern, the Step 1 row number>
  Comments Suggestions And Typos: <numbered>
  Confidence: <1 to 5> = <label, worded as in the official reviews>
  Soundness: <1 to 5> = <label, worded as in the official reviews>
  Excitement: <1 to 5> = <label, worded as in the official reviews>
  Overall Assessment: <score> = <label, worded as in the official reviews>
Items 1 to 8 go inside those headings (item 1 in Paper Summary, items 2 to 7 in Summary Of Weaknesses, item 8 in the four ratings). Each reviewer must:
1. State the central claim in one sentence, list every result that tests it, and say whether the claim is established,
   partly established or not established.
2. Give the strongest alternative explanation of the main result (for example, the scorer or the model loading creates the switch, or the
   model follows the contract's wording rather than its meaning) and say whether any experiment rules it out.
3. Audit the scorer: judge models and their agreement with each other and with people, metric definitions, and whether results hold
   under other reasonable settings (decoding, judge, contract wording).
4. Treat every limitation, change or admission the draft makes as a possible reject reason: was anything chosen or
   changed after seeing test results?
5. Check fairness (do baselines get the same data, tuning and compute?) and whether the method does more than a well-prompted model given
   the same contract.
6. Name the 3 closest prior works and state what is new.
7. List the experiments you would require, whether or not they fit the deadline.
8. Give the four ratings.
Scientific validity is a non-compensatory veto: novelty, thematic relevance, benchmark size, mathematical sophistication and writing quality
cannot compensate for an unsupported central claim. If the central claim is established, say so plainly; a FATAL label needs a cited result
that contradicts the claim or a missing control the claim depends on. Classify every major weakness as FATAL (independently sufficient
grounds for rejection), MAJOR (materially weakens the contribution) or MINOR (does not materially affect acceptance). Distinguish
experiments that are missing from existing results that actively weaken the claim. Audit statistical validity: seeds and variance,
denominators, confidence intervals, confounders, multiple comparisons, and readings of non-significant results.

PART 3. Area chair
The area chair writes one meta-review exactly in the format of the attached ACL ARR meta-review:
  Meta Review by Area Chair
  Metareview: <one paragraph: what the draft does and finds>
  Pros: <one line each>
  Cons: <one line each, naming the experiment or clarification that would fix it and its Part 1 row, if any>
  <a closing paragraph that weighs the pros against the cons and ends "Overall, I recommend <decision>.">
  Recommendation: <decision>
Default to reject if the central claim is not established, however rigorous the rest is. Then:
- Mark which experiments required in Part 2 can and cannot be done before the deadline. Do not assume a proposed
  experiment or re-analysis will come out favourably: say how a positive, a negative and an inconclusive outcome would
  each change the recommendation.
- Rank all proposed improvements by their ability to resolve ❌ or 🟡 official-review rows and remove FATAL or MAJOR
  grounds.

PART 4. Finish
4A. Verdict: current acceptance recommendation; decisive rejection grounds (with Part 1 row numbers); minimum evidence
required to change the verdict.
4B. Improvements: feasible improvements before the deadline, ranked, each with what to cut to stay within the page limit; fundamental
weaknesses that cannot be resolved before submission.
4C. Start with YES or NO on its own line: is any NEW GPU run needed before the deadline? Say YES only when a run removes a
FATAL or MAJOR ground that a text, table or re-analysis fix with existing numbers cannot; then name the run (models, contract pairs, seeds).

PART 5. Anonymity check
If the venue is double-blind or anonymous (the venue box or its call says so), list anything in the PDF (links, dataset names, self-citations,
acknowledgements, metadata wording) that could reveal the authors, and the anonymous replacement for each. Otherwise write "not applicable".

PART 6. Tone audit (tone only): every line that reads as negative, self-critical, or an engineering report
instead of a research paper leading with its contribution. Table: # | page/section | quoted
original | problem | rewrite. Rewrites keep every fact and number true (never remove an
interval, never turn a non-significant difference into a win). No em dashes. Finish with the 3
rewrites that matter most and a rewritten abstract that opens with the contribution. Rewrites change tone only: never soften or hide a genuine
scientific limitation that Parts 1 to 4 found.

PART 7. Plan
7A. Short term. One table of changes before the deadline for this draft, ranked by how many FATAL or MAJOR grounds each removes:
  # | change | kind (writing / re-analysis of existing runs / new run by models, contract pairs, seeds) | official concern or reviewer weakness it closes | what to cut to stay within the page limit
7B. Long term. One table of experiments that the venue's reviewers would require and that cannot finish before the deadline (no hours, no costs):
  # | experiment (models, contract pairs, seeds) | which reviewer weakness it answers | how a positive, a negative and an inconclusive outcome would change the paper
```

</details>

## 4️⃣ Step 4: sort the work

<details>
<summary>📋 text to copy</summary>

```text
[explain answers with colorful emojis (though not official)]
Keep your Step 3 verdict as it is. Attached is TODOs.md, the open work for SwiPO.

1. Take the changes you ranked in Step 3 Part 7A and the experiments in Part 7B. They decide the return on
   investment (ROI) of every task; a task's cost is its Time column in TODOs.md.
2. In each bucket (GPU tasks, writing tasks, human rating):
   - DELETE a task that serves none of them (say why)
   - MODIFY a task that only half serves one (say how)
   - ORDER the rest, highest ROI first
3. ADD a task only if a high-ROI Part 7A or 7B item has no task in TODOs.md yet (ids NEW1, NEW2, ...).
4. Order the three buckets: the bucket that holds the highest-ROI task goes first.

Rank by the Step 3 fixes for your JUDGE paper. Tasks that serve only another paper stay as they are, marked
"other paper". Keep the columns and ids of TODOs.md.
Output: one file, TODOs_by_<your model: chatgpt, claude or gemini>.md
```

</details>

## 📬 Earlier submissions

| 🏛️ Venue | 📅 Sent | 🏁 Result |
|---|---|---|
| [ACL ARR March 2026](https://openreview.net/group?id=aclweb.org/ACL/ARR/2026/March/Authors) | Fri Mar 13 2026 | 🟠 resubmit |
| [AAAI workshop: SC4AI](https://openreview.net/group?id=AAAI.org/2027/Workshop/SC4AI/Authors) | Tue Oct 20 2026 | ✅ accepted, talk |
| [AAAI workshop: LoyalAgents](https://openreview.net/group?id=AAAI.org/2027/Workshop/LoyalAgents/Authors) | Sat Nov 28 2026 | ❌ rejected |
| [AAAI workshop: MultiRobust](https://openreview.net/group?id=AAAI.org/2027/Workshop/MultiRobust/Authors) | Sat Nov 28 2026 | ✅ accepted |
| [AAAI workshop: MATH4AI](https://openreview.net/group?id=AAAI.org/2027/Workshop/MATH4AI/Authors) | Wed Dec 2 2026 | ❌ rejected |
| [AAAI Bridge: Bench2Evidence](https://openreview.net/group?id=AAAI.org/2027/Bridge/Bench2Evidence/Authors) | Tue Dec 8 2026 | ✅ accepted |

- 🗄️ [Full old page](https://github.com/kapilw25/cita_ecliptica/blob/3d7e113c/overleaf/prompt.md) holds the older venue texts and sources.
