# Prompting Strategy Rankings for LLM-Generated Unit Tests

This repository contains the current research manuscript and the supporting data and analysis artifacts for an empirical comparison of three prompting strategies for Python unit-test generation.

The study compares **Zero-Shot**, **Few-Shot**, and **Chain-of-Thought (CoT)** prompts across two pinned Qwen-family code models on 30 HumanEval tasks. The archived experiment contains 360 generation records: two repetitions for each task, model, and strategy condition.

## Main findings

- 348 of 360 generated test files (96.7%) were syntactically valid.
- 178 of 360 files (49.4%) passed all tests against the reference implementation.
- The 328 files with usable coverage executed 1,271 of 1,524 individual tests (83.4%).
- Supplementary post-hoc mutation scores ranged from 45.24% to 56.55% across conditions. Task-paired bootstrap intervals for the reported strategy contrasts included zero.
- The observed strategy rankings varied by model and metric. The available evidence does not identify one universally best strategy or establish genuine ranking instability.

These are exploratory results for a 30-task subset and two model revisions. The two model revisions come from different Qwen generations, so the comparison does not isolate the effect of a single model update.

## Workflow

1. Start with the 164-task HumanEvalPlus dataset. The supplied `reproducibility/prompt_builder.py` computes a structural complexity proxy by counting AST nodes of types `If`, `For`, `While`, `Try`, `BoolOp`, and `Compare` in each task's prompt plus canonical solution. Each `BoolOp` or `Compare` AST node adds one to the score.
2. Sort tasks by `(complexity_score, task_id)`, split the ordered list into strata of 54, 55, and 55, sample 10 tasks from each stratum with seed 42, and sort the selected tasks by numeric HumanEval task ID. The same 30 tasks are used for every model and strategy.
3. Construct 90 prompts (30 tasks × three strategies) and generate tests with two pinned Qwen-family models, two repetitions per condition, on a Google Colab T4 GPU. The original generation script and quantization mode were not retained; prompt construction can be recreated, but the 360 model generations cannot be regenerated exactly from this repository.
4. Preserve the generation records, generated test package, manifests, environment log, model revisions, and final reconciled record-level outcomes.
5. Evaluate syntax, test execution, coverage, latency, and ranking summaries. Task-paired bootstrap analyses use 10,000 resamples and seed `20261208`. Mutation testing is a separate post-hoc analysis of baseline-passing suites.
6. Run extraction and import-related sensitivity checks, then report the bounded findings and limitations in the manuscript.

## Repository map

| Path | Contents |
|---|---|
| `paper/` | Current Markdown manuscript and its two figures |
| `data/benchmark/` | HumanEvalPlus source data, the 30 selected task files, task mapping, and upstream license notices |
| `data/raw/` | Prompts, one generation checkpoint, generated-test package and manifest, model revisions, and environment log |
| `data/derived/` | Reconciled record-level data and the final coverage, ranking, latency, and mutation tables |
| `data/sensitivity/` | Extraction and import sensitivity audits, including the Record 51 review |
| `analysis/scripts/` | Saved-data analysis, test-extraction, ranking, and mutation-analysis scripts |
| `reproducibility/` | Environment requirements, the supplied prompt-builder, and run instructions |
| `CITATION.cff` | Citation metadata for this research artifact |

## Reproduction

See [`reproducibility/README.md`](reproducibility/README.md) for commands and known limitations. The saved-data analyses do not call an LLM. The original Colab run used a T4 GPU and pytest 9.2.0; the quantization mode and original generation script are unavailable.

## Data attribution

The benchmark data are from HumanEvalPlus and are based on OpenAI HumanEval. Copies of the upstream Apache-2.0 and MIT license texts and source links are included in [`data/benchmark/licenses/`](data/benchmark/licenses/). This repository does not add a blanket project license for the manuscript or research artifacts.
