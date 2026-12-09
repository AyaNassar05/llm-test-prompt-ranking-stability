# Record 51 extraction sensitivity

The original packaged `test_051.py` contains explanatory prose after its closing Markdown fence. That trailing line makes the packaged file syntactically invalid. The first-code-block working copy parses and targets `any_int.py` for HumanEval/92.

## Rerun

The first fenced code block was copied into this isolated working directory, `any_int.py` was copied from the archived benchmark snapshot, and `any_module.py` was added as the same compatibility alias used by the coverage harness. The run used Python 3.12.16, pytest 9.2.0, and coverage.py 7.18.0 in the local supplementary environment. The original Colab coverage version was 7.17.5, so this remains a sensitivity check rather than a replacement primary run.

Result: pytest reported **2 passed, 2 failed**. The two failing tests expected `TypeError` for non-integer values; the HumanEval/92 implementation returns `False` for those inputs. Coverage reported 3/3 executable statements reached (100% statement coverage), including the function-definition statement. Body-only coverage is therefore 2/2 (100%).

## Consequence for the paper

The extraction sensitivity moves record 51 from a syntax-error outcome to a test-failure outcome and adds a usable coverage observation. It does not add an all-tests-pass file. The primary 360-record results remain unchanged; report this as an extraction sensitivity and do not count record 51 as passing.
