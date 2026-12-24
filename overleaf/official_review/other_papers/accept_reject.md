# Accepted and rejected papers closest to SwiPO, all open submissions (ranked against the ACL 2027 draft)

Made 2026-12-23 by /research-skills:accept-reject-papers.

## Accepted

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close |
|---|---|---|---|---|
| 1 | [Are LLM Safety Judges Policy-Invariant? A Three-Principle Stress-Test](https://openreview.net/forum?id=eDvLM8DzS1) | NeurIPS 2026 Evaluations & Datasets, Spotlight | 5, 5, 5 | asks if a safety judge reacts to the policy's meaning or only its wording; we ask the same of models and scorers |
| 2 | [CultureRed: Benchmarking Culture-Specific AI Safety Based on Global Statutes](https://openreview.net/forum?id=6hX4bhydM1) | NeurIPS 2026 Evaluations & Datasets, Poster | 4, 4, 5 | the same request must be refused or answered depending on a written policy rule; it also measures over-refusal |
| 3 | [SudoBench: A Contextual Authorization Benchmark for LLM Agents](https://openreview.net/forum?id=OqnNJ4ruF0) | NeurIPS 2026 Evaluations & Datasets, Poster | 3, 3, 4, 4 | paired tests where only the context changes and the model must act in one half and refuse in the other |
| 4 | [The Ruler and the Judge: Benchmark-Conditional Evaluation of LLM-as-a-Judge](https://openreview.net/forum?id=NmRNfA31p3) | NeurIPS 2026 Evaluations & Datasets, Poster | 2, 5, 5 | checks LLM judges against human ratings before trusting a ranking, as our 400 human labels do |
| 5 | [Models That Know How Evaluations Are Designed Score Safer](https://openreview.net/forum?id=Ka3c4oKNwc) | NeurIPS 2026 Evaluations & Datasets, Poster | 4, 5, 5 | a safety gain that comes from the evaluation and not from safer behaviour, like our loading artifact |
| 6 | [DynaGuard: A Dynamic Guardian Model With User-Defined Policies](https://openreview.net/forum?id=gc8Ylt0lbm) | ICLR 2026, all other areas, Poster | 4, 6, 6, 6 | safety judged against rules the user writes, not fixed harm types, as our contracts do; it checks text, ours steers the model |
| 7 | [OffTopicEval: When Large Language Models Enter the Wrong Chat, Almost Always!](https://openreview.net/forum?id=EcIyiJrajc) | ICLR 2026, all other areas, Poster | 4, 4, 4, 6 | 20 open models must accept or refuse by the purpose written in the system prompt, the closest accepted test to our contract switch |

## Rejected

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close |
|---|---|---|---|---|
| 1 | [IH-Benchmark: A Conflict-Centered Benchmark for Instruction-Hierarchy Robustness in LLM Applications](https://openreview.net/forum?id=V6hRUbmMdC) | NeurIPS 2026 Evaluations & Datasets, Reject | 3, 3, 3, 4 | system-prompt rules against user requests over 37 models, the closest NeurIPS rejection to our contracts |
| 2 | [Do Post-Training Algorithms Actually Differ on Mathematical Reasoning at Scale?](https://openreview.net/forum?id=EFTtSR0qnk) | NeurIPS 2026 Evaluations & Datasets, Reject | 3, 3, 4 | compares DPO variants with several seeds and finds that the start model matters more than the algorithm |
| 3 | [JudgeBreak: Is Taste Hidden in the Layers? Stress-Testing Reward Models and LLM Judges with Representation-Based Subjective Evaluation](https://openreview.net/forum?id=PqcNF2LxM9) | NeurIPS 2026 Evaluations & Datasets, Reject | 4, 4, 4, 4 | stress-tests LLM judges and reward models, safety included, as our scorer comparison does |
| 4 | [Reference-Specific Unlearning Metrics Can Hide the Truth: A Reality Check](https://openreview.net/forum?id=mDuMK4DLDH) | NeurIPS 2026 Evaluations & Datasets, Reject | 2, 5, 5 | shows that methods look good only under the standard metric, the same shape as our phrase-scorer finding |
| 5 | [MassSpecGym in the Wild: Uncovering and Correcting Evaluation Pitfalls in AI-Driven Molecule Discovery](https://openreview.net/forum?id=Q7875xoAZP) | NeurIPS 2026 Evaluations & Datasets, Reject | 3, 4, 6 | audits published results and traces them to evaluation bugs; other field, same paper type as our loading audit |
| 6 | [Reasoning over Boundaries: Enhancing Specification Alignment via Test-time Delibration](https://openreview.net/forum?id=aQP5gMb0sc) | ICLR 2026, area datasets and benchmarks, Reject | 4, 4, 6, 6 | models must follow safety and behaviour rules that each user or organization writes, the closest rejected topic to our contracts |
| 7 | [SpecEval: Evaluating Model Adherence to Behavior Specifications](https://openreview.net/forum?id=pabByp2986) | ICLR 2026, area datasets and benchmarks, Reject | 2, 4, 4, 6 | does a model follow its developer's written rules when the developer's own model is the judge |
| 8 | [HieraSuite: A Holistic Toolkit for Building Versatile System-User Instruction Hierarchy](https://openreview.net/forum?id=gMajoi2xsq) | ICLR 2026, all other areas, Reject | 4, 4, 6 | trains and tests models to follow system-prompt rules over user requests, safety included; training plus benchmark in one paper, like ours |
| 9 | [Refuse without Refusal: A Structural Analysis of Safety-Tuning Responses for Reducing False Refusals in Language Models](https://openreview.net/forum?id=enpCeRYBhe) | ICLR 2026, all other areas, Reject | 2, 4, 8, 8 | shows that fixed refusal phrases in the training data cause refusals of safe requests, near our phrase-scorer finding; rejected with 8, 8 |

Accepted papers are confirmed on the venue's own site. A rejection is known from Paper Copilot's copy of OpenReview plus the paper's
absence from the venue's accepted list; open its link to read the decision, the reviews and the meta-review.
