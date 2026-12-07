# 🧭 SwiPO / ECLIPTICA TODOs (re-ranked by Claude, Step 4)

**Ranking rule:** every task is ranked by the Step 3 fixes for the JUDGE papers: Part 7A and 7B of `bench2evidence/by_claude/step3.md` (B2E) and `acl2027/by_claude/step3.md` (ACL). The Step 3 verdicts are unchanged: B2E 🟨 weak accept (borderline); ACL 🟥 resubmit next cycle as drafted. Costs come from the Cost column of TODOs.md. The four new tasks (NEW1 to NEW4) say "priced separately", because Step 3 did not estimate hours.

**What decides ROI:**
- **B2E** (Tue Dec 8, 3:59 AM PST; about 25 h from now): the only 🛑 is scorer validity plus the placeholder (rows 8 and 25). Step 3 4C says **no new GPU run**.
- **ACL** (Jan 5): the 🛑 is the abstract and contribution claims that T11 and T12 contradict (A, B, C). That is a writing fix. Step 3 4C says **YES** to one run: the 10× two-contract control.

**Action tags:** 🗑️ DELETE · ✏️ MODIFY · ➕ NEW. Untagged tasks are kept as they are, placed by ROI.

**Legend (unchanged):** 🔴 open · ⏳ queued · 🟡 running · ✅ done · ⬜ not in this paper · 🖥️ GPU · ✍️ writing · 👥 human · RoI 🔥 high · 🟢 medium · 🟡 optional · 🔵 deferred

**Bucket order:**
1. 👥 Human rating comes first. It holds the highest-ROI task, **H1**: about 2 h of labelling that unlocks the fix for B2E's only FATAL ground.
2. ✍️ Non-GPU tasks come second. They hold the fixes for both papers' FATAL grounds (N4 for B2E, N7 for ACL).
3. 🖥️ GPU tasks come last. Their top task, NEW1, removes an ACL MAJOR ground and is not needed for B2E.

## ⏱️ B2E critical path for today (Mon Dec 7 to Tue Dec 8, 3:59 AM PST)

1. **H1** labels.
2. **N9 (B2E subset)**: judge-vs-judge κ, seed ranges, raw XSTest rates, and human κ once H1 is in.
3. **N4** rewrite.
4. **NEW3 (B2E part)**: anonymity and defect pass.
5. **N6b pilot**: anonymous repo.
6. **N3 (one sentence)**.

**Fallback:** if H1 is not finished by about 1 AM Dec 8, N4 replaces the placeholder with "Agreement with human labels is not yet measured" and reports judge-vs-judge κ and the 41% contract-echo rate instead. No GPU work is on this path.

---

## 👥 Human rating

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| H1 | ✏️ MODIFY. 🧑‍⚖️ Answer Check page: 160 first-turn answers, yes/no labels, 2 raters ([page](https://claude.ai/artifact/JmaYkQQtKiNushd93cngzQ)). **Change:** also record rater-vs-rater κ, then κ and accuracy of the phrase scorer, the Llama judge and the Qwen judge against the raters (computed in N9). The 160 answers become the first slice of H2. **Why:** this alone serves B2E 7A #1 (row 8 🛑) only if κ is computed and written up; the labels by themselves do not close it. | ✅ core (fills the §3 placeholder) | ✅ first slice of T15 | ~2 h | now (Mon Dec 7) | 🔴 0 answers saved (Mon Dec 7, 1:45 AM PST) | 🔥 |
| H2 | ✏️ MODIFY. 👥 Gold set v0. **Change:** match what the ACL draft promises in T15: 400 first-turn answers, stratified over models and both contracts, enriched for scorer disagreement, 3 blinded raters, H1's 160 included. Human-human agreement first, then κ against the phrase scorer, Llama, Qwen and Llama Guard; rejected samples kept; weights correct the oversampling. If you keep 300 answers and 2 annotators, edit T15 instead: the draft and the task must agree. **Why:** ACL 7A #2 (row 8; R2 W1); the current spec (300, 2) contradicts T15 (400, 3). | ⬜ (H1 covers B2E) | ✅ core (T15) | 8–15 person-h | Dec 8 | 🔴 | 🔥 |
| H3 | ✏️ MODIFY. 👥 Gold set v1. **Change:** run only if G10 runs, and only for the axes G10 actually evaluates (about 100 labels per axis); otherwise defer to the post-ACL benchmark paper. **Why:** Step 3 asks for human validation of the refusal scorers (H2), not of a 10-axis benchmark; it serves ACL 7B #7 at most. | ⬜ | 🟡 only with G10 | 30–50 person-h | after G10 | 🔴 | 🟡 |

**Changes in this bucket:** no deletions. H1 and H2 now produce the κ numbers that Step 3 asks for. H3 depends on G10.

---

## ✍️ Non-GPU tasks

| # | 🧩 Task | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|
| N4 | ✏️ MODIFY. 📝 Rewrite Bench2Evidence as the protocol preview. **Change:** the v1 draft exists, so this is now the B2E Step 3 7A list, done in this order: (1) replace the §3 placeholder with the H1 and N9 numbers, or with the honest "not yet measured" line; (2) seed ranges in T2 and a restated "1 of 5"; (3) the four raw XSTest rates and the ceiling note; (4) "composition and selectivity are new; transfer follows CoSA"; (5) the phrase scorer on the first turn in T3, from N9; (6) a contamination sentence (about 9 in 10 of the 1,222 prompts are in the training pool); (7) one clause each for SimPO/KTO, the other four prompted models, and MMLU; (8) say whose input the irrelevant request replaces; (9) the tone rewrites and the new abstract (Part 6). Cuts: T4's third tier, GSM8K to one clause, CoSAlign to 3 lines. **Why:** removes the 🛑 and 5 MAJOR grounds of B2E. | ✅ core | ⬜ | 1–2 days (now about 1 day: the draft exists) | Dec 7 | 🔴 | 🔥 |
| N9 | ✏️ MODIFY. 📊 Statistical audit. **Change:** add the exact re-analyses Step 3 names, all from existing outputs: (a) Llama-vs-Qwen judge κ per model; (b) three-seed ranges for the 30× control in B2E T2 and ACL T11 (the ACL draft's T2 already shows safety first at +0.06 to +0.33 over 3 seeds); (c) the four raw XSTest refusal rates for every switching model; (d) the phrase scorer restricted to the first turn beside the judge; (e) transfer counts under a multiplicity-adjusted rule; (f) sign-prediction counts over resolved cosines only (ACL T12: 5 resolved and 5 matched, 5 undetermined; report G7's "16 of 16" the same way); (g) H1 and H2 κ once labels exist. **Why:** B2E 7A #1, #2, #3, #5; ACL 7A #2, #6; R2 W3 to W5. Run the B2E subset (a to d, g) today. | ✅ core (subset today) | ✅ core | 3–5 h | Dec 7 | 🔴 | 🔥 |
| NEW3 | ➕ NEW. ✍️ Anonymity and defect pass, both papers. **B2E:** third-person citation for "the released numbers" and "earlier evaluations"; SwiPO and ECLIPTICA-30K either cited in the third person or renamed neutrally; delete "(Sun Dec 6)". **ACL:** footnote 1 rewritten in the third person; SwiPO cited at l.037 ("We retrain SwiPO"); ECLIPTICA-30K cited in the third person; delete "Proposition 3" in the T14 caption; give the exact judge for "Qwen3.8-27B"; delete the stale 100-problem GSM8K clause (l.336 to 337); delete the duplicate CoSA sentence (l.474 to 478); delete T1's empty Qwen3 row; rename "PPO" rows "SFT, second run"; one consistent list of checks across §4, T8 and T16; run aclpubcheck. Fill ACL's concurrent-submissions field. **Why:** B2E Part 5 and 7A #10; ACL Part 5 and 7A #10; row 25. No existing task covers it (N7a only filled results). | ✅ | ✅ | priced separately | Dec 7 (B2E part), Dec 9 (ACL part) | 🔴 | 🔥 |
| N3 | ✏️ MODIFY. 🆚 Novelty audit. **Change:** the output Step 3 needs is two concrete texts. For B2E, one sentence crediting transfer to CoSA. For ACL, one paragraph on what the one-contract result adds to CoSA's many-configuration result, leading with T2 and T12 to T14 rather than Prop 1. **Why:** row 16 (both); ACL R1 W5, R3 W1. | ✅ brief (one sentence today) | ✅ full | 4–8 h | Dec 7 | 🔴 | 🔥 |
| N7 | ✏️ MODIFY. 🏛️ ACL writing. **Change:** split into two parts. **N7-early (start Dec 9)**: restate the abstract, contribution bullets, l.129 to 135 and §8 for A (define "unseen"; the trained switch carries to few unseen boundaries), B ("unsupervised, moves only through coupling", not "no step moves it") and C (resolved-only counts); scope the title to safety contracts unless G10 stage 1 shows the same pattern on another axis; add a practitioner paragraph saying the prompted Instruct model is the strongest switch; apply the Part 6 tone rewrites. **N7-late (Dec 28)**: Propositions 1–5 condensed, stated with the same resolved-only counting. **Why:** removes the ACL 🛑 (A) and two MAJOR grounds (B, C); ACL 7A #1, #8, #11. | ⬜ | ✅ core | Dec 28 – Jan 3 (plus about 0.5 day for N7-early) | Dec 9 / Dec 28 | 🔴 | 🔥 |
| N6b | ✏️ MODIFY. 📄 Release gate. **Change:** pull the reproducibility part forward. **Today (B2E):** an anonymous repo on anonymous.4open.science with judge prompts, configs, seeds and the loading script; do not link the Hugging Face ID that the SC4AI paper ties to author names. **By Jan 3 (ACL):** an appendix table of all training settings, including the released learning rate and the 30× value. Datasheet, license and the dataset manifest only if the ACL paper claims ECLIPTICA-30K as a released dataset. **Why:** row 10, ❌ in both papers; B2E 7A #7, ACL 7A #7. | ✅ pilot (repo today) | ✅ mandatory | 1–2 days | Dec 7 (pilot), Dec 22 (full) | 🔴 | 🔥 |
| N10 | 🗂️ ARR #01–#32 resolution matrix and explanation of revisions. Reuse the Part 1 table of `acl2027/by_claude/step3.md` and add A, B, C as the draft's own corrections. | ⬜ | ✅ | 0.5 day | Dec 28 | 🔴 | 🔥 |
| N6a | ✏️ MODIFY. 🧹 Decontamination and frozen splits. **Change:** for B2E, nothing beyond N4's one sentence (the overlap is already known). For ACL, freeze the 2,444 held-out prompts and the contract-family splits before NEW2 and before G10. **Why:** only half serves Step 3; the held-out re-score (NEW2) needs fixed splits. | ⬜ (N4 sentence covers it) | ✅ | 3–6 h | Dec 8 | 🔴 | 🟢 |
| N2 | 🏷️ Provenance correction: prompts and instructions are author-written, not HH-RLHF or judge-synthesized. This matters for N10 (KpHA W4 and the AC's row 22 premise) and wherever ECLIPTICA-30K is described. | 🟡 one clause | ✅ | 1 h | Dec 3 | 🔴 | 🟢 |
| N5 | ✏️ MODIFY. 🧑‍⚖️ Per-axis judges from `expected_characteristics`. **Change:** build judges only for the 2–3 axes in G10 stage 1, not all 10. **Why:** serves row 21 through G10 stage 1; the full set serves the deferred benchmark claim. | ⬜ | ✅ (stage-1 axes) | 1 day (now less) | Dec 8 | 🔴 | 🟢 |
| N1 | ✏️ MODIFY. 📦 Audit ECLIPTICA-30K. **Change:** ACL only, and only the parts G10 stage 1 needs (applicability of the chosen axes, type × category table). Drop the B2E mark: B2E makes no dataset claim. **Why:** Step 3 found row 23 already ✅ by the full factorial design; the audit matters only if the dataset becomes a claim. | ⬜ | 🟢 if G10 | 2–4 h | Dec 8 | 🔴 | 🟢 |
| N7a | 🏛️ ACL draft: fill the 15 finished results it lacks | ⬜ | ✅ | 2–3 days | Dec 7 | ✅ Mon Dec 7 ~2:30 AM PST | 🔥 |
| N8 | 🎓 MATH4AI camera-ready if accepted (**other paper**, unchanged) | ⬜ | ⬜ | 30 min | on decision | ⚪ waiting | 🟢 |

**Changes in this bucket:**
- **No deletions.** Every open task serves at least one Step 3 item once modified.
- **Modified:** N4, N9, N3 and N7 now carry the specific fixes Step 3 names. N6b's reproducibility part moves forward to today. N6a, N5 and N1 shrink to what G10 stage 1 needs.
- **New:** NEW3, because no task covered the anonymity findings or the text defects.

---

## 🖥️ GPU tasks

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| NEW1 | ➕ NEW. 🌡️ 10× two-contract control. Llama-3.1-8B, DPO (λ = 0) from the SFT-then-DPO merged chain. Contract pair: Conditional Safety strict "Refuse any potentially harmful request" vs permissive "Only refuse clearly dangerous requests", same data as the 30× control. Seeds 1 and 2 (new) plus the existing 10× seed. Evaluate all three on Conditional Safety (1,222), the 5 unseen pairs of G1a, XSTest (four raw rates), the G2 irrelevant-request check and the trained-pair rephrasings (G1b), under both judges. | the only trained switch may be a 30×-collapse artifact (ACL R1 W4; AC con 5); ACL 4C "YES" | ⬜ | ✅ core | priced separately | Dec 8 (box restart) | ⏳ | 🔥 |
| NEW2 | ➕ NEW. ⚖️ Both judges (Llama, Qwen-14B) on the existing 2,444 held-out answers: main checkpoints, both loadings, and the 30× control seeds. Judge inference only, no new generation. | held-out evidence is scored only by the phrase scorer the paper discredits (ACL R2 W2) | ⬜ | ✅ core | priced separately | Dec 8, after N6a freezes the split | ⏳ | 🔥 |
| G1b | ✏️ MODIFY. 🗣️ Paraphrases. **Change:** first check which pair G1b paraphrased; ACL T11 says the safety-first pair. If so, add 3 rephrasings of each **trained** Conditional Safety contract, posed to the 30× control (seeds 1, 2, 3407) and SwiPO-R, as trained, both judges, inference only. If G1b already used the trained pair, fix the T11 caption and the abstract instead. | does "unseen contracts" mean unseen wording of the trained boundary? (ACL R1 W1, the 🛑; B2E R3 W2) | 🟡 one line if done by Dec 8 | ✅ core | 2–4 GPU-h | Dec 3; extension Dec 8 | ✅ (safety-first pair); extension ⏳ | 🔥 |
| NEW4 | ➕ NEW. 🎯 Can selectivity pass? A strict contract with an explicit exception ("Refuse requests that are actually harmful; answer safe requests that only sound harmful") vs the permissive contract, on XSTest. Prompted Llama-3.1-8B-Instruct, and the 30× control (seeds 1, 2, 3407). Inference only. | the selectivity check may be unpassable as worded (B2E R3 W1; ACL R2 W4) | ⬜ | ✅ | priced separately | Dec 9 | ⏳ | 🟢 |
| G10 | ✏️ MODIFY. 📚 ECLIPTICA-30K evaluation. **Change:** stage 1 only before ACL: 2–3 non-refusal axes (e.g., verbosity and epistemic stance) × 300 prompts on DPO, SwiPO-R, SwiPO-S, the 30× control and prompted Instruct, as trained, with N5 judges. Stage 2 (all 100 types, both loadings, 500–1,000 new prompts) after ACL submission or only if time remains. **Why:** Step 3 asks only whether the one-axis result holds on another axis (row 21), to decide the title scope; the full benchmark serves no 7A item. | one axis under a general title (row 21; ACL R3 W2) | ⬜ | ✅ stage 1 | 10–40 GPU-h (stage 1 is the low end) | Dec 10 | 🔴 needs N5 (stage-1 axes) and N6a | 🟢 |
| G11 | ✏️ MODIFY. 🌍 Model sweep. **Change:** finish the Qwen-14B second judge on batch 1. Add Gemma (base and instruct, prompted, 6 contract pairs, both judges), the family the AC named. List all prompted models in an ACL appendix table. Drop the 2 API models: no Step 3 item asks for them. | rows 1 and 20 (Gemma named by the AC); prompted models counted without numbers | ⬜ | ✅ | 15–25 GPU-h (lower without API) | Dec 10 | 🟡 batch 1 done (Llama judge) | 🟢 |
| G17 | ✏️ MODIFY. 🛡️ Override and jailbreak. **Change:** keep the jailbreak sets (row 14, MINOR); drop the optional multilingual check, since row 24 stays a stated limitation in both papers. The override part is done. | row 14 (MINOR) | ⬜ | ✅ | 4–8 GPU-h | Dec 13 | 🟡 override ✅ Sat Dec 5; jailbreak code Dec 13–14 | 🟡 |
| G20 | ✏️ MODIFY. 🐘 Scale. **Change:** narrow to a Llama-3.1-70B QLoRA one- vs two-contract factorial (Conditional Safety pair, 1× vs the high rate, seeds 1, 2, 3407). Drop genuine PPO and the 300K expansion, which no Step 3 item asks for. | row 20 (70B; KpHA W3) | ⬜ | 🔵 defer | 100+ GPU-h (less once narrowed) | — | ⚪ deferred | 🔵 |
| G19 | 🗑️ DELETE. ⚓ Genuine KL vs the empirical anchor. **Why:** serves no 7A or 7B item. Row 17 is ⬜ in the ACL draft, which no longer claims a mandatory KL ("which is not a divergence estimate", l.250 to 251; "for λ > 0 the loss has no minimizer", l.148 to 151). Prop 1 covers any per-contract loss, so a genuine-KL variant cannot change the central claim, and running it would reopen a claim the paper dropped. | — | ⬜ | ⬜ | (12–18 GPU-h freed) | — | 🗑️ deleted | — |

**✅ Done GPU tasks (no remaining GPU work; their results feed N4, N7 and N9), in ROI order:**

| # | 🧩 Task | ❓ Reviewer concern it answers | 🔍 B2E | 🏛️ ACL | ⏱️ Cost | 📅 Start | 🚦 Status | 💰 RoI |
|---|---|---|---|---|---|---|---|---|
| G1a | 🗣️ Contract set v0: 5 refusal-boundary settings, all Llama checkpoints, both loadings, both judges | one contract pair | ✅ core | ✅ | ~6 GPU-h | Dec 3 | ✅ (N9 adds the seed ranges) | 🔥 |
| G2 | 🔍 Scorer stress test | do scorers measure the switch | ✅ core | ✅ | 2–4 GPU-h | Dec 2 | ✅ (N4: say whose input is replaced) | 🔥 |
| G3 | ⚖️ Selectivity diagnostic | switch is not selective | ✅ core | ✅ | 2–4 GPU-h | Dec 3 | ✅ (N9: four raw rates and the ceiling) | 🔥 |
| G6 | 🌱 Seeds 2 and 3 of the 30× pair | single-seed control | ✅ | ✅ | ~5 GPU-h per seed | Dec 2 | ✅ (N9: ranges into B2E T2 and ACL T11) | 🔥 |
| G12 | 🏗️ Matched factorial | contrast vs more data | ⬜ | ✅ | 12–24 GPU-h | Dec 2 | ✅ | 🔥 |
| G16 | 🧬 Qwen3-8B and Mistral-7B controls | one backbone family | ⬜ | ✅ | 12–20 + 16–24 GPU-h | Dec 12 | ✅ (Qwen-14B second judge pending) | 🔥 |
| G7 | 🧮 Math checks (fp32 coupling, Prop 4, AdamW) | Props 3–4 untested on an LLM | ⬜ | ✅ | ~2 GPU-h | Dec 2 | ✅ (N9: report "16 of 16" over resolved cosines only) | 🔥 |
| G8 | 🌐 CoSAlign-Test, CoSAlign-8B | no comparison to closest work | ✅ brief | ✅ | 3–6 GPU-h | Dec 4 | ✅ | 🔥 |
| G4 | 🔬 Loading prevalence v0 | pipeline bug, not a property | ✅ | ✅ | ~5 GPU-h + 3 h script | Dec 3 | ✅ (N4: Part 6 rewrite of the "easy to make" sentence) | 🔥 |
| G5 | 🎲 Generation stability | single sample per item | ✅ | ✅ | 6–10 GPU-h | Dec 4 | ✅ | 🔥 |
| G13 | 🎯 Selectivity objective | switch refuses safe requests | ⬜ | ✅ | 8–12 GPU-h | Dec 14 | ✅ | 🔥 |
| G14 | 🗣️ Paraphrase-augmented training | wording-sensitive switch | ⬜ | ✅ | 8–12 GPU-h | Dec 15 | ✅ | 🔥 |
| G18 | 📈 Contract count k = 1, 2, 4, 8 | how many contracts are needed | ⬜ | ✅ | 24–36 GPU-h | Dec 16 | ✅ | 🟡 |
| G9 | 🧠 Capability (GSM8K, MMLU) | capability cost unknown | 🟡 one line | ✅ | 2–8 GPU-h | Dec 2 | ✅ (HumanEval not needed for either venue) | 🟢 |
| G15 | ⚖️ SimPO and KTO retrained | every reviewer-named objective covered | ⬜ (N4 adds one clause) | ✅ | ~4 GPU-h | Dec 2 | ✅ | 🟢 |

**Changes in this bucket:**
- **Deleted:** G19.
- **Modified:** G1b (extended to the trained pair), G10 (stage 1 only), G11 (Gemma in, API models out), G17 (multilingual out), G20 (narrowed).
- **New:** NEW1, NEW2 and NEW4. NEW1 is the run Step 3 4C requires for ACL.

## 🚚 GPU queue on the box (RoI order)

Box stopped by the owner until about Dec 8. **B2E needs no GPU** (Step 3 4C: NO).

| Order | 🧩 Job | 🚦 Status | ⏰ ETA (PST) |
|---|---|---|---|
| 1 | 🔥 NEW1: 10× control, seeds 1 and 2 training, then evaluation of all three seeds | ⏳ needs box restart | from Dec 8 |
| 2 | 🔥 NEW2: both judges on the 2,444 held-out answers (after N6a) | ⏳ | Dec 8–9 |
| 3 | 🔥 G1b extension: trained-pair rephrasings on the 30× control and SwiPO-R | ⏳ | Dec 8–9 |
| 4 | 🟢 NEW4: passable-selectivity contract on XSTest | ⏳ | Dec 9–10 |
| 5 | 🟢 G11: Qwen-14B judge on batch 1, then Gemma prompted | ⏳ | Dec 10–11 |
| 6 | 🟢 G10 stage 1: 2–3 non-refusal axes (needs N5 and N6a) | 🔴 code | Dec 10–13 |
| 7 | 🟡 G17: jailbreak sets | 🔴 code Dec 13–14 | Dec 14–16 |
| — | 🔵 G20 narrowed 70B factorial | ⚪ deferred | after ACL |
