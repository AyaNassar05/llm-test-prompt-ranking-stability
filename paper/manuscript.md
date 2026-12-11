# Prompting Strategy Rankings for LLM-Generated Unit Tests: An Exploratory Comparison of Two Qwen Models

**Aya Nassar · Sohaila Ihab**

## Abstract

Large language models can generate unit tests, but a test suite that executes code is not necessarily correct or effective at detecting faults. This study compares Zero-Shot, Few-Shot, and Chain-of-Thought (CoT) prompting for pytest generation on 30 HumanEval+ tasks using CodeQwen1.5-7B-Chat and Qwen2.5-Coder-7B-Instruct. The experiment contains 540 runs: 30 tasks, three strategies, three repetitions, and two models. We assess syntax validity, all-tests-pass outcomes, line coverage, generation latency, and supplementary mutation scores. Overall, 522/540 outputs (96.7%) were syntactically valid and 258/540 suites (47.8%) passed every test. Of 494 runs with usable coverage, 1,932 of 2,325 individual tests passed (83.1%). Condition-level mutation scores ranged from 45.83% to 58.53%. The highest observed pass-rate strategy differed between the models, while paired task-bootstrap intervals for within-model strategy contrasts did not exclude zero. Coverage was near its ceiling in five of six conditions. These results are exploratory: they do not identify a universally best prompting strategy or establish genuine ranking instability. The comparison is limited to a small task subset and two model releases from different Qwen generations.

**Keywords:** large language models; unit-test generation; prompt strategies; HumanEval+; line coverage; mutation testing; ranking agreement

## 1. Introduction

Generated unit tests can help developers explore normal, boundary, and edge-case behavior, but their usefulness depends on more than whether they run. A test can execute a function while asserting an incorrect result, and a suite can achieve high line coverage without detecting faults. Functional-correctness benchmarks such as HumanEval and its stronger-test extension HumanEval+ provide a foundation for evaluating code generation [1, 2]. For unit-test generation, evaluation should likewise distinguish syntactic validity, test execution, coverage, and fault detection.

Prompt design is one controllable part of a generation pipeline. This study compares three strategies—Zero-Shot, Few-Shot, and CoT—across two pinned Qwen code models. It asks whether the relative performance ordering of these strategies is similar across the two models and across repeated generations. The study is deliberately bounded: the models are separate releases from different Qwen generations, not a controlled before-and-after update of one model.

The contributions are an archived 540-run comparison on a fixed 30-task sample, task-level paired bootstrap summaries, and a supplementary mutation analysis of baseline-passing generated suites. We report descriptive ranking agreement with explicit limits rather than treating a small rank correlation as proof of stability or instability.

## 2. Background and related work

HumanEval was introduced to evaluate functional correctness of programs generated from problem descriptions; HumanEval+ expands the test oracle to expose errors that a smaller test set can miss [1, 2]. LLM-based unit-test generation systems such as ChatUniTest use generation and validation, sometimes followed by repair [3]. The present experiment evaluates a simpler setup: each model receives one prompt and its output is tested without an iterative repair loop.

Few-Shot prompting provides an in-context example [4]. CoT prompting asks a model to reason through intermediate considerations before producing an answer [5]. Here, the CoT prompt asks the model to consider behavior and edge cases but to return only pytest code. The study does not inspect or verify any hidden reasoning.

Coverage measures which statements execute, while mutation testing evaluates whether tests detect seeded faults [6, 7]. We therefore treat line coverage as a secondary execution measure and mutation score as a supplementary fault-detection measure, not as interchangeable measures of test quality.

## 3. Research questions

**RQ1.** How do the three prompting strategies compare on syntactic validity, all-tests-pass rate, line coverage, generation latency, and mutation score for each model?

**RQ2.** How similar are the observed strategy rankings across the two model releases and across repetitions, and how uncertain are the task-level strategy contrasts?

RQ2 is exploratory. With only three strategies and 30 tasks, rank agreement and top-rank frequencies are descriptive summaries, not conclusive tests of ranking stability.

## 4. Methodology

### 4.1 Design and benchmark tasks

The source population is the 164-task HumanEvalPlus dataset [2]. The supplied `prompt_builder.py` computes a custom structural-complexity proxy by parsing each task’s prompt plus canonical solution and counting `If`, `For`, `While`, `Try`, `BoolOp`, and `Compare` AST nodes. Tasks are sorted by `(complexity_score, task_id)` and divided into three ordered strata of 54, 55, and 55 tasks. Ten tasks are sampled without replacement from each stratum using seed 42, then sorted by numeric HumanEval task ID. The same 30 tasks are used in every condition. This proxy is a project-specific sampling rule, not a validated complexity measure.

### 4.2 Models, prompts, and generation

The models and pinned revisions were:

- `Qwen/CodeQwen1.5-7B-Chat`, revision `7b0cc3380fe815e6f08fe2f80c03e05a8b1883d8`.
- `Qwen/Qwen2.5-Coder-7B-Instruct`, revision `c03e6d358207e414f1eca0bb1891e29f1db0e242`.

The prompt builder creates 90 task–strategy prompts. All strategies ask for a complete pytest file, three to five test functions, coverage of normal/boundary/edge cases within the documented input domain, deterministic independent tests, and no use of reference tests or mocks. Few-Shot adds one example illustrating test-file structure. CoT asks the model to consider behavior and edge cases but not reveal its reasoning. Each prompt is run three times on each model, yielding `30 × 3 × 3 × 2 = 540` generation records. The checkpoint records prompt hashes, seeds, token counts, elapsed times, and token-limit flags.

Generation used a Google Colab Tesla T4 GPU and the logged settings `max_new_tokens=512`, `temperature=0.2`, `top_p=0.95`, and `top_k=50`. The environment log records Python 3.13.16, PyTorch 2.14.1+cu130, Transformers 4.39.3, and the model revisions. The quantization mode and bit width were not recorded.

### 4.3 Test execution and evaluation measures

Generated outputs were packaged as 540 pytest files and associated with task, model, strategy, and repetition through the manifest. A run counted as **all-tests-pass** only when the test file completed with exit code zero. Syntax errors, test failures, timeouts, and inline implementations were retained as separate outcomes and were not counted as passing. The archived final evaluation used a 30-second timeout per file.

We report syntax validity, all-tests-pass rate, statement line coverage, generation latency, and mutation score. Coverage is summarized only for runs with usable coverage data; missing coverage is not set to zero. Body-only coverage is also retained in the derived condition table because statement coverage includes the function-definition line.

Mutation testing was performed post hoc with mutmut 3.10.0 on suites that passed the unmodified target. Each of the six model–strategy conditions was evaluated against 504 mutants across 29 targets that produced mutants; one target produced none under the default operators. The overall score is `(killed + timed-out mutants) / non-skipped mutants`; mutants classified as `no tests` remain in the denominator. A test-reached score excludes `no tests` mutants. Equivalent mutants were not manually screened [6, 7].

### 4.4 Statistical analysis

For strategy comparisons, repetitions were averaged within task and paired task-level bootstrap intervals were estimated with 10,000 resamples and seed `20261208`. Coverage contrasts use tasks with usable measurements for both strategies; mutation contrasts use the 29 targets with generated mutants. Lower latency is treated as better when ranking strategies. Bootstrap top-rank shares are descriptive frequencies within resamples, not probabilities that a strategy is universally best. Kendall’s tau-b summarizes agreement between the two models’ rankings of the three strategies within each repetition; it is reported descriptively because each correlation is based on only three strategy-level observations.

## 5. Results

### 5.1 Overall outcomes

Of 540 runs, 522 (96.7%) were syntactically valid and 258 (47.8%) passed all tests. The remaining outcomes were 236 test failures (43.7%), 26 timeouts (4.8%), 18 syntax errors (3.3%), and two inline implementations (0.4%). There were 494 usable coverage measurements. Across the test executions with individual outcomes recorded, 1,932 of 2,325 tests passed (83.1%). A repetition-3 audit reran 166 eligible files, found 661 of 801 tests passed, and matched the stored file-level pass/fail outcome for all 166.

### 5.2 Results by model and strategy

Each condition contains 90 generated files. Pass-rate and latency intervals below are 95% task-bootstrap intervals. Coverage means use the number of runs with usable coverage; mutation results are pooled condition-level scores.

| Model | Strategy | Syntax valid (n/90) | All tests pass (n/90; 95% CI) | Line coverage (mean; usable runs) | Latency (s; 95% CI) |
|---|---|---:|---:|---:|---:|
| CodeQwen1.5-7B-Chat | Zero-Shot | 86 (95.6%) | 35 (38.9%; 25.6–52.2) | 99.86%; 81 | 20.9 (18.6–23.4) |
| CodeQwen1.5-7B-Chat | Few-Shot | 82 (91.1%) | 34 (37.8%; 24.4–51.1) | 99.85%; 75 | 20.0 (17.4–22.8) |
| CodeQwen1.5-7B-Chat | CoT | 85 (94.4%) | 40 (44.4%; 28.9–60.0) | 99.86%; 80 | 19.7 (17.6–22.0) |
| Qwen2.5-Coder-7B-Instruct | Zero-Shot | 90 (100.0%) | 55 (61.1%; 43.3–77.8) | 100.00%; 85 | 11.6 (10.7–12.8) |
| Qwen2.5-Coder-7B-Instruct | Few-Shot | 89 (98.9%) | 45 (50.0%; 35.6–64.4) | 94.60%; 88 | 11.1 (10.0–12.5) |
| Qwen2.5-Coder-7B-Instruct | CoT | 90 (100.0%) | 49 (54.4%; 38.9–70.0) | 100.00%; 85 | 11.5 (10.6–12.5) |

The observed all-tests-pass leader was CoT for CodeQwen1.5 and Zero-Shot for Qwen2.5-Coder. The model-level pass-rate gap (Qwen2.5-Coder minus CodeQwen1.5) was 22.2 percentage points for Zero-Shot (95% CI 1.1–42.2), 12.2 points for Few-Shot (−3.3–27.8), and 10.0 points for CoT (−10.0–28.9). This is a comparison of two different model releases, not an isolated causal estimate of a model update.

![All-tests-pass rate by model and strategy, with task-bootstrap intervals](../analysis/Figures/success_rate.png)

Latency was lower for Qwen2.5-Coder in all three conditions, while its outputs were also shorter on average. These measurements come from one logged hardware/software setup and should not be generalized as model-independent speed or throughput claims.

![Generation latency by model and strategy, with task-bootstrap intervals](../analysis/Figures/generation_latency.png)

Coverage was near 100% in five conditions. Qwen2.5-Coder Few-Shot had lower statement coverage (94.60%; 88 usable runs) and body-only coverage (92.05%). High coverage did not imply that all assertions were correct: fewer than half of all generated files passed every test.

![Line coverage by model and strategy](../analysis/Figures/line_coverage.png)

### 5.3 Mutation results

Only baseline-passing suites entered mutation testing. Pooled scores ranged from 45.83% to 58.53%; CoT had the largest pooled score in both models. The test-reached score changes the ordering for CodeQwen1.5, where Zero-Shot leads after excluding mutants not reached by any eligible test. These are distinct estimands.

| Model | Strategy | Baseline-passing suites | Overall mutation score | Test-reached score |
|---|---|---:|---:|---:|
| CodeQwen1.5-7B-Chat | Zero-Shot | 35 | 47.02% | 90.80% |
| CodeQwen1.5-7B-Chat | Few-Shot | 34 | 45.83% | 83.39% |
| CodeQwen1.5-7B-Chat | CoT | 40 | 53.57% | 85.17% |
| Qwen2.5-Coder-7B-Instruct | Zero-Shot | 55 | 56.55% | 79.83% |
| Qwen2.5-Coder-7B-Instruct | Few-Shot | 45 | 55.36% | 79.26% |
| Qwen2.5-Coder-7B-Instruct | CoT | 49 | 58.53% | 81.04% |

No task-level paired mutation-score interval excluded zero; one Qwen2.5-Coder interval touched zero at its lower bound. The scores are raw mutmut outcomes, with no manual equivalent-mutant screening.

![Overall mutation score by model and strategy](../analysis/Figures/mutation_score.png)

![Test-reached mutation score by model and strategy](../analysis/Figures/test_reached_mutation_score.png)

### 5.4 Ranking comparisons and sensitivity analyses

All saved within-model paired strategy-bootstrap intervals for pass rate, syntax validity, coverage, body coverage, latency, and task-level mutation score included or touched zero. The evidence does not support a clear strategy winner. In bootstrap resamples for pass rate, CoT ranked first most often for CodeQwen1.5 (68.6%), while Zero-Shot ranked first most often for Qwen2.5-Coder (89.8%). These shares are descriptive and should not be interpreted as probabilities of a universally best strategy.

The cross-model Kendall tau-b summaries also vary by repetition. For pass rate the values were −0.333, 0.333, and 0.333; for latency they were 0.333, −1.000, and 0.333; for coverage they were −0.500, 0.816, and undefined. The repetition-3 coverage value is undefined because one model tied all three strategy ranks. Each coefficient compares only three strategy ranks and therefore provides weak, descriptive evidence.

![Descriptive rank agreement between the two models by repetition](../analysis/Figures/ranking_stability.png)

Twenty-two outputs reached `max_new_tokens=512` (21 CodeQwen1.5 outputs and one Qwen2.5-Coder output). Removing capped outputs did not change the pass-rate leader within either model: CoT remained highest for CodeQwen1.5 and Zero-Shot for Qwen2.5-Coder. A separate mutation sensitivity rerun removed the two capped suites that had passed their baseline; no-token-limit mutation scores ranged from 40.87% to 58.53%.

A deterministic first-code-block extraction audit matched 539 of 540 packaged files; all 180 repetition-3 files matched. The only mismatch was legacy record 51. Re-extraction raised syntax-valid files from 522 to 523 but did not change the all-tests-pass count. A separate import inspection flagged two original Qwen2.5 Few-Shot records; the corrected-copy check was not a full pytest/coverage rerun, so the primary results remain based on the archived evaluation. Supporting records are included in [data/sensitivity](../data/sensitivity/README.md), including the extraction comparison, import inspection, Record 51 check, and no-token-limit mutation tables.

## 6. Discussion

The results show different descriptive leaders across models and measures. CoT had the highest observed pass rate for CodeQwen1.5, while Zero-Shot led for Qwen2.5-Coder. CoT had the highest pooled mutation score in both models, but Zero-Shot led the test-reached score for CodeQwen1.5. Coverage was close to saturation for most conditions and therefore separated the strategies less clearly than all-tests-pass outcomes.

The paired bootstrap results are compatible with meaningful strategy differences in either direction; the intervals are broad because the study covers only 30 tasks. The data support reporting condition-specific estimates and uncertainty, not selecting one strategy as the overall winner. The comparison also cannot attribute cross-model differences to a single version change: the models belong to distinct Qwen generations and may differ in architecture, training, and other factors.

## 7. Threats to validity and limitations

**Construct validity.** All-tests-pass checks agreement with the reference implementation but does not show whether a suite detects faults. Statement coverage measures execution rather than assertion quality. Mutation scores provide a fault-detection proxy, but only baseline-passing suites were eligible, equivalent mutants were not manually screened, and one target yielded no mutants.

**Internal validity.** The first 360 evaluations used the archived Colab environment (Python 3.13.16 and coverage.py 7.17.5); repetition-3 coverage and test-count confirmation used Python 3.12.16, pytest 9.2.0, and coverage.py 7.18.0. The pooled evaluation therefore combines two execution environments. The quantization mode and original model-generation script are unavailable. The chain-of-thought prompt requests private reasoning, but this study cannot verify that such reasoning occurred.

**External validity.** The study uses 30 tasks from one benchmark and two Qwen-family models. The task sample follows a custom AST-based complexity proxy and may not represent HumanEval+ generally, other languages, model families, or production code. Each strategy has one wording, and Few-Shot uses one example.

**Conclusion validity.** Three generations per condition and 30 tasks provide limited precision. Kendall correlations are based on only three strategy ranks. Top-rank shares are bootstrap summaries, not probabilities. All saved within-model paired intervals included or touched zero, so the observed ordering differences cannot establish genuine ranking instability.

## 8. Conclusion

This study evaluates 540 generated pytest files across three prompting strategies, two pinned Qwen code models, 30 HumanEval+ tasks, and three repetitions. Syntax validity was high, but fewer than half of the generated files passed every test. Coverage was near its ceiling in most conditions, and mutation testing provided a complementary but post-hoc view of fault detection. The observed strategy leaders differed across models and metrics, while task-level uncertainty remained substantial. The evidence supports a cautious, exploratory comparison—not a universal strategy recommendation or a firm claim of ranking instability.

## 9. Artifact availability and reproducibility

The supplied repository archive includes generation checkpoints, prompts, generated-test packages, manifests, model revisions, result CSVs, bootstrap summaries, figures, sensitivity records, and this manuscript. Repetition-3 rerun details are documented in [the evaluation audit](../data/derived/repetition_3_evaluation_audit.md) and [its environment record](../data/raw/repetition_3_evaluation_environment.json). The prompt builder can reconstruct the selected task files and prompts, but it cannot regenerate model outputs. The archive’s Colab launcher refers to analysis scripts that are not present in the ZIP, and the selected target `.py` files are not checked in; consequently, full analysis and test-evaluation reruns are not currently supported by this archive. The saved outputs are available for inspection. The generation script and quantization details remain unavailable.

## References

[1] M. Chen et al., “Evaluating Large Language Models Trained on Code,” arXiv:2107.03374, 2021. https://arxiv.org/abs/2107.03374.

[2] J. Liu, C. S. Xia, Y. Wang, and L. Zhang, “Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models for Code Generation,” *Advances in Neural Information Processing Systems*, vol. 36, 2023. https://arxiv.org/abs/2305.01210.

[3] Y. Chen, Z. Hu, C. Zhi, J. Han, S. Deng, and J. Yin, “ChatUniTest: A Framework for LLM-Based Test Generation,” in *Companion Proceedings of the 32nd ACM International Conference on the Foundations of Software Engineering*, 2024, pp. 572–576. https://doi.org/10.1145/3663529.3663801.

[4] T. Brown et al., “Language Models are Few-Shot Learners,” in *Advances in Neural Information Processing Systems*, vol. 33, 2020. https://arxiv.org/abs/2005.14165.

[5] J. Wei et al., “Chain-of-Thought Prompting Elicits Reasoning in Large Language Models,” in *Advances in Neural Information Processing Systems*, vol. 35, 2022. https://arxiv.org/abs/2201.11903.

[6] B. Hui et al., “Qwen2.5-Coder Technical Report,” arXiv:2409.12186, 2024. https://arxiv.org/abs/2409.12186.

[7] Y. Jia and M. Harman, “An Analysis and Survey of the Development of Mutation Testing,” *IEEE Transactions on Software Engineering*, vol. 37, no. 5, pp. 649–678, 2011. https://doi.org/10.1109/TSE.2010.62.

[8] mutmut, “Documentation,” version 3.10.0. https://mutmut.readthedocs.io/en/latest/.

[9] Qwen, “CodeQwen1.5-7B-Chat model card.” https://huggingface.co/Qwen/CodeQwen1.5-7B-Chat.

