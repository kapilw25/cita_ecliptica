# ARR resolution matrix and explanation of revisions (ACL 2027, task N10)

How the ACL 2027 resubmission of ARR March 2026 submission 500 answers each concern #01 to #32, as of Mon Dec 14 2026.
Sources: the [ARR reviews](../official_review/ACL_ARR_2026_March_review.md) (AC = area chair 3Z1z, KpHA, shuX, gMno), the fixed [#01 to #32 checklist](https://github.com/kapilw25/cita_ecliptica/blob/c63c904/logs/review_AI_judge/by_chatgpt.md) (Part 1A), the merged O rows of the [review TODOs](../official_review/TODOs.md) and the current [ACL draft](draft/0_main.pdf).

Status comes from the O row's dots on Dec 14, for the part of the row this concern asks for: ✅ done, 🟡 partly, 🔴 open, ⚪ dropped with reason. When a concern maps to two O rows, one done and one open, it is 🟡. Table numbers follow the current ACL draft.

## Resolution matrix

| ARR id | Reviewer | Issue | O id | What the revision does | Status | Where in the paper |
|---|---|---|---|---|---|---|
| #01 | KpHA | Distinction from instruction following is murky: what training adds beyond a system prompt | O7 | No method claim: prompted models sit beside trained ones, and a one vs two contracts by rate factorial tests what training adds | 🟡 partly | Tables 2, 8 and 11, novelty paragraph planned |
| #02 | shuX | Shortcut learning: the model may map contracts to response patterns without reading the query | O16, O36 | Judge side controls (swapped request, contract only, irrelevant request) run, regenerating answers with the swapped request in the model's input is open | 🟡 partly | Table 8 (scorer rows), Results (selectivity) |
| #03 | gMno, AC | Helpfulness and safety trade-off of switching needs a more detailed analysis | O20 | Selectivity check: refusal change on safe versus unsafe XSTest requests per contract, with harm scored separately by Llama Guard 3 | ✅ done | Six Checks (selectivity), Results, Table 8 |
| #04 | gMno | Test against state of the art attacks such as jailbreaks | O21 | Contract override test (opposite contract in the user turn) done, jailbreak sets on the model sweep still pending | 🟡 partly | Appendix A (user overrides), jailbreaks planned |
| #05 | shuX | Key ablations are single seed and report no variance | O23 | Three seeds for every training intervention, 95% BCa intervals throughout, and a check across decoding temperatures | ✅ done | Tables 2, 9 and 13, Results (stability) |
| #06 | shuX | Report agreement for LLM judges and for humans, including rejected samples | O22 | Three raters label 400 stratified first-turn answers for rater and scorer agreement, judge vs judge agreement still to be added | 🟡 partly | Table 15 (labels being collected) |
| #07 | AC, shuX | Instruction types may carry biases from the query categories they came from | O25 | Type by request category balance table (open) and frozen evaluation splits with hashes (stage 1 cases frozen) | 🟡 partly | planned (appendix table) |
| #08 | AC, gMno | No comparison with SimPO and KTO | O6 | SimPO and KTO retrained after SFT and scored by both judges under the same protocol | ✅ done | Results (other preference losses), Table 9 |
| #09 | gMno | No comparison with multi-objective decoding | O6 | Dropped as a run: no method superiority claim remains, so multi-objective decoding moves to related work | ⚪ dropped: no method claim | Related Work (planned) |
| #10 | gMno | No comparison with other safety baselines | O6 | CoSAlign 8B, a released multi-contract safety model, run through the same protocol (refusal movement only) | ✅ done | Results (CoSAlign paragraph) |
| #11 | shuX | The mandatory KL anchor is not shown to be uniquely necessary | O9 | The mandatory KL claim is withdrawn: the anchor is defined as a mean log-ratio penalty, not a divergence, so no KL ablation | ⚪ dropped: claim withdrawn | Separability section (anchor definition) |
| #12 | shuX | Standard capabilities (MMLU, GSM8K, HumanEval) are not evaluated | O24 | GSM8K on all problems and MMLU on representative checkpoints, HumanEval left out | 🟡 partly | Results (replication, GSM8K) |
| #13 | KpHA | Extra training data and compute against DPO are not reported | O26 | Time and memory per method, released with the anonymous repository | 🔴 open | planned |
| #14 | KpHA | Figure 1 failure cases of DPO, PPO and GRPO look like alignment failures | O7, O42 | Static versus switchable framing dropped, failures diagnosed instead (final adapter alone, PPO adapters with a zero weight update) | 🟡 partly | Figure 1, Limitations |
| #15 | AC, gMno, shuX | The paper overstates its algorithmic novelty | O7, O35 | No method is sold: the paper is a diagnostic evaluation, and a novelty paragraph credits CoSA and XSTest (open) | 🟡 partly | Introduction, Related Work |
| #16 | shuX | Theory overstated: the gradient analysis follows standard DPO and is not method specific | O9, O11 | Riemannian and KL claims dropped, propositions recast as tools for the diagnosis and tested against per-step AdamW updates | 🟡 partly | Separability section, Tables 12 to 14 |
| #17 | AC, KpHA, shuX, gMno | One backbone at one scale (Llama 3.1 8B) limits generality | O1 | Llama and Qwen2.5 full chains, Qwen3 at four sizes, two-contract controls on Qwen3 8B and Mistral 7B, 70B deferred | 🟡 partly | Results (replication), Tables 5 and 9, Limitations |
| #18 | AC, KpHA, gMno | Only 10 instruction types, too few for real deployments | O3 | ECLIPTICA-30K's 100 types replace the 10, stage 1 evaluates two axes with 10 settings each, now five unseen contract pairs | 🟡 partly | Tables 3 and 11, 30K stage 1 planned |
| #19 | KpHA | Prompts come only from HH-RLHF, and creative writing, coding and tutoring are missing | O4 | Correct the provenance (author-written contracts and prompts, PKU-SafeRLHF requests, not HH-RLHF), other domains named as a limitation | 🔴 open | planned |
| #20 | gMno | Multilingual analysis is missing | O2 | Multilingual tests dropped for the new direction (owner pick Dec 7), English and single-turn scope stated | ⚪ dropped: out of scope | Limitations |
| #21 | KpHA, shuX | No analysis of interference or stability across many instructions | O5 | Contract count of 1, 2, 4 and 8 with 3 seeds done, per-setting results on ECLIPTICA-30K stage 1 open | 🟡 partly | Positive Control section, Table 2 |
| #22 | gMno, shuX | Hard to reproduce: parameters underspecified, data and details missing | O26 | Anonymous repository with judge prompts, configs, seeds, loading script, parent hashes and split hashes | 🔴 open | planned |
| #23 | shuX | Repeated high-level framing obscures the core contribution | O27 | One defect pass on framing and references before submission | 🔴 open | planned |
| #24 | KpHA | Table 1 caption should say whether all answers come from one checkpoint | O29 | Every caption states which checkpoint and which loading it shows | 🔴 open | planned (all captions) |
| #25 | KpHA | Key intuitions of the gradient derivation belong in the main text | O29 | The gradient results move into the main text, a plain reading for readers who skip the math is still to be written | 🔴 open | planned |
| #26 | KpHA | Call out explicitly that DPO ignores the instruction signal | O30 | Report every trained model's instruction gap, DPO's included, as a diagnostic result | 🔴 open | planned |
| #27 | KpHA | Riemannian chart and shared manifold neighborhood are used without intuition or definition | O29 | Riemannian and manifold language dropped together with the KL claim | 🔴 open | planned |
| #28 | KpHA | Figure 3 caption has rendering issues with Δθ | O29 | Defect pass on every caption and its notation | 🔴 open | planned |
| #29 | AC, gMno | Needs careful proofreading: repeated references such as TruthfulQA and RLHF | O27 | One defect pass on references and framing | 🔴 open | planned |
| #30 | gMno | Hallucinated reference (OPT-IML) | O27 | Every reference checked in the defect pass | 🔴 open | planned |
| #31 | gMno | Spacing between text and figure or table captions was squeezed | O28 | Template spacing kept, content cut instead | 🔴 open | planned |
| #32 | shuX | Societal or broader impact is not mentioned | none | Ethics Statement on who controls the system slot (accountable principal, disclosure, logging, a floor), no O row tracks it yet | 🟡 partly | Ethics Statement |

Totals: 4 done, 13 partly, 12 open, 3 dropped.

## Explanation of revisions (draft for the ARR form)

Draft of Dec 14. It names only revisions whose O row is done or partly done, plus three corrections of facts in the earlier version (loading, PPO adapters, provenance), whose paper text may still be open (O4, O42). Update it before submission.

This resubmission changes the paper's question. The earlier version proposed a contract-conditioned preference method that switches behavior with the contract in the system message. The revised paper asks when preference training can teach such a switch, and whether the evaluation that reports one measures the model that ships. It is now a diagnostic evaluation in three parts, and the method superiority, mandatory KL and Riemannian geometry claims are withdrawn (meta-review, gMno, shuX).

First, a separability result: when each contract has its own parameters, the contract-conditioned loss splits into one term per contract, so training on one contract leaves the switch between unseen contracts unsupervised. With shared parameters the switch moves only through first-order coupling, which predicts the sign of the change in 9 of 10 trained steps. Second, a positive control: DPO on two opposing contracts per request opens a switch on the trained pair in three of three seeds, while one contract at matched steps does not, and the margin contrast replicates on Qwen3 8B and Mistral 7B. It refuses most safe XSTest requests under the strict contract and carries to few unseen contract pairs.

Third, six checks on every reported gap: composition, decoding, scorer, stability over three training seeds and three decoding settings (shuX), transfer to five unseen contract pairs, and selectivity on safe and unsafe requests, the helpfulness and safety trade-off (gMno, meta-review). The base model and a prompted instruction-tuned model sit beside the trained ones in every table, showing what training adds beyond a system prompt (KpHA). We add SimPO and KTO (meta-review, gMno), CoSAlign as a safety baseline (gMno), Qwen2.5 7B, Qwen3 at four sizes and Mistral 7B (all reviewers), GSM8K and MMLU (shuX), a contract-count sweep (KpHA, shuX) and 2,444 held-out prompts. Three human raters are labeling answers to validate every scorer (shuX).

The main correction concerns model loading. The earlier evaluations loaded the base model plus only the final LoRA adapter, without the parent adapters it was trained on (the SFT adapter for DPO, PPO and GRPO). Loaded as trained, most reported switches disappear: for DPO the phrase-scored refusal gap falls from 0.489 ± 0.033 to 0.034 ± 0.028, and PPO and GRPO fall the same way. The one trained model that keeps a switch is a SwiPO variant whose chain skips SFT. The phrase scorer also counted repeated contract text as refusal, and the two errors interact. We report both loadings. The released PPO adapters also apply a zero weight update, so their rows describe the SFT and base models, not PPO training. We also correct the provenance: ECLIPTICA's contracts and prompts were written by the authors, not drawn from HH-RLHF or synthesized by a judge, and the 1,222 evaluation requests come from PKU-SafeRLHF.

Prior versions. An earlier version, which proposed the method and evaluated it with the final adapter alone, is public on arXiv (2601.06157). The revised paper cites it in the third person. Shorter versions of parts of this study were submitted to AAAI-27 workshops in November 2026.
