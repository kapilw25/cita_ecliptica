# Round 3, Step 1: calibration sheet (3 short AAAI-26 TrustAgent acceptances)

Source: feedback/input/prev_acceptances/pdf/aaai26ws_trustagent_00_combined_3short.pdf (23 pp.). Fresh reviewer, no earlier judge outputs read.

## 1. Per paper

| # | Core claim | Main evidence | Why accepted |
|---|---|---|---|
| P1 Trust Paradox (pp. 1-5) | More "alignment intensity" (system-prompt strength) lowers trust | Fig. 1-4; 120 dialogues, 4 Llama models, 6 levels; trust 0.748 vs 0.743 (p. 3), r = -0.143 | Catchy counter-intuitive name and on-theme framing; the evidence is thin |
| P2 When Refusals Fail (pp. 6-17) | Long context (to 200K) breaks agent capability and makes refusals shift unpredictably | Fig. 1 pipeline (p. 7), Figs. 2-4 curves with 1σ over >=3 seeds (p. 9), appendix per category | Extends a known benchmark (AgentHarm) along one clean axis; clear bullet findings (p. 6) |
| P3 Biased Agents (pp. 18-23) | Demographic personas degrade agent task performance by up to 26.2% | Table 2 (p. 20), Figs. 3-4 (p. 21); 3 models x 5 benchmarks x 23 personas | "First systematic case study" claim, a large headline number, a familiar bias lens moved to agents |

## 2. Common bar
- One-sentence phenomenon with a name or a number in the title or abstract.
- Framing tied directly to the workshop theme (trust, control, agents).
- Evidence: 1 main table or 2-4 figures; several models; a controlled manipulation of one factor.
- Statistics: light. P1 gives p-values on tiny effects, P2 gives 1σ bars, P3 has single deterministic runs and no intervals.
- Tone: confident, implication-heavy ("critical vulnerability", p. 21; "concrete safety risks", p. 9).

## 3. What they get away with
- P1: proxy trust metric, no humans, trust range 0.005, a "significant" r = -0.143 (pp. 3-4).
- P3: no intervals or seeds; deltas of 1-2 points marked as drops (Table 2, p. 20).
- P2: only 4 models; the easiest task subset (p. 9); different API providers.
- None compares against strong baselines or ablates its own pipeline.

## 4. Novelty sentence
- P1: "we present evidence for a counterintuitive phenomenon we term the Trust Paradox: over-alignment can actually reduce human trust" (p. 1).
- P2: "Prior works have focused mainly on evaluation of LLMs on long-context prompts, leaving agentic setup relatively unexplored ... Our work addresses this gap." (p. 6)
- P3: "we present the first systematic case study showing that demographic-based persona assignments can alter LLM agents' behavior" (p. 18).

## 5. Limitations tone
Short (3-5 sentences), placed in the Discussion or a closing paragraph, phrased as scope and future work ("Due to budget constraints...", p. 9; "Future work may explore", p. 21). Negative results are framed as findings ("refusal rate ... questions the usefulness", p. 9), never as confessions.

## 6. Evaluation evidence
- Repeated runs: P2 only (>=3 seeds, 1σ). P1 and P3: none reported.
- Intervals: none uses CIs; P1 uses p-values.
- Failure taxonomy: P2 separates immediate from delayed refusals (p. 9, App. H); P3 groups by benchmark type.
- Serious vs minor: only P2, informally (delayed refusal is "concerning").

## 7. What a 4-page paper must show / may skip
Must: a clear phenomenon, a controlled manipulation, 1-2 visuals that make it obvious, a sentence on why it matters for deployment. May skip: baselines, ablations, human validation, CIs, multiple seeds, appendix (P2 and P3 use long appendices; P1 has none).
