import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DERIVED=ROOT/'data'/'derived'

def rows(name):
    with (DERIVED/name).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def fmt(v,d=2): return f'{float(v):+.{d}f}'
summary=rows('model_strategy_summary.csv')
body=rows('body_only_coverage_summary.csv')
mutation=rows('mutation_score_by_condition.csv')
rank=rows('ranking_top_strategy_frequency.csv')
pairs=rows('ranking_pairwise_bootstrap.csv')
mutpairs=rows('mutation_score_pairwise_bootstrap.csv')
model_short={'CodeQwen1.5-7B-Chat':'CodeQwen1.5','Qwen2.5-Coder-7B-Instruct':'Qwen2.5-Coder','Qwen/CodeQwen1.5-7B-Chat':'CodeQwen1.5','Qwen/Qwen2.5-Coder-7B-Instruct':'Qwen2.5-Coder'}
strategy={'zero_shot':'Zero-Shot','few_shot':'Few-Shot','chain_of_thought':'CoT','Chain-of-Thought':'CoT','Few-Shot':'Few-Shot','Zero-Shot':'Zero-Shot'}
metric_labels={'all_tests_passed':'All-tests-pass','syntax_valid':'Syntax validity','coverage':'Statement coverage','body_coverage':'Body-only coverage','generation_seconds':'Latency','mutation_score_pct':'Mutation score'}
# ranking frequencies as matrix
freq={(r['metric'],r['model'],r['strategy']):float(r['bootstrap_top_rank_pct']) for r in rank}
ns={(r['metric'],r['model']):int(r['complete_tasks']) for r in rank}
metrics=['all_tests_passed','syntax_valid','coverage','body_coverage','generation_seconds','mutation_score_pct']
models=['Qwen/CodeQwen1.5-7B-Chat','Qwen/Qwen2.5-Coder-7B-Instruct']
strategies=['zero_shot','few_shot','chain_of_thought']
lines=['# Ranking analysis addendum','', 'Task-level paired bootstrap results using 10,000 resamples (seed 20261208). For original outcomes, each task value is the mean of its two repetitions; pairwise comparisons use tasks observed for both strategies. Coverage analyses use complete measured task values; the bootstrap top-rank table uses tasks observed for all three strategies. Mutation pairwise intervals come from the dedicated mutation analysis and use 29 targets with generated mutants.','', '## Observed ordering by condition mean','', '| Metric | CodeQwen1.5-7B-Chat | Qwen2.5-Coder-7B-Instruct |','|---|---|---|']
lines += [
'| All-tests-pass | CoT (48.3%) > Zero-Shot = Few-Shot (41.7%) | Zero-Shot (61.7%) > CoT (53.3%) > Few-Shot (50.0%) |',
'| Syntax validity | Zero-Shot (96.7%) > CoT (95.0%) > Few-Shot (90.0%) | Zero-Shot = CoT (100%) > Few-Shot (98.3%) |',
'| Statement coverage | Zero-Shot (99.80%) > CoT (99.79%) > Few-Shot (99.77%) | Zero-Shot = CoT (100%) > Few-Shot (94.25%) |',
'| Body-only coverage | Zero-Shot (99.77%) > CoT (99.76%) > Few-Shot (99.74%) | Zero-Shot = CoT (100%) > Few-Shot (91.38%) |',
'| Latency (lower is better) | CoT (19.80 s) < Few-Shot (20.59 s) < Zero-Shot (21.06 s) | Few-Shot (11.35 s) < CoT (11.74 s) < Zero-Shot (11.95 s) |',
'| Pooled mutation score | CoT (52.18%) > Zero-Shot (46.03%) > Few-Shot (45.24%) | Zero-Shot (56.55%) > Few-Shot (55.36%) > CoT (50.20%) |','',
'## Bootstrap frequency of ranking first','', 'Each cell is the percentage of task-bootstrap resamples in which the strategy had the highest task-averaged value (lowest for latency); ties are split evenly. The mutation row uses an equal-weight mean of per-task mutation percentages for ranking frequency, while the headline mutation scores above are pooled across mutants. These are descriptive stability summaries, not probabilities that a strategy is universally best.','', '| Metric | CQ Zero-Shot | CQ Few-Shot | CQ CoT | Q25 Zero-Shot | Q25 Few-Shot | Q25 CoT | Complete tasks (CQ/Q25) |','|---|---:|---:|---:|---:|---:|---:|---:|']
for metric in metrics:
    cells=[f'{freq[(metric,m,s)]:.1f}%' for m in models for s in strategies]
    n=f'{ns[(metric,models[0])]}/{ns[(metric,models[1])]} '
    lines.append(f'| {metric_labels[metric]} | '+' | '.join(cells)+f' | {n}|')
lines += ['', '## Paired differences and 95% task-bootstrap intervals', '', 'Contrasts are first strategy minus second. Percentage metrics are reported in percentage points (pp); latency is in seconds. A positive latency difference means the first strategy took longer. The intervals include zero in every reported pair; the task resampling does not establish a statistically clear strategy difference.', '']

for metric in metrics:
    if metric=='mutation_score_pct':
        source=mutpairs
        model_key='model'
        contrast_key='contrast_first_minus_second'
        diff_key='difference_percentage_points_task_mean'
        low_key='bootstrap_95ci_low'; high_key='bootstrap_95ci_high'; ntask_key='tasks_with_generated_mutants'
    else:
        source=[r for r in pairs if r['metric']==metric]
        model_key='model'; contrast_key='contrast_first_minus_second'; diff_key='difference_task_mean'; low_key='ci95_low'; high_key='ci95_high'; ntask_key='paired_tasks'
    lines += [f'### {metric_labels[metric]}','', '| Model | Contrast | Difference | 95% CI | Tasks |','|---|---|---:|---:|---:|']
    for model in models:
        for r in source:
            if r[model_key]!=model: continue
            c=r[contrast_key].replace('_minus_',' minus ').replace('chain_of_thought','CoT').replace('zero_shot','Zero-Shot').replace('few_shot','Few-Shot')
            scale=100 if metric in ['all_tests_passed','syntax_valid'] else 1
            unit=' s' if metric=='generation_seconds' else ' pp'
            diff=fmt(float(r[diff_key])*scale)+unit
            lo=fmt(float(r[low_key])*scale); hi=fmt(float(r[high_key])*scale)
            lines.append(f'| {model_short[model]} | {c} | {diff} | [{lo}, {hi}]{unit} | {r[ntask_key]} |')
    lines.append('')
lines += ['## Kendall rank agreement for latency','', 'The saved task-level Kendall analysis for latency has mean tau = -0.022 and median tau = 0.333, with 16 tasks positive and 14 negative. With only three strategies and two repetitions, tau is descriptive; the saved per-task p-values do not support a significant task-level claim (smallest p = 0.33).','']
(ROOT/'analysis'/'ranking_analysis_addendum.md').write_text('\n'.join(lines),encoding='utf-8')
print('Wrote ranking_analysis_addendum.md with',sum(len([r for r in x if r]) for x in [pairs,mutpairs]),'paired contrast rows.')
