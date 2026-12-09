import ast
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
TESTS_DIR = ROOT / "generated_tests"
TARGETS_DIR = ROOT / "benchmark_targets"
MANIFEST = ROOT / "uploads" / "generated_tests_manifest.csv"

OUTPUT = ROOT / "line_coverage_corrected.csv"
MAPPING_OUTPUT = ROOT / "task_source_mapping.csv"

TIMEOUT_SECONDS = 30


def get_target_functions():
    """Map each source function name to its Python file."""
    result = {}

    for path in TARGETS_DIR.glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))

        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                result[node.name] = path

    return result


def infer_target(test_path, target_functions):
    """Infer the benchmark function referenced by a generated test."""
    try:
        source = test_path.read_text(encoding="utf-8")
        tree = ast.parse(source)
    except SyntaxError:
        return None, "SYNTAX_ERROR", None

    imported_names = set()
    used_names = {
        node.id for node in ast.walk(tree)
        if isinstance(node, ast.Name)
    }

    defined_names = {
        node.name for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                imported_names.add(alias.name)

    # A test defining the benchmark function itself cannot measure
    # coverage of the original benchmark implementation.
    inline_matches = defined_names.intersection(target_functions)
    if inline_matches:
        if len(inline_matches) == 1:
            return target_functions[next(iter(inline_matches))], \
                "INLINE_IMPLEMENTATION", next(iter(inline_matches))
        return None, "AMBIGUOUS_TARGET", None

    candidates = imported_names.intersection(target_functions)

    if not candidates:
        candidates = used_names.intersection(target_functions)

    # Test names often include the target function name.
    if not candidates:
        test_function_names = [
            node.name for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_")
        ]

        for test_name in test_function_names:
            for function_name in target_functions:
                if test_name.startswith("test_" + function_name):
                    candidates.add(function_name)

    if len(candidates) == 1:
        name = next(iter(candidates))
        return target_functions[name], "OK", name

    if len(candidates) == 0:
        return None, "NO_TARGET_MATCH", None

    return None, "AMBIGUOUS_TARGET", None


def create_alias_modules(test_path, temp_dir, canonical_module, target_name):
    """Create compatibility modules for imports with different module names."""
    tree = ast.parse(test_path.read_text(encoding="utf-8"))

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module == canonical_module:
                continue

            matching_aliases = [
                alias for alias in node.names
                if alias.name == target_name
            ]

            if not matching_aliases:
                continue

            module_path = Path(temp_dir).joinpath(
                *node.module.split(".")
            ).with_suffix(".py")

            module_path.parent.mkdir(parents=True, exist_ok=True)

            lines = [
                f"from {canonical_module} import "
                f"{alias.name} as {alias.asname or alias.name}"
                for alias in matching_aliases
            ]

            module_path.write_text(
                "\n".join(lines) + "\n",
                encoding="utf-8"
            )

        elif isinstance(node, ast.Import):
            for alias in node.names:
                module_name = alias.name

                module_path = Path(temp_dir).joinpath(
                    *module_name.split(".")
                ).with_suffix(".py")

                # Only create an alias if the test refers to
                # the target function through this imported module.
                module_alias = alias.asname or module_name.split(".")[0]
                attributes = {
                    child.attr for child in ast.walk(tree)
                    if isinstance(child, ast.Attribute)
                    and isinstance(child.value, ast.Name)
                    and child.value.id == module_alias
                }

                if target_name not in attributes:
                    continue

                if module_name == canonical_module:
                    continue

                module_path.parent.mkdir(parents=True, exist_ok=True)
                module_path.write_text(
                    f"from {canonical_module} import {target_name}\n",
                    encoding="utf-8"
                )


def run_one_test(record, target_path, target_name):
    test_path = TESTS_DIR / record["test_file"]

    canonical_module = target_path.stem

    with tempfile.TemporaryDirectory(prefix="coverage_eval_") as temp:
        temp_path = Path(temp)

        shutil.copy2(target_path, temp_path / target_path.name)
        shutil.copy2(test_path, temp_path / test_path.name)

        create_alias_modules(
            test_path,
            temp,
            canonical_module,
            target_name
        )

        env = os.environ.copy()
        env["PYTHONPATH"] = (
            str(temp_path) + os.pathsep + env.get("PYTHONPATH", "")
        )

        command = [
            sys.executable, "-m", "coverage", "run",
            "--source", canonical_module,
            "-m", "pytest", "-q", test_path.name
        ]

        try:
            run = subprocess.run(
                command,
                cwd=temp,
                env=env,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS
            )
        except subprocess.TimeoutExpired:
            return {
                "status": "TIMEOUT",
                "pytest_exit_code": "",
                "statements": "",
                "covered_lines": "",
                "missing_lines": "",
                "line_coverage_percent": ""
            }

        coverage_json = temp_path / "coverage.json"

        coverage_command = [
            sys.executable, "-m", "coverage",
            "json", "-o", str(coverage_json)
        ]

        subprocess.run(
            coverage_command,
            cwd=temp,
            env=env,
            capture_output=True,
            text=True
        )

        if not coverage_json.exists():
            status = "TEST_FAILURE" if run.returncode else "NO_COVERAGE_DATA"
            return {
                "status": status,
                "pytest_exit_code": run.returncode,
                "statements": "",
                "covered_lines": "",
                "missing_lines": "",
                "line_coverage_percent": ""
            }

        try:
            data = json.loads(coverage_json.read_text(encoding="utf-8"))
            files = data.get("files", {})

            source_entry = None
            for filename, details in files.items():
                if Path(filename).name == target_path.name:
                    source_entry = details
                    break

            if source_entry is None:
                return {
                    "status": "NO_SOURCE_COVERAGE",
                    "pytest_exit_code": run.returncode,
                    "statements": "",
                    "covered_lines": "",
                    "missing_lines": "",
                    "line_coverage_percent": ""
                }

            summary = source_entry["summary"]
            status = "COMPLETED" if run.returncode == 0 else "TEST_FAILURE"

            return {
                "status": status,
                "pytest_exit_code": run.returncode,
                "statements": summary.get("num_statements", ""),
                "covered_lines": summary.get("covered_lines", ""),
                "missing_lines": summary.get("missing_lines", ""),
                "line_coverage_percent": summary.get("percent_covered", "")
            }

        except Exception:
            return {
                "status": "COVERAGE_READ_ERROR",
                "pytest_exit_code": run.returncode,
                "statements": "",
                "covered_lines": "",
                "missing_lines": "",
                "line_coverage_percent": ""
            }


def main():
    if not MANIFEST.exists():
        print(f"ERROR: Manifest not found: {MANIFEST}")
        return

    target_functions = get_target_functions()

    with MANIFEST.open(encoding="utf-8-sig", newline="") as file:
        records = list(csv.DictReader(file))

    print(f"Loaded records: {len(records)}")
    print(f"Source functions found: {len(target_functions)}")

    results = []
    task_mapping = {}

    for index, record in enumerate(records, start=1):
        test_path = TESTS_DIR / record["test_file"]

        if not test_path.exists():
            inferred_path, status, target_name = (
                None, "TEST_FILE_MISSING", None
            )
        else:
            inferred_path, status, target_name = infer_target(
                test_path, target_functions
            )

        if inferred_path is not None:
            task_id = record["task_id"]
            source_name = inferred_path.name

            if task_id in task_mapping:
                if task_mapping[task_id] != source_name:
                    status = "TASK_MAPPING_CONFLICT"
            else:
                task_mapping[task_id] = source_name

        if status == "OK":
            result = run_one_test(record, inferred_path, target_name)
        else:
            result = {
                "status": status,
                "pytest_exit_code": "",
                "statements": "",
                "covered_lines": "",
                "missing_lines": "",
                "line_coverage_percent": ""
            }

        row = dict(record)
        row["source_file"] = (
            inferred_path.name if inferred_path else ""
        )
        row["target_function"] = target_name or ""
        row.update(result)
        results.append(row)

        print(
            f"[{index}/{len(records)}] "
            f"{record['test_file']} | "
            f"{record['task_id']} | "
            f"{row['status']}"
        )

    if results:
        with OUTPUT.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=list(results[0].keys())
            )
            writer.writeheader()
            writer.writerows(results)

    with MAPPING_OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["task_id", "source_file"])
        for task_id, source_file in sorted(task_mapping.items()):
            writer.writerow([task_id, source_file])

    print("\n========== FINAL STATUS ==========")

    counts = {}
    for row in results:
        counts[row["status"]] = counts.get(row["status"], 0) + 1

    for status, count in sorted(counts.items()):
        print(f"{status}: {count}")

    print(f"\nResults saved to: {OUTPUT.name}")
    print(f"Task mapping saved to: {MAPPING_OUTPUT.name}")


if __name__ == "__main__":
    main()
