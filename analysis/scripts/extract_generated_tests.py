import ast
import csv
import json
import re
import sys
import zipfile
from pathlib import Path


def normalize(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def extract_code(raw):
    raw = raw or ""
    opening = re.search(r"```[^\r\n]*(?:\r?\n|$)", raw)
    if not opening:
        return raw.strip(), "raw"
    body = raw[opening.end():]
    closing = body.find("```")
    if closing >= 0:
        return body[:closing].strip(), "closed_fence"
    return body.strip(), "unclosed_fence"


def load_jsonl(data):
    return [json.loads(line) for line in data.decode("utf-8-sig").splitlines() if line.strip()]


def main(checkpoint_path, manifest_path, package_path, output_dir):
    checkpoint_path = Path(checkpoint_path)
    manifest_path = Path(manifest_path)
    package_path = Path(package_path)
    output_dir = Path(output_dir)
    tests_dir = output_dir / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)

    with manifest_path.open(encoding="utf-8-sig", newline="") as stream:
        manifest = list(csv.DictReader(stream))
    records = load_jsonl(checkpoint_path.read_bytes())
    with zipfile.ZipFile(package_path) as packaged:
        archived_files = {Path(name).name: normalize(packaged.read(name).decode("utf-8-sig"))
                          for name in packaged.namelist() if name.endswith(".py")}

    manifest_by_key = {
        (row["task_id"], row["model"], row["strategy"], int(row["repetition"])): row
        for row in manifest
    }
    if len(records) != 360 or len(manifest) != 360:
        raise ValueError(f"Expected 360 records in both files; got {len(records)} and {len(manifest)}")

    audit = []
    for record in records:
        key = (record["task_id"], record["model_name"], record["strategy"], int(record["repetition"]))
        row = manifest_by_key.get(key)
        if row is None:
            raise ValueError(f"No manifest row for {key}")
        filename = row["test_file"]
        code, mode = extract_code(record.get("generated_output", ""))
        (tests_dir / filename).write_text(code + "\n", encoding="utf-8")
        archived = archived_files.get(filename)
        matches = archived is not None and normalize(code) == archived
        try:
            ast.parse(code, filename=filename)
            syntax_valid = True
            error_line = ""
            error_message = ""
        except SyntaxError as exc:
            syntax_valid = False
            error_line = exc.lineno or ""
            error_message = exc.msg
        audit.append({
            "record_id": row["record_id"],
            "task_id": record["task_id"],
            "model": record["model_name"],
            "strategy": record["strategy"],
            "repetition": record["repetition"],
            "test_file": filename,
            "extraction_mode": mode,
            "reached_token_limit": record.get("reached_token_limit", False),
            "matches_archived_test_file": matches,
            "syntax_valid_after_extraction": syntax_valid,
            "syntax_error_line": error_line,
            "syntax_error_message": error_message,
        })

    audit_path = output_dir / "reextraction_audit.csv"
    with audit_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(audit[0].keys()))
        writer.writeheader()
        writer.writerows(audit)

    mode_counts = {}
    for item in audit:
        mode_counts[item["extraction_mode"]] = mode_counts.get(item["extraction_mode"], 0) + 1
    mismatches = [item for item in audit if not item["matches_archived_test_file"]]
    syntax_valid_count = sum(item["syntax_valid_after_extraction"] for item in audit)
    syntax_errors = [item for item in audit if not item["syntax_valid_after_extraction"]]
    print(f"records={len(audit)}")
    print(f"extraction_modes={mode_counts}")
    print(f"matches_archived={len(audit)-len(mismatches)}/360")
    print("mismatch_records=" + ",".join(item["record_id"] for item in mismatches))
    print(f"syntax_valid_after_extraction={syntax_valid_count}/360")
    print("syntax_errors=" + ",".join(f"{item['record_id']}:{item['syntax_error_line']}" for item in syntax_errors))
    print(f"audit_csv={audit_path}")
    print(f"test_directory={tests_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(
            "Usage: extract_generated_tests.py CHECKPOINT_JSONL MANIFEST_CSV "
            "TEST_PACKAGE_ZIP OUTPUT_DIR"
        )
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
