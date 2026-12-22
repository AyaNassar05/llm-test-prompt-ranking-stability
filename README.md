# Prompting Strategy Rankings for LLM-Generated Unit Tests: An Exploratory Comparison of Two Qwen Models

This repository contains the research manuscript, experimental data, and supporting analysis artifacts for an empirical study comparing three prompting strategies for automated Python unit-test generation using two Qwen-family code models.

The study compares **Zero-Shot**, **Few-Shot**, and **Chain-of-Thought (CoT)** prompting strategies using:

- **CodeQwen1.5-7B-Chat**
- **Qwen2.5-Coder-7B-Instruct**

The experiment uses 30 selected tasks from the HumanEvalPlus benchmark. Each task–model–strategy condition was repeated three times, resulting in **540 generation records**.

## Main Findings

The final experiment produced the following overall results:

- **540 total generation records**, covering 30 tasks, 2 models, 3 prompting strategies, and 3 repetitions.
- **522/540 outputs (96.7%)** were syntactically valid.
- **258/540 generated test suites (47.8%)** passed all tests against the reference implementation.
- **494 runs** had usable line-coverage measurements.
- Across the usable runs, **1,932 out of 2,325 individual tests (83.1%)** passed.
- Supplementary mutation-testing scores ranged from **45.83% to 58.53%** across the six model–strategy conditions.

The results indicate that the best-performing prompting strategy differed between the two models. However, the statistical analysis did not establish a clear overall difference between the strategies.

The study does not identify one universally best prompting strategy or establish that strategy rankings are genuinely unstable.

These findings should be interpreted as exploratory evidence because the experiment is limited to 30 benchmark tasks and two Qwen models from different generations. Therefore, the comparison does not isolate the effect of a single model update.

## Research Questions

The study investigates two research questions:

- **RQ1:** How do Zero-Shot, Few-Shot, and Chain-of-Thought prompting strategies perform in terms of test validity, test success, code coverage, generation time, and mutation score for each model?
- **RQ2:** Do prompting strategies maintain the same performance ranking across the two models and repeated experiments, and how reliable are the observed differences?

RQ2 is exploratory. Ranking agreement and top-rank frequencies are treated as descriptive evidence rather than conclusive proof of ranking stability.

## Experimental Workflow

1. **Benchmark selection:** The study starts with the 164-task HumanEvalPlus dataset.

2. **Task complexity estimation:** A custom structural-complexity proxy is calculated using Python AST nodes. The counted node types are `If`, `For`, `While`, `Try`, `BoolOp`, and `Compare`.

3. **Stratified sampling:** Tasks are sorted by `(complexity_score, task_id)` and divided into three strata containing 54, 55, and 55 tasks. Ten tasks are sampled from each stratum without replacement using seed 42. The final selected set contains 30 tasks.

4. **Prompt construction:** Three prompting strategies are prepared for every selected task:
   - Zero-Shot
   - Few-Shot
   - Chain-of-Thought (CoT)

   Each prompt requests a complete pytest file containing three to five test functions and covering normal, boundary, and edge cases within the documented input domain.

5. **Model generation:** Each of the 90 task–strategy prompts is executed three times on each of the two pinned Qwen models.

   This produces:

   `30 tasks × 3 strategies × 3 repetitions × 2 models = 540 records`

6. **Test execution:** Generated test files are evaluated against their corresponding reference implementations. The final evaluation uses a 30-second timeout per file.

7. **Quality evaluation:** The experiment measures:
   - Syntax validity
   - All-tests-pass rate
   - Statement line coverage
   - Generation latency
   - Supplementary mutation score

8. **Statistical analysis:** Strategy comparisons use task-level results averaged across the three repetitions. Bootstrap analysis uses 10,000 resamples and seed `20261208`.

9. **Mutation testing:** Mutation testing is conducted as a supplementary post-hoc analysis on suites that pass the unmodified target.

10. **Reporting:** Results are analyzed and presented in the final research manuscript, including the study's limitations and exploratory findings.

## Model and Generation Configuration

The experiment uses two pinned Qwen-family models:

| Model | Abbreviation |
|---|---|
| CodeQwen1.5-7B-Chat | CQ1.5 |
| Qwen2.5-Coder-7B-Instruct | Q2.5C |

Generation was performed using a Google Colab Tesla T4 GPU.

The logged generation settings were:

| Parameter | Value |
|---|---|
| `max_new_tokens` | 512 |
| `temperature` | 0.2 |
| `top_p` | 0.95 |
| `top_k` | 50 |
| Repetitions per condition | 3 |
| Timeout per generated test file | 30 seconds |

The quantization mode and bit width were not recorded in the retained experiment artifacts.

## Evaluation Metrics

The study evaluates generated test suites using multiple complementary measures:

| Metric | Purpose |
|---|---|
| Syntax validity | Checks whether generated test files contain valid Python syntax. |
| All-tests-pass rate | Measures the proportion of generated suites that pass all tests against the reference implementation. |
| Statement line coverage | Measures the proportion of executable statements reached by the generated tests. |
| Generation latency | Measures the time required to generate test files. |
| Mutation score | Supplementary measure of the ability of generated tests to detect seeded faults. |

Coverage summaries include only runs with usable coverage measurements. Missing coverage values are not treated as zero.

Mutation testing was performed using `mutmut 3.10.0`. Each of the six model–strategy conditions was evaluated against 504 mutants across 29 targets that produced mutants. One target produced no mutants under the default operators. Equivalent mutants were not manually screened.

## Statistical Analysis

The statistical analysis compares the three prompting strategies across the 30 selected tasks.

- The three repetitions are averaged at the task level for strategy comparisons.
- Coverage comparisons use tasks with valid measurements for both strategies.
- Mutation comparisons use the 29 targets that produced mutants.
- Lower generation latency is considered better.
- Task-paired bootstrap analysis uses 10,000 resamples and seed `20261208`.
- Kendall's tau-b is used to describe agreement between strategy rankings across the two models in each repetition.

Because only three prompting strategies are compared, ranking statistics are interpreted cautiously and are not treated as conclusive evidence of ranking stability.

## Repository Structure

The repository is organized into the following main directories and files:

| Path | Contents |
|---|---|
| `paper/` | Research manuscript in Markdown format and its figures. |
| `data/benchmark/` | HumanEvalPlus source data, the selected 30 task files, task mapping, and upstream license notices. |
| `data/raw/` | Prompts, generation checkpoint, generated-test package and manifest, model revisions, and environment log. |
| `data/derived/` | Reconciled record-level results and derived coverage, ranking, latency, and mutation tables. |
| `data/sensitivity/` | Extraction and import sensitivity audits, including the Record 51 review. |
| `analysis/scripts/` | Scripts for saved-data analysis, test extraction, ranking, and mutation analysis. |
| `reproducibility/` | Environment requirements, prompt-builder, and reproduction instructions. |
| `CITATION.cff` | Citation metadata for the research artifact. |

## Reproducibility and Limitations

The repository provides the retained experimental records, generated test files, manifests, model revision information, environment information, and analysis artifacts.

The supplied `reproducibility/prompt_builder.py` can reconstruct the task-selection and prompt-construction process.

However, the original generation script and quantization configuration were not retained. Consequently, the exact original 540 model generations cannot be guaranteed to be regenerated from the repository.

The saved-data analysis scripts operate on the archived experimental results and do not require calling an LLM to reproduce the reported analysis.

For detailed reproduction instructions and known limitations, see:

[`reproducibility/README.md`](reproducibility/README.md)

## Dataset Attribution

The benchmark used in this research is **HumanEvalPlus**, which extends the original HumanEval benchmark with additional tests.

The original dataset contains 164 tasks. This study selects a stratified subset of 30 tasks for the experiment.

Dataset source:

https://huggingface.co/datasets/evalplus/humanevalplus

HumanEvalPlus is based on the original HumanEval benchmark. The repository includes the relevant upstream license texts and source links under:

`data/benchmark/licenses/`

## Citation

If you use this repository or refer to the research, please cite the manuscript and the associated research artifacts.

Citation metadata is provided in:

`CITATION.cff`

## Authors

- Aya Nassar
- Sohaila Ihab
