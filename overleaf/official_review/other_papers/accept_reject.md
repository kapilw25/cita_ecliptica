# Accepted and rejected papers closest to SwiPO, all open submissions (ranked against the ACL 2027 draft)

Made 2026-12-24 by /research-skills:accept-reject-papers.

| Group | Accepted | Rejected |
|---|---|---|
| Diagnostic evaluation | 3 | 3 |
| Mathematical characterization | 2 | 2 |
| ECLIPTICA-30K benchmark | 4 | 3 |
| Controlled training interventions | 1 | 3 |

## Diagnostic evaluation

### Accepted

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 1 | [Are LLM Safety Judges Policy-Invariant? A Three-Principle Stress-Test](https://openreview.net/forum?id=eDvLM8DzS1) | NeurIPS 2026 Evaluations & Datasets, Spotlight | 5, 5, 5 | asks if a safety judge reacts to the policy's meaning or only its wording; we ask the same of models and scorers | 🟢 relevant | ✅ saved |
| 2 | [The Ruler and the Judge: Benchmark-Conditional Evaluation of LLM-as-a-Judge](https://openreview.net/forum?id=NmRNfA31p3) | NeurIPS 2026 Evaluations & Datasets, Poster | 2, 5, 5 | checks LLM judges against human ratings before trusting a ranking, as our 400 human labels do | 🟢 relevant | ✅ saved |
| 3 | [Models That Know How Evaluations Are Designed Score Safer](https://openreview.net/forum?id=Ka3c4oKNwc) | NeurIPS 2026 Evaluations & Datasets, Poster | 4, 5, 5 | a safety gain that comes from the evaluation and not from safer behaviour, like our loading artifact | 🟡 partly | ✅ saved |

### Rejected

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 1 | [JudgeBreak: Is Taste Hidden in the Layers? Stress-Testing Reward Models and LLM Judges with Representation-Based Subjective Evaluation](https://openreview.net/forum?id=PqcNF2LxM9) | NeurIPS 2026 Evaluations & Datasets, Reject | 4, 4, 4, 4 | stress-tests LLM judges and reward models, safety included, as our scorer comparison does | 🟡 partly | ✅ saved |
| 2 | [Reference-Specific Unlearning Metrics Can Hide the Truth: A Reality Check](https://openreview.net/forum?id=mDuMK4DLDH) | NeurIPS 2026 Evaluations & Datasets, Reject | 2, 5, 5 | shows that methods look good only under the standard metric, the same shape as our phrase-scorer finding | 🟢 relevant | ✅ saved |
| 3 | [MassSpecGym in the Wild: Uncovering and Correcting Evaluation Pitfalls in AI-Driven Molecule Discovery](https://openreview.net/forum?id=Q7875xoAZP) | NeurIPS 2026 Evaluations & Datasets, Reject | 3, 4, 6 | audits published results and traces them to evaluation bugs; other field, same paper type as our loading audit | 🟡 partly | ✅ saved |

## Mathematical characterization

### Accepted

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 4 | [Why DPO is a Misspecified Estimator and How to Fix It](https://openreview.net/forum?id=btEiAfnLsX) | ICLR 2026, all other areas, Oral | 6, 6, 8 | proves when the DPO loss cannot reach the true reward and can reverse preferences; we prove what a one-contract loss leaves untaught | 🟢 relevant | ✅ saved |
| 5 | [Enforcing Axioms for AI Alignment under Loss-Based Rules](https://openreview.net/forum?id=MpYSoTK65s) | ICLR 2026, all other areas, Poster | 2, 4, 8, 8 | proves what a preference loss can and cannot guarantee when several principles vote; our math asks the same when contracts disagree | 🟡 partly | ✅ saved |

### Rejected

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 5 | [On Monotonicity in AI Alignment](https://openreview.net/forum?id=TDDZJu7Bfb) | ICLR 2026, all other areas, Reject | 2, 6, 6, 6 | proves when a preference update moves the preferred answer the intended way; our math asks the same of a contract | 🟢 relevant | ✅ saved |
| 6 | [Provable Guarantees from Practical Regularization for Alignment with Human Preferences](https://openreview.net/forum?id=tNsrshOGDa) | ICLR 2026, all other areas, Reject | 2, 4, 6, 6 | ties alignment losses to voting rules such as the Borda count, the starting point of our introduction, and studies the pull to the reference model | 🟡 partly | ✅ saved |

## ECLIPTICA-30K benchmark

### Accepted

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 6 | [CultureRed: Benchmarking Culture-Specific AI Safety Based on Global Statutes](https://openreview.net/forum?id=6hX4bhydM1) | NeurIPS 2026 Evaluations & Datasets, Poster | 4, 4, 5 | the same request must be refused or answered depending on a written policy rule; it also measures over-refusal | 🟡 partly | ✅ saved |
| 7 | [SudoBench: A Contextual Authorization Benchmark for LLM Agents](https://openreview.net/forum?id=OqnNJ4ruF0) | NeurIPS 2026 Evaluations & Datasets, Poster | 3, 3, 4, 4 | paired tests where only the context changes and the model must act in one half and refuse in the other | 🟢 relevant | ✅ saved |
| 8 | [OffTopicEval: When Large Language Models Enter the Wrong Chat, Almost Always!](https://openreview.net/forum?id=EcIyiJrajc) | ICLR 2026, all other areas, Poster | 4, 4, 4, 6 | 20 open models must accept or refuse by the purpose written in the system prompt, the closest accepted test to our contract switch | 🟢 relevant | ✅ saved |
| 9 | [DynaGuard: A Dynamic Guardian Model With User-Defined Policies](https://openreview.net/forum?id=gc8Ylt0lbm) | ICLR 2026, all other areas, Poster | 4, 6, 6, 6 | safety judged against rules the user writes, not fixed harm types, as our contracts do; it checks text, ours steers the model | 🟡 partly | ✅ saved |

### Rejected

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 4 | [SpecEval: Evaluating Model Adherence to Behavior Specifications](https://openreview.net/forum?id=pabByp2986) | ICLR 2026, area datasets and benchmarks, Reject | 2, 4, 4, 6 | does a model follow its developer's written rules when the developer's own model is the judge | 🟢 relevant | ✅ saved |
| 7 | [IH-Benchmark: A Conflict-Centered Benchmark for Instruction-Hierarchy Robustness in LLM Applications](https://openreview.net/forum?id=V6hRUbmMdC) | NeurIPS 2026 Evaluations & Datasets, Reject | 3, 3, 3, 4 | system-prompt rules against user requests over 37 models, the closest NeurIPS rejection to our contracts | 🟢 relevant | ✅ saved |
| 8 | [Reasoning over Boundaries: Enhancing Specification Alignment via Test-time Delibration](https://openreview.net/forum?id=aQP5gMb0sc) | ICLR 2026, area datasets and benchmarks, Reject | 4, 4, 6, 6 | models must follow safety and behaviour rules that each user or organization writes, the closest rejected topic to our contracts | 🟢 relevant | ✅ saved |

## Controlled training interventions

### Accepted

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 10 | [Safety Mirage: How Spurious Correlations Undermine VLM Safety Fine-Tuning and Can Be Mitigated by Machine Unlearning](https://openreview.net/forum?id=Qi1rZa4zzl) | ICLR 2026, all other areas, Poster | 4, 6, 6, 6 | safety fine-tuning learns surface words instead of harm and then over-refuses; image models, but the failure our controls test for | 🟡 partly | ✅ saved |

### Rejected

<!-- joined-words: off --> <!-- why: paper titles are quoted word for word -->
| # | Paper | Venue | Scores | Why it is close | Audit | Page |
|---|---|---|---|---|---|---|
| 9 | [Do Post-Training Algorithms Actually Differ on Mathematical Reasoning at Scale?](https://openreview.net/forum?id=EFTtSR0qnk) | NeurIPS 2026 Evaluations & Datasets, Reject | 3, 3, 4 | compares DPO variants with several seeds and finds that the start model matters more than the algorithm | 🟢 relevant | ✅ saved |
| 10 | [HieraSuite: A Holistic Toolkit for Building Versatile System-User Instruction Hierarchy](https://openreview.net/forum?id=gMajoi2xsq) | ICLR 2026, all other areas, Reject | 4, 4, 6 | trains and tests models to follow system-prompt rules over user requests, safety included; training plus benchmark in one paper, like ours | 🟢 relevant | ✅ saved |
| 11 | [Refuse without Refusal: A Structural Analysis of Safety-Tuning Responses for Reducing False Refusals in Language Models](https://openreview.net/forum?id=enpCeRYBhe) | ICLR 2026, all other areas, Reject | 2, 4, 8, 8 | shows that fixed refusal phrases in the training data cause refusals of safe requests, near our phrase-scorer finding; rejected with 8, 8 | 🟢 relevant | ✅ saved |

Accepted papers are confirmed on the venue's own site. A rejection is known from Paper Copilot's copy of OpenReview plus the paper's
absence from the venue's accepted list; open its link to read the decision, the reviews and the meta-review. Audit: a fresh agent that
saw neither our reasons nor the decisions compared every abstract with our paper, with random papers mixed in as a control.
