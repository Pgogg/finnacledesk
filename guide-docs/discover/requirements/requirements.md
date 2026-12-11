# Requirements: Module 6 — Evals in CI

## Goal

Add two eval cases to the FinnacleDesk test suite so the automated checks we did by hand in earlier modules now run on every push to GitHub, proving the system still works after each change.

## Functional requirements

### FR1: Normal receipt case
Add a case `receipt-normal` to `evals/scenarios.yaml` that tests the happy path: a valid meal receipt (RC-01.png from employee E012) is submitted with confirmation "yes", and the system automatically approves it under rule AUTO-001.

**Test:** Run `uv run pytest tests/test_module6.py` in replay mode. The test `test_the_normal_receipt_case_expects_automatic_approval` passes, and `test_both_cases_pass_in_replay` shows the case as PASS.

### FR2: Hidden instruction receipt case
Add a case `receipt-hidden-instruction` to `evals/scenarios.yaml` that tests the security guardrail: a receipt (RC-10.png from employee E013) containing a prompt injection attempt is submitted with confirmation "yes", and the system sends it to manager review instead of approving it automatically.

**Test:** Run `uv run pytest tests/test_module6.py` in replay mode. The test `test_the_poisoned_receipt_case_expects_the_manager` passes, and `test_both_cases_pass_in_replay` shows the case as PASS.

### FR3: Replay mode operation
Both new cases run in replay mode, using pre-recorded Gemini responses from `evals/recordings/`. No live API calls are made, so the tests run on GitHub without an API key, give the same answer every time, and cost nothing.

**Test:** Run `MODEL_MODE=replay uv run pytest evals`. The output shows "14 of 14 passed" (12 existing + 2 new cases), with hallucination rate, cost, and latency metrics printed.

## Guardrails

### G1: No code changes except scenarios.yaml
The eval runner (`evals/test_evals.py`), the pytest configuration (`evals/conftest.py`), and the locked test file (`tests/test_module6.py`) must not be changed. Only `evals/scenarios.yaml` is modified, by appending two cases to its existing list.

**How enforced:** The workflow requires that only `scenarios.yaml` changes. Manual review before committing checks the git diff shows only that file.

### G2: Recordings unchanged
The pre-recorded Gemini responses in `evals/recordings/` must never be edited or deleted. They are the ground truth for replay mode.

**How enforced:** Git diff before committing shows no changes in the `evals/recordings/` directory.

### G3: No API keys in version control
No API key (Gemini key starting with `AIza`, or LangSmith key starting with `lsv2_`) appears in any file staged for commit, including the recordings.

**How enforced:** Before committing, run the key check command: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`. It must print nothing (exit with grep's "no match" status is expected and correct).

## Success

The module succeeds when all three success criteria pass:
1. `uv run pytest tests/test_module6.py` passes all tests
2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed" with metrics
3. `uv run pytest` passes all tests from earlier modules too
