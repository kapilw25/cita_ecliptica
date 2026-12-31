# 📋 NLP checklist: paste-in answers

- 🔗 [Open the checklist](https://openreview.net/invitation?id=aclweb.org%2FACL%2FARR%2F2027%2FJanuary%2FSubmission7849%2F-%2FResponsible_NLP_Checklist)
- ⏰ Due Thu Jan 7 2027, 3:59 AM PST
- 👤 D2 to D5 need facts from the owner
- ⚠️ Match each box by its question; the form is newer than ARR's public guide

## ✅ A1: Yes

```text
See the unnumbered section Ethical Considerations after the conclusion (page 9). It covers who can switch a model's safety behavior, the safeguards we did not test, and the harmful requests we reuse. Limitations adds that the trained switch over-refuses safe requests.
```

## ✅ B1: Yes

```text
Section 5 (Setup) cites the main models and datasets we use, including Llama-3.1, PKU-SafeRLHF, XSTest and Llama Guard 3. Section 7 and Appendix Table A12 cite related test sets.
```

## ❌ B2: No

```text
The paper does not list licenses. PKU-SafeRLHF and AlpacaEval: CC BY-NC 4.0. XSTest: CC BY 4.0. Llama 3.1: Llama 3.1 Community License. Qwen2.5-7B, Qwen3-8B and Mistral-7B: Apache 2.0. Our ECLIPTICA-30K: CC BY 4.0, stated in its README.
```

## ✅ B3: Yes

```text
Section 5, Limitations and Ethical Considerations. We use PKU-SafeRLHF, a public safety research dataset, only for non-commercial safety research. ECLIPTICA-30K is meant for evaluation. Our trained models are research controls, not products.
```

## ❌ B4: No

```text
We state in Ethical Considerations that the PKU-SafeRLHF requests are harmful by design. We did not screen that public dataset for personal data. A script found no e-mail addresses or phone numbers in our 300 ECLIPTICA-30K questions.
```

## ✅ B5: Yes

```text
Section 5 and Appendix Tables A6, A9 and A12 describe ECLIPTICA-30K: topics, axes and settings. Its README in the Data archive documents every field. Appendix Table A26 prints every contract in full.
```

## ✅ B6: Yes

```text
Section 5 gives the number of prompts in each training and evaluation set. Appendix Table A5 reports the overlap between training and evaluation prompts, and Table A6 the ECLIPTICA-30K counts by category.
```

## ✅ B7: Yes

```text
Three human raters checked our LLM judges on 763 answers (Appendix Tables A30 and A31), and two judges score the main results. Training refusals came from a model and were checked by a script, not people. No speaker checked the Spanish, German and Thai translations (Limitations).
```

## ❌ D1: No

```text
The captions of Appendix Tables A30 and A31 give the yes/no questions in short form and say what the raters saw. The paper does not print the full text of the rating page.
```

## ✅ E1: Yes

```text
We used an AI assistant (Claude Code) to write and debug code, run experiments, make tables and figures, search literature, and draft and edit text. The authors set the questions, checked the results and take full responsibility. LLM judges are part of the method (Table A33).
```
