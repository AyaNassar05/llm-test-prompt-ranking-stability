import csv, math, random, html, statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data' / 'derived'
FIGURES = ROOT / 'paper' / 'figures'
SEED = 20261208
N_BOOT = 10000
STRATEGIES = ['zero_shot', 'few_shot', 'chain_of_thought']
STRAT_LABELS = {'zero_shot':'Zero-Shot', 'few_shot':'Few-Shot', 'chain_of_thought':'CoT'}
MODELS = ['Qwen/CodeQwen1.5-7B-Chat', 'Qwen/Qwen2.5-Coder-7B-Instruct']
MODEL_SHORT = {MODELS[0]:'CodeQwen1.5', MODELS[1]:'Qwen2.5-Coder'}
METRICS = {
    'all_tests_passed': ('All tests pass', True),
    'syntax_valid': ('Syntax valid', True),
    'coverage': ('Line coverage', True),
    'body_coverage': ('Body-only coverage', True),
    'generation_seconds': ('Latency', False),
    'mutation_score_pct': ('Mutation score', True),
}

def read_csv(name):
    with (OUT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def mean(xs):
    return sum(xs) / len(xs) if xs else None

def percentile(sorted_xs, p):
    pos = (len(sorted_xs) - 1) * p
    lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    if lo == hi: return sorted_xs[lo]
    return sorted_xs[lo] * (hi-pos) + sorted_xs[hi] * (pos-lo)

def add_observation(store, model, strategy, task, value):
    if value is not None:
        store[(model, strategy)][task].append(value)

records = read_csv('record_level_results.csv')
raw = {metric: defaultdict(lambda: defaultdict(list)) for metric in ['all_tests_passed','syntax_valid','coverage','body_coverage','generation_seconds']}
for row in records:
    model, strategy, task = row['model'], row['strategy'], row['task_id']
    add_observation(raw['all_tests_passed'], model, strategy, task, float(row['all_tests_passed'] == 'True'))
    add_observation(raw['syntax_valid'], model, strategy, task, float(row['syntax_valid'] == 'True'))
    add_observation(raw['generation_seconds'], model, strategy, task, float(row['generation_seconds']))
    if row['usable_coverage'] == 'True' and row['line_coverage_percent']:
        add_observation(raw['coverage'], model, strategy, task, float(row['line_coverage_percent']))
for row in read_csv('line_coverage_corrected.csv'):
    if row['statements'] and row['covered_lines'] and int(row['statements']) > 1:
        body_total = int(row['statements']) - 1
        body_executed = max(0, int(row['covered_lines']) - 1)
        add_observation(raw['body_coverage'], row['model'], row['strategy'], row['task_id'], 100*body_executed/body_total)

# Use per-task mutation scores from the saved supplementary analysis.
raw['mutation_score_pct'] = defaultdict(lambda: defaultdict(list))
for row in read_csv('mutation_score_by_task.csv'):
    if row['mutation_score_pct']:
        add_observation(raw['mutation_score_pct'], row['model'], row['strategy'], row['task_id'], float(row['mutation_score_pct']))

values = {m: defaultdict(dict) for m in METRICS}
for metric in METRICS:
    for (model, strategy), tasks in raw[metric].items():
        for task, obs in tasks.items():
            values[metric][(model,strategy)][task] = mean(obs)

def kendall_tau_b(xs, ys):
    concordant = discordant = tie_x = tie_y = 0
    for i in range(len(xs)):
        for j in range(i+1,len(xs)):
            sx = (xs[i] > xs[j]) - (xs[i] < xs[j])
            sy = (ys[i] > ys[j]) - (ys[i] < ys[j])
            if sx == 0 and sy != 0: tie_x += 1
            elif sy == 0 and sx != 0: tie_y += 1
            elif sx and sy:
                if sx == sy: concordant += 1
                else: discordant += 1
    denom = math.sqrt((concordant+discordant+tie_x)*(concordant+discordant+tie_y))
    return (concordant-discordant)/denom if denom else None

kendall_rows=[]
latency_common=set.intersection(*[set(values['generation_seconds'].get((m,s),{})) for m in MODELS for s in STRATEGIES])
for task in sorted(latency_common):
    x=[values['generation_seconds'][(MODELS[0],s)][task] for s in STRATEGIES]
    y=[values['generation_seconds'][(MODELS[1],s)][task] for s in STRATEGIES]
    tau=kendall_tau_b(x,y)
    kendall_rows.append({'task_id':task,'metric':'latency','kendall_tau_b':f'{tau:.6f}' if tau is not None else ''})

# Per-condition task-level means, observation counts, bootstrap paired contrasts,
# and bootstrap probability that each strategy has the best task-averaged score.
summary_rows, contrast_rows, rank_rows = [], [], []
metric_ids = list(METRICS)
for mi, metric in enumerate(metric_ids):
    display, higher = METRICS[metric]
    for model_i, model in enumerate(MODELS):
        tasksets = [set(values[metric].get((model,s),{})) for s in STRATEGIES]
        common = set.intersection(*tasksets) if tasksets else set()
        common_tasks = sorted(common)
        for strategy in STRATEGIES:
            d = values[metric].get((model,strategy),{})
            obs = list(d.values())
            summary_rows.append({'metric':metric,'model':model,'strategy':strategy,'task_mean':f'{mean(obs):.6f}' if obs else '', 'tasks_available':len(obs), 'tasks_common_all_strategies':len(common_tasks), 'direction':'higher_is_better' if higher else 'lower_is_better'})
        rng = random.Random(SEED + mi*100 + model_i*10)
        if common_tasks:
            scores = {s:[values[metric][(model,s)][t] for t in common_tasks] for s in STRATEGIES}
            wins = dict.fromkeys(STRATEGIES,0.0)
            for _ in range(N_BOOT):
                idx = [rng.randrange(len(common_tasks)) for _ in common_tasks]
                means = {s:mean([scores[s][i] for i in idx]) for s in STRATEGIES}
                best = max(means.values()) if higher else min(means.values())
                winners = [s for s in STRATEGIES if abs(means[s]-best) < 1e-12]
                for s in winners: wins[s] += 1/len(winners)
            for s in STRATEGIES:
                rank_rows.append({'metric':metric,'model':model,'strategy':s,'bootstrap_top_rank_pct':f'{100*wins[s]/N_BOOT:.2f}','complete_tasks':len(common_tasks),'resamples':N_BOOT,'seed':SEED})
        for ci, (first, second) in enumerate([(STRATEGIES[0],STRATEGIES[1]),(STRATEGIES[0],STRATEGIES[2]),(STRATEGIES[1],STRATEGIES[2])]):
            # Mutation pairwise intervals were generated by the dedicated
            # mutation summarizer and remain in mutation_score_pairwise_bootstrap.csv.
            if metric == 'mutation_score_pct':
                continue
            d1, d2 = values[metric].get((model,first),{}), values[metric].get((model,second),{})
            paired = sorted(set(d1) & set(d2))
            diffs = [d1[t]-d2[t] for t in paired]
            if not diffs: continue
            point = mean(diffs)
            prng = random.Random(SEED + mi*1000 + model_i*100 + ci)
            boots = sorted(mean([diffs[prng.randrange(len(diffs))] for _ in diffs]) for _ in range(N_BOOT))
            contrast_rows.append({'metric':metric,'model':model,'contrast_first_minus_second':f'{first} minus {second}','difference_task_mean':f'{point:.6f}','ci95_low':f'{percentile(boots,.025):.6f}','ci95_high':f'{percentile(boots,.975):.6f}','paired_tasks':len(paired),'direction':'higher_is_better' if higher else 'lower_is_better','resamples':N_BOOT,'seed':SEED})

def write_csv(name, rows):
    if not rows: return
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
write_csv('ranking_task_level_summary.csv', summary_rows)
write_csv('ranking_pairwise_bootstrap.csv', contrast_rows)
write_csv('ranking_top_strategy_frequency.csv', rank_rows)
write_csv('kendall_latency_task_results.csv',kendall_rows)
ktaus=[float(r['kendall_tau_b']) for r in kendall_rows if r['kendall_tau_b']]
kendall_summary=[{'metric':'latency','tasks':len(ktaus),'mean_tau_b':f'{mean(ktaus):.6f}','median_tau_b':f'{statistics.median(ktaus):.6f}','positive_tasks':sum(v>0 for v in ktaus),'negative_tasks':sum(v<0 for v in ktaus),'tied_tasks':sum(v==0 for v in ktaus)}]
write_csv('kendall_latency_summary.csv',kendall_summary)
body_group_rows=[]
for (model,strategy), tasks in raw['body_coverage'].items():
    all_values=[v for obs in tasks.values() for v in obs]
    body_group_rows.append({'model':model,'strategy':strategy,'coverage_n':len(all_values),'mean_body_only_coverage_pct':f'{mean(all_values):.2f}'})
write_csv('body_only_coverage_summary.csv',body_group_rows)

# Rebuild condition summaries from the saved record-level data.
mut_summary = {(r['model'],r['strategy']):r for r in read_csv('mutation_score_by_condition.csv')}
condition_summary=[]
for model in MODELS:
    for strategy in STRATEGIES:
        metric_lists={metric:[v for obs in raw[metric].get((model,strategy),{}).values() for v in obs] for metric in ['syntax_valid','all_tests_passed','coverage','body_coverage','generation_seconds']}
        syntax=metric_lists['syntax_valid']; passed=metric_lists['all_tests_passed']; latency=metric_lists['generation_seconds']
        cov=metric_lists['coverage']; body=metric_lists['body_coverage']; mut=mut_summary[(model,strategy)]
        condition_summary.append({
            'model':model,'strategy':strategy,'records':len(syntax),
            'syntax_valid_n':int(sum(syntax)),'syntax_valid_pct':f'{100*mean(syntax):.2f}',
            'all_tests_passed_n':int(sum(passed)),'all_tests_passed_pct':f'{100*mean(passed):.2f}',
            'coverage_n':len(cov),'mean_line_coverage_pct':f'{mean(cov):.2f}',
            'body_coverage_n':len(body),'mean_body_only_coverage_pct':f'{mean(body):.2f}',
            'mean_latency_seconds':f'{mean(latency):.2f}','median_latency_seconds':f'{statistics.median(latency):.2f}',
            'sd_latency_seconds':f'{statistics.stdev(latency):.2f}',
            'mutants_total':mut['mutants_total'],'overall_mutation_score_pct':mut['overall_mutation_score_pct'],
            'mutation_score_test_reached_pct':mut['mutation_score_test_reached_pct']})
summary={(r['model'],r['strategy']):r for r in condition_summary}
write_csv('condition_metrics_summary.csv',condition_summary)
# Publication-friendly SVG figures use these rebuilt summaries.
colors = {'zero_shot':'#2F6B9A','few_shot':'#D08B28','chain_of_thought':'#438A68'}
conditions = [(m,s) for m in MODELS for s in STRATEGIES]

def text(x,y,s,size=14,anchor='middle',fill='#222',weight='normal'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial, sans-serif" font-size="{size}" fill="{fill}" font-weight="{weight}">{html.escape(str(s))}</text>'

def svg_header(w,h,title,desc):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">','<rect width="100%" height="100%" fill="white"/>',text(w/2,32,title,22,weight='bold'),text(w/2,56,desc,12,fill='#555')]

# Figure 1: rate metrics side by side; full scale keeps ceiling coverage visible as ceiling.
W,H=1220,560
parts=svg_header(W,H,'Evaluation outcomes by model and prompting strategy','Percentages on a 0–100 scale. Coverage N varies; mutation scores are post-hoc raw tool scores.')
panels=[('all_tests_passed','All-tests-pass rate','all_tests_passed_pct'),('coverage','Statement coverage','mean_line_coverage_pct'),('mutation_score_pct','Mutation score','overall_mutation_score_pct')]
lefts=[40,445,850]; panelw=370; top=145; rowh=39; plotw=265
for pi,(metric,title,col) in enumerate(panels):
    x0=lefts[pi]
    parts += [text(x0+panelw/2,100,title,17,weight='bold')]
    for tick in [0,50,100]:
        x=x0+76+(tick/100)*plotw
        parts += [f'<line x1="{x:.1f}" y1="{top-15}" x2="{x:.1f}" y2="{top+6*rowh-6}" stroke="#ddd"/>',text(x,top-22,tick,10)]
    for ci,(model,strategy) in enumerate(conditions):
        row = mut_summary[(model,strategy)] if metric=='mutation_score_pct' else summary[(model,strategy)]
        v=float(row[col]); y=top+ci*rowh; x=x0+76; bw=plotw*v/100
        lab=f'{"CQ" if model==MODELS[0] else "Q25"} {STRAT_LABELS[strategy]}'
        parts += [text(x0+69,y+15,lab,10,'end','#333'),f'<rect x="{x}" y="{y}" width="{bw:.1f}" height="19" rx="2" fill="{colors[strategy]}"/>',text(x+bw+5,y+14,f'{v:.1f}%',10,'start')]
# legend
lx=385
for i,s in enumerate(STRATEGIES):
    x=lx+i*160
    parts += [f'<rect x="{x}" y="500" width="16" height="16" fill="{colors[s]}"/>',text(x+23,513,STRAT_LABELS[s],12,'start')]
parts += [text(W/2,540,'CQ = CodeQwen1.5-7B-Chat; Q25 = Qwen2.5-Coder-7B-Instruct',11,fill='#555'),'</svg>']
FIGURES.mkdir(parents=True, exist_ok=True)
(FIGURES/'figure1_quality_outcomes.svg').write_text('\n'.join(parts),encoding='utf-8')

# Figure 2: heatmap of bootstrap top-rank probability by metric/model/strategy.
W,H=1080,490
parts=svg_header(W,H,'Bootstrap frequency of each strategy ranking first','10,000 paired task resamples; complete-case tasks within each model-metric; latency ranks lower values first.')
rankmap={(r['metric'],r['model'],r['strategy']):float(r['bootstrap_top_rank_pct']) for r in rank_rows}
metrics_show=['all_tests_passed','syntax_valid','coverage','body_coverage','generation_seconds','mutation_score_pct']
labels={'all_tests_passed':'All tests pass','syntax_valid':'Syntax validity','coverage':'Statement coverage','body_coverage':'Body-only coverage','generation_seconds':'Generation latency','mutation_score_pct':'Mutation score'}
startx=290; colw=120; rowh=52; starty=125
for j,(model,strategy) in enumerate(conditions):
    x=startx+j*colw
    parts += [text(x+colw/2,82,MODEL_SHORT[model],12,weight='bold'),text(x+colw/2,102,STRAT_LABELS[strategy],11)]
for i,metric in enumerate(metrics_show):
    y=starty+i*rowh
    parts += [text(startx-18,y+33,labels[metric],13,'end')]
    for j,(model,strategy) in enumerate(conditions):
        v=rankmap.get((metric,model,strategy),0.0)
        a=0.12 + 0.68*v/100
        x=startx+j*colw
        parts += [f'<rect x="{x}" y="{y}" width="{colw-2}" height="{rowh-2}" rx="4" fill="#2F6B9A" fill-opacity="{a:.3f}"/>',text(x+(colw-2)/2,y+31,f'{v:.1f}%',13,'middle','#fff' if a>.5 else '#222','bold')]
parts += [text(W/2,470,'Top-rank frequency is descriptive; it does not establish a best strategy.',12,fill='#555'),'</svg>']
(FIGURES/'figure2_ranking_stability.svg').write_text('\n'.join(parts),encoding='utf-8')

print('Wrote', len(summary_rows), 'condition summaries,',len(contrast_rows),'paired contrasts,',len(rank_rows),'rank frequencies, and 2 SVG figures.')
print('Complete-case tasks per metric/model:')
for metric in metric_ids:
    for model in MODELS:
        tasks=set.intersection(*[set(values[metric].get((model,s),{})) for s in STRATEGIES])
        print(metric, MODEL_SHORT[model], len(tasks))


