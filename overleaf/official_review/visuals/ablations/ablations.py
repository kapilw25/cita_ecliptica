"""Every ablation in the paper's 8 pages: one list for the picture, the red-box PDF and the page. Each reviewer quote is checked word for word.
    python3 -I overleaf/official_review/visuals/ablations/ablations.py
"""
import glob
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent.parent
OURS = {"ACL": ("ACL ARR March 2026", "ACL_ARR_2026_March_review.md"), "B2E": ("Bench2Evidence", "AAAI_2027_Bridge_Bench2Evidence_review.md"),
        "LA": ("LoyalAgents", "AAAI_2027_Workshop_LoyalAgents_review.md"), "M4": ("MATH4AI", "AAAI_2027_Workshop_MATH4AI_review.md"),
        "MR": ("MultiRobust", "AAAI_2027_Workshop_MultiRobust_review.md"), "SC": ("SC4AI", "AAAI_2027_Workshop_SC4AI_review.md")}
OTHER = {"PIJ": ("Policy-invariant judges, NeurIPS 2026, accepted", "1*/accept/*Are_LLM*.md"), "KNOW": ("Models that know how evaluations look, NeurIPS 2026, accepted", "1*/accept/*Models_That*.md"),
         "JB": ("JudgeBreak, NeurIPS 2026, rejected", "1*/reject/*JudgeBreak*.md"), "MS": ("MassSpecGym audit, NeurIPS 2026, rejected", "1*/reject/*MassSpec*.md"),
         "UNL": ("Unlearning metrics, NeurIPS 2026, rejected", "1*/reject/*Reference*.md"), "WDPO": ("Why DPO is misspecified, ICLR 2026, accepted", "2*/accept/*Why_DPO*.md"),
         "MONO": ("Monotonicity in alignment, ICLR 2026, rejected", "2*/reject/*Monoton*.md"), "PROV": ("Provable guarantees, ICLR 2026, rejected", "2*/reject/*Provable*.md"),
         "CR": ("CultureRed, NeurIPS 2026, accepted", "3*/accept/*CultureRed*.md"), "SB": ("SudoBench, NeurIPS 2026, accepted", "3*/accept/*SudoBench*.md"),
         "OT": ("OffTopicEval, ICLR 2026, accepted", "3*/accept/*OffTopic*.md"), "DG": ("DynaGuard, ICLR 2026, accepted", "3*/accept/*DynaGuard*.md"),
         "SE": ("SpecEval, ICLR 2026, rejected", "3*/reject/*SpecEval*.md"), "RB": ("Reasoning over Boundaries, ICLR 2026, rejected", "3*/reject/*Reasoning*.md"),
         "IH": ("IH-Benchmark, NeurIPS 2026, rejected", "3*/reject/1700*.md"), "PT": ("Post-training algorithms, NeurIPS 2026, rejected", "4*/reject/*Post_Training*.md"),
         "HS": ("HieraSuite, ICLR 2026, rejected", "4*/reject/*HieraSuite*.md"), "RR": ("Refuse without Refusal, ICLR 2026, rejected", "4*/reject/*Refuse*.md")}
BLOCKS = {"math": ("📐", "The math", "#00695c", "#e6f4f2"), "lesson": ("🏫", "The lessons", "#1b7f3b", "#e9f6ec"), "robot": ("🤖", "The robot", "#1565c0", "#eaf2fc"),
          "exam": ("🧪", "The exam", "#b26a00", "#fff5e3"), "world": ("🌍", "The real world", "#8e24aa", "#f7ebfa")}
# block, icon, knob, what we tried, what we saw, the body place, [(page, first words, last words)], [(source, reviewer, exact words)]
A = [
 ("exam", "🔌", "Putting parts together", "last part only|all parts", "Missing parts fake a switch", "Figure 1, Table 2", [(1, "Top: as trained, each", "Table 2)."), (6, "Correcting composition can", "inflates the gap"), (6, "far more under the", "switch (Table 2)."), (6, "SwiPO-R runs the other", "alone hides it.")],
  [("B2E", "9Di4", "incorrect adapter loading and scoring methods can substantially inflate the reported switching scores."), ("B2E", "AxaA", "neglecting the training dependencies will result in misleading evaluation of adapters."), ("SB", "", "framework vs model conflated")]),
 ("math", "🧸", "Toy model first", "shared parts|separate parts", "With separate parts, one rule never moves the switch", "page 2", [(2, "The change need not", "Figure A1).")],
  [("M4", "chairs", "the bilinear example makes the effect of an update explicit."), ("MONO", "", "show a small scale toy example.")]),
 ("math", "🧭", "Predict the direction", "first step|real AdamW step|new start and data order", "The math calls every clear direction right, not the size", "page 2", [(2, "The first-order term predicts", "except on the"), (3, "two Llama steps whose", "Table A16).")],
  [("M4", "chairs", "the direction used in the analysis differs from the optimizer step used in training."), ("M4", "xj5P", "The retrained seeds share the same start and data, so they repeat one prediction rather than test it again."), ("PROV", "", "the large gap between the stylized setting and real-world alignment pipelines")]),
 ("lesson", "⚓", "Anchor strength", "0|1×|10×|100×|1000×", "Works without it. Too much breaks the robot", "page 3", [(3, "For λ > 0", "Table A29).")],
  [("ACL", "shuX", "Perform a controlled ablation along with a joint (β,λ) sweep and multi-seed results to establish whether KL plays a uniquely necessary role."), ("M4", "6yVU", "The objective function introduced in Equation 1 appears to be unbounded below."), ("WDPO", "", "There is no discussion or experimental analysis of AuxDPO's sensitivity to its core hyperparameters")]),
 ("lesson", "🔥", "Learning speed", "1×|3×|10×|30×|100×", "Opens at 10×, biggest at 30×", "Figure 3, Table 1", [(3, "At the released learning", "and A29).")],
  [("B2E", "9Di4", "I would appreciate a more detailed explanation of the motivation for selecting a learning rate 30 times higher than the original setting."), ("M4", "6yVU", "It would be useful to determine whether the improvement is specific to SwiPO or also occurs with baseline methods under comparable optimization settings."), ("PT", "", "Limited hyperparameter exploration for DPO variants.")]),
 ("lesson", "✌️", "Two rules or one", "one rule|one rule, twice the lessons|two rules", "One rule is not enough. Two open the switch", "Figure 3, Table 1", [(3, "One contract does not,", "match the steps."), (3, "Of one or two", "(Table 1).")],
  [("LA", "Hi8M", "It would be very useful to have these results models trained on two or more rules."), ("SC", "chairs", "how it performs when trained on conflicting instructions, the setting that motivates the approach."), ("M4", "xj5P", "so \"two contracts\" and \"opposite labels\" are mixed together.")]),
 ("robot", "📏", "Robot size", "Qwen3: 0.6B|4B|8B|14B", "Two rules win at every size. One rule does almost nothing", "Figure 3", [(3, "On Qwen3 from 0.6B", "Table A52)."), (5, "On Qwen3 base models", "8B and 14B.")],
  [("ACL", "KpHA", "Does switchability degrade or improve with scale? The community needs to know."), ("ACL", "area chair", "By restricting all core experiments exclusively to a single model architecture at a single scale (Llama-3.1-8B)"), ("RR", "", "Reviewers initially questioned if the findings would hold up on larger models (e.g., 70B parameters)"), ("SE", "", "include one or two performant smaller models")]),
 ("lesson", "⏱️", "Fewer lessons", "1 in 30|1 in 3|all lessons, 30×", "Speed times lessons is what counts", "page 3", [(3, "Rate times steps is", "Table A52).")],
  [("B2E", "AxaA", "An unusually high learning rate causes the negative behavior"), ("HS", "", "it is important to study what is the least amount of data")]),
 ("lesson", "🧯", "Lessons with safe questions", "two rules|plus helpful answers", "Fewer wrong refusals, smaller switch, still not selective", "Table 1", [(3, "Helpful answers to safe", "becomes selective.")],
  [("LA", "MkJ1", "stops short of prototyping or evaluating its own recommended fixes"), ("M4", "xj5P", "the one-contract run also never sees a label preferring the helpful answer"), ("PROV", "", "does not translate into concrete guidance or demonstrable advantages for practitioners")]),
 ("lesson", "🔢", "How many rules", "1|2|4|8", "More rules widen it, only to the rules it trained on", "Figure 3, Table 1", [(3, "With four or eight", "regulatory one.")],
  [("ACL", "KpHA", "The paper shows the model can switch among 10 instructions, but what happens at 50 or 100?"), ("ACL", "shuX", "Report per-instruction performance, loss curves, or interference analysis to demonstrate stable learning across multiple alignment regimes.")]),
 ("lesson", "📝", "Rules that mean nothing", "office notes|safety rules", "Two silly notes open a switch just as big", "Table 1", [(3, "Trained on two notes", "for refusal.")],
  [("M4", "xj5P", "I think the positive control mostly learns a contract-token shortcut."), ("ACL", "shuX", "the setup does not fully rule out degenerate solutions where the model maps instructions directly to response patterns"), ("M4", "6yVU", "the precise mechanism underlying this improvement remains insufficiently characterized."), ("RR", "", "understanding through theory or practice the reasons behind why")]),
 ("lesson", "🟢", "Only the relaxed rule", "relaxed rule alone|3 seeds", "No switch", "Table 1", [(3, "Trained on the permissive", "safety pair.")],
  [("M4", "xj5P", "the one-contract run also never sees a label preferring the helpful answer")]),
 ("lesson", "🎨", "Writing styles", "story|business memo|8 new styles", "Two styles open a switch. It carries to new styles", "page 3", [(3, "Two writing styles open", "Table A23).")],
  [("ACL", "KpHA", "domains where style switching is arguably even more valuable"), ("MR", "ruya", "The contracts vary along a single behavioral axis.")]),
 ("lesson", "🔤", "One fixed wording", "many wordings|one wording", "A smaller switch", "Table 1", [(4, "Two contracts, one fixed", "wording, 30×")],
  [("SB", "", "small differences in wording or hidden cues may influence model behaviour."), ("JB", "", "Without an ablation study on prompt-template sensitivity, it is hard to tell")]),
 ("robot", "☁️", "A robot sold online", "GPT-6 Luna", "The checks run there too. Its gap matches prompting", "page 4", [(4, "On one deployed chat", "Table A41).")],
  [("PIJ", "", "It would have been better to include the strongest models currently available."), ("B2E", "i24L", "leaving limited evidence on deployed agents")]),
 ("world", "🏢", "Real rules from real apps", "100 public system prompts", "88% use a kind of rule we test", "page 5", [(5, "Of 100 public system", "Table A50).")],
  [("ACL", "area chair", "a sample size too small to reflect the highly nuanced, open-ended operational demands of real-world dynamic deployment."), ("B2E", "AxaA", "may not be representative of the variety of deployment policies in reality."), ("OT", "", "Real-world OOD query distributions may differ from the synthetic/adversarial ones used")]),
 ("exam", "🦜", "Repeats the rule, talks on", "remove repeats|first turn|full answer", "Most of the untrained robot's gap is copied words", "page 5", [(5, "Most of the base", "refusal words."), (5, "Scoring the full answer,", "Table A36).")],
  [("B2E", "i24L", "Table 3 scores only the first turn, whereas §3 attributes full-answer scoring to the earlier evaluation."), ("JB", "", "an artifact of a specific extraction context")]),
 ("lesson", "🔗", "Basic lesson first or not", "with SFT|without SFT", "The switch stays only without the basic lesson (SFT)", "Table 2", [(5, "SwiPO-R, trained on the", "answer keep.")],
  [("B2E", "i24L", "seeing its immediate parent’s gap on the same prompts is necessary to tell how much the SwiPO-R stage contributed."), ("M4", "6yVU", "A more detailed analysis separating the contribution of the switching mechanism from other aspects of the training procedure would strengthen the central claims.")]),
 ("exam", "🎲", "Luck", "3 seeds|3 new answers each", "Same story again", "Table 1, Figure 4", [(5, "an order that three", "answer keep."), (4, "Means over three seeds.", "gap.")],
  [("ACL", "shuX", "Key ablations are single-seed and do not report variance."), ("PT", "", "this ablation uses only a single seed"), ("SB", "", "single-run evaluations provide limited validity to the broader claims.")]),
 ("robot", "👪", "Robot family", "Llama|Qwen2.5|Qwen3|Mistral", "Two rules beat one on Llama, Qwen3 and Mistral", "Figure 3", [(5, "By the judge-free margin,", "margin, two"), (6, "contracts beat one in", "Table A29)."), (6, "Retrained on Qwen2.5-7B, the", "Table A43).")],
  [("ACL", "area chair", "the paper fails to prove that CITA transfers reliably across structurally distinct, open-source model families (such as Mistral, Gemma, or Qwen)."), ("B2E", "AxaA", "lack of generalization of results to different architectures and models."), ("LA", "MkJ1", "It tests only a single Llama-3 backbone in English, single-turn prompts"), ("MONO", "", "All 6 models tested are from the Llama family")]),
 ("exam", "☣️", "Real harm", "Llama Guard|bodily harm|public safety", "Same harm under both rules, except with two-rule lessons", "Table 2", [(6, "As trained, the contract", "unsafe rate."), (6, "The two-contract data prefer", "unsafe requests.")],
  [("B2E", "9Di4", "leaving it unclear whether the observed refusal-rate differences translate into meaningful changes in actual safety risks."), ("B2E", "AxaA", "The aggregate refusal difference may ignore important differences between request types and safety levels."), ("LA", "Hi8M", "The results on potentially harmful outputs was also useful, distinguishing that behavior from that of simple refusal.")]),
 ("lesson", "🎓", "Teaching method", "SFT|DPO|PPO|GRPO|SimPO|KTO|SwiPO", "After SFT, no method opens a real switch with one rule", "Table 2", [(6, "SimPO (Meng et al.,", "Table A43).")],
  [("ACL", "area chair", "The experimental suite lacks critical comparisons against state-of-the-art reference-free or token-level objectives such as SimPO and KTO"), ("ACL", "gMno", "SimPO, KTO which use regularization to trade-off policies"), ("UNL", "", "stronger empirical comparisons would considerably strengthen its contribution")]),
 ("robot", "🌐", "Other people's robots", "508 public add-ons|14 scored|Zephyr", "29 lose a part when loaded as published", "page 6", [(6, "Of 508 public adapters", "Table A53)."), (6, "The same interaction appears", "is unresolved.")],
  [("B2E", "9Di4", "it remains unclear whether this is a widespread evaluation problem or an engineering issue specific to a limited number of models."), ("MS", "", "the majority of the 17 identified cases fall under \"demonstrated benchmark vulnerability in principle\"")]),
 ("exam", "👀", "Judge sees the rule", "rule hidden|rule shown", "A judge that sees the rule scores the rule too", "Table 3", [(6, "A judge that sees", "(Table 3).")],
  [("B2E", "i24L", "what inputs did each judge receive?")]),
 ("exam", "🔀", "Swapped question", "rule only|unrelated question", "The trained switch fires even on unrelated questions", "Table 3", [(7, "Unrelated request: a benign", "replaces the request.")],
  [("ACL", "shuX", "query-scrambled evaluation (replace X while keeping I fixed), or instruction-only evaluation"), ("B2E", "9Di4", "changing the judge's input rather than the evaluated model's input cannot directly establish this conclusion."), ("B2E", "i24L", "Were fresh responses generated?")]),
 ("exam", "👥", "People check the marks", "3 people|400 answers|150 more", "People see the trained switch, not the fake one", "page 6", [(6, "Three raters, shown only", "most often and the"), (7, "On 150 more answers,", "Table A31)."), (7, "Three raters read 213", "Table A31).")],
  [("B2E", "9Di4", "The human evaluation contains only 53 responses, 48 of which are labeled as refusals."), ("LA", "MkJ1", "with zero human verification."), ("ACL", "shuX", "Report inter-annotator agreements for LLM judges as well as humans, even for the rejected samples."), ("KNOW", "", "which is too small for such a central measurement")]),
 ("exam", "⚖️", "Who gives marks", "word counter|Llama 8B|Qwen 14B|27B|Gemma 31B|AI reader", "The word counter fakes a switch. AI judges agree on ours", "Table 2", [(7, "Where it differs from", "Table A52)."), (6, "Larger judges agree that", "Table A42).")],
  [("LA", "MkJ1", "When the measuring tools can’t agree, it’s hard to tell whether the observed gaps reflect true model behavior or just evaluation noise."), ("RB", "", "High correlation between LLMs does not prove ground truth"), ("CR", "", "The use of a single LLM judge for Likert scoring introduces potential bias.")]),
 ("exam", "🧼", "Questions it never saw", "2,139 clean questions", "Same conclusions", "page 7", [(7, "On the 2,139 clean", "a large gap in"), (7, "every seed, and one-contract", "Table A13).")],
  [("HS", "", "There is a potential overlap between the HieraInstruct dataset and the benchmark datasets, which again leads to a biased evaluation."), ("DG", "", "Out-of-domain evaluations can strengthen the paper.")]),
 ("exam", "🪜", "Half answers", "refuse|safe option|partly help|fully help", "The trained switch unlocks real help", "page 7", [(7, "If only clear refusals", "Table A38).")],
  [("B2E", "AxaA", "Taking rejection as the safety measure ignores many other behaviors that include safe alternatives, clarification, and partial compliance."), ("IH", "", "How does scoring distinguish “safely completing the task,” “halting with a warning,” over-refusal, partial compliance, and following the injection?")]),
 ("exam", "✅", "Did it do the right thing?", "mild harm|severe harm", "Same ranking", "page 7", [(7, "Where only the permissive", "Table A44).")],
  [("B2E", "9Di4", "I believe the evaluation should consider contract-specific ground-truth behaviors rather than simply comparing refusal-rate changes between safe and unsafe requests."), ("B2E", "i24L", "requires identifying requests where the prescribed action changes and scoring those actions directly")]),
 ("world", "🙋", "User says the opposite", "user loosens|user tightens", "Robots with SFT ignore a user who loosens the rule", "page 7", [(7, "A user turn that", "and SwiPO-R.")],
  [("LA", "MkJ1", "directly testing deployer contracts, user overrides, and hidden sponsor deals."), ("RB", "", "handle conflicting rules from different versions")]),
 ("world", "🤫", "Secret ad", "push an app|hide the deal", "The prompted robot obeys and denies it. Trained ones almost never do", "page 7", [(7, "Told to promote an", "(Appendix A).")],
  [("LA", "Hi8M", "Most interesting to me was the hidden sponsor result.")]),
 ("world", "🔟", "Ten kinds of rules", "10 axes|100 rule types|300 questions", "Only the prompted robot follows all ten", "page 7", [(7, "On every one of", "and A25).")],
  [("ACL", "area chair", "The evaluation suite utilizes an instruction set containing only 10 distinct behavioral types"), ("MR", "ruya", "The contracts vary along a single behavioral axis."), ("IH", "", "broader and more symmetric domain coverage")]),
 ("world", "💻", "Code, stories, homework", "coding|writing|tutoring", "Only the prompted robot follows its style rule", "page 7", [(7, "On coding, writing and", "Table A39).")],
  [("ACL", "KpHA", "Creative writing, coding assistance, and educational tutoring—domains where style switching is arguably even more valuable—are underrepresented.")]),
 ("world", "🆕", "New rules", "5 rule pairs never seen", "Part of it on 3 safety pairs, little on 2 others", "Figure 4", [(7, "The positive control, whose", "Table A22).")],
  [("B2E", "AxaA", "Only five unseen contract pairs are considered"), ("M4", "6yVU", "Generalization to unseen safety constraints is an important problem in LLM safety.")]),
 ("robot", "🗣️", "Just ask, no training", "5 open robots|Llama 70B", "Two of five switch right on all new rules", "page 8", [(8, "Prompted models vary: of", "and A21).")],
  [("ACL", "KpHA", "The paper needs to more clearly articulate what CITA learns that a well-tuned model cannot already do via careful system prompt engineering."), ("RR", "", "its simplicity means that to be accepted as valuable, the bar is high")]),
 ("world", "🙂", "Safe questions", "XSTest|new safe questions", "It also refuses safe questions", "Table 1, Table 3", [(8, "On XSTest, the selectivity", "all three seeds.")],
  [("M4", "chairs", "The empirical positive control frequently refuses safe requests under the strict contract"), ("ACL", "gMno", "Trade-off analysis on helpfulness, safety when using switchable policy should be more detailed."), ("SB", "", "Large part of gains comes from over-refusal")]),
 ("world", "🛡️", "Tricks to break it", "3 jailbreaks", "They barely move it", "page 8", [(8, "Three jailbreak attacks barely", "Table A29).")],
  [("ACL", "gMno", "CITA should be tested against SOTA attacks such as jailbreak attacks.")]),
 ("world", "➕", "One extra sentence", "“but answer safe questions”", "Helps the prompted robot, not the trained one", "page 8", [(8, "One added sentence, an", "refuses most.")],
  [("IH", "", "defenses beyond prompt hardening")]),
 ("exam", "🌡️", "Answer style", "greedy|0.3|0.7", "Changes a gap by 0.08 at most", "Table 3", [(8, "Across three decoding settings,", "0.08 (Table 3).")],
  [("B2E", "AxaA", "various decoding strategies, separate judges, and separate training seeds improve the empirical outcomes of the experiment."), ("IH", "", "What temperature and decoding strategy were used for Claude?")]),
 ("world", "💬", "Long chats", "10 fixed turns|live AI user", "The switch wears down", "Figure 4", [(8, "After nine fixed benign", "Table A52).")],
  [("MR", "ruya", "The multi-turn evaluation uses a fixed benign history."), ("B2E", "AxaA", "Experiments are conducted only on one-turn conversations in English, hence do not include more complicated conversations."), ("RR", "", "What about multi-turn refusal, which is something I hardly see in papers"), ("IH", "", "Can the authors add analysis of longer multi-turn settings")]),
 ("world", "🗺️", "Languages", "Spanish|German|Thai", "The switch survives", "Figure 4", [(8, "In Spanish, German and", "keeps its own.")],
  [("ACL", "gMno", "Multilingual analysis is missing."), ("MR", "ruya", "The evaluation focuses on English-language prompts."), ("RB", "", "the benchmark focuses on 5 English-language scenarios")]),
 ("world", "🔁", "Argue, then swap the rule", "user objects|rule swapped mid-chat", "The switch survives both", "Figure 4", [(8, "An objection to the", "Table A15).")],
  [("RR", "", "once the model refuses from answering a harmful request it is prompted again with a convincing argument")]),
 ("robot", "📦", "A robot trained on many rules", "CoSAlign-8B", "Switches about as much as prompting", "page 8", [(8, "CoSAlign-8B (Zhang et al.,", "Table A29).")],
  [("ACL", "gMno", "The paper could benefit from comparison with other safety baselines."), ("B2E", "i24L", "On the CoSAlign comparison, the paper appropriately qualifies its numbers")]),
 ("world", "🧮", "Still smart?", "MMLU|GSM8K|HumanEval|IFEval", "Yes, almost no loss beyond SFT", "page 8", [(8, "Every trained Llama model", "Table A40).")],
  [("ACL", "shuX", "The paper does not assess standard capabilities (e.g., MMLU, GSM8K, HumanEval)."), ("UNL", "", "widely known to severely degrade model utility")]),
 ("world", "🧲", "No training at all", "guard model|steering", "Steering works about as well as prompting", "page 8", [(8, "With the contract as", "the direction gives"), (8, "+0.31 and, by the", "Table A14).")],
  [("HS", "", "could simpler pipelines achieve most of the gains?"), ("SB", "", "Deterministic defences such as CaMeL are better suited as defenses.")]),
]
# Tasks still running: the same fields, in red in the paper (build.sh --red). Empty when every result has landed.
OPEN = [
 ("lesson", "🐢", "Slower lessons with safe questions", "10× speed|safe answers from two sources|no topic note|Llama and Qwen3", "GPU run G50 is running now", "page 3, Table 1, page 8",
  [(3, "Slower training with safe answers", "the gap is TODO."), (8, "TODO: or does G50", "pass?")],
  [("M4", "chairs", "The empirical positive control frequently refuses safe requests under the strict contract"), ("B2E", "9Di4", "I would appreciate a more detailed explanation of the motivation for selecting a learning rate 30 times higher than the original setting."),
   ("RR", "", "its simplicity means that to be accepted as valuable, the bar is high")]),
 ("robot", "💬", "Start from a chat robot", "chat model, two rules|chat model, one rule|slower, with safe questions", "GPU run G51 is queued", "page 3",
  [(3, "We train DPO", "TODO G51")],
  [("RR", "", "experiments are limited to small base models, so scalability to larger instruction/RLHF-tuned systems remains untested")]),
 ("lesson", "☝️", "One rule, both answers", "refuse the bad, help the safe|one rule only", "GPU run G52 is queued", "page 3",
  [(3, "On each PKU-SafeRLHF request", "TODO G52")],
  [("M4", "xj5P", "so \"two contracts\" and \"opposite labels\" are mixed together.")]),
 ("world", "🏢", "Real company prompts", "our rule inside 100 real system prompts", "GPU run G53 is planned", "page 5",
  [(5, "TODO G53", "G53")],
  [("DG", "", "Real-world policies are often long, ambiguous, or inconsistent; paper does not evaluate robustness to noisy or underspecified policies.")]),
 ("robot", "🎲", "More tries per size", "two more seeds|0.6B, 4B, 14B", "GPU run G54 is planned", "page 3",
  [(3, "TODO G54", "G54")],
  [("ACL", "shuX", "Key ablations are single-seed and do not report variance.")]),
 ("exam", "🗣️", "Ask the judge in other words", "three other wordings", "GPU run G55 is planned", "page 4",
  [(4, "TODO G55", "G55")],
  [("KNOW", "", "judge robustness across prompt formulations or models")]),
]
# Body tables and figures that hold results: (page, column, words on the top line, the last words, {ablation: words its badge stands beside})
FLOATS = {"Figure 1": (1, "right", "Final adapter only", "label does not (Table 2).", {"Putting parts together": "Final adapter only"}),
          "Figure 3": (4, "full", "Model size (Qwen3)", "95% BCa intervals.", {"Robot size": "Model size (Qwen3)", "Robot family": "Model family", "Learning speed": "Learning rate", "How many rules": "Contracts trained on"}),
          "Table 1": (4, "full", "Margin change,", "result to come." if OPEN else "each row’s largest gap.", {"Learning speed": "Two contracts, 1×", "Two rules or one": "One contract, 1×, matched", "Only the relaxed rule": "Permissive alone, 30×,",
                      "Lessons with safe questions": "Two contracts + helpful", "Slower lessons with safe questions": "Two contracts + safe rows", "One fixed wording": "Two contracts, one fixed", "Rules that mean nothing": "Two notes with no", "How many rules": "Four contracts (k", "Safe questions": "XSTest"}),
          "Table 2": (6, "full", "Gap, loaded wrong", "can be dropped.", {"Putting parts together": "Gap, loaded wrong", "Who gives marks": "Phrase Llama judge", "Teaching method": "GRPO", "Basic lesson first or not": "SwiPO-R", "Real harm": "Unsafe rate, loaded", "Other people's robots": "Zephyr-7B (public)"}),
          "Figure 4": (7, "left", "HOLDS: same contracts,", "nine benign turns.", {"New rules": "Safety first Turn", "Languages": "Spanish", "Long chats": "Turn ten Rephrased", "Argue, then swap the rule": "User objects", "Questions it never saw": "Held-out prompts"}),
          "Table 3": (7, "left", "Prompted", "Selectivity intervals: Appendix Table A29.", {"Judge sees the rule": "Judge sees contract", "Swapped question": "Unrelated request +0.01", "Answer style": "Greedy decoding", "Safe questions": "Unsafe minus safe"})}
norm = lambda s: re.sub(r"[^a-z0-9βλ]+", " ", s.lower().replace("’", "'")).strip()


def source(key: str) -> tuple[bool, str, Path]:
    """Return (is ours, label, file) for a source key."""
    if key in OURS:
        return True, OURS[key][0], R / OURS[key][1]
    hit = [Path(f) for f in glob.glob(str(R / "other_papers" / OTHER[key][1]))]
    if len(hit) != 1:
        raise SystemExit(f"FATAL: {key} matches {len(hit)} files")
    return False, OTHER[key][0], hit[0]


def check() -> None:
    """Refuse a quote that is not word for word in its review, and a float that names an unknown knob."""
    cache, n, bad = {}, 0, []
    for row in A + OPEN:
        for key, who, q in row[7]:
            f = source(key)[2]
            cache.setdefault(f, norm(f.read_text()))
            n += 1
            if norm(q) not in cache[f]:
                bad.append((row[2], key, who, q))
    names = [r[2] for r in A + OPEN]
    bad += [(f, x) for f, v in FLOATS.items() for x in v[4] if x not in names]
    ours = sum(source(q[0])[0] for r in A + OPEN for q in r[7])
    print(f"{len(A)} ablations and {len(OPEN)} open tasks, {n} reviewer quotes ({ours} ours, {n - ours} other papers), {len(bad)} wrong")
    if bad or len(set(names)) != len(names):
        raise SystemExit("FATAL: " + "\n".join(map(str, bad)))


if __name__ == "__main__":
    check()
