# Reproducing the saved-data analyses

Run commands from the repository root. The saved-data analyses use the archived outputs and do not regenerate model responses.

## Environment records

- Primary Colab run: Python 3.13.16, pytest 9.2.0, coverage.py 7.17.5, Google Colab T4 GPU.
- Post-hoc mutation run: Python 3.12.16, pytest 9.2.0, coverage.py 7.18.0, mutmut 3.10.0.
- Quantization mode and bit width were not recorded. The BitsAndBytes package version alone does not determine whether quantization was enabled.

The original model-generation script is unavailable. `prompt_builder.py` preserves the supplied notebook cell 3 selection and prompt-construction code, but it cannot reproduce the 360 archived model generations.

## Recalculate the saved-data summaries

Install Python 3.13 or a compatible Python version, then run:

```powershell
python analysis/scripts/complete_results_analysis.py
python analysis/scripts/build_ranking_addendum.py
```

The analysis script reads the reconciled records and archived corrected coverage counts in `data/derived/`. It writes the final summary tables there and refreshes the SVG figures in `paper/figures/`. Bootstrap settings are 10,000 resamples and seed `20261208`.

## Recreate the extraction sensitivity

```powershell
python analysis/scripts/extract_generated_tests.py `
  data/raw/generation_checkpoint.jsonl `
  data/raw/generated_tests_manifest.csv `
  data/raw/generated_tests_package.zip `
  data/sensitivity/reextraction
```

This writes extracted tests and a separate audit to the requested output directory. It does not replace the primary record-level table or the archived package. Record 51 was also rerun separately; see `data/sensitivity/record_051_sensitivity.md`.

## Re-run the supplementary mutation analysis

Create a Python 3.12 virtual environment at `analysis/scripts/.venv`, install `reproducibility/requirements_mutation_local.txt` into it, and run:

```powershell
python analysis/scripts/stage_mutation_projects.py
```

The staging script unpacks the archived generated-test package as needed and creates six isolated projects for the baseline-passing suites. From each condition directory under `analysis/scripts/mutation_projects/`, run `python -m mutmut run`, then return to the repository root and run:

```powershell
python analysis/scripts/summarize_mutation_scores.py
```

The reported raw mutation score is `(killed + timed-out) / non-skipped mutants`; mutants classified as `no tests` remain in the denominator. The separate test-reached score excludes those mutants. Equivalent mutants were not manually screened. Mutation results are supplementary and do not replace the original Colab outputs.

## Rebuild prompt and benchmark targets

`prompt_builder.py` uses the saved HumanEvalPlus JSONL in `data/benchmark/` and writes the selected targets and generated prompts into `data/benchmark/targets/` and `data/raw/`. The deterministic task sample uses seed 42. Review any regenerated files before replacing the archived versions.
