# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Parse the expense_date string to a date object using `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`

- [x] **Step 2:** Build the duplicate detection set by iterating through earlier_claims, normalizing each vendor with `" ".join(vendor.upper().split())`, parsing each expense_date, and adding (normalized_vendor, date) tuples to a set

- [x] **Step 3:** Normalize the current claim's vendor the same way for comparison

- [x] **Step 4:** Check FIN-001 (meal limit): Look up claim["grade"] in rules["meal_limit"] using .get() to handle missing grades. If found, check if claim["amount"] <= limit. Build the check dict with rule_id="FIN-001", name="Meal limit for grade", checked showing the amount vs limit, and passed boolean

- [x] **Step 5:** Check FIN-003 (deadline): Calculate age = (today - expense_date).days. Compare age <= rules["max_age_days"]. Build the check dict with rule_id="FIN-003", name="Expense age within deadline", checked showing the date and age, and passed boolean

- [x] **Step 6:** Check FIN-008 (duplicate): Look up (normalized_vendor, expense_date) in the earlier claims set. Build the check dict with rule_id="FIN-008", name="Not a duplicate", checked showing vendor and date, and passed boolean

- [x] **Step 7:** Build the checks list with the three check dicts in order: [FIN-001, FIN-003, FIN-008]

- [x] **Step 8:** Determine decision and decided_by following priority: if FIN-008 failed, return ("refused", "FIN-008"); else if FIN-003 failed, return ("refused", "FIN-003"); else if all three passed, return ("approved", "AUTO-001"); else return ("manager_review", "")

- [x] **Step 9:** Return the result dictionary with keys "decision", "decided_by", and "checks"

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 11:** Run `uv run pytest` and verify all earlier modules' tests still pass

- [x] **Step 12:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify it shows "Approved automatically (AUTO-001)"

- [x] **Step 13:** Run `uv run check.py` and verify all lines pass
