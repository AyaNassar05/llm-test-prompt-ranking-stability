# Benchmark data and task selection

`humanevalplus_raw.jsonl` contains the 164-task HumanEvalPlus source dataset. `targets/` contains the 30 selected task implementations used in the experiment. `task_source_mapping.csv` maps the selected tasks to their archived source files.

The selection code is preserved in `../../reproducibility/prompt_builder.py`. It parses each task's prompt plus canonical solution and counts AST nodes of types `If`, `For`, `While`, `Try`, `BoolOp`, and `Compare`. Tasks are sorted by score and task ID, divided into three strata (54, 55, and 55), sampled 10 per stratum with seed 42, and finally ordered by numeric task ID.

## Upstream attribution and licenses

The dataset is distributed by [EvalPlus HumanEvalPlus](https://github.com/evalplus/humanevalplus_release) and is based on [OpenAI HumanEval](https://github.com/openai/human-eval). The applicable upstream license texts are preserved in `licenses/`: Apache License 2.0 for the HumanEvalPlus release and the MIT License for the underlying HumanEval work. Please retain these notices when redistributing the benchmark files.
