# Ranking analysis addendum

Task-level paired bootstrap results using 10,000 resamples (seed 20261208). For original outcomes, each task value is the mean of its two repetitions; pairwise comparisons use tasks observed for both strategies. Coverage analyses use complete measured task values; the bootstrap top-rank table uses tasks observed for all three strategies. Mutation pairwise intervals come from the dedicated mutation analysis and use 29 targets with generated mutants.

## Observed ordering by condition mean

| Metric | CodeQwen1.5-7B-Chat | Qwen2.5-Coder-7B-Instruct |
|---|---|---|
| All-tests-pass | CoT (48.3%) > Zero-Shot = Few-Shot (41.7%) | Zero-Shot (61.7%) > CoT (53.3%) > Few-Shot (50.0%) |
| Syntax validity | Zero-Shot (96.7%) > CoT (95.0%) > Few-Shot (90.0%) | Zero-Shot = CoT (100%) > Few-Shot (98.3%) |
| Statement coverage | Zero-Shot (99.80%) > CoT (99.79%) > Few-Shot (99.77%) | Zero-Shot = CoT (100%) > Few-Shot (94.25%) |
| Body-only coverage | Zero-Shot (99.77%) > CoT (99.76%) > Few-Shot (99.74%) | Zero-Shot = CoT (100%) > Few-Shot (91.38%) |
| Latency (lower is better) | CoT (19.80 s) < Few-Shot (20.59 s) < Zero-Shot (21.06 s) | Few-Shot (11.35 s) < CoT (11.74 s) < Zero-Shot (11.95 s) |
| Pooled mutation score | CoT (52.18%) > Zero-Shot (46.03%) > Few-Shot (45.24%) | Zero-Shot (56.55%) > Few-Shot (55.36%) > CoT (50.20%) |

## Bootstrap frequency of ranking first

Each cell is the percentage of task-bootstrap resamples in which the strategy had the highest task-averaged value (lowest for latency); ties are split evenly. The mutation row uses an equal-weight mean of per-task mutation percentages for ranking frequency, while the headline mutation scores above are pooled across mutants. These are descriptive stability summaries, not probabilities that a strategy is universally best.

| Metric | CQ Zero-Shot | CQ Few-Shot | CQ CoT | Q25 Zero-Shot | Q25 Few-Shot | Q25 CoT | Complete tasks (CQ/Q25) |
|---|---:|---:|---:|---:|---:|---:|---:|
| All-tests-pass | 15.7% | 16.7% | 67.6% | 87.8% | 3.7% | 8.5% | 30/30 |
| Syntax validity | 62.4% | 2.1% | 35.5% | 44.0% | 12.1% | 44.0% | 30/30 |
| Statement coverage | 33.3% | 33.3% | 33.3% | 49.3% | 1.5% | 49.3% | 26/28 |
| Body-only coverage | 33.3% | 33.3% | 33.3% | 49.3% | 1.3% | 49.3% | 26/28 |
| Latency | 3.5% | 24.3% | 72.2% | 13.6% | 77.9% | 8.5% | 30/30 |
| Mutation score | 41.5% | 31.9% | 26.7% | 27.7% | 58.9% | 13.4% | 29/29 |

## Paired differences and 95% task-bootstrap intervals

Contrasts are first strategy minus second. Percentage metrics are reported in percentage points (pp); latency is in seconds. A positive latency difference means the first strategy took longer. The intervals include zero in every reported pair; the task resampling does not establish a statistically clear strategy difference.

### All-tests-pass

| Model | Contrast | Difference | 95% CI | Tasks |
|---|---|---:|---:|---:|
| CodeQwen1.5 | Zero-Shot minus Few-Shot | +0.00 pp | [-18.33, +18.33] pp | 30 |
| CodeQwen1.5 | Zero-Shot minus CoT | -6.67 pp | [-21.67, +6.67] pp | 30 |
| CodeQwen1.5 | Few-Shot minus CoT | -6.67 pp | [-21.67, +8.33] pp | 30 |
| Qwen2.5-Coder | Zero-Shot minus Few-Shot | +11.67 pp | [-1.67, +25.00] pp | 30 |
| Qwen2.5-Coder | Zero-Shot minus CoT | +8.33 pp | [-3.33, +21.67] pp | 30 |
| Qwen2.5-Coder | Few-Shot minus CoT | -3.33 pp | [-16.67, +10.00] pp | 30 |

### Syntax validity

| Model | Contrast | Difference | 95% CI | Tasks |
|---|---|---:|---:|---:|
| CodeQwen1.5 | Zero-Shot minus Few-Shot | +6.67 pp | [+0.00, +15.00] pp | 30 |
| CodeQwen1.5 | Zero-Shot minus CoT | +1.67 pp | [-5.00, +10.00] pp | 30 |
| CodeQwen1.5 | Few-Shot minus CoT | -5.00 pp | [-13.33, +5.00] pp | 30 |
| Qwen2.5-Coder | Zero-Shot minus Few-Shot | +1.67 pp | [+0.00, +5.00] pp | 30 |
| Qwen2.5-Coder | Zero-Shot minus CoT | +0.00 pp | [+0.00, +0.00] pp | 30 |
| Qwen2.5-Coder | Few-Shot minus CoT | -1.67 pp | [-5.00, +0.00] pp | 30 |

### Statement coverage

| Model | Contrast | Difference | 95% CI | Tasks |
|---|---|---:|---:|---:|
| CodeQwen1.5 | Zero-Shot minus Few-Shot | +0.00 pp | [+0.00, +0.00] pp | 28 |
| CodeQwen1.5 | Zero-Shot minus CoT | +0.00 pp | [+0.00, +0.00] pp | 27 |
| CodeQwen1.5 | Few-Shot minus CoT | +0.00 pp | [+0.00, +0.00] pp | 26 |
| Qwen2.5-Coder | Zero-Shot minus Few-Shot | +5.95 pp | [+0.00, +13.69] pp | 28 |
| Qwen2.5-Coder | Zero-Shot minus CoT | +0.00 pp | [+0.00, +0.00] pp | 28 |
| Qwen2.5-Coder | Few-Shot minus CoT | -5.75 pp | [-13.22, +0.00] pp | 29 |

### Body-only coverage

| Model | Contrast | Difference | 95% CI | Tasks |
|---|---|---:|---:|---:|
| CodeQwen1.5 | Zero-Shot minus Few-Shot | +0.00 pp | [+0.00, +0.00] pp | 28 |
| CodeQwen1.5 | Zero-Shot minus CoT | +0.00 pp | [+0.00, +0.00] pp | 27 |
| CodeQwen1.5 | Few-Shot minus CoT | +0.00 pp | [+0.00, +0.00] pp | 26 |
| Qwen2.5-Coder | Zero-Shot minus Few-Shot | +8.93 pp | [+0.00, +19.64] pp | 28 |
| Qwen2.5-Coder | Zero-Shot minus CoT | +0.00 pp | [+0.00, +0.00] pp | 28 |
| Qwen2.5-Coder | Few-Shot minus CoT | -8.62 pp | [-18.97, +0.00] pp | 29 |

### Latency

| Model | Contrast | Difference | 95% CI | Tasks |
|---|---|---:|---:|---:|
| CodeQwen1.5 | Zero-Shot minus Few-Shot | +0.47 s | [-1.73, +2.63] s | 30 |
| CodeQwen1.5 | Zero-Shot minus CoT | +1.26 s | [-0.28, +2.93] s | 30 |
| CodeQwen1.5 | Few-Shot minus CoT | +0.79 s | [-1.36, +3.13] s | 30 |
| Qwen2.5-Coder | Zero-Shot minus Few-Shot | +0.60 s | [-0.70, +1.78] s | 30 |
| Qwen2.5-Coder | Zero-Shot minus CoT | +0.21 s | [-0.58, +1.04] s | 30 |
| Qwen2.5-Coder | Few-Shot minus CoT | -0.39 s | [-1.16, +0.39] s | 30 |

### Mutation score

| Model | Contrast | Difference | 95% CI | Tasks |
|---|---|---:|---:|---:|
| CodeQwen1.5 | CoT minus Zero-Shot | -0.89 pp | [-18.46, +16.69] pp | 29 |
| CodeQwen1.5 | CoT minus Few-Shot | +0.84 pp | [-17.12, +18.32] pp | 29 |
| CodeQwen1.5 | Zero-Shot minus Few-Shot | +1.73 pp | [-20.86, +24.29] pp | 29 |
| Qwen2.5-Coder | CoT minus Zero-Shot | -3.28 pp | [-16.38, +7.07] pp | 29 |
| Qwen2.5-Coder | CoT minus Few-Shot | -6.17 pp | [-22.48, +9.15] pp | 29 |
| Qwen2.5-Coder | Zero-Shot minus Few-Shot | -2.89 pp | [-17.41, +10.71] pp | 29 |

## Kendall rank agreement for latency

The saved task-level Kendall analysis for latency has mean tau = -0.022 and median tau = 0.333, with 16 tasks positive and 14 negative. With only three strategies and two repetitions, tau is descriptive; the saved per-task p-values do not support a significant task-level claim (smallest p = 0.33).
