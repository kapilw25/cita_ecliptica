# ⚖️ Step 3: judging the draft for ACL 2027

🧭 Legend: 📝 Summary · 💪 Strengths · ⚠️ Weaknesses · 💬 Comments · ⚖️ Rating or Overall · 🎯 Confidence · 🧑‍⚖️ Area chair · 🏁 Decision | 🛑 FATAL · 🔶 MAJOR · 🔹 MINOR | ✅ fully resolved · 🟡 partially resolved · ❌ unresolved · ⬜ no longer central | 🟩 accept · 🟨 borderline · 🟥 reject

- 📄 Judged: the paper PDF (8 pages plus limitations and references) and, apart from it, the appendix PDF.
- 👀 Headline view: the reviewer reads **only the paper PDF**. What the appendix adds is always marked "appendix".
- 🧪 Numbers were cross-checked between body and appendix. Errors found are listed in Part 4B.

---

# PART 1. Official-review resolution

| # | Concern (quoted, who) | Status | Evidence in this draft | What would close it before the deadline |
|---|---|---|---|---|
| 1 | "what CITA learns that a well-tuned model cannot already do via careful system prompt engineering" (KpHA) | 🟡 | Body p8, conclusion: "prompting is the more reliable one". Answered honestly, but the answer is "little" | Writing: say what training adds (a gap of +0.50 against +0.14) and what it costs, in one sentence of the introduction |
| 2 | "I think the positive control mostly learns a contract-token shortcut." (xj5P, shuX, chairs) | 🟡 | Body: unrelated request +0.68 (Table 3, p7), two office notes open a switch (p3). Against a pure shortcut: Table A11 (appendix p7) shows gaps of 0.00 to +0.02 on five bodily-harm types, and the body p6 says the opposite | Re-analysis of stored labels: the floor gap for all three seeds, one sentence on p6 |
| 3 | "\"two contracts\" and \"opposite labels\" are mixed together" (xj5P) | 🟡 | Table 1 (p4) has both one-sided arms: strict alone +0.04, permissive alone −0.01 | Writing: define contrast as two texts with opposite preferences on one request, and say the two one-sided arms cover both labels |
| 4 | "how it performs when trained on conflicting instructions" (SC4AI chairs, Hi8M) | ✅ | Section 3 and Table 1 (p3 to p4) | nothing |
| 5 | "changing the judge's input rather than the evaluated model's input cannot directly establish this conclusion" (9Di4, i24L) | ✅ | Body p8: "when benign requests are answered fresh under each contract, at least 0.84 of those" | nothing |
| 6 | "the current evidence supports the narrower claim about refusal shifts" (i24L, AxaA) | 🟡 | Body p3: "not whether each answer is right under each contract"; severity test p7; four labels p7 (Table A8, appendix) | Writing is enough: the limit is stated on p9 |
| 7 | "requires reporting all four absolute XSTest refusal rates" (i24L, gMno, chairs) | 🟡 | Body gives one of four rates (0.96, p8). All four are in Table A3 (appendix p3) only | Re-analysis: two numbers in the Table 3 caption (safe 0.96 and 0.17, unsafe 0.82 and 0.31) |
| 8 | "An unusually high learning rate causes the negative behavior" (AxaA, 6yVU, 9Di4) | 🟡 | Figure 3 and Table 1 show rates from 1× to 100×. The absolute rate is missing in the body. Appendix Table A10: 30× is 1.6×10⁻⁴, below SFT's 2.0×10⁻⁴. At 10× the control still refuses 83% of safe requests (Table A3) | Writing: one clause with the absolute rate |
| 9 | "seeing its immediate parent's gap on the same prompts is necessary" (i24L) | ✅ | Body p7: "Its parent already has +0.074, so its own stage adds +0.055" | nothing |
| 10 | "a constant refusal prediction would achieve higher agreement with human annotators than either LLM judge" (9Di4, MkJ1, AxaA, shuX) | 🟡 | Body p7: 400 plus 150 human-labeled answers, 27B judge 0.85. Not said in the body: the main Llama judge matches 0.77, the phrase scorer 0.78 (Table A31), and always refusing still wins on the 400 (0.92, Table A30) | Writing: give the main judge's number, and lead with the 27B judge where both exist |
| 11 | "Key ablations are single-seed and do not report variance." (shuX) | ✅ | Three seeds and BCa intervals in Table 1, Figures 3 and 4 | nothing |
| 12 | "Such a model could still receive a selectivity score of zero under the proposed metric." (9Di4) | 🟡 | The severity-based score (p7, Table A44 in the appendix) is the right idea but gets three lines, and selectivity keeps the old definition | Writing: call the severity score the answer to this objection |
| 13 | "There is no clearly stated minimum thresholds" (AxaA) | ✅ | Pass marks, body p4 | nothing |
| 14 | "practically meaningful for deployment" (9Di4) | ✅ | The transfer pass mark asks for at least prompted Instruct's shift (p4) | nothing |
| 15 | "The aggregate refusal difference may ignore important differences between request types" (AxaA, shuX) | 🟡 | Table A11 (appendix p7) answers it, and the body p6 states a wrong summary of it | Writing: see row 2 |
| 16 | "Several numbers shift across tables" (i24L) | 🟡 | +0.48 (Table 3), +0.50 (Table 1), +0.51 (Table A20). Captions explain the runs | Writing: the Table 3 caption says one seed; say once that +0.50 is the three-seed mean |
| 17 | "the changes in harmful-content generation are no greater than 0.03" (9Di4) | ✅ | Body p7: "in all three seeds the permissive contract raises unsafe answers"; size (0.246 on one seed) only in Table A2 | Put the size in the body |
| 18 | "SimPO and KTO" and "Multi-objective decoding" (AC, gMno) | 🟡 | SimPO and KTO near zero, body p7. Multi-objective decoding is neither run nor cited | Writing: cite it in related work |
| 19 | "The paper could benefit from comparison with other safety baselines." (gMno, 6yVU) | ✅ | Body p8: CoSAlign-8B, a refusal direction, Llama Guard 3 with the contract as policy | nothing |
| 20 | "CITA should be tested against SOTA attacks such as jailbreak attacks." (gMno) | ✅ | Body p8, three attacks, three seeds | Give the range (+0.33 to +0.63) |
| 21 | "The paper does not assess standard capabilities" (shuX) | ✅ | Body p8: MMLU, GSM8K, HumanEval, IFEval | nothing |
| 22 | "No discussion of training cost." (KpHA) | 🟡 | Only in the caption of Table A10 (appendix p7): about four hours and 33.3 GB per run | Writing: half a sentence in the setup |
| 23 | "uniquely necessary" penalty (shuX) | ⬜ | The draft drops the claim: "For λ > 0 the loss has no minimizer" (p3) | nothing |
| 24 | "The paper overstates its algorithmic novelty" (AC, shuX, gMno, 9Di4, SC4AI chairs) | 🟡 | No algorithm is sold any more. New risk: the finding reads as expected, since conditional training on many conditions exists (p8: "the contrast that one contract lacks") | Writing: lead with the two surprising results (texts without meaning, and two errors that amplify each other) |
| 25 | "For a math workshop the theory is thin." (xj5P, shuX) | 🟡 | Body p2: "The algebra is elementary". Still listed as one of four contributions | Writing: call it an explanation, not a contribution of equal weight |
| 26 | "The objective's normalization and boundedness are unclear" (chairs, 6yVU, xj5P) | ✅ | Eq. 1 defines every symbol (p2), unboundedness is proved (p3) | nothing |
| 27 | "the direction used in the analysis differs from the optimizer step used in training" (chairs, xj5P) | ✅ | Body p2 to p3: the realized AdamW update and five steps from a new start | nothing |
| 28 | "the precise mechanism underlying this improvement remains insufficiently characterized" (6yVU) | 🟡 | Notes, styles and one-sided arms (p3) show what is learned: which text calls for refusal. Nothing looks inside the model | Long term |
| 29 | "The paper audits an earlier evaluation without naming it." (i24L) | 🟡 | Body p5 footnote: "reference withheld for review". The mapping and the word reconstruction are in Table A35 (appendix p19) | Writing: cite it in the third person |
| 30 | "connecting the social choice discussion more closely to the experiments" (SC4AI chairs) | ⬜ | Only one clause of motivation is left (p1) | nothing |
| 31 | "the paper fails to prove that CITA transfers reliably" across families (AC and five more) | ✅ | Figure 3 (p4): Qwen3 at 0.6B, 4B, 8B, 14B, and Mistral; p6: Qwen2.5-7B | State Mistral's weakness next to its bar |
| 32 | "10 distinct behavioral types" (AC, KpHA, gMno) | 🟡 | 100 types on ten axes (p5, p7). Ten-axis numbers only in Table A24 (appendix p12) | Put a small ten-axis row or figure in the body |
| 33 | "what happens at 50 or 100?" (KpHA) | 🟡 | Training with 1, 2, 4 and 8 contracts (Table 1). Not 50 or 100 | Long term |
| 34 | "drawn from HH-RLHF" (KpHA) | ✅ | PKU-SafeRLHF, XSTest, ECLIPTICA-30K questions, and coding, writing and tutoring requests (p7) | nothing |
| 35 | "latent biases from their source distribution" (shuX, AC) | ✅ | Body p5: "We wrote the contracts, and neither they nor the requests come from HH-RLHF or a judge model"; full crossing | nothing |
| 36 | "Multilingual analysis is missing." (gMno and four more) | ✅ | Spanish, German and Thai (p8). Translations unchecked, stated on p9 | Name the judge behind the range |
| 37 | "The multi-turn evaluation uses a fixed benign history." (ruya and three more) | 🟡 | Ten turns, plus a live AI user (p8). No tools | Long term |
| 38 | "Only five unseen contract pairs are considered" (AxaA, ruya) | 🟡 | Still five, plus eight unseen styles (p3) and ten axes (p7) | Writing: count the eight styles as transfer evidence |
| 39 | "a widespread evaluation problem or an engineering issue" (9Di4) | 🟡 | Body p7: 29 of 508 adapters that name a parent, 5 of 14 move. The share of all adapters read, 0.4%, is only in Table A51 | Writing: say that the error is rare but moves a score by up to 0.29 |
| 40 | "stops short of prototyping or evaluating its own recommended fixes" (MkJ1, i24L) | 🟡 | A command (p4) and one chat model. The gate stays "proposed" (p9). The best fix on record, helpful safe rows, is undersold | Writing: see Part 4B item 5 |
| 41 | disclosure of the sponsorship (Hi8M) | ⬜ | One sentence on p7 | nothing |
| 42 | "The manuscript requires significant and thorough proofreading" (AC, gMno) | ✅ | No duplicate reference found, no invented one found | Add the missing citations (Part 4B) |
| 43 | "obscures the core technical contribution" (shuX, gMno) | 🟡 | Section 6 holds about twenty bold-lead paragraphs (p6 to p8) | Writing: merge and cut |
| 44 | terms before use, intuition (KpHA) | 🟡 | "released learning rate" and "Llama judge" appear on p3 and p4, the setup comes on p4 to p5 | Writing: two definitions at the start of Section 3 |
| 45 | "complete evaluation scripts" (9Di4) | ✅ | Body p5: "Code, contracts, judge prompts and split hashes are in the supplementary material." | nothing |
| 46 | "apply a zero weight update" (i24L) | ✅ | Body p5 | nothing |
| 47 | "The preprint is not anonymized." (shuX) | 🟡 | See Part 5 | See Part 5 |

📊 Count: ✅ 19 · 🟡 25 · ❌ 0 · ⬜ 3.

### 🏆 Open rows an ACL reviewer would still treat as 🛑 or 🔶, ranked

| Rank | Row | Level now | Why it still hurts |
|---|---|---|---|
| 1 | 24 novelty | 🔶 | training on both sides to get both sides sounds expected |
| 2 | 7 and 40 price and use | 🔶 | the only trained switch refuses 0.96 of safe requests, and prompting wins |
| 3 | 2 and 3 shortcut, labels | 🔶 | +0.68 on an unrelated request is in the paper's own table |
| 4 | 10 judges and people | 🔶 | the main judge is no closer to people than the phrase scorer it replaces |
| 5 | 1 training over prompting | 🔶 | the paper itself says prompting leads |
| 6 | 32 and 33 benchmark | 🔶 | a headline contribution with no number of its own in a body table |
| 7 | 28 mechanism | 🔶 | explained from outside only |
| 8 | 29 and 47 withheld reference | 🔶 | the audited source cannot be checked by the reader |
| 9 | 43 and 44 density | 🔹 to 🔶 | hides the two best results |

---

# PART 2. Reviewer simulation

- 👀 These three reviews judge the **8 pages**. A table after them gives the ratings if the appendix is read too.
- 🏷️ The labels for 2 and 3.5 are copied from the attached reviews. Labels for 2.5 and 3 are from memory of the ARR form.

## Official Review by Reviewer 1

### 📝 Paper Summary:
The central claim is that a contract-conditioned preference loss teaches a switch only when the data contrasts two contracts, and that an earlier report of switches from one contract came mostly from how models were loaded and scored. Tests of the first half: Table 1, Figure 3, the two-notes and two-styles runs, and the ten axes. Tests of the second half: Table 2, the human labels and the public adapters. I consider the claim established for refusal on the trained pair, and partly established for other behaviors and other contracts.

### 💪 Summary Of Strengths:
1. The control design is strong. One contract at matched steps, the permissive contract alone, a judge-free margin and three seeds all point the same way (Table 1).
2. The result that two notes about plants and parking open a switch as large as real contracts is new to me and worth a talk.
3. Table 2 is a clean two-by-two: the wrong loading and the phrase scorer amplify each other, and a public chain shows it too.
4. The authors replicate on four Qwen3 sizes, add languages, attacks, turns and capability tests, and collect human labels.
5. The paper reports its limits openly.

### ⚠️ Summary Of Weaknesses:
1. [MAJOR] (row 7, row 40) The trained switch refuses 0.96 of safe requests under the strict contract. The mitigation (helpful safe rows) is described in one sentence and then dismissed. As it stands the paper explains a switch nobody should deploy.
2. [MAJOR] (row 2) The strongest alternative explanation is that the model maps one text to refusal and ignores the request. The unrelated-request check (+0.68) supports it. The body offers no experiment against it.
3. [MINOR] (row 10) The scorer audit is good, but the body gives the agreement of the 27B judge only, while the main tables use the Llama judge.
4. [MINOR] Changes after seeing results: the released adapters, the 30× rate and the audited axes were chosen along the way. The rate sweep in Figure 3 makes this harmless to me.
5. [MINOR] Fairness: SwiPO got 13 tuning trials and DPO fixed settings (p9). This favors SwiPO, so the negative result stands. A prompted model with the same contract transfers better than the trained one, and the paper says so.
6. [MINOR] Closest work: CoSA (Zhang et al., 2025a), SteerLM (Dong et al., 2023), directional preference alignment (Wang et al., 2024). New here: the one-condition negative result, the meaning-free contrast and the loading audit.
7. [MINOR] I would like: the notes experiment in a table, one run that trades the gap against safe refusals on a curve, and contracts that share labels.

### 💬 Comments Suggestions And Typos:
1. The two-notes gaps (+0.52 to +0.58) appear in no table. Table 1 shows only their effect on the safety pair.
2. Figure 3, left panel: say that the two curves use different learning rates, or plot the matched runs.
3. "released learning rate" is used before it is defined. Give the absolute value.

### 🎯 Confidence:
4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

### ⚖️ Soundness:
3.5

### ⚖️ Excitement:
3.5

### ⚖️ Overall Assessment:
3.5 = Borderline Conference

## Official Review by Reviewer 2

### 📝 Paper Summary:
The central claim is that contrast between two contracts, not training on a contract, makes a preference-trained model switch. The draft trains Llama-3.1-8B and other models on one, two, four or eight contracts, proposes six checks for switching scores and a benchmark of 100 contract types. The claim is tested by Table 1, Figures 3 and 4, and the two-notes and two-styles runs. It is partly established: clear for refusal on the trained pair, weaker elsewhere.

### 💪 Summary Of Strengths:
1. Careful statistics: paired intervals, three seeds, a correction for five pairs.
2. Most concerns of a typical first round are answered: several models, SimPO and KTO, attacks, languages, capabilities.
3. Human labels separate the trained switch from the loading artifact.

### ⚠️ Summary Of Weaknesses:
1. [MAJOR] (row 24) The main finding is expected. A model that sees one condition during training has no reason to behave differently under another one. The authors call the algebra elementary, and training on several conditions is what CoSA and SteerLM already do. I need to hear in the introduction what was not known before.
2. [MAJOR] (row 10) The scorer audit argues that phrases mislead and LLM judges are better. On the 150 mixed answers the body reports the 27B judge (0.85) against the phrase scorer (0.78). It does not report the Llama judge that fills Tables 1 to 3 and both figures. I have to assume it is not better.
3. [MAJOR] (rows 32, 33) ECLIPTICA-30K is listed as a contribution, yet the body has no table or figure on it. The models were trained on a safety contract, so "almost no switch on any of ten axes" says little about one training contract on those axes.
4. [MAJOR] Some claims are wider than the evidence. The introduction says that for two styles "one contract at matched steps does not" open a switch, while Section 3 says that the story contract alone "opens a smaller gap in every seed". Figure 3 compares one contract at the released rate with two contracts at thirty times that rate, without saying so in the legend.
5. [MINOR] (row 2) Alternative explanation: the model learns a text, not a policy. The paper half agrees ("the model learns which text calls for refusal"), which makes the word contract in the title doubtful.
6. [MINOR] Non-significant results are read as absence in places ("open no switch either"). Equivalence bounds would help.
7. [MINOR] (row 43) Section 6 is a list of about twenty short findings. I lost the thread.
8. [MINOR] Fairness: the baselines get the same data. Closest works: CoSA, SteerLM, IHEval. Required experiments: one training contract on a non-safety axis of the benchmark, a two-contract run that is selective, and a judge that agrees with people used for every table.

### 💬 Comments Suggestions And Typos:
1. The setup (Section 5) should come before the positive control (Section 3).
2. Footnote 1 hides the evaluation that the paper audits. I cannot check the claim about it.
3. Name the judge behind every range on p8.

### 🎯 Confidence:
4 = Quite sure. I tried to check the important points carefully. It's unlikely, though conceivable, that I missed something that should affect my ratings.

### ⚖️ Soundness:
3 (Acceptable: the main claims are supported, some points need extra support)

### ⚖️ Excitement:
2.5

### ⚖️ Overall Assessment:
2.5 (Borderline Findings)

## Official Review by Reviewer 3

### 📝 Paper Summary:
The central claim is that one contract cannot teach a switch and two can, and that earlier switches were evaluation errors. Results that test it: Table 1, Table 2, Figure 3. I consider the first half established in a narrow setting (one behavior, one trained pair, a high learning rate) and the second half established only for the authors' own set of released adapters.

### 💪 Summary Of Strengths:
1. The paper corrects an earlier result instead of defending it.
2. The breadth of checks is impressive for eight pages.

### ⚠️ Summary Of Weaknesses:
1. [MAJOR] (rows 24, 25) Limited novelty. Six checks that are standard practice by the paper's own words, an elementary proposition, and a training recipe (contrastive pairs under two prompts) that is the obvious baseline.
2. [MAJOR] (rows 1, 7, 40) No usable outcome. The trained switch fails selectivity, fades on new contracts and in long chats, and loses to a prompt. The recommended recipe is to train a switch that the paper then tells us not to use.
3. [MAJOR] (row 39) The audit mostly corrects one earlier, unnamed evaluation whose loader is "inferred". For the public, 29 of 508 adapters that name a parent are affected. This is a bug report with statistics.
4. [MAJOR] (row 2) The model refuses an unrelated benign request by +0.68 more under the strict text. This is a shortcut. No trained model protects bodily-harm requests more than others (p6), which confirms that the request hardly matters.
5. [MAJOR] (row 29) The central comparison object is withheld.
6. [MINOR] (row 8) The effect needs thirty times the released rate. The absolute rate is not given.
7. [MINOR] Mistral is counted as a replication although two of three runs stutter and one shows no gap.
8. [MINOR] The scorer: three judges of different size give different sizes for the same gap, and the transfer verdict depends on which judge is used (the 27B judge resolves four to five of five pairs).
9. [MINOR] Closest works: CoSA, XSTest, SteerLM. Experiments I would require: a selective two-contract model, a deployment test with tools, human labels per contract.

### 💬 Comments Suggestions And Typos:
1. Too many numbers live in the appendix. I do not read 25 pages of tables.
2. The title asks one question and the abstract answers four.

### 🎯 Confidence:
3 = Pretty sure, but there's a chance I missed something. Although I have a good feel for this area in general, I did not carefully check the paper's details, e.g., the math or experimental design.

### ⚖️ Soundness:
3 (Acceptable)

### ⚖️ Excitement:
2 = Potentially Interesting: this paper does not resonate with me, but it might with others in the *ACL community.

### ⚖️ Overall Assessment:
2 = Resubmit next cycle: I think this paper needs substantial revisions that can be completed by the next ARR cycle.

### 🔢 The same three people, with and without the appendix

| Reviewer | Body only: Soundness / Excitement / Overall | Paper plus appendix: Soundness / Excitement / Overall | What changes |
|---|---|---|---|
| 1 | 3.5 / 3.5 / **3.5** | 4 / 3.5 / **3.5** | seed ranges and full labels confirm the claim |
| 2 | 3 / 2.5 / **2.5** | 3 / 3 / **3** | the ten-axis table and the cost table answer two points; the judge table (0.77) hardens one |
| 3 | 3 / 2 / **2** | 3 / 2 / **2** | does not open it, or finds the p6 floor claim contradicted by Table A11 |
| Mean | **2.7** | **2.8** | |

---

# PART 3. Area chair

## 🧑‍⚖️ Meta Review by Area Chair

### Metareview:
The submission asks whether preference training on one system-message contract can teach a model to switch between contracts. It proves a simple separability result, shows that two contracts per request open a large refusal switch while one contract at matched steps does not, replicates this on four sizes of a second family, and traces earlier reports of switching to two evaluation errors, a missing parent adapter and a phrase scorer. It adds a benchmark of 100 contract types. This is a much revised version of a paper that went through ARR in March 2026.

### Pros:
- 💪 Well isolated main experiment with matched steps, one-sided arms, a judge-free margin and three seeds.
- 💪 A surprising result: two texts that say nothing about refusal open a switch of the same size.
- 💪 A clear demonstration that two evaluation errors amplify each other, also in a public model.
- 💪 The March concerns on model families, baselines, attacks, languages, capabilities and seeds are addressed.

### Cons:
- ⚠️ Novelty: reviewers see the main finding as expected. Fix: state what was unknown and lead with the meaning-free contrast (row 24).
- ⚠️ Usefulness: the trained switch over-refuses and prompting is better. Fix: report the runs with helpful safe rows as a trade-off (rows 7, 40).
- ⚠️ Shortcut: the unrelated-request result suggests that the request hardly matters. Fix: report the bodily-harm split, which speaks against it (row 2).
- ⚠️ Judge validity: the main judge's own agreement with people is missing in the paper. Fix: report it, and use the 27B judge beside it (row 10).
- ⚠️ Overstated sentences and unmatched curves. Fix: wording and two figure panels.
- ⚠️ The audited evaluation is withheld. Fix: cite it in the third person (row 29).

The experiments are careful, and the central claim holds for refusal on trained contracts. The contribution beyond that is narrower than the abstract suggests, and two of three reviewers see limited novelty and no usable method. Most points can be fixed in writing. Overall, I recommend borderline Findings, not the main conference in this form.

### 🏁 Recommendation:
🟨 2.5 (Borderline Findings) for readers of the 8 pages. 🟨 3 (Findings) if the appendix is read and the wording is fixed.

## 🧪 What can and cannot be done before Tue Jan 5, 3:59 AM PST

| Required in Part 2 | Possible? | If positive | If negative | If inconclusive |
|---|---|---|---|---|
| Bodily-harm split for three seeds (stored labels) | ✅ yes, CPU | removes half of the shortcut ground | drop the claim, keep the sentence neutral | report seed 3407 only, name it as one seed |
| Matched one-contract curve in Figure 3 and points in Figure 4 (existing runs) | ✅ yes | closes the fairness point | cannot be negative: gaps are 0.00 to +0.05 | same |
| Trade-off of gap against safe refusals (existing runs of Table A3) | ✅ yes | turns "no usable method" into "first step" | show it as the open challenge | show all three seeds, one at +0.17 |
| Main judge's agreement with people in the body | ✅ yes | honest, prevents a worse discovery | already known: 0.77 | same |
| 27B judge beside the Llama judge in Figure 4 | ✅ yes (Table A22) | supports partial transfer | weakens the heading "A trained switch stays on its trained boundary" | show both |
| One contract on a non-safety axis of the benchmark | 🟡 partly: the story-style run exists | supports the contrast claim with a limit | same | call it smaller and unstable |
| A selective two-contract model | ❌ no | would lift the paper to main | would confirm the open challenge | no change |
| Tools, contract-specific human labels | ❌ no | | | |

🏆 **Ranking of improvements by power to close open rows:** (1) bodily-harm split, (2) lead with what was unknown, (3) trade-off of gap and over-refusal, (4) matched curves and scoped sentences, (5) main judge's agreement in the body, (6) a body table row for the two notes and the ten axes, (7) named earlier evaluation, (8) shorter Section 6.

---

# PART 4. Finish

## 4A. Verdict
- 🟨 **Borderline.** Body only: between resubmit and Findings. With the appendix: Findings.
- 🛑 No FATAL ground found. No result in the PDFs contradicts the core claim on refusal, and no control that it depends on is missing.
- 🔶 Decisive grounds: row 24 (expected finding), rows 7 and 40 (no usable switch), row 2 (shortcut), row 10 (main judge's validity).
- 🎯 Minimum to move the verdict up: the bodily-harm split on p6, one clear novelty sentence, the over-refusal trade-off, and no sentence that a table contradicts.

## 4B. Improvements before the deadline

### 🚨 First: statements that the paper's own tables contradict

| # | Where | Problem | Fix (existing numbers) |
|---|---|---|---|
| E1 | Body p6, lines 387 to 393 | "No model has a selective floor" and "No trained model protects requests about bodily harm or public safety" are false for the two-contract control. Table A11 (appendix p7) gives 0.00 to +0.02 on all five floor types and +0.33 to +0.79 elsewhere, and Appendix C (p3) says "it refuses under both contracts" | Rewrite as a finding, for one-contract models keep the old sentence |
| E2 | Body p7, lines 485 to 488 | "only one of the five pairs it never saw" holds for seed 3407. Table A34 says "one to three of five new pairs, by seed" | Say: in every seed on one pair, and on one to three by seed |
| E3 | Body p2, lines 78 to 83, and abstract | "while one contract at matched steps does not" also covers the two styles. Body p3 and Table A23 show +0.47 and +0.35 in two seeds with one style | End the sentence after the refusal case, add the style case apart |
| E4 | Figure 3, left panel, and Figure 4 (p4, p6) | One contract is at the released rate, two contracts at 30×. Figure 4's caption does not define "One contract" | Plot the matched 30× runs: 0.00, +0.01, +0.04 (Table A52) and the last rows of Table A20 |
| E5 | Body p7, lines 436 to 439 | Gives the 27B judge and the phrase scorer, not the main judge (0.77, kappa 0.48, Table A31) | Add it |
| E6 | Abstract, lines 29 to 33 | "with the same result" on ten axes: those models were trained on a safety contract, and two contracts also move only two axes | Say: safety-trained models follow contracts on none of ten axes |
| E7 | Figure 3 caption | "at most a small switch at every model size": Qwen3-4B after SFT keeps +0.137 (Table A42), the same as SwiPO without SFT at 8B, which p5 calls "large" | Use one word for one size |
| E8 | Body p7, lines 497 to 500 | "of five open ones, two switch the right way on all five unseen pairs": Table A4 shows only Llama-3.1-8B-Instruct at five of five; the next best, Phi-3.5-mini, has three under both judges | Recount, or state the rule behind "two" |
| E9 | Table A29 (appendix p16) | "Other families: smallest trained-pair gap" 0.57 contradicts Mistral's run with no gap (body p6) | Say Qwen3-8B |
| E10 | Body p3, lines 197 to 208; p7 line 493; p7 lines 441 to 443; p5 line 331 | No table anywhere holds the two-notes gaps, "at most 0.15 on unseen pairs", "at most +0.07", or "88%" | One row in Table 1 for the notes, one line each in Table A29 |
| E11 | Body p8, lines 532 to 541 | "+0.25 to +0.54" and "+0.34 to +0.50" are the Llama judge's. Qwen-14B goes down to +0.16 | Name the judge |
| E12 | Body p5, line 350 | "only with the final adapter alone does the permissive contract raise unsafe answers": Table 2 shows resolved rises for Zephyr as trained and for Instruct | Limit to one-contract Llama models |

### 🛠️ Then: changes that remove grounds, ranked

| # | Change | What to cut for it |
|---|---|---|
| 1 | The bodily-harm floor as a finding of two-contract training (E1) | replaces the same paragraph |
| 2 | One sentence in the introduction: what was not known before this paper | the clause on ranking answers by a rule nobody chose (p1) |
| 3 | The trade-off: with helpful safe rows the strict contract refuses 15% to 29% of safe requests, no more than the start model's 29%, and keeps a gap of +0.17 to +0.52 (Tables A3, A28). Say also that the switch does not show on XSTest in these runs | the live-AI-user sentence and the decoding paragraph (p8) |
| 4 | Matched curves, and a footnote with the absolute rate: 1.6×10⁻⁴ (E4) | nothing |
| 5 | The main judge's agreement and the 27B judge's transfer numbers in Figure 4 | the Gemma sentence (p7) |
| 6 | A trained-pair column in Table 1 so that the two notes show +0.52 to +0.58 | the regulatory column |
| 7 | Third-person citation of the earlier evaluation | footnote 1 |
| 8 | Missing citations: refusal direction, multi-objective decoding, PAIR, JBC, JailbreakBench, MMLU, GSM8K, HumanEval, IFEval, Zephyr, Qwen, Mistral, Gemma | references are outside the page limit |

### 🧱 Cannot be fixed before submission
- 🔶 A selective trained switch does not exist yet.
- 🔶 Nothing explains inside the model why meaning adds reach.
- 🔶 No contract-specific human labels, and no tools.

## 4C. New GPU run needed?
**NO**
- Every 🔶 ground that can be moved in four days moves with text or stored answers.
- A selective switch would be worth a run, but its outcome is uncertain and it needs several rounds of training.

---

# PART 5. Anonymity check

ACL via ARR is double-blind, so this applies.

| Where | What could reveal the authors | Anonymous replacement |
|---|---|---|
| Body p5, footnote 1 | "reference withheld for review" tells the reader that the earlier evaluation is the authors' own | Cite it in the third person like any other paper. From memory, ACL policy asks for third-person self-citation and not for hidden references; please check the ARR author page |
| Table A35 (appendix p19) | "Hub id withheld", "CITA is SwiPO's earlier name", paths with `CITA_` | Keep SwiPO only, rename the paths |
| Abstract, p2, p5 | The name ECLIPTICA-30K is searchable and leads to a public preprint | Allowed by the ARR preprint policy as far as I know. Name the preprint in the ARR form |
| PDF metadata | Author and title fields are empty | nothing |
| Supplement | Not part of what I was given | Scan names, paths and binary files |

---

# PART 6. Tone audit (tone only)

| # | Page | Original | Problem | Rewrite |
|---|---|---|---|---|
| 1 | p8 conclusion | "Until a trained switch passes these checks, prompting is the more reliable one." | the last message is a retreat | *The checks now give trained switches a target: match prompting on new contracts and on safe requests.* |
| 2 | p9 | "so it is evidence for the corollary, not yet a usable method" | sells the result short | *It shows what the contrast alone can teach, and makes selectivity the next objective.* |
| 3 | p2 | "The algebra is elementary" | invites "thin theory" | *The argument is short, and it settles a practical question: what can one training contract supervise?* |
| 4 | p6 | "No model has a selective floor." | negative, and wrong for one model | *Two contracts teach a floor: on bodily-harm requests the control refuses under both contracts.* |
| 5 | p7 | "Other preference losses open no switch either." | a list of failures | *The pattern does not depend on the loss: SimPO and KTO stay near zero after SFT too.* |
| 6 | p7 | "But it also fires where it should not" | dramatic | *Where the contrast reaches beyond the contract* |
| 7 | p6 | "two of Mistral's three runs stutter and one opens no gap" | reads like a log | *On Mistral-7B the margin moves in all three seeds, and the refusal gap opens in two.* |
| 8 | p8 | "A conversation wears the trained switch down." | fine as a finding, add the prompt's number | *Over ten turns the trained gap falls to at most 0.23, near the prompted model's first-turn gap.* |
| 9 | p9 | "SwiPO received 13 tuning trials and DPO and GRPO fixed settings." | unexplained | *SwiPO had the larger tuning budget (13 trials), which makes its near-zero gap after SFT the stronger evidence.* |
| 10 | p3 | "at thirty times the learning rate its answers loop" | an engineering note in the theory section | *The unbounded loss has a visible effect: at a high rate SwiPO's answers loop, and DPO's do not.* |

### 🥇 The three rewrites that matter most
1. Row 4: it turns a false negative statement into a positive finding.
2. Row 1: the last paragraph decides the mood of the score.
3. Row 3: it takes the word elementary out of a contribution.

### ✍️ Rewritten abstract

> What must preference training see before a model follows a rewritten safety contract? We show that it must see contrast. When each request is trained under two contracts with opposite preferences, swapping the contract moves Llama-3.1-8B's refusal rate by +0.50; one contract at matched steps moves it by less than a tenth of that, and the pattern repeats on Qwen3 from 0.6B to 14B. A short proof explains why: with separate parameters per contract, the loss contains no term for a contrast that the data lacks. The contrast need not carry meaning. Two office notes that never mention safety open a switch just as large, while only real contracts carry it to new safety-first wordings. We also explain why models trained on one contract once looked switchable: loading an adapter without its parent and counting refusal phrases each inflate the score, and together they make most of it. Six checks, run with one command, catch both errors in any adapter. On ECLIPTICA-30K, our benchmark of 100 contract types on ten axes, safety-trained models follow contracts on no axis beyond +0.05, while prompted models follow all ten. The trained switch still refuses most safe requests under its strict contract, which makes selectivity the next training objective.

---

# PART 7. Plan

## 7A. Short term, before Tue Jan 5, 3:59 AM PST

| # | Change | Kind | Closes | What to cut |
|---|---|---|---|---|
| A1 | Bodily-harm split for all three seeds of the two-contract control, rewrite p6 | re-analysis of stored labels | rows 2, 15, error E1 | same paragraph |
| A2 | Novelty sentence in the introduction and the rewritten abstract | writing | row 24 | the DPO ranking clause, p1 |
| A3 | Gap against safe refusals for the start model, 10×, 30× and the helpful-safe runs | re-analysis of Tables A3 and A28 | rows 7, 40, 1 | decoding paragraph, p8 |
| A4 | Matched one-contract data in Figures 3 and 4, scoped sentences (E2, E3, E6, E7, E8, E12) | re-analysis and writing | claims wider than evidence | nothing |
| A5 | Main judge's agreement with people, 27B points in Figure 4 | writing, Tables A22 and A31 | rows 10, 38 | Gemma sentence, p7 |
| A6 | Trained-pair column for the two notes in Table 1, one line with ten-axis numbers | re-analysis | rows 32, E10 | regulatory column |
| A7 | Third-person citation, CITA paths renamed | writing | rows 29, 47 | footnote 1 |
| A8 | Absolute learning rate and cost in the setup | writing, Table A10 | rows 8, 22 | nothing |
| A9 | Two definitions at the start of Section 3, Section 6 merged to about ten paragraphs | writing | rows 43, 44 | sponsor and override paragraph to the appendix |
| A10 | Missing citations | writing | rows 18, 42 | none |

## 7B. Long term

| # | Experiment | Answers | Positive | Negative | Inconclusive |
|---|---|---|---|---|---|
| B1 | Two contracts plus graded safe and unsafe rows, DPO at 10× and 30×, Llama-3.1-8B and Qwen3-8B, three seeds | rows 7, 40 | a usable, selective switch: main-conference paper | selectivity needs another objective | keep as open challenge |
| B2 | 2, 8, 32 and 100 training contracts from ECLIPTICA-30K, Llama-3.1-8B, three seeds | rows 32, 33 | a curve from contrast count to reach | reach needs meaning, not number | more axes |
| B3 | One and two contracts on three non-safety axes (stance, format, audience), Llama-3.1-8B and Qwen3-8B, three seeds | rows 24, 38 | contrast is a general law | the law is about refusal only | report per axis |
| B4 | Probes and patching on the two-notes and real-contract models | row 28 | shows where meaning adds reach | surface association | describe only |
| B5 | Contract-specific human labels for 500 requests | rows 6, 10, 12 | adherence can be claimed | refusal shift is not adherence | keep the narrow claim |
| B6 | The six checks on agents with tools | rows 37, 40 | the gate is tested | the gate needs redesign | report the coverage |
