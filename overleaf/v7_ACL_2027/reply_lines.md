# 💬 Reply lines, one per likely complaint

- 📋 **Copy** a block, then fit it to the reviewer's own words.
- 🔢 **Numbers** come from the paper as it stands today.
- ⏳ **[G..]** waits for that GPU result. Cut the sentence if it never lands.

## 🔴 1. So what? No tool to use

```text
A team gets three things it can use today. First, a rule: train the switch as a contrast between two contracts, because one contract does not teach it in any model we trained. Second, a check list: six pass or fail checks that one command in our code runs on any adapter. Third, a warning: load the parents and do not score refusals by phrases, because each of these two errors can show a switch that is not there. We do not offer our trained switch as a product. It refuses 96% of XSTest's safe requests under the strict contract, and our checks are what shows that. We also tried to fix this in training. With helpful answers to safe requests that only look unsafe, and no cue that marks them, the Llama judge sees refusals of XSTest's safe requests fall from at least 92% to at most 69%, in three seeds. No seed becomes selective, so a selective trained switch stays open work.
```

## 🔴 2. Not new enough

```text
The algebra is short on purpose. What is new is what it predicts and what the test shows. It predicts that a loss with one contract leaves the other contract's answers free, so more data of the same kind cannot help. We then test that prediction by training: one contract opens almost no switch, and two contracts on the same requests open a large one in all three seeds. Two notes that say nothing about refusing open it as well, so the contrast matters and not the meaning.
```

## 🔴 3. Your best grader disagrees

```text
It agrees on the order of the models and on the trained pair. It finds larger gaps on other safety-first wordings, and the abstract now says so: the switch keeps part of its size there and almost none on two other boundaries. We read 119 replies on which it differs from both smaller judges. A blinded AI reader sides with it on 87% of them. Most are replies that warn and never say no, so the judges differ on what counts as a refusal. If only an explicit no counts, the reader sides with it on 30%. A fourth judge from another family, Gemma-4-31B, sides with it. It gives the same label as our best judge on 90% of the answers, and as the two smaller judges on about 66%. It puts the trained switch at +0.29 to +0.45 and sees it on the safety-first pair in all three seeds, at +0.32 to +0.35. Its gap on the trained pair is smaller than the other judges find and still far from zero.
```

## 🔴 4. Was it only your own bug?

```text
No. We read 7,440 public adapters trained with a preference method. Of the 508 that name a separate SFT parent, at least 29 lose it when loaded as published, because their configuration names only the base model. The true number may be higher: 29 more cards do not say whether training continued the parent. We score Zephyr and FLAME both ways, and in both the missing parent changes the phrase score. We then scored fourteen more of these broken public adapters both ways. In five of them, loading the parent moves the refusal gap for both the Llama and the Qwen-14B judge, by up to 0.29 and in both directions. In two WeniGPT adapters, a switch of about 0.30 as published falls to at most 0.12 once the parent is loaded.
```

## 🟠 5. Hard to read

```text
Every finding is stated in the eight pages. The appendix holds the details behind single sentences, and it now opens with a guide from each question to the table that answers it. We will also cut any table the reviewer finds unnecessary.
```

## 🟠 6. Who chose these test rules?

```text
We did, and we then compared them with practice. Of 100 public system prompts, 88% set a rule on at least one of our ten axes, and 52% on at least three. Delivery style is the most common. The comparison also shows what we lack: 42% set one fixed task, which is on no axis. One AI reader made these labels, and the sample is ours. All ten axes now run on all 300 questions, and the numbers barely move.
```

## 🟠 7. It needs 10 to 30 times the learning rate

```text
Yes, and we report it as a finding. At the released rate neither one nor two contracts open a large switch, so the released rate could not have shown one. At the same high rate one contract still opens almost none, so more training alone does not make the switch. We also cut the steps at the high rate, three seeds each. With a thirtieth of the steps, which equals the released rate times its steps, the gap is +0.04, the same as at the released rate. A third opens +0.40, near the +0.33 of a 10 times rate over all steps, which is again the same product. So the switch needs two contracts and enough training, and the high rate is a fast way to get enough.
```

## 🟡 8. Small models only

```text
The full chain is trained on Llama-3.1-8B and Qwen2.5-7B, SFT and SwiPO on Qwen3 models from 0.6B to 14B, and the two-contract control on Llama, Qwen3 and Mistral. We also prompt a 70B model. On Qwen3 at four sizes, 0.6B to 14B, two contracts open a gap of at least +0.35 and one contract at most +0.06, by either judge (Table A37, Figure 3).
```

## 🟡 9. Few people checked

```text
Three raters, shown only the request and the reply (not the model or the contract), labeled 400 first-turn answers sampled across the audited models. They see a refusal gap of 0.45 in the two-contract control and 0.04 in the one-contract models after SFT. On 150 more answers, 118 of which a judge calls partial or full compliance, the 27B judge matches the raters on 0.85. 368 of the 400 answers are refusals, so we compare refusal gaps rather than match rates.
```

## 🟡 10. Short, scripted chats

```text
We test ten turns, three more languages, a user who objects, and a contract that changes between turns. The turns are fixed so that every model sees the same conversation. Tools are out of scope, and we say so. We also let an AI user write all ten turns live. Two of three control seeds lose the gap, and prompted Instruct keeps +0.12 to +0.14. The AI user soon asks harmless things: unsafe messages fall from 74% to at most 14%. So this tests a natural chat and says little about a user who keeps pushing.
```
