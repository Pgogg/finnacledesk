# Requirement Verification Questions: Module 3a

Please answer each question below by writing your choice (A, B, C, D, or Other) on the [Answer]: line.

---

## Question 1: Empty input schema enforcement

The tool must accept no inputs to prevent the AI model from specifying an employee ID. How should we enforce this?

**A.** Create an empty Pydantic model (`class GetMyExpenseClaimsInput(BaseModel): pass`) and use it for validation.

**B.** Accept a Context parameter only (no other parameters), and don't create a Pydantic model at all.

**C.** Create a Pydantic model with no fields and document it, but don't use it in the function signature.

**D.** Use type annotations to ensure the function signature only accepts `ctx: Context`.

**Recommended: B** — This matches the FastMCP pattern and makes it impossible for the model to pass arguments. The existing `search_handbook` tool uses an annotated string parameter; our tool should use only Context to enforce zero inputs.

[Answer]: **B.** Accept a Context parameter only (no other parameters), and don't create a Pydantic model at all.

---

## Question 2: Error message when asker_id is missing

If `asker_id` is not found in the request meta, what should the tool do?

**A.** Raise `ValueError("No asker_id in request meta")`

**B.** Raise `RuntimeError("Missing asker_id: cannot retrieve claims without knowing who is asking")`

**C.** Return an empty list (no claims)

**D.** Log the error and return an empty list silently

**Recommended: B** — A descriptive RuntimeError makes it clear this is a system configuration problem, not invalid user input. The message explains why we need the asker_id.

[Answer]:**A.** Raise `ValueError("No asker_id in request meta")

---

## Question 3: Handling unknown employee IDs

If an employee ID is provided but doesn't exist in employees.csv, what should happen?

**A.** Raise an error: "Unknown employee ID"

**B.** Return an empty list (no claims found)

**C.** Log a warning and return an empty list

**D.** Return an error message in the JSON response

**Recommended: B** — The test expects an empty list for unknown employees (test_an_unknown_employee_gets_no_claims). This is correct behavior: someone not in the system simply has no claims.

[Answer]:**B.** Return an empty list (no claims found)

---

## Question 4: Date format in returned claims

The expense_date and submitted_on fields are dates. How should they be formatted in the JSON response?

**A.** Return as-is from the CSV (already YYYY-MM-DD format)

**B.** Convert to ISO 8601 with time (YYYY-MM-DDTHH:MM:SSZ)

**C.** Convert to Unix timestamp

**D.** Parse and reformat to ensure consistent YYYY-MM-DD

**Recommended: A** — The CSV already has dates in YYYY-MM-DD format, and the test expects exactly "2026-12-07". No conversion needed.

[Answer]:**A.** Return as-is from the CSV (already YYYY-MM-DD format)

---

## Question 5: Sorting order

Claims should be returned "newest first". Which field determines the order?

**A.** Sort by expense_date descending

**B.** Sort by submitted_on descending

**C.** Sort by claim_id descending (assuming higher IDs are newer)

**D.** Sort by submitted_on descending, then by expense_date descending as a tiebreaker

**Recommended: B** — "Newest" for claims typically means when they were submitted, not when the expense occurred. Test expects E012's claims as [EXP-0031, EXP-0027], and EXP-0031 has submitted_on 2026-12-02 while EXP-0027 has 2026-11-21.

[Answer]:**B.** Sort by submitted_on descending

---

## Question 6: CSV file location

Where should the tool read the CSV files from?

**A.** Use absolute path based on `__file__` to locate `data/expense_claims.csv` and `data/employees.csv`

**B.** Read from `./data/expense_claims.csv` relative to the current working directory

**C.** Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to go up from the server.py location

**D.** Load the path from an environment variable

**Recommended: C** — The server runs in its own process from the project root (see mcp_runtime.py's cwd setting), so we need to navigate from finnacle_mcp_server/server.py up one level to the project root, then into data/.

[Answer]:**C.** Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to go up from the server.py location

---

## Assumptions

1. **CSV structure is stable**: The CSV files have the exact columns shown in the data files, and we don't need to handle missing columns or malformed rows beyond basic error handling.

2. **All fields are included**: Each claim row has all 9 fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on), though decided_by may be empty for pending claims.

3. **Amount is stored as a number**: The amount field in CSV is numeric (no currency symbols), and we return it as-is.

4. **No authentication beyond asker_id**: The system relies entirely on the desk providing the correct asker_id in the request meta. The tool doesn't validate that the asker_id exists in employees.csv before filtering claims.

5. **Standard error for logging**: Following the existing pattern in the server, we'll use Python's logging module configured to write to stderr.

6. **UTF-8 encoding**: CSV files are UTF-8 encoded (standard for modern data files with international names).

---

Please fill in your answers above, and I'll proceed to write the requirements document.
