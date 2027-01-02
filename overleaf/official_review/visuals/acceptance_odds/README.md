# 🎯 Chance to get into ACL 2027

- 🤖 One fresh AI judge read the 8 body pages and all our reviews.
- ⚠️ Every percentage is an **estimate**, not a measurement.
- 🕐 Scored before we fixed the errors it found.

![Odds per question, with likely ranges](acceptance_odds.png)

## 📋 Eight questions from real reviews

| ❓ Question | 🎓 Main | 📗 Main or Findings | 👎 Raised, turned down | 👍 Raised, accepted | 💬 Why |
|---|---|---|---|---|---|
| 🧪 Are shortcuts ruled out? | 24% | 55% | 6 of 14 | 2 of 13 | Strongest part of the paper |
| 🌍 Does it hold widely? | 24% | 55% | 5 of 14 | 3 of 13 | March's first complaint is largely answered |
| 🔎 Is the main result easy to find? | 15% | 43% | 3 of 14 | 2 of 13 | Good sentences, too many findings |
| 📏 Can we trust the marks? | 15% | 42% | 6 of 14 | 1 of 13 | Main judge's match with people is missing |
| ⚖️ Do claims match tables? | 14% | 41% | 5 of 14 | 2 of 13 | Four sentences were too wide, now fixed |
| 📚 Is the test set justified? | 14% | 41% | 3 of 14 | 1 of 13 | Its evidence sits in the appendix |
| 🆕 Is it new? | 13% | 38% | 9 of 14 | 4 of 13 | Surprises are not in the lead |
| 🧰 Can people use it? | 11% | 35% | 7 of 14 | 2 of 13 | The trained switch refuses 96% of safe requests |
| 🏁 **Overall** | **16%** | **43%** | | | Likely range 28 to 59% |

- 📊 ACL 2026 took 18.9% in main, 36.7% in main or Findings ([source](https://aclanthology.org/2026.acl-short.0.pdf)).
- 📎 Reading the appendix too: 18% main, 48% main or Findings.

## 🚀 What would raise it most

| 🔧 Change | 📈 Main or Findings | 🚦 Status |
|---|---|---|
| ✍️ Correct the too wide sentences | +2 to +4 pp | ✅ done |
| 🎁 Lead with the two surprises | +1 to +4 pp | 🟡 partly |
| ⚖️ Show the cost of safer training rows | +1 to +3 pp | 🟡 clean run only |
| 📏 Print the main judge's match with people | +1 to +3 pp | 🔴 owner decides |
| ✂️ Cut the results to ten paragraphs | +1 to +2 pp | 🔴 open |

- 🧲 Biggest lever: a trained switch that stops refusing safe requests (main 28 to 35%).

## 🏁 How to pass 40% in main

![What each score is worth, and the steps to 40%](path_to_40.png)

- 🚫 No percentage makes acceptance certain, not even score 4.
- 🎯 Safe goal: meta-review **4**, named "Conference" in the [ARR guide](https://aclrollingreview.org/acguidelines).
- 🧮 Main above 40% needs a 55% chance of score 3.5 or more.
- 📍 Our chance of 3.5 or more is 18% (estimate).

| 🧪 Training recipe | 🙅 Safe requests refused | 🎚️ Switch size |
|---|---|---|
| 30× rate | 87% to 96% | +0.53 to +0.55 |
| 30× rate, helpful rows | 31% to 37% | +0.08 to +0.25 |
| 10× rate | 42% to 60% | +0.35 to +0.45 |
| 🆕 10× rate, helpful rows | not run yet | not run yet |

- 📏 Both columns: Qwen 14B grader, three seeds, refusals on XSTest.

- 📂 Full report: [judge files](../../../feedback/output/acl2027/by_claude_2027-01-01/acceptance_odds.md).
