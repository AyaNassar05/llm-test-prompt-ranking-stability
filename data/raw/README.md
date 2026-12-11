# Prompting Strategy Rankings for LLM-Generated Unit Tests

This repository contains the manuscript and supporting artifacts for an empirical comparison of three prompting strategies for Python unit-test generation.

The study compares **Zero-Shot**, **Few-Shot**, and **Chain-of-Thought (CoT)** prompts across two pinned Qwen-family code models on 30 HumanEval tasks. It now contains 540 generation records: three repetitions for each task, model, and strategy condition. The first 360 records are unchanged; repetition 3 adds 180 runs.

## Main findings

- 522 of 540 generated test files (96.7%) were syntactically valid.
- 258 of 540 files (47.8%) passed all tests against the reference implementation.
- The 494 files with usable coverage executed 1,932 of 2,325 individual tests (83.1%).
- Supplementary post-hoc mutation scores ranged from 45.83% to 58.53% across conditions (504 mutants per condition). All paired strategy intervals included zero.
- Excluding the 22 outputs that reached `max_new_tokens` changed the descriptive bootstrap leader only for CodeQwen1.5 syntax validity. Mutation scores were rerun after excluding the two capped suites that had passed baseline tests.
- Observed strategy rankings varied by model and metric. The evidence does not identify one universally best strategy or establish genuine ranking instability.

These are exploratory results for a 30-task subset and two pinned model revisions from different Qwen generations; the comparison does not isolate the effect of a single model update.

## Workflow

1. Start with the 164-task HumanEvalPlus dataset. The supplied `reproducibility/prompt_builder.py` computes a structural complexity proxy by counting AST nodes of types `If`, `For`, `While`, `Try`, `BoolOp`, and `Compare` in each task's prompt plus canonical solution. Each `BoolOp` or `Compare` AST node adds one to the score.
2. Sort tasks by `(complexity_score, task_id)`, split the ordered list into strata of 54, 55, and 55, sample 10 tasks from each stratum with seed 42, and sort the selected tasks by numeric HumanEval task ID. The same 30 tasks are used for every model and strategy.
3. Construct 90 prompts (30 tasks × three strategies) and generate with two pinned Qwen-family models, three repetitions per condition, on a Google Colab T4 GPU. The original generation script and quantization mode were not retained, so the archived model generations cannot be reproduced exactly.
4. Preserve the original checkpoint and generation files, the appended repetition-3 checkpoint, generated-test packages, manifests, environment logs, model revisions, and reconciled record-level outcomes.
5. Evaluate syntax, test execution, coverage, latency, and rankings. Task-paired bootstrap analyses use 10,000 resamples and seed `20261208`. Mutation testing is a separate post-hoc analysis of baseline-passing suites.
6. Analyze results with and without token-limit outputs, run extraction and import-related sensitivity checks, and report bounded findings and limitations in the manuscript.

## Repository map

| Path | Contents |
|---|---|
| `paper/` | Current Markdown manuscript and two figures |
| `data/benchmark/` | HumanEvalPlus source data, the 30 selected task files, task mapping, and upstream license notices |
| `data/raw/` | Prompts, original checkpoints, `checkpoint_final_rep3.jsonl`, generated-test packages and manifests, model revisions, and environment logs |
| `data/derived/` | 540 record-level results, corrected coverage, protocol audit, condition summaries, bootstrap rankings, mutation tables, and token-limit sensitivity tables |
| `data/sensitivity/` | Extraction/import checks and the no-token-limit mutation rerun |
| `analysis/scripts/` | Saved-data analysis, extraction, coverage, mutation, protocol-audit, and manuscript-update scripts |
| `reproducibility/` | Environment requirements, supplied prompt-builder, and reproduction instructions |
| `CITATION.cff` | Citation metadata for this research artifact |

## Reproduction

See [`reproducibility/README.md`](reproducibility/README.md) for commands and environment differences. The saved-data analyses do not call an LLM. Generation used a T4 GPU and the recorded sampling settings; quantization mode and the original generation script are unavailable.

## Data attribution

The benchmark data are from HumanEvalPlus and are based on OpenAI HumanEval. Copies of the upstream Apache-2.0 and MIT license texts and source links are included in [`data/benchmark/licenses/`](data/benchmark/licenses/). This repository does not add a blanket project license for the manuscript or research artifacts.
