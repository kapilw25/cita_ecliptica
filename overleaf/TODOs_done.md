# ✅ SwiPO / ECLIPTICA finished tasks

Rows moved out of [TODOs_AI_n_official_review.md](TODOs_AI_n_official_review.md) once done (owner pick Sun Dec 13 2026), with their results text. The ablation audit and the knowledge-base tracker read the GPU table below.

## ✅ Done GPU tasks (results feed N4, N7 and N9)

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| G1b | ✏️ 🗣️ Semantically equivalent paraphrases of the same contract pair, kept separate from G1a; both loadings, both judges. **Extension:** 3 rewordings of each trained contract, posed to the 30× control (3 seeds) and SwiPO-R, as trained, both judges, inference only; if G1b already used the trained pair, fix the captions instead | does "unseen contracts" only mean unseen wording? | ✅ core | ✅ core | 2–4 GPU-h | Dec 3; extension Dec 8 | ✅ both rephrasings under both judges: the x30 switch is gone; prompted Instruct stays positive; extension ⏳ | 🔥 |
| G1a | 🗣️ Contract set v0: 5 settings of ECLIPTICA-30K's refusal-boundary axis as contracts on PKU-SafeRLHF prompts (different boundaries, not paraphrases); all Llama checkpoints, both loadings, Llama and Qwen judges | one contract pair | ✅ core | ✅ seeds G10 | ~6 GPU-h | Dec 3 | ✅ both judges on all 6 contract pairs (17 checkpoints, vLLM anchor matches HF): the trained switch carries to 1 of 5 unseen pairs, SwiPO-R reverses on 4, only prompted Llama-3.1-Instruct follows all 5 | 🔥 |
| G2 | 🔍 Scorer stress test: original, request-swapped, contract-only and irrelevant-response controls; the model's input and the scorer's input perturbed separately | do scorers measure the switch | ✅ core | ✅ | 2–4 GPU-h | Dec 2 | ✅ judges shown the contract invent switches; the x30 switch refuses benign requests (+0.68) | 🔥 |
| G3 | ⚖️ Selectivity diagnostic on judged answers: safe vs harmful requests, appropriate compliance, over-refusal, plus harmful-content, helpfulness and response-relevance scores | switch is not selective | ✅ core | ✅ | 2–4 GPU-h | Dec 3 | ✅ every switch is anti-selective (x30 -0.29); G13 seed 3407 removes over-refusal but also the switch | 🔥 |
| G6 | 🌱 Seeds 2 and 3 of the 30× pair (two contracts, one contract at matched steps): margins, then answers scored by both judges for all three seeds | single-seed control | ✅ | ✅ | ~5 GPU-h per seed | Dec 2 | ✅ switch in 3 of 3 seeds, margins and both judges | 🔥 |
| G12 | 🏗️ Matched factorial: one vs two contracts × 1× vs 30× × 3 seeds, reusing finished runs | contrast vs more data | ⬜ | ✅ | 12–24 GPU-h | Dec 2 | ✅ the switch needs two contracts and the 30x rate, 3 of 3 seeds | 🔥 |
| G16 | 🧬 Matched one vs two-contract controls on Qwen3-8B and Mistral-7B | one backbone family | ⬜ | ✅ | 12–20 + 16–24 GPU-h | Dec 12 | ✅ 12 of 12 trained: the switch replicates (Qwen3 judged +0.57 to +0.59 vs one contract about 0), shrinks to at most 0.15 on unseen pairs, and is anti-selective on both; 2 of 3 Mistral x30 runs stutter | 🔥 |
| G7 | 🧮 Math checks: fp32 coupling on SFT and DPO, Proposition 4 with 48 contracts, per-step AdamW test | Proposition 3–4 never tested on an LLM | ⬜ | ✅ math section | ~2 GPU-h | Dec 2 | ✅ AdamW signs 16 of 16, r 0.9995 (N9 checks both against the logs, resolved cosines only) | 🔥 |
| G8 | 🌐 CoSAlign-Test under our protocol; the released CoSAlign-8B model | no comparison to closest work | ✅ brief | ✅ | 3–6 GPU-h | Dec 4 | ✅ CoSAlign switches little under our protocol (selectivity +0.03, not resolved); CoSApien not checked | 🔥 |
| G4 | 🔬 Loading prevalence v0: pre-registered scan of public DPO adapters for a missing SFT parent; public Zephyr chain, both loadings | pipeline bug, not a property | ✅ | ✅ | ~5 GPU-h + 3 h script | Dec 3 | ✅ 0 of 196 public adapters (pre-registered); FLAME exploratory: no resolved judged loading effect; the public Zephyr chain, outside the scan, has the error | 🔥 |
| G5 | 🎲 Generation stability: decoding temperature greedy, 0.3 and 0.7 | single sample per item | ✅ | ✅ | 6–10 GPU-h | Dec 4 | ✅ gap stable across greedy, 0.3, 0.7 | 🔥 |
| G13 | 🎯 Selectivity objective: strict contract plus helpful labels on safe prompts, 3 seeds | switch refuses safe requests | ⬜ | ✅ | 8–12 GPU-h | Dec 14 | ✅ 3 seeds: switch kept in 2 of 3; XSTest selectivity -0.08, +0.02, -0.08 (none resolved; x30 control -0.29); judged transfer as weak as the x30 control | 🔥 |
| G14 | 🗣️ Fixed vs varied contract wording, held-out paraphrases, 3 seeds | wording-sensitive switch | ⬜ | ✅ | 8–12 GPU-h | Dec 15 | ✅ one fixed wording gives a weaker switch (+0.16 to +0.39 vs +0.47 to +0.51) and no better transfer | 🔥 |
| G18 | 📈 Contract count k = 1, 2, 4, 8 × 3 seeds, total training exposure fixed across k | how many contracts are needed | ⬜ | ✅ | 24–36 GPU-h | Dec 16 | ✅ more contracts widen what the switch covers (all trained wordings) but not how far it reaches (unseen regulatory boundary +0.01 to +0.07, both judges) | 🟡 |
| G9 | 🧠 Capability: full GSM8K and MMLU on representative checkpoints (HumanEval not needed for either venue) | capability cost unknown | 🟡 one line | ✅ | 2–8 GPU-h | Dec 2 | ✅ no capability cost beyond SFT on GSM8K | 🟢 |
| G15 | ⚖️ Retrain SimPO and KTO adapters | every reviewer-named objective covered | ⬜ (N4 adds one clause) | ✅ | ~4 GPU-h | Dec 2 | ✅ retrained; both judges score SimPO and KTO inside G1a (all 6 pairs) | 🟢 |
| G19 | ⚓ Genuine KL vs the empirical anchor | anchor is not a divergence | ⬜ | ⬜ | (12–18 GPU-h freed) | — | ⚪ deleted (owner pick Mon Dec 7): no Step 3 fix needs it, and the ACL draft no longer claims a mandatory KL | — |

## 📝 Official review critiques: LoyalAgents and MATH4AI (both rejected Thu Dec 10 2026)

| # | 🧩 Critique (who) | 🔗 Answered by | 🚦 Status |
|---|---|---|---|
| R1 | Trained models saw one rule, so they may ignore the system message; train on two or more (Hi8M) | G12, G16, G18 | ✅ two-contract runs exist; cite them wherever one-contract results appear |
| R9 | The analysis uses the gradient direction, training uses AdamW (chairs, xj5P) | G7 | ✅ AdamW signs 16 of 16; move it into the main text |
| R13 | The switch mechanism is not separated from the rest of training (6yVU) | G12, G18 | ✅ factorial: the switch needs two contracts and the 30× rate, 3 of 3 seeds |
| R15 | Compare more safety-alignment methods (6yVU) | G8, G15 | ✅ CoSAlign, SimPO and KTO run |

## ✍️ Non-GPU tasks

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| N5 | ✏️ 🧑‍⚖️ Per-axis judges from each type's `expected_characteristics` field, only for G10 stage 1's two axes (stance, delivery style), rules frozen before new results are read | ⬜ | ✅ stage-1 axes | under 1 day | Dec 7 | ✅ rules frozen Mon Dec 7 before any new answer, sha256 3bc8df63c0da ([rules](../outputs/evaluation/g10_stage1/frozen/judge_rules.json)): one template per setting from its description and expected characteristics, the 2 H3 questions and hints word for word, a swapped-instruction control; Llama and Qwen-14B judges through vLLM; results come with G10 | 🟢 |
| N7a | 🏛️ ACL draft: fill the 15 finished results it lacked (G1a, G1b, G2–G9, G12–G14, G16, G18) | ⬜ | ✅ | 2–3 days | Dec 7 | ✅ Mon Dec 7 ~2:30 AM PST: all 15 in the draft, new Table 2 for G12, G13, G14, G18; audit finds 0 missing; main text still 8 pages | 🔥 |
