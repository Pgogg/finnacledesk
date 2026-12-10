# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool to the MCP server that lets employees retrieve their own expense claims through the AI desk. The tool enforces strict privacy: an employee sees only their own claims, never another employee's claims, regardless of how the question is worded.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims belonging to the employee who is asking. Claims are filtered by matching `employee_id` from the CSV to the `asker_id` from the request meta. Claims are sorted by `submitted_on` date, newest first (descending order).

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only claim EXP-0033. `test_claims_come_newest_first` verifies E012's claims are ordered [EXP-0031, EXP-0027] by submission date.

### FR2: Include all claim fields
Each claim in the JSON response includes all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are returned in YYYY-MM-DD format (as stored in CSV). The amount is numeric, representing rupees.

**Test:** `test_each_claim_has_the_described_fields` verifies all eight fields are present and that `expense_date` matches the format "2026-12-07".

### FR3: Accept no inputs
The tool accepts no input parameters beyond the Context object. The function signature is `get_my_expense_claims(ctx: Context)` with no other parameters. This ensures the AI model has no way to specify an employee ID in the tool arguments.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies it has no properties.

### FR4: Read asker from request meta
The tool retrieves who is asking using `getattr(ctx.request_context.meta, "asker_id", None)`. The `asker_id` comes from the desk's trusted system context (passed through `mcp_runtime.py`), never from the AI model's output.

**Test:** Verified implicitly by FR1 tests and explicitly by FR5.

### FR5: Fail when asker is missing
If the request meta contains no `asker_id`, the tool raises a `ValueError` with a message indicating the asker is missing. This prevents accidental calls that would expose all claims.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool returns an error when called without asker meta, and that the error message mentions "asker".

### FR6: Handle unknown employees gracefully
If the `asker_id` does not match any employee in the system, the tool returns an empty list (no claims). This is not an error; it simply means the person has no claims on record.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies that asker E999 receives an empty list.

## Guardrails

### G1: Privacy isolation
**What must never happen:** An employee must never receive another employee's claim data, even if the AI model attempts to request it.

**How code enforces it:** 
1. The tool accepts no input parameters, so the model cannot specify an employee ID.
2. The `asker_id` is read from `ctx.request_context.meta`, which is set by the system (mcp_runtime.py), not by the model's arguments.
3. Claims are filtered server-side: only rows where `employee_id == asker_id` are returned.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies the filter works. The combination of `test_the_tool_takes_no_inputs` and FR1's tests prove the model cannot bypass the filter.

### G2: Error on missing asker prevents data leak
**What must never happen:** The tool must never return all claims or unfiltered claims due to a missing asker.

**How code enforces it:** When `asker_id` is None, the tool raises a ValueError immediately, before reading any CSV data.

**Test:** `test_a_call_with_no_asker_is_refused` verifies this.

### G3: Output channel isolation
**What must never happen:** The MCP server must not break its communication with the desk by writing to standard output.

**How code enforces it:** All logging uses Python's `logging` module configured to write to stderr. No `print()` statements are used. All tool responses go through FastMCP's return mechanism.

**Test:** Verified by all tests passing — if the server printed to stdout, the MCP connection would break and tests would fail with protocol errors.

## Implementation Notes

- **File location:** Read `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to navigate from `finnacle_mcp_server/server.py` to the project root.
- **Tool description:** Written for the AI model, documenting return format, field meanings, date format (YYYY-MM-DD), amount units (rupees), and explicitly stating it takes no input.
- **Library versions:** Use `mcp` 1.30.0 as pinned in `pyproject.toml`.
- **Pattern to follow:** The existing `search_handbook` tool shows FastMCP's `@mcp.tool()` decorator pattern and the `asker_id_from(ctx)` helper function.

## What Will Be Tested

1. `uv run pytest tests/test_module3a.py` — all tests pass
2. `uv run tools_check.py --as E017` — returns only EXP-0033
3. `uv run tools_check.py --as E012` — returns only E012's claims in correct order
4. `uv run check.py` — all checks pass
