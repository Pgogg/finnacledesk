# Execution Plan — Module 5

## Files to Change
1. **links.py** — Fill in the four functions: `sign()`, `make_token()`, `check_token()`, `record_decision()`
2. **(Optional)** A new test file if additional tests are needed beyond the locked tests

## Files That Will Not Change
- `approvals.py` (given, calls our functions)
- `approval_pages.py` (given, manager's web pages)
- `tests/test_module5.py` (locked test file)
- All other project files

## Implementation Order

### 1. `sign()` function
Create the HMAC-SHA256 signature using Python's `hmac` and `hashlib` modules. Encode the payload as UTF-8, compute the HMAC, return as lowercase hex.

### 2. `make_token()` function
Join the first three parts with dots, call `sign()` on that string, append the signature as the fourth part.

### 3. `check_token()` function
Parse the token by splitting on dots. Validate each part's structure (claim ID pattern, decision value, expiry digits, signature hex). Recompute the signature and compare with `hmac.compare_digest()`. Check if expired. Return the appropriate tuple.

### 4. `record_decision()` function
Execute one UPDATE statement with a WHERE clause that includes `status = 'manager_review'`. Check the row count. Return True if 1, False if 0. Do not commit.

## Tests to Run
1. `uv run pytest tests/test_module5.py` — the locked tests for this module
2. `uv run pytest` — all tests including earlier modules
3. `uv run approvals.py list` — shows waiting claims with links
4. `uv run approvals.py decide "<link>"` — records first decision, refuses second
5. `uv run check.py` — code quality checks

## What We Will Not Do
- Change any given files (approvals.py, approval_pages.py)
- Modify the locked test file (tests/test_module5.py)
- Add logging or print statements to the functions
- Modify the token format or signature algorithm
- Add error handling beyond what the tests require (the functions follow a contract)
