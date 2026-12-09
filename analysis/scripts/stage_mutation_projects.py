"""Create isolated, baseline-passing pytest projects for mutation testing."""

from __future__ import annotations

import ast
import csv
import shutil
import subprocess
import sys
from zipfile import ZipFile
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
WORK_ROOT = Path(__file__).resolve().parent
DATA_ROOT = PROJECT_ROOT / "data"
PROJECTS_ROOT = WORK_ROOT / "mutation_projects"
RESULTS_CSV = DATA_ROOT / "derived" / "record_level_results.csv"

GROUPS = {
    ("Qwen/CodeQwen1.5-7B-Chat", "zero_shot"): "codeqwen_zero_shot",
    ("Qwen/CodeQwen1.5-7B-Chat", "few_shot"): "codeqwen_few_shot",
    ("Qwen/CodeQwen1.5-7B-Chat", "chain_of_thought"): "codeqwen_cot",
    ("Qwen/Qwen2.5-Coder-7B-Instruct", "zero_shot"): "qwen25_zero_shot",
    ("Qwen/Qwen2.5-Coder-7B-Instruct", "few_shot"): "qwen25_few_shot",
    ("Qwen/Qwen2.5-Coder-7B-Instruct", "chain_of_thought"): "qwen25_cot",
}


def read_results() -> list[dict[str, str]]:
    with RESULTS_CSV.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def alias_modules(test_path: Path, canonical: str, target: str) -> dict[str, str]:
    """Recreate the original evaluation runner's compatibility imports."""
    tree = ast.parse(test_path.read_text(encoding="utf-8-sig"))
    result: dict[str, str] = {}

    def register(module: str, body: str) -> None:
        if module == canonical:
            return
        previous = result.get(module)
        if previous is not None and previous != body:
            raise ValueError(f"Conflicting compatibility import for {module}")
        result[module] = body

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module != canonical:
            matching = [a for a in node.names if a.name == target]
            if matching:
                lines = [
                    f"from {canonical} import {a.name} as {a.asname or a.name}"
                    for a in matching
                ]
                register(node.module, "\n".join(lines) + "\n")
        elif isinstance(node, ast.Import):
            for imported in node.names:
                module_alias = imported.asname or imported.name.split(".")[0]
                used_as_target = any(
                    isinstance(child, ast.Attribute)
                    and isinstance(child.value, ast.Name)
                    and child.value.id == module_alias
                    and child.attr == target
                    for child in ast.walk(tree)
                )
                if used_as_target:
                    register(imported.name, f"from {canonical} import {target}\n")

    return result


def write_alias(project_dir: Path, module_name: str, body: str) -> None:
    path = project_dir.joinpath(*module_name.split(".")).with_suffix(".py")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def main() -> None:
    if PROJECTS_ROOT.exists():
        raise SystemExit(f"Refusing to reuse existing mutation projects: {PROJECTS_ROOT}")

    targets_root = DATA_ROOT / "benchmark" / "targets"
    tests_root = DATA_ROOT / "generated_tests"
    if not any(tests_root.glob("*.py")):
        tests_root.mkdir(parents=True, exist_ok=True)
        package = DATA_ROOT / "raw" / "generated_tests_package.zip"
        with ZipFile(package) as archive:
            for name in archive.namelist():
                if name.endswith(".py"):
                    (tests_root / Path(name).name).write_bytes(archive.read(name))
    target_files = sorted(targets_root.glob("*.py"))
    rows = read_results()
    passing_rows = [r for r in rows if r["all_tests_passed"].lower() == "true"]
    if len(target_files) != 30 or len(passing_rows) != 178:
        raise SystemExit(
            f"Unexpected inputs: {len(target_files)} benchmark targets, "
            f"{len(passing_rows)} baseline-passing records"
        )

    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in passing_rows:
        grouped[(row["model"], row["strategy"])].append(row)

    PROJECTS_ROOT.mkdir(parents=True)
    staging_rows: list[dict[str, str]] = []
    summary_rows: list[dict[str, str]] = []
    venv_python = WORK_ROOT / ".venv" / "Scripts" / "python.exe"

    for key, group_name in GROUPS.items():
        project_dir = PROJECTS_ROOT / group_name
        tests_dir = project_dir / "tests"
        tests_dir.mkdir(parents=True)

        for target_path in target_files:
            shutil.copy2(target_path, project_dir / target_path.name)

        alias_contents: dict[str, str] = {}
        for row in grouped[key]:
            source_path = tests_root / row["test_file"]
            shutil.copy2(source_path, tests_dir / source_path.name)
            canonical = Path(row["source_file"]).stem
            for module_name, body in alias_modules(source_path, canonical, row["target_function"]).items():
                previous = alias_contents.get(module_name)
                if previous is not None and previous != body:
                    raise SystemExit(
                        f"Alias collision in {group_name}: {module_name} has different targets"
                    )
                alias_contents[module_name] = body
            staging_rows.append(
                {
                    "group": group_name,
                    "record_id": row["record_id"],
                    "task_id": row["task_id"],
                    "model": row["model"],
                    "strategy": row["strategy"],
                    "repetition": row["repetition"],
                    "test_file": row["test_file"],
                    "source_file": row["source_file"],
                    "target_function": row["target_function"],
                }
            )

        for module_name, body in alias_contents.items():
            write_alias(project_dir, module_name, body)

        source_paths = ",\n".join(
            f'  "{path.name}"' for path in target_files
        )
        alias_paths = [
            project_dir.joinpath(*module.split(".")).with_suffix(".py")
            for module in alias_contents
        ]
        also_copy = ""
        if alias_paths:
            relative_aliases = [p.relative_to(project_dir).as_posix() for p in alias_paths]
            also_copy = "also_copy = [" + ", ".join(f'"{p}"' for p in relative_aliases) + "]\n"
        pyproject = (
            "[tool.mutmut]\n"
            f"source_paths = [\n{source_paths}\n]\n"
            'pytest_add_cli_args_test_selection = ["tests/"]\n'
            f"{also_copy}"
            'mutants_dir = ".mutants"\n'
            "\n"
            "[tool.pytest.ini_options]\n"
            'pythonpath = ["."]\n'
        )
        (project_dir / "pyproject.toml").write_text(pyproject, encoding="utf-8")

        baseline = subprocess.run(
            [str(venv_python), "-m", "pytest", "-q", "tests/"],
            cwd=project_dir,
            capture_output=True,
            text=True,
            timeout=300,
        )
        (project_dir / "baseline_pytest.log").write_text(
            baseline.stdout + baseline.stderr,
            encoding="utf-8",
        )
        if baseline.returncode != 0:
            raise SystemExit(
                f"Baseline pytest failed for {group_name}; see {project_dir / 'baseline_pytest.log'}"
            )

        summary_rows.append(
            {
                "group": group_name,
                "model": key[0],
                "strategy": key[1],
                "baseline_passing_test_files": str(len(grouped[key])),
                "targets_with_at_least_one_passing_test": str(
                    len({r["source_file"] for r in grouped[key]})
                ),
                "benchmark_targets_in_mutation_scope": str(len(target_files)),
                "baseline_pytest_exit_code": str(baseline.returncode),
            }
        )
        print(
            f"{group_name}: {len(grouped[key])} baseline-passing test files, "
            f"{len({r['source_file'] for r in grouped[key]})}/30 targets exercised; "
            "grouped pytest baseline passed",
            flush=True,
        )

    with (PROJECTS_ROOT / "staging_manifest.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(staging_rows[0]))
        writer.writeheader()
        writer.writerows(staging_rows)
    with (PROJECTS_ROOT / "staging_summary.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0]))
        writer.writeheader()
        writer.writerows(summary_rows)
    print(f"Staged {len(staging_rows)} baseline-passing test files across 6 groups.", flush=True)


if __name__ == "__main__":
    main()
