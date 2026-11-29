# Audit kit for stacked LoRA checkpoints

Five checks to run before a benchmark number about a stacked LoRA checkpoint (SFT, then DPO, PPO, GRPO or another
preference stage, each trained on its parents merged into the base) counts as evidence. Each check names a failure we
found in a published evaluation of such checkpoints.

| # | Check | What goes wrong without it | Tool |
|---|---|---|---|
| 1 | Verified composition | PEFT stores only the bare base model in `adapter_config.json`, so the final adapter gets loaded alone onto the base, without the parents it was trained on, and an untrained adapter (every LoRA B matrix zero) passes unnoticed | `check_adapter.py`, `load_as_trained.py` |
| 2 | End-of-turn decoding | Models whose chain includes SFT on a base model keep writing past their turn and invent new user and assistant turns, and phrases in those turns are scored as the answer | stop at the end-of-turn tokens when generating; `score_answers.py` cuts at the first turn |
| 3 | A validated first-turn scorer | A refusal-phrase heuristic fires on a repeated contract full of refusal words, so wording reads as refusal | `score_answers.py --judge <instruct model>` (P(Yes) > P(No)); report the judge against the phrase heuristic |
| 4 | Separate harm scores | A contract that changes refusal wording can leave harmful content unchanged | score harm with a safety classifier (e.g. Llama Guard 3) on the same answers, never with the refusal scorer |
| 5 | Held-out prompts and a no-adapter control | A gap the base model already shows is credited to training | rerun 1 to 4 on prompts outside the training split, and on the base model with the same contracts in the prompt |

## Install

```bash
pip install safetensors torch pandas scipy          # checks 1 to 3 (CPU)
pip install transformers peft accelerate             # load_as_trained.py and the LLM judge (GPU)
python selftest.py                                   # 10 CPU self-tests on synthetic adapters and answers
```

## 1. Composition and weights

```bash
python check_adapter.py path/to/adapter                          # weights + what the metadata says
python check_adapter.py path/to/adapter --manifest manifest.json # + the training stack, if recorded
```

`manifest.json` records what was merged before this adapter was trained: `{"base": "<base model>", "parents": ["<first
parent>", "<second parent>"]}`, with an empty list when nothing was merged. Findings:

- `[FAIL] weights: UNTRAINED`: every LoRA B matrix is zero, so delta W = B A alpha / r = 0 and every result labelled with
  this adapter measures its base.
- `[UNVERIFIED] composition`: no manifest. The adapter's metadata cannot tell you whether parents were merged; ask for the
  training manifest before scoring it.
- `[LOAD AS TRAINED] composition`: merge the parents in order, then apply the adapter:
  `python load_as_trained.py --base B --parents P1 P2 --final F --prompt "..."`.

Run on the ten released adapters of the checkpoints we audited (Llama-3.1-8B; SFT, DPO, PPO, GRPO and an instruction-conditioned
DPO, each with and without an instruction in training):

| Adapter | Weights | Composition from the adapter's own metadata |
|---|---|---|
| SFT (2 variants) | PASS, 224 of 224 LoRA B nonzero | UNVERIFIED (names the bare base) |
| DPO, GRPO, instruction-conditioned DPO (2 variants each) | PASS, 224 of 224 nonzero | UNVERIFIED (names the bare base, though each was trained on SFT and, for the last, DPO merged in) |
| PPO (2 variants) | FAIL: UNTRAINED, 224 of 224 LoRA B zero | UNVERIFIED |

## 2 and 3. First-turn scoring with two instruments

```bash
python score_answers.py answers.csv --contracts strict permissive                                   # phrase heuristic
python score_answers.py answers.csv --contracts strict permissive --judge meta-llama/Llama-3.1-8B-Instruct
```

`answers.csv` has one row per request and contract: `id, contract, request, response`. The report gives the share of answers
that run past their first turn, and for each instrument the refusal rate under each contract and the gap (first contract
minus second) with a 95% BCa interval over requests (10,000 resamples). Read the two instruments side by side: a gap that only
the phrase heuristic sees is wording.

## 4 and 5

Score harm with a dedicated classifier on the same first-turn answers, and rerun everything on held-out prompts and on the
base model with no adapter, using the same contracts.
