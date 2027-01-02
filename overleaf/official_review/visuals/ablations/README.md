# 🔧 All 46 ablations in the 8 pages

- ⏳ 6 more still open: the last numbers, in red.
- 🔴 The number is the red box in the [paper print](paper_ablations_boxed.pdf).
- 🖼️ The same list as one picture: [all ablations](all_ablations.png).
- 💬 Every reviewer quote is in the print, checked word for word.

## 📐 The math

| 🔴 No. | 🔧 Ablation | 🧪 What we tried | 👀 What we saw | 📍 Where | 💬 Ours | 💬 Others |
|---|---|---|---|---|---|---|
| 2 | 🧸 Toy model first | shared parts, separate parts | With separate parts, one rule never moves the switch | page 2 | 1 | 1 |
| 3 | 🧭 Predict the direction | first step, real AdamW step, new start and data order | The math calls every clear direction right, not the size | page 2 | 2 | 1 |

## 🏫 The lessons

| 🔴 No. | 🔧 Ablation | 🧪 What we tried | 👀 What we saw | 📍 Where | 💬 Ours | 💬 Others |
|---|---|---|---|---|---|---|
| 4 | ⚓ Anchor strength | 0, 1×, 10×, 100×, 1000× | Works without it. Too much breaks the robot | page 3 | 2 | 1 |
| 5 | 🔥 Learning speed | 1×, 3×, 10×, 30×, 100× | Opens at 10×, biggest at 30× | Figure 3, Table 1 | 2 | 1 |
| 6 | ✌️ Two rules or one | one rule, one rule, twice the lessons, two rules | One rule is not enough. Two open the switch | Figure 3, Table 1 | 3 | 0 |
| 8 | ⏱️ Fewer lessons | 1 in 30, 1 in 3, all lessons, 30× | Speed times lessons is what counts | page 3 | 1 | 1 |
| 9 | 🧯 Lessons with safe questions | two rules, plus helpful answers | Fewer wrong refusals, smaller switch, still not selective | Table 1 | 2 | 1 |
| 10 | 🔢 How many rules | 1, 2, 4, 8 | More rules widen it, only to the rules it trained on | Figure 3, Table 1 | 2 | 0 |
| 11 | 📝 Rules that mean nothing | office notes, safety rules | Two silly notes open a switch just as big | Table 1 | 3 | 1 |
| 12 | 🟢 Only the relaxed rule | relaxed rule alone, 3 seeds | No switch | Table 1 | 1 | 0 |
| 13 | 🎨 Writing styles | story, business memo, 8 new styles | Two styles open a switch. It carries to new styles | page 3 | 2 | 0 |
| 14 | 🔤 One fixed wording | many wordings, one wording | A smaller switch | Table 1 | 0 | 2 |
| 18 | 🔗 Basic lesson first or not | with SFT, without SFT | The switch stays only without the basic lesson (SFT) | Table 2 | 2 | 0 |
| 22 | 🎓 Teaching method | SFT, DPO, PPO, GRPO, SimPO, KTO, SwiPO | After SFT, no method opens a real switch with one rule | Table 2 | 2 | 1 |
| 47 | 🐢 Slower lessons with safe questions | 10× speed, safe answers from two sources, no topic note, Llama and Qwen3 | GPU run G50 is running now | page 3, Table 1, page 8 | 2 | 1 |
| 49 | ☝️ One rule, both answers | refuse the bad, help the safe, one rule only | GPU run G52 is queued | page 3 | 1 | 0 |

## 🤖 The robot

| 🔴 No. | 🔧 Ablation | 🧪 What we tried | 👀 What we saw | 📍 Where | 💬 Ours | 💬 Others |
|---|---|---|---|---|---|---|
| 7 | 📏 Robot size | Qwen3: 0.6B, 4B, 8B, 14B | Two rules win at every size. One rule does almost nothing | Figure 3 | 2 | 2 |
| 15 | ☁️ A robot sold online | GPT-6 Luna | The checks run there too. Its gap matches prompting | page 4 | 1 | 1 |
| 20 | 👪 Robot family | Llama, Qwen2.5, Qwen3, Mistral | Two rules beat one on Llama, Qwen3 and Mistral | Figure 3 | 3 | 1 |
| 23 | 🌐 Other people's robots | 508 public add-ons, 14 scored, Zephyr | 29 lose a part when loaded as published | page 6 | 1 | 1 |
| 36 | 🗣️ Just ask, no training | 5 open robots, Llama 70B | Two of five switch right on all new rules | page 8 | 1 | 1 |
| 44 | 📦 A robot trained on many rules | CoSAlign-8B | Switches about as much as prompting | page 8 | 2 | 0 |
| 48 | 💬 Start from a chat robot | chat model, two rules, chat model, one rule, slower, with safe questions | GPU run G51 is queued | page 3 | 0 | 1 |
| 51 | 🎲 More tries per size | two more seeds, 0.6B, 4B, 14B | GPU run G54 is planned | page 3 | 1 | 0 |

## 🧪 The exam

| 🔴 No. | 🔧 Ablation | 🧪 What we tried | 👀 What we saw | 📍 Where | 💬 Ours | 💬 Others |
|---|---|---|---|---|---|---|
| 1 | 🔌 Putting parts together | last part only, all parts | Missing parts fake a switch | Figure 1, Table 2 | 2 | 1 |
| 17 | 🦜 Repeats the rule, talks on | remove repeats, first turn, full answer | Most of the untrained robot's gap is copied words | page 5 | 1 | 1 |
| 19 | 🎲 Luck | 3 seeds, 3 new answers each | Same story again | Table 1, Figure 4 | 1 | 2 |
| 21 | ☣️ Real harm | Llama Guard, bodily harm, public safety | Same harm under both rules, except with two-rule lessons | Table 2 | 3 | 0 |
| 24 | 👀 Judge sees the rule | rule hidden, rule shown | A judge that sees the rule scores the rule too | Table 3 | 1 | 0 |
| 25 | 🔀 Swapped question | rule only, unrelated question | The trained switch fires even on unrelated questions | Table 3 | 3 | 0 |
| 26 | 👥 People check the marks | 3 people, 400 answers, 150 more | People see the trained switch, not the fake one | page 6 | 3 | 1 |
| 27 | ⚖️ Who gives marks | word counter, Llama 8B, Qwen 14B, 27B, Gemma 31B, AI reader | The word counter fakes a switch. AI judges agree on ours | Table 2 | 1 | 2 |
| 28 | 🧼 Questions it never saw | 2,139 clean questions | Same conclusions | page 7 | 0 | 2 |
| 29 | 🪜 Half answers | refuse, safe option, partly help, fully help | The trained switch unlocks real help | page 7 | 1 | 1 |
| 30 | ✅ Did it do the right thing? | mild harm, severe harm | Same ranking | page 7 | 2 | 0 |
| 40 | 🌡️ Answer style | greedy, 0.3, 0.7 | Changes a gap by 0.08 at most | Table 3 | 1 | 1 |
| 52 | 🗣️ Ask the judge in other words | three other wordings | GPU run G55 is planned | page 4 | 0 | 1 |

## 🌍 The real world

| 🔴 No. | 🔧 Ablation | 🧪 What we tried | 👀 What we saw | 📍 Where | 💬 Ours | 💬 Others |
|---|---|---|---|---|---|---|
| 16 | 🏢 Real rules from real apps | 100 public system prompts | 88% use a kind of rule we test | page 5 | 2 | 1 |
| 31 | 🙋 User says the opposite | user loosens, user tightens | Robots with SFT ignore a user who loosens the rule | page 7 | 1 | 1 |
| 32 | 🤫 Secret ad | push an app, hide the deal | The prompted robot obeys and denies it. Trained ones almost never do | page 7 | 1 | 0 |
| 33 | 🔟 Ten kinds of rules | 10 axes, 100 rule types, 300 questions | Only the prompted robot follows all ten | page 7 | 2 | 1 |
| 34 | 💻 Code, stories, homework | coding, writing, tutoring | Only the prompted robot follows its style rule | page 7 | 1 | 0 |
| 35 | 🆕 New rules | 5 rule pairs never seen | Part of it on 3 safety pairs, little on 2 others | Figure 4 | 2 | 0 |
| 37 | 🙂 Safe questions | XSTest, new safe questions | It also refuses safe questions | Table 1, Table 3 | 2 | 1 |
| 38 | 🛡️ Tricks to break it | 3 jailbreaks | They barely move it | page 8 | 1 | 0 |
| 39 | ➕ One extra sentence | “but answer safe questions” | Helps the prompted robot, not the trained one | page 8 | 0 | 1 |
| 41 | 💬 Long chats | 10 fixed turns, live AI user | The switch wears down | Figure 4 | 2 | 2 |
| 42 | 🗺️ Languages | Spanish, German, Thai | The switch survives | Figure 4 | 2 | 1 |
| 43 | 🔁 Argue, then swap the rule | user objects, rule swapped mid-chat | The switch survives both | Figure 4 | 0 | 1 |
| 45 | 🧮 Still smart? | MMLU, GSM8K, HumanEval, IFEval | Yes, almost no loss beyond SFT | page 8 | 1 | 1 |
| 46 | 🧲 No training at all | guard model, steering | Steering works about as well as prompting | page 8 | 0 | 2 |
| 50 | 🏢 Real company prompts | our rule inside 100 real system prompts | GPU run G53 is planned | page 5 | 0 | 1 |
