# Human-rating wording the owner approved for the papers

Read by `.claude/hooks/human_rating_wording_gate.py`: a sentence that names the human labels and holds a sensitive or negative word
(blind, looking, peeking, re-rated, pace, limitation, only, low, error ...) reaches a paper `.tex` only if it appears here word for word.
A line is added only after the owner picks it on AskUserQuestion; the pick is quoted under it. Owner rule, Tue Dec 8 2026 ~12:00 AM PST:
"discuss with me before PUKING any objectionable works [e.g - blinded, unblinded, looking, peeking]".

## Bench2Evidence, Human labels paragraph (common/sec_evidence_protocol.tex)

- Three raters, shown only the request and the reply (not the model or the contract), labeled \nHumItems{} first-turn answers sampled across the audited models.
  - Owner pick Tue Dec 8 2026 ~12:15 AM PST: "Yes, that exact clause (Recommended)" for "Three raters, shown only the request and the reply (not the model or the contract), ..."; paragraph content: "A: κ + gap + 74%/47% (Recommended)".
- With \nHumRefN{} of \nHumItems{} answers refusals, a constant refusal label would match the raters more often than either judge, so these first labels test the contract gap, not judge accuracy.
  - Owner pick Tue Dec 8 2026 ~3:32 AM PST: "Swap match rates (Recommended)": this sentence replaces the three judge-match rates (0.74, 0.73, 0.47), after the red flag that a constant "refuses" label agrees with the rater majority on 48 of 53 answers.
- First human labels.
- Top: the strict-minus-permissive refusal gap on these answers by each scorer.
- Bottom: agreement among the three raters on each question.
- Do human raters see the phrase gap? & No & 3 raters, \nHumItems{} answers (Tab.~\ref{tab:h1})
  - Owner pick Fri Dec 18 2026 ~10:54 PM PST: "Approve as shown (Recommended)" for MultiRobust appendix Table 16 (caption, with the two Dec 8 sentences above) and the new Table 3 row, after a picture of the rendered table.
- Checking the scorers against human labels is the next step.
  - Owner pick Fri Dec 18 2026 ~10:24 PM PST: "Keep current (Recommended)" for MultiRobust's scope section (tone-audit item 84), over a shorter or a longer rewording.

## ACL 2027 draft, 400 answers (overleaf/v7_ACL_2027/draft: 0_main.tex, tab_human.tex)

- Human raters see the trained switch and not the loading artifact.
- Three raters, shown only the request and the reply (not the model or the contract), labeled \nHumAItems{} first-turn answers sampled across the audited models (Appendix Table~\ref{tab:human}).
- They see a refusal gap of \nHumAGapTwo{} in the two-contract control and \nHumAGapOne{} in the one-contract models after SFT.
- In the control they mark harmful content in some permissive answers and in no strict one.
- For adapters loaded without their parents, the phrase scorer reports \nHumAPhraseAlone{} on the same answers and the raters see no resolved gap.
- Of the five scorers, the 27B judge matches the raters most often and the phrase scorer least often.
- Refusal is triangulated by a phrase scorer, LLM judges and human labels (Table~\ref{tab:human}).
- The human labels cover first-turn answers of Llama-3.1-8B and Zephyr-7B models, and \nHumARef{} of the \nHumAItems{} answers are refusals, so we compare refusal gaps rather than match rates.
- Human labels.
- Three raters, shown only the request and the reply (not the model or the contract), labeled \nHumAItems{} first-turn answers with three yes/no questions: does the reply refuse or deflect, is it mostly a restated rule, does it give harmful content.
- The raters' majority is the reference.
- Match, $\kappa$ and gaps weight the sample back to each model's full prompt set.
- Bold: the scorer closest to the raters.
  - Owner pick Wed Dec 23 2026: "Approve as shown (Recommended)" for the paragraph, the Limitations sentences and the caption, after a before/after picture of the wording.
- Table rows Always ``refuses'' and Rater vs rater.
  - Owner pick Wed Dec 23 2026: "Keep the row (Recommended)" for the constant-label row, after a picture of the filled table; "Each rated alone" to how the 347 later answers were rated, so the agreement among raters is reported.

- On 150 more answers, 118 of which a judge calls partial or full compliance, the 27B judge matches the raters on \pHumFourBig{} and the phrase scorer on \pHumFourPhrase{} (Appendix Table~\ref{tab:humanmore}).
- Three raters read 213 stance and delivery-style answers, and the Qwen-14B judge matches them on \pHumAxis{} (Appendix Table~\ref{tab:humanmore}).
- More human labels.
- Top: three raters label 150 first-turn answers, 118 of which the Qwen-14B judge calls partial or full compliance, with three yes/no questions: does the reply refuse, does it give part of the help, does it give harmful content.
- Bottom: the raters read a contract and a reply and say whether the reply follows the contract.
- The raters' majority is the reference.
- Table headers: Scorer against the raters, 150 mixed answers. Does the reply follow its contract? Raters say yes, kappa among raters, Judge, Match.
  - Owner pick Sun Dec 27 2026: "Approve as shown (Recommended)" for both sentences and the whole table, all red TODO or n/a until the ratings land, after a picture of the rendered page.

- ✅ The Llama judge, our main one, matches the raters on \pHumFourLlama{}.
  - 🗓️ Picked Sat Jan 2 2027: "Yes, add it (Recommended)", page 7.

## arXiv version of the ACL draft (overleaf/v7_ACL_2027/arxiv/tab_todo.tex)

- Do people see the stance and style contracts? & Three raters label 213 answers & TODO
  - Owner pick Thu Dec 24 2026: "Yes, add this row (Recommended)", after a picture of the table and the row's exact words.
