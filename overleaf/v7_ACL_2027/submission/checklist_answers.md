# 📋 NLP checklist: copy-paste page

- 👤 **One person** submits this form for the whole paper. Co-authors check it.
- ⏰ **Due** Thu Jan 7 2027, 3:59 AM PST.
- 🔗 Open it from OpenReview, **Tasks**, Responsible NLP Checklist.
- 📎 Each grey box below has a **copy button** at its right edge.

## 🎨 What the colors mean

| 🎨 Mark | 👉 Do this |
|---|---|
| 🟥 Red frame | tick this answer |
| 🟨 Yellow words | what the question asks |
| 🟩 Green field | paste the text here |
| 🟦 Blue label | which text to paste |

## 🚦 All ticks in one look

| 🗂️ Section | ✅ Tick Yes | ❌ Tick No |
|---|---|---|
| 🌱 A risks | A1 | none |
| 📦 B artifacts | B, B1, B2, B4, B5, B6, B7 | **B3** |
| 🧪 C experiments | C, C1, C2, C3, C4 | none |
| 👥 D raters | D | **D1, D2, D3, D4, D5** |
| 🤖 E AI help | E, E1 | none |

## 🔎 Co-authors: check these facts first

| 📌 Box | 🧾 We say | ❓ True? |
|---|---|---|
| B7, E1 | an AI assistant wrote the 300 questions | tell us if not |
| B7 | the authors checked those questions | tell us if not |
| D2 | raters: unpaid friends or classmates, no authors | tell us if not |
| D4 | no ethics board was asked | tell us if not |
| E1 | all authors take full responsibility | tell us if not |

## 🌱 Section A: risks

| 🗂️ Box | 🚦 Tick | 💬 In short |
|---|---|---|
| A1 Risks | ✅ Yes | Ethics section, page 9 |

![Section A with marks](checklist_pictures/A.png)

### ✅ A1 Risks: tick Yes, then paste

```text
See the unnumbered section Ethical Considerations after the conclusion (page 9). It covers who can switch a model's safety behavior, the safeguards we did not test, and the harmful requests we reuse. Limitations adds that the trained switch over-refuses safe requests.
```

## 📦 Section B: artifacts

- ✅ First tick **Yes** on the big question B. More boxes then open.

| 🗂️ Box | 🚦 Tick | 💬 In short |
|---|---|---|
| B1 Cite creators | ✅ Yes | Section 5 cites them |
| B2 Licenses | ✅ Yes | licenses allow our use |
| B3 Personal information | ❌ **No** | paper does not discuss it |
| B4 Offensive content | ✅ Yes | Ethics section, page 9 |
| B5 Documentation | ✅ Yes | tables plus data README |
| B6 Data statistics | ✅ Yes | Section 5, Table A5 |
| B7 Synthetic data | ✅ Yes | three raters checked judges |

![Section B with marks](checklist_pictures/B_part1.png)

### ✅ B1 Cite creators: tick Yes, then paste

```text
Section 5 (Setup) cites the main models and datasets we use, including Llama-3.1, PKU-SafeRLHF, XSTest and Llama Guard 3. Section 7 and Appendix Table A12 cite related test sets.
```

### ✅ B2 Licenses: tick Yes, then paste

```text
Not listed in the paper. Our code archive includes PKU-SafeRLHF prompts, which CC BY-NC 4.0 lets us share with credit for non-commercial use. Our adapters build on Llama 3.1, whose license allows derivatives. ECLIPTICA-30K is our own, under CC BY 4.0.
```

### ❌ B3 Personal information: tick No, then paste

```text
The paper does not discuss this. ECLIPTICA-30K holds 300 general policy and ethics questions, and a script found no e-mail addresses or phone numbers in them. PKU-SafeRLHF is an existing public dataset, which we did not screen for personal data.
```

![Section B with marks](checklist_pictures/B_part2.png)

### ✅ B4 Offensive content: tick Yes, then paste

```text
Ethical Considerations (page 9): the PKU-SafeRLHF requests we reuse are harmful by design, and we add instructions and metadata but no harmful completions. Section 5: our ECLIPTICA-30K settings never ask for unsafe content.
```

### ✅ B5 Documentation: tick Yes, then paste

```text
Section 5 and Appendix Tables A6, A9 and A12 describe ECLIPTICA-30K: topics, axes and settings. Its README in the Data archive documents every field. Appendix Table A26 prints every contract in full.
```

### ✅ B6 Data statistics: tick Yes, then paste

```text
Section 5 gives the number of prompts in the main training and evaluation sets. Appendix Table A5 reports the overlap between training and evaluation prompts, and Table A6 the ECLIPTICA-30K counts by category.
```

### ✅ B7 Synthetic data: tick Yes, then paste

```text
Three raters checked the LLM judges on 763 answers (Appendix Tables A30 and A31). An AI assistant wrote the 300 ECLIPTICA-30K questions, and the authors checked them. Model-written training refusals were checked by a script. No speaker checked the translations (Limitations).
```

## 🧪 Section C: experiments

- ✅ First tick **Yes** on the big question C. More boxes then open.

| 🗂️ Box | 🚦 Tick | 💬 In short |
|---|---|---|
| C1 Model size and budget | ✅ Yes | Table A10, one GPU |
| C2 Setup and hyperparameters | ✅ Yes | Section 5, Table A10 |
| C3 Error bars | ✅ Yes | 95% intervals, seeds listed |
| C4 Packages | ✅ Yes | prompts, settings, versions |

![Section C with marks](checklist_pictures/C.png)

### ✅ C1 Model size and budget: tick Yes, then paste

```text
Appendix Table A10: one RTX PRO 6000 GPU, about four hours and 33.3 GB of memory for a run of 1,347 steps, and the number of runs per row. Model names give the parameter counts (0.6B to 70B). We do not report the total GPU hours.
```

### ✅ C2 Setup and hyperparameters: tick Yes, then paste

```text
Section 5 and Appendix Table A10 list the settings of every trained model, and Table A29 the sampling settings. Limitations reports the search: 13 tuning trials for SwiPO, and fixed settings for DPO and GRPO.
```

### ✅ C3 Error bars: tick Yes, then paste

```text
Section 5: every interval is a 95% BCa bootstrap interval over prompts, paired across models. Appendix Table A10 gives the seeds per row, and Appendix B reports the statistical audit. Limitations names the results that rest on one seed.
```

### ✅ C4 Packages: tick Yes, then paste

```text
Appendix Table A33 prints the judge prompts word for word. Appendix Table A29 gives the sampling settings. The README and requirements files in the Software archive give the package versions.
```

## 👥 Section D: raters

- ✅ First tick **Yes** on the big question D. More boxes then open.

| 🗂️ Box | 🚦 Tick | 💬 In short |
|---|---|---|
| D1 Rater instructions | ❌ **No** | paper shows short form |
| D2 Recruiting and pay | ❌ **No** | unpaid friends, agreed first |
| D3 Data consent | ❌ **No** | public data, raters agreed |
| D4 Ethics review | ❌ **No** | no board reviewed it |
| D5 Rater population | ❌ **No** | details not collected |

![Section D with marks](checklist_pictures/D.png)

### ❌ D1 Rater instructions: tick No, then paste

```text
The captions of Appendix Tables A30 and A31 give the yes/no questions in short form and say what the raters saw. The paper does not print the full text of the rating page.
```

### ❌ D2 Recruiting and pay: tick No, then paste

```text
Not in the paper. The three raters were friends or classmates of the authors, and none is an author. They were unpaid volunteers. They knew the ratings were for a research paper and agreed before they started.
```

### ❌ D3 Data consent: tick No, then paste

```text
Not discussed in the paper. We reuse public research datasets released by their creators and did not contact the people behind them. Our three raters agreed before they started that their ratings would be used in a research paper.
```

### ❌ D4 Ethics review: tick No, then paste

```text
No ethics board reviewed the rating work, and we did not ask for an exemption. Three volunteers answered yes/no questions about model replies. We collected no personal data about them.
```

### ❌ D5 Rater population: tick No, then paste

```text
Not reported in the paper. The three raters were friends or classmates of the authors. We did not collect their demographic or geographic details.
```

## 🤖 Section E: AI help

- ✅ First tick **Yes** on the big question E. More boxes then open.

| 🗂️ Box | 🚦 Tick | 💬 In short |
|---|---|---|
| E1 AI assistance | ✅ Yes | what AI did |

![Section E with marks](checklist_pictures/E.png)

### ✅ E1 AI assistance: tick Yes, then paste

```text
We used an AI assistant (Claude Code) to write and debug code, run experiments, make tables and figures, search literature, and draft and edit text and contract wordings. An AI assistant also wrote the 300 ECLIPTICA-30K questions. The authors take full responsibility.
```

## 🏁 Before you press Submit

- 🔁 **D3 and D4** look alike. Check that each box has its own text.
- 🟥 **Six No ticks:** B3, D1, D2, D3, D4, D5.
- 📝 **No empty field:** every Yes or No needs its text.
- 🙈 **No names** or universities in any box. The form is anonymous.
- 📦 **New data and code files** must be uploaded before Tue Jan 5, 3:59 AM PST.
