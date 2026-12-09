"""Aggregate mutmut results by model, strategy, and benchmark task."""

from __future__ import annotations

import csv
import json
import random
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
WORK_ROOT = Path(__file__).resolve().parent
RUNS_ROOT = WORK_ROOT / "mutation_projects"
OUTPUT_ROOT = PROJECT_ROOT / "data" / "derived"
SEED = 20261208
BOOTSTRAPS = 10_000

GROUPS = {
    ("Qwen/CodeQwen1.5-7B-Chat", "zero_shot"): ("codeqwen_zero_shot", ".mutants"),
    ("Qwen/CodeQwen1.5-7B-Chat", "few_shot"): ("codeqwen_few_shot", ".mutants"),
    ("Qwen/CodeQwen1.5-7B-Chat", "chain_of_thought"): ("codeqwen_cot", ".mutants"),
    ("Qwen/Qwen2.5-Coder-7B-Instruct", "zero_shot"): ("qwen25_zero_shot", ".mutants-aliasfix"),
    ("Qwen/Qwen2.5-Coder-7B-Instruct", "few_shot"): ("qwen25_few_shot", ".mutants"),
    ("Qwen/Qwen2.5-Coder-7B-Instruct", "chain_of_thought"): ("qwen25_cot", ".mutants-aliasfix"),
}

STATUS_BY_EXIT = {
    0: "survived",
    1: "killed",
    3: "killed",
    5: "no_tests",
    33: "no_tests",
    34: "skipped",
    35: "suspicious",
    36: "timeout",
    -24: "timeout",
    24: "timeout",
    152: "timeout",
    255: "timeout",
    37: "caught_by_type_check",
    -11: "segfault",
    -9: "segfault",
    2: "interrupted",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def percentile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def main() -> None:
    records = read_csv(OUTPUT_ROOT / "record_level_results.csv")
    task_by_source: dict[str, str] = {}
    for row in records:
        if row["source_file"]:
            task_by_source[row["source_file"]] = row["task_id"]
    if len(task_by_source) != 30:
        raise SystemExit(f"Expected 30 mapped benchmark targets; found {len(task_by_source)}")

    staging_summary = {
        row["group"]: row for row in read_csv(RUNS_ROOT / "staging_summary.csv")
    }
    task_rows: list[dict[str, str]] = []
    group_rows: list[dict[str, str]] = []
    task_score_by_condition: dict[tuple[str, str], dict[str, float]] = {}

    for condition, (group_name, mutants_dir_name) in GROUPS.items():
        mutants_dir = RUNS_ROOT / group_name / mutants_dir_name
        source_stats: dict[str, Counter[str]] = {}
        for meta_path in mutants_dir.glob("*.py.meta"):
            source_file = meta_path.name.removesuffix(".meta")
            payload = json.loads(meta_path.read_text(encoding="utf-8"))
            counts: Counter[str] = Counter()
            for exit_code in payload.get("exit_code_by_key", {}).values():
                status = STATUS_BY_EXIT.get(exit_code, "unclassified")
                counts[status] += 1
            source_stats[source_file] = counts

        per_task: dict[str, float] = {}
        group_counts: Counter[str] = Counter()
        for source_file, task_id in task_by_source.items():
            counts = source_stats.get(source_file, Counter())
            total = sum(counts.values())
            if total == 0:
                task_rows.append(
                    {
                        "group": group_name,
                        "model": condition[0],
                        "strategy": condition[1],
                        "task_id": task_id,
                        "source_file": source_file,
                        "mutants_total": "0",
                        "mutants_killed": "0",
                        "mutants_survived": "0",
                        "mutants_no_tests": "0",
                        "mutants_timed_out": "0",
                        "mutants_skipped": "0",
                        "mutation_score_pct": "",
                        "mutation_score_test_reached_pct": "",
                    }
                )
                continue
            for status, count in counts.items():
                group_counts[status] += count
            killed = counts["killed"]
            timed_out = counts["timeout"]
            skipped = counts["skipped"]
            overall_denominator = total - skipped
            test_reached_denominator = total - skipped - counts["no_tests"]
            overall_score = 100 * (killed + timed_out) / overall_denominator
            conditional_score = (
                100 * (killed + timed_out) / test_reached_denominator
                if test_reached_denominator
                else 0.0
            )
            per_task[task_id] = overall_score
            task_rows.append(
                {
                    "group": group_name,
                    "model": condition[0],
                    "strategy": condition[1],
                    "task_id": task_id,
                    "source_file": source_file,
                    "mutants_total": str(total),
                    "mutants_killed": str(killed),
                    "mutants_survived": str(counts["survived"]),
                    "mutants_no_tests": str(counts["no_tests"]),
                    "mutants_timed_out": str(timed_out),
                    "mutants_skipped": str(skipped),
                    "mutation_score_pct": f"{overall_score:.6f}",
                    "mutation_score_test_reached_pct": f"{conditional_score:.6f}",
                }
            )

        task_score_by_condition[condition] = per_task
        total = sum(group_counts.values())
        killed = group_counts["killed"]
        timeout = group_counts["timeout"]
        skipped = group_counts["skipped"]
        no_tests = group_counts["no_tests"]
        denominator = total - skipped
        reached_denominator = denominator - no_tests
        overall_score = 100 * (killed + timeout) / denominator
        conditional_score = 100 * (killed + timeout) / reached_denominator if reached_denominator else 0
        stage = staging_summary[group_name]
        group_rows.append(
            {
                "group": group_name,
                "model": condition[0],
                "strategy": condition[1],
                "baseline_passing_test_files": stage["baseline_passing_test_files"],
                "targets_with_at_least_one_passing_test": stage["targets_with_at_least_one_passing_test"],
                "benchmark_targets": "30",
                "targets_with_mutants": str(sum(1 for source_file in task_by_source if sum(source_stats.get(source_file, Counter()).values()) > 0)),
                "mutants_total": str(total),
                "mutants_killed": str(killed),
                "mutants_survived": str(group_counts["survived"]),
                "mutants_no_tests": str(no_tests),
                "mutants_timed_out": str(timeout),
                "mutants_skipped": str(skipped),
                "mutants_unclassified": str(group_counts["unclassified"]),
                "overall_mutation_score_pct": f"{overall_score:.2f}",
                "mutation_score_test_reached_pct": f"{conditional_score:.2f}",
            }
        )

    def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    write_rows(OUTPUT_ROOT / "mutation_score_by_condition.csv", group_rows)
    write_rows(OUTPUT_ROOT / "mutation_score_by_task.csv", task_rows)

    bootstrap_rng = random.Random(SEED)
    comparison_rows: list[dict[str, str]] = []
    strategy_pairs = [
        ("chain_of_thought", "zero_shot"),
        ("chain_of_thought", "few_shot"),
        ("zero_shot", "few_shot"),
    ]
    tasks = sorted(set.intersection(*(set(values) for values in task_score_by_condition.values())))
    if len(tasks) != 29:
        raise SystemExit(f"Expected 29 tasks with generated mutants in every condition; found {len(tasks)}")
    for model in sorted({model for model, _ in GROUPS}):
        for first, second in strategy_pairs:
            first_scores = task_score_by_condition[(model, first)]
            second_scores = task_score_by_condition[(model, second)]
            observed = sum(first_scores[t] - second_scores[t] for t in tasks) / len(tasks)
            samples: list[float] = []
            for _ in range(BOOTSTRAPS):
                sampled = [bootstrap_rng.choice(tasks) for _ in tasks]
                samples.append(
                    sum(first_scores[t] - second_scores[t] for t in sampled) / len(sampled)
                )
            comparison_rows.append(
                {
                    "model": model,
                    "contrast_first_minus_second": f"{first} minus {second}",
                    "difference_percentage_points_task_mean": f"{observed:.2f}",
                    "bootstrap_95ci_low": f"{percentile(samples, 0.025):.2f}",
                    "bootstrap_95ci_high": f"{percentile(samples, 0.975):.2f}",
                    "tasks_with_generated_mutants": str(len(tasks)),
                    "resamples": str(BOOTSTRAPS),
                    "seed": str(SEED),
                }
            )
    write_rows(OUTPUT_ROOT / "mutation_score_pairwise_bootstrap.csv", comparison_rows)

    print("group,overall_score_pct,test_reached_score_pct,killed,survived,no_tests,timeout,total")
    for row in group_rows:
        print(
            ",".join(
                [
                    row["group"], row["overall_mutation_score_pct"],
                    row["mutation_score_test_reached_pct"], row["mutants_killed"],
                    row["mutants_survived"], row["mutants_no_tests"],
                    row["mutants_timed_out"], row["mutants_total"],
                ]
            )
        )
    print("Wrote condition, task-level, and paired-bootstrap mutation score CSVs.")


if __name__ == "__main__":
    main()
