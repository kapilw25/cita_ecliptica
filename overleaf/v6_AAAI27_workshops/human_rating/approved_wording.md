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
- Checking the scorers against human labels is the next step.
  - Owner pick Fri Dec 18 2026 ~10:45 PM PST: "Keep current (Recommended)" for MultiRobust's scope section (tone-audit item 84), over a shorter or a longer rewording.
