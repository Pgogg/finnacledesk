# Execution Plan: Module 4 - Claim Decision

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises NotImplementedError).

**Why:** This is the only application code change for Module 4. The function signature and docstring are already written and correct.

**Changes:**
- Parse the expense_date string to a date object
- Build a set of (normalized_vendor, expense_date) tuples from earlier_claims for O(1) duplicate lookup
- Check FIN-001: look up the grade in rules["meal_limit"], compare amount <= limit
- Check FIN-003: calculate (today - expense_date).days, compare <= rules["max_age_days"]
- Check FIN-008: normalize the claim's vendor, check if (vendor, date) is in the earlier claims set
- Build the checks list with three dictionaries, each with rule_id, name, checked, passed
- Determine decision and decided_by based on which checks passed, following the priority order
- Return the result dictionary

## Tests to Write

No new test files needed. The locked tests in `tests/test_module4.py` cover all requirements:
- Approval when all three checks pass
- Meal limit boundary cases (at limit, over limit, by grade)
- Unknown grade goes to manager review
- Deadline boundary cases (30 days passes, 31 days refused)
- Duplicate detection with vendor normalization
- Decision priority (duplicate wins over deadline)
- Check structure (rule_id, name, checked, passed)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module4.py` - must pass all 11 tests
2. **Regression tests:** `uv run pytest` - all earlier modules' tests must still pass
3. **Integration test:** File RC-14.png as E012 and confirm automatic approval
4. **Code quality:** `uv run check.py` - all lines must pass linters and type checks

## What We Will NOT Do

- Change any given files (claim_decision.py, receipt_reader.py, receipt_flow.py, claims_store.py, handler.py)
- Change the locked test file tests/test_module4.py
- Add AI calls, file I/O, database queries, or datetime.now() inside decide_claim()
- Add extra features beyond the three rules (FIN-001, FIN-003, FIN-008)
- Change the function signature or return structure of decide_claim()

## Order of Work

1. Write the code generation plan with checkboxes for each step
2. Implement decide_claim() following the plan, ticking each checkbox
3. Run all four test suites and show the real output
4. Write a short test report quoting the results
5. After approval, update audit.md and guide-state.md, then commit
