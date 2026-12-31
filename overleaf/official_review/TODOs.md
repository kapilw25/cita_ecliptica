# 📋 SwiPO: open work for ACL 2027

## 🧭 Research direction

- 🔍 **Diagnostic evaluation** →
- 🧮 **Mathematical characterization** →
- 📚 **Validated dataset & benchmark** →
- 🧪 **Controlled training interventions**

⏰ **Due:** Tue Jan 5 2027, 3:59 AM PST

## 📌 Open tasks

| # | 📈 pp | 🧩 Task | ⏱️ Time | 🚦 Status |
|---|---|---|---|---|
| N12 | +3 to +6 | Late writing pass, 8 pages | 1 h | 🟡 ✍️ one last read |
| N10 | +2 to +4 | Answers to the March reviews: [32 concerns](../v7_ACL_2027/arr_resolution.md) | CPU | ✅ [answers PDF](../v7_ACL_2027/submission/arr_revisions.pdf) ready |
| N6b | +1 to +3 | Anonymous code as an [uploaded zip](../v7_ACL_2027/submission/code_anonymous.zip) | done | ✅ no link needed |
| H3 | +1 to +2 | Raters label 213 answers on the [rating page](https://claude.ai/artifact/KJQVLrW41FEfyPaZk9jeR3) | 50 min to 3 h each | ✅ 213 of 213, all three raters |
| N25 | 0 | arXiv version 3 upload | 10 min | 🟡 👤 Vinija uploads |
| N26 | 0 | MultiRobust final version, names added, due Sun Jan 24, 3:59 AM PST | 1 h | 🔴 👤 after ACL; one author registers |

- 📈 **pp** = my guess of extra acceptance chance; guesses overlap, never add them.
- 🚦 **Dots:** 🟢 done · 🟡 partly · 🔵 queued · 🔴 open · ⚪ dropped
- 👀 **First dot** = reviewer's ask met. **Second dot** = our tasks done.

## 🔍 Diagnostic evaluation

![Is the switch real, and do our checks catch fakes?](visuals/TODOs/01_diagnostic.png)

<details>
<summary>📋 21 reviewer points</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **O1** Only one model, one size | 🟡 Other families and sizes | 🟡 Qwen3, Mistral (G16), all prompted (G11), 70B prompted (G26), notes (G41). 70B training deferred (G20) | 🖥️ GPU |
| **O2** English only, one turn or one fixed chat, no tools | ⚪ Longer chats, tools, other languages | 🟢 Ten turns (G25), three languages (G28), user argues (G34), override (G17). Tools stay a limitation | ✅ done |
| **O6** Missing baselines | 🟡 SimPO, KTO, other safety methods | 🟢 SimPO, KTO (G15), CoSAlign (G8) | ✅ done |
| **O7** More than DPO plus a prompt? | 🟢 What training adds over prompting | 🟢 Prompted models in every table, factorial (G12), novelty text (N3) | ✅ done |
| **O16** Does it ignore the request? | 🟢 Scrambled and contract-only tests | 🟢 Swapped, contract-only and irrelevant requests (G2) | ✅ done |
| **O20** Helpful versus safe trade-off | 🟢 A trade-off analysis | 🟢 Compliance on safe and harmful requests (G3) | ✅ done |
| **O21** No jailbreak test | 🟢 Test strong attacks | 🟢 Override and jailbreak sets (G17) | ✅ done |
| **O22** Judges disagree, few human labels | 🟢 Balanced human check, agreement | 🟢 Raters (H1, H2, H3, H4), agreement (N9), 27B judge (G33) | ✅ done |
| **O23** One seed, no variance | 🟢 Several seeds | 🟢 Three seeds, 95% intervals (G5) | ✅ done |
| **O24** Capability cost unknown | 🟡 MMLU, GSM8K, HumanEval | 🟢 MMLU, GSM8K (G9), HumanEval, IFEval (G27) | ✅ done |
| **O30** DPO ignores the instruction | 🟢 State it as a finding | 🟢 Gap of every trained model reported (N7) | ✅ done |
| **O35** Checks already exist elsewhere | 🟢 Say what is new | 🟢 Credit CoSA and XSTest, claim the rest (N3) | ✅ done |
| **O36** Swap changed only the judge's input | 🟢 Change the model's input | 🟢 Fresh answers to swapped requests (R17) | ✅ done |
| **O37** Gap ignores the right action | 🟢 Ground truth per contract | 🟢 Right action scored per contract (R18) | ✅ done |
| **O38** Refusal is the only safety measure | 🟡 Score partial compliance and real harm | 🟡 Harm and partial answers (R19), two counts (N18), Llama Guard (G31) | 👥 raters |
| **O39** SwiPO-R parent gap missing | 🟢 Report the parent's gap | 🟢 Parent scored on the same prompts (R21) | ✅ done |
| **O40** Earlier evaluation never named | 🟢 Cite it, map each variant | 🟢 Cited, with a variant map (R20) | ✅ done |
| **O41** Numbers shift across tables | 🟢 Label every number's source | 🟢 Captions name checkpoint and prompts (R22) | ✅ done |
| **O42** PPO wording | 🟢 Say only what is seen | 🟢 "Zero weight update" everywhere (R23) | ✅ done |
| **O43** Is the loading problem common? | 🟡 Show how widespread | 🟢 Scan of 196 public adapters (R24) | ✅ done |
| **O44** No pass marks | 🟡 State minimum thresholds | 🟢 Thresholds stated (R25), tested on one API model (G30) | ✅ done |

</details>

## 🧮 Mathematical characterization

![Is the math well defined, and does it match how we train?](visuals/TODOs/02_math.png)

<details>
<summary>📋 6 reviewer points</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **O9** KL anchor not shown necessary | ⚪ KL ablation, joint sweep | 🟢 KL claim dropped, contract-wise loss tested on LLMs (G7) | ✅ done |
| **O10** Objective may be unbounded | 🟢 Say what prevents it | 🟢 Terms defined, bound stated (N7) | ✅ done |
| **O11** Theory thin for a math venue | ⚪ A deeper result | ⚪ 🧮 Tool for the diagnosis, not the contribution | ⚪ dropped |
| **O12** Gradient versus the AdamW step | 🟢 Analyze the real step | 🟢 Per-step AdamW test (G7) | ✅ done |
| **O14** Method names misread | 🟢 Clear names | 🟢 Both names spelled out (N7) | ✅ done |
| **O29** Geometry terms undefined | 🟢 Plain intuition, fixed captions | 🟢 Geometry dropped, captions fixed (N7, N11) | ✅ done |

</details>

## 📚 Validated benchmark

![Is the test set broad, fair and easy to rerun?](visuals/TODOs/03_benchmark.png)

<details>
<summary>📋 4 reviewer points</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **O3** Only 10 instruction types, contracts on one axis | 🟡 A broader set of types and axes | 🟢 100 types (G10), audit (N1), all ten axes (G40), style switch (G39) | ✅ done |
| **O4** Prompts from one source | 🟡 Coding, writing and tutoring | 🟢 Source corrected (N2), type table (N1), new domains (G29) | ✅ done |
| **O25** Types may carry query bias | 🟢 Show balance across categories | 🟢 Type by category table (N1), frozen splits (N6a) | ✅ done |
| **O26** Hard to reproduce | 🟡 Release code, settings, prompts, cost | 🟡 Settings printed, code link left (N6b) | 👤 owner |

</details>

## 🧪 Controlled training interventions

![Which training opens a switch, and at what cost?](visuals/TODOs/04_training.png)

<details>
<summary>📋 7 reviewer points</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **O5** Interference across many rules | 🟡 Test many instructions together | 🟢 One, two, four, eight contracts (G18), per-setting results (G10) | ✅ done |
| **O8** Switch not separated from training | 🟢 Isolate the switch | 🟢 Matched factorial (G12), seeds (G6), other models (G16) | ✅ done |
| **O13** Seeds repeat one try | 🟢 Seeds that differ | 🟢 Start and data order vary (G24) | ✅ done |
| **O15** Control refuses safe requests | 🟢 Show real conditional behavior | 🟢 Raw rates (G3, N9), helpful labels (G13), exception (G23) | ✅ done |
| **O17** Two contracts versus opposite labels | 🟢 Separate the two | 🟢 One contract with helpful labels (G13) | ✅ done |
| **O18** One rule, maybe ignored | 🟢 Train on two or more rules | 🟢 Two contracts, matched steps (G6, G12, G16) | ✅ done |
| **O19** Needs an unusually high rate | 🟢 Explain and test the 30× rate | 🟢 Two contracts at 10× (G21), factorial (G12) | ✅ done |

</details>

## ✅ Finished tasks

<details>
<summary>✅ 26 tasks</summary>

| # | 🧩 Task | 🚦 Status |
|---|---|---|
| H4 | Three raters label 150 answers | ✅ Dec 30 |
| G36 | Two notes with no meaning; permissive contract alone | ✅ Dec 28 |
| G39 | Switch between two writing styles | ✅ Dec 28 |
| G33 | 27B judge on unseen pairs | ✅ Dec 28 |
| G40 | Eight more ECLIPTICA-30K axes | ✅ Dec 28 |
| G41 | Notes with no meaning on Qwen3-8B | ✅ Dec 28 |
| G28 | Spanish, German and Thai | ✅ Dec 28 |
| G35 | Switch without training: guard model, steering | ✅ Dec 28 |
| G34 | User argues back; contract swapped | ✅ Dec 28 |
| G29 | Coding, writing and tutoring requests | ✅ Dec 28 |
| G31 | Llama Guard harm labels | ✅ Dec 28 |
| G37 | Empty cells of Table 1 | ✅ Dec 28 |
| G30 | Checks on one API chat model | ✅ Dec 28 |
| G27 | IFEval | ✅ Dec 28 |
| G32 | XSTest for fixed wording, four and eight contracts | ✅ Dec 28 |
| G38 | No dash left in any table | ✅ Dec 28 |
| N18 | Both refusal counts printed | ✅ Dec 24 |
| N19 | Empty table cells filled or dropped | ✅ Dec 24 |
| N20 | Tables per setting and harm type | ✅ Dec 24 |
| N21 | Contracts, judge prompts, examples printed | ✅ Dec 24 |
| N22 | Ten axes mapped to earlier benchmarks | ✅ Dec 24 |
| N23 | Math called elementary; symbols table | ✅ Dec 24 |
| N24 | Related work and dataset comparison | ✅ Dec 24 |
| N11 | Wide tables and undefined terms fixed | ✅ Dec 24 |
| N13 | 70B sentence in Limitations | ✅ Dec 24 |
| N14 | Harm rates on clean prompts | ✅ Dec 24 |

</details>

## 🔗 Links

| 📄 Page | 🧩 Holds |
|---|---|
| [Other papers](other_papers/TODOs.md) | 📚 lessons from 21 other papers |
| [Reviews](.) | 💬 every official review |
| [Full old list](https://github.com/kapilw25/cita_ecliptica/blob/e8b1b957/overleaf/official_review/TODOs.md) | 🗄️ long wording, writing fixes, dropped workshop points |
