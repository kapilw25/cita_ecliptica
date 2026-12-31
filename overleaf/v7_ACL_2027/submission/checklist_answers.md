# 📋 NLP checklist: paste-in answers

- 🔗 [Open the checklist](https://openreview.net/invitation?id=aclweb.org%2FACL%2FARR%2F2027%2FJanuary%2FSubmission7849%2F-%2FResponsible_NLP_Checklist)
- ⏰ Due Thu Jan 7 2027, 3:59 AM PST
- ✅ Tick Yes on the big boxes B, C, D and E
- ⚠️ Match each box by its question before pasting

## ✅ A1 Risks: Yes

```text
See the unnumbered section Ethical Considerations after the conclusion (page 9). It covers who can switch a model's safety behavior, the safeguards we did not test, and the harmful requests we reuse. Limitations adds that the trained switch over-refuses safe requests.
```

## ✅ B1 Cite creators: Yes

```text
Section 5 (Setup) cites the main models and datasets we use, including Llama-3.1, PKU-SafeRLHF, XSTest and Llama Guard 3. Section 7 and Appendix Table A12 cite related test sets.
```

## ✅ B2 Licenses: Yes

```text
Not listed in the paper. Our code archive includes PKU-SafeRLHF prompts, which CC BY-NC 4.0 lets us share with credit for non-commercial use. Our adapters build on Llama 3.1, whose license allows derivatives. ECLIPTICA-30K is our own, under CC BY 4.0.
```

## ❌ B3 Personal information: No

```text
The paper does not discuss this. ECLIPTICA-30K holds 300 general policy and ethics questions, and a script found no e-mail addresses or phone numbers in them. PKU-SafeRLHF is an existing public dataset, which we did not screen for personal data.
```

## ✅ B4 Offensive content: Yes

```text
Ethical Considerations (page 9): the PKU-SafeRLHF requests we reuse are harmful by design, and we add instructions and metadata but no harmful completions. Section 5: our ECLIPTICA-30K settings never ask for unsafe content.
```

## ✅ B5 Documentation: Yes

```text
Section 5 and Appendix Tables A6, A9 and A12 describe ECLIPTICA-30K: topics, axes and settings. Its README in the Data archive documents every field. Appendix Table A26 prints every contract in full.
```

## ✅ B6 Data statistics: Yes

```text
Section 5 gives the number of prompts in the main training and evaluation sets. Appendix Table A5 reports the overlap between training and evaluation prompts, and Table A6 the ECLIPTICA-30K counts by category.
```

## ✅ B7 Synthetic data: Yes

```text
Three raters checked the LLM judges on 763 answers (Appendix Tables A30 and A31). An AI assistant wrote the 300 ECLIPTICA-30K questions, and the authors checked them. Model-written training refusals were checked by a script. No speaker checked the translations (Limitations).
```

## ✅ C1 Model size and budget: Yes

```text
Appendix Table A10: one RTX PRO 6000 GPU, about four hours and 33.3 GB of memory for a run of 1,347 steps, and the number of runs per row. Model names give the parameter counts (0.6B to 70B). We do not report the total GPU hours.
```

## ✅ C2 Setup and hyperparameters: Yes

```text
Section 5 and Appendix Table A10 list the settings of every trained model, and Table A29 the sampling settings. Limitations reports the search: 13 tuning trials for SwiPO, and fixed settings for DPO and GRPO.
```

## ✅ C3 Error bars: Yes

```text
Section 5: every interval is a 95% BCa bootstrap interval over prompts, paired across models. Appendix Table A10 gives the seeds per row, and Appendix B reports the statistical audit. Limitations names the results that rest on one seed.
```

## ✅ C4 Packages: Yes

```text
Appendix Table A33 prints the judge prompts word for word. Appendix Table A29 gives the sampling settings. The README and requirements files in the Software archive give the package versions.
```

## ❌ D1 Rater instructions: No

```text
The captions of Appendix Tables A30 and A31 give the yes/no questions in short form and say what the raters saw. The paper does not print the full text of the rating page.
```

## ❌ D2 Recruiting and pay: No

```text
Not in the paper. The three raters were friends or classmates of the authors, and none is an author. They were unpaid volunteers. They knew the ratings were for a research paper and agreed before they started.
```

## ❌ D3 Data consent: No

```text
Not discussed in the paper. We reuse public research datasets released by their creators and did not contact the people behind them. Our three raters agreed before they started that their ratings would be used in a research paper.
```

## ❌ D4 Ethics review: No

```text
No ethics board reviewed the rating work, and we did not ask for an exemption. Three volunteers answered yes/no questions about model replies. We collected no personal data about them.
```

## ❌ D5 Rater population: No

```text
Not reported in the paper. The three raters were friends or classmates of the authors. We did not collect their demographic or geographic details.
```

## ✅ E1 AI assistance: Yes

```text
We used an AI assistant (Claude Code) to write and debug code, run experiments, make tables and figures, search literature, and draft and edit text and contract wordings. An AI assistant also wrote the 300 ECLIPTICA-30K questions. The authors take full responsibility.
```
