# 🎓 What 11 rejections and 10 acceptances teach our ACL 2027 draft

Read on Thu Dec 24 2026 from the decisions and meta-reviews of the [21 saved papers](accept_reject.md), against the ACL draft PDF of that
day. A point is listed only when two or more rejections name it. The other reviewer comments were not read line by line yet.
Nothing in the draft was changed: the owner picks.

**Legend:** 🔴 true of our draft · 🟡 partly true · 🟢 already met. The two number columns count papers.

| # | 📌 Point | ❌ Rejected | ✅ Accepted anyway | 🪞 Our draft | 🔧 Fix |
|---|---|---|---|---|---|
| L1 | 🎯 The claim is wider than the evidence | 3 | 2 | 🔴 The title says "Cannot", but Corollary 1 needs separate parameters, and SwiPO-R's own one-contract step adds +0.055 (resolved under one of two judges) | Narrow the title and the first claim |
| L2 | 📚 No rule says how the test set was built | 3 | 1 | 🔴 The body names ECLIPTICA-30K only in a table caption | One body paragraph: how the 100 types were chosen, what is missing |
| L3 | 🧭 No advice a practitioner can use | 4 | 1 | 🟡 The deployment gate sits in the appendix, and no recipe is selective | Show the gate's main rows in the body |
| L4 | 🧑‍⚖️ The LLM judge is weakly checked by people | 3 | 2 | 🟡 400 answers, 3 raters, but 368 are refusals | Finish H3: 213 answers rated on stance and style, not refusal |
| L5 | 🆕 Little is new | 4 | 1 | 🟡 The checks are known practice (row O35) | Lead with the finding, not with the six checks |
| L6 | 📖 Hard to read | 2 | 2 | 🟡 Tables 2 and 6 have empty cells and terms from later sections | Cut or fill the empty cells, define terms first |
| L7 | 📏 The score is too coarse | 3 | 1 | 🟢 Four labels, harm and selectivity are reported | None |
| L8 | 💬 One turn only | 2 | 0 | 🟡 The 10-turn run is done, but the draft still says single-turn | Add the result to the body (N13) |

🧒 ELI5: we read why 11 other papers failed, then checked which of those reasons fit our own paper.

## 🔎 What separates the two piles

- The accepted papers had many of the same weaknesses. In at least 6 of the 10 the chair says the rebuttal or the discussion fixed most of them.
- SudoBench had scores of 4, 3, 4, 3 and got in: its authors added a stricter metric, a second domain and a spoofing test in the rebuttal.
- "Enforcing Axioms" had no experiments and got in as "a borderline paper". The two theory papers with a weak link to practice did not.
- So L1 and L2 come first before Jan 4: both need only writing, and both rejected papers of our benchmark stage name L2.

## 🗣️ The quotes

**L1, claim wider than the evidence**
- ❌ Do Post-Training Algorithms Differ: "The paper, however, over-claims relative to its evidence."
- ❌ Reference-Specific Unlearning: "a revision with more carefully scoped claims and stronger empirical comparisons would considerably strengthen its contribution"
- ❌ Refuse without Refusal: "the bar is high when it comes to demonstrating that this simple approach is in fact universally reliable"
- ✅ Safety Mirage: "it is still quite limited and not further addressed"
- ✅ Are LLM Safety Judges Policy-Invariant: "small scale of experiments (small sample size, small number of datasets and models)"

**L2, no rule for how the test set was built**
- ❌ Reasoning over Boundaries: "it must have a reproducible standard for what constitutes a "complete" or "fair" specification"
- ❌ IH-Benchmark: "44 family taxonomy is not fully justified w.r.t. real world, prior benchmarks, threat models"
- ❌ HieraSuite: "It is not clear why synthetic data creation is needed"
- ✅ Models That Know: "It'd also be good to see how ecologically valid the synthetic evaluation documents are."

**L3, no advice a practitioner can use**
- ❌ On Monotonicity: "it is indeed not clear what this theoretical analysis suggests for the design of new algorithms"
- ❌ Provable Guarantees: "does not translate into concrete guidance or demonstrable advantages for practitioners"
- ❌ IH-Benchmark: "no defenses evaluated - limits the guidance of the benchmark towards mitigation"
- ❌ Reference-Specific Unlearning: "the proposed method cannot serve as a practical benchmark"
- ✅ Enforcing Axioms: "It would be important to include even  a small-scale empirical study to validate the analysis."

**L4, the LLM judge is weakly checked by people**
- ❌ Reasoning over Boundaries: "High correlation between LLMs does not prove ground truth; it often proves shared bias."
- ❌ SpecEval: "a sample size of 60 is somewhat small"
- ❌ IH-Benchmark: "weak LLM judge validation"
- ✅ Models That Know: "The judge is validated on 30 samples, which is too small for such a central measurement"
- ✅ CultureRed: "Accuracy of the automated evaluator is not reported"

**L5, little is new**
- ❌ JudgeBreak: "it mainly aggregates existing datasets rather than contributing new ones"
- ❌ HieraSuite: "The training pipelines and the methodological framing seem to pre-exist."
- ❌ Reasoning over Boundaries: "similar iterative refinement ideas (like Self-Refine) have been explored previously"
- ❌ On Monotonicity: "monotonicity failure was already observed in several previous works"
- ✅ DynaGuard: "The novelty is incremental."

**L6, hard to read**
- ❌ JudgeBreak: "results buried in averaged tables and key terms introduced before they are explained"
- ❌ Do Post-Training Algorithms Differ: "fix presentation issues like inconsistent scale claims and missing entries"
- ✅ Why DPO is Misspecified: "simplifying the notation and providing more motivation and intuition"
- ✅ OffTopicEval: "Presentation (e.g., tables and formatting) could be improved for readability."

**L7, the score is too coarse**
- ❌ SpecEval: "the metric fails to isolate why a model fails"
- ❌ IH-Benchmark: "binary evaluation is too coarse and misses important information"
- ❌ Reference-Specific Unlearning: "ambiguous interpretation of scores"
- ✅ SudoBench: "Refusal metric too permissive."

**L8, one turn only**
- ❌ IH-Benchmark: "most scenarios are mostly single-task/single turn"
- ❌ Refuse without Refusal: "What about multi-turn refusal, which is something I hardly see in papers"

MassSpecGym in the Wild gives no reason beyond "there are still the substantive concerns", so it is in no row.
