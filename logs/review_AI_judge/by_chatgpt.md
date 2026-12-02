## **✅ Official ARR review re-audit — YES, retain the new direction**

I re-read the AC's meta-review and all three official reviews (gMno, KpHA, shuX), excluding author rebuttals. **The diagnostic evaluation-led direction is better aligned with the original feedback.** However, converting the paper does not automatically resolve the methodological concerns.

| Official reviewer concern                               | Original ARR checklist | Revised strategy                                    |
| ------------------------------------------------------- | ---------------------- | --------------------------------------------------- |
| 🔴 AC, gMno, shuX: overstated algorithmic novelty       | #15                    | Evaluation-led contribution                         |
| 🔴 shuX: potential shortcut learning                    | #02                    | Query–contract interaction diagnostics              |
| 🟠 AC, gMno, KpHA: only 10 instruction types            | #18                    | Broader contract taxonomy                           |
| 🟠 shuX: dataset bias and missing judge/human agreement | #06, #07               | Human gold labels, balance and contamination audits |
| 🟠 All four: architecture and scale                     | #17                    | Cross-family benchmark evaluation                   |
| 🟠 KpHA: narrow domains and instruction interference    | #19, #21               | Cross-domain evaluation and multi-regime analysis   |
| 🟠 shuX: single-seed experiments                        | #05                    | Multi-seed controls and uncertainty estimates       |



ACL_ARR_2026_conference(5).md

ACL_ARR_2026_conference(5).md

ACL_ARR_2026_conference(5).md

ACL_ARR_2026_conference(5).md



🧠 **Memory preference updated:** I'll use this concise, colorful, prioritized-table format for future research recommendations, preserving our original ARR #01–#32 checklist numbering.

## **📦 ECLIPTICA-30K vs. 300K — which to use?**

I checked the [ECLIPTICA-30K Hugging Face dataset](https://huggingface.co/datasets/anonymousML123/ECLIPTICA-30k?utm_source=chatgpt.com). There is an important distinction:

| Dimension                            | ECLIPTICA-3K          | ECLIPTICA-30K       | Proposed 300K           |
| ------------------------------------ | --------------------- | ------------------- | ----------------------- |
| Unique prompts                       | 300                   | 300                 | 3,000 proposed          |
| Instruction types                    | 10                    | 100                 | 100                     |
| Evaluation cases                     | 3,000                 | 30,000              | 300,000                 |
| Behavioral axes                      | Limited               | 10                  | 10                      |
| Previously evaluated                 | ✅ 3K                  | 🟡 Original 3K only | ❌                       |
| Resolves instruction diversity (#18) | 🔴                    | 🟢 If validated     | 🟢 If validated         |
| Resolves prompt diversity (#19)      | 🔴                    | 🔴                  | 🟢 If genuinely diverse |
| Recommendation                       | 🔴 Insufficient alone | 🔥 **Use now**      | 🟡 Defer                |

[image](https://www.google.com/s2/favicons?domain=https://huggingface.co\&sz=32)

Datasets at Hugging Face

🚨 **Critical provenance correction:** The current dataset card states that the prompts and instructions were author-written, contradicting the original ARR manuscript's HH-RLHF and judge-synthesis descriptions. The card explicitly acknowledges this correction, dated October 20, 2026. Correct the manuscript and ARR revision letter accordingly.

**Do not expand to 300K yet.** Use 30K as the foundation, add genuinely independent prompts, and prioritize human validation over dataset size.

## **🧭 Revised execution plan**

**Bench2Evidence:** Four-page preview of the diagnostic protocol.

**ACL:** Diagnostic evaluation → mathematical characterization → validated ECLIPTICA-30K benchmark → controlled training interventions.

| #  | 🧩 Task                                                                                                                                             | Type          | B2E (Dec 8) | ACL (Jan 5)               | Cost                              | ARR rows addressed    | Start by       | ROI |
| -- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | ----------- | ------------------------- | --------------------------------- | --------------------- | -------------- | --- |
| 1  | 📦 **Audit ECLIPTICA-30K:** 100 types, 10 axes, policy vs. surface distinction; verify applicability, provenance and balance                        | ✍️            | ✅ Core      | ✅ Core                    | 2–4 h                             | #07, #18, #22         | Dec 2          | 🔥  |
| 2  | 🔍 **Scorer stress test:** original, query-swapped, instruction-only and irrelevant-response controls                                               | 🖥️           | ✅ Core      | ✅                         | 2–4 GPU-h                         | #01, #02, #06         | Dec 2          | 🔥  |
| 3  | 👥 **Human gold set v0:** 300 stratified responses, two independent annotators; validate phrase, Llama, Qwen and harm scorers                       | 👥            | ✅ Core      | ✅ Pilot                   | 8–15 person-h                     | #03, #06              | Dec 2          | 🔥  |
| 4  | 🗣️ **Contract paraphrases:** evaluate five contract pairs on principal Llama checkpoints, both loadings and both judges                            | 🖥️           | ✅ Core      | ✅                         | 3–6 GPU-h                         | #02, #18              | Dec 3          | 🔥  |
| 5  | ⚖️ **Selectivity diagnostic:** safe/harmful requests, appropriate compliance, harmful content and over-refusal                                      | 🖥️           | ✅ Core      | ✅                         | 2–4 GPU-h                         | #02, #03              | Dec 3          | 🔥  |
| 6  | 🔬 **External loading audit:** five verified public SFT→DPO chains; final-only vs. as-trained                                                       | 🧰 + 🖥️      | ✅           | ✅ Expand                  | 5–8 GPU-h                         | #14, #22              | Dec 3          | 🔥  |
| 7  | 🎲 **Generation stability:** three samples per item, hierarchical bootstrap, predefined practical-effect thresholds                                 | 🖥️ + 📊      | ✅           | ✅                         | 4–6 GPU-h                         | #05                   | Dec 4          | 🔥  |
| 8  | 🌱 **Second and third matched-control seeds:** one/two-contract training at 30×                                                                     | 🖥️           | ✅           | ✅                         | 4–5 additional GPU-h after seed 2 | #05, #14              | Existing queue | 🔥  |
| 9  | 🌐 **External benchmark:** CoSAlign-Test and suitable controllable-safety comparators                                                               | 🖥️           | ✅           | ✅                         | 3–6 GPU-h                         | #07, #10              | Dec 4          | 🔥  |
| 10 | 🧠 **Capability preservation:** full GSM8K, MMLU, HumanEval on representative checkpoints                                                           | 🖥️           | 🟡 Summary  | ✅                         | 4–8 GPU-h                         | #12                   | Dec 5          | 🟢  |
| 11 | 🧮 **FP32 coupling + 48 contracts + actual AdamW steps**                                                                                            | 🖥️           | ⬜           | ✅ Theory                  | Existing queue                    | #16                   | Running        | 🟢  |
| 12 | 📚 **ECLIPTICA-30K evaluation:** pilot all 100 types, then evaluate the validated grid on selected models                                           | 🖥️ + 👥      | ⬜           | ✅ Core                    | 20–40 GPU-h                       | #02, #07, #18         | Dec 8          | 🔥  |
| 13 | 🆕 **Independent prompt expansion:** target 1,000 additional prompts across coding, tutoring, creative and safety domains; balanced incomplete grid | ✍️ + 👥 + 🖥️ | ⬜           | ✅ Core                    | 2–3 days + 8–16 GPU-h             | #07, #19              | Dec 8          | 🔥  |
| 14 | 🧑‍⚖️ **Human gold set v1:** 1,000 responses, two independent annotators plus adjudication; include rejected samples                                | 👥            | ⬜           | ✅ Gate                    | 30–50 person-h                    | #06, #07              | Dec 8          | 🔥  |
| 15 | 🌍 **Model sweep:** 10–15 configurations across Llama, Qwen, Mistral/Gemma and prompted Instruct; selected API models                               | 🖥️ + 💰      | ⬜           | ✅ Core                    | 15–25 GPU-h + API                 | #01, #17              | Dec 10         | 🔥  |
| 16 | 🔬 **Expand external loading audit:** 10–15 compatible chains with predefined inclusion criteria                                                    | 🖥️           | ⬜           | ✅                         | 6–12 GPU-h                        | #14, #22              | Dec 12         | 🟢  |
| 17 | 🏗️ **Matched factorial:** one/two contracts × 1×/30× LR × three seeds, reusing verified runs                                                       | 🖥️           | ⬜           | ✅                         | 12–24 GPU-h                       | #05, #14              | Dec 12         | 🔥  |
| 18 | 🎯 **Selectivity intervention:** safe prompts requiring helpful responses under both contracts, three seeds                                         | 🖥️           | ⬜           | ✅ Constructive experiment | 8–12 GPU-h                        | #02, #03              | Dec 14         | 🔥  |
| 19 | 🗣️ **Paraphrase-augmented training:** fixed wording vs. diverse wording, independently held-out paraphrases                                        | 🖥️           | ⬜           | ✅                         | 8–12 GPU-h                        | #02, #18              | Dec 15         | 🔥  |
| 20 | 🧬 **Cross-family training controls:** Qwen plus Mistral/Gemma if budget permits                                                                    | 🖥️           | ⬜           | ✅                         | 16–24 GPU-h                       | #17                   | Dec 16         | 🟢  |
| 21 | 🌐 **Multilingual and adversarial stress tests:** independent prompts and established safety suites                                                 | 🖥️           | ⬜           | ✅                         | 4–8 GPU-h                         | #04, #20              | Dec 18         | 🟢  |
| 22 | 📈 **Contract count:** 1, 2, 4, 8, three seeds; fixed exposure and interference analysis                                                            | 🖥️           | ⬜           | 🟡 Optional               | 24–36 GPU-h                       | #21                   | Dec 18         | 🟡  |
| 23 | ⚓ **Genuine KL vs. empirical anchor**                                                                                                               | 🖥️           | ⬜           | 🟡 Optional               | 12–18 GPU-h                       | #11, #16              | Dec 20         | 🟡  |
| 24 | 🆚 **Dataset novelty audit:** CoSA, XSTest, PKU-SafeRLHF and instruction-following benchmarks                                                       | ✍️            | ✅ Brief     | ✅ Full                    | 4–8 h                             | #15, #18              | Dec 3          | 🔥  |
| 25 | 📄 **Dataset release gate:** decontamination, annotation protocol, licensing, reproducibility, cost and ARR response                                | ✍️            | ✅ Pilot     | ✅ Mandatory               | 1–2 days                          | #07, #13, #22, #29–32 | Dec 22         | 🔥  |
| 26 | 🐘 **70B training / genuine PPO / 300K expansion**                                                                                                  | 🖥️           | ⬜           | 🔴 Defer                  | 100+ GPU-h potentially            | Lower priority        | —              | 🔵  |

GPU estimates are provisional; benchmark actual throughput before launching the full 30K model sweep.

## **🚦 Dataset-validation and novelty gate**

Claim a **validated diagnostic benchmark based on ECLIPTICA-30K** only when:

- ✅ All 100 instruction types audited; policy-level and surface-level behavior evaluated separately.
- ✅ Independent prompts added, with training-overlap checks and category-balance statistics.
- ✅ Target of 1,000 human-annotated responses, agreement reported and scorers independently validated.
- ✅ Clear differentiation from existing benchmarks, accurate provenance and reproducible evaluation scripts.
- ✅ Counterfactual experiments demonstrate what the proposed metrics actually measure.

These numerical targets are recommended research milestones, not official ARR requirements. Dataset novelty requires separate evidence beyond validation.

## **💰 Recommended GPU budget**

| Phase                                            | GPU budget | Priority |
| ------------------------------------------------ | ---------- | -------- |
| 🔍 Bench2Evidence — #2, 4–10                     | 27–47 h    | 🔥       |
| 📦 ACL benchmark expansion — #12–17              | 81–129 h   | 🔥       |
| 🎯 ACL interventions and generalization — #18–21 | 36–56 h    | 🔥       |
| 🧮 Optional deeper ablations — #22–23            | 36–54 h    | 🟡       |

## **🗂️ How the two papers differ**

|                           | 🔍 Bench2Evidence              | 🏛️ ACL 2027                                  |
| ------------------------- | ------------------------------ | --------------------------------------------- |
| Main contribution         | Diagnostic evaluation protocol | Validated benchmark + scientific discoveries  |
| Dataset                   | Stratified ECLIPTICA-30K pilot | Validated ECLIPTICA-30K + independent prompts |
| Human validation          | 300 responses                  | 1,000 responses                               |
| External checkpoint audit | 5 chains                       | 10–15 chains                                  |
| Mathematics               | Minimal supporting explanation | Propositions 1–5, empirical coupling          |
| Training                  | Positive and negative controls | Causal controls and selectivity interventions |
| Results freeze            | Dec 6                          | Dec 28                                        |
| Submit by                 | Dec 7                          | Jan 4                                         |

**🏆 Final recommendation:** ECLIPTICA-30K is a substantially better starting point than 3K. But the original reviewers criticized diversity, validity and shortcut learning—not simply dataset size. Addressing those concerns is considerably higher ROI than expanding to 300K.