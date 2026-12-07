# Round 3: MATH4AI draft, fresh Claude reviewer (Mon Nov 30 2026, ~1 PM PST)

Draft judged: `v7_MATH4AI_4page/0_main.pdf` (5 PDF pages: main text ends on p4, references p4-5).
Deadline: Wed Dec 2 2026, 4:00 AM PST (about 38 hours). Calibration: `round3_step1.md`.

## STEP 2: what MATH4AI reviewers look for first
MATH4AI asks how mathematical foundations explain and shape AI, with "mathematical foundations of AI agents" and "stability and reliability of agentic AI" as topics; short or poster papers up to 4 pages, single-blind, non-archival. Reviewers will open at the theorem: is there a stated result, is it correct, is it non-trivial, and does the experiment test what the theorem says (not something adjacent)? They will tolerate a modest theorem if the theory-to-experiment link is tight and the takeaway is clean; they will be less impressed by a page of LLM ablation tables that the theory does not speak to.

## Math check (each statement re-derived)

| Statement (p.) | Verdict | Notes |
|---|---|---|
| Eq. 1 and Delta_theta (p1) | Correct | Delta is the DPO implicit-reward margin. Notation hides that Delta depends on the pair (y_w, y_l); write Delta_theta(I, X, y_w, y_l) once. |
| Prop. 1 Separability (p1-2) | Correct, but trivial | If pi(.|I,.) depends only on theta_I, every term of the tuple loss (including rho-bar, which uses only pi(.|I,X) and fixed pi_0) depends only on theta_I, so L = sum_I p(I) L_I(theta_I) and grad_{theta_I} L = p(I) grad L_I. The hypothesis "parameters theta_I that no other contract uses" should say "only theta_I" (no shared parameters); as written a reader can read it as "theta_I plus shared ones", for which the claim is false. |
| Corollary 1 (p2) | Correct with one caveat | p(I) = 0 for I != I0 gives zero gradient. "Leaves the conditionals at their initialization" holds for SGD and for Adam without weight decay; with AdamW's decoupled weight decay theta_I shrinks toward 0 with zero gradient, so the unseen conditionals DO move. Add "without weight decay" or "up to weight decay". The second sentence (no term depends on a difference of unseen contracts) is true and nearly vacuous. |
| Prop. 2 Identification (p2) | Correct under its assumptions | First half: policies agreeing on pi(.|I0,X) give the same L (lambda = 0), true. Second half: expected loss per pair is -q log sigma(beta Delta) - (1-q) log sigma(-beta Delta), using Delta(y_l,y_w) = -Delta(y_w,y_l); minimized at sigma(beta Delta) = q, i.e. beta Delta = logit q. This is the standard DPO/BT result (Rafailov et al. 2023; Azar et al. 2024). Two precision issues: q in (0,1) needs repeated, noisy comparisons; PKU-SafeRLHF gives one label per pair, so the empirical loss has q = 1 and no finite minimizer (Delta to infinity), which is the IPO critique; say the identification part holds regardless. "Full capacity" must mean Delta can be set per (X, pair) independently, consistent with a BT reward. |
| First-order change (p2) | Correct for SGD | g(theta - eta grad L) = g(theta) - eta <grad g, grad L> + O(eta^2) is Taylor's theorem. Training used Adam: the first step is -eta <grad g, sign(grad L)>, and later steps -eta <grad g, P grad L>. The repo's `grad_coupling.json` already handles the Adam first step; the text should say so. "Sign at the start predicts the direction of the whole run" is an empirical claim, not a consequence of the expansion. |
| Toy example sigma(theta I) (p2) | Correct | theta: 0 to 1 moves I=2 to sigma(2) = 0.881 and I=-1 to sigma(-1) = 0.269, so the unseen switch moves by 0.612. Good illustration that shared parameters can move unseen contracts more than the trained one. |
| lambda > 0 unbounded below (p2) | Correct | Scaling both answers by c < 1 leaves Delta unchanged and changes rho-bar by (1/2)(log c + log c) = log c, so L changes by lambda log c, which tends to -infinity. Needs only that the policy can move mass to other sequences (true for an LM). This deserves to be a numbered proposition: it is the paper's sharpest non-obvious statement, and the x100 / x1000 / x30 collapses are its empirical confirmation. It also means rho-bar is not an "anchor" (it pushes likelihoods down); rename it. |
| Fig. 2 caption, "mean change 0.063" (p2) | Ambiguous | If the change takes either sign, a signed mean of 0.063 is not informative; state whether it is mean |change|. |
| "One contract cannot do this, as the corollary predicts" (p2) | Overclaim | The corollary covers separate parameters; Llama shares all parameters, where the paper itself says the change "need not be small". The small one-contract movement is explained by the measured near-orthogonality of the two gradients (an empirical fact), not by the corollary. |

Arithmetic and table consistency: Table 1 gap changes match `judge_steps.json` (x10/x30/x100: 0.333/0.452/0.218 from a start of 0.025; one contract x30: -0.027 [-0.065, 0.011]). The "+0.055" bound is the SwiPO-R step, whose interval [0.010, 0.099] excludes zero, as does DPO's +0.047 [0.002, 0.091]: one-contract steps move the switch by small, resolved amounts, which is what the shared-parameter first-order term predicts; say so rather than calling it "no movement". Table 4 row "Qwen3.8-27B": check the model name.

## PART A. Acceptance probability

**MATH4AI: 60%.** **Typical AAAI-27 safety/alignment workshop: 65%.**

The draft clears the calibration bar on evidence by a wide margin (paired BCa intervals everywhere, three seeds, two backbones, three judges, a positive control) where the accepted short papers had 1-sigma bars or none. Its risk at MATH4AI is the opposite of theirs: the mathematical content is two pages of correct but elementary statements (linearity of expectation, the known DPO optimum, a Taylor step), and the one claim that would need real theory, why one-contract training barely moves the switch when all parameters are shared, is carried by an empirical gradient cosine that the PDF never reports. Page 3-4 is a dense LLM results digest (Qwen3 sizes, SimPO/KTO, MMLU, unsafe rates) that a math reviewer will see as off-call. Non-archival poster tracks accept most coherent, correct submissions, which keeps the number above 50.

Most likely reasons to reject:
1. Triviality: Prop. 1 is linearity of expectation and Prop. 2 is the textbook DPO optimum; Corollary 1 is about a parameterization (separate per-contract parameters) that no tested model has (p2).
2. Theory-experiment gap and overclaim: "The prediction holds on Llama-3.1-8B" (abstract) and "as the corollary predicts" (p2) attribute a shared-parameter result to a separate-parameter corollary.
3. Density and off-call content: five tables, the Qwen3 four-size retrain, KTO/SimPO, MMLU and the unsafe-rate paragraph on p3-4 crowd out the math; Table 2 repeats Table 3.

Strongest points:
1. A clean, falsifiable question with a two-panel diagram (Fig. 1, p1) and a synthetic check with intervals over 500 seeds (Fig. 2, p2).
2. A theory-derived diagnostic that works at LLM scale: the first-order sign predicts the direction of change in 9 of 10 trained steps and 12 of 12 seeds (p2); one-sided sign test p of about 0.011.
3. A positive control that isolates the mechanism: two contracts per request reach a judge gap of 0.477 [0.448, 0.507] at 30x, one contract with the same data -0.027 [-0.065, 0.011] (Table 1, p2), plus the unbounded-below result confirmed by collapse.

## PART B. Ten rubrics

| Rubric | Why it matters here | Score | Evidence (page/section) | One change that adds the most |
|---|---|---|---|---|
| Mathematical correctness | First thing a MATH4AI reviewer checks | 8 | All statements re-derive (table above); caveats: weight decay, q in (0,1) vs one-label data, "only theta_I" | Add the three qualifiers in one line each |
| Mathematical depth | Venue is about foundations, not bookkeeping | 4 | Props 1-2 are standard; first-order term is Taylor (p2) | Promote the shared-parameter bound and the lambda > 0 unboundedness to numbered propositions |
| Theory-to-experiment link | Theory must predict what is measured | 6 | 9/10 sign agreement (p2) but cosines (0.42-0.43 on the two no-SFT steps, at most 0.08 elsewhere) absent from the PDF | Report the cosines and tie the "+0.055" bound to them |
| Fit to the call (agents, stability) | Reviewers check scope | 6 | Intro frames contracts for agents acting for principals (p1); p3-4 reads as alignment benchmarking | Retitle sec. 4 around "what the propositions predict and what we measure" |
| Precision of statements and notation | Short theory papers live or die on this | 6 | Delta hides the pair; g defined only in prose; rho-bar called an anchor though it lowers likelihoods; Fig. 2 "mean change" sign | Define g in one display; rename rho-bar |
| Synthetic validation | Bridges proof and LLM | 7 | Fig. 2, 500 seeds, binned 95% whiskers, Spearman 0.87 [0.85, 0.90] | Add the 10 LLM steps as points on Fig. 2(b) from `grad_coupling.json` |
| Statistical rigor | Workshop bar is low; this is a strength | 8 | BCa 10k paired (sec. 3), three seeds, kappa (Table 5) | None needed |
| Novelty vs related work | Must say what is new beyond DPO folklore and CoSA | 5 | Related work (p3) positions vs CoSA, SteerLM in two sentences | One sentence: "the first result that identifies which contracts a conditioned loss can switch, with a matching positive control" |
| Readability in 4 pages | Short-paper acceptance tracks clarity (Step 1, item 7) | 4 | Five tables; p3 results paragraph covers 7 sub-findings | Cut Table 4 and Table 2, the Qwen3 and KTO/SimPO sentences |
| Claim calibration | Overclaims are easy reject reasons at theory venues | 6 | "as the corollary predicts" (p2); "The prediction holds" (abstract) | Attribute the small movement to the measured cosine, not the corollary |

**Total: 60/100.** Against the calibration papers (my rough scores on the same rubrics: Trust Paradox about 40, When Refusals Fail about 55, Biased Agents about 45), this draft is the most rigorous and correct of the four, and the least readable; it loses its points exactly where MATH4AI's call puts weight (depth, link, clarity).

## PART C. Improvements before the deadline (all text, re-analysis or existing numbers; no GPU)

| # | Improvement | What it shows | Needs | Where it goes | Rubric gain |
|---|---|---|---|---|---|
| 1 | Proposition 3 (shared parameters): Delta g = -eta <grad g, P grad L> + O(eta^2), so abs(Delta g) <= eta norm(grad g) norm(P grad L) abs(cos) + O(eta^2); then report the measured cosines (0.42 and 0.43 on the two Llama steps without SFT, lower interval end 0.24; at most 0.08 on the others) and the sign agreement (9/10 steps, 12/12 seeds). Replace "as the corollary predicts" with "as Proposition 3 predicts given the near-zero cosine". | Turns the empirical "nearly orthogonal" remark into a stated, tested prediction for the case LLMs are actually in | `numbers.tex` macros nCoupleCos*, already computed | Replaces the unnumbered first-order paragraph (p2), same length | Link +2, depth +1, calibration +2 (about +5) |
| 2 | Proposition 4 (lambda > 0): inf L = -infinity, with the existing one-line scaling proof; cite the x100, x1000 and x30 collapses (0.997 looping) as its confirmation; rename rho-bar "likelihood penalty". | Gives the paper one non-obvious, falsified-in-practice theorem about the authors' own loss | Existing text and numbers | Replaces the last paragraph of sec. 2 (same text, numbered) | Depth +1, precision +1 (about +2-3) |
| 3 | Two-contract proposition and dose curve: with opposing preferences under I1 and I2 on the same X, L contains logistic terms in Delta(I1,X) and Delta(I2,X) with opposite targets, so the switch is identified (logit q vs logit(1-q)). Add to Table 1 the 3x row (0.074 [0.043, 0.104]), the matched-budget one-contract row (0.052 [0.020, 0.085]) and held-out contracts (phrase gap 0.529 / 0.619 / 0.599 at 10x/30x/100x, start 0.068). | Closes the logic: one contract identifies nothing, two contracts identify the switch, and it generalizes to contracts never seen; the dose curve shows the threshold between 3x and 10x | Existing results on disk | Table 1 rows (+3 lines); one sentence after Prop. 2 | Link +1, novelty +1 (about +2-3) |
| 4 | Precision fixes: Prop. 1 "only through theta_I"; Corollary "without weight decay"; Prop. 2 note on q = 1 for one-label data (identification still holds); define g in one display; Delta with the pair; Fig. 2 caption "mean absolute change"; check "Qwen3.8-27B". | Removes every easy objection a careful math reviewer would raise | Text only | Inline, about 4 lines | Correctness +1, precision +2 (about +3) |
| 5 | Make room and refocus results: cut Table 4 (larger judges, Qwen3 sizes) and its paragraph, Table 2 (duplicates Table 3), the SimPO/KTO and MMLU sentences, and the "Invariance is not safety" paragraph (one clause can stay in Limitations). Lead sec. 4 with "what the propositions predict, what we measure". | Frees about a third of a page for items 1-3 and lowers density | Text only | p3-4 | Readability +2, fit +1 (about +3) |

CUT list: Table 4 and the Qwen3 paragraph; Table 2; SimPO/KTO and MMLU sentences; most of "Invariance is not safety"; the footnote list of other venues (single-blind; keep only the arXiv relation).

Expected effect of items 1-5 together: about 60 to 72 on the rubric total, acceptance about 60% to 70-72%.

## PART G. Is any NEW GPU experiment needed?

**NO**

Every top gain above comes from statements, cosines and runs that already exist. The theory's distinctive LLM-scale prediction (sign of the first-order term) is already tested (9/10 steps, 12/12 seeds), and the positive control, dose curve and held-out contracts are on disk. The one run I considered, re-evaluating existing one-contract checkpoints under four or five unseen contract pairs chosen to vary their gradient alignment with the training contract, then plotting measured change against the first-order prediction as an LLM-scale copy of Fig. 2(b), would cost about 6-8 GPU-h (five Conditional Safety evals plus judging and gradient passes) and add perhaps +1 to +3 points; items 1 and 3 above add more with no GPU and no risk to the 38-hour window. Spend the time on the propositions and the cuts.
