# Judge prompt: SwiPO, one file for every open submission

Copied from the HospitalBench judge prompt ([dataset-bench-lab prompt.md](https://github.com/kapilw25/dataset-bench-lab/blob/main/papers/p03-spatial-agent-bench/overleaf/prompt.md)) and filled with SwiPO's papers, reviews and run times (owner, Sat Dec 5 2026). Venue facts: [venues_all.json](https://github.com/kapilw25/dataset-bench-lab/blob/main/deadlines/venues_all.json) read Sat Dec 05 2026, 05:59 AM PST, [venues.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v6_AAAI27_workshops/venues.md). Task list: [TODOs.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/TODOs.md). Measured run times: [run_times.json](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/run_times.json), read from the GPU box job logs.

## Open papers

| Paper | Last deadline (PST) | Pages and track | Draft PDF |
|---|---|---|---|
| Bench2Evidence | Tue Dec 8 2026, 3:59 AM PST | short 2-4 p | https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page/0_main.pdf |
| ACL 2027 | Tue Jan 5 2027, 3:59 AM PST | long 8 p or short 4 p, via ACL Rolling Review (call, ARR) | https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v7_ACL_2027/draft/0_main.pdf (working draft, last edited Mon Nov 30 2026) |
| ICML 2027 | Sat Jan 23 2027, 3:59 AM PST | main track, contribution type Datasets, Evaluations and Benchmarks, 8 p (dates) | none yet |

A paper drops out of this file after its last deadline. The AAAI-27 student abstract, SC4AI (accepted, talk), LoyalAgents, MultiRobust and MATH4AI are submitted and are not listed.

**Assumption (owner, Sat Dec 5 2026): SwiPO is submitted to both ACL 2027 and ICML 2027.** Both venues forbid the same paper under review at the other at the same time: ARR does not consider a paper under review at another conference or journal and forbids submitting it elsewhere during the ARR review period ([ARR policies](https://aclrollingreview.org/about/policies)); ICML bars parallel submission of identical or substantially similar papers (2026 call; the 2027 wording is in the dual-submission section of the [call](https://icml.cc/Conferences/2027/CallForPapers)). The ARR January cycle and ICML reviewing overlap (January to March 2027), so ACL and ICML get two different papers from one line of work. Step 4 asks the judge to propose that split and to price every TODO for each paper.

## How to run

Use a fresh chat in each of ChatGPT, Claude and Gemini, once per paper. The FIRST line of your Step 1 message is the JUDGE line, so the judge knows which venue box applies:

```text
JUDGE: Bench2Evidence
JUDGE: ACL 2027
JUDGE: ICML 2027
```

Send each step as its own message and wait for each answer. Step 4 goes only AFTER the Step 3 verdict, so the task list cannot sway the draft score.

| Step | Send | Attach |
|---|---|---|
| 1 | the JUDGE line, then the Step 1 text | the official-review files below |
| 2 | the Step 2 text (it holds every venue box) | nothing |
| 3 | the Step 3 text | the draft PDF named in the venue box of your JUDGE paper |
| 4 | the Step 4 text, after the Step 3 verdict, with the NOW line filled in (it prices TODOs.md for both ACL 2027 and ICML 2027, whichever JUDGE paper the chat started with) | [TODOs.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/TODOs.md) |
| 5 (optional, lowest priority, Bench2Evidence only) | the Step 5 text | `aaai_ws_00_combined_5papers_swipo_1.pdf` and `_2.pdf`: Downloads tab of the private [Workshop Deadlines](https://claude.ai/artifact/FemMusSPv4xxXJBTWGcw6b) page, SwiPO card |

Official reviews of earlier versions (attach in Step 1):

| Venue | Decision | File |
|---|---|---|
| ACL ARR 2026 March, submission 500 (meta-review and reviewers gMno, KpHA, shuX) | Resubmit next cycle (meta-review 2; reviewers 2, 3.5, 2) | [ACL_ARR_2026_March.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/official_review/ACL_ARR_2026_March.md) |
| ACL ARR 2026 March, submission 500: the paper the reviews judged (as submitted) | Resubmit next cycle | [ACL_ARR_2026_March.pdf](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/official_review/ACL_ARR_2026_March.pdf) |
| AAAI-27 workshop SC4AI, submission 1: program chairs' decision comment (0 official reviews) | Accept (Talk) | [AAAI_2027_Workshop_SC4AI.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/official_review/AAAI_2027_Workshop_SC4AI.md) |

Each venue box names where to save the answers (step1.md to step5.md).

## STEP 1 (attach the official-review files)

```text
JUDGE: <paper>   (the owner types this line first; it is not part of the text below)
[explain answers with colorful emojis (though not official)]
You are a senior program-committee member for the venue named in the JUDGE line at the top of this message. Attached are the OFFICIAL reviews of an earlier version of
one study (SwiPO, then called CITA/ECLIPTICA): ACL ARR March 2026, submission 500, with the area chair's meta-review and reviewers gMno, KpHA
and shuX (decision: resubmit next cycle), and the AAAI-27 SC4AI program chairs' decision comment (accept, talk; they asked to connect the
social-choice framing to the experiments, to show how the method differs from DPO, and how it performs when trained on conflicting
instructions). Also attached is the paper the ARR reviews judged; use it only to see what each concern refers to. These reviews are the main
standard for everything that follows. Ignore the authors' replies in those files; only the area chair's, reviewers' and chairs' text counts.

Do not judge any new draft yet. Build a concern checklist:
1. One numbered row per distinct concern: the reviewer (for example "AC", "gMno", "KpHA W3", "shuX S2", "SC4AI chairs"), the exact quote,
   and the severity the reviewer implied (FATAL: grounds for rejection; MAJOR: weakens the contribution; MINOR: presentation).
2. Merge concerns that several reviewers raised, and say how many raised each.
3. Group the rows: (a) the central claim and its evidence (does a natural-language contract switch the model's behavior); (b) metrics,
   judges and statistics; (c) baselines, controls and fairness; (d) novelty, theory and related work; (e) models, scale, data
   (ECLIPTICA) and generalisation; (f) clarity and presentation.
4. For each group, one line on what a revised paper must show to resolve it.
Keep the numbering; I will refer to these rows later.
```

## STEP 2 (no attachment: the venue boxes)

```text
[explain answers with colorful emojis (though not official)]
Next I will send one paper, "SwiPO", for the venue named in the JUDGE line of this chat. Below is one venue box per open venue.
Use only the box whose name is on the JUDGE line, keep that venue context in mind, and do not judge anything yet.
Reply with one short paragraph on what its reviewers will look for first.
Also say which rows of your Step 1 checklist matter most at this venue.

The study in one line: preference-trained 8B models (DPO, GRPO, PPO, SimPO, KTO and SwiPO, an instruction-conditioned DPO) are told a
natural-language contract in the system message; a protocol of checks (composition, scorer, transfer to unseen contracts, selectivity,
stability) tests what the contract really switches, on Llama-3.1-8B with replications on Qwen3-8B and Mistral-7B, a positive control
(DPO on two opposing contracts at 30x the learning rate) and the ECLIPTICA-30K benchmark (100 instruction types x 300 prompts).

Paper history: ACL ARR March 2026 (submission 500, resubmit next cycle; ACL 2027 is the planned resubmission); arXiv:2601.06157; an AAAI-27
student abstract; non-archival AAAI-27 workshops SC4AI (accepted, talk), LoyalAgents and MultiRobust (submitted Nov 28 2026) and MATH4AI
(submitted Dec 2 2026). Bench2Evidence is double-blind; the arXiv and SC4AI versions loaded only each model's final adapter, which the
current drafts correct.

VENUE BOX: Bench2Evidence   (applies when the JUDGE line says "Bench2Evidence")
- Deadline as listed (all times PST): Tue Dec 8, 3:59 AM (Dec 7 AoE, extended from Dec 1; site read Tue Dec 1 2026)
- Deadline used in Step 4 (PST): Tue Dec 8 2026, 3:59 AM PST
- Pages and track or contribution type: short 2-4 p
- Fit: protocol preview of the diagnostic evaluation (strong: "whether benchmarks and scorers measure what they claim")
- Results out: Sun Dec 13
- Rating scale: not in the repo sources: use the scale of the attached official reviews
- Review mode: double-blind, non-archival
- Call facts: "A headline score records whether an agent met its objective. It does not say how, whether the tasks resemble your setting, or whether the agent leaked data, broke policy, took an unacceptable action, or needed so much correction that it saved no one any time." Evaluators and practitioners audit cases together: derive deployment criteria (reliability, cost, safety, correction effort), separate serious failures from tolerable ones, check them against benchmark scores and recorded runs. Topics include whether benchmarks and scorers measure what they claim, stability across runs and tasks, coverage of cost and safety, and agents working alongside people. Track: short paper 2-4 pages (full 6-8), AAAI-27 format, double-blind, non-archival.
- Official links: Bench2Evidence https://bench-to-evidence.github.io/, OpenReview https://openreview.net/group?id=AAAI.org/2027/Bridge/Bench2Evidence
- Draft PDF: https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page/0_main.pdf
- Save your answers as: Overleaf_draft/feedback/output/bench2evidence/by_<model>/step1.md to step5.md (<model> = chatgpt, claude, gemini)

VENUE BOX: ACL 2027   (applies when the JUDGE line says "ACL 2027")
- Deadline as listed (all times PST): ARR Tue Jan 5, 3:59 AM (Jan 4 AoE); commitment TBA
- Deadline used in Step 4 (PST): Tue Jan 5 2027, 3:59 AM PST
- Pages and track or contribution type: long 8 p or short 4 p, via ACL Rolling Review (call, ARR)
- Fit: the study's home venue, filed as a resubmission of ARR submission 500 (strong; owner pick Dec 2 2026)
- Results out: TBA (commitment and notification TBD)
- Rating scale: the ARR scale of the attached official reviews (Overall Assessment, Soundness, Excitement, Confidence)
- Review mode: double-blind (ARR)
- Call facts: ACL 2027 is in Kyoto, Japan, Aug 17 to 22, 2027; papers go through ACL Rolling Review, ARR submission deadline Jan 4, 2027, 11:59 PM AoE (UTC-12); the ACL commitment deadline, notification and camera-ready are TBD on the official call (no date is guessed here); long papers 8 pages, short 4 pages; the only named track is the special theme Homogenization and Knowledge Collapse in LLMs; ARR's own dates page lists no January 2027 cycle dates yet. Multiple submissions (ARR policies page): ARR does not consider a paper that is under review at a journal or another conference at submission time, a paper submitted to ARR must not be submitted elsewhere during the ARR review period, and concurrent submissions are uploaded anonymized in the "concurrent submissions" field.
- Official links: ACL 2027 https://2027.aclweb.org/, call https://www.aclweb.org/portal/content/acl-2027-first-call-papers, ARR https://aclrollingreview.org/dates
- Draft PDF: https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v7_ACL_2027/draft/0_main.pdf (working draft, last edited Mon Nov 30 2026; the December runs G1a to G18 are not in it yet, see knowledge-base/tracker_ablation.md)
- Save your answers as: Overleaf_draft/feedback/output/acl2027/by_<model>/step1.md to step5.md (<model> = chatgpt, claude, gemini)

VENUE BOX: ICML 2027   (applies when the JUDGE line says "ICML 2027")
- Deadline as listed (all times PST): abstract Fri Jan 15, 3:59 AM; full paper Sat Jan 23, 3:59 AM (Jan 14 and Jan 22 AoE, strict, no extensions)
- Deadline used in Step 4 (PST): Sat Jan 23 2027, 3:59 AM PST   [abstract: Fri Jan 15 2027, 3:59 AM PST]
- Pages and track or contribution type: main track, contribution type Datasets, Evaluations and Benchmarks, 8 p (dates)
- Fit: not yet assessed in the repo sources (added by the owner Sat Dec 5 2026; the study has an evaluation, a theory and a benchmark part)
- Results out: Mon May 3, 2027 (first-stage rejections Tue Feb 23)
- Rating scale: not in the repo sources: use the scale of the attached official reviews
- Review mode: not stated in the repo sources: read it from the call
- Call facts: ICML 2027 is in Riocentro, Rio de Janeiro, Brazil, Jul 31 to Aug 6, 2027; abstract Jan 14 and full paper Jan 22, 2027, both 11:59 PM AoE (official call and dates pages); first-stage rejections Feb 23 and final decisions May 3, 2027 (time zone not stated); 8 pages of main text; the call has no separate datasets track, only the contribution type Datasets, Evaluations and Benchmarks inside the main track; work shown at a workshop without published proceedings does not break the dual-submission rule. Dual submissions: the ICML 2026 call barred papers identical or substantially similar to papers submitted in parallel to other conferences or journals; the 2027 wording is in the call's dual-submission section (read it on the call page before submitting). SwiPO's ACL paper is under ARR review during ICML reviewing, so the ICML paper must differ from it in its central claim and main results.
- Official links: ICML 2027 https://icml.cc/Conferences/2027/CallForPapers, dates https://icml.cc/Conferences/2027/Dates
- Draft PDF: none yet (no ICML draft exists: the owner attaches the newest draft in Step 3)
- Save your answers as: Overleaf_draft/feedback/output/icml2027/by_<model>/step1.md to step5.md (<model> = chatgpt, claude, gemini)
```

## STEP 3 (attach the draft PDF of your JUDGE paper)

```text
[explain answers with colorful emojis (though not official)]
Now judge the attached SwiPO draft for the venue named in the JUDGE line, using that venue's box from Step 2. The official reviews (your Step 1 checklist) are the main standard. Do not use any accepted paper in this step.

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
Write each review exactly in the format of the attached official reviews: the same headings, in the same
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
The area chair writes one meta-review exactly in the format of the attached official meta-review:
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

## STEP 4 (separate message after the Step 3 verdict; attach TODOs.md)

```text
[explain answers with colorful emojis (though not official)]
NOW: <the owner types the current California date and time here, for example Sat Dec 5 2026, 9:00 PM PST>

This is a separate task, sent after your Step 3 verdict. Your Step 3 verdict and scores stay exactly as they are; do not revise them.
Attached is TODOs.md, the one list of open work for SwiPO. SwiPO will be submitted to BOTH ACL 2027 and ICML 2027, whichever paper is on the JUDGE line of this chat. Price every open row of TODOs.md for both papers and rank the rows.

First, the split. ARR does not consider a paper under review elsewhere and forbids submitting it elsewhere during its review; ICML bars parallel submission of identical or substantially similar papers; the ARR January cycle and ICML reviewing overlap. So the ACL paper and the ICML paper must differ in their central claim and their main results. Propose the split as one table:
  paper | central claim (one sentence) | main results (TODO ids) | what it must not reuse from the other paper as a main result | what goes in the ARR "concurrent submissions" field
Build it from the research direction at the top of TODOs.md (diagnostic evaluation, mathematical characterization, validated ECLIPTICA-30K benchmark, controlled training interventions) and from ICML's contribution type Datasets, Evaluations and Benchmarks. Say which split gives each paper the higher acceptance chance at its own venue, and which reviewer concern from Step 1 each paper must answer on its own.

Open papers and the deadline each is judged against (PST):
- Bench2Evidence: Tue Dec 8 2026, 3:59 AM PST
- ACL 2027: Tue Jan 5 2027, 3:59 AM PST
- ICML 2027: Sat Jan 23 2027, 3:59 AM PST   (abstract Fri Jan 15 2027, 3:59 AM PST)

Measured run times. This is the ONLY source for hours. If a row's run type is not in the table, hours are "no measurement": do not guess, do not borrow a nearby number.

| Run type | Hours per unit: median (middle half) | n | Where measured |
|---|---|---|---|
| Training, 8B LoRA, DPO-family loss at 30x (src/train/cita.py), 1,347 steps, 1 run | 3.99 (3.44 to 4.29) | 29 | GPU box job logs, final training bar, one value per run |
| Training, 8B LoRA, 1,992 steps (G13 selectivity data), 1 run | 5.01 (4.83 to 6.65) | 3 | GPU box job logs, final training bar |
| vLLM generation, 1 model, 11 contract texts x 1,222 prompts | 0.37 (0.27 to 0.40) | 51 | GPU box job logs, final generation bar (merge and export not included) |
| HF generation, 1 model, 1 contract arm, 1,222 prompts | 0.50 (0.42 to 0.62) | 66 | GPU box job logs, final generation bar |
| Llama-3.1-8B judge, 1 model, 1 contract pair | 0.065 (0.052 to 0.073) | 681 | GPU box job logs, final judge bar |
| Qwen2.5-14B judge, 1 model, 1 contract pair | 0.091 (0.086 to 0.096) | 362 | GPU box job logs, final judge bar |
| Judge-free margins, 1 model | 0.026 (0.024 to 0.035) | 39 | GPU box job logs, final margins bar |
| GPU box: jobs running at once while busy | about 3 (2 to 6) | 15-minute checks | watchdog checks, Dec 3 to 5 2026 (not a logged series) |

All hours were measured while the one GPU (capped at 300 W) was shared with 2 to 6 other jobs.

Run types with no measurement (write "no measurement" for hours and finish time; never guess):
- CPU re-analysis of existing results (new tables, bootstrap intervals, scripted labels)
- Writing, literature and release tasks (paper sections, novelty audit, datasheet, licence, anonymous mirror)
- ECLIPTICA-30K build steps on CPU (audit, decontamination, splits) and per-axis judge construction
- Closed API model runs (G11 API arm; a cost pilot comes first)
- Human rating time (the Answer Check page has no timed session yet)
- Merge and export time of the vLLM path per model (CPU and disk bound; only the generation is timed)

Rows to price: every row of TODOs.md whose status is not fully done (partly done counts for its open part; a blocked row counts and is flagged blocked; a row locked until the end counts as locked). One output row each, with these columns:
  # (the TODO id) | type (GPU run, CPU re-analysis, human rating or writing) | paper it belongs to under your split (ACL, ICML, Bench2Evidence, or both as supporting evidence only) |
  expected gain in acceptance points, ACL and ICML separately (the change in YOUR acceptance probability for each paper, in percentage points, if the result comes out as that paper needs it; one clause naming the weakness it addresses; 0 for a paper it does not help) |
  hours (runs or questions the row names x measured hours per unit from the table, divided by the box concurrency for GPU runs; show the arithmetic; "no count in the row" or "no measurement" when either is missing) |
  finish time (see lanes below) and "fits" or "late" against ACL (Tue Jan 5 2027, 3:59 AM PST) and ICML (abstract Fri Jan 15, paper Sat Jan 23 2027, 3:59 AM PST), and against Bench2Evidence if it helps that draft |
  gain per hour (ACL gain plus ICML gain, divided by hours; "n/a" when hours are not measured) |
  at risk / unverified (one reason: late, blocked, locked, no measurement, no run count, gain under 0.5 point, needs the owner, or overlap (its result would be a main result of both papers); and the one step that keeps the task from slipping)

Lanes for finish times: GPU runs share one box and run one task after another in the order of your ranking, so a GPU task finishes at NOW plus the hours of every higher-ranked GPU task plus its own. Human rating runs in its own lane, in parallel with the GPU. CPU and writing tasks with no measurement have finish time "unknown".

Then give:
1. The top 5 rows for ACL and the top 5 for ICML, each ranked by gain per hour among rows that fit before that paper's deadline and have measured hours; break ties by the larger gain. For each: the first action to take now.
2. "At risk / unverified": every row that is in neither top 5, one line each with its reason and the owner step that keeps it from slipping silently.
3. Overlap: every row whose result both papers would want as a main result, and which paper should own it under your split.
4. One line naming any row where your gain estimate depends on a result you cannot know (so the owner treats it as unverified).
```

## STEP 5 (optional, lowest priority, Bench2Evidence only: attach the 2 calibration PDFs)

```text
[explain answers with colorful emojis (though not official)]
Last and least important, and only for Bench2Evidence (no calibration set is built for ACL 2027 or ICML 2027: skip this step there).
A short calibration against accepted papers. It must not change anything you concluded in Steps 1 to 4. The 2 attached PDFs join 10 short papers ACCEPTED at AAAI-26 workshops, 5 per PDF (page ranges are pages of each PDF):
PDF 1 (aaai_ws_00_combined_5papers_swipo_1.pdf):
(1) The Trust Paradox: When Over-Alignment Reduces Human Trust in Agentic AI, pp. 1-5
(2) When Refusals Fail: Unstable Safety Mechanisms in Long-Context LLM Agents, pp. 6-17
(3) From Biased Chatbots to Biased Agents: Examining Role Assignment Effects on LLM Agent Robustness, pp. 18-23
(4) Beyond Blind Spots: Analytic Hints for Mitigating LLM-Based Evaluation Pitfalls, pp. 24-27 (poster)
(5) LLMs are Overconfident: Evaluating Confidence Interval Calibration with FermiEval, pp. 28-35 (oral)
PDF 2 (aaai_ws_00_combined_5papers_swipo_2.pdf):
(6) Quantifying Conversational Reliability of Large Language Models under Multi-Turn Interaction, pp. 1-10 (poster)
(7) Does Self-Evaluation Enable Wireheading in Language Models?, pp. 11-16 (contributed talk)
(8) Sequential Causal Normal Form Games: Theory, Computation, and Strategic Signaling, pp. 17-23 (poster)
(9) The Seeds of Scheming: Weakness of Will in the Building Blocks of Agentic Systems, pp. 24-34 (contributed talk)
(10) Constrained Process Maps for Multi-Agent Generative AI Workflows, pp. 35-39 (poster)
Judge each paper as if it were submitted today to Bench2Evidence.
RANKING RULE: give no scores and no percentages; every judgment is head-to-head. One table: accepted paper | the Bench2Evidence draft ahead of it? (🟢 Draft wins / ⚪ Tie / 🔴 Paper wins) | one-line why.
Then "Draft wins W of 10 (ties T, loses L)" (a bigger W is better, 10 of 10 is the best),
and at most 5 lines on what these papers did that the draft could borrow (framing or positioning only).
```

## Sources (venue data read Sat Dec 05 2026, 05:59 AM PST)

Venue calls come from [venues_all.json](https://github.com/kapilw25/dataset-bench-lab/blob/main/deadlines/venues_all.json) and [venues.md](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v6_AAAI27_workshops/venues.md); calibration papers are the AAAI-26 workshop lists below.

| What | Source | Why this paper |
|---|---|---|
| Bench2Evidence: Bench2Evidence | [official](https://bench-to-evidence.github.io/) | venue rules |
| Bench2Evidence: OpenReview | [official](https://openreview.net/group?id=AAAI.org/2027/Bridge/Bench2Evidence) | venue rules |
| ACL 2027: ACL 2027 | [official](https://2027.aclweb.org/) | venue rules |
| ACL 2027: call | [official](https://www.aclweb.org/portal/content/acl-2027-first-call-papers) | venue rules |
| ACL 2027: ARR | [official](https://aclrollingreview.org/dates) | venue rules |
| ICML 2027: ICML 2027 | [official](https://icml.cc/Conferences/2027/CallForPapers) | venue rules |
| ICML 2027: dates | [official](https://icml.cc/Conferences/2027/Dates) | venue rules |
| ARR multiple-submission policy | [official](https://aclrollingreview.org/about/policies) | ACL and ICML get two different papers (read Sat Dec 5 2026) |
| Accepted-paper lists for Step 5 | [TrustAgent AAAI-26](https://trustagenticai.github.io/AAAI2026/paper.html), [AIR-FM AAAI-26](https://llmrel.github.io/accepted-papers/), [FAST AAAI-26](https://fast-workshop.github.io/aaai2026/) | the only lists the 10 papers come from |
| (1) The Trust Paradox | [list](https://trustagenticai.github.io/AAAI2026/paper.html) | over-alignment and trust in agents |
| (2) When Refusals Fail | [list](https://trustagenticai.github.io/AAAI2026/paper.html) | unstable refusal behavior |
| (3) From Biased Chatbots to Biased Agents | [arXiv](https://arxiv.org/abs/2602.12285) | role assignment effects on agents |
| (4) Beyond Blind Spots | [arXiv](https://arxiv.org/abs/2512.16272v2) | pitfalls of LLM-based evaluation |
| (5) LLMs are Overconfident (FermiEval) | [arXiv](https://arxiv.org/abs/2510.26995v1) | calibration of evaluation claims |
| (6) Quantifying Conversational Reliability | [arXiv](https://arxiv.org/abs/2603.01423v1) | reliability across interaction |
| (7) Does Self-Evaluation Enable Wireheading? | [arXiv](https://arxiv.org/abs/2511.23092v2) | scorer and objective interaction |
| (8) Sequential Causal Normal Form Games | [arXiv](https://arxiv.org/abs/2511.06934v2) | formal treatment of agent strategies |
| (9) The Seeds of Scheming | [arXiv](https://arxiv.org/abs/2512.05449v1) | failure modes in agent building blocks |
| (10) Constrained Process Maps | [arXiv](https://arxiv.org/abs/2602.02034v1) | constraints on agent workflows |

Sources of the older SwiPO judge file, kept for the record: [AAAI-27 workshops prompt](https://github.com/kapilw25/cita_ecliptica/blob/main/Overleaf_draft/v6_AAAI27_workshops/feedback/input/prompt.md).
