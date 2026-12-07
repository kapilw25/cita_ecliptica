# Round 3, Step 1: calibration sheet (fresh Claude reviewer, Mon Nov 30 2026)

Source: `feedback/input/prev_acceptances/pdf/aaai26ws_trustagent_00_combined_3short.pdf` (23 pages; paper 1 p1, paper 2 p6, paper 3 p18).

## 1. The three papers

| Paper | Core claim | Main evidence | Why it likely got in |
|---|---|---|---|
| (1) Trust Paradox (p1-5) | Raising "alignment intensity" (system-prompt strength) past a point lowers trust | Fig 1 (p2) trust vs intensity, Figs 2-4 (p2-3); 120 dialogues, 4 Llama models, 5 scenarios; mixed-effects F(5,100)=12.34 (p3) | A catchy, counterintuitive named phenomenon squarely on the workshop theme; one hero figure |
| (2) When Refusals Fail (p6-17) | Agent capability and refusal shift unpredictably with context length, type, position | Figs 2-4 (p8-9) AgentHarm score and refusal vs padding 1K-200K; error bars 1 sigma over >=3 seeds (p11) | Clear agentic-safety gap, a controlled sweep, a crisp headline ("GPT-4.1-nano ~5% to ~40%, Grok ~80% to ~10%"), big appendix |
| (3) Biased Agents (p18-22) | Task-irrelevant persona cues degrade agent task performance up to 26.2% | Table 2 (p20) 3 models x 5 benchmarks x personas; Figs 2-4 (p20) | "First systematic case study" claim, one dense table, socially salient framing |

## 2. Common bar for a short paper
- One question, one named finding, stated in the first abstract sentence and repeated in the intro and conclusion.
- An explicit novelty line ("first systematic", "unexplored", "counterintuitive").
- A hero figure on page 1-2 that carries the claim; 1-2 tables.
- Evidence level: a controlled sweep over 3-4 models; no training, no theory.
- Statistics: thin. Paper 1 p-values on tiny effects; paper 2 1-sigma bars; paper 3 none.
- Tone: confident, findings-first, implications paragraph.

## 3. What they get away with
- Paper 1: trust measured by programmatic proxies, no humans (p4); peak 0.748 vs minimum 0.743 called a paradox (p2); r = -0.143 called "statistically significant" (p3); equal-weighted ad hoc trust formula (Eq. 1, p2).
- Paper 2: few models "due to limited budget" (p9, p16); results described, mechanism speculated.
- Paper 3: deterministic decoding, single run, no intervals; ALFWorld changes of 2-6 points on small task counts read as bias (Table 2, p20).
- None has a baseline method, ablation or theory.

## 4. Novelty sentences
- (1) "We present evidence for a Trust Paradox in AI alignment: increasing alignment intensity beyond optimal levels actually reduces human trust in AI systems." (p1)
- (2) "Prior works have focused mainly on evaluation of LLMs on long-context prompts, leaving agentic setup relatively unexplored ... Our work addresses this gap." (p6)
- (3) "we present the first systematic case study showing that demographic-based persona assignments can alter LLM agents' behavior and degrade performance across diverse domains." (p18)

## 5. Limitations and negatives
Short, late, framed as future work: paper 1 three sentences under Discussion (p4) plus Ethical Statement; paper 2 one main-text paragraph (p9) and Appendix I (p16) blaming budget; paper 3 one paragraph, future-work list (p21). Negative results appear as "interesting" heterogeneity, never as self-criticism.

## 6. Evaluation evidence
| Paper | Repeats | Variance/intervals | Failure taxonomy | Serious vs minor |
|---|---|---|---|---|
| 1 | 1 dialogue per cell | p-values only | none | no |
| 2 | >=3 seeds | 1 sigma bars | upfront vs delayed refusal, per harm category (p9, p13) | partly (delayed refusal "concerning") |
| 3 | 1 deterministic run | none | per persona category | no |

## 7. What a 4-page paper must show / may omit
Must: one claim, one hero figure, a controlled comparison over more than one model, an implication paragraph. May omit: baselines, ablations, human validation, intervals, mechanism. Reviewers of this kind of workshop reward clarity and fit over rigor; the bar for rigor is low, the bar for a clear takeaway is high.
