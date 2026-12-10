# Requirement Verification Questions: Module 4

## Question 1: Date comparison for the 30-day deadline (FIN-003)
When comparing the expense date against today to check if it's at most 30 days old, should I calculate the age as `(today - expense_date).days` and check if it's <= 30?

A. Yes, use `(today - expense_date).days <= 30`
B. Use a different calculation method (please describe)
C. Convert both dates to strings and compare
D. Other (please describe)

**Recommended:** A
**Why:** This directly calculates calendar days between dates using Python's date arithmetic, which matches the rule card's "calendar_days" unit.

[Answer]:A. Yes, use `(today - expense_date).days <= 30` 

---

## Question 2: Vendor normalization for duplicate detection (FIN-008)
To compare vendors ignoring capitals and extra spaces, should I normalize by converting to uppercase and replacing multiple spaces with single spaces?

A. Convert to uppercase and replace multiple spaces with single space: `" ".join(vendor.upper().split())`
B. Convert to lowercase and strip/replace spaces
C. Use case-insensitive string comparison without normalizing spaces
D. Other (please describe)

**Recommended:** A
**Why:** The docstring example shows "Cafe  Aroma" matching "CAFE AROMA". Using `.split()` and `.join()` handles all whitespace types and amounts, while uppercase is a standard normalization.

[Answer]: A. Convert to uppercase and replace multiple spaces with single space: `" ".join(vendor.upper().split())`

---

## Question 3: Order of rule checks when multiple rules fail
If a claim fails multiple rules (for example, both over the meal limit AND past the deadline), which rule should appear in `decided_by`?

A. The first rule that fails in the order: FIN-001, then FIN-003, then FIN-008
B. The most severe failure (duplicates > deadline > over limit)
C. The docstring specifies: duplicates (FIN-008) first, then deadline (FIN-003), then anything else goes to manager_review
D. Other (please describe)

**Recommended:** C
**Why:** The docstring states: "refused with decided_by 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline". This establishes a clear priority: check duplicate first, then deadline. The test `test_a_duplicate_wins_over_the_deadline` confirms this.

[Answer]: C. The docstring specifies: duplicates (FIN-008) first, then deadline (FIN-003), then anything else goes to manager_review

---

## Question 4: When a claim is at exactly the meal limit
The test shows that exactly at the limit (₹2500 for grade 3) passes. Should the check be `amount <= meal_limit` rather than `amount < meal_limit`?

A. Yes, use `<=` (at or under the limit passes)
B. Use `<` (only under the limit passes)
C. Other (please describe)

**Recommended:** A
**Why:** The docstring says "amount at or under the limit for the employee's grade passes", and test_exactly_at_the_meal_limit confirms ₹2500 passes for grade 3.

[Answer]: A. Yes, use `<=` (at or under the limit passes)

---

## Question 5: What to include in the "checked" field for each check
Each check dictionary needs a "checked" field showing what was compared. What level of detail should this contain?

A. Brief description like "₹2600 against limit ₹2500 for grade 3"
B. Just the values: "2600, 2500"
C. The comparison expression: "2600 <= 2500"
D. Other (please describe)

**Recommended:** A
**Why:** The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` exists and is truthy. A human-readable description with context (amounts with currency, dates, vendor names) makes the audit trail clear for finance staff reviewing decisions.

[Answer]: 
A. Brief description like "₹2600 against limit ₹2500 for grade 3"

---

## Question 6: Handling edge cases for grade lookup
When the employee's grade is not in the meal_limit dictionary (empty string or unknown grade like "4"), should this go to manager_review?

A. Yes, any grade not found in the meal_limit dictionary goes to "manager_review" with decided_by ""
B. Refuse the claim
C. Use a default limit
D. Other (please describe)

**Recommended:** A
**Why:** The docstring states "anything not clearly fine goes to a person, never to approval" and test_no_known_limit_for_the_grade confirms that grade="" leads to manager_review.

[Answer]: A. Yes, any grade not found in the meal_limit dictionary goes to "manager_review" with decided_by ""

---

## Assumptions

Based on the code I've read and the tests, I'm making these assumptions:

1. **Date format:** The expense_date in the claim dict arrives as a string in "YYYY-MM-DD" format and needs to be parsed to a date object for comparison.

2. **Earlier claims format:** Each item in earlier_claims has at minimum "vendor" and "expense_date" fields. The vendor is a string and expense_date is a string in "YYYY-MM-DD" format.

3. **Check order in result:** The checks list should contain the three checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate), based on the test assertion `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`.

4. **Result structure:** The function must return a dictionary with exactly these keys: "decision", "decided_by", and "checks", where checks is a list of dictionaries each containing "rule_id", "name", "checked", and "passed".

5. **Rules dict structure:** The rules parameter has this exact shape: `{"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}` with meal_limit being a dict keyed by grade string, and max_age_days being an integer.

Please confirm these assumptions are correct, or let me know what needs to change.
