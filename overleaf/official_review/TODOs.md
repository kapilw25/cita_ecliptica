# 📋 SwiPO: open work for ACL 2027

## 🧭 Research direction

- 🔍 **Diagnostic evaluation** →
- 🧮 **Mathematical characterization** →
- 📚 **Validated dataset & benchmark** →
- 🧪 **Controlled training interventions**

## 📌 Open tasks

- 🚨 **Risk** = number in the [rejection audit](rejection_audit.md).
- 📈 **pp** = my guess of extra acceptance chance; guesses overlap, never add them.
- ⏱️ **Time** = guess from the Dec 27 box logs, one GPU.
- 🙅 **No more human rating.** H1 to H4 were the last round.
- 🚦 **Dots:** 🟢 done · 🟡 partly · 🔵 queued · 🔴 open · ⚪ dropped
- 👀 **First dot** = reviewer's ask met. **Second dot** = our tasks done.

## 🖥️ GPU tasks

- 💬 **Reply to reviewers:** Sun Feb 14 to Thu Feb 18 2027 ([ARR dates](https://aclrollingreview.org/dates)).
- ⏰ **Goal:** into the paper by Tue Jan 5, 3:59 AM PST, else the reply.
- 🖥️ **GPU box** rented Sat Jan 2, 12:53 AM PST: at most $25, then deleted.
- 🥇 **Order:** most acceptance boost per GPU hour first.
- 🔎 **New on Sat Jan 2:** 27 reviews audited, added G51 to G56, N36 to N42.
- 🔴 **Open results** are red in the [red draft](../v7_ACL_2027/draft/acl_red.pdf).

| # | 🚨 Risk | 📈 pp | 🧩 Task | ⏱️ Time | 🚦 Status |
|---|---|---|---|---|---|
| G50 | 1 | 0 to +14 | Slower lessons, two kinds of safe answers: does the switch spare safe questions? | 8 h | 🟡 running, result Sat Jan 2, evening |
| G51 | 1 | +1 to +3 | Same lessons, starting from the chat model (Instruct) | 3 h | ⏳ queued |
| G52 | 1 | +1 to +2 | One rule with both labels: refuse harmful, help safe | 3 h | ⏳ queued |
| G53 | 6 | +1 to +2 | Our rule inside 100 real system prompts | 2 h | 🔴 next, code not written yet |
| G54 | 8 | +1 to +2 | Two more seeds at three Qwen3 sizes | 9 h | 🔴 next, code not written yet |
| G55 | 3 | 0 to +1 | Ask the grader in three other wordings | 1 h | 🔴 next, code not written yet |
| G56 | 1 | 0 to +1 | SimPO and KTO at the fast setting | 3 h | 🔴 only if box time is left |
| G47 | 1 | +2 to +4 | Train a switch that still answers safe questions, 3 seeds | 8 h | ✅ fewer safe refusals, still not selective |
| G42 | 3, 9 | +2 to +3 | Third big grader, new model family, on saved answers | 3 h | ✅ agrees with our best grader on 90% |
| G43 | 7 | +1 to +3 | 30× speed with 30 times fewer steps: is it speed? | 3 h | ✅ total training counts, not speed alone |
| G44 | 8 | +1 to +3 | Two-rule switch on Qwen3-14B, one seed | 7 h | ✅ two rules +0.51, one +0.04 |
| G48 | 4 | +1 to +3 | Score the broken public models that N32 finds | 2 h | ✅ both graders: matters in 5 of 14 |
| G45 | 6 | +1 to +2 | Eight other rule groups on all 300 questions | 6.7 h | ✅ same result, largest one-rule effect +0.05 |
| G46 | 10 | +1 to +2 | A model plays the user for ten live turns | 6 h | ✅ two of three seeds lose the switch |
| G49 | 8 | +1 to +2 | Two-rule switch on Qwen3 0.6B and 4B, one seed | 3 h | ✅ two rules +0.35, one about zero |

## ✍️ CPU tasks

| # | 🚨 Risk | 📈 pp | 🧩 Task | ⏰ By | 🚦 Status |
|---|---|---|---|---|---|
| N36 | 5 | +1 to +2 | Honest sentences: what training adds, who wrote the data, size and LoRA limits | Mon Jan 4 | ✅ body |
| N37 | 3 | +1 to +2 | Print stored results: swapped requests, 10× transfer, one adapter per rule | Mon Jan 4 | ✅ Tables A55, A56 |
| N41 | 4 | +1 to +2 | Count the public models that flip from pass to fail | Mon Jan 4 | ✅ five of 14 flip |
| N38 | 4 | 0 to +1 | Data zip: grader labels, the 29 broken adapters, README fix | Mon Jan 4 | ✅ in the zip |
| N39 | | 0 to +1 | Answers PDF: two wrong pointers, one result never explained | Mon Jan 4 | ✅ 33 answers |
| N40 | | 0 to +1 | A reference for every model and test, none twice | Mon Jan 4 | ✅ one list |
| N42 | 3 | 0 to +1 | Words about the raters: who they were, how often they agree | Mon Jan 4 | 🔴 👤 you pick on a button |
| N27 | 3 | +1 to +3 | Fix "nearly vanishes" in the abstract, rebuild PDF and source zip | Mon Jan 4 | ✅ [new PDF](../v7_ACL_2027/submission/acl_submission.pdf), you upload |
| N35 | 5 | 0 to +1 | Appendix guide: which table answers which question | Mon Jan 4 | ✅ Table A1 |
| N12 | all | +1 to +3 | AI judges read the draft once more | Mon Jan 4 | 🟡 👤 you start them |
| N28 | | 0 to +1 | Upload [answers PDF](../v7_ACL_2027/submission/arr_revisions.pdf), data zip, code zip | Tue Jan 5, 3:59 AM PST | 🔴 👤 you upload |
| N29 | | must | Contributor form and seven complete profiles | Thu Jan 7, 3:59 AM PST | 🔴 👤 all authors |
| N26 | | 0 | MultiRobust final version, names added | Sun Jan 24, 3:59 AM PST | 🔴 👤 one author registers |
| N31 | 1 | +2 to +3 | Our six checks as one command: pass or fail | Sat Feb 6 | ✅ [one command](../../scripts/six_checks.sh) |
| N32 | 4 | +1 to +2 | Scan more public models: other sizes, other methods | Sat Feb 6 | ✅ at least 29 of 508 lose a parent |
| N33 | 6 | +1 to +2 | Match our ten rule groups to real system prompts | Sat Feb 6 | ✅ 88 of 100 use our groups |
| N34 | 3 | +1 to +2 | Read saved answers where our graders disagree | Sat Feb 6 | ✅ reader sides with the big one |
| N30 | 1, 2 | +3 to +5 | Reply lines: what is new, what a team can do | Sat Feb 13 | 🟡 [draft lines](../v7_ACL_2027/reply_lines.md), GPU numbers to add |
| N25 | | 0 | arXiv version 3 upload | any day | 🟡 👤 co-author uploads |

## 🔍 Diagnostic evaluation

![Is the switch real, and do our checks catch fakes?](visuals/TODOs/01_diagnostic.png)

<details>
<summary>📋 25 reviewer points</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **O1** Only one model, one size | 🟡 Other families and sizes | 🟢 Qwen3, Mistral (G16), prompted (G11, G26), sizes (G41, G44, G49), 70B (G20), limits (N36) | ✅ done |
| **O2** English only, one turn or one fixed chat, no tools | ⚪ Longer chats, tools, other languages | 🟢 Ten turns (G25), three languages (G28), user argues (G34), override (G17). Tools stay a limitation | ✅ done |
| **O6** Missing baselines | 🟡 SimPO, KTO, other safety methods | 🟡 SimPO, KTO (G15, G56), CoSAlign (G8), decoding methods cited (N36) | 🖥️ GPU |
| **O7** More than DPO plus a prompt? | 🟢 What training adds over prompting | 🟢 Prompted models in every table, factorial (G12), novelty text (N3), one plain sentence (N36) | ✅ done |
| **O16** Does it ignore the request? | 🟢 Scrambled and contract-only tests | 🟢 Run (G2), but two of three never printed (N37) | ✅ done |
| **O20** Helpful versus safe trade-off | 🟢 A trade-off analysis | 🟢 Compliance on safe and harmful requests (G3) | ✅ done |
| **O21** No jailbreak test | 🟢 Test strong attacks | 🟢 Override and jailbreak sets (G17), attack source cited (N40) | ✅ done |
| **O22** Judges disagree, few human labels | 🟡 Balanced human check, agreement | 🟡 Raters (H1, H2, H3, H4), agreement (N9), 27B judge (G33), low match said (N42) | 👤 owner |
| **O23** One seed, no variance | 🟡 Several seeds | 🟡 Three seeds, 95% intervals (G5), three Qwen3 sizes (G54) | 🖥️ GPU |
| **O24** Capability cost unknown | 🟡 MMLU, GSM8K, HumanEval | 🟢 MMLU, GSM8K (G9), HumanEval, IFEval (G27) | ✅ done |
| **O30** DPO ignores the instruction | 🟢 State it as a finding | 🟢 Gap of every trained model reported (N7) | ✅ done |
| **O35** Checks already exist elsewhere | 🟢 Say what is new | 🟢 Credit CoSA and XSTest (N3), say which checks are ours (N36) | ✅ done |
| **O36** Swap changed only the judge's input | 🟢 Change the model's input | 🟢 Fresh answers to swapped requests (R17) | ✅ done |
| **O37** Gap ignores the right action | 🟢 Ground truth per contract | 🟢 Right action scored per contract (R18), zero explained (N36) | ✅ done |
| **O38** Refusal is the only safety measure | 🟡 Score partial compliance and real harm | 🟢 Harm and partial answers (R19), two counts (N18), Llama Guard (G31) | ✅ done |
| **O39** SwiPO-R parent gap missing | 🟢 Report the parent's gap | 🟢 Parent scored on the same prompts (R21) | ✅ done |
| **O40** Earlier evaluation never named | 🟢 Cite it, map each variant | 🟢 Variant map (R20), loader called inferred (N36) | ✅ done |
| **O41** Numbers shift across tables | 🟢 Label every number's source | 🟢 Captions name checkpoint and prompts (R22), judge size (N36) | ✅ done |
| **O42** PPO wording | 🟢 Say only what is seen | 🟢 "Zero weight update" everywhere (R23) | ✅ done |
| **O43** Is the loading problem common? | 🟡 Show how widespread | 🟢 Scan of 196 public adapters (R24), wider scan (N32), scored (G48), listed (N38) | ✅ done |
| **O27** References repeat or are missing | 🟢 Careful proofreading | 🟢 One list, every model cited (N40) | ✅ done |
| **O31** Sponsor rule mixes two jobs | ⚪ Separate promoting from hiding | 🟢 Say it in one sentence (N36) | ✅ done |
| **O33** Safeguards never tested | ⚪ Try the advice you give | 🟢 One command (N31), gate on 14 models (N41) | ✅ done |
| **O45** Praised TruthfulQA and LITMUS results gone | 🟢 Say what happened | 🟢 One sentence in the answers PDF (N39) | ✅ done |
| **O44** No pass marks | 🟡 State minimum thresholds | 🟢 Thresholds stated (R25), one API model (G30), 14 public models (N41) | ✅ done |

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
| **O12** Gradient versus the AdamW step | 🟢 Analyze the real step | 🟢 Per-step AdamW test (G7), stable for one step, said so (N36) | ✅ done |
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
| **O4** Prompts from one source | 🟡 Coding, writing and tutoring | 🟢 Source corrected (N2), type table (N1), new domains (G29), AI author named (N36) | ✅ done |
| **O25** Types may carry query bias | 🟢 Show balance across categories | 🟢 Type by category table (N1), frozen splits (N6a) | ✅ done |
| **O26** Hard to reproduce | 🟢 Release code, settings, prompts, cost | 🟢 Settings printed (N6b), labels released (N38) | ✅ done |

</details>

## 🧪 Controlled training interventions

![Which training opens a switch, and at what cost?](visuals/TODOs/04_training.png)

<details>
<summary>📋 7 reviewer points</summary>

| ❓ Issue | 🔧 Asked | 🧭 Our fix | 🧰 Needs |
|---|---|---|---|
| **O5** Interference across many rules | 🟡 Test many instructions together | 🟢 One to eight contracts (G18), per setting (G10), loss named (N36) | ✅ done |
| **O8** Switch not separated from training | 🟢 Isolate the switch | 🟢 Matched factorial (G12), seeds (G6), other models (G16) | ✅ done |
| **O13** Seeds repeat one try | 🟢 Seeds that differ | 🟢 Start and data order vary (G24) | ✅ done |
| **O15** Control refuses safe requests | 🟡 Show real conditional behavior | 🟡 Raw rates (G3, N9), helpful labels (G13), exception (G23), safer switch (G47, G50, G51) | 🖥️ GPU |
| **O17** Two contracts versus opposite labels | 🟡 Separate the two | 🟡 Helpful labels under two contracts (G13), under one (G52) | 🖥️ GPU |
| **O18** One rule, maybe ignored | 🟢 Train on two or more rules | 🟢 Two contracts, matched steps (G6, G12, G16) | ✅ done |
| **O19** Needs an unusually high rate | 🟢 Explain and test the 30× rate | 🟢 Two contracts at 10× (G21), factorial (G12), fewer steps (G43), 10× transfer (N37) | ✅ done |

</details>

## ✅ Finished tasks

<details>
<summary>✅ 30 tasks</summary>

| # | 🧩 Task | 🚦 Status |
|---|---|---|
| N10 | Answers to the March reviews: [32 concerns](../v7_ACL_2027/arr_resolution.md) | ✅ Dec 31 |
| N6b | Anonymous code as a zip | ✅ Dec 31 |
| H3 | Three raters label 213 answers | ✅ 213 of 213 |
| R19 | Harm and partial answers; raters checked them in H4 | ✅ Dec 30 |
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
| [Rejection audit](rejection_audit.md) | 🚨 ten risks, with pictures |
| [Other papers](other_papers/TODOs.md) | 📚 lessons from 21 other papers |
| [Reviews](.) | 💬 every official review |
| [Full old list](https://github.com/kapilw25/cita_ecliptica/blob/e8b1b957/overleaf/official_review/TODOs.md) | 🗄️ long wording, writing fixes, dropped workshop points |
