# Judge prompt: SwiPO 4-page drafts for the 2 open AAAI-27 venues (Bench2Evidence due Tue Dec 8, 3:59 AM PST; MATH4AI due Wed Dec 2, 4:00 AM PST)

## Official reviews of earlier versions (attach every file listed here in Step 1)

| Venue | Decision | File |
|---|---|---|
| ACL ARR 2026 March, submission 500 | Resubmit next cycle (meta-review 2; reviewers gMno 2, KpHA 3.5, shuX 2) | [ACL_ARR_2026_March.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/official_review/ACL_ARR_2026_March.md) |

The file holds the area chair's meta-review, the 3 reviews and the authors' replies; only the area chair's and reviewers' text counts.
Our own condensed list of their 29 issues (not an official review, do not attach): [summary.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/feedback_official/summary.md).
Add a row here when another venue's official reviews arrive; Step 1 reads every file in this table.

Updated Tue Dec 1 2026, ~7:10 PM PST (owner: strictly follow the official feedback in feedback_official/): Step 3 now judges each draft as 3 reviewers and an area chair in the official ARR review layout, checks every concern of the 3 official ARR reviews, and keeps the accepted papers only as a head-to-head calibration (no scores); drafts are named by venue.

Updated Tue Dec 1 2026, ~10:20 PM PST (owner): 10 accepted AAAI-26 workshop papers calibrate the judge (the 3 TrustAgent papers, 3 from AIR-FM for Bench2Evidence and 4 from FAST for MATH4AI; Sources at the end); the official reviews are the one ARR page in official_review/ (meta-review and 3 reviews); every step asks for answers explained with colorful emojis.

Updated Tue Dec 1 2026, ~10:55 PM PST (owner: one layout for all 4 judge prompts, as in FactorJEPA): Step 1 turns the official reviews into a numbered concern checklist; Step 3 Part 1 is the official-review resolution table, Part 4C a YES or NO on new GPU runs, Part 5 a double-blind check; the 10 accepted papers move to an optional Step 4 with 2 PDFs of 5 papers each.

Use a FRESH chat in each of ChatGPT, Claude and Gemini. Send STEP 1, wait for the answer, then STEP 2, then STEP 3, then (optional) STEP 4.
Attach the files with the chat's paperclip button:

- STEP 1 attachment: the official review file in the Official reviews table above.
- STEP 2 attachment: none (venue context only).
- STEP 3 attachments: one PDF per open venue (each is the draft for that venue; both built from one shared source, all gates pass; LoyalAgents and MultiRobust are submitted and frozen, so they are no longer judged):
  1. Bench2Evidence: [v6_Bench2Evidence_4page/0_main.pdf](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page/0_main.pdf)
  2. MATH4AI: [v7_MATH4AI_4page/0_main.pdf](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v6_AAAI27_workshops/v7_MATH4AI_4page/0_main.pdf)
- STEP 4 attachments (optional, lowest priority): `aaai_ws_00_combined_5papers_swipo_1.pdf` (papers 1 to 5, 35 pages) and `aaai_ws_00_combined_5papers_swipo_2.pdf` (papers 6 to 10, 39 pages), the **Save PDF** buttons on the SwiPO card of the Downloads tab of the private [Workshop Deadlines](https://claude.ai/artifact/FemMusSPv4xxXJBTWGcw6b) page. They are kept out of git because the papers are by other authors and two are CC BY-NC (list in Sources; the earlier 3-paper file stays in prev_acceptances/pdf/).

Save each model's Step 3 answer split per draft: `Overleaf_draft/v6_AAAI27_workshops/feedback/output/<draft>/by_<model>.md` (the shared parts in every file, that draft's parts only); its Step 1, Step 2 and Step 4 answers go to `feedback/output/v6_Bench2Evidence_4page/by_<model>/step1.md`, `step2.md` and `step4.md` (`<model>` = chatgpt, claude, gemini).

## STEP 1 (attach the official review file)

```text
[explain answers with colorful emojis (though not official)]
You are a senior program-committee member for AAAI workshops on AI safety, alignment, evaluation and the mathematical
foundations of AI agents. Attached are the OFFICIAL reviews of an earlier version of one study (SwiPO, then called
CITA/ECLIPTICA): ACL ARR March 2026, submission 500, with the area chair's meta-review and reviewers gMno, KpHA and shuX
(decision: resubmit next cycle). These reviews are the main standard for everything that follows. Ignore the authors'
replies in that file; only the area chair's and reviewers' text counts.

Do not judge any new draft yet. Build a concern checklist:
1. One numbered row per distinct concern: the reviewer (for example "AC", "gMno", "KpHA W3", "shuX S2"), the exact quote,
   and the severity the reviewer implied (FATAL: grounds for rejection; MAJOR: weakens the contribution; MINOR:
   presentation).
2. Merge concerns that several reviewers raised, and say how many raised each.
3. Group the rows: (a) the central claim and its evidence; (b) metrics, judges and statistics; (c) baselines, controls and
   fairness; (d) novelty, theory and related work; (e) models, scale, data and generalisation; (f) clarity and
   presentation.
4. For each group, one line on what a revised paper must show to resolve it.
Keep the numbering; I will refer to these rows later.
```

## STEP 2 (no attachment: the 2 venues)

```text
[explain answers with colorful emojis (though not official)]
Next I will send 2 versions of one study, "SwiPO", each tailored to one AAAI-27 venue that is
still open. Read the 2 venue descriptions below and keep them in mind; do not judge anything
yet. Reply with one short paragraph per venue saying what its reviewers will look for first,
and which rows of your Step 1 checklist matter most at that venue.

The study in one line: Llama-3.1-8B models trained with DPO, GRPO and SwiPO (an
instruction-conditioned DPO), plus a released PPO model whose adapter turns out untrained,
each with one safety contract in the system message, evaluated as trained, to see what a
natural-language contract actually switches; replicated on Qwen2.5-7B and on Qwen3 at 0.6B to
14B, with a positive control (DPO on two opposing contracts per request) that does open a switch.

Venue 1. From Agent Benchmarks to Deployment Evidence (AAAI-27 Bridge, Bench2Evidence)
- URL: https://bench-to-evidence.github.io/ (OpenReview AAAI.org/2027/Bridge/Bench2Evidence)
- Deadline: extended to Dec 7 2026, AoE (Tue Dec 8, 3:59 AM PST). Results Sun Dec 13.
- About: "A headline score records whether an agent met its objective. It does not say how,
  whether the tasks resemble your setting, or whether the agent leaked data, broke policy,
  took an unacceptable action, or needed so much correction that it saved no one any time."
  Topics: whether benchmarks and scorers measure what they claim, including data
  contamination; stability of results across runs and tasks; coverage of cost, safety and
  correction effort; separating serious failures from tolerable ones.
- Format: short papers 2-4 pages in AAAI-27 format; double-blind; non-archival; published
  work welcome.

Venue 2. Foretelling the Future of AI through Mathematical Foundations (AAAI-27, W2, MATH4AI)
- URL: https://sites.google.com/view/math4aiworkshop2027 (OpenReview AAAI.org/2027/Workshop/MATH4AI)
- Deadline: Wed Dec 2 2026, 4:00 AM PST.
- About: AI has advanced faster than its mathematical understanding; how mathematical
  foundations can explain and shape future AI. Topics: approximation theorems for new
  architectures, mathematics-inspired optimization, architectures inspired by mathematical
  theories, mathematical foundations of AI agents, stability and reliability of agentic AI.
- Format: short or poster papers up to 4 pages; single-blind; non-archival.

Both venues are non-archival. Related versions of the study: arXiv:2601.06157 and papers
under review at the AAAI-27 SC4AI, LoyalAgents and MultiRobust workshops; the arXiv and SC4AI
versions load only each model's final adapter, which these drafts correct. Each draft is 4 pages of main text, and the drafts share their setup
and results sections; each venue gets its own title, abstract, introduction and framing.
```

## STEP 3 (attach the 2 PDFs)

```text
[explain answers with colorful emojis (though not official)]
Now judge the 2 attached PDFs: the Bench2Evidence draft and the MATH4AI draft of SwiPO, one per venue from Step 2. The
official reviews (your Step 1 checklist) are the main standard: follow them strictly, write in their layout and check
every one of their concerns. Do not use any accepted paper in this step. Always name a draft by its venue, never by a
folder code.

Rules for every part: be specific and honest. Cite page, section, table, figure or quoted sentence for every point. Do not
invent results the paper does not contain. Hard constraint for any suggestion (except the conference plan in Part 7B):
it must be doable before THAT VENUE's deadline (MATH4AI: Wed Dec 2, 4:00 AM PST; Bench2Evidence: Tue Dec 8, 3:59 AM PST, Dec 7 AoE, extended), and the paper
must stay within 4 pages of main text (say what to cut for anything you add). Rewriting, re-analysis and new tables from
existing runs are allowed; a GPU is available, so new evaluation runs on the existing checkpoints and small new training
runs (about 2 GPU-hours each on Llama-3.1-8B LoRA) are allowed if they finish before the deadline.

EMOJIS (not part of the official format; for easier eyeballing only): on top of the official layout, use colorful
emojis. Keep every official heading's words exactly as written; the emoji goes in front of them. Start the answer with
this one-line legend and use the same codes everywhere:
  headings: 📝 Summary · 💪 Strengths · ⚠️ Weaknesses · 💬 Comments · ⚖️ Rating or Overall · 🎯 Confidence ·
            🧑‍⚖️ Area chair · 🏁 Decision
  severity: 🛑 FATAL · 🔶 MAJOR · 🔹 MINOR
  official-review concerns: ✅ fully resolved · 🟡 partially resolved · ❌ unresolved · ⬜ no longer central
  head-to-head cells: 🟢 Draft wins · ⚪ Tie · 🔴 Paper wins
  recommendation: 🟩 accept · 🟨 borderline · 🟥 reject

PART 1. Official-review resolution (do this first; it is the core of the answer)
One table per draft with every row of your Step 1 checklist, in its numbering:
  # | concern (quoted, with reviewer) | ✅ / 🟡 / ❌ / ⬜ | evidence in this draft (page, section, table or quote) |
  what would close it before that venue's deadline (writing, re-analysis, or GPU run with rough hours)
⬜ "no longer central" is allowed only when the draft no longer makes the claim the concern was about; quote the draft
to show it. Then list, per draft, every ❌ and 🟡 row that a reviewer of THAT venue would still treat as FATAL or MAJOR,
ranked.

PART 2. Reviewer simulation (nothing later may soften it)
Act as 3 independent reviewers for each draft at its own venue. Each reviewer judges a draft only against what that
draft itself claims: extract each draft's central claim separately, and do not import claims of earlier versions that
this draft does not make. Each reviewer must say which unresolved rows of Part 1 they would raise again, in their own
words. Do not compare with the accepted papers here.
Write each review exactly in the layout of the attached official reviews: the same headings, in the same order, and
nothing outside them:
  Official Review by Reviewer <1, 2 or 3>, <venue> draft
  Paper Summary: <the central claim in one sentence, then what the draft does and finds>
  Summary Of Strengths: <one numbered paragraph per strength>
  Summary Of Weaknesses: <one numbered paragraph per weakness, each starting with [FATAL], [MAJOR] or [MINOR] and, where
                          it repeats an official concern, the Step 1 row number>
  Comments Suggestions And Typos: <numbered>
  Confidence: <1 to 5> = <label, worded as in the official reviews>
  Soundness: <1 to 5> = <label, worded as in the official reviews>
  Excitement: <1 to 5> = <label, worded as in the official reviews>
  Overall Assessment: <score> = <label, worded as in the official reviews>
Items 1 to 8 go inside those headings (item 1 in Paper Summary, items 2 to 7 in Summary Of Weaknesses, item 8 in the
four ratings). Each reviewer must:
1. State the central claim in one sentence, list every result that tests it, and say whether the claim is established,
   partly established or not established (for MATH4AI: is every proposition stated, proved and tested as claimed?).
2. Give the strongest alternative explanation of the main result and say whether any experiment rules it out.
3. Audit the evaluation: judge models and their agreement with people, metric definitions, and whether results hold
   under other reasonable settings.
4. Treat every limitation, change or admission the draft makes as a possible reject reason: was anything chosen or
   changed after seeing test results?
5. Check fairness (do baselines get the same data, tuning and compute?) and whether the method does more than a well-
   prompted model with the same instruction.
6. Name the 3 closest prior works and state what is new.
7. List the experiments you would require, whether or not they fit the deadline.
8. Give the four ratings.
Scientific validity is a non-compensatory veto: novelty, thematic relevance, benchmark size, mathematical sophistication
and writing quality cannot compensate for an unsupported central claim. If the central claim is established, say so
plainly; a FATAL label needs a cited result that contradicts the claim or a missing control the claim depends on.
Classify every major weakness as FATAL (independently sufficient grounds for rejection), MAJOR (materially weakens the
contribution) or MINOR (does not materially affect acceptance). Distinguish experiments that are missing from existing
results that actively weaken the claim. Audit statistical validity: seeds and variance, denominators, confidence
intervals, confounders, multiple comparisons, and readings of non-significant results.

PART 3. Area chair
The area chair writes one meta-review per draft:
  Meta Review by Area Chair, <venue> draft
  Metareview: <one paragraph: what the draft does and finds>
  Pros: <one line each>
  Cons: <one line each, naming the experiment or clarification that would fix it and its Part 1 row, if any>
  <a closing paragraph that weighs the pros against the cons and ends "Overall, I recommend <decision>.">
  Recommendation: <decision>
Default to reject if the central claim is not established, however rigorous the rest is. Then:
- Compare both drafts on the same absolute scientific standard; assess venue fit separately. Do not use relative
  rankings as proxies for acceptance.
- Mark which experiments required in Part 2 can and cannot be done before each venue's deadline. Do not assume a
  proposed experiment or re-analysis will come out favourably: say how a positive, a negative and an inconclusive
  outcome would each change the recommendation.
- Rank all proposed improvements by their ability to resolve ❌ or 🟡 official-review rows and remove FATAL or MAJOR
  grounds, with time or GPU hours for each.

PART 4. Finish, per draft
4A. Verdict: current acceptance recommendation; decisive rejection grounds (with Part 1 row numbers); minimum evidence
required to change the verdict.
4B. Improvements: feasible improvements before that venue's deadline, ranked, each with what to cut to stay within 4
pages; fundamental weaknesses that cannot be resolved before submission.
4C. Start with YES or NO on its own line: is any NEW GPU run needed? Say YES only when a run removes a FATAL or MAJOR
ground that a text, proof or table fix with existing numbers cannot; then name the run and its rough GPU hours.

PART 5. Double-blind check
Bench2Evidence is double-blind; MATH4AI is single-blind, so only check that the MATH4AI draft names its authors as that
venue expects. For the Bench2Evidence draft, list anything in the PDF (links, dataset or model names, self-citations,
acknowledgements, metadata wording, the related-versions statement) that could reveal the authors, and the anonymous
replacement for each.

PART 6. Tone audit, once per draft (name each draft by its venue; tone only)
Find every line or paragraph that reads as NEGATIVE and self-critical, or as an ENGINEERING/operations report, instead of
a RESEARCH paper that leads with its contribution and novelty. Output a table:
# | page/section | quoted original (exact) | problem (negative / criticism / engineering-only) | rewrite
The rewrite must be positive, constructive and centred on the contribution, BUT it must keep every fact and every number
true: never remove an interval, never turn a non-significant difference into a win or a tie, never hide a negative
result, never add a claim the paper does not test. Rewrites change tone only: never soften or hide a genuine scientific
limitation that Parts 1 to 4 found. No em dashes. Finish with the 3 rewrites that matter most, and a rewritten abstract
(same facts, at most the current length) that opens with the contribution.

PART 7. Plan: short-term changes for the workshops, long-term GPU tasks for the conference
7A. Short term (workshops). One table of changes per draft before its deadline (MATH4AI: Wed Dec 2, 4:00 AM PST;
Bench2Evidence: Tue Dec 8, 3:59 AM PST), ranked by how many FATAL or MAJOR grounds each removes:
  # | draft | change | kind (writing / re-analysis of existing runs / GPU run with rough hours) | official concern or
  reviewer weakness it closes | what to cut to stay within 4 pages
7B. Long term (conference). The targets are ACL 2027 main via ARR (Mon Jan 4, 2027; long paper, 8 pages) and ICML 2027
main (abstract Thu Jan 14, full paper Fri Jan 22, 2027, both AoE; 8 pages). One table of GPU tasks, sorted by highest
ROI first (acceptance gain per GPU hour):
  # | experiment (models, sizes, seeds, data) | what it tests and which official ARR concern or reviewer weakness it
  answers | rough GPU hours | ROI (high / medium / low, with one line why) | conference it serves (ACL, ICML or both) |
  how a positive, a negative and an inconclusive outcome would change the conference paper | latest start date to
  finish before Jan 4 (ACL) or Jan 14 (ICML)
7C. Spill-over into the workshops. Which 7B tasks could finish early enough to add results to a workshop draft
(Bench2Evidence by Dec 8; MATH4AI by Dec 2 only if the run takes a few hours): task | draft | section, table or appendix
where the result goes | what to cut | what the draft says if the result is negative.

PART 8. Across the 2 versions (once, after both Part 6 tables)
- Any number, claim or sentence that disagrees between the 2 PDFs (quote both places).
- Would a program chair who sees both submissions read them as distinct papers, each fitted to its venue's call, or as
  one paper sent twice? Name what makes each version distinct and what most needs to change for a version that reads
  as a duplicate.
```

## STEP 4 (optional, lowest priority: attach the 2 calibration PDFs)

```text
[explain answers with colorful emojis (though not official)]
Last and least important: a calibration against accepted papers. It must not change anything you concluded in Steps 1
to 3. The 2 attached PDFs join 10 SHORT papers (about 4 pages of main text each) ACCEPTED at AAAI-26 workshops, 5 per
PDF, grouped by the venue type they calibrate (page ranges are pages of each PDF):
PDF 1:
Group A, trustworthy and controllable agents (TrustAgent, "How Can We Trust and Control Agentic AI?"):
(1) The Trust Paradox: When Over-Alignment Reduces Human Trust in Agentic AI, pp. 1-5
(2) When Refusals Fail: Unstable Safety Mechanisms in Long-Context LLM Agents, pp. 6-17
(3) From Biased Chatbots to Biased Agents: Examining Role Assignment Effects on LLM Agent Robustness, pp. 18-23
Group B, evaluation reliability (for Bench2Evidence; AIR-FM, Assessing and Improving Reliability of Foundation Models):
(4) Beyond Blind Spots: Analytic Hints for Mitigating LLM-Based Evaluation Pitfalls, pp. 24-27 (poster)
(5) LLMs are Overconfident: Evaluating Confidence Interval Calibration with FermiEval, pp. 28-35 (oral)
PDF 2:
(6) Quantifying Conversational Reliability of Large Language Models under Multi-Turn Interaction, pp. 1-10 (AIR-FM, poster)
Group C, mathematical foundations of agents (for MATH4AI; FAST, Foundations of Agentic Systems Theory):
(7) Does Self-Evaluation Enable Wireheading in Language Models?, pp. 11-16 (contributed talk)
(8) Sequential Causal Normal Form Games: Theory, Computation, and Strategic Signaling, pp. 17-23 (poster)
(9) The Seeds of Scheming: Weakness of Will in the Building Blocks of Agentic Systems, pp. 24-34 (contributed talk)
(10) Constrained Process Maps for Multi-Agent Generative AI Workflows, pp. 35-39 (poster)

4A. Calibration sheet: for each paper, 3 lines (core claim, main evidence, what most likely got it accepted); the common
bar for a 4-page workshop paper; what these papers get away with; for each group A to C, what that community rewards
most (for example, how much proof Group C expects next to experiments).
4B. Head-to-head. RANKING RULE: give no scores and no percentages. Judge each accepted paper as if it were submitted to
that draft's venue today. One table: accepted paper | Bench2Evidence draft ahead of it? | MATH4AI draft ahead of it?
(each cell 🟢 Draft wins / ⚪ Tie / 🔴 Paper wins) | one-line why. Then, per draft, "Draft wins W of 10 (ties T, loses
L)": a bigger W is better, 10 of 10 is the best.
4C. Ten rubrics: choose the 10 rubrics reviewers for these venues weigh most for this paper (one line each why); two rows
per rubric (one per draft), one column per accepted paper, and a last column "Draft wins W of 10".
4D. At most 5 lines per draft on what these papers did that the draft could borrow (framing or positioning only), and
which Step 3 improvements would also turn cells into "Draft wins".
```

## Sources (checked Tue Dec 1, 2026)

Calibration papers of Step 4.

<!-- joined-words: off --> <!-- why: paper titles and workshop names are quoted verbatim -->
| # | PDF, pages | Paper | Accepted at | Official list | Public copy | Licence | Main text |
|---|---|---|---|---|---|---|---|
| 1 | 1, pp. 1-5 | The Trust Paradox | TrustAgent, AAAI-26 | [list](https://trustagenticai.github.io/AAAI2026/paper.html) | earlier 3-paper file in prev_acceptances/pdf/ | not recorded | about 4 p |
| 2 | 1, pp. 6-17 | When Refusals Fail | TrustAgent, AAAI-26 | [list](https://trustagenticai.github.io/AAAI2026/paper.html) | earlier 3-paper file in prev_acceptances/pdf/ | not recorded | about 4 p |
| 3 | 1, pp. 18-23 | From Biased Chatbots to Biased Agents | TrustAgent, AAAI-26, poster | [OpenReview](https://openreview.net/forum?id=WavZ34iiGB) | [arXiv](https://arxiv.org/abs/2602.12285) | CC BY 4.0 | 4.0 p |
| 4 | 1, pp. 24-27 | Beyond Blind Spots | AIR-FM, AAAI-26, poster | [list](https://llmrel.github.io/accepted-papers/) | [arXiv](https://arxiv.org/abs/2512.16272v2) | CC BY 4.0 | 3.5 p |
| 5 | 1, pp. 28-35 | LLMs are Overconfident (FermiEval) | AIR-FM, AAAI-26, oral | [list](https://llmrel.github.io/accepted-papers/) | [arXiv](https://arxiv.org/abs/2510.26995v1) | CC BY 4.0 | 3.9 p |
| 6 | 2, pp. 1-10 | Quantifying Conversational Reliability | AIR-FM, AAAI-26, poster | [list](https://llmrel.github.io/accepted-papers/) | [arXiv](https://arxiv.org/abs/2603.01423v1) | CC BY-NC-SA 4.0 | 4.0 p |
| 7 | 2, pp. 11-16 | Does Self-Evaluation Enable Wireheading? | FAST, AAAI-26, contributed talk | [list](https://fast-workshop.github.io/aaai2026/) | [arXiv](https://arxiv.org/abs/2511.23092v2) | CC BY 4.0 | 4.1 p |
| 8 | 2, pp. 17-23 | Sequential Causal Normal Form Games | FAST, AAAI-26, poster | [list](https://fast-workshop.github.io/aaai2026/) | [arXiv](https://arxiv.org/abs/2511.06934v2) | CC BY 4.0 | 4.0 p |
| 9 | 2, pp. 24-34 | The Seeds of Scheming | FAST, AAAI-26, contributed talk | [list](https://fast-workshop.github.io/aaai2026/) | [arXiv](https://arxiv.org/abs/2512.05449v1) | CC BY-NC-ND 4.0 | 4.0 p |
| 10 | 2, pp. 35-39 | Constrained Process Maps | FAST, AAAI-26, poster | [list](https://fast-workshop.github.io/aaai2026/) | [arXiv](https://arxiv.org/abs/2602.02034v1) | CC BY 4.0 | 3.6 p |

Main text is measured to the References heading in two-column AAAI layout. No paper of the 2026 MATH4AI edition met the 4-page rule with a confirmed acceptance, so Group C comes from FAST. Posters at FAST are the accepted papers that are not among its contributed talks.
