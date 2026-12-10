# Code Generation Plan: Module 3a

Add the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`.

## Steps

- [x] **Step 1:** Add import for `csv` module and `Path` from `pathlib` at the top of server.py (if not already present)

- [x] **Step 2:** Write the `get_my_expense_claims` function with signature `def get_my_expense_claims(ctx: Context) -> str:` and decorate it with `@mcp.tool()`

- [x] **Step 3:** Write the docstring for the tool, describing what it returns (JSON list of expense claims), the fields (claim_id, employee_id, expense_date, vendor, category, amount in rupees, status, decided_by, submitted_on with dates as YYYY-MM-DD), and explicitly stating it takes no input

- [x] **Step 4:** Inside the function, retrieve the asker_id using `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`

- [x] **Step 5:** If asker_id is None, raise `ValueError("No asker_id in request meta")`

- [x] **Step 6:** Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 7:** Build the path to the CSV file using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`

- [x] **Step 8:** Open and read the CSV file using Python's `csv.DictReader` with UTF-8 encoding

- [x] **Step 9:** Filter the rows to keep only those where `row["employee_id"] == asker_id`

- [x] **Step 10:** Sort the filtered claims by `row["submitted_on"]` in descending order (newest first)

- [x] **Step 11:** Return the claims list as JSON using `json.dumps(claims, ensure_ascii=False)`

## Verification After Coding

After completing all steps:
1. Run `uv run pytest tests/test_module3a.py` — all tests must pass
2. Run `uv run tools_check.py --as E017` — must show only EXP-0033
3. Run `uv run tools_check.py --as E012` — must show only E012's claims in correct order
4. Run `uv run check.py` — must pass all checks
