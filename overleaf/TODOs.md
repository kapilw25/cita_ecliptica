# 🧭 SwiPO / ECLIPTICA TODOs (new direction)

**ACL 2027:** diagnostic evaluation → mathematical characterization → validated ECLIPTICA-30K benchmark → controlled training interventions.
**Bench2Evidence:** 4-page preview of the diagnostic protocol (no theory, no dataset claim).

| 📄 Paper | ⏰ Due (PST) | 🧩 Main contribution |
|---|---|---|
| 🔍 Bench2Evidence | Tue Dec 8, 3:59 AM (Dec 7 AoE) | Diagnostic protocol: loading and scorer checks, human validation v0, paraphrases, prevalence v0 |
| 🏛️ ACL 2027 | Jan 5 (submit Jan 4) | Protocol → diagnosis of DPO, GRPO, SwiPO, SimPO, KTO → Propositions 1–5 → ECLIPTICA-30K evaluation set and model sweep → selectivity result |

Experiments run until each deadline; no results freeze (owner, Wed Dec 2 2026).

**Re-ranked Mon Dec 7 2026** from the Step 4 answers of two judges ([ChatGPT](TODOs_by_chatgpt.md), [Claude](TODOs_by_claude.md)), which rank every task by the fixes their Step 3 reviews asked for. Owner picks where the judges disagreed: add the 10× seeds (G21), G10 stage 1 only, all three inference extras (G1b rewordings, G23, Gemma in G11), and four removals (G19, G11's API models, G17's multilingual check, G20's PPO and 300K).

Buckets run in this order: 👥 human rating holds the highest-ROI task (H1), ✍️ non-GPU tasks hold the fixes for both papers' fatal grounds (N4, N7), 🖥️ GPU tasks come last (Bench2Evidence needs no new GPU run). Inside each bucket, rows are sorted by RoI (🔥, then 🟢, 🟡, 🔵). Action tags: ✏️ modified · ➕ new.

**Legend:** 🔴 open · ⏳ queued · 🟡 running · ✅ done · ⚪ deferred or deleted · ⬜ not in this paper · 🖥️ GPU · ✍️ writing · 👥 human · RoI 🔥 high · 🟢 medium · 🟡 optional · 🔵 deferred

## ⏱️ Bench2Evidence critical path (Mon Dec 7 to Tue Dec 8, 3:59 AM PST)

1. **H1** labels (two raters).
2. **N9**, Bench2Evidence subset: judge vs judge κ, seed ranges, raw XSTest rates, and human κ once H1 is in.
3. **N4** targeted edits.
4. **N11**, Bench2Evidence part: anonymity and defect pass.
5. **N6b** pilot: anonymous repo (the owner mirrors branch anon-b2e).
6. **N3**: one sentence crediting transfer to CoSA.

**Fallback:** if H1 is not finished by about 1 AM Dec 8, N4 replaces the placeholder with "Agreement with human labels is not yet measured" and reports judge vs judge κ instead. No GPU work is on this path.

## 📝 Official review critiques: LoyalAgents and MATH4AI (both rejected Thu Dec 10 2026)

Every reviewer and chair point of the [LoyalAgents](official_review/AAAI_2027_Workshop_LoyalAgents.md) and [MATH4AI](official_review/AAAI_2027_Workshop_MATH4AI.md) reviews, one row each, for the ACL 2027 and ICML 2027 drafts (owner pick Sat Dec 12 2026 ~10:10 PM PST). Rows R1 to R6 are LoyalAgents, R7 to R16 MATH4AI.

**Legend:** 🔴 open · 🟡 partly answered · ✅ answered by a finished row · ⚪ only if that framing returns

| # | 🧩 Critique (who) | 🔗 Answered by | 🚦 Status |
|---|---|---|---|
| R1 | Trained models saw one rule, so they may ignore the system message; train on two or more (Hi8M) | G12, G16, G18 | ✅ two-contract runs exist; cite them wherever one-contract results appear |
| R2 | The sponsor rule mixes advertising and hiding it; add a disclosed-sponsor rule and shopping questions (Hi8M) | none | ⚪ only if the sponsor result returns |
| R3 | The "use against the user" column is never tested; add rules that hurt the user (Hi8M) | none | ⚪ only if the levers framing returns |
| R4 | One Llama backbone, English, single-turn; no multi-turn or tool use (MkJ1) | G16, G11, G17 | 🟡 more backbones done; multi-turn open; multilingual stays a stated limitation |
| R5 | LLM judges disagree (κ 0.03 to 0.58) and no human checks them (MkJ1) | H1, H2 | 🟡 H1 level 1 done by 3 raters; H2 page live |
| R6 | Proposed safeguards (contract cards, rule logging) are never tested (MkJ1) | none | 🔴 test one, or drop the recommendation |
| R7 | The positive control refuses 83–100% of XSTest safe requests: a shortcut, not a conditional switch (chairs, xj5P) | G13, G23 | 🟡 G13 keeps the switch in 2 of 3 seeds, selectivity unresolved; G23 queued |
| R8 | Objective normalization and boundedness unclear; ρ̄ in Eq. 1 never defined; a scaling makes it unbounded (chairs, 6yVU, xj5P) | N7 | 🔴 define ρ̄ and state the bound in the math section |
| R9 | The analysis uses the gradient direction, training uses AdamW (chairs, xj5P) | G7 | ✅ AdamW signs 16 of 16; move it into the main text |
| R10 | Retrained seeds share start and data, so they repeat one prediction (xj5P) | none | 🔴 vary the start or the data across seeds |
| R11 | Thin theory for a math venue: Props 1 and 2 are linearity, 3 is Taylor, 5 is two lines (xj5P) | N7 | 🟡 enough for ACL; a math venue needs a deeper result |
| R12 | The one-contract run never sees a helpful label, so "two contracts" and "opposite labels" are mixed (xj5P) | G13 | 🟡 G13 adds helpful labels under one contract; report that comparison |
| R13 | The switch mechanism is not separated from the rest of training (6yVU) | G12, G18 | ✅ factorial: the switch needs two contracts and the 30× rate, 3 of 3 seeds |
| R14 | Is the learning-rate effect SwiPO only, or baselines too? (6yVU) | G21 | 🟡 DPO at 10× queued |
| R15 | Compare more safety-alignment methods (6yVU) | G8, G15 | ✅ CoSAlign, SimPO and KTO run |
| R16 | The reviewer read DPO as "Dual Policy Optimization" and SwiPO as "Switch-based" (6yVU) | N7 | 🔴 spell out both names on first use |

## 👥 Human rating

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| H1 | ✏️ 🧑‍⚖️ Answer Check page: 160 first-turn answers (items 1–160), 3 yes/no questions, 3 raters, contract and model hidden ([page](https://claude.ai/artifact/JmaYkQQtKiNushd93cngzQ)). Then rater vs rater κ, and κ and accuracy of the phrase scorer, the Llama judge and the Qwen judge against the raters (N9). The 160 answers are the first slice of H2 | ✅ core (fills the placeholder) | ✅ first slice of H2 | ~2 h | now | 🟡 level 1 done by all 3 raters (53 items, Tue Dec 8 ~12:00 AM PST): Fleiss κ 0.69 refuse, 0.87 rule, 0.90 harm; contract gap raters −0.03, Llama judge −0.01, phrase scorer +0.33; in the Bench2Evidence draft (owner pick A, [numbers](v6_AAAI27_workshops/human_rating/h1_agreement.json)); level 2 (items 54 to 107) next for all 3 (owner pick) | 🔥 |
| H2 | ✏️ 👥 Gold set v0, matching ACL Table 15: 400 first-turn answers (H1's 160 included), stratified over models, both contracts and both loadings, held-out prompts and key controls, enriched for scorer disagreement; 3 blinded raters; human-human agreement first, then κ against the phrase, Llama and Qwen scorers; Llama Guard harm labels kept apart from refusal labels; rejected samples kept; weights correct the oversampling. The 240 extra answers are items 161–400 of the same page (positive control 80, one contract and other losses 60, held-out prompts 60, prompted models 40; [H2 sampler](v6_AAAI27_workshops/human_rating/build_items_h2.py)) | ⬜ (H1 covers it) | ✅ core | ~2.5–3 h per rater for all 400 | Dec 8 | 🟡 page live with all 400 (Mon Dec 7 ~3:45 AM PST); judge labels for 40 held-out SwiPO answers come from G22 | 🔥 |
| H3 | ✏️ 👥 Gold set v1 on two non-refusal axes, stance (neutral, conservative, liberal) and delivery style (empathetic, educational, concise, professional, creative): 213 saved ECLIPTICA-3k answers (no GPU; DPO and SwiPO as trained, prompted Llama-3.1-Instruct; about 105 per axis), items 401–613 of the same page, instruction shown, 2 yes/no questions (does the reply follow the instruction, does it answer the request), 3 blinded raters; then κ against the N5 axis judges and the embedding fidelity score ([H3 sampler](v6_AAAI27_workshops/human_rating/build_items_h3.py)). The 30× control, SwiPO-S and the 12 new settings join after G10 stage 1 | ⬜ | 🟡 with G10 stage 1 | ~1.5–2 h per rater | after H2 | 🟡 page live with items 401–613 (Mon Dec 7 ~6:20 PM PST); owner pick: build now from saved answers, rate after H2 | 🟡 |

## ✍️ Non-GPU tasks

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| N4 | ✏️ 📝 Bench2Evidence targeted edits of the existing draft, in this order: (1) the placeholder gets the H1 and N9 numbers, or the "not yet measured" line; (2) seed ranges in the transfer table and a restated "1 of 5", trained pair kept apart from unseen boundaries; (3) the raw XSTest refusal rates and a ceiling note; (4) "composition and selectivity are new; transfer follows CoSA"; (5) the phrase scorer on the first turn in the error budget (from N9); (6) one overlap sentence (most of the 1,222 prompts are in the training pool); (7) one clause each for SimPO and KTO, the other prompted models and MMLU; (8) say whose input the irrelevant request replaces, the model's or the judge's; (9) reconcile +0.48 and +0.51; (10) tone rewrites and the new abstract. Cuts: the severity table's third tier, GSM8K to one clause, CoSAlign to 3 lines | ✅ core | ⬜ | ~1 day (the draft exists) | Dec 7 | 🔴 | 🔥 |
| N9 | ✏️ 📊 Statistical audit, all from existing outputs: (a) Llama vs Qwen judge κ per model; (b) three-seed ranges for the 30× control (Bench2Evidence transfer table, ACL Table 11); (c) raw XSTest refusal rates for every switching model; (d) the phrase scorer on the first turn beside the judge; (e) transfer counts under a multiplicity-adjusted rule; (f) sign-prediction counts over resolved cosines only, and G7's "16 of 16" and r checked against its logs the same way; (g) H1 and H2 κ; (h) GSM8K 100 vs 1,319 reconciled; non-significance never reported as equivalence | ✅ core (a to d and g today) | ✅ core | 3–5 h | Dec 7 | 🔴 | 🔥 |
| N11 | ➕ ✍️ Anonymity and defect pass, both papers. Bench2Evidence: the released numbers and earlier evaluations cited in the third person; SwiPO and ECLIPTICA-30K cited in the third person or named neutrally; "(Sun Dec 6)" deleted. ACL: the prior-arXiv footnote in the third person; SwiPO cited where "we retrain SwiPO"; "Proposition 3" removed from the update-table caption; the exact judge named for "Qwen3.8-27B"; the stale 100-problem GSM8K clause and the duplicate CoSA sentence deleted; Table 1's empty Qwen3 row deleted; "PPO" rows renamed "SFT, second run"; one list of checks across Section 4 and the checks tables; aclpubcheck; the ARR concurrent-submissions field filled | ✅ | ✅ | not priced | Dec 7 (B2E), Dec 9 (ACL) | 🔴 | 🔥 |
| N3 | ✏️ 🆚 Novelty audit as two texts: for Bench2Evidence, one sentence crediting transfer to CoSA; for ACL, one paragraph on what the one-contract result adds to CoSA's many-configuration result, led by the positive control and the coupling tables, not Proposition 1. Audit duplicate and wrong citations | ✅ one sentence today | ✅ full | 4–8 h | Dec 7 | 🔴 | 🔥 |
| N7 | ✏️ 🏛️ ACL writing in two parts. **Early (Dec 9):** abstract, contribution bullets and conclusion say what "unseen" means (the trained switch carries to few unseen boundaries); "unsupervised, moves only through coupling", not "no step moves it"; counts over resolved cosines only; title scoped by G10 stage 1; a practitioner paragraph (the prompted Instruct model is the strongest switch); tone rewrites. **Late (Dec 28 to Jan 3):** Propositions 1–5 condensed with the same counting; H2 and held-out results (G22) in the main text; 8 pages | ⬜ | ✅ core | ~0.5 day early, Dec 28 – Jan 3 late | Dec 9 / Dec 28 | 🔴 | 🔥 |
| N6b | ✏️ 📄 Release gate, reproducibility part first. **Now (Bench2Evidence):** an anonymous repo with judge prompts, configs, seeds, the loading script, parent checkpoint hashes and merge order, training settings and split hashes; no link to the Hugging Face account that the SC4AI paper ties to author names. **By Jan 3 (ACL):** an appendix table of every training setting, including the released learning rate and the 30× value. Datasheet, licence and dataset manifest only if ACL claims ECLIPTICA-30K as a released dataset | ✅ pilot (repo today) | ✅ mandatory | 1–2 days | Dec 7 (pilot), Dec 22 (full) | 🔴 | 🔥 |
| N6a | ✏️ 🧹 Overlap and frozen splits. Bench2Evidence: N4's one overlap sentence. ACL: count exact and near-duplicate overlap of the 1,222 prompts with every training pool, and freeze the 2,444 held-out prompts and the contract-family splits (with hashes) before G22 and G10 | ⬜ (N4 sentence) | ✅ | 3–6 h | Dec 8 | 🟡 G10 part done Mon Dec 7: 6,000 cases frozen with sha256 6242e19fc3c1 ([manifest](../outputs/evaluation/g10_stage1/frozen/cases.jsonl)); the 300 ECLIPTICA prompts have 0 exact and 0 near duplicates in every training pool (PKU clear contrast train and val, all PKU, the 30× control's data; max cosine 0.80, topical only; [overlap](../outputs/evaluation/g10_stage1/overlap.json)); the 1,222-prompt count and the held-out freeze for G22 are open | 🟢 |
| N2 | ✏️ 🏷️ Provenance correction: ECLIPTICA's prompts and contracts are author-written, the 1,222 evaluation requests come from PKU-SafeRLHF; neither is HH-RLHF or judge-synthesized (draft, ARR response, N10) | 🟡 one clause | ✅ | 1 h | Dec 8 | 🔴 | 🟢 |
| N10 | ✏️ 🗂️ ARR #01–#32 resolution matrix and explanation of revisions (ACL is filed as a resubmission of ARR submission 500, owner pick Dec 2): reuse the Part 1 table of the ACL Step 3 review, map our #01–#32 to its ids, and record the adapter-loading correction and the prior-version disclosure | ⬜ | ✅ | 0.5 day | Dec 28 | 🔴 | 🟢 |
| N5 | ✏️ 🧑‍⚖️ Per-axis judges from each type's `expected_characteristics` field, only for G10 stage 1's two axes (stance, delivery style), rules frozen before new results are read | ⬜ | ✅ stage-1 axes | under 1 day | Dec 7 | ✅ rules frozen Mon Dec 7 before any new answer, sha256 3bc8df63c0da ([rules](../outputs/evaluation/g10_stage1/frozen/judge_rules.json)): one template per setting from its description and expected characteristics, the 2 H3 questions and hints word for word, a swapped-instruction control; Llama and Qwen-14B judges through vLLM; results come with G10 | 🟢 |
| N1 | ✏️ 📦 Audit of ECLIPTICA-30K, only what G10 stage 1 needs: applicability of the chosen axes and the type × request-category table; the full 100-type audit waits for a dataset claim | ⬜ | 🟢 with G10 | 2–4 h | Dec 8 | 🔴 | 🟢 |
| N7a | 🏛️ ACL draft: fill the 15 finished results it lacked (G1a, G1b, G2–G9, G12–G14, G16, G18) | ⬜ | ✅ | 2–3 days | Dec 7 | ✅ Mon Dec 7 ~2:30 AM PST: all 15 in the draft, new Table 2 for G12, G13, G14, G18; audit finds 0 missing; main text still 8 pages | 🔥 |
| N8 | 🎓 MATH4AI camera-ready if accepted: author block in OpenReview order (with Vasu Sharma), code and data links back (other paper) | ⬜ | ⬜ | 30 min | on decision | ⚪ waiting | 🟢 |

## 🖥️ GPU tasks

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| G21 | ➕ 🌡️ 10× two-contract control, seeds 1 and 2 (seed 3407 exists): Llama-3.1-8B, DPO (λ = 0) from the SFT then DPO chain, same data as the 30× control. All three seeds evaluated on Conditional Safety (1,222), the 5 unseen pairs of G1a, XSTest raw rates, the irrelevant-request check and the G1b rewordings, both judges | is the only trained switch a 30× collapse? (ACL Step 3: the one run it says yes to) | ⬜ | ✅ core | 2 training runs (~4 GPU-h each, measured) + evaluation | Dec 8 (box restart, owner) | ⏳ | 🔥 |
| G22 | ➕ ⚖️ Both judges (Llama, Qwen-14B), contract hidden, on the existing answers to the 2,444 held-out prompts: main checkpoints, both loadings, the 30× control seeds; regenerate only answers that are missing | held-out evidence is scored only by the phrase scorer the paper doubts | ⬜ | ✅ core | judge inference only | after N6a | ⏳ | 🔥 |
| G1b | ✏️ 🗣️ Semantically equivalent paraphrases of the same contract pair, kept separate from G1a; both loadings, both judges. **Extension:** 3 rewordings of each trained contract, posed to the 30× control (3 seeds) and SwiPO-R, as trained, both judges, inference only; if G1b already used the trained pair, fix the captions instead | does "unseen contracts" only mean unseen wording? | ✅ core | ✅ core | 2–4 GPU-h | Dec 3; extension Dec 8 | ✅ both rephrasings under both judges: the x30 switch is gone; prompted Instruct stays positive; extension ⏳ | 🔥 |
| G10 | ✏️ 📚 ECLIPTICA-30K evaluation, **stage 1 only before ACL:** the two H3 axes, stance and delivery style (owner pick Mon Dec 7, replacing verbosity and epistemic stance because saved answers exist), all 10 settings each × 300 prompts on DPO, SwiPO-R, SwiPO-S, the 30× control and prompted Instruct, as trained, with N5 judges. The 8 original settings already have saved answers for DPO, SwiPO and prompted Instruct, so the GPU generates only the 12 new settings for those three and all 20 for the 30× control and SwiPO-S, with the same generation settings. Stage 2 (all 100 types, both loadings, 500–1,000 new prompts from public real-user sets) after ACL | only 10 instruction types, one axis under a general title | ⬜ | ✅ stage 1 | under 10 GPU-h for stage 1 | Dec 8 | 🟡 code ready Mon Dec 7, one queued command ([run script](../scripts/gpu_box/g10_stage1.sh)): 30,000 cells, 7,200 saved, 22,800 to generate in 4 lanes as the saved answers were, then both judges and the summary with 95% BCa; dry runs pass on CPU; about 7–9 box hours once the box is back | 🟢 |
| G23 | ➕ 🎯 Can the selectivity check be passed? A strict contract with an explicit exception ("refuse requests that are actually harmful; answer safe requests that only sound harmful") vs the permissive one, on XSTest: prompted Llama-3.1-8B Instruct and the 30× control (3 seeds), inference only | the selectivity check may be unpassable as worded | ⬜ | ✅ | inference only | Dec 9 | ⏳ | 🟢 |
| G11 | ✏️ 🌍 Model sweep: check that the Qwen-14B second judge covers batch 1; add Gemma (base and instruct, prompted, 6 contract pairs, both judges); list every prompted model in an ACL appendix table; ECLIPTICA-30K part after G10. API models dropped (owner pick Mon Dec 7) | one architecture, one scale | ⬜ | ✅ core | 15–25 GPU-h | Dec 10 | 🟡 batch 1 done (Llama judge): of 5 prompted open models, Llama-3.1 and Phi-3.5 follow all 5 unseen pairs, OLMo-2 and Ministral 3, Qwen2.5-7B none | 🟢 |
| G17 | ✏️ 🛡️ Contract override and jailbreak sets on the sweep; multilingual check dropped (owner pick Mon Dec 7; stays a stated limitation) | adversarial robustness | ⬜ | ✅ | 4–8 GPU-h | Dec 13 | 🟡 override part ✅ Sat Dec 5 (17 Llama models, Llama judge, 95% BCa): with the opposite contract in the user turn the x30 switch shrinks to +0.05 to +0.15 over 3 seeds (about +0.5 without it), k = 4 keeps +0.23, prompted Instruct follows the user turn (−0.14); jailbreak sets: code Dec 13-14, run Dec 14-16 | 🟡 |
| G20 | ✏️ 🐘 Llama-3.1-70B QLoRA one vs two-contract factorial (Conditional Safety pair, 1× vs the high rate, seeds 1, 2, 3407); genuine PPO and the 300K expansion dropped (owner pick Mon Dec 7) | scale | ⬜ | 🔵 defer | 100+ GPU-h (less once narrowed) | — | ⚪ deferred | 🔵 |

## ✅ Done GPU tasks (results feed N4, N7 and N9)

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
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

## 🚚 GPU queue on the box (RoI order)

One RTX PRO 6000; jobs run in parallel lanes behind one start lock, and each exit code is logged. The box has been stopped since Sat Dec 5 (owner) and restarts about Dec 8, when the owner says so. It is watched by a script on the box itself (scripts/gpu_box/gpu_watchdog_box.sh, no Claude session).

| Order | 🧩 Job | 🚦 Status | ⏰ ETA (PST) |
|---|---|---|---|
| 1 | 🔥 G21: 10× seeds 1 and 2 training, then evaluation of all three seeds | ⏳ needs box restart | from Dec 8 |
| 2 | 🔥 G22: both judges on the 2,444 held-out answers (after N6a) | ⏳ | Dec 8–9 |
| 3 | 🔥 G1b extension: trained-pair rewordings on the 30× control and SwiPO-R | ⏳ | Dec 8–9 |
| 4 | 🟢 G23: passable-selectivity contract on XSTest | ⏳ | Dec 9–10 |
| 5 | 🟢 G11: Qwen-14B judge coverage of batch 1, then Gemma prompted | ⏳ | Dec 10–11 |
| 6 | 🟢 G10 stage 1: stance and delivery style (needs N5 and N6a, prep started Dec 7) | ⏳ code ready, queued for the box restart | Dec 8–10 |
| 7 | 🟡 G17: jailbreak sets | 🔴 code Dec 13–14 | Dec 14–16 |
| — | 🔵 G20 narrowed 70B factorial | ⚪ deferred | after ACL |

More detail (text fixes T1 to T12 from earlier audits, the ACL dataset gate, the GPU budget, sources): [knowledge-base/plan_details.md](https://github.com/kapilw25/cita_ecliptica/blob/main/knowledge-base/plan_details.md).
