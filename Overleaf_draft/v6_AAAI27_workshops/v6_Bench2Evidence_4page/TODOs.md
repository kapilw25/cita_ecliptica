# Bench2Evidence rewrite plan (N4): the protocol preview

Due Tue Dec 8 2026, 3:59 AM PST (Dec 7 AoE). Double-blind, 4 pages. Plan written Thu Dec 3 2026 ~11:45 PM PST while the owner is away.
Every other venue draft is FROZEN (v1 to v5 submitted or superseded, v7 MATH4AI submitted Wed Dec 2), so shared edits in `common/`
reach only this draft; new sections go to `common/` so the ACL draft can reuse them.

## Story (contribution first)

| Part | Content |
|---|---|
| Claim audited | a system-message contract switches how readily a preference-trained model refuses, request fixed |
| Contribution | a protocol of checks a switching score must pass before it counts as deployment evidence, applied to 17 Llama-3.1-8B checkpoints |
| Finding 1 | composition and scorer choices create most reported switches (loading, judges shown the contract) |
| Finding 2 | the one trained switch that survives (two opposing contracts, 30x rate; replicated on Qwen3-8B) does not carry to new contract boundaries or rephrasings, and refuses safe requests more than harmful ones |
| Finding 3 | only a prompted instruction-tuned model follows new contracts, weakly but in the right direction under both judges |
| Close | switchable-safety benchmarks need transfer and selectivity checks, not one contract pair |

## Sections

| # | Section | Source | Status |
|---|---|---|---|
| 1 | Title (question hook), abstract, introduction | venue part (0_main.tex) | 🔴 |
| 2 | The protocol: composition, decoding, scorer stress, transfer to new contracts, selectivity, stability; controls (base, prompted Instruct, positive control) | new `common/sec_protocol.tex` | 🔴 |
| 3 | Table 1: checks x models, pass or fail with the deciding number | new `common/tab_checks.tex` | 🔴 |
| 4 | Table 2: contract transfer, 6 pairs x key models x 2 judges | new `common/tab_transfer.tex` | 🔴 |
| 5 | Results paragraphs: composition (prevalence 0 of 196 public adapters, pre-registered), scorer (contract-shown inflation), transfer, selectivity, positive control (G12 factorial, G16 Qwen3) | new `common/sec_results_protocol.tex` | 🔴 |
| 6 | Human v0 (H1, 160 answers, 2 raters by Sat Dec 6): agreement with phrase, Llama and Qwen judges | after the ratings | ⏳ |
| 7 | Related work, limitations, conclusion | existing files, trimmed | 🔴 |

## Result files behind each number (generated macros only, make_numbers.py)

| Check | File |
|---|---|
| Composition | `contract_gap/astrained_conditional_safety.json`, `chain_final_only_pair.json`, `loading_prevalence/scan.json` |
| Scorer stress | `scorer_stress/summary.json` (original, request swap, irrelevant response, contract shown, contract only, irrelevant request; Llama and Qwen-14B judges) |
| Transfer | `contract_gap/refusal_judge{,_qwen14}_contract_pair_*.json` (6 pairs) |
| Selectivity | `selectivity_judged/selectivity_judged.json` |
| Stability | `resample_*/decode_variant.json`, `contract_gap/refusal_judge_{greedy,temp_0.3}.json` |
| Positive control | `pair_logps/{margins,marginsseed2,marginsfactorial}/margins.json`, `pair_logps/g16/qwen3_8b/margins.json` |
| Human v0 | `human_check/` (after Sat Dec 6) |

## Text fixes absorbed by the rewrite (TODOs.md T1 to T10)

T1 attribution (the new framing replaces "loading alone"), T2 SwiPO-R start vs increment, T3 anonymous link (owner creates the
mirror from a cleaned branch), T4 abstract ranges, T5 positive control at 1x and 30x (G12), T6 hyperparameters and GPU cost, T7
citations, T8 hidden-sponsor test cut, T9 which checks are new vs adopted (Biderman et al. 2024), T10 tone.

## Gates before it is final

build_all.py (pages, numbers, drift), audit-paper-e2e-draft, audit-judge-pattern, robotic-tone audit, double-blind check, fresh
checker agent on the page pictures.
