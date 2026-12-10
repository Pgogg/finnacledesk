# Requirements: Module 4 - Claim Decision in Pure Python

## Goal

Implement `decide_claim()` in `claim_rules.py` to enforce three financial rules (FIN-001, FIN-003, FIN-008) in pure Python. This function decides whether a confirmed expense claim is approved, refused, or sent to manager review. It must be pure (no AI, no files, no database, no clock) so it's easy to test and impossible to fool with manipulated receipt text.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limit comes from `rules["meal_limit"]`, a dictionary keyed by grade string ("1", "2", "3"). A claim at exactly the limit passes. If the grade is not in the dictionary (empty string or unknown grade), the claim goes to manager review because we don't know what limit applies.

**Test:** `amount <= rules["meal_limit"][grade]` for grade "3" with ₹2500 passes; ₹2501 goes to manager review. Grade "2" with ₹1800 passes. Empty grade goes to manager review.

### FR2: Check the 30-day deadline (FIN-003)
The expense must be at most 30 days old. Parse `claim["expense_date"]` from "YYYY-MM-DD" string to a date, then calculate `(today - expense_date).days`. If the result is <= `rules["max_age_days"]` (30), the check passes. 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** An expense from 2026-11-09 checked on 2026-12-09 (30 days) passes. An expense from 2026-11-08 (31 days) is refused by FIN-003.

### FR3: Detect duplicate claims (FIN-008)
Refuse if an earlier claim has the same vendor and expense date. Normalize vendor names by converting to uppercase and replacing all whitespace with single spaces: `" ".join(vendor.upper().split())`. Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims` once at the start, so each duplicate check is a single set lookup. If the current claim's (vendor, date) pair is in the set, refuse with decided_by "FIN-008".

**Test:** A claim for "Cafe  Aroma " on 2026-12-07 is refused if earlier_claims contains "CAFE AROMA" on 2026-12-07. The same vendor on a different date is not a duplicate.

### FR4: Decision priority and result structure
Check all three rules and collect the results in a list. The decision priority is:
1. If FIN-008 fails (duplicate), refuse with decided_by "FIN-008"
2. Else if FIN-003 fails (past deadline), refuse with decided_by "FIN-003"
3. Else if all three checks pass, approve with decided_by "AUTO-001"
4. Otherwise (for example FIN-001 fails or grade has no known limit), manager_review with decided_by ""

Return `{"decision": str, "decided_by": str, "checks": list}` where checks is a list of three dictionaries in order [FIN-001, FIN-003, FIN-008], each with:
- `rule_id`: the rule identifier
- `name`: a short human-readable rule name
- `checked`: what was compared, with enough detail for a finance reviewer (amounts with currency, dates, vendor names)
- `passed`: boolean

**Test:** A claim that passes all three rules returns decision "approved" with decided_by "AUTO-001" and all checks passed=True. A duplicate claim refused by FIN-008 also past the deadline still shows decided_by "FIN-008" (duplicate wins).

## Guardrails

### G1: Pure function - no side effects
`decide_claim()` must not call an AI model, read files, query a database, or check the system clock. Everything it needs arrives as arguments. This makes the function deterministic (same inputs always give the same output), easy to test without setup, and impossible to manipulate with text on a receipt.

**How enforced:** The function signature accepts four arguments (claim dict, rules dict, earlier_claims list, today date). All data needed for the decision comes from these parameters. No imports of LangChain, file I/O libraries, or datetime.now().

### G2: Conservative approval - when in doubt, escalate
Anything not clearly fine goes to "manager_review", never to "approved". Examples: amount over the limit, grade not in the meal_limit dictionary, any unexpected data shape. The only path to "approved" is all three checks passing with known limits.

**How enforced:** The decision logic checks for the grade key in rules["meal_limit"] using `.get()` or a conditional. If the grade is not found, set the FIN-001 check to passed=False and decision to "manager_review". Only when FIN-001 passes, FIN-003 passes, and FIN-008 passes does the decision become "approved".

### G3: Accurate audit trail
Each check's "checked" field must show what was actually compared, with enough context that a finance reviewer reading the audit can understand the decision. Use human-readable descriptions with currency symbols, dates, and vendor names.

**How enforced:** Build the "checked" string for each rule with formatted values: `f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"` for FIN-001, `f"expense date {expense_date} is {age} days old, limit {max_age_days} days"` for FIN-003, `f"vendor '{vendor}' on {expense_date}"` for FIN-008.

### G4: Refuse duplicates before all other refusals
If a claim fails both FIN-008 (duplicate) and FIN-003 (past deadline), or any other combination, the duplicate refusal takes priority. This prevents an employee from resubmitting a stale duplicate claim that was already filed.

**How enforced:** After collecting all check results, the decision logic tests `if not duplicate_passed: return "refused", "FIN-008"` before testing `if not deadline_passed: return "refused", "FIN-003"`.

## How Each Requirement Will Be Tested

**FR1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager` check the amount against the grade limit and confirm that over-limit or unknown-grade claims go to manager review.

**FR2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003` check date arithmetic and confirm that 30 days passes and 31 days is refused with decided_by "FIN-003".

**FR3 (duplicates):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate` check vendor normalization and date matching, confirming that the same vendor on a different date is not a duplicate.

**FR4 (decision priority):** `test_a_claim_that_passes_all_three_rules_is_approved` confirms all-pass gives "approved" with "AUTO-001". `test_a_duplicate_wins_over_the_deadline` confirms that a claim both duplicate and past the deadline is refused with decided_by "FIN-008", not "FIN-003".

**Audit trail:** `test_each_check_says_what_was_compared` confirms every check has a non-empty "checked" field and a boolean "passed" field.

**Integration:** After passing unit tests, `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` tests the full flow from receipt photo through confirmation to automatic approval, verifying that decide_claim() works correctly with real data from the desk's database and rule card.

**Code quality:** `uv run check.py` runs linters and type checks to confirm the code follows project style and has no errors.
