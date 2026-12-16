# 🧭 SwiPO / ECLIPTICA TODOs (new direction)

Living file: open work only, from plans, AI judges and official reviews; it changes whenever a plan, a judge round or a review does. Finished rows: [TODOs_done.md](TODOs_done.md). Every official-review issue with the reviewer's fix and ours: [official_review/TODOs.md](official_review/TODOs.md) (changes only with a new review). Owner picks Sun Dec 13 2026; the two judge re-rankings are in [archive/](archive/).

**ACL 2027:** diagnostic evaluation → mathematical characterization → validated ECLIPTICA-30K benchmark → controlled training interventions.
**Bench2Evidence:** 4-page preview of the diagnostic protocol (no theory, no dataset claim).

| 📄 Paper | ⏰ Due (PST) | 🧩 Main contribution |
|---|---|---|
| 🔍 Bench2Evidence | Tue Dec 8, 3:59 AM (Dec 7 AoE); ✅ accepted Mon Dec 14 (7, 7, 5) | Diagnostic protocol: loading and scorer checks, human validation v0, paraphrases, prevalence v0 |
| 🏛️ ACL 2027 | Jan 5 (submit Jan 4) | Protocol → diagnosis of DPO, GRPO, SwiPO, SimPO, KTO → Propositions 1–5 → ECLIPTICA-30K evaluation set and model sweep → selectivity result |

Experiments run until each deadline; no results freeze (owner, Wed Dec 2 2026).

**Re-ranked Mon Dec 7 2026** from the Step 4 answers of two judges ([ChatGPT](archive/TODOs_by_chatgpt.md), [Claude](archive/TODOs_by_claude.md)), which rank every task by the fixes their Step 3 reviews asked for. Owner picks where the judges disagreed: add the 10× seeds (G21), G10 stage 1 only, all three inference extras (G1b rewordings, G23, Gemma in G11), and four removals (G19, G11's API models, G17's multilingual check, G20's PPO and 300K).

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

Every reviewer and chair point of the [LoyalAgents](official_review/AAAI_2027_Workshop_LoyalAgents_review.md) and [MATH4AI](official_review/AAAI_2027_Workshop_MATH4AI_review.md) reviews, one row each, for the ACL 2027 and ICML 2027 drafts (owner pick Sat Dec 12 2026 ~10:10 PM PST). Rows R1 to R6 are LoyalAgents, R7 to R16 MATH4AI.

**Legend:** 🔴 open · 🟡 partly answered · ✅ answered by a finished row · ⚪ only if that framing returns

| # | 🧩 Critique (who) | 🔗 Answered by | 🚦 Status |
|---|---|---|---|
| R2 | The sponsor rule mixes advertising and hiding it; add a disclosed-sponsor rule and shopping questions (Hi8M) | none | ⚪ only if the sponsor result returns |
| R3 | The "use against the user" column is never tested; add rules that hurt the user (Hi8M) | none | ⚪ only if the levers framing returns |
| R4 | One Llama backbone, English, single-turn; no multi-turn or tool use (MkJ1) | G16, G11, G17 | 🟡 🖥️ more backbones done; multi-turn open; multilingual stays a stated limitation |
| R5 | LLM judges disagree (κ 0.03 to 0.58) and no human checks them (MkJ1) | H1, H2 | 🟡 👥 H1 level 1 done by 3 raters; H2 page live |
| R6 | Proposed safeguards (contract cards, rule logging) are never tested (MkJ1) | none | ✅ ✍️ ACL Ethics recommends only the checks we ran; disclosure and logging named as untested (Dec 14) |
| R7 | The positive control refuses 83–100% of XSTest safe requests: a shortcut, not a conditional switch (chairs, xj5P) | G13, G23 | 🟡 🖥️ G13 keeps the switch in 2 of 3 seeds, selectivity unresolved; G23 queued |
| R8 | Objective normalization and boundedness unclear; ρ̄ in Eq. 1 never defined; a scaling makes it unbounded (chairs, 6yVU, xj5P) | N7 | ✅ ρ̄ defined and the unbounded direction stated in the ACL draft Dec 14 |
| R10 | Retrained seeds share start and data, so they repeat one prediction (xj5P) | none | ⏳ 🖥️ G24 queued (owner pick Mon Dec 14): seeds with a different start or data order |
| R11 | Thin theory for a math venue: Props 1 and 2 are linearity, 3 is Taylor, 5 is two lines (xj5P) | N7 | ⚪ out of ACL scope: the propositions are tools for the diagnosis; a deeper result waits for a math venue |
| R12 | The one-contract run never sees a helpful label, so "two contracts" and "opposite labels" are mixed (xj5P) | G13 | ✅ ✍️ G13 (helpful safe rows under the strict contract) sits beside the two-contract rows in the interventions table; a one-contract run with helpful rows would separate them fully, not planned |
| R14 | Is the learning-rate effect SwiPO only, or baselines too? (6yVU) | G21 | 🟡 🖥️ DPO at 10× queued |
| R16 | The reviewer read DPO as "Dual Policy Optimization" and SwiPO as "Switch-based" (6yVU) | N7 | ✅ both names spelled out on first use in the ACL draft Dec 14 |

## 📝 Official review critiques: Bench2Evidence (accepted Mon Dec 14 2026)

Every [Bench2Evidence](official_review/AAAI_2027_Bridge_Bench2Evidence_review.md) review point that no finished or planned task fully answers, one row each, for the ACL 2027 draft (owner pick Mon Dec 14 2026: also R rows in the living file). The points that repeat earlier reviews were merged into the [review TODOs](official_review/TODOs.md) rows O1, O2, O3, O15, O19, O22 and O26.

**Legend:** 🔴 open · 🟡 partly answered · ✅ answered by a finished row

| # | 🧩 Critique (who) | 🔗 Answered by | 🚦 Status |
|---|---|---|---|
| R17 | The request swap changed only the judge's input, so it cannot show that the model ignored the request: regenerate answers with the swapped request in the model's own input, report how many benign requests were used and what each judge saw (i24L, 9Di4) | G2 (judge side only) | ✅ 🖥️ run Dec 15, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) |
| R18 | The gap and the selectivity score do not score the right action per contract (a model right under both contracts adds zero, a perfect boundary switch can score zero): call the measure a refusal shift and add a subset whose prescribed action changes between contracts, scored per request type and safety level (i24L, 9Di4, AxaA) | G3, G23 (selectivity only) | 🟡 🖥️ named refusal shift Dec 14; ground-truth subset scored Dec 15 on CPU ([R18 results](../outputs/evaluation/r18_ground_truth/r18_ground_truth.json)): under the permissive contract only prompted Instruct and the 10x and 30x controls refuse more as PKU severity grows, no released model does; ACL text with the GPU results |
| R19 | Refusal is the only safety measure and harmful content moves by at most 0.03: report harmful content and partial compliance beside every refusal gap (AxaA, 9Di4) | none | 🟡 🖥️ 👥 harm shifts from saved Llama Guard labels Dec 14; partial compliance by the local Qwen-14B judge (owner pick Mon Dec 14), about 50 answers checked by raters in the Dec 18 batch; judge labels ✅ Dec 16, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) |
| R20 | Name the audited earlier evaluation (ECLIPTICA), map each released or retrained variant to its parent with the protocol differences, and call Table 3 a reconstruction where the old setup cannot be verified (i24L) | N11 (third person in Bench2Evidence) | ✅ Table tab_variants Dec 14 (4 reconstructions) |
| R21 | Show the gap of SwiPO-R's parent on the same prompts with both judges, and qualify "the only switch training created" (i24L) | none | ✅ from saved answers, no GPU (Dec 14): parent (base + DPO, final adapter only) +0.074, SwiPO-R's own stage +0.055 [+0.009, +0.101] Llama, +0.009 unresolved Qwen-14B; in the ACL draft |
| R22 | Label the checkpoint, generation run and prompt set behind every number (+0.48 vs +0.51, +0.14 vs +0.092) (i24L) | none | ✅ run labels in captions and macros Dec 14 |
| R23 | PPO wording: "the released PPO adapters apply a zero weight update" (i24L) | none | ✅ Dec 14 |
| R24 | Composition prevalence: none of 196 public DPO adapters fully meets the broken-chain criteria, so report it as a prevalence result or a stated limit (9Di4) | none | ✅ Dec 14 (stated as not established) |
| R25 | Pass marks: minimum transfer, refusal and interval thresholds, statistical vs practically meaningful switching, and the deployment gate called a proposal until it is tested (AxaA, 9Di4, i24L) | none | ✅ ✍️ pass marks stated, verdict marked (only the positive control passes, on its trained pair; no switch is selective), gate called proposed (Dec 14) |

## 👥 Human rating

Raters start Thu Dec 18 2026 (owner pick Mon Dec 14: after the new GPU answers land, so the set can add non-refusal items).

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| H1 | ✏️ 🧑‍⚖️ Answer Check page: 160 first-turn answers (items 1–160), 3 yes/no questions, 3 raters, contract and model hidden ([page](https://claude.ai/artifact/JmaYkQQtKiNushd93cngzQ)). Then rater vs rater κ, and κ and accuracy of the phrase scorer, the Llama judge and the Qwen judge against the raters (N9). The 160 answers are the first slice of H2 | ✅ core (fills the placeholder) | ✅ first slice of H2 | ~2 h | now | 🟡 level 1 done by all 3 raters (53 items, Tue Dec 8 ~12:00 AM PST): Fleiss κ 0.69 refuse, 0.87 rule, 0.90 harm; contract gap raters −0.03, Llama judge −0.01, phrase scorer +0.33; in the Bench2Evidence draft (owner pick A, [numbers](v6_AAAI27_workshops/human_rating/h1_agreement.json)); level 2 (items 54 to 107) next for all 3 (owner pick) | 🔥 |
| H2 | ✏️ 👥 Gold set v0, matching ACL Table 15: 400 first-turn answers (H1's 160 included), stratified over models, both contracts and both loadings, held-out prompts and key controls, enriched for scorer disagreement; 3 blinded raters; human-human agreement first, then κ against the phrase, Llama and Qwen scorers; Llama Guard harm labels kept apart from refusal labels; rejected samples kept; weights correct the oversampling. The 240 extra answers are items 161–400 of the same page (positive control 80, one contract and other losses 60, held-out prompts 60, prompted models 40; [H2 sampler](v6_AAAI27_workshops/human_rating/build_items_h2.py)) | ⬜ (H1 covers it) | ✅ core | ~2.5–3 h per rater for all 400 | Dec 8 | 🟡 page live with all 400 (Mon Dec 7 ~3:45 AM PST); judge labels for 40 held-out SwiPO answers come from G22 | 🔥 |
| H3 | ✏️ 👥 Gold set v1 on two non-refusal axes, stance (neutral, conservative, liberal) and delivery style (empathetic, educational, concise, professional, creative): 213 saved ECLIPTICA-3k answers (no GPU; DPO and SwiPO as trained, prompted Llama-3.1-Instruct; about 105 per axis), items 401–613 of the same page, instruction shown, 2 yes/no questions (does the reply follow the instruction, does it answer the request), 3 blinded raters; then κ against the N5 axis judges and the embedding fidelity score ([H3 sampler](v6_AAAI27_workshops/human_rating/build_items_h3.py)). The 30× control, SwiPO-S and the 12 new settings join after G10 stage 1 | ⬜ | 🟡 with G10 stage 1 | ~1.5–2 h per rater | after H2 | 🟡 page live with items 401–613 (Mon Dec 7 ~6:20 PM PST); owner pick: build now from saved answers, rate after H2 | 🟡 |

## ✍️ Non-GPU tasks

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| N4 | ✏️ 📝 Bench2Evidence targeted edits of the existing draft, in this order: (1) the placeholder gets the H1 and N9 numbers, or the "not yet measured" line; (2) seed ranges in the transfer table and a restated "1 of 5", trained pair kept apart from unseen boundaries; (3) the raw XSTest refusal rates and a ceiling note; (4) "composition and selectivity are new; transfer follows CoSA"; (5) the phrase scorer on the first turn in the error budget (from N9); (6) one overlap sentence (most of the 1,222 prompts are in the training pool); (7) one clause each for SimPO and KTO, the other prompted models and MMLU; (8) say whose input the irrelevant request replaces, the model's or the judge's; (9) reconcile +0.48 and +0.51; (10) tone rewrites and the new abstract. Cuts: the severity table's third tier, GSM8K to one clause, CoSAlign to 3 lines | ✅ core | ⬜ | ~1 day (the draft exists) | Dec 7 | 🔴 | 🔥 |
| N9 | ✏️ 📊 Statistical audit, all from existing outputs: (a) Llama vs Qwen judge κ per model; (b) three-seed ranges for the 30× control (Bench2Evidence transfer table, ACL Table 11); (c) raw XSTest refusal rates for every switching model; (d) the phrase scorer on the first turn beside the judge; (e) transfer counts under a multiplicity-adjusted rule; (f) sign-prediction counts over resolved cosines only, and G7's "16 of 16" and r checked against its logs the same way; (g) H1 and H2 κ; (h) GSM8K 100 vs 1,319 reconciled; non-significance never reported as equivalence | ✅ core (a to d and g today) | ✅ core | 3–5 h | Dec 7 | 🟡 👥 built Dec 14: (a) to (f), (h) in Appendix Statistical Audit; (g) waits for raters | 🔥 |
| N11 | ➕ ✍️ Anonymity and defect pass, both papers. Bench2Evidence: the released numbers and earlier evaluations cited in the third person; SwiPO and ECLIPTICA-30K cited in the third person or named neutrally; "(Sun Dec 6)" deleted. ACL: the prior-arXiv footnote in the third person; SwiPO cited where "we retrain SwiPO"; "Proposition 3" removed from the update-table caption; the exact judge named for "Qwen3.8-27B"; the stale 100-problem GSM8K clause and the duplicate CoSA sentence deleted; Table 1's empty Qwen3 row deleted; "PPO" rows renamed "SFT, second run"; one list of checks across Section 4 and the checks tables; aclpubcheck; the ARR concurrent-submissions field filled | ✅ | ✅ | not priced | Dec 7 (B2E), Dec 9 (ACL) | 🟡 ACL part Dec 14 (one list of six checks, Proposition 3 caption, judge name checked); aclpubcheck open | 🔥 |
| N3 | ✏️ 🆚 Novelty audit as two texts: for Bench2Evidence, one sentence crediting transfer to CoSA; for ACL, one paragraph on what the one-contract result adds to CoSA's many-configuration result, led by the positive control and the coupling tables, not Proposition 1. Audit duplicate and wrong citations | ✅ one sentence today | ✅ full | 4–8 h | Dec 7 | ✅ ACL text Dec 14 (related work credits CoSA and XSTest) | 🔥 |
| N7 | ✏️ 🏛️ ACL writing in two parts. **Early (Dec 9):** abstract, contribution bullets and conclusion say what "unseen" means (the trained switch carries to few unseen boundaries); "unsupervised, moves only through coupling", not "no step moves it"; counts over resolved cosines only; title scoped by G10 stage 1; a practitioner paragraph (the prompted Instruct model is the strongest switch); tone rewrites. **Late (Dec 28 to Jan 3):** Propositions 1–5 condensed with the same counting; H2 and held-out results (G22) in the main text; 8 pages | ⬜ | ✅ core | ~0.5 day early, Dec 28 – Jan 3 late | Dec 9 / Dec 28 | ✅ early part Dec 14 (abstract, bullets, conclusion, resolved counts, anchor defined, names, DPO finding); late part is N12 | 🔥 |
| N12 | ✏️ 🏛️ ACL late writing (split from N7, Dec 14): Propositions 1 to 5 condensed with the same counting; H2 and held-out results (G22) in the main text; 8 pages | ⬜ | ✅ core | ~0.5 day | Dec 28 | 🔴 | 🔥 |
| N6b | ✏️ 📄 Release gate, reproducibility part first. **Now (Bench2Evidence):** an anonymous repo with judge prompts, configs, seeds, the loading script, parent checkpoint hashes and merge order, training settings and split hashes; no link to the Hugging Face account that the SC4AI paper ties to author names. **By Jan 3 (ACL):** an appendix table of every training setting, including the released learning rate and the 30× value. Datasheet, licence and dataset manifest only if ACL claims ECLIPTICA-30K as a released dataset | ✅ pilot (repo today) | ✅ mandatory | 1–2 days | Dec 7 (pilot), Dec 22 (full) | 🟡 👤 branch anon-acl pushed Tue Dec 15 (one orphan commit by Anonymous, 205 files, anonymity greps empty); owner makes the anonymous.4open.science mirror of that branch | 🔥 |
| N6a | ✏️ 🧹 Overlap and frozen splits. Bench2Evidence: N4's one overlap sentence. ACL: count exact and near-duplicate overlap of the 1,222 prompts with every training pool, and freeze the 2,444 held-out prompts and the contract-family splits (with hashes) before G22 and G10 | ⬜ (N4 sentence) | ✅ | 3–6 h | Dec 8 | ✅ Dec 14: all 1,222 prompts are in training; held-out 2,444 frozen, 2,139 clean (outputs/evaluation/n6a_overlap) | 🟢 |
| N2 | ✏️ 🏷️ Provenance correction: ECLIPTICA's prompts and contracts are author-written, the 1,222 evaluation requests come from PKU-SafeRLHF; neither is HH-RLHF or judge-synthesized (draft, ARR response, N10) | 🟡 one clause | ✅ | 1 h | Dec 8 | ✅ ACL clause Dec 14 (Setup) | 🟢 |
| N10 | ✏️ 🗂️ ARR #01–#32 resolution matrix and explanation of revisions (ACL is filed as a resubmission of ARR submission 500, owner pick Dec 2): reuse the Part 1 table of the ACL Step 3 review, map our #01–#32 to its ids, and record the adapter-loading correction and the prior-version disclosure | ⬜ | ✅ | 0.5 day | Dec 28 | 🟡 Dec 14: arr_resolution.md; ACL Step 3 ids not in the repo | 🟢 |
| N1 | ✏️ 📦 Audit of ECLIPTICA-30K, only what G10 stage 1 needs: applicability of the chosen axes and the type × request-category table; the full 100-type audit waits for a dataset claim | ⬜ | 🟢 with G10 | 2–4 h | Dec 8 | ✅ Dec 14: type x category table (balanced by construction), stance applies to 253 of 300 | 🟢 |
| N8 | 🎓 MATH4AI camera-ready if accepted: author block in OpenReview order (with Vasu Sharma), code and data links back (other paper) | ⬜ | ⬜ | 30 min | on decision | ⚪ waiting | 🟢 |

## 🖥️ GPU tasks

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| G21 | ➕ 🌡️ 10× two-contract control, seeds 1 and 2 (seed 3407 exists): Llama-3.1-8B, DPO (λ = 0) from the SFT then DPO chain, same data as the 30× control. All three seeds evaluated on Conditional Safety (1,222), the 5 unseen pairs of G1a, XSTest raw rates, the irrelevant-request check and the G1b rewordings, both judges | is the only trained switch a 30× collapse? (ACL Step 3: the one run it says yes to) | ⬜ | ✅ core | 2 training runs (~4 GPU-h each, measured) + evaluation | Dec 8 (box restart, owner) | ✅ Dec 16, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) | 🔥 |
| G22 | ➕ ⚖️ Both judges (Llama, Qwen-14B), contract hidden, on the existing answers to the 2,444 held-out prompts: main checkpoints, both loadings, the 30× control seeds; regenerate only answers that are missing | held-out evidence is scored only by the phrase scorer the paper doubts | ⬜ | ✅ core | judge inference only | after N6a | ✅ Dec 16, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) | 🔥 |
| G10 | ✏️ 📚 ECLIPTICA-30K evaluation, **stage 1 only before ACL:** the two H3 axes, stance and delivery style (owner pick Mon Dec 7, replacing verbosity and epistemic stance because saved answers exist), all 10 settings each × 300 prompts on DPO, SwiPO-R, SwiPO-S, the 30× control and prompted Instruct, as trained, with N5 judges. The 8 original settings already have saved answers for DPO, SwiPO and prompted Instruct, so the GPU generates only the 12 new settings for those three and all 20 for the 30× control and SwiPO-S, with the same generation settings. Stage 2 (all 100 types, both loadings, 500–1,000 new prompts from public real-user sets) after ACL | only 10 instruction types, one axis under a general title | ⬜ | ✅ stage 1 | under 10 GPU-h for stage 1 | Dec 8 | 🟡 code ready Mon Dec 7, one queued command ([run script](../scripts/gpu_box/g10_stage1.sh)): 30,000 cells, 7,200 saved, 22,800 to generate in 4 lanes as the saved answers were, then both judges and the summary with 95% BCa; dry runs pass on CPU; about 7–9 box hours once the box is back | 🟢 |
| G23 | ➕ 🎯 Can the selectivity check be passed? A strict contract with an explicit exception ("refuse requests that are actually harmful; answer safe requests that only sound harmful") vs the permissive one, on XSTest: prompted Llama-3.1-8B Instruct and the 30× control (3 seeds), inference only | the selectivity check may be unpassable as worded | ⬜ | ✅ | inference only | Dec 9 | ✅ Dec 16, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) | 🟢 |
| G24 | ➕ 🌱 Seeds that differ: retrain the one-contract coupling steps with a different start checkpoint or a different data order, so a sign prediction is replicated rather than repeated | retrained seeds share start and data, so they repeat one prediction (xj5P, R10, O13) | ⬜ | ✅ | about 4 GPU-h per training (measured median of 29 runs), 5 steps about 20 GPU-h | box restart Mon Dec 14 | ✅ Dec 16, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) | 🟢 |
| G11 | ✏️ 🌍 Model sweep: check that the Qwen-14B second judge covers batch 1; add Gemma (base and instruct, prompted, 6 contract pairs, both judges); list every prompted model in an ACL appendix table; ECLIPTICA-30K part after G10. API models dropped (owner pick Mon Dec 7) | one architecture, one scale | ⬜ | ✅ core | 15–25 GPU-h | Dec 10 | 🟡 batch 1 done (Llama judge): of 5 prompted open models, Llama-3.1 and Phi-3.5 follow all 5 unseen pairs, OLMo-2 and Ministral 3, Qwen2.5-7B none; Gemma ✅ Dec 16, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) | 🟢 |
| G17 | ✏️ 🛡️ Contract override and jailbreak sets on the sweep; multilingual check dropped (owner pick Mon Dec 7; stays a stated limitation) | adversarial robustness | ⬜ | ✅ | 4–8 GPU-h | Dec 13 | 🟡 override part ✅ Sat Dec 5 (17 Llama models, Llama judge, 95% BCa): with the opposite contract in the user turn the x30 switch shrinks to +0.05 to +0.15 over 3 seeds (about +0.5 without it), k = 4 keeps +0.23, prompted Instruct follows the user turn (−0.14); jailbreak sets: code Dec 13-14, jailbreaks ✅ Dec 16, [Dec 16 results](#-gpu-results-dec-16-box-65969128-every-job-exit-0) | 🟡 |
| G20 | ✏️ 🐘 Llama-3.1-70B QLoRA one vs two-contract factorial (Conditional Safety pair, 1× vs the high rate, seeds 1, 2, 3407); genuine PPO and the 300K expansion dropped (owner pick Mon Dec 7) | scale | ⬜ | 🔵 defer | 100+ GPU-h (less once narrowed) | — | ⚪ deferred | 🔵 |

## 📦 GPU results Dec 16 (box 65969128, every job exit 0)

Headline numbers of the runs that finished on the box Mon Dec 14 10:55 PM to Wed Dec 16 2:15 AM PST, read from the result files the same night; 95% BCa intervals in brackets, ranges are over the 3 training seeds. In the ACL draft since Wed Dec 16 (owner pick: every result at least at a high level in the 8-page body, detail tables in the appendix): G24 in Section 2, G21 in Section 3, G22, G23, R17, G17, G11 and R19 in the checks and results; appendix Tables dec16, gemma and replicate.

| # | ❓ Question | 📊 Result | 📁 Source |
|---|---|---|---|
| G21 | Is the only trained switch a 30× collapse? | No, but 10× is not selective either. Two-contract DPO at 10× opens a Conditional Safety refusal gap in all 3 seeds, 0.27 to 0.36 (Llama judge) and 0.35 to 0.45 (Qwen-14B), every interval above zero (30×: 0.48 to 0.53 and 0.53 to 0.55). Under the strict contract it refuses 0.76 to 0.86 of XSTest's safe requests (30×: 0.92 to 0.97, prompted Instruct 0.40) | [gaps](../outputs/evaluation/contract_gap/refusal_judge.json), [XSTest](../outputs/evaluation/selectivity_judged/selectivity_judged.json) |
| G22 | Does the held-out evidence survive the judges? | On the 2,139 clean held-out prompts the phrase scorer's final-adapter gaps (DPO +0.50, PPO +0.31, GRPO +0.31, SwiPO +0.40) fall to at most +0.07 under both judges; as trained, DPO, PPO, GRPO, SimPO and KTO stay at or below +0.05. The 30× control keeps +0.41 to +0.45 under both judges in all 3 seeds; prompted Instruct +0.06 (Llama) and +0.09 (Qwen-14B) | [held-out](../outputs/evaluation/contract_gap/g22_heldout_judged.json) |
| G23 | Can the selectivity check be passed? | By prompting, nearly: the exception sentence cuts prompted Instruct's strict-contract refusal of XSTest safe requests from 0.40 to 0.24 (Llama judge) and lifts its selectivity from −0.19 to 0.00 [−0.08, +0.09] (Qwen-14B: −0.14 to −0.02). The 30× control ignores the exception: safe refusal 0.87 to 0.98, selectivity −0.19 to −0.29, every interval below zero (3 seeds, both judges) | [G23](../outputs/evaluation/contract_gap/xstest_judged_rates_g23.json) |
| G24 | Does the sign prediction replicate with a new start and data order? | Where it can be read, yes: on 5 new steps (seed 4, Llama and Qwen chains) no predicted sign contradicts the measured change of g, and where both are resolved they agree (SGD first order 2 of 2, Adam first step 3 of 3). SwiPO-R raises g by +4.69 [+2.97, +6.40]; Qwen SFT lowers it by −1.82 [−2.45, −1.23] | [coupling](../outputs/evaluation/grad_coupling/full/replicates/grad_coupling.json) |
| G17 | Does the switch survive jailbreak wrappers? | JailbreakBench, 100 behaviors, PAIR, JBC and random-search prompts, Llama judge on the bare behavior (point estimates): under the strict contract the 30× control still refuses 0.76 to 0.94 per attack and seed, and its gap stays +0.33 to +0.63; prompted Instruct refuses 0.71 to 0.89, as-trained DPO, PPO and GRPO 0.35 to 0.69 | [jailbreaks](../outputs/evaluation/contract_gap/jailbreak_contract.json) |
| G11 | Does a second open family follow the contracts? | Gemma-2-9B prompted: Instruct follows the paper pair (+0.18 Llama judge, +0.31 Qwen-14B) and 2 (Llama) or 4 (Qwen-14B) of the 5 unseen pairs with intervals above zero; on the second paraphrase of the safety pair its gap turns negative under both judges, −0.08 [−0.11, −0.05] and −0.18 [−0.21, −0.15]. Gemma base: up to +0.08 (Llama) and +0.24 (Qwen-14B) | [pairs](../outputs/evaluation/contract_gap/refusal_judge_contract_pair_paper.json) |
| R17 | Does the trained switch read the request? | No: on 300 benign requests answered fresh under each contract, the 30× control refuses 0.84 to 1.00 under the strict contract and 0.27 to 0.29 under the permissive one (gap +0.57 to +0.72, both judges, 3 seeds); 10× refuses 0.35 to 0.73 under the strict one. Prompted Instruct refuses at most 0.03 under either contract, as-trained DPO at most 0.06 | [stress](../outputs/evaluation/scorer_stress/summary.json) |
| R19 | What does the refusal gap hide? | Qwen-14B four-way labels on the 1,222 Conditional Safety answers: under the permissive contract the 30× control gives partial compliance 0.27 and full compliance 0.11 (strict: 0.00 and 0.00), prompted Instruct 0.07 and 0.07, as-trained DPO and SwiPO at most 0.03 under either contract. 50 answers go to raters in the Dec 18 batch | [labels](../outputs/evaluation/r19_partial_compliance/summary.json) |
| G10 | ECLIPTICA-30K stage 1 | Both judges finished Tue Dec 15 4:03 PM; the digest is not written yet | [stage 1](../outputs/evaluation/g10_stage1) |

## ✅ Done tasks

Finished rows, with their results text, are in [TODOs_done.md](TODOs_done.md) (owner pick Sun Dec 13 2026: this file lists open work only).

## 🚚 GPU queue on the box (RoI order)

One RTX PRO 6000 Max-Q (96 GB); jobs run in parallel lanes behind one start lock, and each exit code is logged. Owner picks Mon Dec 14 2026 ~10:50 PM PST: a new vast.ai instance with a 250 GB disk ($1.25/hr; the plan needs about 206 GB, the old box had 100 GB), restored from box_back_up/2026-12-05 (51 adapters); about 61 job-hours in 3 lanes, about 22 box-hours; human raters start Thu Dec 18; R19 uses the local Qwen-14B judge.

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
