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
