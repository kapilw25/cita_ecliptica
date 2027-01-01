# 📋 Lessons from 21 other papers

## 🧭 Research direction

- 🔍 **Diagnostic evaluation** →
- 🧮 **Mathematical characterization** →
- 📚 **Validated dataset & benchmark** →
- 🧪 **Controlled training interventions**

| 🔖 Mark | 🧩 Meaning |
|---|---|
| ❌ 3 | rejected papers told this |
| ✅ 2 | papers accepted anyway |
| 🟢 🟡 🔵 🔴 ⚪ | done, partly, queued, open, dropped |

- 📌 Open work sits in [our main list](../TODOs.md#-open-tasks).

## 🎯 Claims and novelty

![Do we say only what we showed, and is it new?](visuals/TODOs/01_claims.png)

<details>
<summary>📋 2 lessons</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **L1** Claim wider than the evidence (❌ 3, ✅ 2) | 🟡 Narrow the claims | 🟡 Title as a question, five sentences narrowed (N15), one left (N27) | ✍️ CPU |
| **L5** Little is new (❌ 4, ✅ 1) | 🟡 Add something new | 🟡 Finding first (N12), credits (N3), related work (N24), simple math (N23), reply lines (N30) | ✍️ CPU 👤 owner |

</details>

## 📚 Benchmark and scoring

![Who chose the test questions, and who checks the judge?](visuals/TODOs/02_benchmark.png)

<details>
<summary>📋 6 lessons</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **L2** No rule for building the test set (❌ 3, ✅ 1) | 🟡 A standard for what is fair | 🟡 Type choice (N16), benchmark map (N22), real prompts (N33), all questions (G45) | 🖥️ GPU ✍️ CPU |
| **L4** Judge weakly checked by people (❌ 3, ✅ 2) | 🟡 More human labels | 🟡 Raters (H1, H2, H3, H4), 27B judge (G33), third judge (G42), disagreements (N34) | 🖥️ GPU ✍️ CPU |
| **L7** Score too coarse (❌ 3, ✅ 1) | 🟢 Show why a model fails | 🟢 Selectivity (G3), right action (R18), harm (R19), two counts (N18) | ✅ done |
| **L10** No switch without training (❌ 2, ✅ 2) | 🟢 A guard or steering baseline | 🟢 Guard model and steering (G35) | ✅ done |
| **L11** Only averages (❌ 4) | 🟢 Rows behind the averages | 🟢 Tables per setting and harm type (N20) | ✅ done |
| **L14** Other causes not ruled out (❌ 2, ✅ 1) | 🟢 Train on nonsense text | 🟢 Notes with no meaning, two models (G36, G41) | ✅ done |

</details>

## 💬 Scope

![Does the switch survive a longer chat?](visuals/TODOs/03_scope.png)

<details>
<summary>📋 3 lessons</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **L8** One turn only (❌ 2, ✅ 0) | 🟡 Longer chats | 🟡 One to ten turns (G25), in the text (N13), live user (G46) | 🖥️ GPU |
| **L9** Nobody argues back (❌ 3, ✅ 2) | 🟢 A turn that objects | 🟢 User argues, contract swapped (G34) | ✅ done |
| **L13** One kind of instruction (❌ 2) | 🟢 An instruction-following benchmark | 🟢 IFEval (G27), style switch (G39), all ten axes (G40) | ✅ done |

</details>

## ✍️ Use and readability

![Can a reader follow the paper and act on it?](visuals/TODOs/04_use.png)

<details>
<summary>📋 3 lessons</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **L3** No advice for practice (❌ 4, ✅ 1) | 🟡 Concrete guidance | 🟡 What to do when a check fails (N17), one command (N31), safer switch (G47) | 🖥️ GPU ✍️ CPU |
| **L6** Hard to read (❌ 2, ✅ 2) | 🟡 Fill gaps, define terms | 🟡 Cells filled, terms defined (N11, N19), XSTest (G32), appendix guide (N35) | ✍️ CPU |
| **L12** Contracts and prompts not printed (❌ 3, ✅ 3) | 🟢 Print them | 🟢 Appendix page (N21), code link (N6b) | ✅ done |

</details>

- 🔁 [Our MultiRobust reviewer](../AAAI_2027_Workshop_MultiRobust_review.md) also raised L8 and L13; both are done.
- 🗄️ [Full old page](https://github.com/kapilw25/cita_ecliptica/blob/e8b1b957/overleaf/official_review/other_papers/TODOs.md) holds every reviewer quote.
- 📄 [The 21 papers](accept_reject.md)
