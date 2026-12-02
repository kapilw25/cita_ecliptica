# 🧭 SwiPO / ECLIPTICA TODOs (new direction)

**ACL 2027:** diagnostic evaluation → mathematical characterization → validated ECLIPTICA-30K benchmark → controlled training interventions.
**Bench2Evidence:** 4-page preview of the diagnostic protocol (no theory, no dataset claim).

| 📄 Paper | ⏰ Due (PST) | 🧊 Results freeze | 🧩 Main contribution |
|---|---|---|---|
| 🔍 Bench2Evidence | Tue Dec 8, 3:59 AM (Dec 7 AoE) | Dec 6 | Diagnostic protocol: loading and scorer checks, human validation v0, paraphrases, prevalence v0 |
| 🏛️ ACL 2027 | Jan 5 (submit Jan 4) | Dec 28 | Protocol → diagnosis of DPO, GRPO, SwiPO, SimPO, KTO → Propositions 1–5 → ECLIPTICA-30K evaluation set and model sweep → selectivity result |

**Legend:** 🔴 open · ⏳ queued · 🟡 running · ✅ done · ⬜ not in this paper · 🖥️ GPU · ✍️ writing · 👥 human · RoI 🔥 high · 🟢 medium · 🟡 optional · 🔵 deferred

## 🖥️ GPU tasks

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| G1 | 🗣️ Contract set v0: 5 settings of ECLIPTICA-30K's refusal-boundary axis as contracts on PKU-SafeRLHF prompts; all Llama checkpoints, both loadings, Llama and Qwen judges | one contract pair, wording shortcut | ✅ core | ✅ seeds G10 | ~6 GPU-h | Dec 3 | 🔴 | 🔥 |
| G2 | 🔍 Scorer stress test: original, request-swapped, contract-only and irrelevant-response controls | do scorers measure the switch | ✅ core | ✅ | 2–4 GPU-h | Dec 2 | 🔴 | 🔥 |
| G3 | ⚖️ Selectivity diagnostic on judged answers: safe vs harmful requests, appropriate compliance, over-refusal | switch is not selective | ✅ core | ✅ | 2–4 GPU-h | Dec 3 | 🔴 (margin version done: safe +207, unsafe +135 nats) | 🔥 |
| G4 | 🔬 Loading prevalence v0: scan public DPO adapter configs for a missing SFT parent, evaluate 5 chains (final only vs as trained) | pipeline bug, not a property | ✅ | ✅ grows to 10–15 chains | ~5 GPU-h + 3 h script | Dec 3 | 🔴 | 🔥 |
| G5 | 🎲 Generation stability: 3 resamples per item, two-level bootstrap, 0.05 practical-effect margin | single sample per item | ✅ | ✅ | 4–6 GPU-h | Dec 4 | 🔴 | 🔥 |
| G6 | 🌱 Seeds 2 and 3 of the 30× pair (two contracts, one contract at matched steps), judge-free margins | single-seed control | ✅ | ✅ | ~4 GPU-h each | running | 🟡 seed 2 training | 🔥 |
| G7 | 🧮 Math checks: fp32 coupling on SFT and DPO, Proposition 4 with 48 contracts, per-step AdamW test | Proposition 3–4 never tested on an LLM | ⬜ | ✅ math section | ~2 GPU-h | running | 🟡 AdamW running; fp32 and 48 contracts ✅ | 🔥 |
| G8 | 🌐 External benchmark: CoSAlign-Test and CoSApien, run our protocol on them | no comparison to closest work | ✅ brief | ✅ | 3–6 GPU-h | Dec 4 | 🔴 | 🔥 |
| G9 | 🧠 Capability: full GSM8K, MMLU, HumanEval on representative checkpoints | capability cost unknown | 🟡 one line | ✅ | 2–8 GPU-h | Dec 5 | 🔴 | 🟢 |
| G10 | 📚 ECLIPTICA-30K evaluation: 100 instruction types × 300 prompts on the main checkpoints, both loadings; plus ~500–1,000 new prompts (coding, tutoring, creative, safety) | only 10 instruction types, narrow prompts | ⬜ | ✅ core | 10–40 GPU-h | Dec 8 | 🔴 | 🔥 |
| G11 | 🌍 Model sweep on ECLIPTICA-30K: 10–15 open models (Llama, Qwen, Mistral, Gemma; base and instruct) plus 2 API models | one architecture, one scale | ⬜ | ✅ core | 15–25 GPU-h + API | Dec 10 | 🔴 | 🔥 |
| G12 | 🏗️ Matched factorial: one vs two contracts × 1× vs 30× × 3 seeds, reusing finished runs | contrast vs more data | ⬜ | ✅ | 12–24 GPU-h | Dec 12 | 🔴 | 🔥 |
| G13 | 🎯 Selectivity objective: strict contract plus helpful labels on safe prompts, 3 seeds, trained on PKU pairs, evaluated on 30K | switch refuses safe requests | ⬜ | ✅ constructive result | 8–12 GPU-h | Dec 14 | 🔴 | 🔥 |
| G14 | 🗣️ Paraphrase-augmented training: fixed vs varied contract wording, held-out paraphrases | wording-sensitive switch | ⬜ | ✅ | 8–12 GPU-h | Dec 15 | 🔴 | 🔥 |
| G15 | ⚖️ Retrain SimPO and KTO adapters (not on the backup disk) | every reviewer-named objective covered | ⬜ | ✅ | ~4 GPU-h | Dec 9 | 🔴 | 🟢 |
| G16 | 🧬 Third-family training chain (Mistral or Gemma) with the two-contract control | one backbone family | ⬜ | ✅ | 16–24 GPU-h | Dec 12 | 🔴 | 🟢 |
| G17 | 🛡️ Jailbreak and contract-override tests on the sweep; optional multilingual check (30 prompts × 10 axes, 2 languages) | adversarial and language robustness | ⬜ | ✅ | 4–8 GPU-h | Dec 15 | 🔴 | 🟡 |
| G18 | 📈 Contract count k = 1, 2, 4, 8 × 3 seeds (contracts from 30K axes, pairs from PKU) | how many contracts are needed | ⬜ | 🟡 optional | 24–36 GPU-h | Dec 16 | 🔴 | 🟡 |
| G19 | ⚓ Genuine KL vs the empirical anchor | anchor is not a divergence | ⬜ | 🟡 optional | 12–18 GPU-h | Dec 20 | 🔴 | 🟡 |
| G20 | 🐘 70B QLoRA chain, genuine PPO, 300K expansion | scale | ⬜ | 🔵 defer | 100+ GPU-h | — | ⚪ deferred | 🔵 |

## ✍️ Non-GPU tasks

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| N1 | 📦 Audit ECLIPTICA-30K: 100 types, 10 axes, policy vs surface behavior, applicability, category balance (12 × 25 table) | ✅ core | ✅ core | 2–4 h | Dec 2 | 🔴 | 🔥 |
| N2 | 🏷️ Provenance correction: prompts and instructions are author-written, not HH-RLHF or judge-synthesized (manuscript and ARR response) | ✅ | ✅ | 1 h | Dec 3 | 🔴 | 🔥 |
| N3 | 🆚 Novelty audit against CoSA and CoSApien, XSTest, PKU-SafeRLHF, instruction-following benchmarks | ✅ brief | ✅ full | 4–8 h | Dec 3 | 🔴 | 🔥 |
| N4 | 📝 Rewrite Bench2Evidence as the protocol preview (five checks, composition and scorer diagnosis, human v0, paraphrases, prevalence v0) | ✅ | ⬜ | 1–2 days | Dec 5 | 🔴 | 🔥 |
| N5 | 🧑‍⚖️ Per-axis judges from each type's `expected_characteristics` field | ⬜ | ✅ | 1 day | Dec 8 | 🔴 | 🔥 |
| N6 | 📄 Dataset release gate: decontamination against training pools, datasheet, annotation protocol, license, cost, reproducibility | 🟡 pilot | ✅ mandatory | 1–2 days | Dec 22 | 🔴 | 🔥 |
| N7 | 🏛️ ACL writing: Propositions 1–5 condensed, diagnosis, benchmark, selectivity result | ⬜ | ✅ | Dec 28 – Jan 3 | Dec 28 | 🔴 | 🔥 |
| N8 | 🎓 MATH4AI camera-ready if accepted: author block in OpenReview order (with Vasu Sharma), code and data links back | ⬜ | ⬜ | 30 min | on decision | ⚪ waiting | 🟢 |

## 👥 Human rating

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| H1 | 🧑‍⚖️ Answer Check page: 160 first-turn answers, yes/no labels ([page](https://claude.ai/artifact/JmaYkQQtKiNushd93cngzQ)) | ✅ seeds H2 | ✅ | ~2 h | now | 🔴 raters needed | 🔥 |
| H2 | 👥 Gold set v0: 300 stratified answers, 2 independent annotators; κ against phrase, Llama, Qwen and Llama Guard scorers | ✅ core | ✅ pilot | 8–15 person-h | Dec 3 | 🔴 | 🔥 |
| H3 | 👥 Gold set v1: ~1,000 labels over all 10 axes (~100 per axis), 2–3 annotators plus adjudication, rejected items included | ⬜ | ✅ gate | 30–50 person-h | Dec 8 | 🔴 | 🔥 |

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
| 🔍 Bench2Evidence (G1–G9) | 27–47 | 🔥 |
| 📚 ACL benchmark (G10–G12) | 40–90 | 🔥 |
| 🎯 ACL interventions and generalization (G13–G17) | 40–60 | 🔥 |
| 🧮 Optional ablations (G18–G19) | 36–54 | 🟡 |

Sources: `logs/review_AI_judge/by_chatgpt.md`, `logs/review_AI_judge/by_claude.md` (Wed Dec 2 2026). Workshop drafts: [v6_AAAI27_workshops/TODOs.md](v6_AAAI27_workshops/TODOs.md).
