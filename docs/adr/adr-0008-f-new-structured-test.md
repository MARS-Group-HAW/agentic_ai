# ADR 0008: F-NEW Structured Test Task for R-02 Experiment

- **Status:** Evaluated (provisional)
- **Date:** 2026-11-30
- **Branch / Tag:** `feature/t8-f-new-structured-test`, tag `F-NEW` on `9f0e36b9bbcd6227d97492fc1798d705ad90d047`
- **Baselines:** `F-BASE` (`9a6e0ca`), `Q-BASE` (`3ef8387`), baseline run `01b79f0c`

## Context

In Session 7, baseline run `01b79f0c` delivered `calculation_note` (`Net amounts; shipping shown separately.`) in `quotation/export.py` and passed all 153 existing product tests, but failed acceptance check `R02-7` because no product test covering `calculation_note` was created (`backend_api_engineer` only wrote to `target_file` under `quotation/`).

## Decision (`F-NEW`)

Add an optional `allowed_test_paths` list to `ProjectConfig` (configured as `["tests/"]` in `projects/quotation-02-r02-fnew.json`) and allow `backend_api_engineer` to write at most one new `test_*.py` file under `allowed_test_paths` via `product_test_file()` and `write_new_test_file()`:
- Reject paths outside `allowed_test_paths` or escaping the product checkout.
- Reject non-`test_*.py` filenames or empty test code.
- Refuse to overwrite existing test files (`FileExistsError`).
- Validate generated test code with `_validate_ast_safety` before writing and run `pytest` via existing QA steps.

## Alternatives Considered

- **Modifying existing product test files directly:** Rejected due to risk of unintended edits to existing regression/reference tests.
- **Fixing the Round-0 `import json` issue:** Out of scope for R-02; `import json` did not occur in this task.

## Outcome, Limitations & Decision

Executed on a fresh isolated `Q-BASE` (`3ef8387`) worktree (`..\hp-r02-fnew-run1`, run `2462738c-c221-4ede-a0c6-ac785233e664`, `ollama qwen3:4b`, `po_cache` disabled):
- Existing product tests passed (`153 passed, 0 failed`), and `R02-1..R02-6`, `R02-8` passed, but `R02-7` still failed (`61 passed, 1 failed` in acceptance checks).
- The run required `1` correction round (`3` agent calls, `91.1 s` agent time, `4.0368` agent credits vs. `0` correction rounds, `2` calls, `177.4 s` total in `01b79f0c` run1, `3.85` credits). Even after `changes_requested` feedback, `qwen3:4b` did not emit `test_filename` / `test_code` to create a new file under `tests/`, and the module docstring in `quotation/export.py` was removed again.

**Sample limit:** Based on a single paired run (`n = 1`), this result is a preliminary observation rather than proof of general model behavior.

**Follow-up choice:** Keep the `allowed_test_paths` guardrails and unit tests (`tests/factory/test_f_new_test_task.py`) as a safe foundation, and consider `adapt` (stronger prompt/schema guidance or deterministic post-check) only if a second run shows the same omission.