# Analysis and Scripts

This directory contains the analysis notebook and Python scripts used to analyze the saved experimental results and generate figures for the research paper.

## Files

- `prompting_strategy_analysis.ipynb` — notebook for exploring and analyzing the experimental results.
- `analyze_results.py` — calculates descriptive metrics, strategy rankings, and ranking-agreement statistics from the saved raw CSV data.
- `generate_paper_figures.py` — generates paper figures from the analysis result tables.

## Requirements

Install the required Python packages listed in `requirements.txt`.

## Execution

Run the analysis script first, from the repository root:

```bash
python scripts/analyze_results.py
```

Then generate the figures:

```bash
python scripts/generate_paper_figures.py
```

The scripts expect the raw CSV input files under `data/raw/`. The analysis script writes result tables to `analysis/results/`, and the figure script writes figures to `analysis/figures/`.

**Note:** These scripts analyze previously collected data. They do not call an LLM or generate new unit tests.
