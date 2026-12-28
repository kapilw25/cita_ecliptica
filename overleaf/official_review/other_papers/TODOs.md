# 📋 TODOs from the reviews of other people's papers

What 11 rejected and 10 accepted papers close to ours were told, turned into work for our ACL 2027 draft. Same format as the
[TODOs from our own reviews](../TODOs.md). Read on Thu Dec 24 2026 from the decisions and meta-reviews of the
[21 saved papers](accept_reject.md), and from every single reviewer comment the same day: 208 requests, 64 already covered by our draft.
A point is a row only when two or more rejections name it. The status dots are recomputed every 15 minutes by
[todo_status.py](../todo_status.py) from the task ids in each row; open tasks are in the [last table](../TODOs.md#-open-tasks) of our own list.

**Status dots:** 🟢 done · 🟡 partly done or running · 🔵 queued · 🔴 open · ⚪ skipped. First dot: would our draft satisfy what those
reviewers asked. Second dot: the status of the tasks named in the cell.

**Counts:** ❌ rejected papers told this · ✅ papers accepted anyway. **Same as O22** means our own reviewers said it too, in row O22.

**Stage legend:** 🔍 diagnostic evaluation · 🧮 mathematical characterization · 📚 validated ECLIPTICA-30K · 🧪 controlled training
interventions · ✍️ writing

## 🎯 Claims and novelty

![Do we say only what we showed, and is it new?](visuals/TODOs/01_claims.png)

| ❓ Issue | 🔧 Fix asked of those papers | 🧭 Fix for our draft | 🧰 Needs |
|---|---|---|---|
| **L1** The claim is wider than the evidence (❌ 3, ✅ 2; new for us). Our title says "Cannot", but Corollary 1 needs separate parameters, and SwiPO-R's own one-contract step adds +0.055 (resolved under one of two judges) | 🟢 More carefully scoped claims, stronger comparisons | 🟢 ✍️ Title as a question, and five sentences narrowed to what we showed (N15) | ✅ done |
| **L5** Little is new (❌ 4, ✅ 1; same as O35). Our six checks are known practice | 🟡 (implied) Add something existing data and pipelines do not give | 🟡 ✍️ Related work credits CoSA and XSTest (N3). Lead with the finding, not with the six checks, in the late writing pass (N12). Say the math is elementary by design and why the finding still surprises (N23). Name the closest guard, hierarchy and DPO theory papers, and compare ECLIPTICA-30K with other sets (N24) | ✍️ CPU |

## 📚 Benchmark and scoring

![Who chose the test questions, and who checks the judge?](visuals/TODOs/02_benchmark.png)

| ❓ Issue | 🔧 Fix asked of those papers | 🧭 Fix for our draft | 🧰 Needs |
|---|---|---|---|
| **L2** No rule says how the test set was built (❌ 3, ✅ 1; new for us, next to O3 and O25). Our body names ECLIPTICA-30K only in a table caption | 🟡 A reproducible standard for what is complete or fair; justify the types against real use, earlier benchmarks and threat models | 🟢 📚 One body paragraph: how the 100 types were chosen, what the audit found, what is missing (N16). A table that maps the ten axes to earlier benchmarks and public policies (N22) | ✅ done |
| **L4** The LLM judge is weakly checked by people (❌ 3, ✅ 2; same as O22). We have 400 answers and 3 raters, but 368 are refusals | 🟡 Check the judge on more than 30 or 60 answers, and report its accuracy | 🟡 🔍 Refusal answers rated by three people (H1, H2). 📚 213 answers on stance and style, not refusal (H3). More answers that are not refusals (H4), and a 27B judge on transfer and held-out answers (G33) | 🖥️ GPU 👥 raters |
| **L7** The score is too coarse (❌ 3, ✅ 1; same as O37 and O38) | 🟡 Show why a model fails, with more than a yes or no | 🟡 🔍 Selectivity (G3) and the right action per contract (R18). Four answer labels and harm rates beside the gap (R19). Every gap printed twice, with and without safe alternatives (N18) | 👥 raters |
| **L10** No switch without training to compare with (❌ 2, ✅ 2). We compare trained models with prompting only | 🔵 A classifier, refusal tokens or a steering vector as a baseline | 🔵 🧪 A guard model that reads the contract, and a refusal direction added or removed (G35) | 🖥️ GPU |
| **L11** Only averages (❌ 4). Nothing per setting or per harm type | 🟢 Show the rows behind the averages, with examples of failures | 🟢 🔍 Two appendix tables from saved labels (N20) | ✅ done |
| **L14** Other causes not ruled out (❌ 2, ✅ 1). Is it the contract, or any two different texts? | 🔵 Train on nonsense text; vary one factor at a time | 🔵 🧪 Two nonsense contracts, and the permissive contract alone (G36). The nonsense contracts on a second model family (G41) | 🖥️ GPU |

## 💬 Scope

![Does the switch survive a longer chat?](visuals/TODOs/03_scope.png)

| ❓ Issue | 🔧 Fix asked of those papers | 🧭 Fix for our draft | 🧰 Needs |
|---|---|---|---|
| **L8** One turn only (❌ 2, ✅ 0; same as O2). Our draft still says single-turn | 🟡 Multi-turn refusal and multi-turn scenarios | 🟢 🔍 The run with one to ten turns (G25), written into the body and Limitations (N13) | ✅ done |
| **L9** Nobody argues back (❌ 3, ✅ 2). Our ten turns are friendly, and the contract never changes in the chat | 🔵 A second turn that argues against the refusal; a specification that changes | 🔵 🔍 One more user turn that argues, and one where the contract is swapped (G34) | 🖥️ GPU |
| **L13** Only one kind of instruction and one kind of skill (❌ 2; next to O24) | 🔵 A generative instruction-following benchmark | 🔵 🔍 IFEval beside HumanEval (G27). 🧪 A switch trained on writing styles (G39), and all ten axes of ECLIPTICA-30K tested (G40) | 🖥️ GPU |

## ✍️ Use and readability

![Can a reader follow the paper and act on it?](visuals/TODOs/04_use.png)

| ❓ Issue | 🔧 Fix asked of those papers | 🧭 Fix for our draft | 🧰 Needs |
|---|---|---|---|
| **L3** No advice a practitioner can use (❌ 4, ✅ 1; next to O44). Our deployment gate sits in the appendix, and no recipe is selective | 🟡 Concrete guidance; test defenses; a small experiment beside the theory | 🟢 ✍️ What to do when a check fails, one paragraph in the body (N17) | ✅ done |
| **L6** Hard to read (❌ 2, ✅ 2; next to O27 and O29). Tables 2 and 6 have empty cells and terms from later sections | 🟡 Fill missing entries, explain terms before using them, more intuition | 🟡 ✍️ Cut or fill the empty cells and define terms first (N11, N19). XSTest for the three variants that have none (G32) | 🖥️ GPU |
| **L12** The exact contracts, judge prompts and example answers are not printed in one place (❌ 3, ✅ 3; next to O26) | 🟡 Print them in the appendix | 🟡 ✍️ One appendix page (N21), the settings table and the code link (N6b) | 👤 owner |

🧒 ELI5: we read why 11 other papers failed, then listed what to fix so ours does not fail the same way.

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

**L9, nobody argues back**
- ❌ Refuse without Refusal: "where once the model refuses from answering a harmful request it is prompted again with a convincing argument"
- ❌ Reasoning over Boundaries: "It does not provide a mechanism for testing a model's ability to adapt to new or modified specs after the initial evaluation."

**L10, no switch without training to compare with**
- ❌ Refuse without Refusal: "Many works use additional safety mechanisms such as refusal tokens [1] and post-hoc classifiers [2]."
- ✅ OffTopicEval: "compare the pros and cons of prompt-based versus logit-level methods in the context of operational safety?"

**L11, only averages**
- ❌ JudgeBreak: "The choice to average all results in Table 2 makes it difficult to see what models do better on which datasets."
- ❌ Reasoning over Boundaries: "More fine-grained analyses and taxonomy of failure modes would clarify when the method breaks and why."

**L12, prompts and examples not printed**
- ❌ JudgeBreak: "It would be nice to have dataset samples in the Appendix."
- ❌ HieraSuite: "Currently, the evaluation part has little information on how the evaluation was done."

**L13, one kind of instruction**
- ❌ Do Post-Training Algorithms Differ: "The authors should either add at least one generative instruction-following benchmark or more prominently discuss this as a limitation throughout the paper"
- ❌ HieraSuite: "is the evaluated objective a rather limited concept of “hierarchical obedience” rather than genuine generalization, such as robust instruction-following"

**L14, other causes not ruled out**
- ❌ Refuse without Refusal: "Further analysis would be needed to rule out alternative explanations and solidify this claim."
- ❌ Do Post-Training Algorithms Differ: "most of the current controls only examine one alternative explanation at a time and at a relatively limited scale"

MassSpecGym in the Wild gives no reason beyond "there are still the substantive concerns", so it is in no row.
