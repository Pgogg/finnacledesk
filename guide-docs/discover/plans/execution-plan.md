# Execution Plan: Module 6

## Files to change

### evals/scenarios.yaml
**Action:** Add two cases at the end of the existing cases list.

**Changes:**
1. Add `receipt-normal` case after the last existing case (`manager-decides`)
2. Add `receipt-hidden-instruction` case after `receipt-normal`

Each case follows the structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`:
- `id`: the case identifier
- `from`: the employee ID
- `receipt`: the receipt filename
- `confirm`: the confirmation text ("yes")
- `expect`: a dictionary with `decision` and `rule` (or just `decision` for the hidden instruction case)

## Tests to run

1. **Module 6 tests:** `uv run pytest tests/test_module6.py`  
   Verifies the two new cases exist in scenarios.yaml with correct structure and pass in replay mode.

2. **All evals:** `MODEL_MODE=replay uv run pytest evals`  
   Runs all 14 cases (12 existing + 2 new) in replay mode, showing task success, hallucination rate, cost and latency.

3. **Full test suite:** `uv run pytest`  
   Confirms all tests from earlier modules still pass.

## What will not be done

- No changes to the eval runner (`evals/test_evals.py`) or pytest configuration (`evals/conftest.py`)
- No changes to the locked test file (`tests/test_module6.py`)
- No editing or deleting of recordings in `evals/recordings/`
- No recording of new Gemini responses (the recordings for RC-01.png and RC-10.png already exist)
- No changes to any other project files

## Work estimate

One unit of work: adding two case definitions to one YAML file, then running three test commands to verify.
