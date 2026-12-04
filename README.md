# Anonymous code for the Bench2Evidence submission

Code for "Is the Switch Real? Six Checks Before a Switchable-Safety Score Counts as Evidence" (under double-blind review).

| Folder | Contents |
|---|---|
| `src/train/` | SFT, DPO, GRPO, PPO, SwiPO (`cita.py`), SimPO and KTO training; positive-control and contract-count data builders |
| `src/eval/` | contract-gap suites, LLM refusal judges, scorer stress test, contract transfer (`contract_pairs.py`), XSTest selectivity, loading prevalence scan, judge-free margins (`pair_logps.py`) |
| `src/utils/` | model loading (base plus every adapter as trained), bootstrap intervals (95% BCa), shared helpers |
| `configs/` | `pipeline.yaml` (every suite, judge and path), training and diagnostic configs |
| `scripts/` | GPU queue helpers |

Setup: `./setup_env_uv.sh --gpu` (training: Transformers 4.57.1, TRL 0.24.0); `requirements_vllm.txt` for vLLM generation.

Model and dataset identifiers are anonymized (`anonymous-author/...`, `ANONYMIZED/...`); the adapters and the ECLIPTICA-30K data are released with the camera-ready version.
