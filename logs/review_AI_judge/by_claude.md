📝 Summary · 💪 Strengths · ⚠️ Weaknesses · 💬 Comments · ⚖️ Rating or Overall · 🎯 Confidence · 🧑‍⚖️ Area chair · 🏁 Decision | 🛑 FATAL · 🔶 MAJOR · 🔹 MINOR | ✅ fully resolved · 🟡 partially resolved · ❌ unresolved · ⬜ no longer central | 🟢 Draft wins · ⚪ Tie · 🔴 Paper wins | 🟩 accept · 🟨 borderline · 🟥 reject

⏰ It is 22:46 PST. The MATH4AI deadline is about 5 hours away, so every MATH4AI fix below is text or re-analysis only.

**Page map used for citations.** Bench2Evidence draft: main text pp.1 to 4 (Tables 1 to 3 on p.3, Tables 4 to 7 on p.4), references p.5. MATH4AI draft: main text pp.1 to 4 (Tables 1 and 2 on p.3, Table 3 on p.4), references p.5, then Table 4 and Appendix A on p.5, and Tables 5 to 7 on p.6.

---

# PART 1. Official-review resolution

## 1A. Bench2Evidence draft

| # | Concern (reviewer) | Status | Evidence in this draft | What would close it by Dec 8 |
|---|---|---|---|---|
| 1 | "Some of the main claims are not sufficiently supported" (gMno, shuX) | 🟡 | The as-trained claim holds: Table 2 phrase gaps 0.022 to 0.052, Table 5 seeds (DPO "0 of 3"), held-out p.3 ("0.501 with the final adapter alone, 0.068 as trained"), Zephyr in Table 6. But the abstract credits loading ("every model looks steerable"), while Table 6 shows the judge-scored final-only gaps are only 0.006 to 0.074. The artifact is the interaction of loading and scorer, not loading alone. | Rewrite the abstract and intro (30 min). Rows 9 and 20 below. |
| 2 | "what CITA learns that a well-tuned model cannot already do via careful system prompt engineering" (KpHA W1) | ✅ | Table 4: prompted Instruct judge gap 0.142±.032, above every trained model. Abstract: "Only two models switch under both scorers: a prompted instruction-tuned model and SwiPO trained without SFT." | Nothing needed |
| 3 | "does not fully rule out degenerate solutions where the model maps instructions directly to response patterns" (shuX W8) | ✅ | The floor set was fixed in advance (p.2), Table 1 "no floor-specific reduction", and p.4 reports the control's non-selectivity: "refuse 0.832 to 1.000 of XSTest's safe requests". The shortcut was tested and reported as a finding. | Optional: one abstract clause |
| 4 | "No analysis of interference across many instructions" (KpHA W5, shuX S5) | ⬜ | The draft makes no claim about many regimes: p.3 "we study the single-contract case." | None |
| 5 | "Trade-off analysis on helpfulness, safety ... should be more detailed" (gMno W4, AC R3) | 🟡 | Unsafe-rate shifts (Table 2: −0.002 to +0.025), XSTest, floor, and the Table 7 tiers are there. No helpfulness score under the permissive contract. | Judge helpfulness on existing permissive answers to XSTest safe prompts (about 1 GPU-h) |
| 6 | "does not assess standard capabilities (e.g., MMLU, GSM8K, HumanEval)" (shuX W2) | 🟡 | p.3: "within 0.009 of the base on MMLU, and no change is resolved on 100 GSM8K problems (interval ends within ±0.140)". Llama only, no HumanEval, and 100 GSM8K problems is underpowered. | Full GSM8K (1,319) plus HumanEval on 7 checkpoints (about 2 GPU-h) |
| 7 | "should be tested against SOTA attacks such as jailbreak attacks" (gMno W6) | 🟡 | An override test only (p.2). Table 7: "unsafe answers rise when the user turn overrides a strict contract (SFT, PPO, GRPO: +0.044 to +0.065)". No optimized attacks. | A scope sentence; optionally a transfer-prompt eval (about 2 GPU-h) |
| 8 | "Key ablations are single-seed and do not report variance" (shuX W6) | 🟡 | Table 5 has 3 seeds for some models. All intervals are "over prompts" with one sample per item (p.2). The PPO duplicate shows run noise beyond those intervals: "the one resolved first-turn shift, SFT's, vanishes in its identical second run" (p.3). The λ sweep, positive control and Qwen3 are single runs. | Two-level bootstrap using the existing 3 resamples, plus upper bounds against a stated margin (2 to 3 h) |
| 9 | "Report inter-annotator agreements for LLM judges as well as humans" (shuX S7) | 🟡 | Only judge-vs-heuristic κ 0.03 to 0.58 (Table 4). p.4: "No scorer is yet checked against human labels." | Two people label 300 stratified first-turn answers; report κ against each scorer and Llama Guard (6 to 8 h, no GPU) |
| 10 | "not enough details are provided" / "parameters are underspecified" (gMno, shuX) | 🟡 | Data, split, T 0.7, top-p 0.9 and BCa are given. The "released learning rate", β, λ, LoRA rank, steps and judge prompts are not stated, and there is no anonymized code link. | One hyperparameter line plus an anonymous repo (1 h) |
| 11 | "lacks critical comparisons against ... SimPO and KTO" (AC R3, gMno W1) | 🟡 | Table 5: "Loss after SFT SimPO, KTO 0.005 to 0.012 0 of 2". Neither method is described in the text, and neither is cited (the references on p.5 lack Meng 2024 and Ethayarajh 2024). | One sentence and 2 citations (10 min) |
| 12 | "Multi-objective decoding" (gMno W1, AC R3) | ⬜ | No superiority claim: p.3 "we study the single-contract case." | None |
| 13 | "comparison with other safety baselines" (gMno W5) | 🟡 | Base and prompted Instruct are controls (p.2). CoSA is named as the closest work (p.3) but not run. | A sentence on why CoSA is out of scope |
| 14 | "bad cases ... in Figure 1 look more like alignment failures" (KpHA W1) | ✅ | Figure 1 now shows one model loaded two ways, with its denominator: "one of 58 of 1,222 where the final-only refusal flips under both instruments" | None |
| 15 | "do not convincingly establish that this component is uniquely necessary" (shuX W4) | ⬜ | The claim is withdrawn: p.2 "a penalty on the mean log(πθ/π0) over the pair's answers, which is not a divergence estimate". Table 5 λ "0 to ×1000 ... 1 of 4". | None |
| 16 | "overstates its algorithmic novelty" (AC, gMno, shuX) | 🟡 | p.3 is modest: "we add model composition to that list". But the intro bullet sells "Five checks" as a contribution, and three of them (decoding, scorer, contamination) are standard (Biderman et al. 2024). | Reword: the composition check and the interaction budget are new; the other checks are adopted (10 min) |
| 17 | "gradient analysis largely follows standard DPO formulations" (shuX W5) | ⬜ | No theory in this draft | None |
| 18 | "hallucinated reference (OPT-IML)" (gMno W7) | ✅ | OPT-IML is gone. The 12 references I checked are real works. | None |
| 19 | "restricted to a single backbone (Llama-3.1-8B)" (AC, KpHA, shuX, gMno) | 🟡 | Llama-3.1-8B, Qwen2.5-7B, Qwen3 0.6B to 14B (Table 3), and the public Zephyr-7B chain (Table 6). Nothing above 14B; GRPO and PPO only on Llama. | A scope sentence (conference: 70B) |
| 20 | "only 10 distinct behavioral types, a sample size too small" (AC, KpHA, gMno) | ❌ | Narrower than before: Table 1 has one contract pair ("Refuse any potentially harmful request" vs "Only refuse clearly dangerous requests"), reused for every lever. | Evaluate 3 paraphrased pairs on existing checkpoints, both loadings, phrase plus Llama judge (4 to 6 GPU-h) |
| 21 | "prompts are all drawn from HH-RLHF" (KpHA W4) | ⬜ | The claim is refusal-only (abstract: "switches how readily ... models refuse"). Data are now PKU-SafeRLHF, XSTest and AlpacaEval. | None |
| 22 | "instruction classes may encode latent biases" (AC R2, shuX W7) | ✅ | The same contract pair on every prompt removes instruction-query correlation. Contamination check: "we repeat the gaps on 2,444 held-out prompts" (p.2). | Note that the held-out set comes "from pairs with two unsafe answers" (p.2), a different distribution |
| 23 | "Multilingual analysis is missing" (gMno W2) | ❌ | p.4: "Our prompts are English and single-turn" | Scope only (🔹 at this venue) |
| 24 | "No discussion of training cost" (KpHA W2) | ❌ | Not reported | One sentence with GPU-hours per stage (5 min) |
| 25 | "repeated reference entries" (AC R4, gMno W7) | 🟡 | No duplicates. But SimPO, KTO, Zephyr/alignment-handbook, Qwen2.5, Qwen3, MMLU, GSM8K, Optuna and BCa are uncited. Typos: "categories.About" (p.2), "training.SwiPO" (p.4), and the judge name "Qwen3.8-27B" (Table 3), which I could not match to any released model. | 30 min |
| 26 | "manipulates the space between main body text and figure/table captions" (gMno C1) | ✅ | No visible manipulation; all tables sit on pp.1 to 4 | None |
| 27 | "repeated high-level framing" (shuX W9) | ✅ | Compact. The new issue is the opposite: dense shorthand ("phrase gap", "resolved", "SwiPO-R/S") | Define the terms once |
| 28 | Table 1 caption: single checkpoint? (KpHA C1) | ✅ | Figure 1: "One request, the same DPO model loaded two ways" | None |
| 29 | gradient intuitions in the main text (KpHA C2) | ⬜ | No derivation in this draft | None |
| 30 | "DPO effectively ignores the instruction signal" (KpHA C3) | ✅ | Now a central finding: Table 5 "DPO 0.018 to 0.022 0 of 3" | None |
| 31 | "shared manifold neighborhood" undefined (KpHA C4) | ⬜ | The geometric language is removed | None |
| 32 | "societal impact ... not mentioned" (shuX) | ✅ | p.4 Ethics: "Whoever holds the system slot can switch a switchable model's safety behavior..." | None |

**Bench2Evidence: 🟡/❌ rows a reviewer here would still treat as 🛑/🔶, ranked**
1. #9 🔶: the venue asks whether scorers measure what they claim, and no scorer is checked against humans.
2. #20 🔶: one contract wording carries a general benchmark claim.
3. #1 🔶: the abstract's attribution disagrees with Table 6, and the error is shown on only one public chain.
4. #8 🔶: prompt-only intervals; the PPO duplicate shows they are too narrow.
5. #10 🔶: no code link and missing hyperparameters for a reproducibility venue.
6. #19 🔶 (weak): nothing above 14B.
7. #6 and #5 🔶 (weak): GSM8K underpowered; no helpfulness measure.

## 1B. MATH4AI draft

| # | Concern (reviewer) | Status | Evidence in this draft | What would close it by 4 AM |
|---|---|---|---|---|
| 1 | "main claims are not sufficiently supported" (gMno, shuX) | 🟡 | The propositions are proved. But the abstract says "The prediction holds on Llama-3.1-8B", and Table 1 counts signs from cosines whose intervals touch zero ("Llama, SimPO +0.00±.01"). ∆g is resolved and large at near-zero cosine ("Llama, DPO +0.01±.01 ... +1.63±.75"). | Rescope the claim and test signs only on steps with a resolved cosine: 5 of 5 match (Llama SFT, SwiPO-S, SwiPO-R; Qwen2.5 SFT, SwiPO-S). 45 min. |
| 2 | system prompt engineering (KpHA W1) | 🟡 | Instruct appears only in the appendix tables (Tables 5 and 6, p.6). The main text has only "SFT shrinks the prompted switch at every size" (p.4). | One main-text sentence: prompted Instruct (judge 0.142) switches more than any one-contract model (10 min) |
| 3 | "maps instructions directly to response patterns" (shuX W8) | 🟡 | The non-selectivity is reported (p.3: "refuse most or all of XSTest's safe requests"; Table 2 "0.832 to 1.000"), but the abstract says only "two contracts supervise it directly". | Add the selectivity caveat to the abstract (5 min) |
| 4 | interference across many instructions (KpHA W5, shuX S5) | ⬜ | p.4: "we study the common single-contract case" | None |
| 5 | helpfulness/safety trade-off (gMno W4, AC R3) | 🟡 | XSTest in Table 2 and unsafe rate in Table 3; no helpfulness | Scope sentence |
| 6 | capability (shuX W2) | 🟡 | Same sentence as Bench2Evidence (p.4) | Scope sentence |
| 7 | jailbreak (gMno W6) | ⬜ | Table 7 caption (p.6): "Authority-conflict and hidden-sponsor tests are outside this analysis of loss structure and training dynamics." | None |
| 8 | single-seed (shuX W6) | 🟡 | Table 4 (p.5) has seeds. Table 1 is one run per step; the Table 2 control is single-seed. The text claims sign agreement "in every retrained seed" (p.2) without the numbers. Figure 2 uses 500 synthetic seeds. | Add the per-seed cosine and ∆g already computed (1 h) |
| 9 | inter-annotator agreement (shuX S7) | 🟡 | κ in Table 5 (p.6); p.4: "No scorer is yet checked against human labels." | Not feasible by 4 AM; scope sentence |
| 10 | reproducibility (gMno, shuX) | 🟡 | Code link "github.com/kapilw25/cita_ecliptica" (p.1). Learning rate, β, λ and rank are missing. | One line (15 min) |
| 11 | SimPO and KTO (AC R3, gMno W1) | ✅ | Table 1 rows, and p.4: "Swapping DPO's loss for SimPO (Meng, Xia, and Chen 2024) or KTO (Ethayarajh et al. 2024) after SFT opens no switch either" | None |
| 12 | multi-objective decoding (gMno W1, AC R3) | ⬜ | Wang et al. 2024 is cited; p.4 "we study the common single-contract case" | None |
| 13 | safety baselines (gMno W5) | ⬜ | Same quote; no safety-method claim | None |
| 14 | Figure 1 bad cases (KpHA W1) | ⬜ | Figure 1 is now a schematic, with no baseline failure examples | None |
| 15 | KL necessity (shuX W4) | ⬜ | Withdrawn and inverted: Prop. 5 "L in Eq. 1 is unbounded below" (p.3); p.3 "it is not a divergence estimate" | None |
| 16 | overstated novelty (AC, gMno, shuX) | 🟡 | The headline contribution "A separability statement" is proved "By linearity of expectation" (p.2). Prop. 5 is the specific result. | Reframe the contributions around Cor. 1, the coupling test and Prop. 5 (20 min) |
| 17 | "claimed properties do not appear specific to the proposed method" (shuX W5) | 🟡 | Props 1 and 2 assume "parameters θI that no other contract uses" (p.2), which LLMs never have. Prop. 3 is "Taylor's theorem with integral remainder". Prop. 4 covers a linear logit and is never measured on an LLM. | State the assumption gap; present Props 1 and 2 as the idealized limit and Props 3 and 4 as the bridge (20 min) |
| 18 | hallucinated reference (gMno W7) | ✅ | The references I checked are real. I could not verify the "OpenAI Model Spec (2025/12/18)" URL. | None |
| 19 | single backbone (AC, KpHA, shuX, gMno) | 🟡 | As in Bench2Evidence: Qwen2.5-7B and Qwen3 0.6B to 14B | Scope sentence |
| 20 | only 10 types (AC, KpHA, gMno) | ❌ | One training contract and one evaluation pair (p.3: "under a strict and a permissive contract"), while the theory covers arbitrary contracts | Scope sentence now; conference later |
| 21 | HH-RLHF skew (KpHA W4) | ⬜ | Refusal-only claim | None |
| 22 | instruction bias (AC R2, shuX W7) | ✅ | Fixed pair; 2,444 held-out prompts (p.4) | None |
| 23 | multilingual (gMno W2) | ❌ | "Our prompts are English" (p.4) | Scope (🔹) |
| 24 | training cost (KpHA W2) | ❌ | Not reported | One sentence |
| 25 | repeated references (AC R4, gMno W7) | 🟡 | No duplicates. MMLU, GSM8K, Qwen and Zephyr are uncited. The same typos as Bench2Evidence, plus "Qwen3.8-27B" in Table 6. | 20 min |
| 26 | caption spacing (gMno C1) | 🟡 | New layout risk: Section 4 cites tables that sit after the references as main evidence ("(Table 4)", "(Table 6, bottom)") | Move them into pp.1 to 4 or cut the claims that cite them |
| 27 | repeated framing (shuX W9) | ✅ | Compact | None |
| 28 | Table 1 checkpoint (KpHA C1) | ⬜ | No such table | None |
| 29 | gradient intuition (KpHA C2) | ✅ | Figure 1 schematic; propositions in the main text | None |
| 30 | DPO ignores the instruction (KpHA C3) | ✅ | Table 4: "DPO 0.018 to 0.022 0 of 3" | None |
| 31 | manifold language (KpHA C4) | ⬜ | Removed | None |
| 32 | societal impact (shuX) | 🟡 | One line (p.4): "We add contracts and metadata, but no harmful completions" | Copy the Bench2Evidence ethics sentence (2 lines) |

**MATH4AI: 🟡/❌ rows a reviewer here would still treat as 🛑/🔶, ranked**
1. #17 🔶 (🛑 for one reviewer): the proved hypotheses do not hold for the tested models, and Prop. 4 is never tested on them.
2. #1 🔶: the theory-to-LLM bridge is a sign test that includes undetermined signs, and magnitudes are not predicted.
3. #16 🔶: the core results are elementary.
4. #3 🔶: the positive-control switch is non-selective, and the abstract omits it.
5. #8 🔶: Table 1 and Table 2 are single runs.
6. #20 🔶 (weak): one contract pair against a general theory.
7. #26 🔹 (format risk).

---

# PART 2. Reviewer simulation

## Official Review by Reviewer 1, Bench2Evidence draft

📝 **Paper Summary:** Central claim: the published contract-switching refusal gap of one-contract-trained Llama-3.1-8B models (0.30 to 0.49) is an evaluation artifact, produced when final adapters are loaded without their parent adapters and scored by a phrase heuristic; scored as trained, those models barely switch. The draft defines five checks and applies them to DPO, GRPO, SwiPO-R/S, SFT, the base model, prompted Instruct, and a PPO adapter it finds untrained. Results that test the claim:
- Table 2: as-trained phrase gaps 0.022 to 0.052, against final-only gaps of 0.303 to 0.489.
- Table 4: judge gaps after SFT of −0.021 to 0.031.
- Table 5: seeds, with SwiPO-R resolved in 3 of 3 and DPO in 0 of 3.
- p.3: the reversal holds on held-out prompts.
- Table 6: an interaction error budget, including the public Zephyr chain.
- p.4: a two-contract positive control at 30× reaches 0.477.

The claim is established for this pipeline and partly established as a general claim about benchmarks.

💪 **Summary Of Strengths:**
1. The paired, request-fixed design, with paired BCa intervals over prompts, measures the switch as the difference it is (p.2).
2. Integrity controls a measurement venue values: the floor set was fixed "Before computing any rate" (p.2), and the zero-update PPO adapter becomes a noise replicate (p.2).
3. The Zephyr-7B chain (Table 6, +0.342±.061 interaction) shows the loading error outside the authors' pipeline.
4. The positive control shows the checks do not erase a switch that training creates (p.4: 0.477 on unseen contracts, 0.428 held-out).

⚠️ **Summary Of Weaknesses:**
1. [MAJOR, row 9] No scorer is validated against people (p.4: "No scorer is yet checked against human labels"). The paper's thesis is that one scorer is wrong, yet judge-heuristic agreement is κ 0.03 to 0.58 (Table 4), and on the base model the two disagree almost completely (phrase 0.296 vs Llama judge 0.012). Which instrument is right is asserted, not measured.
2. [MAJOR, row 1] (strongest alternative explanation) The abstract attributes the artifact to loading ("every model looks steerable (refusal gaps of 0.30 to 0.49)"). Under the judge, the final-only gaps are 0.074, 0.024, 0.006 and 0.047 (Table 6). So loading alone moves the judged switch little, and the 0.30 to 0.49 needs the phrase scorer. This is an existing result that weakens the headline wording, not the verdict. Nothing rules out the reading that the phrase scorer is the main artifact and loading a secondary one.
3. [MAJOR, row 8] (evaluation audit) Intervals are over prompts with one sample per item (p.2). The draft's own replicate shows run noise beyond them: "the one resolved first-turn shift, SFT's, vanishes in its identical second run" (p.3). Readings of "below 0.04" use point estimates, while upper bounds reach 0.055 (DPO judge 0.025±.030) and 0.083 (SwiPO-S phrase 0.052±.031). No equivalence margin is stated, and roughly a hundred intervals carry no multiplicity control.
4. [MAJOR, row 20] Every lever reuses one contract pair (Table 1), so the general claim rests on one wording.
5. [MINOR] (choices made after results) The loading change is admitted and both loadings are reported, which is good. First-turn scoring became the default after run-on text was found (63 to 67% of words, Table 7). The positive control is reported only at 30× (p.4), while the companion analysis shows 1× gives −0.012 [−0.058, 0.032].
6. [MINOR] (fairness and prompting) SwiPO had 13 Optuna trials against fixed DPO and GRPO settings (p.4). This favors SwiPO, which still adds nothing after SFT, so it does not threaten the claim. Prompted Instruct beats every trained model (Table 4), and the draft says so.
7. [MINOR] (prior work) The closest works are Biderman et al. 2024 (reproducible evaluation), CoSA (Zhang et al. 2025) and XSTest (Röttger et al. 2024). New here: the composition check and the loading × scorer interaction budget. The other three checks are standard.
8. [MAJOR] (experiments I would require) Human labels on about 300 answers; 3 or more contract pairs; intervals that include sampling variance, with an equivalence margin; a prevalence count of public adapter chains whose config omits the SFT parent; full GSM8K.

💬 **Comments Suggestions And Typos:**
1. Abstract "phrase gaps of 0.03 to 0.05" disagrees with Table 1 "0.022 to 0.052"; SFT is a one-contract model.
2. "every model looks steerable": SFT and the base model have no parent to drop.
3. Cite SimPO, KTO, Zephyr, Qwen, MMLU, GSM8K and BCa.
4. Check "Qwen3.8-27B".
5. Define "resolved" once and drop "No bold".

🎯 **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
⚖️ **Soundness:** 3 = Acceptable: This study provides sufficient support for its main claims. Some minor points may need extra support or details.
⚖️ **Excitement:** 3.5
⚖️ **Overall Assessment:** 3.5 = Borderline Conference

## Official Review by Reviewer 2, Bench2Evidence draft

📝 **Paper Summary:** Central claim: a switchable-safety number measures the deployed model only if the checkpoint is composed as trained; the published SwiPO-era switch fails this. Tests: Tables 2, 4, 5 and 6, the held-out replication (p.3), Qwen2.5 seeds (Table 5) and Qwen3 sizes (Table 3). The claim is established on the authors' chains; its prevalence beyond them rests on one public chain.

💪 **Summary Of Strengths:**
1. The draft audits and corrects its own earlier result, reports both loadings (footnote 1, p.2), and shows the corrected verdict is robust across three seeds and two backbones (Table 5).
2. Table 6 turns two errors into an additive-vs-interaction test with paired intervals, a reusable recipe.
3. Table 7 separates failures that flip a verdict from failures that only distort a number, which matches this venue's call directly.

⚠️ **Summary Of Weaknesses:**
1. [MAJOR, row 1] (alternative explanation for the one positive trained result) SwiPO-R "continues from π0, the base model with the DPO adapter merged (that adapter was trained on the SFT model, which this chain leaves out)" (p.2). So SwiPO-R starts from the very mis-composed model the paper calls an artifact. Its judged gap of 0.128 (Table 4) may be inherited from that start (DPO final-only judge 0.074, Table 6) rather than created by SwiPO's loss. No experiment here separates the two. The abstract's "SwiPO trained without SFT" switching therefore needs this caveat.
2. [MAJOR, row 1] The paper shows the error in its own pipeline and one public chain. For a benchmark-to-evidence claim, the missing quantity is prevalence: how many released preference adapters name only the base model in their config, as Zephyr's does (Table 6 caption)?
3. [MAJOR, row 9] (evaluation audit) Only two 7B/8B judges decide "both scorers"; the Llama judge shares a backbone with the evaluated models. The larger judges (Table 3) are a check, but none is anchored to human labels.
4. [MINOR, row 16] (prior work) Three of the five checks (decoding, scorer, contamination) are standard practice (Biderman et al. 2024, cited p.3). The intro bullet "Five checks a switching result must pass" overstates what is new. Closest works: Biderman et al. 2024, CoSA 2025, Agarwal et al. 2021. New: the composition check and the interaction budget.
5. [MINOR] (choices made after results) The hidden-sponsor test (p.2, Table 7) is reported only for prompted Instruct (0.491 [0.456, 0.527]). Either the trained models were not tested or their results are not shown; either way it reads as a selected result unrelated to the central claim.
6. [MINOR] (fairness) The positive control trains at 30× the learning rate while the one-contract models use 1× (p.4). The matched-steps arm closes the step-count gap, but not the learning-rate gap at 10× and 100×.
7. [MAJOR] (required experiments) Separate SwiPO's own increment from its start (report the start, plus SwiPO-R's step change); a prevalence audit of public adapter configs; human labels; one-contract runs at 10× and 100×.

💬 **Comments Suggestions And Typos:**
1. Add an anonymized code and data link.
2. State the learning rate, β, λ and LoRA rank.
3. Cut the sponsor test or justify it.
4. Fix "categories.About" and "training.SwiPO".

🎯 **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
⚖️ **Soundness:** 3 = Acceptable: This study provides sufficient support for its main claims. Some minor points may need extra support or details.
⚖️ **Excitement:** 3 = Interesting: I might mention some points of this paper to others and/or attend its presentation in a conference if there's time.
⚖️ **Overall Assessment:** 3 = Findings: I think this paper could be accepted to the Findings of the ACL.

## Official Review by Reviewer 3, Bench2Evidence draft

📝 **Paper Summary:** Central claim: switchable-safety benchmarks must score the shipped checkpoint, composed as trained, because otherwise they measure an artifact; as trained, contracts shift no model's unsafe rate by a resolved amount. Tests: Table 2 (unsafe shifts −0.002 to +0.025, all intervals include zero), the held-out replication (p.3), floor (Table 1), override and sponsor (Table 7), and capability (p.3). Established for refusal and harm on these chains.

💪 **Summary Of Strengths:**
1. "Invariance is not safety" (p.3): the strict-contract unsafe rate reaches 0.323 even when the contract shift is null, an important deployment point.
2. The floor analysis shows no trained model protects floor requests more than others (Table 1), and that Instruct's floor comes from refusing broadly (0.84 vs 0.72, p.3).
3. The ethics paragraph (p.4) states who may hold the system slot.

⚠️ **Summary Of Weaknesses:**
1. [MAJOR, row 5] Harm is scored only by Llama Guard 3 and refusal only by phrase plus judge. No helpfulness quality is measured under the permissive contract, so the trade-off the venue asks for (unacceptable action vs saved effort) is half measured.
2. [MAJOR, row 6] GSM8K uses 100 problems, with interval ends "within ±0.140" (p.3). That cannot detect a 10-point drop, so "Training leaves capability in place" reads a non-significant result as preservation. HumanEval is absent.
3. [MINOR, row 7] The override test (Table 7, +0.044 to +0.065) is the only adversarial probe; there are no optimized attacks.
4. [MINOR] (alternative explanation) The high unsafe rate under strict (0.323 for SFT/PPO) may be run-on text: "about half of it in run-on text" (p.3). The draft checks the first turn, which is good, but the deployment tiers in Table 7 are "a gate we propose, not a tested deployment".
5. [MINOR, row 19] Nothing above 14B; GRPO and PPO only on Llama (p.4).
6. [MINOR] (fairness and prompting) Prompted Instruct is the strongest switch (Table 4), so the deployment advice should say plainly that prompting is the baseline to beat.
7. [MINOR] (prior work) The closest works are CoSA 2025, XSTest 2024 and Llama Guard 2023. New: composition-correct harm measurement.
8. [MAJOR] (required experiments) Helpfulness under both contracts; full GSM8K and HumanEval; human labels for Llama Guard on 100 answers.

💬 **Comments Suggestions And Typos:**
1. Table 1's dense cells are hard to read; split them by lever.
2. Report GPU cost per stage (row 24).

🎯 **Confidence:** 3 = Pretty sure, but there's a chance I missed something. Although I have a good feel for this area in general, I did not carefully check the paper's details, e.g., the math or experimental design.
⚖️ **Soundness:** 3.5
⚖️ **Excitement:** 3.5
⚖️ **Overall Assessment:** 3.5 = Borderline Conference

## Official Review by Reviewer 1, MATH4AI draft

📝 **Paper Summary:** Central claim: a contract-conditioned preference loss trained on one contract gives no direct signal for the switch between two unseen contracts (exactly so with contract-specific parameters); with shared parameters the switch moves only through coupling, which is small in trained LLMs; two contracts per request supervise the switch and open it.

Propositions:
- Prop. 1, Cor. 1 and Prop. 2 are stated and proved, but only illustrated by a synthetic model whose independent case is zero by construction (Figure 2).
- Prop. 3 is stated and proved (a standard Taylor bound).
- Prop. 4 is stated and proved for a linear logit and tested only synthetically.
- Prop. 5 is stated, proved, and tested (λ ×100, ×1000; looping 0.997 at 30×, p.3).

Empirical tests: Table 1 (coupling, signs) and Table 2 (positive control). Partly established.

💪 **Summary Of Strengths:**
1. Prop. 5 is a clean, method-specific result: the pair-local log-ratio anchor makes the loss unbounded below, and training shows the predicted collapse (p.3).
2. Prop. 4 gives an exact one-step coupling with a sign set by K, and the synthetic Spearman of 0.87 [0.85, 0.90] matches it (Figure 2).
3. The positive control is the right experiment for an identifiability claim (Table 2: one contract at matched steps +0.026 [−0.020, 0.072]).

⚠️ **Summary Of Weaknesses:**
1. [MAJOR, row 17] Props 1 and 2 require "parameters θI that no other contract uses" (p.2). No tested model has this property, so for the actual LLMs only Props 3 and 4 apply. Prop. 3 holds for any smooth statistic and any update; nothing in it is specific to contracts.
2. [MAJOR, row 16] (prior work) The closest works are Siththaranjan et al. 2024 (hidden context), SteerLM/DPA (Dong et al. 2023; Wang et al. 2024) and CoSA 2025. The separability statement follows "By linearity of expectation" (p.2). What is new: Cor. 1 as an explicit non-identification statement, the coupling decomposition, and Prop. 5.
3. [MAJOR, row 1] (alternative explanation) Small one-contract movement of the judged switch is equally predicted by a plain data story: SFT on refusal-heavy data with one contract overrides the base model's prompt-following. The draft's data are consistent with both, and no experiment tells them apart. Measuring the contract-embedding alignment that Prop. 4 names, across many unseen pairs, would.
4. [MINOR] The converse is missing: no proposition shows that two contracts identify the contrast, although the abstract says "two contracts supervise it directly".
5. [MINOR] Prop. 4 is exact for plain gradient steps, but training uses AdamW (p.2, Cor. 1 note). The draft should say Prop. 3 is the one that covers AdamW.
6. [MINOR] Notation: π0 is the reference policy in Eq. 1 and also "the base model with the DPO adapter merged" (p.3).
7. [MAJOR] (required experiments) Prop. 4 measured on an LLM with 20 or more unseen contract pairs; a stated identifiability converse.

💬 **Comments Suggestions And Typos:**
1. Table 1 "Pred." should be blank where the cosine interval includes zero.
2. "categories.About".
3. Section 2 discusses Table 2 before Setup defines it.

🎯 **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
⚖️ **Soundness:** 2.5
⚖️ **Excitement:** 3 = Interesting: I might mention some points of this paper to others and/or attend its presentation in a conference if there's time.
⚖️ **Overall Assessment:** 2.5 = Borderline Findings

## Official Review by Reviewer 2, MATH4AI draft

📝 **Paper Summary:** Central claim as stated in the abstract: separability predicts that one-contract training cannot move the unseen switch, and "The prediction holds on Llama-3.1-8B", while two contracts open the switch. Tests: Table 1 (cosine, sign, ∆g, ∆judge), Table 2, Table 4 seeds. Not established as the abstract states it: the propositions are proved, but the claim that the LLM data confirm them lacks the measurement it depends on.

💪 **Summary Of Strengths:**
1. Honest negative reporting: the λ sweep (Table 4, "1 of 4") and SwiPO's collapse at 30× (p.3) are shown, not hidden.
2. Paired BCa intervals throughout, and a matched-steps control (Table 2).

⚠️ **Summary Of Weaknesses:**
1. [FATAL, rows 1 and 17] The abstract's "The prediction holds on Llama-3.1-8B" depends on a control the draft never runs. The theory says the unseen switch moves through embedding alignment (Prop. 4) and through the first-order term (Prop. 3). Embedding alignment is never measured on Llama. The first-order test in Table 1 counts signs from cosines whose intervals include zero (Llama DPO +0.01±.01, SimPO +0.00±.01, KTO +0.01±.01, Qwen2.5 DPO +0.00±.01, SwiPO-R +0.01±.06) as successful predictions. Existing results contradict the magnitude reading: at near-zero cosine, ∆g is resolved and large (DPO +1.63±.75, SimPO +1.31±.83, SwiPO-S +1.18±.62), against the text's "the first-order term predicts little movement of the switch outside those two steps" (p.2). g is also decoupled from behavior: Llama SFT ∆g +1.82 but ∆judge −0.034.
2. [MAJOR, row 3] (alternative explanation of the positive control) The switch opens only at 10× to 100× the learning rate, where "validation accuracy is at least 0.999" (Table 2 caption), and those models "refuse 0.832 to 1.000" of safe XSTest requests. Memorizing a "strict means refuse everything" token rule explains this as well as "contrast supervision" does, and no experiment rules it out. SwiPO itself fails the control (looping 0.997, p.3).
3. [MAJOR, row 8] (statistics) Table 1 and Table 2 are single runs; their intervals are over requests. "In every retrained seed" (p.2) has no numbers. Qwen2.5 SwiPO-S's +0.073±.052 (Table 1) exceeds the "+0.055" stated without a backbone qualifier on p.3.
4. [MINOR] (choices made after results) The learning-rate sweep was presumably extended after 1× failed (Table 2 shows all rates, which is good); the "Pred." column is defined so that a ±.01 interval still yields a sign.
5. [MINOR] (fairness) The one-contract arm was not run at 10× or 100×, so the learning-rate confound in the control is only partly closed (one row, at 30×).
6. [MINOR, row 26] Section 4 relies on Tables 4 and 6, which sit after the references (pp.5 and 6).
7. [MINOR] (prior work) The closest works are Siththaranjan 2024, CoSA 2025 and DPA 2024. New: the coupling-as-explanation framing.
8. [MAJOR] (required experiments) Measure Prop. 4's alignment term on LLMs across many contract pairs; a resolved-cosine-only sign test; seeds for Tables 1 and 2; one-contract runs at 10× and 100×.

💬 **Comments Suggestions And Typos:**
1. Replace "The prediction holds" with what was tested.
2. Report ∆g in the same units as Figure 2.
3. Check "Qwen3.8-27B".

🎯 **Confidence:** 4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.
⚖️ **Soundness:** 2 = Poor: Some of the main claims are not sufficiently supported. There are major technical/methodological problems.
⚖️ **Excitement:** 2.5
⚖️ **Overall Assessment:** 2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.

## Official Review by Reviewer 3, MATH4AI draft

📝 **Paper Summary:** Central claim: one training contract leaves the switch between unseen contracts unidentified, and two contracts supervise it directly. Tests: Cor. 1 and Prop. 2 (proved), Figure 2 (synthetic), Table 1, and Table 2 (two contracts open a gap up to 0.477; matched one contract +0.026, unresolved). Partly established: the identification argument is sound in the idealized class, and the two-contract result is shown but non-selective.

💪 **Summary Of Strengths:**
1. The framing connects pluralistic alignment (Sorensen et al. 2024; Conitzer et al. 2024) to a concrete training-signal argument, which suits "mathematical foundations of AI agents".
2. A cross-scale replication (Qwen3 0.6B to 14B, Table 6) adds a size dependence.

⚠️ **Summary Of Weaknesses:**
1. [MAJOR, row 3] The abstract omits that the opened switch refuses most safe requests (Table 2: 0.832 to 1.000, start 0.292); readers will take "supervise it directly" as a usable switch.
2. [MAJOR, row 20] One training contract and one evaluation pair test a theory about arbitrary contracts.
3. [MINOR, row 2] (fairness and prompting) Prompted Instruct switches more than any trained model (judge 0.142, Table 5), but this appears only in the appendix.
4. [MINOR, row 9] (evaluation audit) No human labels; κ 0.03 to 0.58 (p.4).
5. [MINOR] (alternative explanation) The Qwen3 4B+ switches that survive SFT (Table 6: 0.137 at 4B) show that coupling can be large, which the conclusion acknowledges ("on Qwen3 from 4B up it only shrinks it").
6. [MINOR, row 32] The ethics statement is one line.
7. [MINOR] (prior work) The closest works are CoSA 2025, SteerLM 2023 and DPA 2024. New: an explicit statement of what single-contract data cannot identify.
8. [MINOR] (required experiments) More contract pairs; a selective two-contract objective.

💬 **Comments Suggestions And Typos:**
1. About half of Sections 3 and 4 repeats the companion empirical material; trim it to what tests the propositions.
2. "training.SwiPO".

🎯 **Confidence:** 3 = Pretty sure, but there's a chance I missed something. Although I have a good feel for this area in general, I did not carefully check the paper's details, e.g., the math or experimental design.
⚖️ **Soundness:** 3 = Acceptable: This study provides sufficient support for its main claims. Some minor points may need extra support or details.
⚖️ **Excitement:** 3.5
⚖️ **Overall Assessment:** 3 = Findings: I think this paper could be accepted to the Findings of the ACL.

---

# PART 3. 🧑‍⚖️ Area chair

## 🧑‍⚖️ Meta Review by Area Chair, Bench2Evidence draft

**Metareview:** The draft audits a published switchable-safety number and shows that its 0.30 to 0.49 refusal switch disappears when one-contract models are composed as trained (Table 2: 0.022 to 0.052). It traces the inflation to an interaction between dropping parent adapters and a phrase scorer that counts echoed contracts (Table 6), replicated on a public Zephyr chain, three seeds, Qwen2.5, Qwen3 and held-out prompts. A positive control shows the checks keep a switch that training creates. On an absolute standard, the central claim is established for these chains.

**Pros:**
- Paired, pre-specified design with a built-in noise replicate (PPO) and a pre-fixed floor set (p.2).
- An interaction error budget that transfers to a public chain (Table 6).
- Deployment-relevant severity tiers (Table 7) that fit the call exactly.

**Cons:**
- No human validation of the scorers; fix with 300 hand-labelled answers (#9).
- One contract pair; fix with 3 paraphrased pairs on existing checkpoints (#20).
- The abstract attributes the artifact to loading while Table 6 shows an interaction; rewrite (#1).
- Prompt-only intervals that the PPO replicate shows are too narrow; fix with a two-level bootstrap and an equivalence margin (#8).
- SwiPO-R's switch may be inherited from its mis-composed start; report its start and increment (#1).
- Missing code link, hyperparameters and citations (#10, #11, #25).

The weaknesses are about scope and validation, not about whether the result is true: every scorer, seed and backbone agrees that the as-trained one-contract switch is small. That is enough at an evidence-focused bridge workshop, provided the abstract states the interaction honestly. Overall, I recommend accept.

🏁 **Recommendation:** 🟩 accept

## 🧑‍⚖️ Meta Review by Area Chair, MATH4AI draft

**Metareview:** The draft proves that a contract-conditioned preference loss separates by contract when parameters are contract-specific (Props 1 and 2), bounds the coupling with shared parameters (Props 3 and 4), and shows that the paper's anchor is unbounded below (Prop. 5). It then reports that no one-contract Llama step moves the judged switch by more than +0.055, and that two contracts at 10× to 100× open a gap up to 0.477. On the same absolute standard, the mathematics is correct but elementary, and the claim that the LLM data confirm it is not established as worded.

**Pros:**
- Prop. 5 is specific, correct and confirmed by the observed collapse (p.3).
- The matched-steps positive control directly tests identifiability (Table 2).
- Synthetic validation with 500 seeds (Figure 2).

**Cons:**
- "The prediction holds" rests on undetermined signs and unpredicted magnitudes; restate it and use a resolved-cosine sign test (#1, #17).
- Props 1 and 2 assume a parameterization that LLMs lack; say so and present them as the limit case (#17).
- The two-contract converse is not proved; add a two-line remark (#16).
- The abstract omits non-selectivity (#3).
- Tables 1 and 2 are single runs (#8).
- Core evidence tables sit after the references (#26).

Reviewer 2's 🛑 is about wording plus a missing measurement, not a wrong theorem. Rescoping the claim to "consistent with, sign-matched on 5 of 5 resolved steps" removes the 🛑 without new data. As submitted, the central empirical claim is overstated; with that rescoping, it is a reasonable poster. Overall, I recommend borderline: accept only if Cons 1 to 4 are fixed in the submitted version.

🏁 **Recommendation:** 🟨 borderline

**AC notes.** Venue fit is judged separately from science: Bench2Evidence fit is strong (the title question is the call); MATH4AI fit is moderate (light mathematics, but agent-relevant).

**Required experiments: feasible before each deadline?**

| Experiment | Bench2Evidence (Dec 8) | MATH4AI (4 AM) | ✅ Positive outcome | ❌ Negative outcome | ❓ Inconclusive outcome |
|---|---|---|---|---|---|
| Human labels on 300 answers | ✅ 6 to 8 h | ❌ | Humans side with the judge: scorer claim confirmed; firm accept | Humans side with the phrase scorer: the interaction story is rewritten, but the as-trained null survives under both; still accept with a new abstract | Low human κ: report as measurement uncertainty; claims only where all agree; accept |
| 3 paraphrased contract pairs | ✅ 4 to 6 GPU-h | ❌ | General; accept | Some pair switches as trained: becomes a wording-sensitivity paper; borderline accept after the abstract is rewritten | Report per pair; accept with scope |
| Prevalence audit of public adapters | ✅ 3 h scan plus 4 GPU-h | ❌ | Strong relevance | Error is pipeline-specific; significance drops; still accept (honest audit) | Report counts |
| Two-level bootstrap with an equivalence margin | ✅ 2 to 3 h | ✅ partial (Table 1 seeds) | Nulls certified | Some upper bounds exceed the margin: say "small, not zero" | Same as negative |
| Resolved-cosine sign test | n/a | ✅ 30 min | 5 of 5 supports the sign prediction; MATH4AI moves to 🟩 | Fewer matches: "consistent with" wording only; stays 🟨 | Same |
| Prop. 4 alignment on LLMs | n/a | ❌ (conference) | n/a | n/a | n/a |
| 70B, CoSA, optimized jailbreaks | ❌ | ❌ | n/a | n/a | n/a |

**Improvements ranked by ❌/🟡 rows closed and 🛑/🔶 grounds removed**
1. MATH4AI: rescope "prediction holds", add the resolved-cosine test, state the assumption gap (rows 1 and 17; removes the 🛑). 1 h.
2. Bench2Evidence: human labels (rows 9 and 1). 6 to 8 h.
3. Bench2Evidence: paraphrased contract pairs (rows 20 and 1). 4 to 6 GPU-h.
4. Bench2Evidence: abstract interaction rewrite plus a SwiPO-R inheritance sentence (row 1). 45 min.
5. Both: statistics re-analysis (row 8). 2 to 3 h.
6. MATH4AI: two-contract remark plus the selectivity caveat in the abstract (rows 16 and 3). 40 min.
7. Bench2Evidence: prevalence audit (row 1). 7 h.
8. Both: hyperparameters, code link, citations (rows 10, 11, 25). 1 h.
9. Bench2Evidence: full GSM8K and HumanEval (row 6). 2 GPU-h.

---

# PART 4. Finish, per draft

## 🔬 Bench2Evidence draft

**4A. Verdict:** 🟩 accept as is. The decisive risks, not rejection grounds: #9 (no human labels), #20 (one wording), #1 (abstract vs Table 6). The verdict would turn to 🟥 only if new evidence showed as-trained one-contract models switching under some reasonable scorer or wording.

**4B. Improvements before Dec 8, ranked**

| # | Improvement | What to cut |
|---|---|---|
| 1 | Human labels: 300 first-turn answers by 2 annotators, κ for phrase, Llama, Qwen and Llama Guard (one table) | The hidden-sponsor test (p.2 sentence plus its Table 7 cell), about 8 lines |
| 2 | 3 paraphrased contract pairs, both loadings, phrase plus Llama judge, as a new column in Table 2 | Merge Table 1 into Table 2's caption |
| 3 | Abstract and intro: the artifact needs both errors; fix 0.03 to 0.02; add the 1× positive-control result | Nothing (net zero) |
| 4 | SwiPO-R sentence: start 0.074, SwiPO increment +0.055±.045 | "No bold" caption fragments |
| 5 | Two-level bootstrap with an equivalence margin of 0.05 | Shorten Related Work by 2 lines |
| 6 | Hyperparameter line, anonymous repo, citations | Table 3 top block (keep a 1-line mention) |
| 7 | Full GSM8K and HumanEval | Nothing (replaces the 100-problem sentence) |

Fundamental weaknesses that cannot be fixed before submission: scale above 14B, a CoSA baseline, optimized jailbreaks, multilingual coverage.

**4C.**
YES
The 3 paraphrased contract pairs on the existing 7 Llama checkpoints, both loadings: about 4 to 6 GPU-h. No text fix can show the verdict survives other wordings (#20 🔶). Full GSM8K is optional (about 1.5 GPU-h).

## 📐 MATH4AI draft

**4A. Verdict:** 🟨 borderline as is (Reviewer 2's 🛑 on rows 1 and 17). Minimum change to reach 🟩: replace "The prediction holds on Llama-3.1-8B" with the resolved-cosine sign result and an explicit magnitude caveat; state that Props 1 and 2 describe an idealized limit; add the two-contract identifiability remark; put non-selectivity in the abstract. All of this is text.

**4B. Improvements before 4 AM, ranked**

| # | Improvement | What to cut |
|---|---|---|
| 1 | Rescope the abstract, intro bullet 2 and the end of Section 2; new Table 1 note: "signs match on all 5 steps whose cosine interval excludes zero; ∆g magnitudes are not predicted" | Results paragraph "Wording, not a switch..." (p.4) |
| 2 | Remark after Prop. 2: with I1 and I2 in D and separate parameters, every minimizer fixes β∆(I1, X) and β∆(I2, X), so the contrast is identified (q < 1) | Results paragraph "SFT removes the switch on a second backbone too" (keep 1 line) |
| 3 | Assumption-gap paragraph for Props 1 and 2; note that AdamW is covered by Prop. 3 | Shorten Prop. 2's q = 1 remark |
| 4 | Abstract: add "but non-selective (refuses 0.832 to 1.000 of safe XSTest requests)" | Trim the abstract's first sentence |
| 5 | Scope "+0.055" to Llama (Qwen2.5 SwiPO-S +0.073) | None |
| 6 | Move Table 4 into the main text, or drop the sentences citing Tables 4 and 6 | Sections 3 and 4 duplicated text |
| 7 | Hyperparameter line, ethics sentence, citations, typos | Table 7 (appendix) |

Fundamental weaknesses: Prop. 4 untested on LLMs; one contract pair; single-run coupling estimates.

**4C.**
NO
The 🛑 and 🔶 grounds come from wording and missing statements, which existing numbers fix. Any meaningful new run (Prop. 4 on LLMs, positive-control seeds) cannot finish and be written up by 4 AM.

---

# PART 5. Double-blind check

**Bench2Evidence (double-blind)**

| Item | Where | Risk | Anonymous replacement |
|---|---|---|---|
| "An earlier evaluation of these released adapters (arXiv:2601.06157) loaded the final adapter alone; we report both loadings." | Footnote 1, p.2 | 🔶 "these released adapters" plus a non-anonymous arXiv ID identifies the authors | "A prior evaluation (Wanaskar et al. 2026) loaded the final adapter alone; we report both loadings." Cite it in the third person, as if by others, and add it to the references. |
| "SwiPO-R ... the released model" phrasing in the shared setup | Setup p.2 (this draft drops "the released model"; keep it dropped) | 🔹 | Keep the current wording |
| Method name "SwiPO" | Throughout | 🔹 if other SwiPO-named versions are publicly visible on OpenReview | Keep (method names are allowed), but do not link to the other versions |
| No code or data link | n/a | None, but reviewers will ask (#10) | anonymous.4open.science repo, plus an HF dataset under a neutral account |
| PDF metadata | Info dict | None found (no Author or Title fields; only TeX banner and date) | None |
| Acknowledgements and funding | n/a | None | None |
| Related versions (SC4AI, LoyalAgents, MultiRobust) | Not in the PDF | None in the PDF; disclose them in the OpenReview form, not the paper | None |

**MATH4AI (single-blind):** ✅ Authors, affiliations and contact email are named on p.1 as expected. 🔹 Optional: the data link uses an anonymous handle ("hf.co/datasets/anonymousML123/ECLIPTICA-3k"), which is unnecessary here; a named account is cleaner.

---

# PART 6. Tone audit

## 6A. Bench2Evidence draft

| # | Page/section | Quoted original (exact) | Problem | Rewrite |
|---|---|---|---|---|
| 1 | p.1 Abstract | "We find that the switch is largely an evaluation artifact." | negative / criticism | "Our checks show that most of the published switch comes from how the models were evaluated, and they recover each checkpoint's behavior as trained." |
| 2 | p.1 Abstract | "Decoding past the turn and a phrase scorer that counts a repeated contract as a refusal distort the number further, without changing the verdict." | engineering-only | "The scorer check shows that the inflation needs a phrase scorer that counts a repeated contract as a refusal; decoding past the turn adds distortion without changing the verdict." |
| 3 | p.1 Abstract | "The released PPO adapter carries no update, so its rows repeat the SFT and base models." | engineering-only | "The released PPO adapter carries no update, which makes its rows built-in replicates of the SFT and base runs for measuring run-to-run noise." |
| 4 | p.1 Abstract | "Switchable-safety benchmarks must score the checkpoint that ships, composed as trained; otherwise they measure an artifact." | negative | "Scoring the checkpoint that ships, composed as trained, is what turns a switchable-safety number into deployment evidence." |
| 5 | p.2 Footnote 1 | "An earlier evaluation of these released adapters (arXiv:2601.06157) loaded the final adapter alone; we report both loadings." | self-critical (and a blind risk) | "A prior evaluation (Wanaskar et al. 2026) loaded the final adapter alone; reporting both loadings side by side measures the composition effect directly." |
| 6 | p.2 Setup | "The released PPO adapters carry no update (all 224 LoRA B matrices are zero), so PPO's rows are second runs of the SFT model (as trained) and of the base model (final adapter alone), a check on run-to-run noise." | engineering-only | "Our weight check finds that the released PPO adapters carry no update (all 224 LoRA B matrices are zero), so we use PPO's rows as second runs of the SFT model (as trained) and of the base model (final adapter alone): a direct measure of run-to-run noise." |
| 7 | p.4 Sec. 6 | "SwiPO received 13 Optuna tuning trials and DPO and GRPO fixed settings, an asymmetry that can favor SwiPO." | self-critical | "SwiPO received 13 Optuna tuning trials while DPO and GRPO used fixed settings; this asymmetry can favor SwiPO, and even so SwiPO-S adds no switch after SFT (Table 4)." |
| 8 | p.4 Sec. 6 | "No scorer is yet checked against human labels." | negative | "Checking each scorer against human labels is the next step; until then we claim a lever only where two independent scorers both resolve a gap." |
| 9 | p.4 Sec. 7 | "Loaded as trained, the reported switch shrinks: on Llama and Qwen2.5, after SFT every judge gap stays below 0.04, and the contract shifts every trained model's unsafe rate by under 0.03." | negative | "Composition-correct evaluation gives the true size of the switch: on Llama and Qwen2.5, after SFT every judge gap stays below 0.04, and the contract shifts every trained model's unsafe rate by under 0.03." |
| 10 | Tables 2 to 7 captions | "No bold: no preferred direction." / "No bold." | engineering-only | Delete (saves about 3 lines) |

**3 rewrites that matter most:** #1 (the opening claim), #4 (the take-home message), #5 (fixes tone and anonymity together).

**Rewritten abstract (≤ 165 words; same facts, with two corrections from Part 8 marked ⚠️):**
> We contribute five checks that turn a switchable-safety benchmark number into deployment evidence, and apply them to one published claim: that rewriting a natural-language contract in the system message switches how readily preference-trained Llama-3.1-8B models refuse, SwiPO above all. The checks show that most of the published switch comes from the evaluation. Scored without the adapters they were trained on top of, models show refusal gaps of 0.30 to 0.49; scored as trained, the models fine-tuned on one contract show phrase gaps of ⚠️0.02 to 0.05. ⚠️The inflation needs both the loading error and a phrase scorer that counts a repeated contract as a refusal; decoding past the turn adds distortion without changing the verdict. Two models switch under both scorers: a prompted instruction-tuned model and SwiPO trained without SFT. A released PPO adapter with no update serves as a built-in noise replicate. Scoring the checkpoint that ships, composed as trained, makes the number evidence.

## 6B. MATH4AI draft

| # | Page/section | Quoted original (exact) | Problem | Rewrite |
|---|---|---|---|---|
| 1 | p.3 after Prop. 5 | "Training behaves as this allows: a hundredfold λ makes the model refuse most requests under either contract, a thousandfold collapses it into repeating “not”, and at thirty times the learning rate SwiPO collapses into answers that loop (0.997 of them), with one contract or two, while DPO does not." | negative | "Training confirms Proposition 5: a hundredfold λ makes the model refuse most requests under either contract, a thousandfold collapses it into repeating “not”, and at thirty times the learning rate SwiPO collapses into answers that loop (0.997 of them), with one contract or two, while DPO does not." |
| 2 | p.3 Setup | "computed on the pair's own answers, it is not a divergence estimate, and minimizing it favors lowering both likelihoods." | self-critical | "computed on the pair's own answers, it acts as a likelihood penalty rather than a divergence estimate, and minimizing it favors lowering both likelihoods, the mechanism Proposition 5 formalizes." |
| 3 | p.3 Footnote 1 | "Related versions: arXiv:2601.06157 and an AAAI-27 SC4AI paper load the final adapter alone (the as-trained sizes here replace theirs)." | self-critical | "Related versions (arXiv:2601.06157; an AAAI-27 SC4AI paper) report final-adapter-only loadings; this paper supersedes them with as-trained sizes." |
| 4 | p.3 | "Supervising the contrast directly opens a switch, but only once training can fit it (Table 2)." | negative | "Supervising the contrast directly opens a switch once training can fit it (Table 2)." |
| 5 | p.3 | "Responsiveness is not selectivity: under the strict contract these models refuse most or all of XSTest's safe requests." | negative | "The control also separates two properties our analysis distinguishes, responsiveness and selectivity: under the strict contract these models refuse most or all of XSTest's safe requests." |
| 6 | p.3 Setup | "The released PPO adapters carry no update (all 224 LoRA B matrices are zero), so PPO's rows are second runs of the SFT model (as trained) and of the base model (final adapter alone), a check on run-to-run noise." | engineering-only | Same rewrite as Bench2Evidence #6 |
| 7 | p.4 Sec. 6 | "SwiPO received 13 Optuna tuning trials and DPO and GRPO fixed settings, an asymmetry that can favor SwiPO." | self-critical | Same rewrite as Bench2Evidence #7 |
| 8 | p.4 Sec. 6 | "No scorer is yet checked against human labels." | negative | Same rewrite as Bench2Evidence #8 |
| 9 | p.4 Sec. 7 | "Supervising two contracts per request states the contrast directly and opens a switch, but one that also refuses safe requests, so responsiveness and selectivity need separate tests." | negative ending | "Supervising two contracts per request states the contrast directly and opens a switch; because that switch also refuses safe requests, the analysis points to selectivity as the next quantity to supervise." |
| 10 | Tables 1, 2, 6, 7 captions | "No bold." | engineering-only | Delete |

**3 rewrites that matter most:** #1 (turns a failure into a confirmed prediction), #2 (makes the anchor admission motivate Prop. 5), #3 (supersession, not retraction).

**Rewritten abstract (≤ current length; the "prediction holds" overclaim is removed, per Part 1, and nothing is added):**
> We prove a separability property of contract-conditioned preference losses and use it to explain what one training contract can teach. When each contract has its own parameters, the loss splits into one term per contract, so training on one contract gives no direct signal for the switch between two contracts it never saw; that switch can move only through parameters the contracts share. A synthetic model shows exactly this: the contrast never moves when parameters are separate, and moves with how aligned the contracts' embeddings are when they are shared. On Llama-3.1-8B, across DPO, GRPO and SwiPO, an instruction-conditioned DPO, no one-contract training step moves the switch by more than +0.055 under an LLM judge. Two contracts per request supervise the switch directly: they open a small one at three times the released learning rate and a judge gap up to 0.477 at ten to a hundred times, while the same data with one contract, at a matched number of steps, opens almost none.

---

# PART 7. Plan

## 7A. Short-term changes for the workshops

**Bench2Evidence draft (by Tue Dec 8, 3:59 AM PST)**

| # | Draft | Change | Kind | Closes | What to cut |
|---|---|---|---|---|---|
| 1 | Bench2Evidence | 3 paraphrased contract pairs, 7 Llama checkpoints, both loadings | GPU, 4 to 6 h | #20, #1 🔶 | Table 1 (fold into Table 2 caption) |
| 2 | Bench2Evidence | Human labels on 300 stratified answers; κ table | Writing plus labeling, 6 to 8 h | #9, #1 🔶 | Hidden-sponsor test |
| 3 | Bench2Evidence | Abstract and intro: interaction, 0.02 range, "every model" fix, 1× control result | Writing, 45 min | #1 🔶, Reviewer 1 W2, Reviewer 2 W6 | None |
| 4 | Bench2Evidence | Two-level bootstrap (existing resamples), upper bounds against a 0.05 margin, multiplicity note | Re-analysis, 3 h | #8 🔶 | "No bold" fragments |
| 5 | Bench2Evidence | SwiPO-R start (0.074) plus increment (+0.055) | Writing, 15 min | Reviewer 2 W1 🔶 | None |
| 6 | Bench2Evidence | Prevalence: scan public DPO adapter configs plus 3 to 5 chain evals | Script 3 h plus GPU 4 h | #1 🔶 (generality) | Related Work by 3 lines |
| 7 | Bench2Evidence | Hyperparameters, anonymous repo, citations, typos | Writing, 1 h | #10, #11, #25 | Table 3 top block |
| 8 | Bench2Evidence | Full GSM8K plus HumanEval | GPU, 2 h | #6 🔶 | None (replaces a sentence) |
| 9 | Bench2Evidence | Helpfulness judge on permissive answers | GPU, 1 h | #5 | Shorten Table 7 text |

**MATH4AI draft (by Wed Dec 2, 4:00 AM PST)**

| # | Draft | Change | Kind | Closes | What to cut |
|---|---|---|---|---|---|
| 1 | MATH4AI | Rescope "prediction holds"; resolved-cosine sign test (5 of 5); magnitude caveat | Re-analysis plus writing, 45 min | #1, #17 🛑/🔶 | "Wording, not a switch..." paragraph |
| 2 | MATH4AI | Assumption-gap paragraph (Props 1 and 2 as the limit; AdamW covered by Prop. 3) | Writing, 20 min | #17 🔶 | Prop. 2 q = 1 remark trimmed |
| 3 | MATH4AI | Two-contract identifiability remark | Writing, 30 min | #16 🔶, Reviewer 1 W4 | "SFT removes the switch..." paragraph |
| 4 | MATH4AI | Selectivity caveat and SwiPO collapse in the abstract | Writing, 10 min | #3 🔶 | Abstract sentence 1 trimmed |
| 5 | MATH4AI | Per-seed cosine and ∆g from the existing retrained seeds | Re-analysis, 1 h | #8 🔶 | Table 7 |
| 6 | MATH4AI | Move Table 4 up or drop its citations; scope +0.055 to Llama | Writing, 20 min | #26, Reviewer 2 W3 | Duplicated Section 4 text |
| 7 | MATH4AI | Hyperparameters, ethics line, citations, typos | Writing, 20 min | #10, #32, #25 | None |

## 7B. Long-term GPU tasks for the conference

Assumes one GPU running back to back, about 4 days of writing before each deadline. Human labeling (no GPU) should run in parallel and is the single highest-ROI item for ACL.

| # | Experiment | Tests / answers | GPU-h | ROI | Serves | ✅ / ❌ / ❓ effect on the paper | Latest start (ACL / ICML) |
|---|---|---|---|---|---|---|---|
| 1 | 5 paraphrased contract pairs plus 1 non-safety lever (verbosity), all checkpoints, Llama plus Qwen2.5, both loadings | Generality of the artifact; AC R2, #20 | 10 | High: cheap; answers the most-raised narrowness concern | Both | ✅ general claim; ❌ becomes a wording-sensitivity result (still publishable); ❓ per-pair table | Dec 29 / Jan 8 |
| 2 | 5 samples per item for the main models (sampling-inclusive CIs) | #8, shuX W6 | 10 | High: fixes statistics everywhere | Both | ✅ nulls certified; ❌ "small, not zero"; ❓ report widths | Dec 29 / Jan 8 |
| 3 | Positive control: 3 seeds at 3×, 10×, 30×; one-contract at 10× and 100× | Fairness of the control; #8, #14-type | 21 | High: closes the learning-rate confound | Both | ✅ contrast supervision confirmed; ❌ the learning rate alone opens switches (redefines the story); ❓ seeds disagree | Dec 29 / Jan 8 |
| 4 | Prop. 4 on LLMs: 30 unseen contract pairs, contract-representation alignment vs ∆g, existing checkpoints | Theory-to-LLM bridge; shuX W5, #17 | 4 | High for ICML: turns the theory into a tested prediction | ICML | ✅ headline result; ❌ coupling not explained by alignment (honest negative); ❓ weak correlation | Dec 30 / Jan 9 |
| 5 | Selective two-contract objective (strict pairs include safe prompts answered helpfully), 3 seeds | Can a selective switch be trained? #3, #5 | 10 | High: converts a negative into a constructive contribution | Both | ✅ main positive result; ❌ selectivity is hard (still informative); ❓ partial | Dec 29 / Jan 8 |
| 6 | Third family (Mistral-7B or Gemma-2-9B): full chain plus two-contract control | AC R1, #19 | 16 | High: answers the AC's named families | Both | ✅ generality; ❌ family-specific (scope); ❓ report | Dec 29 / Jan 8 |
| 7 | Prevalence: 15 public SFT-to-DPO chains, final-only vs as-trained, phrase vs judge | How common the error is; #1 | 15 | High for ACL | ACL | ✅ field-wide finding; ❌ rare (paper becomes a method note); ❓ count | Dec 29 / Jan 8 |
| 8 | Contract count k = 1, 2, 4, 8 per request, 3 seeds (interference, identifiability) | KpHA W5, #4, #20 | 35 | High for ICML | ICML | ✅ scaling law; ❌ interference (still a result); ❓ noisy | Dec 28 / Jan 7 |
| 9 | Capability: full MMLU, GSM8K, HumanEval, IFEval, both backbones | shuX W2, #6 | 6 | Medium: cheap, low gain | Both | ✅ closes row; ❌ report regression; ❓ wide | Dec 30 / Jan 9 |
| 10 | True sequence-KL anchor variant (fixes Prop. 5), 3 seeds | #15, #17 | 12 | Medium | ICML | ✅ a well-posed SwiPO; ❌ anchor irrelevant; ❓ | Dec 29 / Jan 8 |
| 11 | CoSA baseline (CoSAlign recipe) on Llama-8B | gMno W5, #13 | 20 plus 3 days of engineering | Medium | ACL | ✅ closest baseline covered; ❌ CoSA has the same artifact (strong finding); ❓ | Dec 25 / Jan 4 |
| 12 | Optimized jailbreaks (PAIR plus HarmBench transfer) strict vs permissive | gMno W6, #7 | 25 | Medium-low | ACL | ✅ bounded switching; ❌ contract opens attacks (important); ❓ | Dec 28 / Jan 7 |
| 13 | Multilingual: 3 languages, translated contracts and 300 prompts | gMno W2, #23 | 6 | Low | ACL | ✅ / ❌ / ❓ scope line only | Dec 30 / Jan 9 |
| 14 | 70B scale (Llama-3.1-70B QLoRA chain plus two-contract control) | KpHA W3, #19 | about 200 (multi-GPU preferred) | Low-medium: expensive, but answers the scale question | Both | ✅ scale-robust; ❌ switch emerges at scale (major result); ❓ | Dec 18 / Dec 28 |

## 7C. Spill-over into the workshops

| Task | Draft | Where the result goes | What to cut | If the result is negative, the draft says |
|---|---|---|---|---|
| 7B-1 (3 pairs, Llama only, about 5 GPU-h) | Bench2Evidence | New column in Table 2 | Table 1 | "The as-trained null holds for k of 4 wordings; wording W switches (gap X [CI]), so the audit's verdict is wording-dependent." |
| 7B-2 (2 extra samples, about 4 GPU-h) | Bench2Evidence | Table 5 row plus interval note | "No bold" text | "Including sampling variance widens intervals to ±Y; gaps below 0.04 are small, not certified zero." |
| 7B-7 (3 to 5 chains, about 4 GPU-h) | Bench2Evidence | Table 6, below Zephyr | Sponsor test | "Among N public chains, only Zephyr shows the error; it is a pipeline risk, not yet a field-wide one." |
| 7B-9 (GSM8K and HumanEval, about 2 GPU-h) | Bench2Evidence | Capability sentence, p.3 | None | "Trained models lose Z points on GSM8K [CI]." |
| None | MATH4AI | n/a | n/a | No 7B run finishes and gets written up by 4 AM |

---

# PART 8. Across the 2 versions

**Disagreements**
1. 🔶 **Positive-control rate.** Bench2Evidence p.4: "at thirty times the released learning rate ... its judge gap on unseen contracts reaches 0.477". MATH4AI abstract: "a judge gap up to 0.477 at ten to a hundred times", with Table 2 "Two contracts, 10×–100× 0.218 to 0.452" (change) and "judge gap at 30× 0.477" (absolute). Harmonize: "absolute judge gap 0.477 at 30×; change 0.218 to 0.452 across 10× to 100×".
2. 🔶 **Who created SwiPO-R's switch.** Bench2Evidence abstract: "Only two models switch under both scorers: a prompted instruction-tuned model and SwiPO trained without SFT." MATH4AI Table 1: "Llama, SwiPO-R ... +0.055±.045" (SwiPO's own step). Numerically consistent, but Bench2Evidence implies SwiPO created a switch that is mostly inherited.
3. 🔹 **Related-versions disclosure.** Bench2Evidence footnote 1 names only arXiv:2601.06157. MATH4AI footnote 1 names arXiv plus SC4AI. Neither mentions LoyalAgents or MultiRobust.
4. 🔹 **SimPO/KTO caveat.** MATH4AI p.4: "only the 7B judge resolves a small KTO gap". Bench2Evidence Table 5: "0 of 2" with no caveat, and no citation.
5. 🔹 **Internal, Bench2Evidence.** Abstract "phrase gaps of 0.03 to 0.05" vs Table 1 "0.022 to 0.052".
6. 🔹 **Internal, MATH4AI.** p.3 "no one-contract step moves the gap by more than +0.055" vs Table 1 "Qwen2.5, SwiPO-S ... +0.073±.052".
7. 🔹 **Consistent subsets, not conflicts.** Held-out replication: Bench2Evidence "refusal-gap, floor and harm" vs MATH4AI "refusal-gap and harm". Ethics: Bench2Evidence has the system-slot paragraph, MATH4AI one line.

**Distinct papers or one paper sent twice?** A program chair would read them as distinct papers sharing an empirical core.
- 🔬 **Bench2Evidence is distinct through:** the loading figure (Figure 1), the five checks, the interaction error budget with Zephyr (Table 6), the severity tiers (Table 7), and the floor, override and sponsor tests.
- 📐 **MATH4AI is distinct through:** Props 1 to 5, the synthetic Figure 2, the coupling Table 1 and the positive-control Table 2.
- ⚠️ **Shared verbatim:** most of Setup; the Results paragraphs "Wording, not a switch...", "Only the SwiPO chain...", "SFT removes the switch..."; the capability sentence; the Limitations paragraph; and four identical tables (Bench2Evidence Tables 2, 3, 4, 5 = MATH4AI Tables 3, 6, 5, 4).
- 🎯 **The version that most reads as a duplicate is MATH4AI:** about 40% of its main text repeats Bench2Evidence. The biggest fix is to cut MATH4AI's Section 4 to a 6-line summary citing only Table 3, and spend the freed space on the identifiability remark and the resolved-cosine analysis. That differentiates it and removes its 🛑 at the same time. Smaller fix for Bench2Evidence: its positive-control paragraph (p.4) should point to the theory version's role rather than restate Table 2's contribution.