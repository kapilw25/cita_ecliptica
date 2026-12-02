🧭 **Plan:** Bench2Evidence becomes the 4-page preview of the **diagnostic protocol**. ACL becomes the full paper: **diagnosis → mathematical characterization → validated evaluation set (built on ECLIPTICA-30k)**. Until the gate below is passed, call it "an evaluation set", never "a new dataset". *(🔄 marks a changed row, 🆕 a new row.)*

| # | Task | Type | B2E (Dec 7) | ACL (Jan 5) | Cost | Closes ARR row | Start by | ROI |
|---|---|---|---|---|---|---|---|---|
| 1 🔄 | 🗣️ Contract set v0: take **ECLIPTICA-30k's refusal-boundary axis (10 settings)** as contracts on the **PKU-SafeRLHF prompts** (policy prompts rarely trigger refusals); evaluate 5 settings on all Llama checkpoints, both loadings, Llama plus Qwen judges | 🖥️ | ✅ core | ✅ seed of #8 | ~6 GPU-h (no writing needed) | #20, #1 | Dec 3 | 🔥 |
| 2 | 🧑‍⚖️ Human gold set v0: 300 stratified first-turn answers, 2 annotators, κ against phrase, Llama, Qwen and Llama Guard | 👥 | ✅ core | ✅ seed of #9 | ~8 h human | #9 | Dec 3 | 🔥 |
| 3 | 🔍 Prevalence audit v0: script-scan public DPO adapter configs for a missing SFT parent, then evaluate 5 chains | 🧰 + 🖥️ | ✅ | ✅ grows into #10 | 3 h script, ~5 GPU-h | #1 | Dec 4 | 🔥 |
| 4 | 🎲 3 resamples per item for the main models, two-level bootstrap, upper bounds against a 0.05 margin | 🖥️ + 📊 | ✅ | ✅ | ~5 GPU-h | #8 | Dec 4 | 🟢 |
| 5 | 🌱 Seeds 2 and 3 of the 30× pair (queued), judge-free margins | 🖥️ | ✅ | ✅ | ~4 GPU-h | #8 | running | 🔥 |
| 6 | 🧠 Full GSM8K plus HumanEval on all checkpoints | 🖥️ | ✅ (1 line) | ✅ | ~2 GPU-h | #6 | Dec 5 | 🟢 |
| 7 | 🧮 fp32 SFT/DPO + Prop. 4 with 48 contracts + per-step AdamW (running) | 🖥️ | ⬜ (no room) | ✅ math section | ~2 GPU-h | #17, #16 | running | 🔥 |
| 8 🔄 | 📚 **ECLIPTICA-30k evaluation:** all 100 instruction types (10 axes × 10 settings) × 300 prompts on the main checkpoints, both loadings; **plus about 500 new prompts in creative writing, coding and tutoring** on 3 axes; correct the provenance statement (author-written, not HH-RLHF); report the 12 × 25 category-balance table | 🖥️ + ✍️ | ⬜ | ✅ | ~10 GPU-h + 1 day writing | #20, #22, #21 | Dec 8 | 🔥 |
| 9 🔄 | 👥 Human gold set to about 1,000 labels **covering all 10 axes (~100 per axis)**, 3 annotators, inter-annotator agreement including rejected items; build each axis's judge from the `expected_characteristics` field and validate it against these labels | 👥 + 🖥️ | ⬜ | ✅ gate | ~3 days human + ~3 GPU-h | #9 | Dec 8 | 🔥 |
| 10 🔄 | 🌍 Model sweep **on ECLIPTICA-30k**: 10 to 15 open models (Llama, Qwen, Mistral, Gemma; base and instruct) plus 2 API models under the protocol (~1 GPU-h per 8B model including judging) | 🖥️ + 💰 | ⬜ | ✅ benchmark | ~15 to 20 GPU-h + API | #19 | Dec 10 | 🔥 |
| 11 | 🏗️ Third-family training chain (Mistral or Gemma) including the two-contract control | 🖥️ | ⬜ | ✅ | ~16 GPU-h | #19 | Dec 12 | 🟢 |
| 12 🔄 | 🎯 Selectivity objective (strict contract plus helpful labels on safe prompts), 3 seeds; **trained on PKU pairs, since 30k has no preference pairs**, evaluated on 30k | 🖥️ | ⬜ | ✅ constructive result | ~10 GPU-h | #3, #5 | Dec 14 | 🔥 |
| 13 🔄 | 📈 Contract count k = 1, 2, 4, 8, 3 seeds; **contracts drawn from 30k axes, training pairs from PKU** | 🖥️ | ⬜ | ✅ math + interference | ~35 GPU-h | #4, #20 | Dec 16 | 🟡 |
| 14 | 🆚 Position against CoSA's human-curated evaluation (CoSApien): overlap, differences, and running our protocol on it if it's released | ✍️ + 🖥️ | ⬜ | ✅ | 1 day + ~4 GPU-h | #13, #16 | Dec 18 | 🟢 |
| 15 | 📄 Dataset gate: decontamination against training pools, datasheet, license, release | ✍️ | ⬜ | ✅ | 1 to 2 days | #10, #22 | Dec 22 | 🟢 |
| 16 | 🐘 70B QLoRA chain (only if multi-GPU time is available) | 🖥️ | ⬜ | 🟡 optional | ~200 GPU-h | #19 | Dec 18 latest | 🟡 |
| 17 🆕 | ⚖️ Retrain SimPO and KTO adapters (missing from the backup disk) so the diagnosis covers all reviewer-named objectives | 🖥️ | ⬜ | ✅ | ~4 GPU-h | #11 | Dec 9 | 🟢 |
| 18 🆕 | 🛡️ Jailbreak and contract-override tests on the model sweep; optional multilingual check (30 prompts × 10 axes, 2 languages) | 🖥️ | ⬜ | ✅ | ~5 GPU-h (+3 multilingual) | #7, #23 | Dec 15 | 🟡 |

**🚦 Dataset-novelty gate (🔄):** claim "a validated dataset" at ACL only if all four hold:
- all 100 types (10 axes) scored with a per-axis scorer validated against human labels
- ≥1,000 human labels covering every axis, with reported agreement
- held-out prompts decontaminated against the training pools, with the provenance stated correctly
- a clear difference from CoSApien

Otherwise, write "an evaluation set we release". Use 30k only, not 300k: more prompts from the same domain answer no review; the ~500 new-domain prompts in #8 do.

**🗂️ How the two papers differ**
- 🔬 **Bench2Evidence (4 pages):** five checks → composition and scorer diagnosis → human validation v0, refusal-axis paraphrases, prevalence v0. No theory, no dataset claim.
- 📐 **ACL (8 pages):** the diagnostic protocol → a diagnosis of the DPO, GRPO, SwiPO, SimPO and KTO chains → the mathematical characterization (why contracts must vary; Props 1 to 5 condensed) → the ECLIPTICA-30k evaluation set and model sweep → the selectivity result.
- 📅 **Freeze dates:** Bench2Evidence results by Dec 6, PDF on Dec 7. ACL experiments done by Dec 28, writing Dec 28 to Jan 3, submit Jan 4.