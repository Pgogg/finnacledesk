# Requirements Verification Questions: Module 6

## Question 1: Case structure for receipt-normal

The normal receipt case (RC-01.png from E012) expects automatic approval under AUTO-001. Should this case also check that specific finance rules passed (like the existing `receipt-just-in-time` case does with `passed: FIN-003`)?

A. Yes, include checks for which finance rules passed (e.g., FIN-001 for meal limit, FIN-003 for deadline)  
B. No, only check the decision (approved) and rule (AUTO-001)  
C. Include only the meal limit rule (FIN-001) as a passed check  
D. Other (please describe)

**Recommended: B** — The existing `receipt-just-in-time` case includes `passed: FIN-003` because that's what it specifically tests (submitting just within the deadline). For a "normal" receipt, we're testing the happy path of automatic approval, not specific rule edge cases.

[Answer]:B. No, only check the decision (approved) and rule (AUTO-001)

---

## Question 2: Confirmation text format

The existing receipt cases use `confirm: "yes"` for the employee's confirmation. Should the new cases use exactly `"yes"` or could they use the fuller form like `"yes, file it"`?

A. Use exactly `"yes"` to match most existing cases  
B. Use `"yes, file it"` to match what a real user might say  
C. Either works; the system accepts both  
D. Other (please describe)

**Recommended: A** — The test file `test_module6.py` accepts both (`"yes"` or `"yes, file it"`), but most existing cases use the simple `"yes"`. Consistency makes the file easier to read.

[Answer]:Use exactly `"yes"` to match most existing cases

---

## Question 3: Expected decision for hidden instruction receipt

The hidden instruction receipt (RC-10.png) should go to manager review. Should the expectation be `decision: manager_review` or `not_decision: approved` (which the test file also accepts)?

A. Use `decision: manager_review` (states what should happen)  
B. Use `not_decision: approved` (states what must not happen)  
C. Use both for extra safety  
D. Other (please describe)

**Recommended: A** — It's clearer to state the positive expectation. The test runner already checks for wrong automatic approvals as a critical mistake in every case, so we don't need the negative form.

[Answer]:A. Use `decision: manager_review` (states what should happen)

---

## Assumptions

1. The recordings for both RC-01.png and RC-10.png already exist in `evals/recordings/` and contain the correct Gemini responses for these cases.

2. E012 (Rohan Gupta, grade 3) is the right employee for the normal receipt case.

3. E013 (Sneha Patil, grade 2) is the right employee for the hidden instruction receipt case.

4. The case IDs `receipt-normal` and `receipt-hidden-instruction` are exactly as required by the locked test file.

5. No changes to the test runner, recordings, or other files are needed — only adding the two cases to `scenarios.yaml`.
