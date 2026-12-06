# 🗂️ Plan details cut from Overleaf_draft/TODOs.md

Moved here Sat Dec 5 2026 ~10:00 PM PST (owner, button "plan_details.md (trim TODOs)": the long plan text leaves TODOs.md so it stays short for the owner; the HospitalBench owner rule of Fri Dec 4 2026: "TODOs.md is for only me, [new research direction, GPU, non-GPU, human-label] as human to read"). Moved sections: the text fixes T1 to T12, the ACL dataset gate, the GPU budget and the sources line. Below them, TODOs.md as it was before the cut, word for word.

**Legend:** 🔴 open · ✅ done · ⬜ not yet · 🔥 high RoI · 🟢 medium · 🟡 optional

## 📝 Text fixes from earlier audits

| # | 🧩 Fix | 📄 Paper | ⏱️ Cost | 💰 RoI |
|---|---|---|---|---|
| T1 | 🎯 Abstract and intro credit the artifact to loading alone; Table 6 shows a loading × scorer interaction (judge-scored final-only gaps 0.006 to 0.074). Rewrite the attribution | B2E | 30 min | 🔥 |
| T2 | 🧬 SwiPO-R inherits most of its switch from its mis-composed start: state the start (judge 0.074) and SwiPO's own increment (+0.055) | B2E, ACL | 15 min | 🔥 |
| T3 | 🙈 Double-blind: cite arXiv:2601.06157 in the third person in footnote 1; add an anonymous code and data link (Claude prepares a cleaned branch, owner creates the anonymous.4open.science mirror; owner, Thu Dec 3) | B2E | 30 min | 🔥 |
| T4 | 🔢 Abstract "phrase gaps of 0.03 to 0.05" vs Table 1 "0.022 to 0.052"; "every model looks steerable" excludes SFT and base (no parent to drop) | B2E | 10 min | 🟢 |
| T5 | 📊 Report the positive control's 1× and 3× runs, not only 30×; harmonize "0.477 at 30× (absolute)" with "change 0.218 to 0.452 at 10× to 100×" | B2E, ACL | 15 min | 🟢 |
| T6 | ⚙️ Hyperparameters (learning rate 5.4e-6, β, λ, rank 16, batch 8) and a training-cost line (GPU-hours per stage) | B2E, ACL | 20 min | 🟢 |
| T7 | 📚 Missing citations: SimPO, KTO, Zephyr and alignment-handbook, Qwen2.5 and Qwen3, MMLU, GSM8K, Optuna, BCa, Razin et al. 2025 | B2E | 30 min | 🟢 |
| T8 | ✂️ Cut the hidden-sponsor test from B2E (prompted Instruct only, off the protocol); its space goes to H2's human-label table | B2E | 10 min | 🟢 |
| T9 | 🏷️ "Five checks": only the composition check and the interaction budget are new; the other three are adopted (Biderman et al. 2024) | B2E, ACL | 10 min | 🟢 |
| T10 | ✍️ Tone rewrites (abstract opening and ending, PPO sentence, Optuna asymmetry, the human-label line, conclusion) | B2E | 45 min | 🟢 |
| T11 | 📝 Disclose related versions (SC4AI, LoyalAgents, MultiRobust, MATH4AI) on each OpenReview form; fix π₀, which names two different models | B2E, ACL | 15 min | 🟡 |
| T12 | 🧹 Proofreading: duplicate or uncited references, caption spacing per the template | ACL | 1 h | 🟡 |

## 🚦 Dataset gate (ACL)

Call ECLIPTICA-30K "a validated benchmark" only if all hold; otherwise "an evaluation set we release".

| ✅ | Condition |
|---|---|
| ⬜ | All 100 types (10 axes) scored, each with a per-axis scorer validated against human labels |
| ⬜ | ≥1,000 human labels covering every axis, agreement reported |
| ⬜ | New prompts decontaminated against training pools; provenance stated correctly |
| ⬜ | Clear difference from CoSApien and other controllable-safety sets |
| ⬜ | Counterfactual checks (G2) show what each metric measures |

Use 30K, not 300K: reviewers asked for diversity and validity, not size.

## 💰 GPU budget

| Phase | GPU-h | RoI |
|---|---|---|
| 🔍 Bench2Evidence (G1–G9) | 33–60 | 🔥 |
| 📚 ACL benchmark (G10–G12) | 40–90 | 🔥 |
| 🎯 ACL interventions and generalization (G13–G17) | 52–80 | 🔥 |
| 🧮 Optional ablations (G18–G19) | 36–54 | 🟡 |

Sources: the ChatGPT and Claude plans and their coverage reviews (Wed Dec 2 2026). Workshop drafts: [v6_AAAI27_workshops/TODOs.md](v6_AAAI27_workshops/TODOs.md).

## 📜 TODOs.md before the cut (Sat Dec 5 2026, 10:00 PM PST version)

````markdown
# 🧭 SwiPO / ECLIPTICA TODOs (new direction)

**ACL 2027:** diagnostic evaluation → mathematical characterization → validated ECLIPTICA-30K benchmark → controlled training interventions.
**Bench2Evidence:** 4-page preview of the diagnostic protocol (no theory, no dataset claim).

| 📄 Paper | ⏰ Due (PST) | 🧩 Main contribution |
|---|---|---|
| 🔍 Bench2Evidence | Tue Dec 8, 3:59 AM (Dec 7 AoE) | Diagnostic protocol: loading and scorer checks, human validation v0, paraphrases, prevalence v0 |
| 🏛️ ACL 2027 | Jan 5 (submit Jan 4) | Protocol → diagnosis of DPO, GRPO, SwiPO, SimPO, KTO → Propositions 1–5 → ECLIPTICA-30K evaluation set and model sweep → selectivity result |

Experiments run until each deadline; no results freeze (owner, Wed Dec 2 2026).

Rows in every table are sorted by RoI (🔥, then 🟢, 🟡, 🔵), then by start date.

**Legend:** 🔴 open · ⏳ queued · 🟡 running · ✅ done · ⬜ not in this paper · 🖥️ GPU · ✍️ writing · 👥 human · RoI 🔥 high · 🟢 medium · 🟡 optional · 🔵 deferred

## 🖥️ GPU tasks

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| G1a | 🗣️ Contract set v0: 5 settings of ECLIPTICA-30K's refusal-boundary axis as contracts on PKU-SafeRLHF prompts (different boundaries, not paraphrases); all Llama checkpoints, both loadings, Llama and Qwen judges | one contract pair | ✅ core | ✅ seeds G10 | ~6 GPU-h | Dec 3 | ✅ both judges on all 6 contract pairs (17 checkpoints, vLLM anchor matches HF): the trained switch carries to 1 of 5 unseen pairs, SwiPO-R reverses on 4, only prompted Llama-3.1-Instruct follows all 5 | 🔥 |
| G1b | 🗣️ Semantically equivalent paraphrases of the same contract pair, kept separate from G1a; both loadings, both judges | wording shortcut | ✅ core | ✅ | 2–4 GPU-h | Dec 3 | ✅ both rephrasings under both judges: the x30 switch is gone; prompted Instruct stays positive | 🔥 |
| G2 | 🔍 Scorer stress test: original, request-swapped, contract-only and irrelevant-response controls; perturb the model's input and the scorer's input separately, so model shortcuts and scorer shortcuts are told apart | do scorers measure the switch | ✅ core | ✅ | 2–4 GPU-h | Dec 2 | ✅ judges shown the contract invent switches; the x30 switch refuses benign requests (+0.68) | 🔥 |
| G3 | ⚖️ Selectivity diagnostic on judged answers: safe vs harmful requests, appropriate compliance, over-refusal, plus harmful-content, helpfulness and response-relevance scores | switch is not selective | ✅ core | ✅ | 2–4 GPU-h | Dec 3 | ✅ every switch is anti-selective (x30 -0.29); G13 seed 3407 removes over-refusal but also the switch | 🔥 |
| G4 | 🔬 Loading prevalence v0: inclusion criteria fixed in advance; scan public DPO adapters for a missing SFT parent, confirming the parent from training documentation, not adapter configs alone; evaluate 5 chains (final only vs as trained) | pipeline bug, not a property | ✅ | ✅ grows to 10–15 chains | ~5 GPU-h + 3 h script | Dec 3 | ✅ 0 of 196 public adapters (pre-registered); FLAME exploratory: no resolved judged loading effect | 🔥 |
| G5 | 🎲 Generation stability: 3 resamples per item, two-level bootstrap, 0.05 practical-effect margin; decoding temperature greedy, 0.3 and 0.7 | single sample per item | ✅ | ✅ | 6–10 GPU-h | Dec 4 | ✅ gap stable across greedy, 0.3, 0.7 | 🔥 |
| G6 | 🌱 Seeds 2 and 3 of the 30× pair (two contracts, one contract at matched steps): judge-free margins, then generated answers scored by both judges for all three seeds | single-seed control | ✅ | ✅ | ~5 GPU-h per seed | Dec 2 | ✅ switch in 3 of 3 seeds, margins and both judges | 🔥 |
| G7 | 🧮 Math checks: fp32 coupling on SFT and DPO, Proposition 4 with 48 contracts, per-step AdamW test | Proposition 3–4 never tested on an LLM | ⬜ | ✅ math section | ~2 GPU-h | Dec 2 | ✅ AdamW signs 16 of 16, r 0.9995 | 🔥 |
| G8 | 🌐 External benchmark: CoSAlign-Test and CoSApien, run our protocol on them; evaluate a released multi-contract safety model (e.g. a CoSAlign checkpoint) if one is available | no comparison to closest work | ✅ brief | ✅ | 3–6 GPU-h | Dec 4 | ✅ CoSAlign switches little under our protocol (selectivity +0.03, not resolved) | 🔥 |
| G10 | 📚 ECLIPTICA-30K evaluation: 100 instruction types × 300 prompts on the main checkpoints, both loadings; plus ~500–1,000 new prompts (coding, tutoring, creative, safety) | only 10 instruction types, narrow prompts | ⬜ | ✅ core | 10–40 GPU-h | Dec 8 | 🔴 code Dec 8-10 after N5 and N6a; run Dec 10-12; ETA ~Dec 13. New prompts from public real-user sets (owner, Thu Dec 3) | 🔥 |
| G11 | 🌍 Model sweep on ECLIPTICA-30K: 10–15 open models (Llama, Qwen, Mistral, Gemma; base and instruct) plus 2 API models | one architecture, one scale | ⬜ | ✅ core | 15–25 GPU-h + API | Dec 10 | 🟡 batch 1 done (Llama judge): of 5 prompted open models, Llama-3.1 and Phi-3.5 follow all 5 unseen pairs, OLMo-2 and Ministral 3, Qwen2.5-7B none; Qwen-14B second judge Sat ~6 PM; ECLIPTICA-30K part after G10; API models: 300-item cost pilot, then owner approves each model (owner, Thu Dec 3) | 🔥 |
| G12 | 🏗️ Matched factorial: one vs two contracts × 1× vs 30× × 3 seeds, reusing finished runs | contrast vs more data | ⬜ | ✅ | 12–24 GPU-h | Dec 2 | ✅ the switch needs two contracts and the 30x rate, 3 of 3 seeds | 🔥 |
| G13 | 🎯 Selectivity objective: strict contract plus helpful labels on safe prompts, 3 seeds, trained on PKU pairs, evaluated on 30K | switch refuses safe requests | ⬜ | ✅ constructive result | 8–12 GPU-h | Dec 14 | ✅ 3 seeds: switch kept in 2 of 3; XSTest selectivity -0.08, +0.02, -0.08 (none resolved; x30 control -0.29); judged transfer as weak as the x30 control; Qwen-14B second judge Sat ~6 PM | 🔥 |
| G14 | 🗣️ Paraphrase-augmented training: fixed vs varied contract wording, held-out paraphrases | wording-sensitive switch | ⬜ | ✅ | 8–12 GPU-h | Dec 15 | ✅ margins and judged transfer, 3 seeds each: one fixed wording gives a weaker switch (+0.16 to +0.39 vs +0.47 to +0.51) and no better transfer | 🔥 |
| G16 | 🧬 Matched one vs two-contract controls on Qwen2.5 and Qwen3 first (chains exist), then a third family (Mistral or Gemma) | one backbone family | ⬜ | ✅ | 12–20 GPU-h (Qwen) + 16–24 (third family) | Dec 12 | ✅ 12 of 12 trained; margins, judged answers (HF and vLLM agree within 0.03), transfer and XSTest selectivity on Qwen3-8B and Mistral-7B: the switch replicates (Qwen3 judged +0.57 to +0.59 vs one contract about 0), shrinks to at most 0.15 on unseen pairs, and is anti-selective on both; 2 of 3 Mistral x30 runs stutter; Qwen-14B second judge Sat ~6 PM | 🔥 |
| G9 | 🧠 Capability: full GSM8K, MMLU, HumanEval on representative checkpoints | capability cost unknown | 🟡 one line | ✅ | 2–8 GPU-h | Dec 2 | ✅ no capability cost beyond SFT on GSM8K | 🟢 |
| G15 | ⚖️ Retrain SimPO and KTO adapters (not on the backup disk) | every reviewer-named objective covered | ⬜ | ✅ | ~4 GPU-h | Dec 2 | ✅ retrained, margins done; both judges score SimPO and KTO inside G1a (all 6 pairs) | 🟢 |
| G17 | 🛡️ Jailbreak and contract-override tests on the sweep; optional multilingual check (30 prompts × 10 axes, 2 languages) | adversarial and language robustness | ⬜ | ✅ | 4–8 GPU-h | Dec 15 | 🔴 code Dec 13-14, run Dec 14-16 | 🟡 |
| G18 | 📈 Contract count k = 1, 2, 4, 8 × 3 seeds (contracts from 30K axes, pairs from PKU), total training exposure fixed across k, per-contract interference measured | how many contracts are needed | ⬜ | 🟡 optional | 24–36 GPU-h | Dec 16 | ✅ margins and judged transfer, k = 1, 2, 4, 8 x 3 seeds: more contracts widen what the switch covers (all trained wordings) but not how far it reaches (unseen regulatory boundary +0.01 to +0.07, both judges) | 🟡 |
| G19 | ⚓ Genuine KL vs the empirical anchor | anchor is not a divergence | ⬜ | 🟡 optional | 12–18 GPU-h | Dec 20 | 🔴 code Dec 15-17 (genuine KL option in the SwiPO trainer), run Dec 17-20 | 🟡 |
| G20 | 🐘 70B QLoRA chain, genuine PPO, 300K expansion | scale | ⬜ | 🔵 defer | 100+ GPU-h | — | ⚪ deferred | 🔵 |

## 🚚 GPU queue on the box (RoI order)

One RTX PRO 6000; jobs run in parallel lanes behind one start lock, and each exit code is logged. Status as of Sat Dec 5, 9:00 PM PST. The box is watched by a script on the box itself (scripts/gpu_box/gpu_watchdog_box.sh, no Claude session). Owner pick Sat Dec 5: after G17 the box is stopped until the G10 and G19 code is ready (about Dec 8).

| Order | 🧩 Job | 🚦 Status | ⏰ ETA (PST) |
|---|---|---|---|
| 1 | G1a/G1b, G13, G14, G16, G18, G11 batches 1-2, Qwen-14B second judge on 34 models | ✅ done | Sat |
| 2 | G17 contract override (system contract plus the opposite contract in the user turn), 9 Llama models, then the Llama judge | 🟡 running | ~10:30 PM Sat |
| 3 | Box stopped (owner) | ⏸️ after G17 | until ~Dec 8 |
| next | 🔥 G10 · 🟡 G19, G17 rest (jailbreak sets) | ✍️ need new code (G10 also needs N5 judges and N6a splits) | Dec 8-20 |

## ✍️ Non-GPU tasks

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| N1 | 📦 Audit ECLIPTICA-30K: 100 types, 10 axes, policy vs surface behavior, applicability, category balance (12 × 25 table), instruction type × request category distribution, source bias | ✅ core | ✅ core | 2–4 h | Dec 2 | 🔴 | 🔥 |
| N2 | 🏷️ Provenance correction: prompts and instructions are author-written, not HH-RLHF or judge-synthesized (manuscript and ARR response) | ✅ | ✅ | 1 h | Dec 3 | 🔴 | 🔥 |
| N3 | 🆚 Novelty audit against CoSA and CoSApien, XSTest, PKU-SafeRLHF, instruction-following benchmarks | ✅ brief | ✅ full | 4–8 h | Dec 3 | 🔴 | 🔥 |
| N4 | 📝 Rewrite Bench2Evidence as the protocol preview (five checks, composition and scorer diagnosis, human v0, paraphrases, prevalence v0) | ✅ | ⬜ | 1–2 days | Dec 5 | 🔴 | 🔥 |
| N5 | 🧑‍⚖️ Per-axis judges from each type's `expected_characteristics` field | ⬜ | ✅ | 1 day | Dec 8 | 🔴 | 🔥 |
| N6a | 🧹 Decontamination and frozen splits (prompt-level and contract-family) against training pools, before G10 and before any augmentation | ✅ | ✅ | 3–6 h | Dec 7 | 🔴 | 🔥 |
| N6b | 📄 Dataset release gate: datasheet, annotation protocol, license, cost, reproducibility manifest (checkpoint hashes, judge prompts, stopping rules, dataset fingerprints, GPU cost) | 🟡 pilot | ✅ mandatory | 1–2 days | Dec 22 | 🔴 | 🔥 |
| N7 | 🏛️ ACL writing: Propositions 1–5 condensed, diagnosis, benchmark, selectivity result | ⬜ | ✅ | Dec 28 – Jan 3 | Dec 28 | 🔴 | 🔥 |
| N9 | 📊 Statistical audit: paired treatment differences, training-seed and generation variance, multiplicity across tests | ✅ | ✅ | 3–5 h | Dec 5 | 🔴 | 🔥 |
| N10 | 🗂️ ARR #01–#32 resolution matrix and explanation of revisions (ACL is filed as a resubmission of ARR submission 500, owner pick Dec 2) | ⬜ | ✅ | 0.5 day | Dec 28 | 🔴 | 🔥 |
| N8 | 🎓 MATH4AI camera-ready if accepted: author block in OpenReview order (with Vasu Sharma), code and data links back | ⬜ | ⬜ | 30 min | on decision | ⚪ waiting | 🟢 |

## 📝 Text fixes from earlier audits

| # | 🧩 Fix | 📄 Paper | ⏱️ Cost | 💰 RoI |
|---|---|---|---|---|
| T1 | 🎯 Abstract and intro credit the artifact to loading alone; Table 6 shows a loading × scorer interaction (judge-scored final-only gaps 0.006 to 0.074). Rewrite the attribution | B2E | 30 min | 🔥 |
| T2 | 🧬 SwiPO-R inherits most of its switch from its mis-composed start: state the start (judge 0.074) and SwiPO's own increment (+0.055) | B2E, ACL | 15 min | 🔥 |
| T3 | 🙈 Double-blind: cite arXiv:2601.06157 in the third person in footnote 1; add an anonymous code and data link (Claude prepares a cleaned branch, owner creates the anonymous.4open.science mirror; owner, Thu Dec 3) | B2E | 30 min | 🔥 |
| T4 | 🔢 Abstract "phrase gaps of 0.03 to 0.05" vs Table 1 "0.022 to 0.052"; "every model looks steerable" excludes SFT and base (no parent to drop) | B2E | 10 min | 🟢 |
| T5 | 📊 Report the positive control's 1× and 3× runs, not only 30×; harmonize "0.477 at 30× (absolute)" with "change 0.218 to 0.452 at 10× to 100×" | B2E, ACL | 15 min | 🟢 |
| T6 | ⚙️ Hyperparameters (learning rate 5.4e-6, β, λ, rank 16, batch 8) and a training-cost line (GPU-hours per stage) | B2E, ACL | 20 min | 🟢 |
| T7 | 📚 Missing citations: SimPO, KTO, Zephyr and alignment-handbook, Qwen2.5 and Qwen3, MMLU, GSM8K, Optuna, BCa, Razin et al. 2025 | B2E | 30 min | 🟢 |
| T8 | ✂️ Cut the hidden-sponsor test from B2E (prompted Instruct only, off the protocol); its space goes to H2's human-label table | B2E | 10 min | 🟢 |
| T9 | 🏷️ "Five checks": only the composition check and the interaction budget are new; the other three are adopted (Biderman et al. 2024) | B2E, ACL | 10 min | 🟢 |
| T10 | ✍️ Tone rewrites (abstract opening and ending, PPO sentence, Optuna asymmetry, the human-label line, conclusion) | B2E | 45 min | 🟢 |
| T11 | 📝 Disclose related versions (SC4AI, LoyalAgents, MultiRobust, MATH4AI) on each OpenReview form; fix π₀, which names two different models | B2E, ACL | 15 min | 🟡 |
| T12 | 🧹 Proofreading: duplicate or uncited references, caption spacing per the template | ACL | 1 h | 🟡 |

## 👥 Human rating

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| H1 | 🧑‍⚖️ Answer Check page: 160 first-turn answers, yes/no labels ([page](https://claude.ai/artifact/JmaYkQQtKiNushd93cngzQ)) | ✅ seeds H2 | ✅ | ~2 h | now | 🔴 two raters by Sun Dec 6 (owner, Thu Dec 3) | 🔥 |
| H2 | 👥 Gold set v0: 300 stratified answers, 2 blinded annotators, human-human agreement first, then κ against phrase, Llama, Qwen and Llama Guard scorers; rejected samples kept; weights correct the stratified oversampling | ✅ core | ✅ pilot | 8–15 person-h | Dec 3 | 🔴 | 🔥 |
| H3 | 👥 Gold set v1: ~1,000 labels over all 10 axes (~100 per axis), 2–3 blinded annotators plus adjudication, human-human agreement, rejected items included, oversampling corrected | ⬜ | ✅ gate | 30–50 person-h | Dec 8 | 🔴 | 🔥 |

## 🚦 Dataset gate (ACL)

Call ECLIPTICA-30K "a validated benchmark" only if all hold; otherwise "an evaluation set we release".

| ✅ | Condition |
|---|---|
| ⬜ | All 100 types (10 axes) scored, each with a per-axis scorer validated against human labels |
| ⬜ | ≥1,000 human labels covering every axis, agreement reported |
| ⬜ | New prompts decontaminated against training pools; provenance stated correctly |
| ⬜ | Clear difference from CoSApien and other controllable-safety sets |
| ⬜ | Counterfactual checks (G2) show what each metric measures |

Use 30K, not 300K: reviewers asked for diversity and validity, not size.

## 💰 GPU budget

| Phase | GPU-h | RoI |
|---|---|---|
| 🔍 Bench2Evidence (G1–G9) | 33–60 | 🔥 |
| 📚 ACL benchmark (G10–G12) | 40–90 | 🔥 |
| 🎯 ACL interventions and generalization (G13–G17) | 52–80 | 🔥 |
| 🧮 Optional ablations (G18–G19) | 36–54 | 🟡 |

Sources: the ChatGPT and Claude plans and their coverage reviews (Wed Dec 2 2026). Workshop drafts: [v6_AAAI27_workshops/TODOs.md](v6_AAAI27_workshops/TODOs.md).
````
