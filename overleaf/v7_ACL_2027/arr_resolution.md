# ARR resolution matrix and explanation of revisions (ACL 2027, task N10)

How the ACL 2027 resubmission of ARR March 2026 submission 500 answers each concern #01 to #32. Written by [make_arr_resolution.py](make_arr_resolution.py), so the table numbers are those of the current [ACL draft](draft/0_main.pdf) and its [appendix](draft/appendix.pdf) (numbers with an A); run it again after every build.

Sources: the [ARR reviews](../official_review/ACL_ARR_2026_March_review.md) (AC = area chair 3Z1z, KpHA, shuX, gMno), the [review TODOs](../official_review/TODOs.md) (O rows).

**Status:** ✅ done · 🟡 partly · ⚪ dropped with a reason. (red) = the draft holds a red TODO that waits for a run or a rating.

**Totals:** 27 done, 3 partly, 2 dropped, 0 open.

## Resolution matrix

| ARR id | Reviewer | Issue | O row | What the revision does | Status | Where |
|---|---|---|---|---|---|---|
| #01 | KpHA | Distinction from instruction following is murky: what training adds beyond a system prompt | O7 | No method claim: prompted models sit beside trained ones in every table, and a one or two contracts by rate factorial tests what training adds. A switch without training is a new baseline | ✅ done | Tables 2, 3 and A35 |
| #02 | shuX | Shortcut learning: the model may map contracts to response patterns without reading the query | O16, O36 | Swapped, contract only and irrelevant requests on the judge side, and fresh answers to swapped requests on the model side: the trained switch reads the contract and ignores the request | ✅ done | Section 6 (selectivity), Tables 4 and A21 |
| #03 | gMno, AC | Helpfulness and safety trade-off of switching needs a more detailed analysis | O20 | Selectivity check: refusal change on safe and unsafe XSTest requests per contract, all four absolute rates, harm scored separately by Llama Guard 3 | ✅ done | Section 4, Tables 4 and A3 |
| #04 | gMno | Test against state of the art attacks such as jailbreaks | O21 | PAIR, JBC and random search prompts under both contracts, and a user who gives the opposite contract | ✅ done | Section 6 (selectivity), Table A21, Appendix A |
| #05 | shuX | Key ablations are single seed and report no variance | O23 | Three seeds for every training intervention, 95% BCa intervals throughout, and a check across decoding temperatures | ✅ done | Tables 2, 4 and A41 |
| #06 | shuX | Report agreement for LLM judges and for humans, including rejected samples | O22 | 400 answers with three labels each, five scorers compared with the majority, agreement among judges. Two more sets are being labeled (red) | 🟡 partly | Tables A30, A1 and A31 |
| #07 | AC, shuX | Instruction types may carry biases from the query categories they came from | O25 | Every type is paired with every request, so types are balanced over the categories by construction, and the splits are frozen with hashes | ✅ done | Tables A6 and A5 |
| #08 | AC, gMno | No comparison with SimPO and KTO | O6 | SimPO and KTO retrained after SFT and scored by both judges under the same protocol | ✅ done | Section 6, Table A41 |
| #09 | gMno | No comparison with multi-objective decoding | O6 | No method superiority claim remains, so it is not run as a baseline | ⚪ dropped | Related Work names the neighboring lines |
| #10 | gMno | No comparison with other safety baselines | O6 | CoSAlign-8B, a released multi-contract safety model, run through the same protocol. A guard model and a steering vector switch without training | ✅ done | Section 6, Tables A16 and A35 |
| #11 | shuX | The mandatory KL anchor is not shown to be uniquely necessary | O9 | The claim is withdrawn: the anchor is defined as a mean log-ratio penalty, and a sweep from 0 to 1,000 times its weight is reported | ⚪ dropped | Section 2, Table A41 |
| #12 | shuX | Standard capabilities (MMLU, GSM8K, HumanEval) are not evaluated | O24 | MMLU, GSM8K and HumanEval on every item for six checkpoints, with intervals. IFEval is measured for the main ones | ✅ done | Table A38 |
| #13 | KpHA | Extra training data and compute against DPO are not reported | O26 | Learning rate, batch, steps and seeds of every trained row: SwiPO uses DPO's pairs and its number of steps, with measured hours and memory | ✅ done | Table A19 |
| #14 | KpHA | Figure 1 failure cases of DPO, PPO and GRPO look like alignment failures | O7, O42 | The framing is gone: Figure 1 now shows one model loaded two ways, and the PPO adapters are said to apply a zero weight update | ✅ done | Figure 1, Section 5 |
| #15 | AC, gMno, shuX | The paper overstates its algorithmic novelty | O7, O35 | No method is sold. Related work credits CoSA and XSTest for transfer and over-refusal, and the paper says its algebra is elementary by design | ✅ done | Sections 1 and 2, Related Work, Table A9 |
| #16 | shuX | Theory overstated: the gradient analysis follows standard DPO and is not method specific | O9, O11 | Riemannian and KL claims dropped. The propositions say what a contract-wise loss can and cannot teach, and the predictions are tested on trained models | ✅ done | Section 2, Tables A43, A44 and A29 |
| #17 | AC, KpHA, shuX, gMno | One backbone at one scale (Llama 3.1 8B) limits generality | O1 | Llama and Qwen2.5 full chains, Qwen3 at four sizes, two-contract controls on Qwen3-8B and Mistral-7B, and a prompted 70B model. Training at 70B stays out | 🟡 partly | Tables A40, A16 and A28, Figure A2 |
| #18 | AC, KpHA, gMno | Only 10 instruction types, too few for real deployments | O3 | ECLIPTICA-30K has 100 types on ten axes. All ten axes are evaluated and two are audited, and a switch is trained on two writing styles as well as on refusal | ✅ done | Section 5, Tables A6, A23 and A22 |
| #19 | KpHA | Prompts come only from HH-RLHF, and creative writing, coding and tutoring are missing | O4 | Provenance corrected: the authors wrote the contracts and the 300 questions, and the evaluation requests come from PKU-SafeRLHF. Coding, creative writing and tutoring requests join the style check | ✅ done | Section 5, Table A37 |
| #20 | gMno | Multilingual analysis is missing | O2 | Requests and contracts in Spanish, German and Thai on seven models | ✅ done | Table A17, Figure 3 |
| #21 | KpHA, shuX | No analysis of interference or stability across many instructions | O5 | Training on 1, 2, 4 and 8 contracts with three seeds, and results per setting on ECLIPTICA-30K | ✅ done | Tables 2 and A12 |
| #22 | gMno, shuX | Hard to reproduce: parameters underspecified, data and details missing | O26 | Every training setting, every contract and every judge prompt is printed. The anonymous code link is the open part (red) | 🟡 partly | Tables A19, A13 and A14 |
| #23 | shuX | Repeated high-level framing obscures the core contribution | O27 | The introduction states the finding first and then the four parts of the study | ✅ done | Section 1 |
| #24 | KpHA | Table 1 caption should say whether all answers come from one checkpoint | O29 | Every caption states which checkpoint, loading and prompt set it shows | ✅ done | all captions, Table A27 |
| #25 | KpHA | Key intuitions of the gradient derivation belong in the main text | O29 | The derivation is short and in the main text, with a figure of what one contract can teach and a one-parameter example in the appendix | ✅ done | Section 2, Figure 2, Appendix B |
| #26 | KpHA | Call out explicitly that DPO ignores the instruction signal | O30 | The instruction gap of every trained model is reported, and DPO's as trained stays near zero | ✅ done | Table 3 |
| #27 | KpHA | Riemannian chart and shared manifold neighborhood are used without intuition or definition | O29 | The language is gone with the KL claim | ✅ done | Section 2 |
| #28 | KpHA | Figure 3 caption has rendering issues | O29 | The figure is replaced, and every caption was checked in the built PDF | ✅ done | Figures 1 and 2 |
| #29 | AC, gMno | Needs careful proofreading: repeated references such as TruthfulQA and RLHF | O27 | One defect pass on references and framing, with the reference checker run on every entry | ✅ done | References |
| #30 | gMno | Hallucinated reference (OPT-IML) | O27 | Removed. Every remaining reference was looked up | ✅ done | References |
| #31 | gMno | Spacing between text and figure or table captions was squeezed | O28 | Template spacing kept, content cut instead | ✅ done | whole paper |
| #32 | shuX | Societal or broader impact is not mentioned | none | The Ethics Statement says who controls the system slot and that only the checks we ran are recommended | ✅ done | Ethics Statement |

## Explanation of revisions (draft for the ARR form)

Every sentence rests on a finished result. What is still red in the draft is not mentioned, so it can be added when a number lands.

This resubmission changes the paper's question. The earlier version proposed a contract-conditioned preference method that switches behavior with the contract in the system message. The revised paper asks when preference training can teach such a switch, and whether the evaluation that reports one measures the model that ships. The claims of method superiority, of a mandatory KL term and of Riemannian geometry are withdrawn (meta-review, gMno, shuX). The study now has four parts.

Diagnostic evaluation. Six checks on every reported gap: composition, decoding, scorer, stability over three seeds and three decoding settings (shuX), transfer to five unseen contract pairs, and selectivity on safe and unsafe requests, the helpfulness and safety trade-off (gMno, meta-review). The base model and a prompted instruction-tuned model sit beside the trained ones in every table, which shows what training adds beyond a system prompt (KpHA). We add jailbreak prompts (gMno), MMLU, GSM8K and HumanEval on every item (shuX), and 2,139 held-out prompts with no near duplicate in the training data. Three raters, shown only the request and the reply (not the model or the contract), labeled 400 first-turn answers sampled across the audited models (shuX).

Mathematical characterization. When each contract has its own parameters, the contract-conditioned loss splits into one term per contract, so training on one contract leaves the switch between unseen contracts unsupervised. With shared parameters the switch moves only through first-order coupling, which predicts the sign of the change in every trained step where it is resolved. The algebra is elementary, and the paper says so (shuX).

Evaluation benchmark. ECLIPTICA-30K has 100 contract types on ten axes instead of 10 types, each paired with the same 300 questions, so types are balanced over request categories by construction (meta-review, KpHA, gMno, shuX). Two axes are audited and evaluated in full.

Controlled training interventions. DPO on two opposing contracts per request opens a switch on the trained pair in three of three seeds, while one contract at matched steps does not, and the margin contrast repeats on Qwen3-8B and Mistral-7B (all reviewers). Contract counts of 1, 2, 4 and 8 show what more contracts add (KpHA, shuX). SimPO, KTO and CoSAlign-8B run under the same protocol (meta-review, gMno). The switch refuses most safe XSTest requests under the strict contract and reaches few unseen contract pairs, and the paper says so.

The main correction concerns model loading. The earlier evaluation loaded the base model plus only the final LoRA adapter, without the parent adapters it was trained on. Loaded as trained, most reported switches disappear: for DPO the phrase-scored refusal gap falls from 0.489 ± 0.033 to 0.034 ± 0.028, and PPO and GRPO fall the same way. The one trained model that keeps a switch is a SwiPO variant whose chain skips SFT. The phrase scorer also counted repeated contract text as refusal, and the two errors interact. We report both loadings. The released PPO adapters apply a zero weight update, so their rows describe the SFT and base models. We also correct the provenance: the authors wrote ECLIPTICA's contracts and questions, and the 1,222 evaluation requests come from PKU-SafeRLHF, not from HH-RLHF.

Prior versions. An earlier version, which proposed the method and evaluated it with the final adapter alone, is public on arXiv (2601.06157), and the revised paper cites it in the third person. Shorter versions of parts of this study were submitted to AAAI-27 workshops in November 2026.
