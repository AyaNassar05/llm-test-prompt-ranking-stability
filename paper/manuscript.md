# Stability of Prompting Strategy Rankings for Automated Unit Test Generation Across LLM Versions

**Aya Nassar · Sohaila Ihab**

## Abstract

Large language models can generate unit tests quickly, but the quality of those tests depends on both the model and the prompting strategy. This study compares Zero-Shot, Few-Shot, and Chain-of-Thought prompting for Python unit-test generation across two pinned Qwen-family code models and a stratified subset of 30 HumanEval tasks. The archived experiment contains 360 generations, with two repetitions per task–model–strategy condition. Of the generated test files, 348 (96.7%) were syntactically valid and 178 (49.4%) passed all tests against the reference implementations. The 328 files with usable coverage executed 1,271 of 1,524 individual tests (83.4%); statement coverage was near its ceiling in most conditions. A separate post-hoc mutation analysis evaluated only baseline-passing suites and produced raw condition scores from 45.24% to 56.55% over 504 mutants per condition. Task-paired bootstrap intervals included zero for the reported strategy contrasts. The observed rankings varied by model and metric, but the evidence does not establish a universally best prompting strategy or genuine ranking instability. The study is exploratory and is limited by 30 tasks, two repetitions, undocumented quantization, and the absence of the original model-generation script.

**Keywords:** Large Language Models; automated unit-test generation; prompt engineering; HumanEval; coverage; mutation testing; latency; ranking stability

## 1. Introduction

Software testing helps detect defects and maintain software quality. Unit testing focuses on individual functions or methods, but writing meaningful tests can be time-consuming. Large Language Models (LLMs) create new opportunities to generate tests from source code and natural-language descriptions. Existing systems combine generation with validation and repair, or guide generation through structural information and method decomposition [1–3]. Empirical studies also show that prompt design can affect generated-test quality [4, 5].

LLM behavior can change as model versions and surrounding systems evolve. Such changes may alter application performance and prompt effectiveness [6]. Longitudinal studies of industrial LLM-based test generation likewise show why point-in-time evaluations may miss regressions across evaluation cycles [7, 9]. This motivates a focused question: when the model configuration changes, does the relative ordering of prompting strategies remain the same? A strategy that ranks first for one model variant may not remain first for another.

This study compares Zero-Shot, Few-Shot, and Chain-of-Thought prompting for Python unit-test generation using two pinned Qwen-family code models and a fixed subset of HumanEval tasks. It asks:

- **RQ1:** How do the prompting strategies differ in test quality and generation efficiency for each evaluated model?
- **RQ2:** Does the relative ranking of these strategies remain stable across the selected model variants?

The paper reports file-level all-tests-pass outcomes as the primary test-quality measure, alongside syntax validity, statement and body-only coverage, generation latency, and a supplementary post-hoc mutation analysis. It also examines task-level uncertainty in strategy comparisons. The study is a bounded empirical comparison; the two model revisions are from different Qwen generations, so the results do not isolate the effect of a single model update.

## 2. Related Work

### 2.1 LLMs for Automated Unit-Test Generation

Several studies use LLMs to generate and validate unit tests. ChatUniTest combines adaptive focal context with a generation–validation–repair process [1]. CasModaTest separates test-prefix and test-oracle generation, then assembles and executes the results [2]. HITS uses method slicing to decompose complex methods and guide generation toward line and branch coverage [3]. These systems show how context selection, decomposition, and validation can affect generated tests.

Empirical work has also examined generated-test limitations. Andrzejewski et al. study Python test generation across examples with different difficulty and compare prompting approaches, including examples and Chain-of-Thought [5]. Ferrer and Chicano examine context enrichment for Java unit-test generation across projects and model backends, considering coverage and execution/token costs [8].

### 2.2 Prompt Engineering for Test Generation

Prompt design is one factor in the reliability and quality of generated tests. Ouédraogo et al. evaluate five prompting techniques—including Zero-Shot, Few-Shot, and Chain-of-Thought—across four LLMs and multiple Java datasets [4]. They report that prompting strategy can affect outcomes and document failures such as hallucinated symbols and compilation errors. Andrzejewski et al. provide complementary evidence in Python and show that prompting effects depend on model and task difficulty [5]. The present study extends this line of inquiry by examining the relative ordering of prompting strategies across two selected model variants.

### 2.3 Model Evolution and Ranking Stability

Research on evolving LLM APIs motivates regression testing because provider-side updates can change application behavior and prompt effectiveness [6]. Azanza et al. describe continuous evaluation of LLM-based test generation in industry [7]; a later journal study reports a 20-month evaluation across six cycles and documents performance regressions in the LLM tool ecosystem [9]. Prompt-ranking stability has also been studied outside unit testing. Du et al. examine ranking variation across random seeds and evaluation subsets, motivating explicit stability analysis [10]. This study applies that concern to prompting strategies for Python unit-test generation.

### 2.4 Research Gap

Prior work has examined LLM-based test generation, prompt-engineering strategies, evolving LLM systems, and prompt-ranking variation. The question here is whether the relative performance ordering of a fixed set of prompting strategies is consistent across two selected Qwen-family model variants under fixed benchmark, prompt, and generation conditions. The contribution is an exploratory comparison of ranking behavior in this setting, not a new continuous-evaluation framework.

## 3. Methodology

### 3.1 Research Design

We used a controlled comparison of three prompting strategies across two pinned Qwen-family code models. The same 30 benchmark tasks were used for every model and strategy. Each task–model–strategy combination had two repetitions, yielding 30 × 2 × 3 × 2 = 360 generation records. The original model generations and primary execution results remain the main experiment; the mutation analysis and extraction/import checks reported below are separate post-hoc analyses or sensitivities.

### 3.2 Benchmark Dataset and Task Selection

The starting population was the 164 records in the HumanEvalPlus raw dataset [12], corresponding to the HumanEval task set [11]. The supplied `prompt_builder.py` identifies itself as the code used in notebook cell 3. It parses the concatenation of each task’s `prompt` and `canonical_solution`, then increments a custom complexity score once for each AST node of type `If`, `For`, `While`, `Try`, `BoolOp`, or `Compare`. Thus, `BoolOp` and `Compare` contribute once per AST node, not once per individual `and`/`or` or comparison operator. A `SyntaxError` assigns that task a score of zero.

Tasks are sorted by `(complexity_score, task_id)` and split at the one-third and two-third list boundaries, yielding strata of 54, 55, and 55 tasks. The code samples 10 tasks without replacement from each stratum using `random.Random(42)`, then sorts the selected tasks by numeric HumanEval task ID. This is stratified random sampling using a custom AST-node complexity proxy; the score is not a standard complexity measure. The same 30-task subset is used across all models and prompting strategies.
The notebook-supported coverage baseline is 164 executable statements across the 30 target files. One packaged baseline CSV sums to 194 and conflicts with the notebook calculation. A separate archived `line_coverage_all.csv` differs from the corrected record-level coverage on 66 records; both inconsistent files are superseded for the reported analyses by the verified baseline and reconciled record-level table. Statement coverage includes the function-definition statement, which runs on import, so body-only coverage is also reported as a secondary measure.

### 3.3 Language Models

The evaluated models were CodeQwen1.5-7B-Chat (`Qwen/CodeQwen1.5-7B-Chat`, revision `7b0cc3380fe815e6f08fe2f80c03e05a8b1883d8`) and Qwen2.5-Coder-7B-Instruct (`Qwen/Qwen2.5-Coder-7B-Instruct`, revision `c03e6d358207e414f1eca0bb1891e29f1db0e242`). These revisions belong to different Qwen generations; the comparison does not isolate a single model-version change.

### 3.4 Prompting Strategies and Prompt Construction

The three strategies were Zero-Shot, Few-Shot, and Chain-of-Thought (CoT). The supplied prompt-builder defines shared instructions to use pytest and import the target function; write three to five test functions; cover normal, boundary, and edge cases within the documented input domain; derive expected outputs from documented behavior; avoid modifying the target or using reference tests; keep tests deterministic and independent without mocks; use `pytest.approx` for floating-point values but not integers or booleans; avoid duplicate cases; and return a complete Python file without explanations or Markdown fences.

Few-Shot adds one example intended to illustrate test-file structure. CoT asks the model to consider expected behavior, input types, normal cases, boundary values, and edge cases, and instructs it not to include its reasoning in the response. The prompt-builder creates the benchmark target files and the 90 task–strategy prompts; it does not run model generation.

### 3.5 Experimental Procedure

#### 3.5.1 Generation Environment and Configuration

Generation used a Tesla T4 GPU with approximately 14.56 GB of memory. The environment log records Python 3.13.16, PyTorch 2.14.1+cu130, Transformers 4.39.3, Accelerate 0.29.3, BitsAndBytes 0.50.2, and Tokenizers 0.15.2. Sampling used `do_sample=true`, temperature 0.2, top-p 0.95, top-k 50, and `max_new_tokens=512`. The same seed was used across the two models for each matched task–strategy–repetition. Prompt hashes, generation outputs, token counts, elapsed times, and token-limit flags are retained in checkpoint records.

The author reports pytest 9.2.0; the archived notebook itself reports only that pytest was available. The notebook records coverage.py 7.17.5. The quantization mode and bit width are undocumented. The BitsAndBytes package version does not establish whether quantization was enabled.

#### 3.5.2 Output Collection and Code Extraction

Generation records are stored in JSONL checkpoints, and a manifest maps each record to its task, model, strategy, repetition, and test-file name. The notebook’s packaging function, `clean_generated_code()`, removes Markdown fence-marker lines but retains other text. As a result, explanatory prose after the closing fence remained in record 51 and caused a syntax error.

A deterministic first-code-block extraction was performed separately. It matched 359 of 360 packaged files and produced 349 syntactically valid files, compared with 348 in the original packaged set. Record 51 is the only difference. Its extracted test file was rerun in an isolated copy against HumanEval/92 (`any_int`) using Python 3.12.16, pytest 9.2.0, and coverage.py 7.18.0: two test functions passed and two failed because they expected `TypeError` for non-integer inputs, whereas the target returns `False`. Coverage was 3/3 executable statements (100%), including the function-definition line. This sensitivity changes record 51 from syntax error to test failure; it does not add an all-tests-pass file or replace the primary 360-record table.

Although prompts prohibited Markdown fences, 281/360 outputs began with a fence; 276 closed it and five did not. Fourteen outputs reached the 512-token limit. Of the 348 syntactically valid packaged files, 46 did not contain the requested three to five top-level test functions. These protocol-compliance outcomes are reported rather than silently repaired.

#### 3.5.3 Static Validation and Test Execution

The archived final runner used a 30-second timeout per generated test file. Two earlier pilot cells used 15 seconds and are not the main-run setting. The runner records syntax errors, timeouts, inline implementations, test failures, and successful executions separately. Task-to-source mapping checks found that all 30 selected task IDs matched their benchmark target implementations. Coverage summaries use only records with usable measurements; missing coverage is not assigned zero.

#### 3.5.4 Supplementary Mutation Testing

Mutation testing was not installed in the original Colab run. A separate post-hoc analysis used mutmut 3.10.0 against the 30 benchmark targets. Only generated test files that passed all tests against the unmodified target were eligible: 178 of 360 files. The six grouped condition baselines passed before mutation testing. Each condition was tested against the same target set; mutmut generated 504 mutants per condition across 29 targets. `count_distinct_characters.py` produced no mutants under the default operators.

The overall score follows mutmut’s exported calculation: `(killed + timed-out mutants) / all non-skipped mutants`. Mutants classified as `no tests` count as not killed. A secondary test-reached score excludes `no tests` mutants. One mutant timed out in each Few-Shot condition; mutmut counts timeouts as killed in its exported score. Equivalent mutants were not manually screened, so the reported scores are raw tool scores. This analysis used Python 3.12.16, pytest 9.2.0, coverage.py 7.18.0, and mutmut 3.10.0 rather than the original Colab Python 3.13.16 environment [13].

### 3.6 Evaluation Metrics

**All-tests-pass rate** is the primary test-quality outcome. A file counts as passing only when its pytest run completed with exit code zero. Syntax errors, timeouts, inline implementations, and files with any failed test do not count as all-pass.

**Syntax validity** records whether the extracted file parses. **Statement coverage** is the proportion of the 164 executable statements reached. **Body-only coverage** excludes the function-definition statement from numerator and denominator. Coverage is reported separately from pass/fail because it measures execution, not assertion correctness.

**Per-test pass rate** is reported as a secondary descriptive outcome for tests in records with usable execution results. **Generation latency** is the recorded elapsed time for one output under the logged hardware, software, model revision, and generation settings. **Mutation score** is supplementary and post hoc, with denominator and `no tests` handling specified above.

### 3.7 Data Processing and Statistical Analysis

The two repetitions were averaged within each task for the original task-level ranking analyses. Paired differences and 95% percentile intervals were estimated using 10,000 bootstrap resamples with seed `20261208`. Coverage comparisons use tasks with measurements for both strategies; top-rank frequencies use complete-case tasks observed for all three strategies. Lower latency is treated as better for top-rank frequency. Mutation contrasts use the separately saved task-level bootstrap over the 29 targets that generated mutants. Kendall’s tau is retained only as a descriptive latency-rank summary. Full pairwise estimates are preserved in the ranking analysis addendum.
## 4. Results

### 4.1 Overall Outcomes

Of 360 generated outputs, 348 (96.7%) were syntactically valid. A total of 178 files (49.4%) passed every test; 150 (41.7%) had at least one test failure among those with usable coverage, 18 (5.0%) timed out, 12 (3.3%) had syntax errors, and two (0.6%) contained inline implementations. In total, 328 files yielded usable coverage. Across these files, 1,271 of 1,524 individual tests passed (83.4%).

### 4.2 Results by Model and Strategy

| Model | Strategy | Syntax valid (n/60) | All tests pass (n/60) | Statement coverage (mean; N) | Body-only coverage (mean; N) | Mean latency (s) | Raw mutation score (504 mutants) |
|---|---|---:|---:|---:|---:|---:|---:|
| CodeQwen1.5-7B-Chat | Zero-Shot | 96.7% | 41.7% | 99.80%; 55 | 99.77%; 55 | 21.06 | 46.03% |
| CodeQwen1.5-7B-Chat | Few-Shot | 90.0% | 41.7% | 99.77%; 49 | 99.74%; 49 | 20.59 | 45.24% |
| CodeQwen1.5-7B-Chat | CoT | 95.0% | 48.3% | 99.79%; 53 | 99.76%; 53 | 19.80 | 52.18% |
| Qwen2.5-Coder-7B-Instruct | Zero-Shot | 100.0% | 61.7% | 100.00%; 56 | 100.00%; 56 | 11.95 | 56.55% |
| Qwen2.5-Coder-7B-Instruct | Few-Shot | 98.3% | 50.0% | 94.25%; 58 | 91.38%; 58 | 11.35 | 55.36% |
| Qwen2.5-Coder-7B-Instruct | CoT | 100.0% | 53.3% | 100.00%; 57 | 100.00%; 57 | 11.74 | 50.20% |

Coverage is near its ceiling for most groups. Qwen2.5 Few-Shot body-only coverage is 91.38%, compared with 94.25% statement coverage. Coverage can remain high when assertions fail and is therefore less discriminating than pass/fail and mutation outcomes in this dataset.

![All-tests-pass, statement-coverage, and mutation-score outcomes by model and strategy](figure1_quality_outcomes.svg)

### 4.3 Ranking Analysis

For all-tests-pass, the observed order was CoT above a tie between Zero-Shot and Few-Shot for CodeQwen1.5, and Zero-Shot above CoT above Few-Shot for Qwen2.5-Coder. For syntax validity, Zero-Shot ranked first for CodeQwen1.5; Zero-Shot and CoT tied for Qwen2.5-Coder. Coverage rankings were often tied at the ceiling. Body-only coverage preserved this pattern while lowering Qwen2.5 Few-Shot.

For latency, CoT was fastest among CodeQwen1.5 conditions and Few-Shot was fastest among Qwen2.5-Coder conditions. Pooled mutation-score leaders were CoT for CodeQwen1.5 (52.18%) and Zero-Shot for Qwen2.5-Coder (56.55%). All paired task-bootstrap intervals for the reported strategy contrasts included zero; the data do not establish a statistically clear strategy difference.

| Metric | CodeQwen1.5 top-rank frequencies: Zero-Shot / Few-Shot / CoT | Qwen2.5-Coder top-rank frequencies: Zero-Shot / Few-Shot / CoT | Complete tasks |
|---|---|---|---|
| All-tests-pass | 15.7% / 16.7% / 67.6% | 87.8% / 3.7% / 8.5% | 30 / 30 |
| Syntax validity | 62.4% / 2.1% / 35.5% | 44.0% / 12.1% / 44.0% | 30 / 30 |
| Statement coverage | 33.3% / 33.3% / 33.3% | 49.3% / 1.5% / 49.3% | 26 / 28 |
| Body-only coverage | 33.3% / 33.3% / 33.3% | 49.3% / 1.3% / 49.3% | 26 / 28 |
| Latency (lower is better) | 3.5% / 24.3% / 72.2% | 13.6% / 77.9% / 8.5% | 30 / 30 |
| Mutation score | 41.5% / 31.9% / 26.7% | 27.7% / 58.9% / 13.4% | 29 / 29 |

The top-rank frequencies are descriptive bootstrap summaries, not probabilities that a strategy is universally best. For mutation ranking, the frequency table uses an equal-weight mean of per-task scores, whereas headline mutation scores pool mutant counts; these summarize different estimands. Full pairwise estimates are in `ranking_analysis_addendum.md`.

The saved latency Kendall analysis yielded mean tau = −0.022 and median tau = 0.333, with 16 tasks positive and 14 negative. With three strategies and two repetitions, this is descriptive; the smallest saved per-task p-value was 0.33.

![Bootstrap frequency of each strategy ranking first](figure2_ranking_stability.svg)

### 4.4 Supplementary Mutation Results

The 178 baseline-passing files were distributed as follows: CodeQwen1.5 Zero-Shot 25/60, Few-Shot 25/60, and CoT 29/60; Qwen2.5-Coder Zero-Shot 37/60, Few-Shot 30/60, and CoT 32/60. These suites exercised 17–20 target functions per condition.

| Model | Strategy | Baseline-passing files | Targets with passing tests | Killed + timeout / total | No-test mutants | Survived mutants | Timeouts | Overall score | Test-reached score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CodeQwen1.5-7B-Chat | Zero-Shot | 25 | 17 | 232/504 | 248 | 24 | 0 | 46.03% | 90.62% |
| CodeQwen1.5-7B-Chat | Few-Shot | 25 | 18 | 228/504 | 227 | 49 | 1 | 45.24% | 82.31% |
| CodeQwen1.5-7B-Chat | CoT | 29 | 17 | 263/504 | 194 | 47 | 0 | 52.18% | 84.84% |
| Qwen2.5-Coder-7B-Instruct | Zero-Shot | 37 | 19 | 285/504 | 147 | 72 | 0 | 56.55% | 79.83% |
| Qwen2.5-Coder-7B-Instruct | Few-Shot | 30 | 20 | 279/504 | 152 | 73 | 1 | 55.36% | 79.26% |
| Qwen2.5-Coder-7B-Instruct | CoT | 32 | 18 | 253/504 | 180 | 71 | 0 | 50.20% | 78.09% |

Thus, 182 files were excluded from mutation testing because they did not pass the original baseline. `No-test mutants` are mutant outcomes without an eligible generated test reaching that target, not additional files. Equivalent mutants were not manually identified. The scores are unadjusted mutmut results, and timeouts count as killed under the exported score.

### 4.5 Extraction and Import Sensitivities

First-code-block extraction produced 349/360 syntactically valid files, one more than the 348/360 packaged primary set. The separate rerun of record 51 remained a test failure and did not change the 178/360 all-tests-pass count.

A distinct import defect appears in two Qwen2.5 Few-Shot records (IDs 232 and 322): each imports the `any_int` module and then calls it as though it were a function. A corrected-copy check found ten plain assertion functions passed when run directly. This was not a full pytest/coverage rerun, so the primary pass-rate and coverage results remain unchanged. The earlier progress-report count of five instances is not supported by the archived outputs.

### 4.6 Latency Context

Mean generation latency was 20.48 seconds for CodeQwen1.5 and 11.68 seconds for Qwen2.5-Coder. Qwen2.5-Coder also generated shorter outputs on average (164 versus 269 tokens). Since the models differ in output length and were evaluated on one T4/software setup, this is a descriptive elapsed-time comparison; it does not establish higher token throughput or a hardware-independent speed advantage.
## 5. Discussion

**RQ1: How do the strategies differ in test quality and generation efficiency?** File-level all-tests-pass rates ranged from 41.7% to 61.7%. CoT had the highest observed pass rate for CodeQwen1.5, while Zero-Shot led for Qwen2.5-Coder. The supplementary mutation analysis gave a separate signal: the highest pooled score was CoT for CodeQwen1.5 and Zero-Shot for Qwen2.5-Coder. Every paired task-bootstrap interval included zero, so these leaders are descriptive and do not establish a strategy effect. Coverage was near 100% in most groups and was less discriminating than pass/fail or mutation testing.

Qwen2.5-Coder had lower recorded elapsed time, but also generated shorter outputs. The comparison uses one hardware/software setup and does not support a general speed or token-throughput claim.

**RQ2: Does the ranking remain stable across model variants?** The observed ordering changed across models for all-tests-pass, latency, and mutation score, while coverage often tied at its ceiling. Bootstrap top-rank frequencies describe how often strategies led within this task subset, but the paired confidence intervals include zero. The evidence supports the narrower statement that observed rankings differ on some metrics; it is insufficient to distinguish genuine ranking instability from sampling variation. The models come from different Qwen generations, so this is not a controlled single-version update.

The outcomes also show why syntax validity and line coverage should not stand in for test quality. Nearly all files parsed, but fewer than half passed every test. High coverage could coexist with failing assertions, and the raw mutation scores remain subject to unreviewed equivalent mutants.

## 6. Threats to Validity

**Construct validity.** All-tests-pass against the reference implementation is a strict correctness check but does not show whether a test detects faults. Statement coverage measures execution, not assertion quality, and includes the function-definition line. Body-only coverage is provided as a secondary measure. Mutation testing adds a fault-detection perspective but uses only baseline-passing generated suites and raw mutants without manual equivalence screening.

**Internal validity.** Two repetitions provide limited sampling of generation variability. The original generation script and quantization settings are unavailable, and pytest 9.2.0 is author-reported rather than independently logged in the notebook. The prompt-builder is available and documents task/prompt construction, but it does not regenerate model outputs. The extraction rule affected record 51; sensitivity results are kept separate from the primary table. The `any_int` import defect was found in two Qwen2.5 Few-Shot records; its corrected-copy check was not a full pytest/coverage rerun. Mutation testing ran locally on Python 3.12.16 rather than the original Colab Python 3.13.16.

**External validity.** The study covers 30 relatively small tasks from one public benchmark and two models from different Qwen generations. The task sample is stratified using a custom AST-node complexity proxy and may not represent HumanEval+ as a whole, other model families, programming languages, or production software.

**Conclusion validity.** The ranking analyses use task-level bootstrap resampling with 30 tasks (29 targets for mutation). All reported paired intervals include zero. The top-rank frequencies are descriptive; they should not be interpreted as posterior probabilities or conclusive evidence of ranking stability. The latency Kendall summary is exploratory and based on only three strategies and two repetitions.

## 7. Limitations and Future Work

The study uses 30 tasks, two repetitions, one Few-Shot example, and one wording per strategy. CoT requests hidden reasoning, so the experiment cannot verify that step-by-step reasoning occurred. Coverage is missing for 32 records, and missingness is not random: all 18 timeouts came from `get_odd_collatz` and `change_base`. One target produced no mutants under the default operator set. Quantization details and the original model-generation script remain undocumented or unavailable.

Increasing repetitions from two to five would require 540 additional generations, estimated at about 2.4 hours of pure generation on the same setup excluding model loading. Additional repetitions and a third model are deferred from the current scope and may be considered later. Future mutation work could screen equivalent mutants and report both raw and equivalence-adjusted scores. Any added generation should first recover the original model-generation script and exact Colab/quantization settings.

## 8. Conclusion

This study compares three prompting strategies across two pinned Qwen-family models on 30 HumanEval tasks. It reports file-level all-tests-pass outcomes and a supplementary mutation analysis alongside syntax, coverage, latency, and ranking summaries. Observed leaders differ by model and metric, but task-level confidence intervals do not support a clear strategy winner or a firm claim of ranking instability. The findings are best treated as a bounded exploratory comparison. Stronger claims require more repetitions, documented generation and quantization settings, and a broader model and task sample.

## 9. Artifact Availability

The project archive preserves the 360 generation records, prompts, model revisions, environment logs, generated test files, benchmark targets, and original evaluation outputs. The supplied prompt-builder is preserved in the reproducibility working files. The post-hoc analysis scripts, result tables, figures, sensitivity checks, and run instructions are also available in `analysis_work/`. The original model-generation script and quantization settings are not available, so the saved outputs can be audited and analyzed but the model-generation run cannot be reproduced end to end. No GitHub release has been made.
## References

[1] Y. Chen, Z. Hu, C. Zhi, J. Han, S. Deng, and J. Yin, “ChatUniTest: A Framework for LLM-Based Test Generation,” in *Companion Proceedings of the 32nd ACM International Conference on the Foundations of Software Engineering (FSE Companion)*, 2024, pp. 572–576. https://doi.org/10.1145/3663529.3663801.

[2] C. Ni, X. Wang, L. Chen, D. Zhao, Z. Cai, S. Wang, and X. Yang, “CasModaTest: A Cascaded and Model-Agnostic Self-Directed Framework for Unit Test Generation,” arXiv:2406.15743, 2024. https://arxiv.org/abs/2406.15743.

[3] Z. Wang, K. Liu, G. Li, and Z. Jin, “HITS: High-Coverage LLM-Based Unit Test Generation via Method Slicing,” in *Proceedings of the 39th IEEE/ACM International Conference on Automated Software Engineering (ASE)*, 2024, pp. 1258–1268. https://doi.org/10.1145/3691620.3695501.

[4] W. C. Ouédraogo, A. K. Kaboré, Y. Li, H. Tian, A. Koyuncu, J. Klein, D. Lo, and T. F. Bissyandé, “Prompt Engineering in LLMs for Automated Unit Test Generation: A Large-Scale Study,” *Empirical Software Engineering*, vol. 31, no. 4, article 103, 2026. https://doi.org/10.1007/s10664-026-10840-4.

[5] M. Andrzejewski, N. Dubicka, J. Podolak, M. Kowal, and J. Siłka, “Automated Test Generation Using Large Language Models,” *Data*, vol. 10, no. 10, article 156, 2025. https://doi.org/10.3390/data10100156.

[6] W. Ma, C. Yang, and C. Kästner, “(Why) Is My Prompt Getting Worse? Rethinking Regression Testing for Evolving LLM APIs,” in *Proceedings of the IEEE/ACM 3rd International Conference on AI Engineering—Software Engineering for AI (CAIN)*, 2024, pp. 166–171. https://doi.org/10.1145/3644815.3644950.

[7] M. Azanza, B. Pérez Lamancha, and E. Pizarro, “Tracking the Moving Target: A Framework for Continuous Evaluation of LLM Test Generation in Industry,” in *Proceedings of the International Conference on Evaluation and Assessment in Software Engineering (EASE)*, 2025, pp. 524–534. https://doi.org/10.1145/3756681.3756946.

[8] J. Ferrer and F. Chicano, “Optimizing Context and Cost in LLM-Based Unit Test Generation: A Study on External Dependency Retrieval Strategies,” *Expert Systems*, vol. 43, no. 10, article e70401, 2026. https://doi.org/10.1111/exsy.70401.

[9] E. Pizarro, M. Azanza, and B. Pérez Lamancha, “Beyond the Hype: Enabling Informed LLM Adoption in Industry Through Systematic Evaluation,” *Science of Computer Programming*, vol. 254, article 103530, 2026. https://doi.org/10.1016/j.scico.2026.103530.

[10] S. Du, P. Liang, Y. Shen, C. Shi, H. Zhang, and L. Wang, “On the Stability of Prompt Ranking in Large Language Model Evaluation,” arXiv:2606.24381, 2026. https://arxiv.org/abs/2606.24381.

[11] M. Chen et al., “Evaluating Large Language Models Trained on Code,” 2021, arXiv:2107.03374. https://arxiv.org/abs/2107.03374.

[12] J. Liu, C. S. Xia, Y. Wang, and L. Zhang, “Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models for Code Generation,” *Advances in Neural Information Processing Systems 36* (NeurIPS 2023), arXiv:2305.01210. https://arxiv.org/abs/2305.01210. HumanEvalPlus data release: https://github.com/evalplus/humanevalplus_release.

[13] mutmut, “Documentation,” version 3.10.0. https://mutmut.readthedocs.io/en/latest/.