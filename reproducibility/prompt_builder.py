# prompt_builder.py
# Builds the benchmark target files and the 90 prompts (30 tasks x 3 strategies).
# This is the same code as cell 3 of the Colab notebook. The lines below are the
# values that cell 2 defines in the notebook, so this file also runs on its own.
import json, re
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
BASE_SEED = 42
STRATEGIES = ["zero_shot", "few_shot", "chain_of_thought"]

import ast, random

BENCH_DIR   = PROJECT_DIR / "data" / "benchmark"
TARGETS_DIR = BENCH_DIR / "targets"
PROMPTS_DIR = PROJECT_DIR / "data" / "raw"
for d in (TARGETS_DIR, PROMPTS_DIR):
    d.mkdir(parents=True, exist_ok=True)
RAW_FILE     = BENCH_DIR / "humanevalplus_raw.jsonl"
PROMPTS_FILE = PROMPTS_DIR / "generated_prompts.jsonl"

COMMON = """You are an expert Python software tester.

Generate pytest unit tests for the target Python function.

Rules:
1. Use pytest and import the function from the target module.
2. Write 3 to 5 test functions covering normal, boundary, and edge cases.
3. Test only the documented input domain. Do not test unsupported types and do not invent exceptions.
4. Derive expected outputs from the function's documented behavior.
5. Do not modify the target code and do not use any reference tests.
6. Make tests deterministic and independent. Do not use mocks.
7. Use pytest.approx for floating-point results, but not for integers or booleans.
8. Do not duplicate test cases. Keep the test file concise and complete.

Target module name: MODULE_NAME
Function to test: ENTRY_POINT

Target source code:
TARGET_CODE

Return only a complete Python pytest file. No explanations and no Markdown fences."""

FEW_SHOT_EXTRA = """

Example (structure only, do not copy its test cases):

Example target module: example_target
Example target source code:
def is_positive(number):
    return number > 0

Example pytest file:
from example_target import is_positive

def test_positive_number():
    assert is_positive(5) is True

def test_negative_number():
    assert is_positive(-3) is False

def test_zero():
    assert is_positive(0) is False

For the actual task, import the function from MODULE_NAME. Never import example_target."""

COT_EXTRA = """

Before writing the tests, think about the target function: its expected behavior and input types,
normal cases, boundary values, and edge cases. Use this thinking to design the tests.
Do not include your thinking in the response. Return only the pytest code."""

TEMPLATES = {"zero_shot": COMMON,
             "few_shot": COMMON + FEW_SHOT_EXTRA,
             "chain_of_thought": COMMON + COT_EXTRA}


def build_prompts():
    # 1) HumanEval+ (download once)
    if not RAW_FILE.exists():
        from datasets import load_dataset
        ds = load_dataset("evalplus/humanevalplus", split="test")
        with open(RAW_FILE, "w", encoding="utf-8") as f:
            for item in ds:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
    with open(RAW_FILE, encoding="utf-8") as f:
        tasks = [json.loads(l) for l in f if l.strip()]

    # 2) structural complexity of every task
    inventory = []
    for t in tasks:
        score = 0
        try:
            for node in ast.walk(ast.parse(t["prompt"] + t["canonical_solution"])):
                if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.BoolOp, ast.Compare)):
                    score += 1
        except SyntaxError:
            score = 0
        inventory.append({"task_id": t["task_id"], "complexity_score": score})

    # 3) 10 tasks from each complexity third (seed 42)
    rng = random.Random(BASE_SEED)
    ordered = sorted(inventory, key=lambda x: (x["complexity_score"], x["task_id"]))
    n = len(ordered)
    groups = [ordered[:n // 3], ordered[n // 3: 2 * n // 3], ordered[2 * n // 3:]]
    selected = [x for g in groups for x in rng.sample(g, 10)]
    selected.sort(key=lambda x: int(x["task_id"].split("/")[-1]))
    by_id = {t["task_id"]: t for t in tasks}

    # 4) target files + prompts
    records = []
    for s in selected:
        t = by_id[s["task_id"]]
        source = t["prompt"].rstrip() + "\n" + t["canonical_solution"].strip("\n") + "\n"
        compile(source, t["task_id"], "exec")
        module = re.sub(r"[^a-zA-Z0-9_]", "_", t["entry_point"])
        (TARGETS_DIR / f"{module}.py").write_text(source, encoding="utf-8")
        for strategy in STRATEGIES:
            text = (TEMPLATES[strategy].replace("MODULE_NAME", module)
                                       .replace("ENTRY_POINT", t["entry_point"])
                                       .replace("TARGET_CODE", source))
            records.append({"task_id": t["task_id"], "entry_point": t["entry_point"],
                            "strategy": strategy, "module_name": module, "prompt": text})
    with open(PROMPTS_FILE, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("Built", len(records), "prompts for", len(selected), "tasks")


if PROMPTS_FILE.exists():
    print("Prompts already built in this project folder - reusing them.")
else:
    build_prompts()

with open(PROMPTS_FILE, encoding="utf-8") as f:
    prompts = [json.loads(l) for l in f if l.strip()]
assert len(prompts) == 90, f"Expected 90 prompts, found {len(prompts)}"
assert {p["strategy"] for p in prompts} == set(STRATEGIES)
assert len({(p["task_id"], p["strategy"]) for p in prompts}) == 90
print("Prompts ready:", len(prompts), "| tasks:", len({p['task_id'] for p in prompts}))
