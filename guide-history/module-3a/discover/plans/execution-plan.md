# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only file that changes in this module.

**What will be added:**
- A new function `get_my_expense_claims(ctx: Context) -> str` decorated with `@mcp.tool()`
- Logic to read the asker from `ctx.request_context.meta.asker_id`
- CSV reading code to load `data/expense_claims.csv`
- Filtering logic to match `employee_id` to the asker
- Sorting by `submitted_on` descending (newest first)
- JSON serialization of the claims list

## Tests to Run

All tests are already written in `tests/test_module3a.py` (locked, we don't change them):

1. **`test_the_tool_exists`** — Verifies the MCP server lists `get_my_expense_claims`
2. **`test_an_employee_sees_only_their_own_claims`** — E017 gets only EXP-0033
3. **`test_claims_come_newest_first`** — E012 gets [EXP-0031, EXP-0027] in that order
4. **`test_each_claim_has_the_described_fields`** — All 8 fields present, dates formatted correctly
5. **`test_the_tool_takes_no_inputs`** — Input schema has no properties
6. **`test_a_call_with_no_asker_is_refused`** — Raises error when meta has no asker_id
7. **`test_an_unknown_employee_gets_no_claims`** — E999 gets empty list

Additionally run:
- `uv run tools_check.py --as E017` — Manual verification of E017's claims
- `uv run tools_check.py --as E012` — Manual verification of E012's claims
- `uv run check.py` — Code quality and style checks

## What We Will Not Do

- **No changes to `mcp_runtime.py`** — It already passes `asker_id` in the request meta correctly.
- **No changes to test files** — `tests/test_module3a.py` is locked.
- **No changes to CSV data files** — Use the existing `data/expense_claims.csv` and `data/employees.csv` as-is.
- **No changes to `pyproject.toml`** — The `mcp` 1.30.0 version is already pinned.
- **No authentication or authorization beyond asker_id** — The system trusts that `mcp_runtime.py` provides the correct asker.
- **No validation of employee existence** — Unknown employee IDs simply return empty lists.
- **No caching or performance optimization** — Read the CSV on every call. This is fine for a small dataset on localhost.
- **No new tools in this module** — Part 3b (later) will build the agent that decides when to call this tool.

## Order of Work

1. Write the tool function in `server.py`
2. Run all tests to verify correctness
3. Run manual checks with `tools_check.py`
4. Run `check.py` for code quality

This is one small unit of work: adding a single tool function to an existing file.
