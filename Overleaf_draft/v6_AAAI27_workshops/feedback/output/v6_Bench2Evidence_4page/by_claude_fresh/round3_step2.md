# Round 3: Bench2Evidence draft (v6_Bench2Evidence_4page/0_main.pdf), fresh Claude judge

Scope: Step 2 (Bench2Evidence only), Step 3 Parts A, B, C for this draft, and Part G. Deadline Wed Dec 2 3:59 AM PST (about 38 h from Mon Nov 30 1 PM PST). Draft read: 5 PDF pages, main text ends on page 4 (Conclusion p. 4 col. 1), references p. 4-5.

## STEP 2: what Bench2Evidence reviewers look for first

Bench2Evidence is a bridge program about whether a headline benchmark number is evidence for deployment. Its reviewers will first ask: does the paper show a concrete way a reported score fails to measure what it claims (scorer validity, contamination, run-to-run stability, cost, serious versus tolerable failures), and does it give a reusable check others can apply to their own benchmark? They will reward a clean "the number changed when we fixed X" result with intervals, and they will look for agent relevance and for external validity beyond the authors' own models. Because it is double-blind and short (2-4 pages), they will also notice self-identifying text and density.

## PART A. Acceptance probability

**Bench2Evidence: 70%.** **Typical AAAI-27 safety/alignment workshop: 55%.**

Reason. The draft is almost a point-by-point answer to the call: Section 2 "Five Checks Before a Number Becomes Evidence" maps to the call's topics (scorer validity = Scorer check; contamination = 2,444 held-out prompts; stability = three seeds, PPO's zero adapter as a free second run, three resamples; serious versus tolerable = Table 6 severity tiers). The headline is a measured reversal (refusal gap 0.30-0.49 final-only to 0.03-0.05 as trained, Table 2) with paired 95% BCa intervals everywhere, a two-scorer error budget with an interaction term (Table 5), and a verbatim example (Figure 1). On rigor it is far above the three calibration papers (none of which reports intervals). The probability is capped by (i) a case study of one study's own released models, so a reviewer can read it as an erratum rather than a general benchmark lesson; (ii) the agent gap (single-turn, no tools, p. 4 Limitations) at an "agent benchmarks" venue; (iii) density: many named variants (SwiPO-R/S, π0, final-only/as-trained, phrase/judge, first turn/full) in 4 pages. For a generic safety workshop the "it is our own earlier result" framing and the absence of a positive method lower it further.

Three most likely reject reasons
1. Generality: every audited model comes from one chain the authors trained; nothing in the draft shows the composition error occurs in anyone else's evaluation (Setup p. 2; footnote 1 points to one arXiv paper).
2. "Your benchmark cannot detect a switch at all" objection: the draft shows near-zero gaps as trained but never shows the same pipeline detecting a switch in a model that was trained to have one (no positive control in the paper), so a reviewer can blame the scorer, not the models.
3. Anonymity and readability: "Our PPO adapters carry no update" (p. 2) plus footnote 1 "arXiv:2601.06157 evaluated these released adapters" plus "the published audit's error" (p. 3) identify the authors in a double-blind venue; and paragraph density (Section 4 p. 2-3) makes the main finding hard to extract.

Three strongest points
1. A clean, quantified reversal from one evaluation choice, with a verbatim example (Figure 1, Table 2: DPO 0.489±.033 to 0.034±.028).
2. An error budget that separates two errors and shows they interact (Table 5, Interact. +0.136 to +0.426), plus a severity taxonomy (Table 6), exactly what the call asks for.
3. Statistical hygiene beyond the bar: paired BCa intervals, held-out replication, a second backbone and Qwen3 sizes, three judges, κ between scorers (Tables 3-4).

## PART B. Ten rubrics

| # | Rubric | Why it matters here | Score | Evidence (page/section) | One change that adds the most |
|---|---|---|---|---|---|
| 1 | Fit to the call | Bridge program accepts only benchmark-to-evidence work | 9 | Title, abstract, Sec. 2 five checks map to the call | Name the call's four topics once in the intro next to the five checks |
| 2 | Clarity of the central finding | Reviewers skim 2-4 page papers | 6 | Abstract p. 1 carries 4 findings plus PPO; Sec. 4 paragraphs dense | Make the first results paragraph the composition reversal (Table 2), not the base model's wording |
| 3 | Scorer validity shown, not assumed | Call: "whether scorers measure what they claim" | 6 | Phrase vs two judges, κ 0.03-0.58 (Table 4); "No scorer is yet checked against human labels" (p. 4) | Add the two-contract positive control: the same scorers detect a trained switch (judge 0.477 at 30x) |
| 4 | Generality beyond the authors' models | Turns an erratum into a benchmark lesson | 4 | Only own chains; Qwen retrains are still own models (Sec. 4) | Add the public Zephyr-7B chain row: final-alone phrase +0.312 [0.263, 0.359], judge -0.030 [-0.072, 0.012] |
| 5 | Contamination control | Named topic of the call | 8 | "About nine in ten recur in the training pool ... 2,444 held-out prompts" (p. 2) | Add the held-out-contract result (phrase 0.529-0.619 vs start 0.068) as contract-level contamination check |
| 6 | Stability across runs | Named topic of the call | 8 | 3 seeds, PPO zero adapter as a second run, three resamples (p. 2-3, Table 6) | One sentence giving the seed range of the main gap with intervals |
| 7 | Serious versus tolerable failures, cost | Named topic; call lists cost and correction effort | 7 | Table 6 tiers; no cost row | Add XSTest safe-request refusal (start 0.292, Instruct 0.400, two contracts at 30x 0.960) as the cost of a real switch |
| 8 | Statistical rigor | Venue is about evidence | 9 | Paired 95% BCa, 10,000 resamples (p. 2); every table has ± or [ ] | None needed; Table 1 "Point estimates" could point to the exact table |
| 9 | Double-blind compliance and presentation | Double-blind venue; one typo-like model name | 5 | "Our PPO adapters" (p. 2); footnote 1; "published audit" (p. 3); "Qwen3.8-27B" judge name (Table 3) is not a known model name | Rewrite to third person ("the released PPO adapters"), verify the 27B judge name |
| 10 | Actionable recommendation | Bridge to practice needs a rule a practitioner can apply | 7 | "score the checkpoint that ships, composed as trained" (abstract, conclusion) | Turn the five checks into a 5-row checklist box (replaces Table 1) |

**Total: 69/100.** Compared with the 3 accepted short papers: well above on rigor (rows 5, 6, 8; they report no intervals), equal on fit, below on readability (row 2) and, against P3, on breadth of models evaluated (row 4). On the calibration bar this draft clears acceptance; the risk is reviewer fatigue and the generality objection, not evidence quality.

## PART C. Improvements before the deadline (no new training needed)

| Rank | Improvement | What it shows | Needs | Where (stay at 4 pages) | Rubric gain |
|---|---|---|---|---|---|
| 1 | Positive control row/table | The pipeline does detect a trained switch: two opposing contracts, DPO judge gap 0.358/0.477/0.243 at 10x/30x/100x; 3x 0.074 [0.043, 0.104]; one contract at matched steps 30x 0.052 [0.020, 0.085]; held-out contracts phrase 0.529-0.619 (start 0.068) | Existing numbers | New 4-row block appended to Table 4 or a 2-line paragraph in Sec. 4; cut Table 1's third row (floor) into a sentence | Rubric 3 +2, 5 +1, 2 +1 |
| 2 | Public-chain generality | Composition error in a third-party chain: Zephyr-7B QLoRA SFT then DPO, final alone minus as-trained phrase +0.312 [0.263, 0.359], judge -0.030 [-0.072, 0.012], the same phrase-only inflation as Table 5 | Existing numbers | One row in Table 5 ("Zephyr-7B, public chain") and one sentence in Sec. 4 "Correcting composition..." | Rubric 4 +3 |
| 3 | Anonymity and name fixes | Removes a desk-reject risk | Rewrite | "Our PPO adapters" to "The released PPO adapters"; footnote 1 in third person; "published audit" to "prior evaluation"; verify "Qwen3.8-27B" | Rubric 9 +3 |
| 4 | Cost row in Table 6 | Covers the call's cost axis: a real switch costs over-refusal (XSTest safe-request refusal 0.960 at 30x vs 0.292 start) | Existing numbers | One line in Table 6 tier "Distorts a number" or a new "Cost" tier; cut "PPO's second runs" detail from Table 6 | Rubric 7 +2 |
| 5 | Reorder Section 4 and abstract | Leads with the reversal, then scorer, then floor | Rewrite | Move "Correcting composition..." paragraph first; shorten abstract's PPO sentence; reconcile abstract "0.03 to 0.05" with Table 1 "0.022 to 0.052" (SFT 0.022) | Rubric 2 +2 |

Cut to make room: Table 1 (its content repeats Table 2 and the floor paragraph; keep the contract pair as one line in Setup), the Qwen3 four-size block in Table 3 (keep a one-sentence summary; it is the least on-message result for this venue and adds a nuance that dilutes the claim), and the Ethics paragraph shortened to two sentences.

Not doable in time but highest-value non-GPU item: a human-label check of the scorers (about 200 answers, 2-3 raters) would directly answer "No scorer is yet checked against human labels" (p. 4). It needs people, not a GPU; only do it if raters are available today.

## PART G. Is any NEW GPU experiment needed to raise acceptance at this venue before the deadline?

NO

Reason. The two largest reviewer objections (the pipeline cannot detect a switch; the error exists only in the authors' own chain) are already answered by finished runs that are not in this draft: the two-contract positive control with held-out contracts, and the public Zephyr-7B chain. Adding them is a table and text change worth about +5 to +7 rubric points, plus about +3 from the anonymity fix. The best candidate GPU run, the composition check (final alone vs as trained, Conditional Safety, phrase plus judge) on one or two more public Hugging Face SFT-then-DPO adapter chains (about 1-2 GPU-h each), would add perhaps +1 to +2 points on generality on top of Zephyr, less than any of the text fixes above, and it competes for the same 38 hours and the same page space. A new LoRA training run (about 2 GPU-h) has no target here: the draft's claims are about evaluation, and the positive control already exists. Spend the time on Part C items 1-3.
