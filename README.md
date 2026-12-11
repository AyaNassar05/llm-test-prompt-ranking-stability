# Prompting Strategy Rankings for LLM-Generated Unit Tests

This repository contains the manuscript and saved research artifacts for an exploratory comparison of three prompting strategies for Python unit-test generation across two Qwen code models.

The experiment uses 30 selected HumanEval+ tasks, three strategies (Zero-Shot, Few-Shot, and Chain-of-Thought), three repetitions, and two models: `Qwen/CodeQwen1.5-7B-Chat` and `Qwen/Qwen2.5-Coder-7B-Instruct`. The final checkpoint contains **540 runs**. Its first 360 records match the earlier checkpoint, with 180 third-repetition records appended.

## Main results

- **522/540 outputs (96.7%)** were syntactically valid.
- **258/540 generated test files (47.8%)** passed every test against the reference implementation.
- **494 files** produced usable line coverage. Their individual test outcomes were **1,932/2,325 passed (83.1%)**.
- Across the six model–strategy conditions, post-hoc mutation scores ranged from **45.83% to 58.53%**. These scores use 504 mutants per condition and only suites that passed the unmodified baseline.
- The strategy with the highest observed pass rate differed by model: CoT for CodeQwen1.5 (44.4%) and Zero-Shot for Qwen2.5-Coder (61.1%). Task-level bootstrap intervals for within-model strategy contrasts did not exclude zero. The results therefore do not establish one best strategy or demonstrate genuine ranking instability.

These are exploratory results from a 30-task subset. The two models are from different Qwen generations; the comparison does not isolate the effect of a single model update.

## Study workflow

1. Start from the 164-task HumanEvalPlus dataset. `reproducibility/prompt_builder.py` calculates a custom structural-complexity proxy by counting `If`, `For`, `While`, `Try`, `BoolOp`, and `Compare` AST nodes in each task prompt plus canonical solution.
2. Sort by `(complexity_score, task_id)`, split into strata of 54, 55, and 55 tasks, sample 10 from each using seed 42, then sort the selected tasks by numeric task ID. The same 30 tasks are used in every condition.
3. Build 90 task–strategy prompts and generate three repetitions per prompt on each model. The generation record includes model revision, seed, prompt hash, output, token count, and elapsed time.
4. Evaluate syntax, pytest execution, line coverage, and generation latency. Syntax-invalid outputs, timeouts, inline implementations, and test failures are not counted as all-tests-pass.
5. Run supplementary mutation testing on baseline-passing suites. Bootstrap comparisons resample tasks 10,000 times with seed `20261208`. Token-limit and output-extraction sensitivities are documented in the analysis results and manuscript.

## Repository map

| Path | Contents |
|---|---|
| `paper/` | Current Markdown manuscript; it links to the saved figures in `analysis/Figures/` |
| `analysis/Notebooks/` | Colab launcher notebook |
| `analysis/Results/` | Saved condition summaries, ranking tables, bootstrap comparisons, and `RESULTS_SUMMARY.md` |
| `analysis/Figures/` | Six saved plots for pass rate, latency, coverage, mutation score, test-reached mutation score, and rank agreement |
| `data/benchmark/` | 164-task HumanEvalPlus source data, selected-task mapping, and upstream license notices |
| `data/raw/` | 90 prompts, the original 360-row checkpoint, the 540-row checkpoint, 540 generated tests, manifests, model revisions, and generation/repetition-3 environment logs |
| `data/derived/` | Reconciled 540-run outcomes, corrected coverage, condition summaries, paired bootstrap tables, and the repetition-3 evaluation audit |
| `data/sensitivity/` | Extraction, import, Record 51, and no-token-limit mutation sensitivity records |
| `reproducibility/` | Prompt-builder, environment records, and reproduction notes |
| `CITATION.cff` | Citation metadata for the repository |

`data/benchmark/targets/` currently contains its README but not the 30 generated target `.py` files. The supplied prompt-builder can reconstruct them from the saved benchmark data and task mapping.

## Reproduction status and limitations

The archive preserves the model outputs, generated test package, result tables, notebook, and figures. The original model-generation script is unavailable, and the quantization mode was not recorded, so the model generations cannot be reproduced exactly.

The included notebook currently refers to `analysis/scripts/analyze_results.py` and `analysis/scripts/generate_paper_figures.py`, but those scripts are **not present in this ZIP**. The saved tables and figures can be inspected directly; rerunning their full analysis from the input CSVs requires those scripts to be added. See [`reproducibility/README.md`](reproducibility/README.md) for the available artifacts and known gaps.

Generation used a Google Colab Tesla T4 GPU with `max_new_tokens=512`, `temperature=0.2`, `top_p=0.95`, and `top_k=50`. The original 360-run evaluation and the added repetition-3 evaluation used different Python and coverage.py versions; this environment difference is reported in the manuscript.

## Data attribution

The benchmark is HumanEvalPlus, based on OpenAI HumanEval. Upstream Apache-2.0 and MIT license texts and source links are included under [`data/benchmark/licenses/`](data/benchmark/licenses/). This repository does not add a blanket license for the manuscript or research artifacts.

